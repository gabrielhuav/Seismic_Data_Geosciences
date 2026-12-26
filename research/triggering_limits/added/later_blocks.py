"""Added after the freeze (section 9 of the protocol): how sure the comparison by later events is, and what its gains consist of.

    python later_blocks.py --out ../results/added

Experiment E3 takes the error of a gain from 20 consecutive blocks with the same number of later events, and stores the gain and the error but not the blocks.
This program repeats its fits with the background of the catalogue and stops if a gain or an error differs from the stored one. For every law it gives the gain
of each block; the error from ten blocks of double size and the correlation of neighbouring blocks, because the error is too small if they depend on each other;
and two parts of the gain. One part comes from the number of later events that the law expects. The other is the gain that remains when the rate of each law is
multiplied by one number, so that it expects as many later events as there were: it says how well the law places them in space and time."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402

BLOCKS = 20


def error(values):
    return float(np.std(values, ddof=1) * np.sqrt(len(values)))


def neighbours(values):
    """Correlation of the gains of neighbouring blocks."""
    d = values - values.mean()
    return float((d[1:] * d[:-1]).sum() / (d * d).sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for name, floors in common.EXTERNAL.items():
        floor, best = common.main_of(floors), common.chosen(name, results)
        known = json.loads((results / "later" / f"{name}-{floor}.json").read_text(encoding="utf-8"))["scores"]
        events = common.load(name, floor)
        early = common.smoothed(run.until(events, 0.7 * events.span), best)
        first, day = len(early.m), events.day[len(early.m):]
        blocks = np.array_split(np.arange(len(day)), BLOCKS)
        edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [events.span])
        card, both, table, everywhere = common.on_card(early), run.with_later(events, early), common.limits(early), common.limits(events)
        start = common.fit(card, early)
        fits = {"complete; without a limit": (run.NONE, start), "complete, every event counts for itself; without a limit": (run.NONE, common.fit(card, early, start=start, own=True))}
        for label in run.LATER:
            card.keep(table[label].reach2, table[label].longest)
            limit = everywhere[label]                                            # a law that ends is applied with its end, one fitted with the whole integral without it
            fits[f"{label}; {'with its limit' if limit.match else 'without a limit'}"] = limit if limit.match else run.NONE, common.fit(card, early, table[label], start)
        body, usual, usual_count = {}, None, None
        for label, (limit, result) in fits.items():
            log, count = run.score(both, events, early, result, limit, edges)
            if usual is None:
                usual, usual_count = log, count
            gains = np.array([(log - usual)[block].sum() for block in blocks]) - (count - usual_count)
            for mine, theirs in ((gains.sum(), known[label]["gain"]), (error(gains), known[label]["gain_error"])):
                if abs(mine - theirs) > 1e-3 * max(1.0, abs(theirs)):
                    raise SystemExit(f"{name}, {label}: {mine}, not {theirs}")
            scaled = log - usual - np.log(count.sum() / usual_count.sum())       # every law scaled to the number of events that occurred
            placed = np.array([scaled[block].sum() for block in blocks])
            body[label] = {"gain": float(gains.sum()), "error_from_20_blocks": error(gains), "error_from_10_blocks": error(gains.reshape(-1, 2).sum(1)),
                           "correlation_of_neighbouring_blocks": neighbours(gains) if usual is not log else None,
                           "expected_later_events": float(count.sum()), "gain_by_the_number_of_events": float(gains.sum() - placed.sum()),
                           "gain_by_place_and_time": float(placed.sum()), "error_of_the_gain_by_place_and_time": error(placed), "gain_by_block": gains.tolist()}
        rows[name] = {"smallest_magnitude": floor, "background": best, "later_events": len(day), "days_of_the_blocks": np.diff(edges).tolist(), "laws": body}
        card.close(), both.close()
        run.say(name, len(day), {label: [round(row[key], 1) for key in ("gain", "error_from_20_blocks", "error_from_10_blocks", "gain_by_place_and_time",
                                                                         "error_of_the_gain_by_place_and_time", "expected_later_events")] for label, row in body.items()})
    common.write_json(options.out / "later_blocks.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
