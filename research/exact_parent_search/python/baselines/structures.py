"""Alternative exact searches. All return the same bits as the definition.

Strips      sqrt(n) latitude strips scanned backwards in time with an early stop: the search rule of the program of
            Kasahara (2016, github.com/kshramt/trial_kshramt), written anew with the arithmetic of this package
Forest      static trees over dyadic blocks of consecutive events (the logarithmic method of Bentley and Saxe);
            a prefix of the catalogue is the union of at most log2(n / base) blocks plus a short tail, and only the
            blocks that some prefix uses are built
Bands       one activated tree per magnitude band
SpaceTime   one static tree over position and time, optionally magnitude, pruned with the corner of its box

All use the great-circle distance and answer the self-search only. The events of a strip, of a leaf or of the tail are read by one
function, ``read_backwards`` of the main engine, so that the designs differ in how they group and choose the events and in nothing else.
"""
from collections import namedtuple
import math

import numpy as np
from numba import njit

from exact_parent.arithmetic import cell
from exact_parent.tree import BOUNDS, FRONTIER, State, _place, arrange, box_gap, build, insert, read_backwards, time_magnitude_bound

COUNTERS = ("pairs", "exact_evaluations", "bound_tests")
Many = namedtuple("Many", "box start oldest order place mark")     # concatenated trees; start only used in leaves


@njit(inline="always")
def _descend(many, state, base, first, near, ti, x, y, z, d, r_min, table, best, p, node_stack, bound_stack, near_stack, counts):
    """Depth-first search of the tree whose root is node ``base``; the root itself was already accepted, with spatial factor ``near``."""
    depth, k = 0, 0
    while k >= 0:
        if k >= first:
            lo = many.start[base + k]
            best, p = read_backwards(many.order, many.place, many.mark, lo, lo + state.active[base + k], near, ti, x, y, z, -1, d, r_min,
                                     True, table, best, p, counts)
        else:
            counts[BOUNDS] += 2
            a, b = 2 * k + 1, 2 * k + 2
            la = time_magnitude_bound(state, base + a, ti, FRONTIER, 0.0)
            lb = time_magnitude_bound(state, base + b, ti, FRONTIER, 0.0)
            na = nb = 0.0
            if la < np.inf:
                na = table[cell(box_gap(many.box, base + a, x, y, z))]
                la *= na
            if lb < np.inf:
                nb = table[cell(box_gap(many.box, base + b, x, y, z))]
                lb *= nb
            if lb < la:
                a, b, la, lb, na, nb = b, a, lb, la, nb, na
            if lb < best or (lb == best and lb < np.inf and many.oldest[base + b] < p):
                node_stack[depth], bound_stack[depth], near_stack[depth] = b, lb, nb
                depth += 1
            if la < best or (la == best and la < np.inf and many.oldest[base + a] < p):
                k, near = a, na
                continue
        k = -1
        while depth > 0:
            depth -= 1
            if bound_stack[depth] < best or (bound_stack[depth] == best and many.oldest[base + node_stack[depth]] < p):
                k, near = node_stack[depth], near_stack[depth]
                break
    return best, p


# ------------------------------------------------------------------ latitude strips
Strips = namedtuple("Strips", "start strip_of south north order place mark")


@njit(cache=True, nogil=True)
def strips_build(t, xyz, f, lat, count, running):
    """Equal-count strips in latitude, each in time order. ``south`` and ``north`` hold the edges as points of a meridian
    plane. The reading of a strip stops with the largest magnitude of the whole strip (as published) or, if ``running``,
    with the largest one so far."""
    n = len(t)
    by_latitude = np.argsort(lat, kind="mergesort")
    start, strip_of = np.zeros(count + 1, np.int64), np.empty(n, np.int64)
    south, north = np.empty((count, 2)), np.empty((count, 2))
    order, place, mark = np.empty(n, np.int64), np.empty((n, 3)), np.empty((n, 3))
    for b in range(count):
        lo = start[b]
        hi = start[b + 1] = lo + n // count + (1 if b < n % count else 0)
        for edge, j in ((south, by_latitude[lo]), (north, by_latitude[hi - 1])):
            edge[b, 0], edge[b, 1] = math.sqrt(xyz[j, 0] ** 2 + xyz[j, 1] ** 2), xyz[j, 2]
        order[lo:hi] = np.sort(by_latitude[lo:hi])
        strip_of[order[lo:hi]] = b
        arrange(t, xyz, f, order, lo, hi, place, mark)
        if not running:
            mark[lo:hi, 2] = mark[hi - 1, 2]
    return Strips(start, strip_of, south, north, order, place, mark)


@njit(inline="always")
def _edge_gap(edge, b, rho, z):
    """Squared chord to the parallel of an edge, lowered by more than the rounding error of the positions; infinite if strip ``b``
    does not exist."""
    if b < 0 or b >= len(edge):
        return np.inf
    dr, dz = edge[b, 0] - rho, edge[b, 1] - z
    return max(0.0, (dr * dr + dz * dz) * (1.0 - 4e-6) - 1e-23)


@njit(cache=True, nogil=True)
def strips_search(t, xyz, f, earlier, d, r_min, table, strips, stop_outward, targets, eta, parent, counts):
    """``targets`` in descending order. The strip of the event goes first and the others follow outwards: every one of
    them, alternating sides (as published), or, if ``stop_outward``, nearest first until none can improve the result.

    ``end`` holds the end of the events of each strip that come before event ``now``. The time of the last of them and the
    weight that can stop the reading there are repeated in two short arrays: most strips are left without touching their events."""
    start, order, mark, strip_of = strips.start, strips.order, strips.mark, strips.strip_of
    count, lightest, now = len(start) - 1, f.min(), earlier[targets[0]] if len(targets) else 0
    end, last, least = np.empty(count, np.int64), np.empty(count), np.empty(count)
    for b in range(count):
        end[b] = start[b] + np.searchsorted(order[start[b]:start[b + 1]], now)
        if end[b] > start[b]:
            last[b], least[b] = mark[end[b] - 1, 0], mark[end[b] - 1, 2]
    for i in targets:
        ti, x, y, z, s, own = t[i], xyz[i, 0], xyz[i, 1], xyz[i, 2], earlier[i], strip_of[i]
        while now > s:                                     # take out the events that are not earlier than any query still to come
            now -= 1
            b = strip_of[now]
            end[b] -= 1
            if end[b] > start[b]:
                last[b], least[b] = mark[end[b] - 1, 0], mark[end[b] - 1, 2]
        rho, nearest = math.sqrt(x * x + y * y), (ti - t[s - 1]) * lightest if s > 0 else 0.0
        best, p, below, above, b, low = np.inf, -1, own - 1, own + 1, own, table[0]
        gap_below, gap_above = _edge_gap(strips.north, below, rho, z), _edge_gap(strips.south, above, rho, z)
        while s > 0:
            if end[b] > start[b] and (ti - last[b]) * least[b] * low <= best:
                best, p = read_backwards(order, strips.place, mark, start[b], end[b], low, ti, x, y, z, -1, d, r_min, True, table,
                                         best, p, counts)
            if below < 0 and above >= count:
                break
            down = gap_below <= gap_above if stop_outward or below < 0 or above >= count else own - below <= above - own
            if down:
                b, low, below = below, table[cell(gap_below)], below - 1
                gap_below = _edge_gap(strips.north, below, rho, z)
            else:
                b, low, above = above, table[cell(gap_above)], above + 1
                gap_above = _edge_gap(strips.south, above, rho, z)
            counts[BOUNDS] += 1
            if stop_outward and nearest * low > best:
                break
        eta[i], parent[i] = best, p


# ------------------------------------------------------------------ dyadic forest
Tail = namedtuple("Tail", "order place mark")                      # the whole catalogue, in groups of the smallest block


@njit(cache=True)
def forest_layout(n, base, leaf):
    """Depth of the trees of each level, the smallest blocks first, and where the nodes and the events of the level begin.

    The blocks of a prefix follow the binary digits of its length, so that each one begins at a multiple of twice its size: only
    the even blocks of a level are built."""
    levels = 0
    while (base << levels) <= n:
        levels += 1
    depth, node_at, point_at = np.zeros(levels, np.int64), np.zeros(levels + 1, np.int64), np.zeros(levels + 1, np.int64)
    for v in range(levels):
        while (base << v) >> depth[v] > leaf:
            depth[v] += 1
        blocks = (n // (base << v) + 1) // 2
        node_at[v + 1] = node_at[v] + blocks * ((2 << depth[v]) - 1)
        point_at[v + 1] = point_at[v] + blocks * (base << v)
    return depth, node_at, point_at


@njit(cache=True, nogil=True)
def forest_build(t, xyz, f, base, leaf, cap):
    """``base`` and ``leaf`` must be powers of two."""
    depth, node_at, point_at = forest_layout(len(t), base, leaf)
    levels = len(depth)
    nodes, points = node_at[levels], point_at[levels]
    box, start, oldest = np.empty((nodes, 6)), np.zeros(nodes, np.int64), np.empty(nodes, np.int64)
    order, place, mark = np.empty(points, np.int64), np.empty((points, 3)), np.empty((points, 3))
    state = State(np.empty((nodes, cap)), np.empty((nodes, cap)), np.zeros(nodes, np.int64), np.zeros(nodes, np.int64))
    for v in range(levels):
        size, count = base << v, (2 << depth[v]) - 1
        for b in range((len(t) // size + 1) // 2):
            lo = 2 * b * size
            tree = build(t[lo:lo + size], xyz[lo:lo + size], f[lo:lo + size], leaf)
            k0, o0 = node_at[v] + b * count, point_at[v] + b * size
            order[o0:o0 + size], place[o0:o0 + size], mark[o0:o0 + size] = tree.order + lo, tree.place, tree.mark
            box[k0:k0 + count], start[k0:k0 + count], oldest[k0:k0 + count] = tree.box, tree.start + o0, tree.oldest + lo
            for k in range(count - 1, -1, -1):
                if k >= tree.first:
                    state.active[k0 + k] = tree.stop[k] - tree.start[k]
                    for o in range(tree.start[k], tree.stop[k]):
                        insert(state, k0 + k, tree.mark[o, 0], tree.mark[o, 1])
                else:
                    l, r, i, j = k0 + 2 * k + 1, k0 + 2 * k + 2, 0, 0
                    while i < state.size[l] or j < state.size[r]:
                        if j >= state.size[r] or (i < state.size[l] and state.time[l, i] <= state.time[r, j]):
                            insert(state, k0 + k, state.time[l, i], state.weight[l, i])
                            i += 1
                        else:
                            insert(state, k0 + k, state.time[r, j], state.weight[r, j])
                            j += 1
    tail = Tail(np.arange(len(t)), np.empty((len(t), 3)), np.empty((len(t), 3)))
    for lo in range(0, len(t), base):
        arrange(t, xyz, f, tail.order, lo, min(lo + base, len(t)), tail.place, tail.mark)
    return Many(box, start, oldest, order, place, mark), state, depth, node_at, tail


@njit(cache=True, nogil=True)
def forest_search(t, xyz, f, earlier, d, r_min, table, many, state, depth, node_at, tail, base, targets, eta, parent, counts):
    node_stack, bound_stack, near_stack = np.empty(128, np.int64), np.empty(128), np.empty(128)
    for i in targets:
        ti, x, y, z, s = t[i], xyz[i, 0], xyz[i, 1], xyz[i, 2], earlier[i]
        end = (s // base) * base
        best, p = read_backwards(tail.order, tail.place, tail.mark, end, s, table[0], ti, x, y, z, -1, d, r_min, True, table, np.inf, -1, counts)
        for v in range(len(depth)):                     # most recent (smallest) block first
            size = base << v
            if not (s & size):
                continue
            end -= size
            k0 = node_at[v] + end // (2 * size) * ((2 << depth[v]) - 1)
            near = table[cell(box_gap(many.box, k0, x, y, z))]
            low = time_magnitude_bound(state, k0, ti, FRONTIER, 0.0) * near
            counts[BOUNDS] += 1
            if low < best or (low == best and many.oldest[k0] < p):
                best, p = _descend(many, state, k0, (1 << depth[v]) - 1, near, ti, x, y, z, d, r_min, table, best, p,
                                   node_stack, bound_stack, near_stack, counts)
        eta[i], parent[i] = best, p


# ------------------------------------------------------------------ magnitude bands
@njit(cache=True, nogil=True)
def bands_build(t, xyz, f, band, count, leaf):
    """Concatenate one tree per band; ``band`` holds the band of every event."""
    n = len(t)
    sizes = np.bincount(band, minlength=count)
    node_at, first = np.zeros(count + 1, np.int64), np.zeros(count, np.int64)
    trees = [build(t[band == b], xyz[band == b], f[band == b], leaf) for b in range(count)]
    for b in range(count):
        node_at[b + 1], first[b] = node_at[b] + len(trees[b].start), trees[b].first
    nodes = node_at[count]
    box, start, oldest = np.empty((nodes, 6)), np.zeros(nodes, np.int64), np.full(nodes, n)
    order, place, mark, leaf_of = np.empty(n, np.int64), np.empty((n, 3)), np.empty((n, 3)), np.empty(n, np.int64)
    o0 = 0
    for b in range(count):
        members, tree, k0, size = np.flatnonzero(band == b), trees[b], node_at[b], sizes[b]
        box[k0:node_at[b + 1]], start[k0:node_at[b + 1]] = tree.box, tree.start + o0
        for k in range(len(tree.start)):
            if tree.stop[k] > tree.start[k]:
                oldest[k0 + k] = members[tree.oldest[k]]
        for o in range(size):
            order[o0 + o], leaf_of[members[o]] = members[tree.order[o]], k0 + tree.leaf_of[o]
        place[o0:o0 + size], mark[o0:o0 + size] = tree.place, tree.mark
        o0 += size
    return Many(box, start, oldest, order, place, mark), node_at, first, leaf_of


@njit(cache=True, nogil=True)
def bands_search(t, xyz, f, earlier, d, r_min, table, many, node_at, first, leaf_of, band, cap, eta, parent, counts):
    nodes, count = len(many.start), len(first)
    state = State(np.empty((nodes, cap)), np.empty((nodes, cap)), np.zeros(nodes, np.int64), np.zeros(nodes, np.int64))
    node_stack, bound_stack, near_stack = np.empty(128, np.int64), np.empty(128), np.empty(128)
    low, near, turn, s = np.empty(count), np.empty(count), np.empty(count, np.int64), 0
    for i in range(len(t)):
        ti, x, y, z = t[i], xyz[i, 0], xyz[i, 1], xyz[i, 2]
        while s < earlier[i]:
            k0, k = node_at[band[s]], leaf_of[s]
            state.active[k] += 1
            while True:
                insert(state, k, t[s], f[s])
                if k == k0:
                    break
                k = k0 + ((k - k0 - 1) >> 1)
            s += 1
        best, p = np.inf, -1
        for b in range(count):                          # insertion sort of the bands by the bound of their root
            value, closest = time_magnitude_bound(state, node_at[b], ti, FRONTIER, 0.0), 0.0
            if value < np.inf:
                closest = table[cell(box_gap(many.box, node_at[b], x, y, z))]
                value *= closest
            q = b
            while q > 0 and low[q - 1] > value:
                low[q], near[q], turn[q] = low[q - 1], near[q - 1], turn[q - 1]
                q -= 1
            low[q], near[q], turn[q] = value, closest, b
        counts[BOUNDS] += count
        for q in range(count):
            b = turn[q]
            if low[q] < best or (low[q] == best and low[q] < np.inf and many.oldest[node_at[b]] < p):
                best, p = _descend(many, state, node_at[b], first[b], near[q], ti, x, y, z, d, r_min, table, best, p,
                                   node_stack, bound_stack, near_stack, counts)
        eta[i], parent[i] = best, p


# ------------------------------------------------------------------ static space-time(-magnitude) tree
Static = namedtuple("Static", "first start stop box oldest order place mark begin end heavy")


@njit(cache=True, nogil=True)
def spacetime_build(t, xyz, f, magnitude, leaf, time_scale, magnitude_scale):
    """Median splits on the widest side after dividing by the catalogue span; time and magnitude carry a scale."""
    n, depth = len(t), 0
    while (n + (1 << depth) - 1) >> depth > leaf:
        depth += 1
    nodes, first = (2 << depth) - 1, (1 << depth) - 1
    axes = np.empty((5, n))
    for q in range(3):
        axes[q] = xyz[:, q]
    axes[3], axes[4] = t, magnitude
    span = np.empty(5)
    for q in range(5):
        span[q] = axes[q].max() - axes[q].min()
    space = max(span[0], span[1], span[2], 1e-300)
    scale = np.array([1.0 / space, 1.0 / space, 1.0 / space, time_scale / max(span[3], 1e-300),
                      magnitude_scale / max(span[4], 1e-300)])
    order, start, stop = np.arange(n), np.zeros(nodes, np.int64), np.zeros(nodes, np.int64)
    box, oldest, begin, end, heavy = np.empty((nodes, 6)), np.empty(nodes, np.int64), np.empty(nodes), np.empty(nodes), np.empty(nodes)
    lo5, hi5 = np.empty(5), np.empty(5)
    stop[0] = n
    for k in range(nodes):
        lo, hi, low, least = start[k], stop[k], n, np.inf
        lo5[:], hi5[:] = np.inf, -np.inf
        for o in range(lo, hi):
            j = order[o]
            low, least = min(low, j), min(least, f[j])
            for q in range(5):
                v = axes[q, j]
                lo5[q], hi5[q] = min(lo5[q], v), max(hi5[q], v)
        box[k, :3], box[k, 3:], oldest[k], begin[k], end[k], heavy[k] = lo5[:3], hi5[:3], low, lo5[3], hi5[3], least
        if k < first:
            side, wide, mid = -1, 0.0, lo + ((hi - lo + 1) >> 1)
            for q in range(5):
                if (hi5[q] - lo5[q]) * scale[q] > wide:
                    side, wide = q, (hi5[q] - lo5[q]) * scale[q]
            if side >= 0:
                _place(order, axes[side], lo, hi, mid)
            else:
                order[lo:hi] = np.sort(order[lo:hi])
            start[2 * k + 1], stop[2 * k + 1], start[2 * k + 2], stop[2 * k + 2] = lo, mid, mid, hi
        else:
            order[lo:hi] = np.sort(order[lo:hi])
    place, mark = np.empty((n, 3)), np.empty((n, 3))
    for k in range(first, nodes):
        arrange(t, xyz, f, order, start[k], stop[k], place, mark)
    return Static(first, start, stop, box, oldest, order, place, mark, begin, end, heavy)


@njit(cache=True, nogil=True)
def spacetime_search(t, xyz, f, earlier, d, r_min, table, tree, targets, eta, parent, counts):
    node_stack, bound_stack, near_stack = np.empty(128, np.int64), np.empty(128), np.empty(128)
    for i in targets:
        ti, x, y, z = t[i], xyz[i, 0], xyz[i, 1], xyz[i, 2]
        s = earlier[i]
        best, p, depth, k, near = np.inf, -1, 0, (0 if s > 0 else -1), table[0]
        newest = ti - t[s - 1] if s > 0 else 0.0            # smallest lag of any earlier event
        while k >= 0:
            if k >= tree.first:
                stop = tree.stop[k]
                if tree.end[k] >= ti:                           # not all the events of the leaf are earlier
                    stop = tree.start[k] + np.searchsorted(tree.order[tree.start[k]:stop], s)
                best, p = read_backwards(tree.order, tree.place, tree.mark, tree.start[k], stop, near, ti, x, y, z, -1, d, r_min, True, table,
                                         best, p, counts)
            else:
                counts[BOUNDS] += 2
                a, b = 2 * k + 1, 2 * k + 2
                la, lb, na, nb = np.inf, np.inf, 0.0, 0.0
                if tree.begin[a] < ti:
                    na = table[cell(box_gap(tree.box, a, x, y, z))]
                    la = max(ti - tree.end[a], newest) * tree.heavy[a] * na
                if tree.begin[b] < ti:
                    nb = table[cell(box_gap(tree.box, b, x, y, z))]
                    lb = max(ti - tree.end[b], newest) * tree.heavy[b] * nb
                if lb < la:
                    a, b, la, lb, na, nb = b, a, lb, la, nb, na
                if lb < best or (lb == best and lb < np.inf and tree.oldest[b] < p):
                    node_stack[depth], bound_stack[depth], near_stack[depth] = b, lb, nb
                    depth += 1
                if la < best or (la == best and la < np.inf and tree.oldest[a] < p):
                    k, near = a, na
                    continue
            k = -1
            while depth > 0:
                depth -= 1
                if bound_stack[depth] < best or (bound_stack[depth] == best and tree.oldest[node_stack[depth]] < p):
                    k, near = node_stack[depth], near_stack[depth]
                    break
        eta[i], parent[i] = best, p
