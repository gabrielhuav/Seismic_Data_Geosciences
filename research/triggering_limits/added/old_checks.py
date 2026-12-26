"""Added after the freeze (section 9 of the protocol): does the answer of old_parents.py depend on the background, on the past that a catalogue does not have, or on
one part of the catalogue?

    python old_checks.py --out ../results/added [--draws 5] [--only scsn-hs2011 ...] [--part backgrounds|halves|past]

backgrounds   The background and the old pairs compete for the same clusters. In the observed catalogues, the laws of their own for the pairs above 10, 100 and 300 days are fitted
              again with each of the eight Gaussian backgrounds of the study and with a second, finer scale, a third or a tenth as wide (two_scales.py).
halves        Every observed catalogue is cut into two parts, GeoNet at the start of 2012 and the others at half of their time, as in halves.py, and each part is fitted as a catalogue of
              its own, with the smoothing chosen for the whole one. A few great earthquakes can decide what happens after long lags, and they are not the same ones in both parts.
              GeoNet since 2012 gave another answer than the nine other parts. Its b-value is low, above all north-east of the country, as if many small events were missing there. GeoNet
              is therefore fitted again, whole and in both parts, without the events north of 36.5 degrees south or east of 180 degrees; this border was chosen after that result.
past          An observed catalogue does not contain the parents that occurred before its start, whose late aftershocks have to be explained by other events. Synthetic catalogues
              whose law has no end are drawn over twice the time, and only their second half is kept, so that they lack their past too.

The events are those above the largest smallest magnitude of each catalogue, as in old_parents.py. The other backgrounds and the catalogues without a past were calculated for HS2011 and GC2025
only, as the synthetic catalogues there. Every fit or catalogue has its own file, so the program can be stopped and started again."""
import argparse
import json
import pathlib
import sys
import time

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import halves                                                                 # noqa: E402
import old_parents                                                            # noqa: E402
import run                                                                    # noqa: E402
import two_scales                                                             # noqa: E402

DAYS = (10, 100, 300)
KEPT = ("alpha", "error of alpha", "alpha of the old pairs", "error of alpha of the old pairs", "p of the old pairs", "background_share", "gain_on_the_fitted_events", "expected", "at_the_edge", "converged")


def backgrounds(plain, best):
    """The version of the background, the events with it and the factor of its second scale."""
    for version, widths in common.SMOOTHINGS.items():
        if widths is not None:
            yield version, common.smoothed(plain, version), None
    for factor in ("1/3", "1/10"):
        yield f"{best}, second scale {factor}", common.smoothed(plain, best), two_scales.FACTORS[factor]


def with_background(events, factor):
    engine = two_scales.cards(events, factor)
    whole = common.fit(engine, events)
    body = {"complete": {"alpha": float(whole["law"][1]), "p": float(whole["law"][3]), "background_share": float(whole["share"].mean()), "log_likelihood": whole["log_likelihood"],
                         "sound": run.sound(run.parts(whole))}, "forms": {}}
    for days in DAYS:
        form = old_parents.Own(engine, events, days)
        found = old_parents.row(form, old_parents.fit(form, whole), whole)
        body["forms"][f"own law after {days} days"] = {key: found[key] for key in KEPT}
    engine.close()
    return body


def in_two(name, plain):
    """The two parts of a catalogue, each one as a catalogue of its own."""
    cut = plain.span / 2
    if name in halves.CHANGE:
        cut = (np.datetime64(halves.CHANGE[name], "us") - halves.first_instant(name, common.EXTERNAL[name][0])) / np.timedelta64(86_400_000_000, "us")
    microseconds = np.rint(plain.day * 86_400e6).astype(np.int64)
    for part, inside in (("first part", plain.day < cut), ("second part", plain.day >= cut)):
        yield part, common.catalogue(microseconds[inside], plain.latitude[inside], plain.longitude[inside], plain.magnitude[inside])


def b_value(magnitude, floor):
    """Of largest likelihood for magnitudes given in steps of 0.1 or 0.01, or without steps."""
    step = next((step for step in (0.1, 0.01) if np.allclose(magnitude / step, np.rint(magnitude / step), atol=1e-6)), 0.0)
    return float(1 / (np.log(10) * (magnitude.mean() - (floor - step / 2))))


def pieces(name, plain):
    """The two parts and, in GeoNet, all the years and both parts without the sea to the north-east, and that sea alone."""
    yield from in_two(name, plain)
    if name == "geonet-nz":
        for part, events in (("all the years", plain), *in_two(name, plain)):
            near = (events.latitude <= -36.5) & (events.longitude > 0)
            for where, inside in (("without the north-east", near), ("only the north-east", ~near)):
                yield f"{part} {where}", common.catalogue(np.rint(events.day[inside] * 86_400e6).astype(np.int64), events.latitude[inside], events.longitude[inside], events.magnitude[inside])


def with_a_past(events, law, share, seed):
    """A catalogue drawn from the law without an end over twice the time, without its first half."""
    both = old_parents.simulate(events._replace(span=2 * events.span), law, 2 * share, seed, most=8)
    late = both.day >= events.span
    return common.catalogue(np.rint(both.day[late] * 86_400e6).astype(np.int64), both.latitude[late], both.longitude[late], both.magnitude[late])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draws", type=int, default=5)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--part", choices=("backgrounds", "halves", "past"))
    options = parser.parse_args()
    names, results = [name for name in common.EXTERNAL if not options.only or name in options.only], PACKAGE / "results"
    where = lambda name, what: options.out / "old_checks" / f"{name}, {what.replace('/', ' in ')}.json"                                         # noqa: E731
    read = lambda name, what: json.loads(where(name, what).read_text(encoding="utf-8"))                                                          # noqa: E731
    tested = [name for name in names if name in old_parents.TESTED]
    versions = {name: [version for version, _, _ in backgrounds(common.load(name, common.EXTERNAL[name][0]), common.chosen(name, results))] for name in tested}
    for name in names:
        best, plain = common.chosen(name, results), common.load(name, common.EXTERNAL[name][0])
        for part, events in pieces(name, plain) if options.part in (None, "halves") else ():
            if where(name, part).exists():
                continue
            begin, body = time.perf_counter(), with_background(common.smoothed(events, best), None)
            large = np.sort(events.magnitude)[::-1][:3]
            common.write_json(where(name, part), {"catalogue": name, "part": part, "events": len(events.m), "days": events.span, "largest magnitudes": [float(x) for x in large],
                                                  "b_value": b_value(events.magnitude, common.EXTERNAL[name][0]), **body, **common.stamp()})
            run.say(name, part, len(events.m), round(events.span), "largest", large, "alpha", round(body["complete"]["alpha"], 2), "share", round(body["complete"]["background_share"], 3),
                    {label.split()[-2]: (round(row["alpha of the old pairs"], 2), round(row["error of alpha of the old pairs"], 2), round(row["expected"][1])) for label, row in body["forms"].items()},
                    "converged", all(row["converged"] for row in body["forms"].values()), round(time.perf_counter() - begin), "s")
        for version, events, factor in backgrounds(plain, best) if name in tested and options.part in (None, "backgrounds") else ():
            if where(name, version).exists():
                continue
            begin, body = time.perf_counter(), with_background(events, factor)
            common.write_json(where(name, version), {"catalogue": name, "background": version, "smallest_magnitude": common.EXTERNAL[name][0], **body, **common.stamp()})
            run.say(name, version, "alpha", round(body["complete"]["alpha"], 2), "share", round(body["complete"]["background_share"], 3),
                    {label.split()[-2]: (round(row["alpha of the old pairs"], 2), round(row["error of alpha of the old pairs"], 2)) for label, row in body["forms"].items()},
                    "converged", all(row["converged"] for row in body["forms"].values()), round(time.perf_counter() - begin), "s")
    for name in tested:
        missing = [draw for draw in range(1, options.draws + 1) if options.part in (None, "past") and not where(name, f"past, {draw}").exists()]
        if missing:
            best = common.chosen(name, results)
            events = common.smoothed(common.load(name, common.EXTERNAL[name][0]), best)
            engine = common.on_card(events)
            whole = common.fit(engine, events)
            engine.close()
        for draw in missing:
            begin, stamp = time.perf_counter(), {"catalogue": name, "world": "past", "draw": draw, "true law": [float(x) for x in whole["law"]]}
            try:
                plain = with_a_past(events, whole["law"], whole["share"], [2026, 12, 25, 21, list(common.EXTERNAL).index(name), draw])
            except RuntimeError as reason:
                common.write_json(where(name, f"past, {draw}"), {**stamp, "failed": str(reason), **common.stamp()})
                continue
            _, body = old_parents.measured(plain, best)
            body.pop("fit")
            common.write_json(where(name, f"past, {draw}"), {**stamp, **body, **common.stamp()})
            run.say(name, "past", draw, len(plain.m), old_parents.said(body), "converged", all(row["converged"] for row in body["forms"].values()), round(time.perf_counter() - begin), "s")
    if options.only or options.part:
        return
    summary = {}
    for name in names:
        summary[name] = {"halves": {part: {key: value for key, value in read(name, part).items() if key in ("events", "days", "largest magnitudes", "b_value", "complete", "forms")}
                                    for part, _ in pieces(name, common.load(name, common.EXTERNAL[name][0]))}}
        if name not in tested:
            continue
        past = [body for body in (read(name, f"past, {draw}") for draw in range(1, options.draws + 1)) if "failed" not in body]
        summary[name] |= {"backgrounds": {version: {key: value for key, value in read(name, version).items() if key in ("complete", "forms")} for version in versions[name]},
                         "past": {"catalogues": len(past), "true law": past[0]["true law"], "forms": {label: {key: [body["forms"][label][key] for body in past] for key in past[0]["forms"][label] if key not in ("law", "law of the old pairs", "turns", "seconds")}
                                                                     for label in past[0]["forms"]}}}
    common.write_json(options.out / "old_checks.json", {"draws": options.draws, "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
