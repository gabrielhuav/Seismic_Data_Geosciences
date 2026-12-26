"""Added after the freeze (section 9 of the protocol): backgrounds beyond the edge of the list, where the chosen one was at the edge.

    python finer_backgrounds.py --out ../results/added

In two catalogues the background that later events chose is the finest one of the list: that with the smallest least width in scedc-qtm and that with the nearest
neighbour in comcat-global. This program scores finer ones with the rule of the protocol (fit on the first half of the time, likelihood of the next fifth) and
repeats, with each of them, the complete fit and four limits on the whole catalogue. The choice of the study does not change."""
import argparse
import json
import pathlib
import sys

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402

FINER = {"scedc-qtm": {"5 neighbours, at least 0.1 km": (5, 0.1), "3 neighbours, at least 0.25 km": (3, 0.25), "3 neighbours, at least 0.1 km": (3, 0.1),
                       "10 neighbours, at least 0.1 km": (10, 0.1)},
         "comcat-global": {"2 neighbours": (2, 5.0), "1 neighbour": (1, 5.0), "3 neighbours, at least 2 km": (3, 2.0)}}
LIMITS = ("100 km, matched", "300 days, matched", "1000 days, matched", "300 days, whole")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for name, finer in FINER.items():
        floor, best = common.main_of(common.EXTERNAL[name]), common.chosen(name, results)
        known = json.loads((results / "choice" / f"{name}.json").read_text(encoding="utf-8"))["smoothings"][best]
        events = common.load(name, floor)
        seen, half = run.until(events, 0.7 * events.span), run.until(events, 0.5 * events.span)
        table, body = common.limits(events), {}
        for label, pair in {best: common.SMOOTHINGS[best], **finer}.items():
            early = half._replace(width=common.widths(half.place, *pair), area=None)
            card, both = common.on_card(early), run.with_later(seen, early)
            first = common.fit(card, early)
            log, count = run.score(both, seen, early, first, run.NONE, (early.span, seen.span))
            card.close(), both.close()
            whole = events._replace(width=common.widths(events.place, *pair), area=None)
            card = common.on_card(whole)
            complete = common.fit(card, whole)
            body[label] = {"neighbour_and_least_width_km": pair, "gain_against_the_chosen_one": float(log.sum() - count.sum()) - known["later_log_likelihood"],
                           "complete": run.parts(complete), "limits": {limit: run.cut(card, whole, table[limit], complete)[1] for limit in LIMITS}}
            card.close()
            run.say(name, label, "gain", round(body[label]["gain_against_the_chosen_one"], 1), "share", round(body[label]["complete"]["background_share"], 4),
                    {limit: (round(row["change_percent"], 2), round(100 * row["same_origin"], 1)) for limit, row in body[label]["limits"].items()},
                    [run.sound(run.parts(first)), run.sound(body[label]["complete"]), *(run.sound(row) for row in body[label]["limits"].values())])
        if abs(body[best]["gain_against_the_chosen_one"]) > 1e-3:
            raise SystemExit(f"{name}: the score of the chosen background is not that of the study")
        rows[name] = {"smallest_magnitude": floor, "chosen": best, "backgrounds": body}
    common.write_json(options.out / "finer_backgrounds.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
