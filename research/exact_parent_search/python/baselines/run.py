"""Uniform call for the alternative structures; same input and output as ``exact_parent.find_parents``."""
import time as clock

import numpy as np

from exact_parent import tree as kd
from exact_parent.api import Parents, array_bytes, definition_search, prepare, run_threads, drain, self_queries, tree_search
from exact_parent.arithmetic import lower_table

from . import structures

# options chosen on the development catalogues for w = 1, with the rule of the protocol
DEFAULTS = {
    "strips": {"factor": 1.0, "running": False, "stop_outward": False},     # factor * sqrt(events) strips; as published
    "forest": {"base": 128, "leaf": 32, "cap": 2},
    "bands": {"width": 2.0, "leaf": 128, "cap": 1},
    "spacetime": {"leaf": 64, "time_scale": 1.0, "magnitude_scale": 0.0},
}


def find_parents(structure, time, latitude, longitude, magnitude, *, d=1.6, w=1.0, r_min=0.0, tick_s=1e-6, threads=1,
                 targets=None, **options):
    options = {**DEFAULTS[structure], **options}
    if not len(time):
        raise ValueError("no events")
    begin = clock.perf_counter()
    events, _ = prepare(time, latitude, longitude, magnitude, w)
    t, xyz, f = events
    q, n = self_queries(events), len(t)
    wanted = q.targets if targets is None else np.asarray(targets, dtype=np.int64)
    d, r_min, table = float(d), float(r_min), lower_table(float(d), float(r_min), True)
    eta, parent, counts = np.full(n, np.inf), np.full(n, -1, np.int64), np.zeros(3, np.int64)
    ready = clock.perf_counter()
    if structure == "strips":
        count = max(1, min(n, int(np.ceil(options["factor"] * np.sqrt(n)))))
        strips = structures.strips_build(t, xyz, f, np.asarray(latitude, dtype=np.float64), count, options["running"])
        built = clock.perf_counter()
        size = max(1, len(wanted)) if threads == 1 else max(1024, len(wanted) // (8 * threads))

        def work(pending):
            mine = np.zeros(3, np.int64)
            for hi in drain(pending):
                structures.strips_search(t, xyz, f, q.earlier, d, r_min, table, strips, options["stop_outward"],
                                         wanted[max(0, hi - size):hi][::-1].copy(), eta, parent, mine)
            counts[:] += mine

        run_threads(range(len(wanted), 0, -size), threads, work)
        used = array_bytes(strips)
    elif structure == "forest":
        base, leaf, cap = options["base"], options["leaf"], options["cap"]
        if base & (base - 1) or leaf & (leaf - 1) or leaf > base:
            raise ValueError("base and leaf must be powers of two with leaf <= base")
        many, state, depth, node_at, tail = structures.forest_build(t, xyz, f, base, leaf, cap)
        built = clock.perf_counter()
        size = max(1, len(wanted)) if threads == 1 else max(1024, len(wanted) // (8 * threads))

        def work(pending):
            mine = np.zeros(3, np.int64)
            for lo in drain(pending):
                structures.forest_search(t, xyz, f, q.earlier, d, r_min, table, many, state, depth, node_at, tail, base,
                                         wanted[lo:lo + size], eta, parent, mine)
            counts[:] += mine

        run_threads(range(0, len(wanted), size), threads, work)
        used = array_bytes(many, state, tail)
    elif structure == "bands":
        if threads != 1 or targets is not None:
            raise ValueError("bands: one thread and all targets only")
        band = np.floor((np.asarray(magnitude) - np.min(magnitude)) / options["width"] + 1e-9).astype(np.int64)
        kinds, band = np.unique(band, return_inverse=True)
        many, node_at, first, leaf_of = structures.bands_build(t, xyz, f, band.astype(np.int64), len(kinds), options["leaf"])
        built = clock.perf_counter()
        structures.bands_search(t, xyz, f, q.earlier, d, r_min, table, many, node_at, first, leaf_of, band.astype(np.int64),
                                options["cap"], eta, parent, counts)
        used = array_bytes(many, (leaf_of, band)) + len(many.start) * (16 * options["cap"] + 16)
    elif structure == "spacetime":
        tree = structures.spacetime_build(t, xyz, f, np.asarray(magnitude, dtype=np.float64), options["leaf"],
                                          float(options["time_scale"]), float(options["magnitude_scale"]))
        built = clock.perf_counter()
        structures.spacetime_search(t, xyz, f, q.earlier, d, r_min, table, tree, wanted, eta, parent, counts)
        used = array_bytes(tree)
    else:
        raise ValueError(f"unknown structure {structure!r}")
    end = clock.perf_counter()
    info = {"method": structure, "threads": threads, **options, "prepare_s": ready - begin, "build_s": built - ready,
            "search_s": end - built, "total_s": end - begin, "index_bytes": used,
            **dict(zip(structures.COUNTERS, map(int, counts)))}
    return Parents(parent, eta * tick_s, None, None, info)


def ablation(time, latitude, longitude, magnitude, use, *, cap, leaf, targets, d=1.6, w=1.0, r_min=0.0, tick_s=1e-6):
    """The tree of the article with a poorer node bound (``kd.SPACE``, ``kd.SPACE_TIME``, ``kd.SPACE_MAGNITUDE``)."""
    start = clock.perf_counter()
    events, _ = prepare(time, latitude, longitude, magnitude, w)
    q, n = self_queries(events)._replace(targets=np.asarray(targets, dtype=np.int64)), len(events.t)
    table, tree = lower_table(float(d), float(r_min), True), kd.build(*events, leaf)
    eta, parent = np.full(n, np.inf), np.full(n, -1, np.int64)
    begin = clock.perf_counter()
    counts = tree_search(tree, q, float(d), float(r_min), True, table, cap, use, 1, None, eta, parent)
    end = clock.perf_counter()
    tree_search(tree, q._replace(targets=q.targets[-1:]), float(d), float(r_min), True, table, cap, use, 1, None, eta.copy(), parent.copy())
    activate = clock.perf_counter() - end                      # the events enter the tree once, whatever the number of queries
    info = {"use": use, "leaf": leaf, "cap": cap, "targets": len(q.targets), "activate_s": activate, "search_s": end - begin - activate, "total_s": end - start,
            **dict(zip(kd.COUNTERS, map(int, counts)))}
    return Parents(parent, eta * tick_s, None, None, info)
