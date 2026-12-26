"""The fits of PROTOCOL.md. What is finished is kept, so a run can be started again.

    python run.py choose     --out results     the background of every catalogue, by the likelihood of later events
    python run.py limits     --out results     complete fits and limits, every catalogue and smallest magnitude
    python run.py smoothings --out results     a few limits with every background
    python run.py later      --out results     laws fitted on the first 70 % of the time, scored on the rest
    python run.py others     --out results     other changes of the data and of the model
    python run.py synthetic  --out results     catalogues drawn from four models of each catalogue, with known parents
    python run.py largest    --out results     one complete fit of the largest catalogue above its completeness
    python run.py all        --out results     everything, in this order
    [--only scsn-hs2011 ...]  [--development: the development catalogues instead of the external ones]
"""
import argparse
import ctypes
import json
import pathlib
import sys
import time
import traceback

import numpy as np

from common import (ARRAYS, DEVELOPMENT, ENDS, EXTERNAL, FEW, LATER, NONE, SHALLOW, SMOOTHINGS, amplitudes, catalogue, chosen, digest, expected, fit, fits_in, limits,
                    load, lost, main_of, on_card, smoothed, stamp, until, write_json)
from model import BOX, NAMES, WHOLE, Limit, Lists, nearest_earlier, outside, simulate, to_vector

SECOND = {"law": np.array([0.5, 1.0, 0.1, 1.0, 2.0, 0.2, 1.5]), "share": 0.2}         # another start, to see that the fit does not depend on it
# four models of the same catalogue: background from which it is drawn, and limit at which its law ends
WORLDS = {f"{kind} background, law {law}": (background, end) for kind, background in (("fine", "5 neighbours, at least 1 km"), ("smooth", "20 neighbours"))
          for law, end in (("without end", None), ("that ends", ENDS))}
SEEDS = 3


def say(*words):
    print(time.strftime("%H:%M:%S"), *words, flush=True)


def sound(row):
    """Whether a fit can carry a verdict."""
    return row["converged"] and not row["at_the_edge_of_the_box"]


def parts(result):
    """The scalars of a fit that go to the result file."""
    return {**{key: result[key] for key in ("pairs", "log_likelihood", "expected", "turns", "passes", "seconds", "converged", "last")},
            "law": dict(zip(NAMES, map(float, result["law"]))), "background_share": float(result["share"].mean()),
            "events_where_the_background_vanishes": int((result["background"] < 1e-12 * np.median(result["background"])).sum()),
            "at_the_edge_of_the_box": [name for name, x, (low, high) in zip(NAMES, to_vector(result["law"]), BOX) if min(x - low, high - x) < 1e-3]}


def compared(events, limit, result, reference, card=None):
    """A limited fit against the complete one of the same catalogue. ``card`` keeps the pairs of the limit."""
    n, left = len(events.m), events.span - events.day
    share, whole = result["share"].mean(), reference["share"].mean()
    ratio = result["background"] / reference["background"]
    body = {**parts(result), "change_percent": 100 * (share / whole - 1), "same_origin": float((result["origin"] == reference["origin"]).mean()),
            "mean_difference": float(np.abs(result["share"] - reference["share"]).mean()),
            "background_ratio_quantiles_5_50_95": np.quantile(ratio, (0.05, 0.5, 0.95)).tolist()}
    if limit is None or not limit.match:                                        # pairs cut and integral not: what is maximized is not the likelihood of a law
        body["log_likelihood"] = None
    else:
        body["log_likelihood_gain"] = result["log_likelihood"] - reference["log_likelihood"]
    if limit is not None:
        everything, within, size = expected(reference["law"], events.m, left), expected(reference["law"], events.m, left, limit), np.digitize(events.magnitude, (5, 6, 7))
        body["lost_percent_by_magnitude_of_the_source"] = {name: float(100 * (1 - within[size == k].sum() / everything[size == k].sum())) if (size == k).any() else None
                                                           for k, name in enumerate(("below 5", "5 to 6", "6 to 7", "7 or more"))}
        seen, own = lost(reference["law"], events.m, left, limit), lost(result["law"], events.m, left, limit)
        body.update(lost_percent=100 * seen, lost_percent_by_its_own_law=100 * own, predicted_change_percent=100 * seen * (1 - whole) / whole,
                    restored_change_percent=100 * ((1 - expected(result["law"], events.m, left).sum() / n) / whole - 1))
        kept_rates, integral = card.sums(reference["law"])[:, 0], expected(reference["law"], events.m, left, limit if limit.match else NONE).sum()
        two = amplitudes(reference["background"], kept_rates, reference["share"].sum(), integral)
        body["change_with_the_same_shapes_percent"] = 100 * (two.mean() / whole - 1)
    return body


def cut(card, events, limit, reference):
    """The fit with a limit, from the complete one, and what it changes."""
    card.keep(limit.reach2, limit.longest)
    result = fit(card, events, limit, reference)
    return result, compared(events, limit, result, reference, card)


# ------------------------------------------------------------------------------------------------------------------------ later events
def with_later(events, early):
    """Card with all the ``events`` and the Gaussians of the ``early`` ones."""
    width = None if early.width is None else np.concatenate((early.width, np.full(len(events.m) - len(early.m), 1e3)))
    return on_card(events._replace(width=width, area=early.area))


def score(card, events, early, result, limit, edges):
    """Logarithm of the rate at every event after the ``early`` ones, and number of events that the model expects between consecutive ``edges`` (days,
    from the end of the early period to that of the catalogue), with law and background of the fit on the early ones."""
    weight, cover = np.zeros(len(events.m)), limit if limit.match else NONE
    weight[:len(early.m)] = result["share"]
    card.keep(limit.reach2, limit.longest)
    rate = card.smooth(weight) / early.span + card.sums(result["law"])[:, 0]
    grown = [expected(result["law"], events.m, np.maximum(day - events.day, 0), cover).sum() + weight.sum() / early.span * day for day in edges]
    return np.log(rate[len(early.m):]), np.diff(grown)


def by_later_events(whole):
    """The background whose complete fit on the first half of the time gives the largest likelihood to the next fifth. The last 30 % is not looked at.
    The even background is scored but cannot be chosen."""
    seen, rows = until(whole, 0.7 * whole.span), {}
    for smoothing in SMOOTHINGS:
        early = smoothed(until(whole, 0.5 * whole.span), smoothing, whole)
        card, both = on_card(early), with_later(seen, early)
        result = fit(card, early)
        log, count = score(both, seen, early, result, NONE, (early.span, seen.span))
        rows[smoothing] = {**parts(result), "first_events": len(early.m), "later_events": len(log), "later_expected": float(count.sum()),
                           "later_log_likelihood": float(log.sum() - count.sum())}
        card.close(), both.close()
    return max((k for k in rows if SMOOTHINGS[k] and sound(rows[k])), key=lambda k: rows[k]["later_log_likelihood"]), rows


def run_choose(sets, out):
    for name, floors in sets.items():
        path = out / "choice" / f"{name}.json"
        if not path.exists():
            best, rows = by_later_events(load(name, main_of(floors)))
            write_json(path, {"catalogue": name, "smallest_magnitude": main_of(floors), "chosen": best, "smoothings": rows, **stamp()})
            say(name, "background chosen:", best, {k: round(v["later_log_likelihood"] - rows[best]["later_log_likelihood"], 1) for k, v in rows.items()})


def run_later(sets, out):
    """Laws fitted on the first 70 % of the time and scored on the rest: without any limit and, when it is matched, with their own one. The complete law and
    the one with 300 days are also fitted with the other Gaussian backgrounds, because the background was chosen with the complete law."""
    for name, floors in sets.items():
        path = out / "later" / f"{name}-{main_of(floors)}.json"
        if path.exists():
            continue
        events, best = load(name, main_of(floors)), chosen(name, out)
        first, everywhere = until(events, 0.7 * events.span), limits(events)
        day = events.day[len(first.m):]
        blocks = np.array_split(np.arange(len(day)), 20)                        # consecutive blocks of 1/20 of the later events
        edges = np.array([first.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [events.span])
        tables, reference, start, worst = {}, None, None, int(np.ceil(len(day) / 100))
        for smoothing in (best, *(key for key, value in SMOOTHINGS.items() if value and key != best)):
            early = smoothed(first, smoothing)
            card, both, table = on_card(early), with_later(events, early), limits(early)
            start = fit(card, early, start=start)
            fits = {"complete": (NONE, start)}
            if smoothing == best:
                fits["complete, every event counts for itself"] = NONE, fit(card, early, start=start, own=True)
            for label in LATER if smoothing == best else ("300 days, matched",):
                card.keep(table[label].reach2, table[label].longest)
                fits[label] = everywhere[label], fit(card, early, table[label], start)
            rows = tables[smoothing] = {}
            for label, (limit, result) in fits.items():
                for use, applied in (("without a limit", NONE), ("with its limit", limit)):
                    if applied.match and (use == "without a limit" or limit is not NONE):
                        log, count = score(both, events, early, result, applied, edges)
                        blockwise = np.array([log[block].sum() for block in blocks]) - count
                        if reference is None:                                   # the complete fit with the background of the catalogue
                            reference, usual = blockwise, log
                        gains = blockwise - reference           # its error comes from the blocks
                        rows[f"{label}; {use}"] = {"later_log_likelihood": float(blockwise.sum()), "later_expected": float(count.sum()), "gain": float(gains.sum()),
                                                   "gain_error": float(np.std(gains, ddof=1) * np.sqrt(len(gains))),
                                                   "gain_of_the_worst_percent_of_the_events": float(np.sort(log - usual)[:worst].sum()), "fit": parts(result)}
            card.close(), both.close()
        write_json(path, {"catalogue": name, "smallest_magnitude": main_of(floors), "background": best, "first_events": len(first.m), "later_events": len(day),
                          "scores": tables.pop(best), "other_backgrounds": tables, **stamp()})
        body = json.loads(path.read_text(encoding="utf-8"))
        say(name, main_of(floors), {k: (round(v["gain"], 1), round(v["gain_error"], 1)) for k, v in body["scores"].items()},
            {b: {k: round(v["gain"], 1) for k, v in rows.items()} for b, rows in body["other_backgrounds"].items()})


# ------------------------------------------------------------------------------------------------------------------------ limits
KEPT = ("law", "share", "background", "rate", "origin")


def kept(name, floor, out):
    """Arrays of the complete fit whose result file is in ``out``."""
    with np.load(ARRAYS / f"{name}-{floor}.npz") as data:
        arrays = {key: data[key] for key in KEPT}
    body = json.loads((out / "limits" / f"{name}-{floor}" / "complete.json").read_text(encoding="utf-8"))
    if body["arrays_sha256"] != digest(*arrays.values()):
        raise SystemExit(f"the arrays of {name} {floor} do not belong to {out}: delete the folder of its limits and start again")
    return {**arrays, "log_likelihood": body["log_likelihood"]}


def complete(card, events, name, floor, smoothing, out, starts):
    """The complete fit, from one or two starts; the better one is the reference. Its arrays are kept for the other experiments."""
    path = out / "limits" / f"{name}-{floor}" / "complete.json"
    if not path.exists():
        card.keep()
        results = [fit(card, events, start=start) for start in (None, {**SECOND, "share": np.full(len(events.m), SECOND["share"])})[:starts]]
        best = max(results, key=lambda r: r["log_likelihood"])
        ARRAYS.mkdir(parents=True, exist_ok=True)
        np.savez(ARRAYS / f"{name}-{floor}.npz", **{key: best[key] for key in KEPT})
        write_json(path, {"catalogue": name, "smallest_magnitude": floor, "background": smoothing, "events": len(events.m), "span_days": events.span, **parts(best),
                          "events_left_out": len(load(name, floor, repeated=True).m) - len(events.m),
                          "events_in_each_half_of_the_time": np.histogram(events.day, 2, (0, events.span))[0].tolist(),
                          "direct_aftershocks_per_event_within_days": {days: float(expected(best["law"], events.m, float(days)).mean()) for days in (300, 3650)},
                          "expected_outside_the_region_percent": 100 * outside(events, best["law"]), "starts": [parts(r) for r in results],
                          "input_sha256": digest(events.day, events.place, events.magnitude), "arrays_sha256": digest(*(best[key] for key in KEPT)), **stamp()})
        say(name, floor, len(events.m), "events:", [(round(r["share"].mean(), 4), r["passes"], round(r["seconds"], 1)) for r in results])
    return kept(name, floor, out)


def run_limits(sets, out):
    """The complete list of limits at the main smallest magnitude and a few of them at the others."""
    for name, floors in sets.items():
        smoothing = chosen(name, out)
        for floor in floors:
            events, folder, main = smoothed(load(name, floor), smoothing), out / "limits" / f"{name}-{floor}", floor == main_of(floors)
            card = on_card(events)
            reference = complete(card, events, name, floor, smoothing, out, 2 if main else 1)
            for label, limit in limits(events).items():
                path = folder / f"{label}.json"
                if (main or label in FEW) and fits_in(limit, events) and not path.exists():
                    write_json(path, {"limit": label, **cut(card, events, limit, reference)[1], **stamp()})
            path = folder / "10 nearest, whole.json"
            if main and not path.exists():
                result = fit(Lists(events, *nearest_earlier(events.day, events.place, 10), card), events, Limit(match=False), reference)
                write_json(path, {"limit": "10 nearest, whole", **compared(events, None, result, reference), **stamp()})
            card.close()
        say(name, "limits done")


def few(card, events, reference, **options):
    """A few limits against a complete fit of the same data and model."""
    table, rows = limits(events), {}
    for label in FEW:
        card.keep(table[label].reach2, table[label].longest)
        rows[label] = fit(card, events, table[label], reference, **options)
    return rows


def run_smoothings(sets, out):
    """Complete fit and a few limits with every background, at the main smallest magnitude."""
    for name, floors in sets.items():
        floor = main_of(floors)
        for smoothing in SMOOTHINGS:
            path = out / "smoothings" / f"{name}-{floor}" / f"{smoothing}.json"
            if path.exists():
                continue
            events = smoothed(load(name, floor), smoothing)
            card = on_card(events)
            reference, rows = fit(card, events, start=kept(name, floor, out)), {}
            for label in FEW:
                rows[label] = cut(card, events, limits(events)[label], reference)[1]
            card.close()
            write_json(path, {"catalogue": name, "smallest_magnitude": floor, "background": smoothing, "complete": parts(reference), "limits": rows, **stamp()})
            say(name, floor, smoothing, round(reference["share"].mean(), 4), {k: (round(v["change_percent"], 2), round(v["predicted_change_percent"], 2)) for k, v in rows.items()})


# ------------------------------------------------------------------------------------------------------------------------ other changes
def run_others(sets, out):
    for name, floors in sets.items():
        floor, smoothing = main_of(floors), chosen(name, out)
        path = out / "others" / f"{name}-{floor}.json"
        if path.exists():
            continue
        events, reference, rng = smoothed(load(name, floor), smoothing), kept(name, floor, out), np.random.default_rng(20261223)
        t, n, half = np.rint(events.day * 86_400e6).astype(np.int64), len(events.m), int(np.searchsorted(events.day, events.span / 2))
        km = 10.0 if name == "comcat-global" else 2.0
        north, east = rng.standard_normal((2, n)) * km / 111.2
        moved = catalogue(t, np.clip(events.latitude + north, -90, 90), events.longitude + east / np.maximum(0.02, np.cos(np.radians(events.latitude))), events.magnitude)
        card, body = on_card(events), {}
        known = fit(card, events, start=reference, opening=events.day[half])    # the first half gives aftershocks but is not explained
        card.close()
        alone = catalogue(t[half:], events.latitude[half:], events.longitude[half:], events.magnitude[half:])
        shaken = catalogue(t, events.latitude, events.longitude, events.magnitude + 0.1 * rng.standard_normal(n))
        data = {f"epicentres moved by {km:g} km": (smoothed(moved, smoothing), reference, reference["share"]),
                "magnitudes moved by 0.1": (smoothed(shaken, smoothing), reference, reference["share"]),
                "second half alone": (alone._replace(width=events.width[half:]), None, known["share"][half:])}
        for label, (other, start, same) in data.items():                        # against the same events with the data as they are
            card = on_card(other)
            result = fit(card, other, start=start)
            card.close()
            body[label] = {"complete": {**parts(result), "change_percent": 100 * (result["share"].mean() / same.mean() - 1)}}
        # the limits again, each one against the complete fit of the same row
        models = {"first 35 % of the time only as sources": (events, reference, dict(opening=0.35 * events.span)),
                  "background that changes in time, 4 years": (events, reference, dict(years=4.0)),
                  "background in which every event counts for itself": (events, reference, dict(own=True))}
        repeated = load(name, floor, repeated=True)
        if len(repeated.m) > 1.01 * n:
            models["events without a place of their own kept, moved by 0.5 km"] = (smoothed(repeated, smoothing), None, {})
        if name in SHALLOW:
            models["events of all depths"] = (smoothed(load(name, floor, deep=True), smoothing), None, {})
        for label, (other, start, options) in models.items():
            card, target = on_card(other), other.day >= options.get("opening", 0.0)
            whole = fit(card, other, start=start, **options)
            share = whole["share"][target].mean()
            body[label] = {"complete": {**parts(whole), "events": int(target.sum()), "background_share": float(share),
                                        "change_percent": 100 * (share / reference["share"][target].mean() - 1) if start else None}}
            for key, result in few(card, other, whole, **options).items():
                mine = result["share"][target].mean()
                body[label][key] = {**parts(result), "background_share": float(mine), "change_percent": 100 * (mine / share - 1)}
            card.close()
        write_json(path, {"catalogue": name, "smallest_magnitude": floor, "background": smoothing, "events": n, "fits": body, **stamp()})
        say(name, floor, {k: {l: None if r["change_percent"] is None else round(r["change_percent"], 2) for l, r in v.items()} for k, v in body.items()})


# ------------------------------------------------------------------------------------------------------------------------ synthetic catalogues
def run_synthetic(sets, out):
    """Catalogues drawn from the four models of each catalogue, at its largest smallest magnitude, each one fitted with the two backgrounds of the models."""
    for name, floors in sets.items():
        floor, sources = floors[0], {}
        for world, seed in ((world, seed) for world in WORLDS for seed in range(1, SEEDS + 1)):
            path = out / "synthetic" / f"{name}-{floor}, {world}, {seed}.json"
            if path.exists():
                continue
            background, end = WORLDS[world]
            if world not in sources:
                events = smoothed(load(name, floor), background)
                limit, card = NONE if end is None else limits(events)[end], on_card(events)
                card.keep(limit.reach2, limit.longest)
                sources[world] = events, fit(card, events, limit, kept(name, floor, out)), limit
                card.close()
            events, source, limit = sources[world]
            number = [seed, int(10 * floor), list(WORLDS).index(world), sorted({**EXTERNAL, **DEVELOPMENT}).index(name)]
            head = {"catalogue": f"synthetic, from {name} {floor}", "world": world, "seed": number, "source": parts(source)}
            try:
                t, latitude, longitude, magnitude, parent = simulate(events, source, number, min(limit.reach2, WHOLE), limit.longest)
            except RuntimeError as reason:
                write_json(path, {**head, "failed": str(reason), **stamp()})
                continue
            plain, truth, body = catalogue(t, latitude, longitude, magnitude), float((parent < 0).mean()), {}
            best, rows = by_later_events(plain)
            known = lambda r: {"error_percent": 100 * (r["share"].mean() / truth - 1), "right_origin": float((r["origin"] == parent).mean())}      # noqa: E731
            for smoothing in dict.fromkeys(background for background, _ in WORLDS.values()):
                drawn = smoothed(plain, smoothing)
                card = on_card(drawn)
                reference = fit(card, drawn)
                body[smoothing] = {"complete": {**parts(reference), **known(reference)}}
                for label in ("100 km, matched", "300 days, matched", ENDS):
                    result, row = cut(card, drawn, limits(drawn)[label], reference)
                    body[smoothing][label] = {**row, **known(result)}
                card.close()
            write_json(path, {**head, "events": len(t), "true_background_share": truth, "chosen": best, "choice": rows, "fits": body, **stamp()})
            say(name, floor, world, seed, len(t), "truth", round(truth, 4), "chosen", best, {s: {k: round(v["error_percent"], 1) for k, v in x.items()} for s, x in body.items()})


def run_largest(sets, out):
    """The complete fit of the largest catalogue above its completeness."""
    name, floor = ("scedc-qtm", 0.5) if "scedc-qtm" in sets else ("nrcan-full", 2.0)
    path = out / "largest" / f"{name}-{floor}.json"
    if name in sets and not path.exists():
        events = smoothed(load(name, floor), chosen(name, out))
        card = on_card(events)
        result = fit(card, events)
        card.close()
        write_json(path, {"catalogue": name, "smallest_magnitude": floor, "events": len(events.m), "span_days": events.span, **parts(result), **stamp()})
        say(name, floor, len(events.m), round(result["seconds"]), "s")


ACTIONS = {"choose": run_choose, "limits": run_limits, "smoothings": run_smoothings, "later": run_later, "others": run_others, "synthetic": run_synthetic,
           "largest": run_largest}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=(*ACTIONS, "all"))
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--development", action="store_true")
    options = parser.parse_args()
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(0x80000001))                    # Windows does not suspend the computer while this runs
    sets = {name: floors for name, floors in (DEVELOPMENT if options.development else EXTERNAL).items() if not options.only or name in options.only}
    failed = []
    for action in ACTIONS if options.action == "all" else (options.action,):
        for name, floors in sets.items():
            try:
                ACTIONS[action]({name: floors}, options.out)
            except Exception:                                                   # the other catalogues go on; decide.py stops if a file is missing
                traceback.print_exc()
                failed.append((action, name))
    if failed:
        sys.exit(f"failed: {failed}")
