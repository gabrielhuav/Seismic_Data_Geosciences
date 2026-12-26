"""One call for the exact methods; every method returns the same bits."""
from collections import namedtuple
import queue
import threading
import time as clock

import numpy as np

from . import scan, tree as kd
from .arithmetic import RADIUS_M, lower_table, magnitude_weight, positions

LEAF, CAP = 128, 4                      # points per leaf and frontier entries per node, chosen on the development catalogues
YEAR_S = 31_557_600.0

Parents = namedtuple("Parents", "parent eta lag_s distance_m info")
Events = namedtuple("Events", "t xyz f")
Queries = namedtuple("Queries", "t xyz earlier skip targets")


# ------------------------------------------------------------------ input
def _ticks(time, origin):
    t = np.asarray(time)
    if t.dtype.kind in "iu":
        t = t.astype(np.int64) - origin
        if len(t) and max(abs(int(t.min())), abs(int(t.max()))) >= 2 ** 53:
            raise ValueError("time span exceeds 2**53 ticks")
    return np.ascontiguousarray(t, dtype=np.float64)


def _checked(t, *columns):
    if any(len(c) != len(t) for c in columns):
        raise ValueError("all columns must have the same length")
    if not all(np.isfinite(c).all() for c in (t, *columns)):
        raise ValueError("missing or non-finite values: remove those rows or impute them explicitly")


def _located(latitude, longitude, depth_km=None):
    """Positions, after refusing the coordinates that reveal another unit or order of columns."""
    if (np.abs(np.asarray(latitude, dtype=np.float64)) > 90.0).any():
        raise ValueError("latitudes must lie between -90 and 90 degrees")
    if (np.abs(np.asarray(longitude, dtype=np.float64)) > 360.0).any():
        raise ValueError("longitudes must lie between -360 and 360 degrees")
    if depth_km is not None:
        depth = np.asarray(depth_km, dtype=np.float64)
        if ((depth < -100.0) | (depth > 1000.0)).any():
            raise ValueError("depths must be in kilometres, positive downwards")
    return positions(latitude, longitude, depth_km)


def prepare(time, latitude, longitude, magnitude, w, depth_km=None):
    """Events in the layout of the kernels. The time origin is the first event."""
    origin = int(np.asarray(time)[0]) if len(time) and np.asarray(time).dtype.kind in "iu" else 0
    events = Events(_ticks(time, origin), _located(latitude, longitude, depth_km), magnitude_weight(magnitude, w))
    _checked(events.t, events.xyz, events.f)
    if len(events.t) > 1 and (np.diff(events.t) < 0).any():
        raise ValueError("events must be sorted by time")
    if (events.f <= 0).any():
        raise ValueError("a magnitude weight underflows: reduce w or shift the magnitudes")
    return events, origin


def self_queries(events):
    n = len(events.t)
    return Queries(events.t, events.xyz, np.searchsorted(events.t, events.t, "left").astype(np.int64),
                   np.full(n, -1, np.int64), np.arange(n, dtype=np.int64))


# ------------------------------------------------------------------ threads
def run_threads(jobs, threads, work):
    """``work(jobs)`` drains a shared queue; the compiled kernels release the interpreter lock."""
    pending, failures = queue.SimpleQueue(), []
    for job in jobs:
        pending.put(job)

    def guarded():
        try:
            work(pending)
        except BaseException as error:              # raised again below, in the calling thread
            failures.append(error)

    if threads == 1:
        return work(pending)
    pool = [threading.Thread(target=guarded) for _ in range(threads)]
    for member in pool:
        member.start()
    for member in pool:
        member.join()
    if failures:
        raise failures[0]


def drain(pending):
    while True:
        try:
            yield pending.get_nowait()
        except queue.Empty:
            return


# ------------------------------------------------------------------ methods
def tree_search(tree, q, d, r_min, arc, table, cap, use, threads, chunk, eta, parent):
    """Search with an existing tree. Each thread owns a state, rebuilt when its next chunk is not the following one."""
    n = len(q.targets)
    totals, lock = np.zeros(len(kd.COUNTERS), np.int64), threading.Lock()
    size = max(n, 1) if threads == 1 else (chunk or max(1024, n // (8 * threads)))

    def work(pending):
        state, counts, active, end = kd.empty_state(tree, cap), np.zeros(len(kd.COUNTERS), np.int64), 0, 0
        for lo in drain(pending):
            part = q.targets[lo:lo + size]
            if lo != end:
                active = int(q.earlier[part[0]])
                counts[kd.MERGES] += kd.activate_prefix(tree, state, active)
            active = kd.search(tree, state, active, q.t, q.xyz, q.earlier, q.skip, part, d, r_min, arc, table, use,
                               eta, parent, counts)
            end = lo + len(part)
        with lock:
            totals[:] += counts

    run_threads(range(0, n, size), threads, work)
    return totals


def scan_search(events, q, d, r_min, arc, threads, chunk, eta, parent, rule=None):
    n, size = len(q.targets), chunk or 1024
    x, y, z = (np.ascontiguousarray(events.xyz[:, k]) for k in range(3))
    rule = rule or scan.no_rule(len(q.t))
    totals, lock = np.zeros(2, np.int64), threading.Lock()

    def work(pending):
        counts = np.zeros(2, np.int64)
        for lo in drain(pending):
            scan.scan_vectorised(events.t, x, y, z, events.f, q.t, q.xyz, q.earlier, q.skip, rule, d, r_min, arc,
                                 q.targets[lo:lo + size], eta, parent, counts)
        with lock:
            totals[:] += counts

    run_threads(reversed(range(0, n, size)), threads, work)                 # longest chunks first
    return totals


def definition_search(events, q, d, r_min, arc, threads, chunk, eta, parent):
    n, size = len(q.targets), chunk or 256

    def work(pending):
        for lo in drain(pending):
            scan.scan_definition(events.t, events.xyz, events.f, q.t, q.xyz, q.earlier, q.skip, d, r_min, arc,
                                 q.targets[lo:lo + size], eta, parent)

    run_threads(reversed(range(0, n, size)), threads, work)


def array_bytes(*groups):
    return int(sum(a.nbytes for group in groups for a in group if isinstance(a, np.ndarray)))


def find_parents(time, latitude, longitude, magnitude, depth_km=None, *, queries=None, exclude=None, d=1.6, w=1.0,
                 r_min=0.0, tick_s=1e-6, method="index", threads=1, leaf=LEAF, cap=CAP, use=kd.FRONTIER, chunk=None):
    """Nearest-neighbour parent of every event.

    time        sorted; integer ticks are differenced exactly (default tick: one microsecond), floats are used as given
    magnitude   the weight of a parent is 10**(-w * magnitude)
    d           exponent of the distance, up to 3
    depth_km    omitted: epicentral great-circle distance; given: straight-line hypocentral distance
    r_min       smallest distance in metres; shorter ones (for example coincident hypocentres) are raised to it
    queries     optional (time, latitude, longitude[, depth_km]) of other events: find their best earlier event in the
                catalogue instead; ``exclude`` then gives, for each query, one catalogue index to ignore or -1
    method      "index", "scan" (vectorised, all earlier events) or "definition" (plain double loop)

    Returns the parent index (-1 without an earlier event), eta in s * m**d * 10**(-w m), and the lag and distance to
    the parent. Equal eta: smallest index.
    """
    if not 0 < d <= 3 or not r_min >= 0 or min(cap, leaf, threads, 1 if chunk is None else chunk) < 1:             # the bounds are proved for d <= 3
        raise ValueError("require 0 < d <= 3, r_min >= 0, and cap, leaf, threads and chunk >= 1")
    if method not in ("index", "scan", "definition"):
        raise ValueError(f"unknown method {method!r}")
    begin = clock.perf_counter()
    d, r_min, arc = float(d), float(r_min), depth_km is None
    events, origin = prepare(time, latitude, longitude, magnitude, w, depth_km)
    if queries is None:
        if exclude is not None:
            raise ValueError("exclude needs queries")
        q = self_queries(events)
    else:
        if (len(queries) == 3) != arc:
            raise ValueError("give depth for both the catalogue and the queries, or for neither")
        if (np.asarray(queries[0]).dtype.kind in "iu") != (np.asarray(time).dtype.kind in "iu"):
            raise ValueError("give integer ticks for both the catalogue and the queries, or for neither")
        t, xyz = _ticks(queries[0], origin), _located(*queries[1:])
        skip = np.full(len(t), -1, np.int64) if exclude is None else np.ascontiguousarray(exclude, dtype=np.int64)
        _checked(t, xyz, skip)
        earlier = np.searchsorted(events.t, t, "left").astype(np.int64)
        q = Queries(t, xyz, earlier, skip, np.argsort(earlier, kind="stable"))
    n = len(q.t)
    eta, parent, info = np.full(n, np.inf), np.full(n, -1, np.int64), {"method": method, "threads": threads}
    ready = clock.perf_counter()
    info["prepare_s"] = ready - begin
    if method == "index":
        table = lower_table(d, r_min, arc)
        tree = kd.build(events.t, events.xyz, events.f, leaf)
        built = clock.perf_counter()
        counts = tree_search(tree, q, d, r_min, arc, table, cap, use, threads, chunk, eta, parent)
        info.update(leaf=leaf, cap=cap, build_s=built - ready, **dict(zip(kd.COUNTERS, map(int, counts))),
                    index_bytes=array_bytes(tree[:-2]) + threads * array_bytes(kd.empty_state(tree, cap)))
        ready = built
    elif method == "scan":
        counts = scan_search(events, q, d, r_min, arc, threads, chunk, eta, parent)
        info.update(pairs=int(counts[0]), exact_evaluations=int(counts[1]))
    else:
        definition_search(events, q, d, r_min, arc, threads, chunk, eta, parent)
    end = clock.perf_counter()
    info["search_s"], info["total_s"] = end - ready, end - begin                          # without the lag and distance of the parents
    has = np.flatnonzero(parent >= 0)
    lag, distance = np.full(n, np.nan), np.full(n, np.nan)
    lag[has] = (q.t[has] - events.t[parent[has]]) * tick_s
    r = np.sqrt(((q.xyz[has] - events.xyz[parent[has]]) ** 2).sum(axis=1))
    distance[has] = np.maximum(RADIUS_M * (2.0 * np.arcsin(np.minimum(1.0, 0.5 * r)) if arc else r), r_min)
    return Parents(parent, eta * tick_s, lag, distance, info)


def log10_eta_years_km(eta, d):
    """log10 of eta in years * km**d, the unit of the usual thresholds (for example -5)."""
    with np.errstate(divide="ignore"):
        return np.log10(eta) - np.log10(YEAR_S) - 3.0 * d
