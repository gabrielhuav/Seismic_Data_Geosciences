"""Apply the decision rules of the protocol (questions Q1 to Q5) to the results. No threshold is chosen here.

    python decide.py --summary <folder of summarise.py> --audit <folder of audit.py> --out <folder>

Q1 holds only if every cell of every plan has all its repetitions and all of them were compared with a reference. The gate also needs
the result files of the nine cohorts, the graphics card, Q6 and Q7, whose scripts stop at the first difference. This script stops if an
audit of the protocol is missing.
"""
import argparse
import json
import pathlib

import numpy as np

from audit import PLANNED, file_name
from common import EXTERNAL, PACKAGE, REGION, write_json
from baselines.rules import CONVENTIONS, RESTRICTIONS

MAIN = "tree-frontier"
NOT_PER_CATALOGUE = ("scan-1", "scan-12")
EQUAL = 1.1                                     # times closer than this are not interpreted (section 7 of the protocol)
FILES = {"published": 1, "card": 10, "repeated": 8, "javascript": 14}      # result files of Q1 that are not of the plans


def total(row):
    return row.get("scaled_total_s", row["total_s"])


def planned_cells():
    return {(path.stem, item["id"]): item for path in sorted((PACKAGE / "experiments" / "plans").glob("*.json"))
            for item in json.loads(path.read_text(encoding="utf-8"))}


def exact(table, identity, planned):
    """Q1: every cell has the planned repetitions, none is of another plan, everything was compared and nothing differs. The array rows use another
    formula of the distance."""
    done = {key: table[key]["repetitions"] if key in table else 0 for key in planned}
    body = {**identity, "planned": len(planned), "missing": ["/".join(key) for key, item in planned.items() if done[key] != item["repetitions"]],
            "not_compared": ["/".join(key) for key, item in planned.items() if key in table and not item["reference"]
                             and item["cell"]["method"] != "numpy-rows" and table[key]["compared"] < item["repetitions"]]}
    body["another_cell"] = ["/".join(key) for key, item in planned.items() if key in table and table[key]["cell"] != item["cell"]]
    body["not_planned"] = ["/".join(key) for key in table if key not in planned]
    wrong = ("missing", "another_cell", "not_compared", "not_planned", "problems_with_more_than_one_result", "with_differences", "unstable")
    return {"met": bool(planned) and not any(body[key] for key in wrong), **body}


def costs(table):
    """Q2: times on the five complete catalogues, with w = 1."""
    time = {name: {key[len(f"{name}.w1."):]: total(row) for (plan, key), row in table.items() if plan == "designs" and key.startswith(f"{name}.w1.")}
            for name in EXTERNAL}
    mean = {design: float(np.exp(np.mean([np.log(time[name][design]) for name in EXTERNAL])))
            for design in time[EXTERNAL[0]] if not design.endswith("-12") and design not in NOT_PER_CATALOGUE}
    strips = {name: time[name]["strips-as-published"] / time[name][MAIN] for name in EXTERNAL}
    scan = {name: {"1 thread": time[name]["scan-1"] / time[name][MAIN], "12 threads": time[name]["scan-12"] / time[name][f"{MAIN}-12"]}
            for name in EXTERNAL}
    return {"no_design_is_faster_than_the_main_one": {"geometric_mean_s": mean, "fastest": min(mean, key=mean.get), "met": mean[MAIN] <= EQUAL * min(mean.values())},
            "faster_than_the_strip_search": {"time_ratio": strips, "met": sum(v >= 2 for v in strips.values()) >= 4},
            "an_order_of_magnitude_faster_than_the_scan": {"time_ratio": scan, "met": all(v >= 10 for r in scan.values() for v in r.values())}}


def frontier(table, chosen):
    """Q3: time with maxima over time with the chosen capacity: with the same leaf (ablation) and with the leaf tuned for each (designs)."""
    ratio = {name: {"same leaf": total(table["ablation", f"{name}.cap1"]) / total(table["ablation", f"{name}.cap{chosen}"]),
                    "own leaf": total(table["designs", f"{name}.w1.tree-maxima"]) / total(table["designs", f"{name}.w1.{MAIN}"])}
             for name in EXTERNAL}
    return {"capacity": chosen, "time_ratio": ratio, "met": sum(min(r.values()) >= 1.5 for r in ratio.values()) >= 4}


def shares(folder):
    """Q4 and Q5: per cent of strong links, event types, mainshocks and families that each rule or convention changes."""
    body = {}
    for path in sorted(folder.glob("audit-*.json")):
        audit = json.loads(path.read_text(encoding="utf-8"))
        run = body.setdefault(audit["catalogue"], {})[path.stem[len(f"audit-{audit['catalogue']}-"):]] = {}
        for group, section in audit["groups"].items():
            for rule, result in section["rules"].items():
                run.setdefault(group, {})[rule] = {
                    threshold: {"strong_links_changed_percent": 100 * v["strong_links_changed"] / max(1, v["exact"]["strong_links"]),
                                "types_changed_percent": 100 * v["types_changed"] / v["exact"]["events"],
                                "mainshock_changed_percent": 100 * v["mainshock_changed"] / max(1, v["clustered_events"]),
                                "families_broken_percent": 100 * v["families_broken"] / max(1, v["exact"]["families"]),
                                "leaf_depth_changed_percent": 100 * v["leaf_depth_changed"] / max(1, v["large_families"]),
                                "one_family_percent_of_types_changed": 100 * v["types_changed_in_one_family"] / max(1, v["types_changed"])}
                    for threshold, v in result["at_thresholds"].items()}
    return body


def complete_runs(share, group):
    """The runs with every rule (all the events, and those above completeness) of the external catalogues."""
    return {name: {run: groups[group] for run, groups in share[name].items() if len(groups.get(group, {})) > 1} for name in EXTERNAL if name in share}


def harmless(share):
    """Q4: below 1 % in every run of a catalogue, at the fitted threshold. The two rules that define another parent are left out."""
    limits = ("strong_links_changed_percent", "types_changed_percent", "mainshock_changed_percent", "families_broken_percent")
    body = {}
    for name, runs in complete_runs(share, "restrictions").items():
        for rule in (r for r, options in RESTRICTIONS.items() if not options.get("definition")):
            by = {run: all(rules[rule]["mixture"][k] < 1 for k in limits) if "mixture" in rules[rule] else None for run, rules in runs.items()}
            body.setdefault(name, {})[rule] = {"runs": by, "harmless": None if None in by.values() else all(by.values())}
    return body


def convention_needed(share):
    """Q5: regions in which a convention changes 1 % of the types, or of the leaf depths of the large families, in every run of
    a catalogue, each side with the threshold fitted to its own result. Those that also change pairs with distinct epicentres and
    times do not decide."""
    limits = ("types_changed_percent", "leaf_depth_changed_percent")
    regions = {}
    for name, runs in complete_runs(share, "conventions").items():
        for rule in (r for r, options in CONVENTIONS.items() if r != "oldest" and not options.get("resolved")):
            regions.setdefault(rule, set())
            if runs and all(any(rules[rule].get("refitted", {}).get(k, 0) >= 1 for k in limits) for rules in runs.values()):
                regions[rule].add(REGION[name])
    return {"regions": {rule: sorted(where) for rule, where in regions.items()},
            "met": any(len(where) >= 2 for where in regions.values())}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary", type=pathlib.Path, required=True)
    parser.add_argument("--audit", type=pathlib.Path, required=True)
    parser.add_argument("--results", type=pathlib.Path, default=PACKAGE / "results", help="where the folders of the other results of Q1 are")
    parser.add_argument("--out", type=pathlib.Path, required=True)
    o = parser.parse_args()
    rows = json.loads((o.summary / "cells.json").read_text(encoding="utf-8"))
    derived = json.loads((o.summary / "derived.json").read_text(encoding="utf-8"))
    table = {(row["plan"], row["id"]): row for row in rows}
    lost = [name for name in (file_name(*run[:3]) for run in PLANNED) if not (o.audit / name).exists()]
    if lost:
        raise SystemExit(f"audits missing: {lost}")
    chosen = next((row["options"]["cap"] for row in rows if row["plan"] == "designs" and row["id"].endswith(f".w1.{MAIN}")), None)
    q1, slopes = exact(table, derived["identity"], planned_cells()), derived["slopes_from_100000_events"]
    try:
        q2, q3 = costs(table), frontier(table, chosen)
    except KeyError as cell:
        write_json(o.out / "decisions.json", {"Q1_exact": q1, "gate": False})
        raise SystemExit(f"no verdict: {cell} is missing for Q2 or Q3; cells missing in all the plans: {q1['missing']}")
    q2["close_to_linear"] = {k: {"slope": v, "met": v <= 1.2} for k, v in slopes.items() if k.endswith(("tree-1", "tree-12")) and v is not None}
    share = shares(o.audit)
    incomplete = [name for name, count in FILES.items() if len(list((o.results / name).glob("*.json"))) != count]
    seal, states = PACKAGE / "FREEZE.json", derived.get("runs_by_state_of_the_code", {})
    frozen = json.loads(seal.read_text(encoding="utf-8"))["code"] if seal.exists() else None
    body = {"code": {"frozen": frozen, "runs_by_state": states, "only_the_frozen_one": set(states) == {frozen}},
            "Q1_exact": q1, "Q2_cost": q2, "Q3_frontier": q3, "shares": share,
            "Q4_harmless": harmless(share), "Q5_convention_needed": convention_needed(share), "still_disturbed": derived["still_disturbed"],
            "incomplete": incomplete, "gate": q1["met"] and not incomplete and q2["faster_than_the_strip_search"]["met"]
            and q2["an_order_of_magnitude_faster_than_the_scan"]["met"]}
    write_json(o.out / "decisions.json", body)
    print(json.dumps({k: v for k, v in body.items() if k != "shares"}, indent=1))


if __name__ == "__main__":
    main()
