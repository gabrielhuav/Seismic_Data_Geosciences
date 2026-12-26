"""Added after the freeze (section 9 of the protocol): where the law ends according to the data, in time and in distance.

    python ends.py --out ../results/added

Laws that end at each lag and at each distance of a list, always with the integral up to the same end, against the law without an end: likelihood on the whole
catalogue and on the later events (laws fitted on the first 70 % of the time, error from 20 blocks, as in experiment E3), and change of the background share. All
the laws have the same number of constants. To learn what the sign of a gain means, the same ends are fitted to 30 synthetic catalogues of experiment E5, those
with the fine background: 15 whose law has no end and 15 whose law ends at 300 days and 100 km. The programs of the study draw them again, and this one stops if a
catalogue differs from that of the study."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402

DAYS = (100, 200, 300, 500, 700, 1000, 1500, 2000, 3000, 4000, 5000, 7000, 10000)
KM = (25, 50, 70, 100, 150, 200, 300, 400, 700, 1000, 2000)


def ends(span):
    """The ends inside a catalogue of ``span`` days."""
    return {**{f"{days} days": common.Limit(np.inf, float(days), True) for days in DAYS if days < 0.95 * span},
            **{f"{km} km": common.Limit(float(common.chord2(km)), np.inf, True) for km in KM}}


def profile(events):
    """Every end on the whole catalogue, each one fitted from the law without an end."""
    card, body = common.on_card(events), {}
    whole = common.fit(card, events)
    for label, limit in ends(events.span).items():
        card.keep(limit.reach2, limit.longest)
        result = common.fit(card, events, limit, whole)
        body[label] = {"gain": result["log_likelihood"] - whole["log_likelihood"], "change_percent": 100 * (result["share"].mean() / whole["share"].mean() - 1),
                       "same_origin": float((result["origin"] == whole["origin"]).mean()), "sound": run.sound(run.parts(result)), "p": float(result["law"][3])}
    card.close()
    return body, whole


def later(events, smoothing, table):
    """The same ends judged by the later events."""
    early = common.smoothed(run.until(events, 0.7 * events.span), smoothing)
    day = events.day[len(early.m):]
    blocks = np.array_split(np.arange(len(day)), 20)
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [events.span])
    card, both = common.on_card(early), run.with_later(events, early)
    whole = common.fit(card, early)
    usual, usual_count = run.score(both, events, early, whole, run.NONE, edges)
    for label, limit in ends(events.span).items():
        card.keep(limit.reach2, limit.longest)
        result = common.fit(card, early, limit, whole)
        log, count = run.score(both, events, early, result, limit, edges)
        gains = np.array([(log - usual)[block].sum() for block in blocks]) - (count - usual_count)
        table[label].update(later_gain=float(gains.sum()), later_error=float(np.std(gains, ddof=1) * np.sqrt(len(gains))), later_sound=run.sound(run.parts(result)))
    card.close(), both.close()


def synthetic(name, floor, results):
    """The six catalogues with the fine background, drawn as in the study."""
    for world in [w for w in run.WORLDS if w.startswith("fine")]:
        background, end = run.WORLDS[world]
        events = common.smoothed(common.load(name, floor), background)
        limit, card = run.NONE if end is None else common.limits(events)[end], common.on_card(events)
        card.keep(limit.reach2, limit.longest)
        source = common.fit(card, events, limit, run.kept(name, floor, results))
        card.close()
        for seed in range(1, run.SEEDS + 1):
            stored = json.loads((results / "synthetic" / f"{name}-{floor}, {world}, {seed}.json").read_text(encoding="utf-8"))
            t, latitude, longitude, magnitude, parent = run.simulate(events, source, stored["seed"], min(limit.reach2, run.WHOLE), limit.longest)
            if len(t) != stored["events"] or abs((parent < 0).mean() - stored["true_background_share"]) > 1e-9:
                raise SystemExit(f"{name}, {world}, {seed}: not the catalogue of the study")
            yield world, seed, common.smoothed(common.catalogue(t, latitude, longitude, magnitude), background)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for name, floors in common.EXTERNAL.items():
        floor, best, finished = common.main_of(floors), common.chosen(name, results), options.out / "ends" / f"{name}.json"
        if finished.exists():                                                   # an interrupted run goes on with the next catalogue
            rows[name] = json.loads(finished.read_text(encoding="utf-8"))
            continue
        events = common.smoothed(common.load(name, floor), best)
        observed, _ = profile(events)
        later(events, best, observed)
        run.say(name, floor, {label: (round(row["gain"]), round(row["later_gain"]), round(row["later_error"]), round(row["change_percent"], 1)) for label, row in observed.items()})
        drawn = {}
        for world, seed, catalogue in synthetic(name, floors[0], results):
            drawn.setdefault(world, []).append({label: row["gain"] for label, row in profile(catalogue)[0].items()})
        for world, gains in drawn.items():
            run.say(name, world, {label: [round(row[label]) for row in gains] for label in gains[0]})
        rows[name] = {"smallest_magnitude": floor, "background": best, "span_days": events.span, "observed": observed,
                      "gains_in_synthetic_catalogues": {"smallest_magnitude": floors[0], **drawn}}
        common.write_json(finished, rows[name])
    common.write_json(options.out / "ends.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
