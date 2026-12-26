"""Counts published by Zaliapin and Ben-Zion (2013, parts I and II) against the exact parents of the same catalogue.

    python published_counts.py --out <folder>

Input: scsn-hs2011 (Hauksson, Yang and Shearer, 1981-2011), whose numbers of events with m >= 2, 3 and 4 and in every magnitude
class are those of the papers. Settings of the papers: epicentres, b = 1, d = 1.6, years and kilometres, eta0 = 1e-5, a parent
strictly earlier than its child. They state no rule for coincident epicentres; the main run admits eta = 0. A published number
counts as reproduced only if the computed one is equal to it, to its printed decimals.
"""
import argparse
import pathlib

import numpy as np

from common import environment, load, source_hashes, take, write_json
from exact_parent import find_parents
from exact_parent.api import log10_eta_years_km
from exact_parent.clusters import AFTERSHOCK, FORESHOCK, MAINSHOCK, TYPES, depths, summary

ETA0 = -5.0
CLASSES = ((2, 3), (3, 4), (4, 5), (5, 6), (6, 10))
TYPE_ORDER = ("single", "mainshock", "aftershock", "foreshock")                              # columns of Table 1 of part I
PUBLISHED = {
    "m2": {"events": 111_981, "single": 34_836, "mainshock": 6_557, "aftershock": 62_441, "foreshock": 8_147,
           "classes": [[32_376, 4_392, 55_682, 7_426], [2_379, 1_794, 6_115, 671], [80, 312, 596, 47], [1, 48, 47, 2], [0, 11, 1, 1]],
           "childless_all_links": 0.663, "childless_strong_links": 0.761, "childless_in_families": 0.713,
           "families_of_10_below_7": 489},
    # 685 + 461 = 1146: the paper seems to count the first event, which has no parent, among the strong links; 773 - 89 = 684
    "m4": {"events": 1_146, "single": 373, "families": 89, "in_families": 773, "strong_links": 685, "weak_links": 461, "largest_family": 166}}
# name: (cutoff, latitude, longitude, magnitude, published values); the last four come from the auxiliary material of part II
SEQUENCES = {
    "Landers": (2, 34.2, -116.4, 7.3, {"events": 14_622, "leaves": 10_311, "mean_leaf_depth": 11.6}),
    "Hector Mine": (2, 34.6, -116.3, 7.1, {"events": 5_689, "leaves": 4_630, "mean_leaf_depth": 6.0}),
    "El Mayor-Cucapah": (2, 32.3, -115.3, 7.2, {"events": 7_495, "leaves": 5_724, "mean_leaf_depth": 9.2}),
    "Salton trough": (2, 33.0875, -115.6195, 5.75, {"events": 315, "foreshocks": 81, "aftershocks": 233}),
    "San Gabriel": (2, 34.1380, -117.7082, 5.51, {"events": 400, "foreshocks": 3, "aftershocks": 396}),
    "Coso": (4, 35.7360, -117.7558, 5.12, {"events": 5, "mean_leaf_depth": 4.0}),
    "San Bernardino": (4, 34.3074, -116.8437, 4.99, {"events": 8, "mean_leaf_depth": 1.17}),
    "Salton trough, m >= 3": (3, 33.0875, -115.6195, 5.75, {"events": 31, "foreshocks": 12, "aftershocks": 18}),
    "San Gabriel, m >= 3": (3, 34.1380, -117.7082, 5.51, {"events": 34, "foreshocks": 1}),
    "Salton trough, m >= 4": (4, 33.0875, -115.6195, 5.75, {"events": 1}),
    "San Gabriel, m >= 4": (4, 34.1380, -117.7082, 5.51, {"events": 6, "foreshocks": 1})}


def beside(computed, published):
    """Every published number with the computed one, tables cell by cell; a share or a mean is compared at its printed decimals."""
    body = {}
    for name, want in published.items():
        got = computed[name]
        if isinstance(want, list):
            body.update(beside({f"{name}.{i}": v for i, v in enumerate(got)}, {f"{name}.{i}": v for i, v in enumerate(want)}))
        else:
            equal = got == want if not isinstance(want, float) else f"{got:.{len(str(want).split('.')[1])}f}" == str(want)
            body[name] = {"published": want, "computed": got, "equal": equal}
    return body


def analyse(catalogue, cutoff, r_min):
    c = take(catalogue, catalogue[3] >= cutoff - 1e-9)
    got = find_parents(*c, r_min=r_min, threads=1)
    totals, strong, root, kind, main = summary(got.parent, log10_eta_years_km(got.eta, 1.6), c[3], ETA0)
    n = len(c[0])
    children_all = np.bincount(got.parent[got.parent >= 0], minlength=n)
    children_strong = np.bincount(got.parent[strong], minlength=n)
    size, depth = np.bincount(root, minlength=n), depths(got.parent, strong)
    kinds = [TYPES.index(name) for name in TYPE_ORDER]
    body = {"cutoff": cutoff, "floor_m": r_min, "summary": totals, "zero_eta": int((got.eta == 0).sum()),
            "classes": [[int(((kind == k) & (c[3] >= lo - 1e-9) & (c[3] < hi - 1e-9)).sum()) for k in kinds] for lo, hi in CLASSES],
            "childless_all_links": float((children_all == 0).mean()), "childless_strong_links": float((children_strong == 0).mean()),
            "childless_in_families": float((children_strong[strong] == 0).mean()),       # without singles and first events of families
            "families_of_10_below_7": int(((kind == MAINSHOCK) & (size[root] >= 10) & (c[3] < 7 - 1e-9)).sum()), "sequences": {}}
    for name, (level, lat, lon, magnitude, published) in SEQUENCES.items():
        if level != cutoff:
            continue
        near = np.flatnonzero((np.abs(c[1] - lat) < 0.35) & (np.abs(c[2] - lon) < 0.35) & (np.abs(c[3] - magnitude) < 0.15))
        i = near[np.argmin(np.hypot(c[1][near] - lat, c[2][near] - lon))]
        member = root == root[i]
        leaf = member & (children_strong == 0)
        body["sequences"][name] = {
            "event": {"latitude": float(c[1][i]), "longitude": float(c[2][i]), "magnitude": float(c[3][i])},
            "is_mainshock": bool(main[i] == i), "events": int(member.sum()), "leaves": int(leaf.sum()),
            "mean_leaf_depth": float(depth[leaf].mean()), "foreshocks": int((member & (kind == FORESHOCK)).sum()),
            "aftershocks": int((member & (kind == AFTERSHOCK)).sum())}
        body["sequences"][name]["comparison"] = beside(body["sequences"][name], published)
    if f"m{cutoff}" in PUBLISHED:
        body["comparison"] = beside({**body, "events": n, "single": totals["singles"], "mainshock": totals["families"], "families": totals["families"],
                                     "aftershock": totals["aftershocks"], "foreshock": totals["foreshocks"], "in_families": n - totals["singles"],
                                     "strong_links": totals["strong_links"], "weak_links": n - 1 - totals["strong_links"], "largest_family": totals["largest_family"]}, PUBLISHED[f"m{cutoff}"])
    return body


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    catalogue = load("scsn-hs2011")
    body = {"label": "observed, external", "published": PUBLISHED, "type_order": TYPE_ORDER, "class_edges": CLASSES,
            "runs": [analyse(catalogue, cutoff, r_min) for cutoff in (2, 3, 4) for r_min in (0.0, 10.0)],
            "environment": environment(), "sources": source_hashes()}
    write_json(options.out / "published-counts.json", body)
    for run in body["runs"]:
        for title, comparison in (("all", run.get("comparison", {})), *((name, s["comparison"]) for name, s in run["sequences"].items())):
            for field, c in comparison.items():
                print(f"m >= {run['cutoff']}, floor {run['floor_m']:g} m | {title} | {field}: published {c['published']}, computed {c['computed']}"
                      f"{'' if c['equal'] else ' DIFFERENT'}")


if __name__ == "__main__":
    main()
