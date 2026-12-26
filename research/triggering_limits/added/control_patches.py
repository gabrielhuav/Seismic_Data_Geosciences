"""Added after the freeze (section 9 of the protocol): the test with later events when the real background has details much finer than the smoothing of the fits.

    python control_patches.py --out ../results/added [--draws 5] [--only scsn-hs2011 ...]

A later event can lie close to an old one because the old one still triggers, or because both belong to the same small active place. A law without an end uses the old
events as a map of these places; a law that ends loses it. control.py, control_more.py and control_local.py draw catalogues whose law ends at 300 days from a background
as smooth as that of the fits. Here every background event is drawn from a Gaussian a tenth as wide (a quarter in ComCat), around the same events and with the same
probabilities. Two kinds are drawn from every external catalogue: with a background that is constant in time (the model of chance.py) and with one that changes in time (the
model of control_local.py). Each one goes through the same steps as an observed catalogue; the test is given the backgrounds of the article and no finer one.

The widths were chosen after trial catalogues, by the closeness of the later events to old ones, which the program gives for the observed catalogues and for synthetic ones of the
widths 1, 1/4, 1/10 and 1/30. The chosen width comes nearest to the observed closeness in HS2011, GC2025, GeoNet and ComCat; in QTM later events are closer to old ones than with
any of the widths. The experiment shows what such a background does to the test, not that the real one is like that.

Every catalogue has its own file, so the program can be stopped and started again."""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile
import time

import numpy as np
from numba import njit, prange

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
import control_local                                                          # noqa: E402

FINER, USUAL, OLD = {"comcat-global": 0.25}, 0.1, 300.0                            # how much narrower the Gaussians are
KINDS = ("constant", "changing")
KILOMETRES = (0.1, 0.3, 1, 3, 10, 30)
WIDTHS = (1, 1 / 4, 1 / 10, 1 / 30)


# ------------------------------------------------------------------------------------------------------------------------ closeness
@njit(parallel=True, cache=True)
def _nearest_old(day, place, first, age):
    out = np.empty(len(day) - first)
    for i in prange(first, len(day)):
        best = np.inf
        for j in range(i):
            if day[i] - day[j] <= age:
                break
            r2 = (place[i, 0] - place[j, 0]) ** 2 + (place[i, 1] - place[j, 1]) ** 2 + (place[i, 2] - place[j, 2]) ** 2
            if r2 < best:
                best = r2
        out[i - first] = np.sqrt(best)
    return out


def closeness(events):
    """Percentage of the events of the last 30 % of the time that have an event older than 300 days within each distance."""
    distance = _nearest_old(events.day, events.place, int(np.searchsorted(events.day, 0.7 * events.span, "right")), OLD)
    return {f"{km:g} km": 100 * float((distance <= km).mean()) for km in KILOMETRES}


# ------------------------------------------------------------------------------------------------------------------------ models
def sources_of(name, folder):
    """The two models whose law ends at 300 days, fitted to the observed catalogue as in chance.py and in control_local.py."""
    floor, results = common.main_of(common.EXTERNAL[name]), PACKAGE / "results"
    events = common.smoothed(common.load(name, floor), common.chosen(name, results))
    limit, card = common.limits(events)[control_local.END], common.on_card(events)
    card.keep(limit.reach2, limit.longest)
    constant = common.fit(card, events, limit, run.kept(name, floor, results))
    card.close()
    if not run.sound(run.parts(constant)):
        raise SystemExit(f"{name}: the fit is not sound")
    path = pathlib.Path(folder) / f"{name}.npz"                                # in a process of its own, as in control_local.py
    subprocess.run([sys.executable, "-B", "-X", "utf8", control_local.__file__, "--source", name, path], check=True)
    with np.load(path) as kept:
        changing = {key: kept[key] for key in kept.files}
    return events, limit, {"constant": (constant["law"], constant["share"], None), "changing": (changing["law"], changing["share"], float(changing["years"]))}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draws", type=int, default=5)
    parser.add_argument("--only", nargs="*")
    options = parser.parse_args()
    import chance
    import control
    from later_ends import split
    run.SMOOTHINGS = {key: value for key, value in run.SMOOTHINGS.items() if value}                       # as in control.py
    names, results, sources, near = [name for name in common.EXTERNAL if not options.only or name in options.only], PACKAGE / "results", {}, {}
    where = lambda name, kind, draw: options.out / "control_patches" / f"{name}, {kind}, {draw}.json"     # noqa: E731
    with tempfile.TemporaryDirectory() as folder:
        for name in names:
            sources[name] = events, limit, models = sources_of(name, folder)
            seed = [2026, 12, 25, 99, list(common.EXTERNAL).index(name)]
            near[name] = {"observed": closeness(events), **{f"{kind}, {width:.3g} times as wide": closeness(common.catalogue(*control_local.simulate(
                events._replace(width=width * events.width), law, share, years, seed, limit)[:4])) for kind, (law, share, years) in models.items() for width in WIDTHS}}
            run.say(name, {key: [round(v, 1) for v in row.values()] for key, row in near[name].items()})
    for draw in range(1, options.draws + 1):
        for name in names:
            events, limit, models = sources[name]
            for kind in KINDS:
                path, begin, (law, share, years) = where(name, kind, draw), time.perf_counter(), models[kind]
                if path.exists():
                    continue
                seed = [2026, 12, 25, 10, KINDS.index(kind), list(common.EXTERNAL).index(name), draw]
                stamp = {"catalogue": name, "kind": kind, "draw": draw, "width in time (years)": years, "width in space": FINER.get(name, USUAL)}
                try:
                    t, latitude, longitude, magnitude, parent = control_local.simulate(events._replace(width=FINER.get(name, USUAL) * events.width), law, share, years, seed, limit)
                except RuntimeError as reason:                                  # as in chance.py: the sequence did not die out
                    common.write_json(path, {**stamp, "failed": str(reason), **common.stamp()})
                    continue
                plain, truth, best = common.catalogue(t, latitude, longitude, magnitude), float((parent < 0).mean()), common.chosen(name, results)
                chosen, rows = run.by_later_events(plain)
                test = split(plain, chosen, control.compared(plain))
                whole, limits = chance.measured(common.smoothed(plain, best))
                common.write_json(path, {**stamp, "events": len(t), "true_background_share": truth, "right": best, "chosen": chosen, "test": test, "closeness": closeness(plain),
                                         "choice": {key: row["later_log_likelihood"] for key, row in rows.items()},
                                         "complete": {**run.parts(whole), "error_percent": 100 * (whole["share"].mean() / truth - 1)}, "limits": limits, **common.stamp()})
                run.say(name, kind, draw, len(t), "truth", round(truth, 4), "error", round(100 * (whole["share"].mean() / truth - 1), 1),
                        {label: (round(row["change_percent"], 1), round(row.get("gain", 0))) for label, row in limits.items()}, "chosen", chosen,
                        {label: (round(row["gain"]), round(row["error"]), round(row["gain_by_place_and_time"]), round(row["error_of_the_gain_by_place_and_time"]))
                         for label, row in test["laws"].items()}, round(time.perf_counter() - begin), "s")
    if options.only:
        return
    summary = {}
    for name in names:
        summary[name] = {"closeness": near[name], "kinds": {}}
        for kind in KINDS:
            found = [body for body in (json.loads(where(name, kind, draw).read_text(encoding="utf-8")) for draw in range(1, options.draws + 1)) if "failed" not in body]
            tests = [body["test"] for body in found]
            labels = [label for label in control.LAWS if all(label in test["laws"] for test in tests)]
            summary[name]["kinds"][kind] = {
                "catalogues": len(found), "width in time (years)": sources[name][2][kind][2], "chosen": [body["chosen"] for body in found],
                "true_background_share": [body["true_background_share"] for body in found], "error_percent": [body["complete"]["error_percent"] for body in found],
                "not sound": sum(not (test["sound"] and all(row["sound"] for row in test["laws"].values())) for test in tests), "closeness": [body["closeness"] for body in found],
                "limits": {label: [body["limits"][label]["change_percent"] for body in found] for label in chance.LIMITS},
                "later events": {key: [test[key] for test in tests] for key in ("later_events", "expected_without_an_end")},
                "test": {label: {**{f"rejected, {part}": sum(control.rejected(test["laws"], label, part) for test in tests) for part in control.PARTS},
                                 **{key: [test["laws"][label][key] for test in tests] for pair in control.PARTS.values() for key in pair}} for label in labels}}
    common.write_json(options.out / "control_patches.json", {"draws": options.draws, "width in space": {name: FINER.get(name, USUAL) for name in names}, "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
