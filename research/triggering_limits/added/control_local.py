"""Added after the freeze (section 9 of the protocol): the test with later events when the background changes with time and the law ends.

    python control_local.py --out ../results/added [--draws 20] [--only scsn-hs2011 ...]

Experiment E3 compares laws with a background that is constant in time. The main rival of a long memory is a place that is active for some years for another reason. Two
reviewers of the article asked what the test says then. From every external catalogue this program draws 20 whose law ends at 300 days and whose background changes in time,
differently from place to place: every Gaussian in space is multiplied by one in time around its event, as in other_models.py, 2, 5 or 10 years wide, whichever fits best.
Every catalogue goes through all the steps of the test as if it had been observed, that is, with a background that is constant in time, and is fitted without a limit and
with the limits of chance.py. Where the later events reject the end at 300 days, which is true here, a rejection in an observed catalogue can come from such a background.

Every catalogue has its own file, so the program can be stopped and started again. The models from which the catalogues are drawn are fitted in a process of their own,
because other_models.py changes the program of the card."""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile
import time

import numpy as np
from scipy.special import ndtr, ndtri

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import model                                                                  # noqa: E402
import run                                                                    # noqa: E402

END, YEARS = "300 days, matched", (2, 5, 10)


def fit_sources(name, path):
    """The three models of a catalogue whose law ends at 300 days; keeps the one with the largest likelihood."""
    from other_models import Local
    floor, results = common.main_of(common.EXTERNAL[name]), PACKAGE / "results"
    events = common.smoothed(common.load(name, floor), common.chosen(name, results))
    limit, found = common.limits(events)[END], {}
    for years in YEARS:
        engine = Local(events, float(years))
        engine.keep(limit.reach2, limit.longest)
        found[years] = common.fit(engine, events, limit, run.kept(name, floor, results))
        engine.close()
        if not run.sound(run.parts(found[years])):
            raise SystemExit(f"{name}, {years} years: the fit is not sound")
    best = max(found, key=lambda years: found[years]["log_likelihood"])
    np.savez(path, years=best, law=found[best]["law"], share=found[best]["share"], log_likelihoods=[found[years]["log_likelihood"] for years in YEARS],
             shares=[found[years]["share"].mean() for years in YEARS])


def simulate(events, law, share, years, seed, limit, most=4):
    """As run.simulate, but a background event gets its time from the Gaussian in time of the event around which it is drawn. With ``years`` None it is the same function."""
    rng, longest, reach2 = np.random.default_rng(seed), limit.longest, min(limit.reach2, run.WHOLE)
    least, (k0, a, c, p, D, g, q) = events.magnitude.min(), law
    count = rng.poisson(share.sum())
    centre = rng.choice(len(share), count, p=share / share.sum())
    offset = rng.standard_normal((count, 2)) * events.width[centre, None]
    place = model._moved(events.place[centre], np.hypot(*offset.T), np.arctan2(offset[:, 1], offset[:, 0]))
    if years is None:
        day = rng.random(count) * events.span
    else:
        wide, middle = 365.25 * years, events.day[centre]
        low, high = ndtr(-middle / wide), ndtr((events.span - middle) / wide)
        day = np.clip(middle + wide * ndtri(low + rng.random(count) * (high - low)), 0, events.span)
    magnitude = rng.choice(events.magnitude, count)
    parts, base, at = [(day, place, magnitude, np.full(count, -1))], 0, count
    while len(day):
        left = events.span - day
        children = rng.poisson(model.expected(law, magnitude - least, left, model.Limit(reach2, longest)))
        who = np.repeat(np.arange(len(day)), children)
        x, u = np.minimum(left[who], longest) / c, rng.random(len(who))
        lag = c * (np.expm1(u * np.log1p(x)) if abs(p - 1) < 1e-6 else np.expm1(np.log1p(u * np.expm1((1 - p) * np.log1p(x))) / (1 - p)))
        s2 = (D * np.exp(g * (magnitude[who] - least))) ** 2
        inside = -np.expm1(-q * np.log1p(reach2 / s2))
        r = np.sqrt(np.minimum(s2 * np.expm1(-np.log1p(-rng.random(len(who)) * inside) / q), reach2))
        place = model._moved(place[who], 2 * model.RADIUS_KM * np.arcsin(r / (2 * model.RADIUS_KM)), 2 * np.pi * rng.random(len(who)))
        day, magnitude = day[who] + lag, rng.choice(events.magnitude, len(who))
        parts.append((day, place, magnitude, who + base))
        base, at = at, at + len(who)
        if at > most * len(share):
            raise RuntimeError(f"more than {most} times the events of the original catalogue")
    day, place, magnitude, parent = (np.concatenate(x) for x in zip(*parts))
    order = np.argsort(day, kind="stable")
    rank = np.empty(len(order), np.int64)
    rank[order] = np.arange(len(order))
    parent = np.where(parent >= 0, rank[parent], -1)[order]
    latitude, longitude = np.degrees(np.arcsin(place[:, 2] / model.RADIUS_KM)), np.degrees(np.arctan2(place[:, 1], place[:, 0]))
    return np.rint(day[order] * 86_400e6).astype(np.int64), latitude[order], longitude[order], magnitude[order], parent


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--source", nargs=2, help=argparse.SUPPRESS)
    options = parser.parse_args()
    if options.source:
        return fit_sources(*options.source)
    import chance
    import control
    from later_ends import split
    run.SMOOTHINGS = {key: value for key, value in run.SMOOTHINGS.items() if value}                       # as in control.py
    names, results, sources = [name for name in common.EXTERNAL if not options.only or name in options.only], PACKAGE / "results", {}
    with tempfile.TemporaryDirectory() as folder:
        for name in names:
            path = pathlib.Path(folder) / f"{name}.npz"
            subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, "--source", name, path], check=True)
            with np.load(path) as kept:
                sources[name] = {key: kept[key] for key in kept.files}
            events = common.smoothed(common.load(name, common.main_of(common.EXTERNAL[name])), common.chosen(name, results))
            sources[name].update(events=events, limit=common.limits(events)[END], years=float(sources[name]["years"]))
            run.say(name, "width in time", sources[name]["years"], "log-likelihoods", np.round(sources[name]["log_likelihoods"], 1).tolist(), "shares", np.round(sources[name]["shares"], 4).tolist())
    first = sources[names[0]]
    ours, usual = (simulate(first["events"], first["law"], first["share"], None, [1], first["limit"]),
                   run.simulate(first["events"], {"law": first["law"], "share": first["share"]}, [1], min(first["limit"].reach2, run.WHOLE), first["limit"].longest))
    if not all(np.array_equal(a, b) for a, b in zip(ours, usual)):
        raise SystemExit("without the Gaussian in time the function must give the catalogue of run.simulate")
    for draw in range(1, options.draws + 1):
        for name in names:
            path, begin, source = options.out / "control_local" / f"{name}, {draw}.json", time.perf_counter(), sources[name]
            if path.exists():
                continue
            seed, stamp = [2026, 12, 24, list(common.EXTERNAL).index(name), draw], {"catalogue": name, "draw": draw, "width in time (years)": source["years"]}
            try:
                t, latitude, longitude, magnitude, parent = simulate(source["events"], source["law"], source["share"], source["years"], seed, source["limit"])
            except RuntimeError as reason:                                      # as in chance.py: the sequence did not die out
                common.write_json(path, {**stamp, "failed": str(reason), **common.stamp()})
                continue
            plain, truth, best = common.catalogue(t, latitude, longitude, magnitude), float((parent < 0).mean()), common.chosen(name, results)
            chosen, rows = run.by_later_events(plain)
            test = split(plain, chosen, control.compared(plain))
            whole, limits = chance.measured(common.smoothed(plain, best))
            common.write_json(path, {**stamp, "events": len(t), "true_background_share": truth, "right": best, "chosen": chosen, "test": test,
                                     "choice": {key: row["later_log_likelihood"] for key, row in rows.items()},
                                     "complete": {**run.parts(whole), "error_percent": 100 * (whole["share"].mean() / truth - 1)}, "limits": limits, **common.stamp()})
            run.say(name, draw, len(t), "truth", round(truth, 4), "complete", round(whole["share"].mean(), 4), {label: round(row["change_percent"], 1) for label, row in limits.items()},
                    "chosen", chosen, {label: (round(row["gain"]), round(row["error"]), round(row["gain_by_place_and_time"]), round(row["error_of_the_gain_by_place_and_time"]))
                                       for label, row in test["laws"].items()}, round(time.perf_counter() - begin), "s")
    if options.only:
        return
    summary = {}
    for name in names:
        files = [options.out / "control_local" / f"{name}, {draw}.json" for draw in range(1, options.draws + 1)]
        found = [body for body in (json.loads(path.read_text(encoding="utf-8")) for path in files) if "failed" not in body]
        tests = [body["test"] for body in found]
        labels = [label for label in control.LAWS if all(label in test["laws"] for test in tests)]
        summary[name] = {"catalogues": len(found), "width in time (years)": sources[name]["years"], "log_likelihoods": dict(zip(map(str, YEARS), sources[name]["log_likelihoods"].tolist())),
                         "right_background_chosen": sum(body["chosen"] == body["right"] for body in found), "true_background_share": [body["true_background_share"] for body in found],
                         "error_percent": [body["complete"]["error_percent"] for body in found],
                         "not sound": sum(not (test["sound"] and all(row["sound"] for row in test["laws"].values())) for test in tests),
                         "limits": {label: [body["limits"][label]["change_percent"] for body in found] for label in chance.LIMITS},
                         "later events": {key: [test[key] for test in tests] for key in ("later_events", "expected_without_an_end")},
                         "test": {label: {**{f"rejected, {part}": sum(control.rejected(test["laws"], label, part) for test in tests) for part in control.PARTS},
                                          **{key: [test["laws"][label][key] for test in tests] for pair in control.PARTS.values() for key in pair}} for label in labels}}
    common.write_json(options.out / "control_local.json", {"draws": options.draws, "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
