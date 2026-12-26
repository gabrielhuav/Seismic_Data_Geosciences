"""Static k-d tree, activated in time order, with a capped (time, magnitude) frontier per node.

A node keeps at most K entries (T_e, F_e), oldest first, with F increasing. They cover its
active events: for every active j some entry has T_e >= t_j and F_e <= f_j. Hence
min_e (t_i - T_e) * F_e never exceeds (t_i - t_j) * f_j for any j below the node.
K = 1 is the usual pair of maxima (latest time, largest magnitude). With an unlimited K
the entries are the skyline of the node and the minimum is exact. The events of a leaf are read
from the most recent one backwards, until the largest magnitude of the older ones cannot help.
"""
from collections import namedtuple

import numpy as np
from numba import njit

from .arithmetic import cell, spatial_factor

Tree = namedtuple("Tree", "first start stop box oldest order leaf_of place mark time weight")
State = namedtuple("State", "time weight size active")

FRONTIER, SPACE, SPACE_TIME, SPACE_MAGNITUDE = 0, 1, 2, 3      # what the node bound may use
PAIRS, EXACT, BOUNDS, LEAVES, INNER, MERGES = range(6)
COUNTERS = ("pairs", "exact_evaluations", "bound_tests", "leaves", "inner_nodes", "merges")


@njit(cache=True)
def _place(order, value, lo, hi, nth):
    """Reorder order[lo:hi] so that position nth is in place under (value, index)."""
    while hi - lo > 1:
        a, b, c = order[lo], order[(lo + hi) >> 1], order[hi - 1]
        ab = value[a] < value[b] or (value[a] == value[b] and a < b)
        bc = value[b] < value[c] or (value[b] == value[c] and b < c)
        ac = value[a] < value[c] or (value[a] == value[c] and a < c)
        if ab:
            pivot = b if bc else (c if ac else a)
        else:
            pivot = a if ac else (c if bc else b)
        v = value[pivot]
        i, j = lo, hi - 1
        while i <= j:
            while value[order[i]] < v or (value[order[i]] == v and order[i] < pivot):
                i += 1
            while value[order[j]] > v or (value[order[j]] == v and order[j] > pivot):
                j -= 1
            if i <= j:
                order[i], order[j] = order[j], order[i]
                i += 1
                j -= 1
        if nth <= j:
            hi = j + 1
        elif nth >= i:
            lo = i
        else:
            return


@njit(cache=True, nogil=True)
def build(t, xyz, f, leaf):
    """Median splits on the widest side; coincident points are split by age. Children of k: 2k+1, 2k+2."""
    n = len(t)
    depth = 0
    while (n + (1 << depth) - 1) >> depth > leaf:
        depth += 1
    nodes, first = (2 << depth) - 1, (1 << depth) - 1
    order = np.arange(n)
    start, stop = np.zeros(nodes, np.int64), np.zeros(nodes, np.int64)
    oldest, leaf_of, box = np.empty(nodes, np.int64), np.empty(n, np.int64), np.empty((nodes, 6))
    stop[0] = n
    axis = (xyz[:, 0].copy(), xyz[:, 1].copy(), xyz[:, 2].copy())
    for k in range(nodes):
        lo, hi = start[k], stop[k]
        low = n
        for q in range(3):
            box[k, q], box[k, q + 3] = np.inf, -np.inf
        for o in range(lo, hi):
            j = order[o]
            low = min(low, j)
            for q in range(3):
                v = xyz[j, q]
                if v < box[k, q]:
                    box[k, q] = v
                if v > box[k, q + 3]:
                    box[k, q + 3] = v
        oldest[k] = low
        if k < first:
            mid = lo + ((hi - lo + 1) >> 1)
            side = 0
            for q in range(1, 3):
                if box[k, q + 3] - box[k, q] > box[k, side + 3] - box[k, side]:
                    side = q
            if box[k, side + 3] > box[k, side]:
                _place(order, axis[side], lo, hi, mid)
            else:
                order[lo:hi] = np.sort(order[lo:hi])
            start[2 * k + 1], stop[2 * k + 1] = lo, mid
            start[2 * k + 2], stop[2 * k + 2] = mid, hi
        else:
            order[lo:hi] = np.sort(order[lo:hi])
            for o in range(lo, hi):
                leaf_of[order[o]] = k
    place, mark = np.empty((n, 3)), np.empty((n, 3))
    for k in range(first, nodes):
        arrange(t, xyz, f, order, start[k], stop[k], place, mark)
    return Tree(first, start, stop, box, oldest, order, leaf_of, place, mark, t, f)


@njit(inline="always")
def arrange(t, xyz, f, order, lo, hi, place, mark):
    """Copy the events of a group, which order[lo:hi] holds in time order, for ``read_backwards``."""
    least = np.inf
    for o in range(lo, hi):
        j = order[o]
        least = min(least, f[j])
        place[o, 0], place[o, 1], place[o, 2] = xyz[j, 0], xyz[j, 1], xyz[j, 2]
        mark[o, 0], mark[o, 1], mark[o, 2] = t[j], f[j], least


@njit(inline="always")
def read_backwards(order, place, mark, lo, hi, near, ti, x, y, z, omit, d, r_min, arc, table, best, p, counts):
    """Best candidate among positions lo to hi - 1 of a group, the most recent first; the counts of PAIRS and EXACT are updated.

    ``near`` is a lower bound of the spatial factor of the group. mark[o] holds time, weight and the smallest weight of the
    group up to o: with them the reading stops when no older event of the group can improve the result.
    """
    for o in range(hi - 1, lo - 1, -1):
        lag = ti - mark[o, 0]
        if lag * mark[o, 2] * near > best:
            break
        counts[PAIRS] += 1
        g = lag * mark[o, 1]
        if g * near > best:
            continue
        dx, dy, dz = place[o, 0] - x, place[o, 1] - y, place[o, 2] - z
        c2 = dx * dx + dy * dy + dz * dz
        low = g * table[cell(c2)]
        if low < best or (low == best and order[o] < p):
            if order[o] == omit:
                continue
            counts[EXACT] += 1
            value = g * spatial_factor(c2, d, r_min, arc)
            if value < best or (value == best and order[o] < p):
                best, p = value, order[o]
    return best, p


def empty_state(tree, cap):
    nodes = len(tree.start)
    return State(np.empty((nodes, cap)), np.empty((nodes, cap)), np.zeros(nodes, np.int64),
                 np.zeros(nodes - tree.first, np.int64))


@njit(inline="always")
def insert(state, k, tj, fj):
    """Add an event at least as recent as every entry of node k. Returns 1 when two entries were merged."""
    time, weight = state.time, state.weight
    cap = time.shape[1]
    c = state.size[k]
    while c > 0 and weight[k, c - 1] >= fj:          # older and not larger: dominated
        c -= 1
    if c < cap:
        time[k, c], weight[k, c] = tj, fj
        state.size[k] = c + 1
        return 0
    # Full: replace two neighbours by their corner (later time, larger magnitude). Choose the pair whose bound
    # can loosen least for any later target: the factor is at most min(ratio of lags, ratio of weights).
    drop, least = cap - 1, fj / weight[k, cap - 1]
    for e in range(cap - 1):
        loss = weight[k, e + 1] / weight[k, e]
        lag = tj - time[k, e + 1]
        if lag > 0.0:
            loss = min(loss, (tj - time[k, e]) / lag)
        if loss < least:
            drop, least = e, loss
    if drop < cap - 1:
        time[k, drop] = time[k, drop + 1]
        for e in range(drop + 1, cap - 1):
            time[k, e], weight[k, e] = time[k, e + 1], weight[k, e + 1]
        weight[k, cap - 1] = fj
    time[k, cap - 1] = tj
    return 1


@njit(cache=True, nogil=True)
def activate_prefix(tree, state, s):
    """State after activating events 0..s-1, built bottom-up in time proportional to the active events and the nodes."""
    merges = 0
    for k in range(len(tree.start) - 1, -1, -1):
        state.size[k] = 0
        if k >= tree.first:
            lo, a, b = tree.start[k], tree.start[k], tree.stop[k]
            while a < b:
                mid = (a + b) >> 1
                if tree.order[mid] < s:
                    a = mid + 1
                else:
                    b = mid
            state.active[k - tree.first] = a - lo
            for o in range(lo, a):
                merges += insert(state, k, tree.mark[o, 0], tree.mark[o, 1])
        else:
            l, r, a, b = 2 * k + 1, 2 * k + 2, 0, 0
            while a < state.size[l] or b < state.size[r]:
                if b >= state.size[r] or (a < state.size[l] and state.time[l, a] <= state.time[r, b]):
                    merges += insert(state, k, state.time[l, a], state.weight[l, a])
                    a += 1
                else:
                    merges += insert(state, k, state.time[r, b], state.weight[r, b])
                    b += 1
    return merges


@njit(inline="always")
def box_gap(box, k, x, y, z):
    """Squared chord from a point to the box of node k, computed like the chord of a candidate."""
    dx = max(box[k, 0] - x, x - box[k, 3], 0.0)
    dy = max(box[k, 1] - y, y - box[k, 4], 0.0)
    dz = max(box[k, 2] - z, z - box[k, 5], 0.0)
    return dx * dx + dy * dy + dz * dz


@njit(inline="always")
def time_magnitude_bound(state, k, ti, use, whole):
    c = state.size[k]
    if c == 0:
        return np.inf
    if use == FRONTIER:
        g = np.inf
        for e in range(c):
            v = (ti - state.time[k, e]) * state.weight[k, e]
            if v < g:
                g = v
        return g
    if use == SPACE:
        return whole
    if use == SPACE_TIME:
        return (ti - state.time[k, c - 1]) * state.weight[0, 0]
    return (ti - state.time[0, state.size[0] - 1]) * state.weight[k, 0]


@njit(cache=True, nogil=True)
def search(tree, state, s, qt, qxyz, earlier, skip, targets, d, r_min, arc, table, use, eta, parent, counts):
    """Best earlier event for each query in ``targets``.

    earlier[i]  number of indexed events strictly before query i; non-decreasing along ``targets``
    skip[i]     index of an event that query i must ignore, or -1
    s           events already active; the updated number is returned
    """
    n_bounds = n_leaves = n_inner = n_merges = 0
    first, order, place, mark, oldest = tree.first, tree.order, tree.place, tree.mark, tree.oldest
    node_stack, bound_stack, near_stack = np.empty(128, np.int64), np.empty(128), np.empty(128)
    for i in targets:
        ti, x, y, z, omit = qt[i], qxyz[i, 0], qxyz[i, 1], qxyz[i, 2], skip[i]
        while s < earlier[i]:
            k = tree.leaf_of[s]
            state.active[k - first] += 1
            while True:
                n_merges += insert(state, k, tree.time[s], tree.weight[s])
                if k == 0:
                    break
                k = (k - 1) >> 1
            s += 1
        best, p = np.inf, -1
        depth, k, near = 0, (0 if s > 0 else -1), table[0]
        whole = time_magnitude_bound(state, 0, ti, FRONTIER, 0.0) if use == SPACE else 0.0
        while k >= 0:
            if k >= first:
                n_leaves += 1
                lo = tree.start[k]
                best, p = read_backwards(order, place, mark, lo, lo + state.active[k - first], near, ti, x, y, z, omit, d, r_min,
                                         arc, table, best, p, counts)
            else:
                n_inner += 1
                n_bounds += 2
                a, b = 2 * k + 1, 2 * k + 2
                la = time_magnitude_bound(state, a, ti, use, whole)
                lb = time_magnitude_bound(state, b, ti, use, whole)
                na = nb = 0.0
                if la < np.inf:
                    na = table[cell(box_gap(tree.box, a, x, y, z))]
                    la *= na
                if lb < np.inf:
                    nb = table[cell(box_gap(tree.box, b, x, y, z))]
                    lb *= nb
                if lb < la:
                    a, b, la, lb, na, nb = b, a, lb, la, nb, na
                if lb < best or (lb == best and lb < np.inf and oldest[b] < p):
                    node_stack[depth], bound_stack[depth], near_stack[depth] = b, lb, nb
                    depth += 1
                if la < best or (la == best and la < np.inf and oldest[a] < p):
                    k, near = a, na
                    continue
            k = -1
            while depth > 0:
                depth -= 1
                if bound_stack[depth] < best or (bound_stack[depth] == best and oldest[node_stack[depth]] < p):
                    k, near = node_stack[depth], near_stack[depth]
                    break
        eta[i], parent[i] = best, p
    counts[BOUNDS] += n_bounds
    counts[LEAVES] += n_leaves
    counts[INNER] += n_inner
    counts[MERGES] += n_merges
    return s
