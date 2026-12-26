"""Added after the freeze (section 9 of the protocol): what the gains of the laws that end consist of, for every end of ends.py.

    python later_ends.py --out ../results/added

ends.py gives the gain of every end for the later events against the law without an end. A law that ends expects fewer events, and the laws of the regional
catalogues expect more later events than there were, so a part of the gain comes from the number alone. As later_blocks.py did for the laws of experiment E3,
this program repeats the fits, stops if a gain or an error differs from the stored one, and splits the gain in two: the part that comes from the number of later
events that the law expects, and the part that remains when the rate of every law is multiplied by one number so that it expects as many as there were. The error of
each part comes from the same 20 consecutive blocks."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
import ends                                                                   # noqa: E402
from later_blocks import BLOCKS, error                                        # noqa: E402


def split(events, smoothing, limits):
    """Later events that every law expects and the two parts of its gain against the law without an end, fitted on the first 70 % of the time."""
    early = common.smoothed(run.until(events, 0.7 * events.span), smoothing)
    day = events.day[len(early.m):]
    blocks = np.array_split(np.arange(len(day)), BLOCKS)
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [events.span])
    card, both = common.on_card(early), run.with_later(events, early)
    whole = common.fit(card, early)
    usual, usual_count = run.score(both, events, early, whole, run.NONE, edges)
    body = {"later_events": len(day), "expected_without_an_end": float(usual_count.sum()), "sound": run.sound(run.parts(whole)), "laws": {}}
    for label, limit in limits.items():
        card.keep(limit.reach2, limit.longest)
        result = common.fit(card, early, limit, whole)
        log, count = run.score(both, events, early, result, limit, edges)
        gains = np.array([(log - usual)[block].sum() for block in blocks]) - (count - usual_count)
        scaled = log - usual - np.log(count.sum() / usual_count.sum())
        placed = np.array([scaled[block].sum() for block in blocks])
        body["laws"][label] = {"gain": float(gains.sum()), "error": error(gains), "expected_later_events": float(count.sum()),
                               "gain_by_the_number_of_events": float(gains.sum() - placed.sum()), "gain_by_place_and_time": float(placed.sum()),
                               "error_of_the_gain_by_place_and_time": error(placed), "sound": run.sound(run.parts(result)),
                               "gain_by_block": gains.tolist(), "gain_by_place_and_time_by_block": placed.tolist()}
    card.close(), both.close()
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    known = json.loads((results / "added" / "ends.json").read_text(encoding="utf-8"))["catalogues"]
    for name, floors in common.EXTERNAL.items():
        floor = common.main_of(floors)
        events = common.load(name, floor)
        body = split(events, common.chosen(name, results), ends.ends(events.span))
        for label, row in body["laws"].items():
            stored = known[name]["observed"][label]
            for mine, theirs in ((row["gain"], stored["later_gain"]), (row["error"], stored["later_error"])):
                if abs(mine - theirs) > 1e-3 * max(1.0, abs(theirs)):
                    raise SystemExit(f"{name}, {label}: {mine}, not {theirs}")
        rows[name] = {"smallest_magnitude": floor, **body}
        run.say(name, body["later_events"], round(body["expected_without_an_end"]), {label: (round(row["gain"]), round(row["gain_by_the_number_of_events"]),
                round(row["gain_by_place_and_time"]), round(row["error_of_the_gain_by_place_and_time"])) for label, row in body["laws"].items()})
    common.write_json(options.out / "later_ends.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
