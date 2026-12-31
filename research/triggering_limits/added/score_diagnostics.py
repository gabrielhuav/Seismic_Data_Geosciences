"""Post hoc diagnostics of scores and fits. Read the archived draws without refitting."""
import json
import argparse
from collections import defaultdict
from math import fsum, sqrt
from pathlib import Path
from statistics import mean, stdev

LIMIT = "300 days, matched"


def records(folder, n):
    paths = sorted(folder.glob("*.json"))
    if len(paths) != n:
        raise ValueError(f"{folder}: expected {n} files, found {len(paths)}")
    for path in paths:
        yield json.loads(path.read_text(encoding="utf-8"))


def grouped(folder, law="world"):
    groups = defaultdict(list)
    for row in records(folder, 200):
        groups[row["catalogue"], row[law]].append(row)
    if len(groups) != 10 or any(len(cell) != 20 for cell in groups.values()):
        raise ValueError(f"expected five catalogues by two laws by 20 draws in {folder}")
    return groups


def block_gain(row):
    later = row["later"]
    limited = later["laws"][LIMIT]
    if not (later["sound"] and limited["sound"]):
        raise ValueError("invalid calibration score")
    terms = [d + a - b for d, a, b in zip(limited["log_ratio_by_block"], later["expected_complete_by_block"],
                                         limited["expected_limited_by_block"], strict=True)]
    if len(terms) != 20:
        raise ValueError("expected 20 blocks")
    return fsum(terms), sqrt(20) * stdev(terms)


def diagnostics(model):
    """G uses fitted rates. Units of the change in share are per cent of the complete fit."""
    model = Path(model)
    results = model / "results"
    extra = results / "added"
    data = {}
    for key, cell in grouped(extra / "control").items():
        rows = [a["tests"]["with the background chosen"] for a in cell]
        if not all(s["sound"] and s["laws"][LIMIT]["sound"] for s in rows):
            raise ValueError(f"invalid control score in {key}")
        item = data[" / ".join(key)] = {}
        for law in (LIMIT, "1000 days, matched", "100 km, matched"):
            tests = [r["laws"][law] for r in rows]
            if not all(t["sound"] for t in tests):
                raise ValueError(f"invalid score in {key}, {law}")
            item[law] = stdev(t["gain"] for t in tests) / mean(t["error"] for t in tests)
        ratios = [a["expected_without_an_end"] / a["later_events"] for a in rows]
        item["ratio_range"] = [min(ratios), max(ratios)]
    for key, cell in grouped(extra / "chance").items():
        if any(not a["limits"][LIMIT]["sound"] for a in cell):
            raise ValueError(f"invalid fit in {key}")
        data[" / ".join(key)]["rise_sd"] = stdev(a["limits"][LIMIT]["change_percent"] for a in cell)
    more = [s["tests"]["with the background chosen"]["laws"][LIMIT]
            for s in records(extra / "control_more", 80)]
    if not all(r["sound"] and r["error"] > 0 for r in more):
        raise ValueError("invalid ComCat extension")
    z = [r["gain"] / r["error"] for r in more]
    best = {}
    for row in records(results / "later", 5):
        scores = [row["scores"], *row["other_backgrounds"].values()]
        if len(scores) != 8:
            raise ValueError("expected eight smoothings")

        def top(name):
            return max(s[name]["later_log_likelihood"] for s in scores)

        best[row["catalogue"]] = top(LIMIT + "; with its limit") - top("complete; without a limit")
    cal = {}
    for key, cell in grouped(model / "calibration" / "results" / "draws", "law").items():
        gs, ds = zip(*(block_gain(row) for row in cell))
        out = cal[" / ".join(key)] = {"scatter": stdev(gs) / mean(ds)}
        by_choice = defaultdict(list)
        for row, score in zip(cell, gs):
            by_choice[row["chosen"]].append(score)
        out["by_choice"] = {k: [len(v), mean(v)] for k, v in sorted(by_choice.items())}
        ratios = [fsum(a["later"]["expected_complete_by_block"]) / a["later"]["later_events"] for a in cell]
        out["ratio_range"] = [min(ratios), max(ratios)]
    return {"stationary": data, "best": best, "varying": cal,
            "comcat_extension": {"mean": mean(z), "sd": stdev(z), "n_below": sum(v < -2 for v in z)}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check reported values without writing files")
    args = parser.parse_args()
    model = Path(__file__).resolve().parents[1]
    found = diagnostics(model)
    if args.check:
        from math import isclose

        def compare(a, b):
            if isinstance(a, dict):
                return a.keys() == b.keys() and all(compare(a[k], b[k]) for k in a)
            if isinstance(a, list):
                return len(a) == len(b) and all(compare(i, j) for i, j in zip(a, b))
            return isclose(a, b, rel_tol=1e-11, abs_tol=1e-10)

        saved = model / "results" / "added" / "score_diagnostics.json"
        if not compare(found, json.loads(saved.read_text(encoding="utf-8"))):
            raise SystemExit("score diagnostics differ")
        print("Verified", saved.name)
    else:
        print(json.dumps(found, indent=2))
