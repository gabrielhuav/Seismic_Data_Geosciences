"""Added after the freeze (section 9 of the protocol): the constants of the law in the fits with a limit, beside those of the complete fit.

    python limited_laws.py --out ../results/added

A limit does not only move events to the background: it changes the law that is fitted to the rest. A reviewer of the article asked for the constants. This program brings
together those that experiment E1 stored for the main limits, at the main smallest magnitude of every catalogue, and adds the direct aftershocks per event that every law
expects within 300 and 3650 days: up to its own limit if the integral is matched, everywhere if it is whole. Nothing is fitted again. No graphics card is needed."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402

LIMITS = [f"{end}, {kind}" for end in ("100 km", "300 days", "1000 days", "100 lengths") for kind in ("matched", "whole")]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    rows = {}
    for name, floors in common.EXTERNAL.items():
        floor = common.main_of(floors)
        folder, events = PACKAGE / "results" / "limits" / f"{name}-{floor}", common.load(name, floor)
        table, rows[name] = common.limits(events), {"smallest_magnitude": floor, "events": len(events.m), "laws": {}}
        for label in ["complete", *LIMITS]:
            fit = json.loads((folder / f"{label}.json").read_text(encoding="utf-8"))
            law = [fit["law"][key] for key in ("k0", "alpha", "c", "p", "D", "gamma", "q")]
            limit = table[label] if label in table and table[label].match else common.NONE
            within = {days: float(common.expected(law, events.m, float(days), limit).mean()) for days in (300, 3650)}
            if label == "complete" and any(abs(within[days] / fit["direct_aftershocks_per_event_within_days"][str(days)] - 1) > 1e-9 for days in within):
                raise SystemExit(f"{name}: not the aftershocks that the study stored for the complete fit")
            rows[name]["laws"][label] = {**fit["law"], "direct_aftershocks_per_event_within_days": within, "converged": fit["converged"],
                                         "at_the_edge_of_the_box": fit["at_the_edge_of_the_box"]}
    both = {key: {} for key in ("k0", "alpha", "c", "p", "D", "gamma", "q")}
    for label in LIMITS:                                                        # the smallest and the largest ratio to the complete fit among the catalogues
        for key in both:
            ratios = [body["laws"][label][key] / body["laws"]["complete"][key] for body in rows.values()]
            both[key][label] = [min(ratios), max(ratios)]
    common.write_json(options.out / "limited_laws.json", {"catalogues": rows, "ratio_to_the_complete_fit": both, **common.stamp()})
    for name, body in rows.items():
        for label, law in body["laws"].items():
            print(name, f"{label:22s}", " ".join(f"{key}={law[key]:.4g}" for key in both), {days: round(count, 3) for days, count in law["direct_aftershocks_per_event_within_days"].items()},
                  "" if law["converged"] and not law["at_the_edge_of_the_box"] else "NOT SOUND")
    for key, row in both.items():
        print(key, {label: (np.round(low, 3), np.round(high, 3)) for label, (low, high) in row.items()})


if __name__ == "__main__":
    main()
