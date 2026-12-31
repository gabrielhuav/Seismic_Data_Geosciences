"""Additional 12-thread comparison. The original plans and results are unchanged.

Run with Python from the repository root after REPEAT.md's catalogue preparation:
    python -I -B -X utf8 research/exact_parent_search/added/strips12.py --measure outputs/new12
    python -I -B -X utf8 research/exact_parent_search/added/strips12.py --check outputs/new12

Use --check without a path to verify the published records without timing or
rebuilding the arrays. The added experiment has its own contemporaneous controls.
After interrupting an incomplete pilot, we set the pre-run threshold to 10%.
The frozen executor still applies the original in-run limits and retry rule.
For a new comparison with the original pre-run limit, add --idle 5 to --measure.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import median
import subprocess
import sys

PACKAGE = Path(__file__).resolve().parents[1]
EXPERIMENTS = PACKAGE / "experiments"
DESIGNS = PACKAGE / "results/runs/designs"
ARCHIVE = PACKAGE / "results/added/strips12"
CATALOGUES = ("scsn-hs2011", "scsn-gc2025", "scedc-qtm", "comcat-global", "geonet-nz")
TREE = "tree-frontier-12"
STRIPS = "strips-improved-12"
IDLE_PERCENT = 10.0


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def plan():
    designs = {x["id"]: x for x in read(EXPERIMENTS / "plans/designs.json")}
    jobs = []
    for cat in CATALOGUES:
        for w in (0, 1):
            stem = f"{cat}.w{w}."
            for method in (STRIPS, TREE):
                source = stem + ("strips-improved" if method == STRIPS else TREE)
                item = designs[source]
                cell = item["cell"]
                options = dict(cell["options"], threads=12)
                expected = dict(w=float(w), r_min=10.0, threads=12)
                if method == STRIPS:
                    expected.update(factor=1.0, running=True, stop_outward=(w == 0))
                else:
                    expected.update(leaf=128, cap=4)
                require(cell == dict(catalogue=cat, method="strips" if method == STRIPS else "index",
                                     options=dict(expected, threads=1 if method == STRIPS else 12)), source)
                jobs.append(dict(id=stem + method, cell=dict(cell, options=options), repetitions=3, reference=False))
    return jobs


def scan_reference(cat, w):
    name = f"{cat}.w{w}.scan-12.r0.json"
    scan = read(DESIGNS / name)
    require(scan["cell"] == dict(catalogue=cat, method="scan", options=dict(w=float(w), r_min=10.0, threads=12)), name)
    return scan


def measure(folder, idle=IDLE_PERCENT):
    import numpy as np
    import llvmlite
    import psutil
    sys.path.insert(0, str(EXPERIMENTS))
    import common
    import cell
    import numba

    subprocess.run([sys.executable, "-B", "-X", "utf8", str(EXPERIMENTS / "freeze.py"), "--check"], check=True)
    jobs = plan()
    for job in jobs:
        if job["cell"]["method"] != "strips":
            continue
        cat = job["cell"]["catalogue"]
        w = int(job["cell"]["options"]["w"])
        scan = scan_reference(cat, w)
        path, _ = cell.reference_path(job["cell"])
        if not path.exists():
            # On a clean checkout the scan arrays are absent. Generate the
            # missing references only. Keep them separate from the new timings.
            result = folder / "reference_checks" / f"{cat}.w{w}.json"
            common.wait_until_idle(idle)
            subprocess.run([sys.executable, "-B", "-X", "utf8", str(EXPERIMENTS / "cell.py"),
                            json.dumps(scan["cell"]), str(result), "--reference"], check=True)
        with np.load(path) as arrays:
            for key in ("parent", "eta"):
                data = arrays[key]
                require(data.shape == (scan["events"],) and
                        hashlib.sha256(data.tobytes()).hexdigest() == scan[key + "_sha256"], f"{path}: {key}")
    env = dict(environment=common.environment(), llvmlite=llvmlite.__version__, psutil=psutil.__version__,
               USING_SVML=bool(numba.config.USING_SVML), code=common.code_state(), idle_percent=idle)
    for name, record in (("plan.json", jobs), ("environment.json", env)):
        path = folder / name
        if path.exists():
            require(read(path) == record, f"Different {path}. Use a fresh folder.")
        else:
            common.write_json(path, record)
    print("All ten scan references match the archived output hashes.", flush=True)
    subprocess.run([sys.executable, "-B", "-X", "utf8", str(EXPERIMENTS / "execute.py"), str(folder / "plan.json"),
                    "--out", str(folder / "runs"), "--idle", str(idle)], check=True)


def validate(run, job, scan, env, name):
    """Bind a timing to the exact cell, frozen code, metric and both scan outputs."""
    spec, info = job["cell"], run["info"]
    require(run["cell"] == spec and run["label"] == "observed, external", name)
    require(info["method"] == spec["method"] and info["threads"] == 12, name)
    require(run["events"] == scan["events"] and run["code"] == env["code"] == scan["code"], name)
    require(run["environment"] == env["environment"], f"{name}: different environment")
    for option, value in spec["options"].items():
        if option not in ("r_min", "w"):
            require(info[option] == value, f"{name}: {option}")
    expected = dict(catalogue=spec["catalogue"], d=1.6, w=spec["options"]["w"], r_min=10.0)
    require(json.loads(run["reference"]) == expected, f"{name}: reference metric")
    for array, count in (("parent", "different_parents"), ("eta", "different_eta")):
        key = array + "_sha256"
        require(run[count] == 0 and run[key] == scan[key] and len(run[key]) == 64, f"{name}: {array}")
    for key in ("prepare_s", "build_s", "search_s", "total_s"):
        require(math.isfinite(info[key]) and info[key] > 0, f"{name}: {key}")
    phases = sum(info[k] for k in ("prepare_s", "build_s", "search_s"))
    require(abs(phases - info["total_s"]) < 1e-6 and info["total_s"] <= run["elapsed_s"], f"{name}: time")
    limit = env.get("idle_percent", 5.0)  # 5% for the original tree measurements
    require(0 <= run["load_before_percent"] < limit and run["attempts"] in (1, 2, 3), f"{name}: pre-run load")
    require(run["others_percent"] >= 0 and run["suspended_s"] >= 0, f"{name}: load")
    # Frozen common.disturbed only applies the 5% limit during runs lasting at least one second.
    disturbed = run["suspended_s"] > 1 or (run["elapsed_s"] >= 1 and run["others_percent"] > 5)
    require(not disturbed or run["attempts"] == 3, f"{name}: missed retry")
    return disturbed


def summary(folder):
    """Reconstruct ratios of unrounded medians directly from the measurement records."""
    jobs = plan()
    require(read(folder / "plan.json") == jobs, "Different plan")
    env = read(folder / "environment.json")
    limits = (IDLE_PERCENT,) if folder.resolve() == ARCHIVE.resolve() else (5.0, IDLE_PERCENT)
    require(env["idle_percent"] in limits, "Different pre-run threshold")
    require(env["code"] == read(PACKAGE / "FREEZE.json")["code"], "Different code")
    require(type(env["USING_SVML"]) is bool and env["llvmlite"] and env["psutil"], "Missing environment details")
    records, disturbed, cells = {}, [], {}
    for item in jobs:
        runs = []
        cat = item["cell"]["catalogue"]
        w = int(item["cell"]["options"]["w"])
        scan = scan_reference(cat, w)
        for rep in range(3):
            name = f"{item['id']}.r{rep}.json"
            run = read(folder / "runs" / name)
            if validate(run, item, scan, env, name):
                disturbed.append(name)
            records[name] = run
            runs.append(run)
        stem = f"{cat}.w{w}"
        row = cells.setdefault(stem, {})
        method = "strips" if item["cell"]["method"] == "strips" else "tree"
        times = [r["info"]["total_s"] for r in runs]
        row[method + "_s"] = median(times)
        row[method + "_range_s"] = [min(times), max(times)]
        for phase in ("prepare_s", "build_s", "search_s"):
            row[method + "_" + phase] = median(r["info"][phase] for r in runs)
        if method == "tree":
            original = []
            for rep in range(3 if w else 1):
                name = f"{item['id']}.r{rep}.json"
                old = read(DESIGNS / name)
                validate(old, item, scan, scan, name)
                original.append(old["info"]["total_s"])
            row["original_tree_s"] = median(original)
            row["strips_over_tree"] = row["strips_s"] / row["tree_s"]
            row["strips_over_original_tree"] = row["strips_s"] / row["original_tree_s"]
            row["tree_build_fraction"] = row["tree_build_s"] / row["tree_s"]
            for phase in ("build", "search"):
                row["strips_over_tree_" + phase] = row[f"strips_{phase}_s"] / row[f"tree_{phase}_s"]
    require(set(records) == {p.name for p in (folder / "runs").iterdir()}, "Unexpected run files")
    load = {}
    for key in ("load_before_percent", "others_percent", "suspended_s"):
        values = [r[key] for r in records.values()]
        load[key] = dict(min=min(values), median=median(values), max=max(values))
    load["subsecond_above_5_percent"] = [n for n, r in records.items()
                                        if r["elapsed_s"] < 1 and r["others_percent"] > 5]
    load["extra_attempts"] = sum(r["attempts"] - 1 for r in records.values())
    load["disturbed"] = disturbed
    return dict(runs=len(records), load=load, cells=cells)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--measure", type=Path, help="time the additional plan in a new directory, resuming if interrupted")
    group.add_argument("--check", type=Path, nargs="?", const=ARCHIVE, help="validate the archived runs and all medians")
    parser.add_argument("--idle", type=float, choices=(5.0, IDLE_PERCENT),
                        help="pre-run CPU limit for --measure (10%% here, 5%% in the original protocol)")
    args = parser.parse_args()
    if args.check and args.idle is not None:
        parser.error("--idle applies only to --measure")
    folder = args.measure or args.check
    if args.measure:
        require(folder.resolve() != ARCHIVE.resolve(), "Use a separate directory for new measurements")
        measure(folder, args.idle or IDLE_PERCENT)
    result = summary(folder)
    path = folder / "summary.json"
    if args.measure and not path.exists():
        import common
        common.write_json(path, result)
    require(result == read(path), "The stored summary differs from the raw records")
    print(f"Verified {result['runs']} timings, both output hashes against the scans, loads and ratios of medians.")
    print("Disturbed after three attempts:", result["load"]["disturbed"])


if __name__ == "__main__":
    main()
