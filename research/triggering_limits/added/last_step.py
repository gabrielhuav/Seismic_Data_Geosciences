"""Added after the freeze (section 9 of the protocol): the last step of the limited fits, and pairs of events that are closer in time than the card can tell.

    python last_step.py --out ../results/added

A second language model read the programs. Two of its remarks were not covered by code_review.py:

last step   climb() reports the gradient before its last step, so that a last step that went wrong would not be seen. code_review.py computes the gradient again at the
            laws of the complete fits. This program repeats fits with a limit, on the five catalogues at the main smallest magnitude, computes the gradient at the law
            that they return, and compares the change of the background share with the stored one;
lags        the card keeps the time of day in steps of 2^-30 days, 80 microseconds: two events less than half a step apart would count as simultaneous. The program
            looks for the shortest time between two events that are not simultaneous."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "added"))
from code_review import common, model, run                                    # noqa: E402

LIMITS = ("100 km, matched", "300 days, matched", "1000 days, matched", "3000 days, matched", "100 km, whole", "300 days, whole")


def steepest(card, events, limit, result):
    """Largest component of the gradient per event at the law of a fit, with its background, without those that push against the edge of the box."""
    low, high = np.array(model.BOX).T
    v = model.to_vector(result["law"])
    slope = model.evaluate(v, card, events, limit, result["background"], 0.0)[1]
    free = ~((v <= low) & (slope > 0) | (v >= high) & (slope < 0))
    return float(np.abs(slope[free]).max(initial=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for name, floors in common.EXTERNAL.items():
        floor = common.main_of(floors)
        events, reference = common.smoothed(common.load(name, floor), common.chosen(name, results)), run.kept(name, floor, results)
        lags = np.diff(np.rint(events.day * 86_400e6).astype(np.int64))
        card, table, fits = common.on_card(events), common.limits(events), {}
        for label in LIMITS:
            if label not in table:
                continue
            result, body = run.cut(card, events, table[label], reference)
            held = json.loads((results / "limits" / f"{name}-{floor}" / f"{label}.json").read_text(encoding="utf-8"))
            fits[label] = {"gradient_at_the_law_returned": steepest(card, events, table[label], result), "gradient_reported": result["last"][2],
                           "converged": bool(result["converged"]), "change_percent": body["change_percent"], "change_percent_stored": held["change_percent"]}
        card.close()
        rows[name] = {"smallest_magnitude": floor, "events": len(events.m), "simultaneous_neighbours_in_time": int((lags == 0).sum()),
                      "shortest_time_between_two_others_us": int(lags[lags > 0].min()), "fits": fits}
        run.say(name, rows[name]["shortest_time_between_two_others_us"], {k: (f"{v['gradient_at_the_law_returned']:.1e}", round(v["change_percent"] - v["change_percent_stored"], 6)) for k, v in fits.items()})
    common.write_json(options.out / "last_step.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
