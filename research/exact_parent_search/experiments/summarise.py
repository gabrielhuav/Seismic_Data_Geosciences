"""Collect the results of ``execute.py`` in one table and derive the numbers of the protocol. No number is typed by hand.

    python summarise.py --runs <folder with one subfolder per plan> --out <folder>
"""
import argparse
import collections
import csv
import json
import pathlib

import numpy as np

from common import disturbed, write_json

FIELDS = ("total_s", "build_s", "search_s", "prepare_s")
COUNTS = ("pairs", "exact_evaluations", "bound_tests", "leaves", "inner_nodes", "merges", "index_bytes", "peak_increase_bytes")


def collect(folder, environments, codes):
    """One row per cell: medians and ranges over its repetitions, counts and identity with the reference."""
    groups = collections.defaultdict(list)
    for path in sorted(folder.glob("*.r*.json")):
        groups[path.name.rsplit(".r", 1)[0]].append(json.loads(path.read_text(encoding="utf-8")))
    rows = []
    for name, runs in groups.items():
        environments.update(json.dumps(run["environment"], sort_keys=True) for run in runs)
        codes.update(run["code"] for run in runs)
        if len({run["code"] for run in runs}) > 1 or any(run["cell"] != runs[0]["cell"] for run in runs):
            raise SystemExit(f"{folder.name}/{name}: repetitions made with different code or of different cells")
        first = runs[0]
        cell, info = first["cell"], first["info"]
        row = {"plan": folder.name, "id": name, "cell": cell, "catalogue": cell["catalogue"], "label": first["label"], "events": first["events"],
               "method": cell["method"], "options": cell["options"], "queries": cell.get("targets"), "repetitions": len(runs)}
        for field in FIELDS:
            values = [run["info"][field] for run in runs if field in run["info"]]
            if values:
                row[field], row[field[:-2] + "_min_s"], row[field[:-2] + "_max_s"] = float(np.median(values)), min(values), max(values)
        if row["queries"] and "search_s" in row:                       # sampled queries: search time scaled to all of them
            values = [run["info"]["total_s"] + run["info"]["search_s"] * (row["events"] / min(row["queries"], row["events"]) - 1) for run in runs]
            row["scaled_total_s"], row["scaled_total_min_s"], row["scaled_total_max_s"] = float(np.median(values)), min(values), max(values)
        row.update({k: info[k] for k in COUNTS if k in info})
        row["load_before_percent"] = max(run.get("load_before_percent", 0) for run in runs)
        row["others_percent"] = max((run["others_percent"] for run in runs if run["elapsed_s"] >= 1), default=None)
        row["suspended_s"] = max(run["suspended_s"] for run in runs)
        row["disturbed"] = sum(disturbed(run) for run in runs)
        row["result"] = first["parent_sha256"][:16] + first["eta_sha256"][:16]
        row["problem"] = json.dumps({**{k: v for k, v in cell.items() if k not in ("method", "options", "memory")},
                                     **{k: cell["options"].get(k, v) for k, v in (("d", 1.6), ("w", 1.0), ("r_min", 0.0))}}, sort_keys=True)
        row["same_result_in_every_repetition"] = len({(run["parent_sha256"], run["eta_sha256"]) for run in runs}) == 1
        compared = [run for run in runs if "different_parents" in run]
        row["compared"] = len(compared)
        row["different_parents"] = max((run["different_parents"] for run in compared), default=None)
        row["different_eta"] = max((run["different_eta"] for run in compared), default=None)
        rows.append(row)
    return rows


def slope(points, smallest=100_000):
    """Least-squares slope of log time against log events, for sizes of at least ``smallest``."""
    points = [(n, s) for n, s in points if n >= smallest]
    if len(points) < 3:
        return None
    x, y = np.log([p[0] for p in points]), np.log([p[1] for p in points])
    return float(np.polyfit(x, y, 1)[0])


def derive(rows):
    by_id = {(row["plan"], row["id"]): row for row in rows}
    exact = [row for row in rows if row["method"] not in ("numpy-rows", "restricted")]
    results = collections.defaultdict(set)
    for row in exact:
        results[row["problem"]].add(row["result"])
    body = {"identity": {"cells": len(exact), "compared": sum(row["compared"] > 0 for row in exact),
                         "problems": len(results), "problems_with_more_than_one_result": [k for k, v in results.items() if len(v) > 1],
                         "with_differences": [row["id"] for row in exact if row["different_parents"] or row["different_eta"]],
                         "unstable": [row["id"] for row in rows if not row["same_result_in_every_repetition"]]},
            "still_disturbed": {f"{row['plan']}/{row['id']}": {k: row[k] for k in ("others_percent", "suspended_s")} for row in rows if row["disturbed"]}}
    ratios = {}
    for (plan, name), row in by_id.items():
        if plan != "designs" or "." not in name:
            continue
        key, design = name.rsplit(".", 1)
        base = by_id.get((plan, f"{key}.tree-frontier"))
        if base and design != "tree-frontier":
            ratios.setdefault(key, {})[design] = row.get("scaled_total_s", row["total_s"]) / base["total_s"]
    body["time_relative_to_the_tree_with_frontier_one_thread"] = ratios
    forest = {row["options"]["cap"] for row in rows if row["plan"] == "scaling" and row["method"] == "forest"}
    forest = "forest-maxima" if forest == {1} else "forest-frontier"                          # the variant that the plan scaling uses
    series = collections.defaultdict(list)
    for (plan, name), row in by_id.items():
        if plan == "scaling" and ".n" in name and not row["queries"]:                       # a sample of queries is not a point
            head, design = name.rsplit(".", 1)
            series[f"{head.rsplit('.n', 1)[0]} {design}"].append((row["events"], row["total_s"]))
        if plan == "designs" and name.startswith(("scedc-qtm.w1.", "geonet-nz.w1.")):          # the complete catalogue ends the series
            design = {"tree-frontier": "tree-1", "tree-frontier-12": "tree-12", forest: "forest-1",
                      "strips-as-published": "strips-1", "scan-12": "scan-12", "scan-1": "scan-1"}.get(name.rsplit(".", 1)[1])
            if design:
                series[f"{name.split('.')[0]} {design}"].append((row["events"], row["total_s"]))
    body["series"] = {name: sorted(points) for name, points in series.items()}
    body["slopes_from_100000_events"] = {name: slope(points) for name, points in series.items()}
    crossover = {}
    for name in {key.split(" ")[0] for key in series}:
        for threads in ("1", "12"):
            tree, scan = dict(series.get(f"{name} tree-{threads}", [])), dict(series.get(f"{name} scan-{threads}", []))
            sizes = sorted(set(tree) & set(scan))
            wins = [n for n in sizes if all(tree[m] < scan[m] for m in sizes if m >= n)]
            if sizes:
                crossover[f"{name}, {threads} threads"] = {"sizes": sizes, "tree_faster_from": min(wins) if wins else None}
    body["crossover_with_the_scan"] = crossover
    return body


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    environments, codes = set(), collections.Counter()
    rows = [row for folder in sorted(options.runs.iterdir()) if folder.is_dir() for row in collect(folder, environments, codes)]
    write_json(options.out / "cells.json", rows)
    names = list(dict.fromkeys(key for row in rows for key in row))
    with open(options.out / "cells.csv", "w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, names, lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: json.dumps(v, sort_keys=True) if isinstance(v, dict) else v for k, v in row.items()} for row in rows)
    body = {**derive(rows), "environments": [json.loads(text) for text in sorted(environments)], "runs_by_state_of_the_code": dict(codes)}
    write_json(options.out / "derived.json", body)
    print(len(rows), "cells;", body["identity"], "computers and programs:", len(environments), "states of the code:", len(codes))


if __name__ == "__main__":
    main()
