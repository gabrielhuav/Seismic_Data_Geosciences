"""Added after the freeze (section 9 of the protocol): how much chance alone changes the results, and whether a law that ends could give them.

    python chance.py --out ../results/added [--draws 20] [--only scsn-hs2011 ...]

From every external catalogue, at its main smallest magnitude and with the background chosen for it, catalogues are drawn from two models: the complete fit, whose
law has no end, and the fit whose law ends at 300 days. Each one is fitted like the observed catalogue, without a limit and with a few limits. The spread of a
change among the catalogues of the first model is the error that chance gives to the change measured in the observed catalogue. The catalogues of the second model
show what a limit changes when nothing is triggered after 300 days."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402

LIMITS = ("100 km, matched", "300 days, matched", "1000 days, matched", "300 days, whole")
WORLDS = {"law without end": None, "law that ends at 300 days": "300 days, matched"}


def measured(events):
    """Complete fit and limits, as in experiment E1 but from one start."""
    card, table = common.on_card(events), common.limits(events)
    whole, rows = common.fit(card, events), {}
    for label in LIMITS:
        limit = table[label]
        card.keep(limit.reach2, limit.longest)
        result = common.fit(card, events, limit, whole)
        rows[label] = {"change_percent": 100 * (result["share"].mean() / whole["share"].mean() - 1), "same_origin": float((result["origin"] == whole["origin"]).mean()),
                       "sound": run.sound(run.parts(result))}
        if limit.match:
            rows[label]["gain"] = result["log_likelihood"] - whole["log_likelihood"]
    card.close()
    return whole, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--only", nargs="*")
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for index, (name, floors) in enumerate(common.EXTERNAL.items()):
        if options.only and name not in options.only:
            continue
        floor, best, sources = common.main_of(floors), common.chosen(name, results), {}
        events = common.smoothed(common.load(name, floor), best)
        rows[name] = {"smallest_magnitude": floor, "background": best, "worlds": {}}
        for number, (world, end) in enumerate(WORLDS.items()):
            drawn = rows[name]["worlds"][world] = []
            for draw in range(1, options.draws + 1):
                path = options.out / "chance" / f"{name}, {world}, {draw}.json"
                if not path.exists():
                    if world not in sources:
                        limit, reference, card = run.NONE if end is None else common.limits(events)[end], run.kept(name, floor, results), common.on_card(events)
                        card.keep(limit.reach2, limit.longest)
                        sources[world] = limit, reference if end is None else common.fit(card, events, limit, reference)
                        card.close()
                    limit, source = sources[world]
                    seed = [2026, 12, 23, index, number, draw]
                    try:
                        t, latitude, longitude, magnitude, parent = run.simulate(events, source, seed, min(limit.reach2, run.WHOLE), limit.longest)
                    except RuntimeError as reason:                              # as in experiment E5: the sequence did not die out
                        common.write_json(path, {"catalogue": name, "world": world, "seed": seed, "failed": str(reason), **common.stamp()})
                        continue
                    catalogue = common.smoothed(common.catalogue(t, latitude, longitude, magnitude), best)
                    whole, limits = measured(catalogue)
                    truth = float((parent < 0).mean())
                    common.write_json(path, {"catalogue": name, "world": world, "seed": seed, "events": len(t), "true_background_share": truth,
                                             "complete": {**run.parts(whole), "error_percent": 100 * (whole["share"].mean() / truth - 1)}, "limits": limits, **common.stamp()})
                    run.say(name, world, draw, len(t), "truth", round(truth, 4), "complete", round(whole["share"].mean(), 4),
                            {label: round(row["change_percent"], 1) for label, row in limits.items()})
                body = json.loads(path.read_text(encoding="utf-8"))
                if "failed" not in body:
                    drawn.append({"events": body["events"], "true_background_share": body["true_background_share"], "error_percent": body["complete"]["error_percent"],
                                  "background_share": body["complete"]["background_share"], "sound": run.sound(body["complete"]), "limits": body["limits"]})
    if not options.only:
        common.write_json(options.out / "chance.json", {"draws": options.draws, "catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
