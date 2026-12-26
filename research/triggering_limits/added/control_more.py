"""Added after the freeze (section 9 of the protocol): more synthetic catalogues for the frequency with which the test with later events rejects a true end.

    python control_more.py --out ../results/added [--name comcat-global] [--from 21] [--to 100]

Among the 20 catalogues that control.py made from ComCat with a law that ends at 300 days the later events rejected that end in 3, too few for a frequency. A reviewer of
the article asked for more. This program draws 80 more, a number fixed before any of them was seen, with the seeds that follow those of chance.py, and gives each one the
steps of control.py (background chosen by the events between 50 and 70 % of the time, and the background from which it was drawn) and of control_known.py (the true
background). Every catalogue has its own file, so the program can be stopped and started again."""
import argparse
import json
import pathlib
import sys
import time

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import control                                                                # noqa: E402
import control_known                                                          # noqa: E402
import run                                                                    # noqa: E402
from later_ends import split                                                  # noqa: E402

WORLD, TESTS = "law that ends at 300 days", ("with the background chosen", "with the right background", "with the true background")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--name", default="comcat-global")
    parser.add_argument("--from", type=int, default=21, dest="first")
    parser.add_argument("--to", type=int, default=100, dest="last")
    options = parser.parse_args()
    name, results = options.name, PACKAGE / "results"
    index, number, floor, right = list(common.EXTERNAL).index(name), list(control.WORLDS).index(WORLD), common.main_of(common.EXTERNAL[name]), common.chosen(name, results)
    run.SMOOTHINGS = {key: value for key, value in run.SMOOTHINGS.items() if value}                       # as in control.py
    observed = common.smoothed(common.load(name, floor), right)
    limit, card = common.limits(observed)[control.WORLDS[WORLD]], common.on_card(observed)
    card.keep(limit.reach2, limit.longest)
    source = common.fit(card, observed, limit, run.kept(name, floor, results))
    card.close()

    def draw_one(draw):
        t, latitude, longitude, magnitude, parent = run.simulate(observed, source, [2026, 12, 23, index, number, draw], min(limit.reach2, run.WHOLE), limit.longest)
        return common.catalogue(t, latitude, longitude, magnitude), parent

    known = json.loads((options.out / "chance" / f"{name}, {WORLD}, 1.json").read_text(encoding="utf-8"))
    events, parent = draw_one(1)
    if len(events.m) != known["events"] or abs((parent < 0).mean() - known["true_background_share"]) > 1e-12:
        raise SystemExit("the first catalogue is not that of chance.py")
    for draw in range(options.first, options.last + 1):
        path, begin = options.out / "control_more" / f"{name}, {WORLD}, {draw}.json", time.perf_counter()
        if path.exists():
            continue
        events, parent = draw_one(draw)
        chosen, rows = run.by_later_events(events)
        limits = control.compared(events)
        body = {TESTS[0]: split(events, chosen, limits)}
        body[TESTS[1]] = body[TESTS[0]] if chosen == right else split(events, right, limits)
        background, daily = control_known.true_background(events, observed, source["share"])
        body[TESTS[2]] = control_known.tested(events, parent, background, daily, limits)
        common.write_json(path, {"catalogue": name, "world": WORLD, "draw": draw, "events": len(events.m), "true_background_share": float((parent < 0).mean()), "right": right,
                                 "chosen": chosen, "choice": {key: row["later_log_likelihood"] for key, row in rows.items()}, "tests": body, **common.stamp()})
        run.say(draw, "chosen", chosen, {which[9:]: {label: (round(row["gain"]), round(row["error"])) for label, row in test["laws"].items()} for which, test in body.items()},
                round(time.perf_counter() - begin), "s")
    files = [options.out / "control_more" / f"{name}, {WORLD}, {draw}.json" for draw in range(options.first, options.last + 1)]
    found = [json.loads(path.read_text(encoding="utf-8")) for path in files]
    summary = {"catalogues": len(found), "draws": [options.first, options.last], "right_background_chosen": sum(body["chosen"] == right for body in found)}
    for which in TESTS:
        tests = [body["tests"][which] for body in found]
        summary[which] = {"not sound": sum(not (test["sound"] and all(row["sound"] for row in test["laws"].values())) for test in tests),
                          **{label: {**{f"rejected, {part}": sum(control.rejected(test["laws"], label, part) for test in tests) for part in control.PARTS},
                                     **{key: [test["laws"][label][key] for test in tests] for pair in control.PARTS.values() for key in pair}} for label in tests[0]["laws"]}}
    common.write_json(options.out / "control_more.json", {"catalogues": {name: {WORLD: summary}}, **common.stamp()})


if __name__ == "__main__":
    main()
