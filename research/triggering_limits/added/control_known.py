"""Added after the freeze (section 9 of the protocol): why can later events reject an end that is true? The test of control.py when the background is known.

    python control_known.py --out ../results/added [--draws 20] [--only comcat-global ...]

control.py found synthetic catalogues whose law ends at 300 days and in which the later events nevertheless reject that end. In them, as in an observed catalogue, the background has to be
estimated by smoothing the events. This program repeats the test in the same catalogues with the background from which they were drawn, which is known: the Gaussians of the observed
catalogue, weighted by the background probabilities of the law that was drawn, and constant in time. It holds that background, fits the seven constants of every law on the first 70 % of the
time, and compares the laws by the later events as control.py does. If the estimate of the background is what makes the test fail, the failures must disappear. The part of every gain by
place and time is given also apart for the events that are background in truth and for the aftershocks. Every catalogue has its own file, so the program can be stopped and started again."""
import argparse
import json
import pathlib
import sys

import numpy as np
from scipy.optimize import minimize

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import control                                                                # noqa: E402
import run                                                                    # noqa: E402
from card import Card                                                         # noqa: E402
from later_blocks import BLOCKS, error                                        # noqa: E402
from model import BOX, LEAST, START, climb, evaluate, to_law, to_vector       # noqa: E402

WORLD = "law that ends at 300 days"


def true_background(events, source, share):
    """Rate per day and km2 of the background from which ``events`` was drawn, at every one of them, and the background events that it expects per day."""
    extra = np.zeros(len(events.m))
    card = Card(np.concatenate((source.day, events.day)), np.concatenate((source.place, events.place)), np.concatenate((source.m, events.m)), np.concatenate((source.width, extra + 1e3)))
    rate = np.maximum(card.smooth(np.concatenate((share, extra)))[len(source.m):], LEAST) / source.span                       # the same least value as in the fits
    card.close()
    return rate, share.sum() / source.span


def fit(card, events, limit, background, start):
    """The seven constants of the law of largest likelihood when the background is held, whether they are sound, and their largest slope per event."""
    rest, curve, slope = (card, events, limit, background), None, np.inf
    v = minimize(lambda v: evaluate(v, *rest)[:2], start, jac=True, method="L-BFGS-B", bounds=BOX, options=dict(maxiter=60, maxls=8, maxcor=12, ftol=1e-9, gtol=1e-6)).x
    for _ in range(10):
        new, curve, slope, _ = climb(v, curve, *rest)
        moved, v = np.abs(new - v).max(), new
        if slope < 2e-5 and moved < 1e-3:
            break
    inside = min(min(x - low, high - x) for x, (low, high) in zip(v, BOX)) > 1e-3
    return v, bool(slope < 2e-5 and inside), float(slope)


def tested(events, parent, background, daily, limits):
    """The comparison of control.py with a background that is known; the same blocks and the same error."""
    early = run.until(events, 0.7 * events.span)._replace(area=1.0)              # the card asks for a background, which is not used here
    n, day = len(early.m), events.day[len(early.m):]
    blocks = np.array_split(np.arange(len(day)), BLOCKS)
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [events.span])
    card, both, start, body = common.on_card(early), run.with_later(events, early), to_vector(START), {"later_events": len(day), "laws": {}}
    for label, limit in {"": run.NONE, **limits}.items():
        card.keep(limit.reach2, limit.longest), both.keep(limit.reach2, limit.longest)
        v, sound, slope = fit(card, early, limit, background[:n], start)
        law = to_law(v)
        log = np.log(background[n:] + both.sums(law)[n:, 0])
        count = np.diff([run.expected(law, events.m, np.maximum(d - events.day, 0), limit).sum() + daily * d for d in edges])
        if not label:
            usual, usual_count, start = log, count, v
            body.update(expected_without_an_end=float(count.sum()), sound=sound, law=dict(zip(run.NAMES, map(float, law))))
            continue
        gains = np.array([(log - usual)[block].sum() for block in blocks]) - (count - usual_count)
        scaled = log - usual - np.log(count.sum() / usual_count.sum())
        placed = np.array([scaled[block].sum() for block in blocks])
        body["laws"][label] = {"gain": float(gains.sum()), "error": error(gains), "expected_later_events": float(count.sum()), "gain_by_place_and_time": float(placed.sum()),
                               "error_of_the_gain_by_place_and_time": error(placed), "on_the_background": float(scaled[parent[n:] < 0].sum()),
                               "on_the_aftershocks": float(scaled[parent[n:] >= 0].sum()), "sound": sound, "slope": slope}
    card.close(), both.close()
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--only", nargs="*")
    options = parser.parse_args()
    sources, names = {}, [name for name in common.EXTERNAL if not options.only or name in options.only]
    number = list(control.WORLDS).index(WORLD)
    for draw in range(1, options.draws + 1):
        for name in names:
            path = options.out / "control_known" / f"{name}, {WORLD}, {draw}.json"
            stored, index = json.loads((PACKAGE / "results" / "added" / "chance" / path.name).read_text(encoding="utf-8")), list(common.EXTERNAL).index(name)
            if path.exists() or "failed" in stored:
                continue
            events, _, _ = control.drawn(name, WORLD, draw, index, number, sources, stored)
            source, limit, law = sources[name, WORLD]
            parent = run.simulate(source, law, [2026, 12, 23, index, number, draw], min(limit.reach2, run.WHOLE), limit.longest)[4]
            background, daily = true_background(events, source, law["share"])
            body = tested(events, parent, background, daily, control.compared(events))
            common.write_json(path, {"catalogue": name, "world": WORLD, "draw": draw, "events": len(events.m), "background_events": int((parent < 0).sum()),
                                     "background_events_expected": float(daily * events.span), **body, **common.stamp()})
            run.say(name, WORLD, draw, {label: (round(row["gain"]), round(row["error"]), round(row["gain_by_place_and_time"]), round(row["on_the_background"]),
                                                round(row["on_the_aftershocks"]), row["sound"]) for label, row in body["laws"].items()})
    summary = {}
    for name in names:
        files = [options.out / "control_known" / f"{name}, {WORLD}, {draw}.json" for draw in range(1, options.draws + 1)]
        found = [json.loads(path.read_text(encoding="utf-8")) for path in files if path.exists()]
        summary[name] = {WORLD: {
            "catalogues": len(found), "not sound": sum(not (body["sound"] and all(row["sound"] for row in body["laws"].values())) for body in found),
            **{key: [body[key] for body in found] for key in ("later_events", "expected_without_an_end")},
            **{label: {**{f"rejected, {part}": sum(control.rejected(body["laws"], label, part) for body in found) for part in control.PARTS},
                       **{key: [body["laws"][label][key] for body in found] for key in ("gain", "error", "gain_by_place_and_time", "error_of_the_gain_by_place_and_time",
                                                                                       "on_the_background", "on_the_aftershocks")}}
               for label in control.LAWS if all(label in body["laws"] for body in found)}}}
    if not options.only:
        common.write_json(options.out / "control_known.json", {"draws": options.draws, "background": "known", "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
