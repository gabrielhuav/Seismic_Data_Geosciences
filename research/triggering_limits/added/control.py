"""Added after the freeze (section 9 of the protocol): how often the test with later events rejects an end that is true, and one that is false.

    python control.py --out ../results/added [--draws 20] [--only scsn-hs2011 ...]

The article says that later events reject a law that ends if they give it a likelihood lower than that of the law without an end by more than twice the error of the
difference. Here the same test is applied to catalogues whose law is known: those of chance.py, drawn again with the same seeds from the complete fit of every external
catalogue, whose law has no end, and from the fit whose law ends at 300 days. Each one goes through all the steps of the observed catalogue. The events between 50 and
70 % of the time choose the background among the same versions, the laws are fitted with it on the first 70 % of the time, and the later events compare them, as the laws
stand and with every law scaled to the number of events that occurred. The comparison is repeated with the background from which the catalogue was drawn. The laws that end
after 1000 days or more show whether the test also rejects an end that is longer than the true one. Every synthetic catalogue has its own file, so the program can be
stopped and started again."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
from chance import WORLDS                                                     # noqa: E402
from later_ends import split                                                  # noqa: E402

LONGEST = "10000 days, matched"                                                # the longest end of ends.py; it does not fit into the catalogue of ten years
LAWS = ("300 days, matched", "1000 days, matched", "3000 days, matched", LONGEST, "100 km, matched")
PARTS = {"as the laws stand": ("gain", "error"), "by place and time": ("gain_by_place_and_time", "error_of_the_gain_by_place_and_time")}


def drawn(name, world, draw, index, number, sources, stored):
    """The catalogue that chance.py drew, as if it had been observed. Stops if it is not the same one."""
    floor, best = common.main_of(common.EXTERNAL[name]), common.chosen(name, PACKAGE / "results")
    if (name, world) not in sources:
        events, end = common.smoothed(common.load(name, floor), best), WORLDS[world]
        limit, source = run.NONE if end is None else common.limits(events)[end], run.kept(name, floor, PACKAGE / "results")
        if end is not None:
            card = common.on_card(events)
            card.keep(limit.reach2, limit.longest)
            source = common.fit(card, events, limit, source)
            card.close()
        sources[name, world] = events, limit, source
    events, limit, source = sources[name, world]
    t, latitude, longitude, magnitude, parent = run.simulate(events, source, [2026, 12, 23, index, number, draw], min(limit.reach2, run.WHOLE), limit.longest)
    truth = float((parent < 0).mean())
    if len(t) != stored["events"] or abs(truth - stored["true_background_share"]) > 1e-12:
        raise SystemExit(f"{name}, {world}, {draw}: not the catalogue of chance.py")
    return common.catalogue(t, latitude, longitude, magnitude), truth, best


def compared(events):
    """The laws that are compared, by name."""
    table = {**common.limits(events), LONGEST: common.Limit(np.inf, 10000.0, True)}
    return {label: table[label] for label in LAWS if np.isinf(table[label].longest) or table[label].longest < 0.95 * events.span}


def rejected(laws, label, part):
    gain, error = (laws[label][key] for key in PARTS[part])
    return gain < -2 * error


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--only", nargs="*")
    options = parser.parse_args()
    sources, names = {}, [name for name in common.EXTERNAL if not options.only or name in options.only]
    run.SMOOTHINGS = {key: value for key, value in run.SMOOTHINGS.items() if value}                       # the study also scores the even background, which cannot be chosen
    for draw in range(1, options.draws + 1):                                    # one of every kind first, so that a part of the work is balanced
        for name in names:
            for number, world in enumerate(WORLDS):
                path = options.out / "control" / f"{name}, {world}, {draw}.json"
                stored = json.loads((PACKAGE / "results" / "added" / "chance" / path.name).read_text(encoding="utf-8"))
                if path.exists() or "failed" in stored:
                    continue
                plain, truth, right = drawn(name, world, draw, list(common.EXTERNAL).index(name), number, sources, stored)
                chosen, rows = run.by_later_events(plain)
                limits = compared(plain)
                body = {"with the background chosen": split(plain, chosen, limits)}
                body["with the right background"] = body["with the background chosen"] if chosen == right else split(plain, right, limits)
                common.write_json(path, {"catalogue": name, "world": world, "draw": draw, "events": len(plain.m), "true_background_share": truth, "right": right, "chosen": chosen,
                                         "choice": {key: row["later_log_likelihood"] for key, row in rows.items()}, "tests": body, **common.stamp()})
                run.say(name, world, draw, "chosen", chosen, {which: {label: (round(row["gain"]), round(row["error"]), round(row["gain_by_place_and_time"]),
                        round(row["error_of_the_gain_by_place_and_time"])) for label, row in test["laws"].items()} for which, test in body.items()})
    summary = {}
    for name in names:
        summary[name] = {}
        for world in WORLDS:
            files = [options.out / "control" / f"{name}, {world}, {draw}.json" for draw in range(1, options.draws + 1)]
            found = [json.loads(path.read_text(encoding="utf-8")) for path in files if path.exists()]
            summary[name][world] = {"catalogues": len(found), "right_background_chosen": sum(body["chosen"] == body["right"] for body in found), "chosen": [body["chosen"] for body in found],
                                    **{which: {"not sound": sum(not (body["tests"][which]["sound"] and all(row["sound"] for row in body["tests"][which]["laws"].values())) for body in found),
                                               **{key: [body["tests"][which][key] for body in found] for key in ("later_events", "expected_without_an_end")},
                                               **{label: {**{f"rejected, {part}": sum(rejected(body["tests"][which]["laws"], label, part) for body in found) for part in PARTS},
                                                          **{key: [body["tests"][which]["laws"][label][key] for body in found] for pair in PARTS.values() for key in pair}}
                                                  for label in LAWS if all(label in body["tests"][which]["laws"] for body in found)}}
                                       for which in ("with the background chosen", "with the right background")}}
    if not options.only:
        common.write_json(options.out / "control.json", {"draws": options.draws, "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
