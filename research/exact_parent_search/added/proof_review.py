"""Added after the freeze (section 10 of the protocol): the examples of a review of the proof, inside the programs themselves.

    python proof_review.py --out ../results/added

A review of Online Resource 1 found sentences of the proof that are false, or not precise, for computed numbers, each with an example. This program runs the
examples through the functions that the study used, not through a copy of their formulas, and measures the errors that the corrected proof allows for:

hypocentres   two candidates at the antipodes, 10 and 5 km deep: a box made from the epicentres would exceed the distance; the boxes of the program do not;
table         no entry of the table exceeds the distance factor at the edges of its cells, where an inverted order of the library functions would show;
filter        the single-precision filter of the scan: the example in which the computed proximity is below the product with the chord, and the largest
              excess, in units of 2^-23 of a binary logarithm, over many pairs, against the 420 units that the proof allows and the margin of 2048;
strips        the example of an event much farther away than the edge of its strip, and the smallest difference left by the bound along a meridian;
merged pair   the example in which the bound falls by a little more than the factor of exact arithmetic, and the coverage of random lists;
weights       weights that grow with the magnitude, or that have nothing to do with it: every method against the definition.
"""
import argparse
import math
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "python")]
from common import environment, source_hashes, write_json                     # noqa: E402
from numba import njit                                                       # noqa: E402
from baselines import run as other, structures                               # noqa: E402
from exact_parent import find_parents, scan, tree as kd                      # noqa: E402
from exact_parent.arithmetic import CELLS, EMIN, RADIUS_M, SUB, cell, lower_table, positions, spatial_factor                                   # noqa: E402

LOG2_R, UNIT = math.log2(RADIUS_M), 2.0 ** 23
ALLOWED, MARGIN = 420.0, scan.GUARD


def same(a, b):
    return bool((a.parent == b.parent).all() and (a.eta == b.eta).all())


def hypocentres(rng):
    example = {}
    for depths in ((10.0, 5.0), (5.0, 10.0)):
        catalogue = np.array([0, 0, 1]), np.zeros(3), np.array([180.0, 180.0, 0.0]), np.zeros(3), np.array([*depths, 0.0])
        for method, leaf in (("definition", 1), ("scan", 1), ("index", 1), ("index", 2), ("index", 128)):
            got = find_parents(*catalogue, d=1.0, w=0.0, method=method, leaf=leaf, tick_s=1.0)
            example[f"{method}, leaf of {leaf}, depths {depths[0]:g} and {depths[1]:g} km"] = {"depth_of_the_parent_km": depths[int(got.parent[2])], "eta": float(got.eta[2])}
    xyz = positions(np.zeros(3), np.array([180.0, 180.0, 0.0]), np.array([10.0, 5.0, 0.0]))
    tree = kd.build(np.array([0.0, 0.0, 1.0]), xyz, np.ones(3), 1)
    gaps = {}
    for k in range(tree.first, len(tree.start)):
        for j in tree.order[tree.start[k]:tree.stop[k]]:
            if j < 2:
                gaps[f"candidate {j}"] = {"bound": float(kd.box_gap(tree.box, k, *xyz[2])), "squared_chord": float(((xyz[j] - xyz[2]) ** 2).sum()), "bound_with_epicentres": 4.0}
    runs = different = 0
    for case in range(60):                                                    # depths of the whole accepted range, near, coincident and antipodal epicentres
        n = 300
        t = np.sort(rng.integers(0, 10 ** 12 if case % 2 else 200, n))
        near, side = rng.uniform(0, 10.0 ** rng.uniform(-6, 1), (2, n)), rng.integers(0, 2, n)
        lat, lon = np.where(side, near[0], -near[0]), np.where(side, near[1], near[1] - 180.0)
        if case % 3 == 0:
            lat, lon = np.full(n, float(rng.uniform(-80, 80))), np.full(n, float(rng.uniform(-180, 180)))
        depth = rng.uniform(-100, 1000, n) if case % 4 else rng.choice([0.0, 5.0, 10.0, 700.0], n)
        catalogue = t, lat, lon, np.round(rng.exponential(0.43, n), 1), depth
        keywords = dict(d=float(rng.choice([0.5, 1.0, 1.6, 2.6, 3.0])), w=float(rng.choice([-1.0, 0.0, 0.5, 1.0])), r_min=float(rng.choice([0.0, 10.0])))
        truth = find_parents(*catalogue, method="definition", **keywords)
        for options in (dict(method="scan"), dict(leaf=1, cap=1), dict(leaf=2, cap=4), dict(leaf=32, cap=2), dict()):
            runs += 1
            different += not same(find_parents(*catalogue, **keywords, **options), truth)
    return {"example": example, "boxes": gaps, "random_catalogues": {"events": 300, "runs": runs, "runs_that_differ_from_the_definition": different}}


@njit
def over_the_table(table, c2, d, r_min, arc):
    exceeded, least = 0, np.inf
    for v in c2:
        low, top = table[cell(v)], spatial_factor(v, d, r_min, arc)
        exceeded += low > top
        if top > 0:
            least = min(least, (top - low) / top)
    return exceeded, least


def table_against_factor():
    edges = 2.0 ** np.repeat(np.arange(EMIN, 2), 1 << SUB) * np.tile(1 + np.arange(1 << SUB) / (1 << SUB), 2 - EMIN)
    edges = np.concatenate([edges, 4 * (1 + np.arange(4) / 64)])
    c2 = [np.array([0.0, 5e-324, 1e-300, 2.0 ** -1022, 4.0])]
    for steps in range(200):                                                  # the 200 numbers from every edge on: the left edge is the entry itself
        c2.append(edges)
        edges = np.nextafter(edges, 9)
    c2 = np.unique(np.concatenate(c2))
    body = {"squared_chords": len(c2), "cells": CELLS, "exceeded": 0, "smallest_relative_difference_in_units_of_2^-40": np.inf}
    for arc in (True, False):
        for d in (0.1, 0.5, 1.0, 1.6, 2.0, 2.3, 2.6, 3.0):
            for r_min in (0.0, 1e-90, 10.0):
                table = lower_table(d, r_min, arc)
                assert (np.diff(table) >= 0).all()
                exceeded, least = over_the_table(table, c2[c2 <= (4.0 if arc else 4.2)], d, r_min, arc)
                body["exceeded"] += int(exceeded)
                body["smallest_relative_difference_in_units_of_2^-40"] = min(body["smallest_relative_difference_in_units_of_2^-40"], least * 2.0 ** 40)
    return body


@njit
def proximities(lag, f, x, y, z, d, arc, c2, eta):
    for o in range(len(lag)):
        c2[o] = x[o] * x[o] + y[o] * y[o] + z[o] * z[o]
        eta[o] = lag[o] * f[o] * spatial_factor(c2[o], d, 0.0, arc)


def excess(lag, f, x, y, z, d, arc):
    """What the compiled filter adds, in units, to the value that corresponds to each computed proximity; candidates that are always evaluated are left out."""
    n, half = len(lag), np.float32(0.5 * d)
    single, g = np.empty(n, np.float32), np.empty(n, np.float32)
    low, c2, eta = np.empty(n, np.float32), np.empty(n), np.empty(n)
    scan.filter_block(0.0, 0.0, 0.0, 0.0, -lag, x, y, z, f, n, single, g, single.view(np.int32), g.view(np.int32), low, half)
    proximities(lag, f, x, y, z, d, arc, c2, eta)
    use = low != scan.ALWAYS
    value = UNIT * (np.log2(eta[use]) - d * LOG2_R + 127.0 * (1.0 + 0.5 * d))
    return low[use].astype(np.float64) - value, int(n - use.sum())


def filter_of_the_scan(rng, blocks):
    lag, f, x, y, z = (np.array([v]) for v in (2.0 ** 34 + 1, 1.0, 2.0 ** -30, 0.0, 0.0))
    c2, eta = np.empty(1), np.empty(1)
    proximities(lag, f, x, y, z, 1.0, True, c2, eta)
    chord = (2 ** 34 + 1) * int(RADIUS_M)                                     # times 2^-30, exactly
    below = chord - int(eta[0] * 2 ** 30)
    body = {"example": {"g": lag[0], "squared_chord": c2[0], "eta": eta[0], "product_with_the_chord_minus_eta_in_units_of_2^-30": below,
                        "excess_in_units": float(excess(lag, f, x, y, z, 1.0, True)[0][0])}}
    largest, pairs, always, worst = -np.inf, 0, 0, None
    n = 1 << 16
    for block in range(blocks):
        d = float(rng.choice([1.0, 1.3, 1.6, 2.0, 2.3, 2.6, 3.0])) if block % 3 else float(rng.uniform(0.05, 3.0))
        arc = bool(block % 5)
        lag = np.maximum(1.0, np.floor(2.0 ** rng.uniform(0, 53, n)))
        f = 10.0 ** rng.uniform(-12, 4, n)
        c = 2.0 ** rng.uniform(-120, 2.0, n)
        if block % 2:                                                         # just above a power of two the bits give the logarithm itself
            c = 2.0 ** rng.integers(-120, 3, n) * (1 + 2.0 ** rng.uniform(-24, -12, n))
            f = 2.0 ** rng.integers(-40, 60, n) * (1 + 2.0 ** rng.uniform(-24, -12, n)) / lag
        if block % 7 == 0:                                                    # beyond the antipodes, where the argument of the arc sine is cut
            c = rng.uniform(3.9, 4.2, n)
        part = np.abs(rng.normal(size=(3, n))) + 1e-3
        part *= np.sqrt(c / (part ** 2).sum(axis=0))
        over, skipped = excess(lag, f, part[0], part[1], part[2], d, arc)
        pairs, always = pairs + n - skipped, always + skipped
        if len(over) and over.max() > largest:
            largest, worst = float(over.max()), {"d": d, "great_circle": arc}
    body["largest_excess"] = {"units": largest, "pairs": pairs, "always_evaluated": always, **worst}
    body["allowed_by_the_proof"], body["margin"] = ALLOWED, MARGIN
    return body


@njit
def along_a_meridian(lat, lat_edge, xyz, edge, least):
    """Pairs in which the bound exceeds the computed squared chord, and the smallest difference between them."""
    wrong = 0
    south = np.empty((1, 2))
    for o in range(len(lat)):
        x, y, z = xyz[o]
        south[0, 0], south[0, 1] = math.sqrt(edge[o, 0] ** 2 + edge[o, 1] ** 2), edge[o, 2]
        low = structures._edge_gap(south, 0, math.sqrt(x * x + y * y), z)
        dx, dy, dz = edge[o, 0] - x, edge[o, 1] - y, edge[o, 2] - z
        c2 = dx * dx + dy * dy + dz * dz
        wrong += low > c2
        least = min(least, c2 - low)
    return wrong, least


def strips(rng):
    lat, lon = np.array([-math.degrees(2.0 ** -30), 0.0, 0.0]), np.array([0.0, 180.0, 0.0])
    p = positions(lat, lon)
    edge = np.array([[math.sqrt(p[2, 0] ** 2 + p[2, 1] ** 2), p[2, 2]]])
    low = structures._edge_gap(edge, 0, math.sqrt(p[0, 0] ** 2 + p[0, 1] ** 2), p[0, 2])
    c2 = float(((p[1] - p[0]) ** 2).sum())
    body = {"example": {"bound": float(low), "squared_chord": c2}, "pairs": 0, "bound_above_the_chord": 0}
    least = np.inf
    for block in range(60):                                                   # same meridian: the only place where the bound is close
        n = 1 << 16
        a = rng.uniform(-90, 90, n) if block % 3 else 90 - 10.0 ** rng.uniform(-15, 0, n)
        b = np.clip(a + rng.choice([-1, 1], n) * 10.0 ** rng.uniform(-16, 1, n), -90, 90)
        along = rng.uniform(-180, 180, n)
        wrong, least = along_a_meridian(a, b, positions(a, along), positions(b, along), least)
        body["pairs"] += n
        body["bound_above_the_chord"] += int(wrong)
    body["smallest_difference"] = float(least)
    return body


@njit
def cover(t, f, cap, lags):
    """Random lists: how many times a bound of the list exceeds a weighted lag of one of its events."""
    state = kd.State(np.empty((1, cap)), np.empty((1, cap)), np.zeros(1, np.int64), np.zeros(1, np.int64))
    wrong = tested = 0
    for s in range(len(t)):
        kd.insert(state, 0, t[s], f[s])
        for lag in lags:
            now = t[s] + lag
            low = kd.time_magnitude_bound(state, 0, now, kd.FRONTIER, 0.0)
            for j in range(s + 1):
                tested += 1
                wrong += low > (now - t[j]) * f[j]
    return wrong, tested


def merged_pair(rng):
    state = kd.State(np.empty((1, 1)), np.empty((1, 1)), np.zeros(1, np.int64), np.zeros(1, np.int64))
    kd.insert(state, 0, 0.0, 0.1)
    before = min(3.0 * 0.1, 1.0 * 1.0)
    kd.insert(state, 0, 2.0, 1.0)
    after = kd.time_magnitude_bound(state, 0, 3.0, kd.FRONTIER, 0.0)
    wrong = tested = 0
    for case in range(400):
        n = 60
        t = np.sort(rng.integers(0, 10 ** int(rng.integers(1, 13)), n)).astype(np.float64)
        f = 10.0 ** rng.uniform(-9, 3, n) if case % 2 else 10.0 ** -np.round(rng.exponential(0.43, n), 1)
        a, b = cover(t, f, int(rng.integers(1, 7)), np.array([1.0, 2.0, 1e3, 1e9]))
        wrong, tested = wrong + int(a), tested + int(b)
    return {"example": {"bound_before": before, "bound_after": float(after), "quotient": before / float(after)}, "comparisons": tested, "bound_above_a_weighted_lag": wrong}


def weights(rng):
    runs = different = 0
    for case in range(12):
        n = 400
        catalogue = np.sort(rng.integers(0, 10 ** 13, n)), rng.uniform(30, 38, n), rng.uniform(-122, -113, n), np.round(rng.uniform(-1, 7, n), 1)
        for w in (-1.0, -0.3):
            truth = find_parents(*catalogue, method="definition", w=w, r_min=10.0)
            for got in (find_parents(*catalogue, w=w, r_min=10.0, method="scan"), find_parents(*catalogue, w=w, r_min=10.0, leaf=4, cap=1),
                        find_parents(*catalogue, w=w, r_min=10.0, leaf=4), *(other.find_parents(name, *catalogue, w=w, r_min=10.0) for name in ("strips", "forest", "bands"))):
                runs += 1
                different += not same(got, truth)
    g, p, f = 3.0, 0.3, 0.1
    return {"weights_that_grow_with_the_magnitude": {"runs": runs, "runs_that_differ_from_the_definition": different},
            "order_of_the_products": {"(G P) f": g * p * f, "(G f) P": g * f * p}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--blocks", type=int, default=600, help="blocks of 65,536 pairs for the filter")
    options = parser.parse_args()
    rng, body = np.random.default_rng(20261225), {}
    for name, part in (("hypocentres", lambda: hypocentres(rng)), ("table", table_against_factor), ("filter", lambda: filter_of_the_scan(rng, options.blocks)),
                       ("strips", lambda: strips(rng)), ("merged_pair", lambda: merged_pair(rng)), ("weights", lambda: weights(rng))):
        body[name] = part()
        print(name, body[name], flush=True)
    body["all_hold"] = bool(body["hypocentres"]["random_catalogues"]["runs_that_differ_from_the_definition"] == 0
                            and all(row["depth_of_the_parent_km"] == 10.0 for row in body["hypocentres"]["example"].values())
                            and body["table"]["exceeded"] == 0 and body["filter"]["largest_excess"]["units"] < ALLOWED
                            and body["strips"]["bound_above_the_chord"] == 0 and body["merged_pair"]["bound_above_a_weighted_lag"] == 0
                            and body["weights"]["weights_that_grow_with_the_magnitude"]["runs_that_differ_from_the_definition"] == 0)
    write_json(options.out / "proof_review.json", {**body, "environment": environment(), "sources": source_hashes()})
    print("everything holds:", body["all_hold"])


if __name__ == "__main__":
    main()
