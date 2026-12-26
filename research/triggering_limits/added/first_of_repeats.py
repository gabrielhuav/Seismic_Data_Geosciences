"""Added after the freeze (section 9 of the protocol): repeated epicentres chosen without a look at later events.

    python first_of_repeats.py --out ../results/added

Of the events with exactly the same epicentre the study keeps the largest one of the whole catalogue. A large event of the last years can so take the place of an
earlier one, and the events used to choose the background and to fit the laws of experiment E3 depend a little on what comes after them. A review of the code by another
language model pointed this out. Here the first event of every epicentre stays, which depends only on the past. The program counts the events that change and
repeats the choice of the background, the complete fit, four limits, and the test with later events."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
from later_ends import split                                                  # noqa: E402

LIMITS = ("100 km, matched", "300 days, matched", "1000 days, matched", "300 days, whole")
largest = common.repeats


def not_the_first(latitude, longitude, magnitude):
    """Which events, given in order of time, have exactly the epicentre of an earlier one."""
    group = np.unique(np.column_stack((latitude, longitude)), axis=0, return_inverse=True)[1].ravel()
    again = np.ones(len(group), bool)
    again[np.unique(group, return_index=True)[1]] = False
    return again


def left_out_by_the_future(name, floor):
    """Events before 50 and 70 % of the time that the study leaves out only because of an event after that instant."""
    kept, seen = [], common.repeats
    common.repeats = lambda *columns: kept.append(columns) or np.zeros(len(columns[0]), bool)
    events = common.load(name, floor)
    common.repeats, (latitude, longitude, magnitude) = seen, kept[0]
    out, always = {}, largest(latitude, longitude, magnitude)
    for part in (0.5, 0.7):
        n = int(np.searchsorted(events.day, part * events.span, "right"))
        out[f"{part:g}"] = {"events_before": n, "kept_by_the_study": int((~always[:n]).sum()),
                            "left_out_because_of_a_later_event": int((always[:n] & ~largest(latitude[:n], longitude[:n], magnitude[:n])).sum())}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for name, floors in common.EXTERNAL.items():
        floor, usual = common.main_of(floors), common.chosen(name, results)
        counts = left_out_by_the_future(name, floor)
        common.repeats = largest
        study = common.load(name, floor)
        common.repeats = not_the_first
        events = common.load(name, floor)
        best, scores = run.by_later_events(events)
        body = {"smallest_magnitude": floor, "events": len(events.m), "events_of_the_study": len(study.m), "left_out": counts,
                "background_of_the_study": usual, "background_chosen": best,
                "scores": {key: row["later_log_likelihood"] - scores[usual]["later_log_likelihood"] for key, row in scores.items()}, "backgrounds": {}}
        for smoothing in dict.fromkeys((usual, best)):
            whole = common.smoothed(events, smoothing)
            card, table = common.on_card(whole), common.limits(whole)
            complete = common.fit(card, whole)
            row = {"complete": run.parts(complete), "limits": {}}
            for label in LIMITS:
                part = run.cut(card, whole, table[label], complete)[1]
                stored = json.loads((results / "limits" / f"{name}-{floor}" / f"{label}.json").read_text(encoding="utf-8"))
                row["limits"][label] = {**{key: part[key] for key in ("change_percent", "same_origin")}, "sound": run.sound(part), "change_percent_of_the_study": stored["change_percent"]}
            card.close()
            row["later"] = split(events, smoothing, {label: table[label] for label in LIMITS if table[label].match})
            body["backgrounds"][smoothing] = row
            run.say(name, floor, "events", len(events.m), "of the study", len(study.m), "left out by the future", {k: v["left_out_because_of_a_later_event"] for k, v in counts.items()},
                    "|", smoothing, "(study)" if smoothing == usual else "(chosen now)", "share", round(100 * row["complete"]["background_share"], 2),
                    {label: (round(r["change_percent"], 2), round(r["change_percent_of_the_study"], 2)) for label, r in row["limits"].items()},
                    "later", row["later"]["later_events"], {label: (round(r["gain"]), round(r["error"])) for label, r in row["later"]["laws"].items()})
        run.say(name, {key: round(value, 1) for key, value in body["scores"].items()})
        rows[name] = body
    common.write_json(options.out / "first_of_repeats.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
