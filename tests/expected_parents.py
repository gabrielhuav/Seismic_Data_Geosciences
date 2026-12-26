"""Compute the reference cases for the Parents and families example in Online Resource 4.
This runs the study's Python code on the four original North American catalogues.

    python -B tests/expected_parents.py [--study research/exact_parent_search] [--check]

Complete searches read every earlier event (method "scan", without an index). The limits are the same scan with a first admissible event for every
query and a largest chord. Threshold, families and types come from exact_parent/clusters.py. Only the four older catalogues.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DIST, OUT = ROOT / "system/dist", ROOT / "tests/expected_parents.json"
DAY, TICK = 86_400_000, 1e-3                                     # times in milliseconds
USUAL = {"min_magnitude": None, "d": 1.6, "w": 1.0, "r_min": 10.0, "km": 100.0, "days": 365.0, "threshold": None}
CASES = {
    "usgs-na-2020-2025": [{}, {"km": 50.0, "days": 30.0}, {"km": 500.0, "days": 3650.0}],
    "usgs-mx-historical": [{}, {"km": 20.0, "days": 7300.0}, {"km": 200.0, "days": 30.0}],
    "nrcan-ca-historical": [{}, {"km": 20.0, "days": 30.0}, {"km": 500.0, "days": 7300.0}, {"km": 20100.0}, {"days": 50000.0}, {"threshold": -4.0},
                            {"d": 1.3, "w": 0.8, "r_min": 1000.0, "km": 200.0, "days": 3650.0}, {"w": 0.0, "r_min": 0.0, "km": 50.0},
                            {"min_magnitude": 4.5, "km": 50.0, "days": 3650.0}],
    "ssn-mx-historical": [{}, {"km": 500.0, "days": 7300.0}],
}
SOURCES = ["python/exact_parent/api.py", "python/exact_parent/arithmetic.py", "python/exact_parent/clusters.py", "python/exact_parent/scan.py", "experiments/audit.py"]


def load(name: str) -> tuple:
    """Time, latitude, longitude and magnitude in order of time; events of the same time keep the order of the catalogue."""
    entry = next(c for c in json.loads((DIST / "data/catalogs.json").read_text(encoding="utf-8"))["catalogs"] if c["id"] == name)
    pack = json.loads((DIST / entry["events_url"]).read_text(encoding="utf-8"))
    time, *others = (pack["fields"].index(key) for key in ("time", "latitude", "longitude", "mag"))
    rows = [row for row in pack["rows"] if row[others[-1]] is not None]
    t = np.array([np.datetime64(row[time].rstrip("Z"), "ms").astype(np.int64) for row in rows], dtype=np.int64)
    order = np.argsort(t, kind="stable")
    return (t[order], *(np.array([row[k] for row in rows], dtype=np.float64)[order] for k in others))


def broken(root_a, root_b) -> int:
    """The function of experiments/audit.py. It is written again because that file prepares its own environment when it is imported."""
    n = len(root_a)
    size_a, size_b = np.bincount(root_a, minlength=n), np.bincount(root_b, minlength=n)
    same = root_b == root_b[root_a]
    together = np.bincount(root_a, weights=~same, minlength=n) == 0
    family = np.flatnonzero(size_a > 1)
    return int((~(together[family] & (size_b[root_b[family]] == size_a[family]))).sum())


def cases(name: str, study) -> list[dict]:
    whole, found = load(name), {}
    names = {"strong_links": "strong_links", "families": "families", "single_events": "singles", "largest_family": "largest_family", "foreshocks": "foreshocks", "aftershocks": "aftershocks"}
    for case in ({**USUAL, **change} for change in CASES[name]):
        least, d, w, r_min, km, days, threshold = case.values()
        catalogue = whole if least is None else tuple(column[whole[3] >= least] for column in whole)
        n, magnitude = len(catalogue[0]), catalogue[3]
        if (least, d, w, r_min) not in found:
            search = {floor: study.find_parents(*catalogue, d=d, w=w, r_min=floor, tick_s=TICK, method="scan", threads=2) for floor in {r_min, 0.0}}
            found[least, d, w, r_min] = search[r_min], study.two_normals(study.log10_eta_years_km(search[0.0].eta, d))
        full, fit = found[least, d, w, r_min]
        events, _ = study.prepare(*catalogue, w)
        far = (2 * np.sin(km * 1000 / study.RADIUS_M / 2)) ** 2 if km * 1000 < np.pi * study.RADIUS_M else np.inf
        rule = study.scan.no_rule(n)._replace(oldest=np.searchsorted(events.t, events.t - days * DAY, "left").astype(np.int64), c2_max=far)
        eta, parent = np.full(n, np.inf), np.full(n, -1, np.int64)
        study.scan_search(events, study.self_queries(events), d, r_min, True, 2, None, eta, parent, rule)
        level = threshold if threshold is not None else fit["crossing"] if fit["crossing"] is not None else -5.0
        a, strong_a, root_a, kind_a, _ = study.summary(full.parent, study.log10_eta_years_km(full.eta, d), magnitude, level)
        b, strong_b, root_b, kind_b, _ = study.summary(parent, study.log10_eta_years_km(eta * TICK, d), magnitude, level)
        linked, changed, j = full.parent >= 0, parent != full.parent, np.maximum(full.parent, 0)
        outside = linked & (((events.xyz - events.xyz[j]) ** 2).sum(axis=1) > far), linked & (catalogue[0] - catalogue[0][j] > days * DAY)
        yield {"catalogue": name, **case, "events": n, "fit": {key: fit[key] for key in ("mean", "sigma", "weight", "crossing")},
               "complete": {key: a[own] for key, own in names.items()}, "limited": {key: b[own] for key, own in names.items()},
               "changes": {"parents": int(changed.sum()), "without_parent": int((linked & (parent < 0)).sum()), "strong_links_lost": int((strong_a & ~strong_b).sum()),
                           "strong_links_replaced": int((strong_a & strong_b & changed).sum()), "types": int((kind_a != kind_b).sum()), "families_broken": broken(root_a, root_b)},
               "reasons": {"distance": int((outside[0] & ~outside[1]).sum()), "time": int((outside[1] & ~outside[0]).sum()), "both": int((outside[0] & outside[1]).sum())}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--study", type=Path, default=ROOT / "research/exact_parent_search")
    parser.add_argument("--check", action="store_true", help="compute again and compare; do not write")
    args = parser.parse_args()
    sys.path.insert(0, str(args.study / "python"))
    from exact_parent import api, clusters
    for name in ("summary", "two_normals"):
        setattr(api, name, getattr(clusters, name))
    lines = [json.dumps(case) for name in CASES for case in cases(name, api)]
    sources = {name: hashlib.sha256((args.study / name).read_bytes()).hexdigest() for name in SOURCES}
    text = '{"script":"tests/expected_parents.py",\n"study":%s,\n"cases":[\n%s\n]}\n' % (json.dumps(sources), ",\n".join(lines))
    if args.check:
        if json.loads(OUT.read_text(encoding="utf-8")) != json.loads(text):
            raise SystemExit("FAIL: tests/expected_parents.json is not what the study gives")
        print("PASS: tests/expected_parents.json is what the study gives")
    else:
        OUT.write_text(text, encoding="utf-8", newline="\n")
        print(f"{len(lines)} cases written")


if __name__ == "__main__":
    main()
