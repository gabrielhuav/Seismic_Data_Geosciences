"""The engines published earlier with this project against the new one, on the nine frozen cohorts of the repository (question Q1).

    python published_engines.py --out <folder>

The published engines (Python and JavaScript, release 2026.11.19-r3) compute the distance with an arccosine and times in fractional
years; the new one uses the chord and integer microseconds. Parents may therefore differ when two candidates are nearly equal.
For every difference the script reports how far apart the two candidates are under the new arithmetic.
"""
import argparse
import datetime as dt
import importlib.util
import json
import pathlib
import subprocess
import sys
import types

import numpy as np

from common import HERE, REPO, environment, source_hashes, write_json
from exact_parent import find_parents
from exact_parent.api import prepare
from exact_parent.arithmetic import spatial_factor

DATA = REPO / "system" / "dist" / "sequences" / "data"
PUBLISHED_PYTHON = REPO / "research/sequences/source_layout/outputs/claude_response_2026-11-16/index/spherical_weighted_v2.py"
PUBLISHED_JAVASCRIPT = REPO / "system/dist/sequences/nearest-parent.js"
EPOCH = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)


def microseconds(text):
    delta = dt.datetime.fromisoformat(text.replace("Z", "+00:00")) - EPOCH
    return (delta.days * 86_400 + delta.seconds) * 1_000_000 + delta.microseconds


def proximity(events, i, j, d):
    c2 = float(((events.xyz[j] - events.xyz[i]) ** 2).sum())
    return float((events.t[i] - events.t[j]) * events.f[j] * spatial_factor(c2, d, 0.0, True)), c2


def differences(events, new, old, d):
    rows = np.flatnonzero(new != old)
    gaps = []
    for i in rows:
        if new[i] < 0 or old[i] < 0:
            gaps.append(float("inf"))
            continue
        (a, c2_a), (b, c2_b) = proximity(events, i, new[i], d), proximity(events, i, old[i], d)
        gaps.append(b / a - 1 if a > 0 else float("inf") if b > 0 else 0.0)
    return {"different_parents": len(rows), "relative_excess_of_the_published_parent": {
        "largest": max(gaps, default=None), "values": [round(g, 12) for g in gaps[:50]]}, "events": rows[:50].tolist()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    unused = types.ModuleType("bruces_reference")                # the sealed file takes only numpy from this module, which needs a library
    unused.np, unused.source_versions = np, dict                 # that is not installed here; the search itself runs unmodified
    sys.modules["bruces_reference"] = unused
    spec = importlib.util.spec_from_file_location("sealed", PUBLISHED_PYTHON)
    sealed = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sealed)
    body = {"label": "observed, repository", "cohorts": [], "environment": environment(), "sources": source_hashes()}
    for path in sorted(DATA.glob("inputs_*.json")):
        file = json.loads(path.read_text(encoding="utf-8"))
        d, w = file["parameters"]["d"], file["parameters"]["w"]
        for source, rows in file["sources"].items():
            t = np.array([microseconds(r["time_utc"]) for r in rows])
            years, lat, lon, mag = (np.array([r[k] for r in rows], dtype=np.float64) for k in ("t_year", "latitude", "longitude", "magnitude"))
            new = find_parents(t, lat, lon, mag, d=d, w=w)
            truth = find_parents(t, lat, lon, mag, d=d, w=w, method="scan", threads=6)
            python = sealed.run_arrays(years, lat, lon, mag, d=d, w=w, backend="kd")
            script = json.loads(subprocess.run(["node", str(HERE / "published_engines.cjs"), str(path), source], capture_output=True,
                                               text=True, check=True).stdout)
            events, _ = prepare(t, lat, lon, mag, w)
            row = {"cohort": f"{source} {path.stem[7:].replace('_', '.')}", "events": len(rows),
                   "index_equals_scan": bool((new.parent == truth.parent).all() and (new.eta == truth.eta).all()),
                   "published_python": differences(events, new.parent, np.asarray(python["parent_index"]), d),
                   "published_javascript": differences(events, new.parent, np.asarray(script["parent"]), d),
                   "seconds": {"new": new.info["total_s"], "published_javascript": script["ms"] / 1000}}
            body["cohorts"].append(row)
            print(row["cohort"], len(rows), row["index_equals_scan"], row["published_python"]["different_parents"],
                  row["published_javascript"]["different_parents"], row["seconds"], flush=True)
            if not row["index_equals_scan"]:
                raise SystemExit(f"{row['cohort']}: the index differs from the scan; stop (protocol, Q1)")
    write_json(options.out / "published-engines.json", body)


if __name__ == "__main__":
    main()
