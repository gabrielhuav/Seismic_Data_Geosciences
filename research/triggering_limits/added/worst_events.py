"""Added after the freeze (section 9 of the protocol): which later events the law that ends at 300 days predicts worst.

    python worst_events.py --out ../results/added

Experiment E3 gives the part of the loss that comes from the worst one per cent of the later events, not what these events are. This program repeats the two
fits of E3 (complete, and 300 days matched, on the first 70 % of the time, with the background of the catalogue) and asks, with the complete law, how much of
the triggering rate at each later event comes from sources older than 300 days, and whether its most probable origin is one of them."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402

LABEL, DAYS = "300 days, matched", 300.0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for name, floors in common.EXTERNAL.items():
        floor = common.main_of(floors)
        known = json.loads((results / "later" / f"{name}-{floor}.json").read_text(encoding="utf-8"))["scores"]
        events = common.load(name, floor)
        early = common.smoothed(run.until(events, 0.7 * events.span), common.chosen(name, results))
        first, edges = len(early.m), (early.span, events.span)
        card, both = common.on_card(early), run.with_later(events, early)
        complete = common.fit(card, early)
        limit, everywhere = common.limits(early)[LABEL], common.limits(events)[LABEL]
        card.keep(limit.reach2, limit.longest)
        ended = common.fit(card, early, limit, complete)
        usual = run.score(both, events, early, complete, run.NONE, edges)[0]
        other = run.score(both, events, early, ended, everywhere, edges)[0]
        both.keep()
        every = both.sums(complete["law"])[first:]
        both.keep(everywhere.reach2, everywhere.longest)
        near = both.sums(complete["law"])[first:, 0]
        source = every[:, 8].astype(np.int64)
        old = (every[:, 7] > np.exp(usual) - every[:, 0]) & (events.day[first:] - events.day[source] > DAYS)      # most probable origin: a source older than the limit
        gain = other - usual
        worst = np.argsort(gain)[:int(np.ceil(len(gain) / 100))]
        lost = float(gain[worst].sum())
        expected = known[f"{LABEL}; with its limit"]["gain_of_the_worst_percent_of_the_events"]
        assert abs(lost - expected) < 0.05 * abs(expected), (name, lost, expected)     # the same fits as in the study, up to where the first one started
        chosen = worst[old[worst]]                                              # the worst events with an old origin
        parents, count = np.unique(source[chosen], return_counts=True)
        order = np.argsort(-count)[:5]
        background = np.exp(usual) - every[:, 0]
        distance = np.linalg.norm(events.place[first + chosen] - events.place[source[chosen]], axis=1)
        lag = events.day[first + chosen] - events.day[source[chosen]]
        rows[name] = {"later_events": len(gain), "worst_events": len(worst), "their_gain": lost,
                      "most_probable_origin_older_than_300_days_percent": {"worst": float(100 * old[worst].mean()), "all": float(100 * old.mean())},
                      "part_of_the_rate_from_older_sources_percent_median": {"worst": float(100 * np.median((every[:, 0] - near)[worst] / np.exp(usual)[worst])),
                                                                              "all": float(100 * np.median((every[:, 0] - near) / np.exp(usual)))},
                      "part_of_the_rate_from_the_background_percent_median": {"worst": float(100 * np.median(background[worst] / np.exp(usual)[worst])),
                                                                               "all": float(100 * np.median(background / np.exp(usual)))},
                      "older_origins_of_the_worst": {"events": len(chosen), "different_origins": len(parents), "magnitude_median": float(np.median(events.magnitude[source[chosen]])),
                                                     "distance_km_median": float(np.median(distance)), "lag_days_median": float(np.median(lag)),
                                                     "magnitude_and_count_of_the_five_most_frequent": [[float(events.magnitude[parents[k]]), int(count[k])] for k in order]}}
        card.close(), both.close()
        run.say(name, json.dumps(rows[name]))
    common.write_json(options.out / "worst_events.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
