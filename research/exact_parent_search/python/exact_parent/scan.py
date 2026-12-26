"""Scans over all earlier events: the definition itself and a vectorised version of it.

``scan_definition`` is the reference: two nested loops and no filter.
``scan_vectorised`` returns the same bits. It rejects candidates with a single-precision lower
bound of log2(eta), written so that the compiler can use SIMD instructions, and evaluates the
definition only for the survivors. A ``Rule`` and ``scan_expiring`` reproduce the candidate rules
and conventions of published codes with the same arithmetic, so that any difference comes from
the rule alone.

In all of them ``earlier[i]`` is the number of events strictly before query i and ``skip[i]``
an event to ignore, or -1.
"""
from collections import namedtuple
import math

import numpy as np
from numba import njit

from .arithmetic import RADIUS_M, spatial_factor

UNIT = 8388608.0                       # 2**23: one binary exponent in the bits of a float32
GUARD = 2048.0                         # in those units; the accumulated single-precision error is below 700 for d <= 3
ALWAYS = np.float32(-1e30)             # evaluate it: the bits of zero and of subnormal numbers do not bound the logarithm
NEVER = np.float32(1e30)
NORMAL = np.int32(8388608)             # bits of the smallest normal float32
TILE, BLOCK = 64, 512

# oldest    first admissible index of every query (non-decreasing)
# heaviest  largest admissible weight f of every query (parents at least as large as the child)
# c2_min    squared chord that a candidate must exceed; -1 admits coincident points
# c2_max    largest admissible squared chord
# speed     largest admissible distance / lag, in metres per tick
# latest    equal eta: keep the most recent event instead of the oldest
Rule = namedtuple("Rule", "oldest heaviest c2_min c2_max speed latest")


def no_rule(n):
    return Rule(np.zeros(n, np.int64), np.full(n, np.inf), -1.0, np.inf, np.inf, False)


@njit(cache=True, nogil=True)
def scan_definition(t, xyz, f, qt, qxyz, earlier, skip, d, r_min, arc, targets, eta, parent):
    for i in targets:
        best, p = np.inf, -1
        for j in range(earlier[i]):
            if j == skip[i]:
                continue
            dx, dy, dz = xyz[j, 0] - qxyz[i, 0], xyz[j, 1] - qxyz[i, 1], xyz[j, 2] - qxyz[i, 2]
            value = (qt[i] - t[j]) * f[j] * spatial_factor(dx * dx + dy * dy + dz * dz, d, r_min, arc)
            if value < best:
                best, p = value, j
        eta[i], parent[i] = best, p


@njit(inline="always")
def filter_limit(best, d):
    """A candidate whose filter value exceeds this cannot reach ``best``: chord <= arc and bits / 2^23 - 127 <= log2."""
    if best <= 0.0:
        return -np.inf
    return UNIT * (np.log2(best) - d * np.log2(RADIUS_M) + 127.0 * (1.0 + 0.5 * d)) + GUARD


@njit(cache=True, nogil=True, fastmath=True)
def filter_block(ti, xi, yi, zi, t, x, y, z, f, n, c2, g, c2_bits, g_bits, low, half):
    for o in range(n):
        dx = x[o] - xi
        dy = y[o] - yi
        dz = z[o] - zi
        c2[o] = dx * dx + dy * dy + dz * dz
    for o in range(n):
        g[o] = (ti - t[o]) * f[o]
    for o in range(n):
        low[o] = np.float32(g_bits[o]) + half * np.float32(c2_bits[o]) if min(c2_bits[o], g_bits[o]) >= NORMAL else ALWAYS
    least = NEVER
    for o in range(n):
        least = min(least, low[o])
    return least


@njit(cache=True, nogil=True)
def scan_vectorised(t, x, y, z, f, qt, qxyz, earlier, skip, rule, d, r_min, arc, targets, eta, parent, counts):
    """``targets`` must have non-decreasing ``earlier`` and ``rule.oldest``."""
    oldest, heaviest = rule.oldest, rule.heaviest
    half = np.float32(0.5 * d)
    c2, g, low = np.empty(BLOCK, np.float32), np.empty(BLOCK, np.float32), np.empty(BLOCK, np.float32)
    c2_bits, g_bits = c2.view(np.int32), g.view(np.int32)
    limit = np.empty(TILE)
    pairs = exact = 0
    for q0 in range(0, len(targets), TILE):
        tile = targets[q0:q0 + TILE]
        for q in range(len(tile)):
            eta[tile[q]], parent[tile[q]], limit[q] = np.inf, -1, np.inf
        for b in range((earlier[tile[-1]] - 1) // BLOCK, oldest[tile[0]] // BLOCK - 1, -1):      # most recent block first
            a = b * BLOCK
            e = min(a + BLOCK, len(t))
            bt, bx, by, bz, bf = t[a:e], x[a:e], y[a:e], z[a:e], f[a:e]
            for q in range(len(tile)):
                i = tile[q]
                n, begin = min(earlier[i] - a, BLOCK), max(oldest[i] - a, 0)
                if n <= begin:
                    continue
                pairs += n - begin
                least = filter_block(qt[i], qxyz[i, 0], qxyz[i, 1], qxyz[i, 2], bt, bx, by, bz, bf, n,
                                     c2, g, c2_bits, g_bits, low, half)
                if least > limit[q] and least != ALWAYS:
                    continue
                for o in range(n - 1, begin - 1, -1):       # descending index: "<=" keeps the smallest index on ties
                    if low[o] <= limit[q] or low[o] == ALWAYS:
                        dx, dy, dz = bx[o] - qxyz[i, 0], by[o] - qxyz[i, 1], bz[o] - qxyz[i, 2]
                        chord2 = dx * dx + dy * dy + dz * dz
                        if chord2 > rule.c2_max or chord2 <= rule.c2_min or bf[o] > heaviest[i] or a + o == skip[i]:
                            continue
                        lag = qt[i] - bt[o]
                        if rule.speed < np.inf and 2.0 * RADIUS_M * math.asin(min(1.0, 0.5 * math.sqrt(chord2))) > rule.speed * lag:
                            continue
                        value = lag * bf[o] * spatial_factor(chord2, d, r_min, arc)
                        exact += 1
                        if value < eta[i] or (value == eta[i] and parent[i] >= 0 and not rule.latest):
                            eta[i], parent[i], limit[q] = value, a + o, filter_limit(value, d)
    counts[0] += pairs
    counts[1] += exact


@njit(cache=True, nogil=True)
def scan_expiring(t, x, y, z, f, expiry, earlier, d, r_min, arc, eta, parent, counts):
    """Self-search in which event j is a candidate of i only while expiry[j] >= t_i (list of live events, compacted)."""
    n = len(t)
    lt, lx, ly, lz, lf, ends, index = (np.empty(n), np.empty(n), np.empty(n), np.empty(n), np.empty(n), np.empty(n),
                                       np.empty(n, np.int64))
    half = np.float32(0.5 * d)
    c2, g, low = np.empty(BLOCK, np.float32), np.empty(BLOCK, np.float32), np.empty(BLOCK, np.float32)
    c2_bits, g_bits = c2.view(np.int32), g.view(np.int32)
    live, s, soonest = 0, 0, np.inf
    for i in range(n):
        while s < earlier[i]:
            if expiry[s] >= t[i]:
                lt[live], lx[live], ly[live], lz[live], lf[live] = t[s], x[s], y[s], z[s], f[s]
                ends[live], index[live] = expiry[s], s
                soonest = min(soonest, expiry[s])
                live += 1
            s += 1
        if soonest < t[i]:                                  # someone expired: compact, keeping the order
            kept, soonest = 0, np.inf
            for k in range(live):
                if ends[k] >= t[i]:
                    if kept < k:
                        lt[kept], lx[kept], ly[kept], lz[kept], lf[kept] = lt[k], lx[k], ly[k], lz[k], lf[k]
                        ends[kept], index[kept] = ends[k], index[k]
                    soonest = min(soonest, ends[kept])
                    kept += 1
            live = kept
        best, p, limit = np.inf, -1, np.inf
        counts[0] += live
        for b in range((live - 1) // BLOCK, -1, -1):
            a = b * BLOCK
            m = min(live - a, BLOCK)
            e = a + m
            least = filter_block(t[i], x[i], y[i], z[i], lt[a:e], lx[a:e], ly[a:e], lz[a:e], lf[a:e], m,
                                 c2, g, c2_bits, g_bits, low, half)
            if least > limit and least != ALWAYS:
                continue
            for o in range(m - 1, -1, -1):
                if low[o] <= limit or low[o] == ALWAYS:
                    dx, dy, dz = lx[a + o] - x[i], ly[a + o] - y[i], lz[a + o] - z[i]
                    value = (t[i] - lt[a + o]) * lf[a + o] * spatial_factor(dx * dx + dy * dy + dz * dz, d, r_min, arc)
                    counts[1] += 1
                    if value < best or (value == best and p >= 0):
                        best, p, limit = value, index[a + o], filter_limit(value, d)
        eta[i], parent[i] = best, p
