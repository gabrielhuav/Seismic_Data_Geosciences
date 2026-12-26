"""Added after the freeze (section 9 of the protocol): the ends of ends.py judged by later events, when no event is left out because of a later one.

    python first_ends.py --out ../results/added

Of the events with exactly the same epicentre the study keeps the largest one of the whole catalogue, so that an event of the last years can take the place of an earlier
one. first_of_repeats.py keeps the first one, which depends only on the past, and repeats the choice of the background and the test of the ends at 300 and 1000 days. A
reviewer asked for the whole search of the shortest end that later events do not reject. This program repeats it in that way, with the background chosen in that way."""
import argparse
import json
import pathlib
import sys

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
import ends                                                                   # noqa: E402
from first_of_repeats import not_the_first                                    # noqa: E402
from later_ends import split                                                  # noqa: E402


def shortest(laws, gain, error):
    """Shortest end in time, in days, from which on the later events reject none, or None; as in the article."""
    lags = sorted((int(label.split()[0]), row[gain] >= -2 * row[error]) for label, row in laws.items() if label.endswith("days"))
    return next((lag for k, (lag, _) in enumerate(lags) if all(kept for _, kept in lags[k:])), None)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    known, rows = json.loads((options.out / "first_of_repeats.json").read_text(encoding="utf-8"))["catalogues"], {}
    common.repeats = not_the_first
    for name, floors in common.EXTERNAL.items():
        floor, best = common.main_of(floors), known[name]["background_chosen"]
        events = common.load(name, floor)
        assert len(events.m) == known[name]["events"], name
        body = split(events, best, ends.ends(events.span))
        for label, stored in known[name]["backgrounds"][best]["later"]["laws"].items():                      # the ends that both programs try must agree
            mine = body["laws"].get(label.split(",")[0])
            assert mine is None or abs(mine["gain"] - stored["gain"]) < 1e-2 * max(1.0, abs(stored["gain"])), (name, label, mine, stored)
        rows[name] = {"smallest_magnitude": floor, "events": len(events.m), "background": best, **body,
                      "shortest_end_not_rejected_days": shortest(body["laws"], "gain", "error"),
                      "shortest_end_not_rejected_by_place_and_time_days": shortest(body["laws"], "gain_by_place_and_time", "error_of_the_gain_by_place_and_time")}
        run.say(name, best, "shortest end not rejected", rows[name]["shortest_end_not_rejected_days"], "by place and time", rows[name]["shortest_end_not_rejected_by_place_and_time_days"],
                {label: (round(row["gain"]), round(row["error"])) for label, row in body["laws"].items()})
        common.write_json(options.out / "first_ends.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
