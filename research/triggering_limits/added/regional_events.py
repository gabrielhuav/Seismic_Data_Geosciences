"""Added on 29 December 2026, after all the results were known: scsn-hs2011 without the events that its authors code as regional.

    python regional_events.py --out ../results/added/regional_events.json
    python regional_events.py --update-counterparts
    python regional_events.py --check-counterparts

Hauksson et al. (2012) code events outside the reporting area of the network as "re" and warn that their hypocentres are less well constrained. The sealed programs keep them. Here the code is read
from the original files, and the main results of this catalogue are calculated twice with the same sealed functions: with every event, which has to give the stored results again, and without the
regional ones. The smoothing is chosen again. The full run needs an NVIDIA card.

The last two commands need only NumPy, the prepared catalogues and the original HS2011 file with its manifest. Both use M >= 2.5 in each catalogue, before reducing repeated epicentres.
The update replaces only counterparts_in_scsn_gc2025 in the existing result. The timestamp, environment and sources still describe the original fits. The check makes no changes."""
import argparse
import collections
import hashlib
import json
import lzma
import os
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
RAW = PACKAGE.parents[1] / "research-data" / "catalogs"
os.environ.setdefault("NUMBA_CACHE_DIR", str(PACKAGE.parents[1] / "outputs" / "triggering_limits" / "compiled"))
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added"), str(PACKAGE.parent / "exact_parent_search" / "python")]
from count_geometry import PREPARED, count, distance, sample                   # noqa: E402

NAME, OTHER, FLOOR = "scsn-hs2011", "scsn-gc2025", 2.5
FILES = {NAME: "hs_1981_2011_06_comb_K2_A.cat_so_SCSN_v01.xz", OTHER: "sc_1981_2025_1d_3d_gc_soda_noqb_10_1_SCSN.gc.xz"}
CODES = ("le", "re", "ex", "ts", "qb", "sn", "nt", "uk")
FITS = ("100 km, matched", "300 days, matched", "1000 days, matched", "300 days, whole")
SCORED = ("100 km, matched", "300 days, matched", "1000 days, matched")


def codes(name):
    """Event identifier: code of the original file."""
    with lzma.open(RAW / name / FILES[name], "rt", encoding="ascii") as handle:
        return {row[6]: next((word for word in row[11:] if word in CODES), "none") for row in map(str.split, handle)}


def columns(name):
    with np.load(PREPARED / f"{name}.npz") as data:
        t, latitude, longitude, magnitude, key = (data[k] for k in ("t_us", "lat", "lon", "mag", "key"))
    found = codes(name)
    return t, latitude, longitude, np.where(np.isfinite(magnitude), magnitude, -99.0), np.array([found[k.decode()] for k in key])


def described(name):
    """How many events have each code, and where and how large the regional ones are."""
    t, latitude, longitude, magnitude, code = columns(name)
    body = {"events": {f"{floor:g}": dict(collections.Counter(code[magnitude >= floor - 1e-9].tolist())) for floor in (2.0, 2.5, 3.0)}}
    for which in ("le", "re"):
        own = magnitude[(code == which) & (magnitude > 0)]
        bins, counts = np.unique(np.round(own * 10).astype(int), return_counts=True)
        body[which] = {"mode": bins[counts.argmax()] / 10, "largest": float(own.max()), "median_latitude": float(np.median(latitude[(code == which) & (magnitude >= FLOOR - 1e-9)])),
                       "median_longitude": float(np.median(longitude[(code == which) & (magnitude >= FLOOR - 1e-9)]))}
    return body


def shared():
    """Count each HS2011 row once if at least one GC2025 row meets both inclusive limits."""
    hashes = json.loads((PACKAGE / "FREEZE.json").read_text(encoding="utf-8"))["seals"][-1]["sha256"]
    for name in (NAME, OTHER):
        path = PREPARED / f"{name}.npz"
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path.name]:
            raise ValueError(f"Prepared catalogue differs from the seal: {name}")
    packed = json.loads((RAW / NAME / "manifest.json").read_text(encoding="utf-8"))["files"][0]["packed"]
    if hashlib.sha256((RAW / NAME / FILES[NAME]).read_bytes()).hexdigest() != packed["sha256"]:
        raise ValueError("HS2011 event codes come from a file that differs from the manifest")

    # No reduction or displacement of repeated epicentres. Only HS2011 supplies event codes.
    t, lat, lon, mag, code = columns(NAME)
    t, lat, lon, code = (column[mag >= FLOOR] for column in (t, lat, lon, code))
    with np.load(PREPARED / f"{OTHER}.npz") as data:
        mag2 = data["mag"]
        keep = np.isfinite(mag2) & (mag2 >= FLOOR)
        t2, lat2, lon2 = (data[key][keep] for key in ("t_us", "lat", "lon"))
    order = np.argsort(t2, kind="stable")
    t2, lat2, lon2 = (column[order] for column in (t2, lat2, lon2))
    seconds, kilometres = 2, 10
    low = np.searchsorted(t2, t - seconds * 1_000_000)
    high = np.searchsorted(t2, t + seconds * 1_000_000, side="right")
    hit = np.zeros(len(t), dtype=bool)
    for i in np.flatnonzero(high > low):
        window = slice(low[i], high[i])
        hit[i] = np.any(distance(lat2[window], lon2[window], lat[i], lon[i]) <= kilometres)

    body = {"criteria": {"smallest_magnitude_in_both": FLOOR, "seconds": seconds, "kilometres": kilometres,
                         "distance": "great-circle arc, radius 6367.3 km", "epicentres": "original, including repeats"},
            "gc2025_events": len(t2), "all": {"events": len(t), "with_a_counterpart": int(hit.sum())}}
    for which in ("le", "re"):
        own = hit[code == which]
        body[which] = {"events": len(own), "with_a_counterpart": int(own.sum())}
    for key, total in body["all"].items():
        if total != body["le"][key] + body["re"][key]:
            raise ValueError(f"Local and regional counts do not sum to all HS2011 {key}")
    return body


def counterparts_only(path, update):
    body = json.loads(path.read_text(encoding="utf-8"))
    if body["catalogue"] != NAME or body["smallest_magnitude"] != FLOOR:
        raise ValueError("Expected the HS2011 result at its main threshold")
    result = shared()
    counts = {name: body["codes"][name]["events"][f"{FLOOR:g}"] for name in FILES}
    if counts[NAME] != {code: result[code]["events"] for code in ("le", "re")} or sum(counts[OTHER].values()) != result["gc2025_events"]:
        raise ValueError("Catalogue sizes disagree with the original event counts")
    if update:
        body["counterparts_in_scsn_gc2025"] = result
        part = path.with_suffix(".part")
        part.write_text(json.dumps(body, indent=1, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
        os.replace(part, path)
    elif body["counterparts_in_scsn_gc2025"] != result:
        raise ValueError(f"Counterparts differ from {path}")
    print(json.dumps(result, indent=2))


def largest():
    """Codes of the main events of HS2011 in the largest class at 300 to 1000 days, by whether GC2025 has the same identifier among its own (count_geometry.py)."""
    hashes, code = json.loads((PACKAGE / "FREEZE.json").read_text(encoding="utf-8"))["seals"][-1]["sha256"], codes(NAME)
    ids = {name: {row[0] for row in count(sample(name, FLOOR, hashes), FLOOR, 1.0, [100, 300])[1]} for name in (NAME, OTHER)}
    return {"shared": dict(collections.Counter(code[key] for key in ids[NAME] & ids[OTHER])), "only_in_hs2011": dict(collections.Counter(code[key] for key in ids[NAME] - ids[OTHER]))}


def events_of(without):
    """Events of the fit at the main threshold, as common.load makes them, with or without the regional ones."""
    import common

    t, latitude, longitude, magnitude, code = columns(NAME)
    keep = magnitude >= FLOOR - 1e-9
    if without:
        keep &= code != "re"
    order = np.argsort(t[keep], kind="stable")
    t, latitude, longitude, magnitude = (x[keep][order] for x in (t, latitude, longitude, magnitude))
    again = common.repeats(latitude, longitude, magnitude)
    return common.catalogue(*(x[~again] for x in (t, latitude, longitude, magnitude)))


def fitted(events, smoothing):
    """The complete fit and the limits compared most."""
    import common
    import run

    events = common.smoothed(events, smoothing)
    card = common.on_card(events)
    reference, table = common.fit(card, events), common.limits(events)
    body = {"complete": run.parts(reference), **{label: run.cut(card, events, table[label], reference)[1] for label in FITS}}
    card.close()
    return body


def assessed(blocks):
    total, spread = float(blocks.sum()), float(np.std(blocks, ddof=1) * np.sqrt(len(blocks)))
    return {"total": total, "dispersion": spread, "position": "below" if total < -2 * spread else "above" if total > 2 * spread else "within"}


def scored(events, smoothing):
    """G, S and F with 20 blocks for laws fitted on the first 70 % of the time, as in run_later and score_sensitivity.py."""
    import common
    import run

    first, everywhere = common.until(events, 0.7 * events.span), common.limits(events)
    day = events.day[len(first.m):]
    blocks = np.array_split(np.arange(len(day)), 20)
    edges = np.array([first.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [events.span])
    early = common.smoothed(first, smoothing)
    card, both, table = common.on_card(early), run.with_later(events, early), common.limits(early)
    complete = common.fit(card, early)
    usual, integral = run.score(both, events, early, complete, common.NONE, edges)
    number, n = np.array([len(b) for b in blocks]), len(day)
    body = {"later_events": n, "integral_of_the_complete_law": float(integral.sum()), "sound": run.sound(run.parts(complete)), "limits": {}}
    for label in SCORED:
        card.keep(table[label].reach2, table[label].longest)
        result = common.fit(card, early, table[label], complete)
        log, own = run.score(both, events, early, result, everywhere[label], edges)
        logs = np.array([(log - usual)[b].sum() for b in blocks])
        event = logs - number * np.log(own.sum() / integral.sum())
        body["limits"][label] = {"sound": run.sound(run.parts(result)), "G": assessed(logs - (own - integral)), "S": assessed(event),
                                 "F": assessed(event - n * (own / own.sum() - integral / integral.sum()))}
    card.close(), both.close()
    return body


def nearest(events):
    """Share of events without a strong link, and its change by two limits, as in both_definitions.py."""
    from baselines import rules
    from both_definitions import D, FLOOR_M
    from exact_parent import find_parents
    from exact_parent.api import log10_eta_years_km
    from exact_parent.clusters import summary, two_normals

    catalogue = np.rint(events.day * 86_400e6).astype(np.int64), events.latitude, events.longitude, events.magnitude
    threshold = two_normals(log10_eta_years_km(find_parents(*catalogue, d=D, w=1.0, r_min=0.0, threads=12).eta, D))["crossing"]
    exact = find_parents(*catalogue, d=D, w=1.0, r_min=FLOOR_M, threads=12)
    strong = summary(exact.parent, log10_eta_years_km(exact.eta, D), events.magnitude, threshold)[1]
    body = {"share_without_a_strong_link": float((~strong).mean()), "limits": {}}
    for label, limit in (("100 km, matched", {"km": 100.0}), ("300 days, matched", {"days": 300.0})):
        rules.ALL[label] = limit
        parent, eta, _ = rules.apply(label, *catalogue, d=D, w=1.0, r_min=FLOOR_M, threads=12)
        other = summary(parent, log10_eta_years_km(eta, D), events.magnitude, threshold)[1]
        body["limits"][label] = {"change_percent": float(100 * ((~other).sum() / (~strong).sum() - 1)), "strong_links_changed": float((strong & (parent != exact.parent)).sum() / strong.sum())}
    return body


def everything(without):
    import run
    from strict_count import measured

    events = events_of(without)
    smoothing, rows = run.by_later_events(events)
    counts = measured(NAME, events, FLOOR)
    body = {"events": len(events.m), "smoothing": smoothing, "smoothings": {key: row["later_log_likelihood"] - rows[smoothing]["later_log_likelihood"] for key, row in rows.items()},
            "fits": fitted(events, smoothing), "later": scored(events, smoothing), "nearest_neighbour": nearest(events),
            "count_300_to_1000_days": {label: dict(zip(("mean", "error", "events"), counts[label]["by lag"]["300 to 1000 days"][:3])) for label in ("1.5", "3")}}
    run.say("without regional events" if without else "every event", len(events.m), smoothing, round(100 * body["fits"]["complete"]["background_share"], 2),
            {label: round(body["fits"][label]["change_percent"], 2) for label in FITS}, {k: v["G"]["position"] + v["S"]["position"] + v["F"]["position"] for k, v in body["later"]["limits"].items()})
    return body


def check(body):
    """With every event the stored results have to come out again."""
    import common

    read = lambda *parts: json.loads(PACKAGE.joinpath("results", *parts).read_text(encoding="utf-8"))                                                    # noqa: E731
    same = lambda a, b, tolerance, what: np.testing.assert_allclose(a, b, rtol=0, atol=tolerance, err_msg=what)                                         # noqa: E731
    folder = ("limits", f"{NAME}-{FLOOR}")
    assert np.array_equal(events_of(False).day, common.load(NAME, FLOOR).day) and body["smoothing"] == common.chosen(NAME, PACKAGE / "results")
    same(body["fits"]["complete"]["background_share"], read(*folder, "complete.json")["background_share"], 1e-5, "share")
    later, both, strict = read("later", f"{NAME}-{FLOOR}.json"), read("added", "both_definitions.json")["catalogues"][NAME], read("added", "strict_count.json")["catalogues"][NAME]["observed"]
    for label in FITS:
        same(body["fits"][label]["change_percent"], read(*folder, f"{label}.json")["change_percent"], 0.01, label)
    for label in SCORED:
        stored = later["scores"][f"{label}; with its limit"]
        same([body["later"]["limits"][label]["G"][k] for k in ("total", "dispersion")], [stored["gain"], stored["gain_error"]], 0.1, label)
    same(body["nearest_neighbour"]["share_without_a_strong_link"], both["share_without_a_strong_link"], 1e-12, "nearest")
    for label, row in body["nearest_neighbour"]["limits"].items():
        same(row["change_percent"], both["limits"][label]["nearest_neighbour"]["change_percent"], 1e-9, label)
    for label, row in body["count_300_to_1000_days"].items():
        same(list(row.values()), strict[label]["by lag"]["300 to 1000 days"][:3], 1e-9, label)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, help="Required for a full run. CPU modes default to results/added/regional_events.json.")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--update-counterparts", action="store_true", help="Recompute and replace only the counterpart counts and criteria on CPU.")
    modes.add_argument("--check-counterparts", action="store_true", help="Compare the CPU calculation with the stored counterpart counts and criteria.")
    options = parser.parse_args()
    if options.update_counterparts or options.check_counterparts:
        counterparts_only(options.out or PACKAGE / "results" / "added" / "regional_events.json", options.update_counterparts)
        sys.exit(0)
    if options.out is None:
        parser.error("--out is required for a full run")
    import common

    body = {"catalogue": NAME, "smallest_magnitude": FLOOR, "codes": {name: described(name) for name in FILES}, "counterparts_in_scsn_gc2025": shared(), "largest_main_events": largest(),
            "every event": everything(False)}
    check(body["every event"])
    body["without regional events"] = everything(True)
    common.write_json(options.out, {**body, **common.stamp()})
