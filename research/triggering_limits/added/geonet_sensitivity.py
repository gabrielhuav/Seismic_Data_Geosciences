"""Exploratory GeoNet sensitivity added after the main results, on 29 December 2026.

From the repository root, with the prepared catalogues and an NVIDIA card:

    python -B research/triggering_limits/added/geonet_sensitivity.py --out research/triggering_limits/results/added/geonet_sensitivity.json

Reproduce the main fit before comparing two independent changes of selection.
The extra records are not assumed to be confirmed, well-located earthquakes.
In particular, GeoNet cautions against using locations for events outside
the network's area of interest (https://www.geonet.org.nz/data/faqs).
"""
import argparse
import csv
import datetime
import hashlib
import io
import json
import lzma
from collections import Counter
from pathlib import Path

import numpy as np

import regional_events as regional
import common
import run
from score_sensitivity import scaled_blocks


NAME = "geonet-nz"
FLOOR = common.main_of(common.EXTERNAL[NAME])
RAW = common.REPO / "research-data" / "catalogs" / NAME
RESULTS = common.PACKAGE / "results"
BASE, CORE, PLUS = "every event", "without the north-east", "with the two extra types"
EXTRA = ("outside of network interest", "other")


def populations():
    """Read the original windows, checking raw hashes and the main selection against the sealed catalogue."""
    common.sealed()
    original = json.loads((RAW / "manifest.json").read_text(encoding="utf-8"))
    records = []
    for entry in original["files"]:
        raw = lzma.decompress((RAW / entry["packed"]["file"]).read_bytes())
        if hashlib.sha256(raw).hexdigest() != entry["sha256"]:
            raise ValueError(entry["file"])
        for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
            typ = row["eventtype"]
            mag = float(row["magnitude"] or "nan")
            if typ not in ("", "earthquake", *EXTRA) or not mag >= FLOOR - 1e-9:
                continue
            if float(row["depth"] or "nan") > common.SHALLOW[NAME]:
                continue
            lat, lon = float(row["latitude"]), float(row["longitude"])
            if not (abs(lat) <= 90 and abs(lon) <= 360):
                raise ValueError("Invalid coordinates")
            records.append((row["origintime"].rstrip("Z"), row["publicid"], lat, lon - 360 if lon > 180 else lon, mag, typ))
    times, keys, latitude, longitude, magnitude, kinds = zip(*records)
    if len(set(keys)) != len(keys):
        raise ValueError("Repeated event identifier in the candidate population")
    t = np.asarray(times, dtype="datetime64[us]").astype(np.int64)
    order = np.lexsort((np.array(keys, dtype=np.bytes_), t))
    t, lat, lon, m, typ = (np.asarray(col)[order] for col in (t, latitude, longitude, magnitude, kinds))
    standard = ~np.isin(typ, EXTRA)
    north_east = (lat > -36.5) | (lon < 0)
    for name, mask in [(BASE, standard), (CORE, standard & ~north_east), (PLUS, np.ones(len(t), bool))]:
        ix = np.flatnonzero(mask)
        keep = ix[~common.repeats(lat[ix], lon[ix], m[ix])]
        events = common.catalogue(t[keep], lat[keep], lon[keep], m[keep])
        if name == BASE:
            published = common.load(NAME, FLOOR)
            for field in ("day", "latitude", "longitude", "magnitude", "span"):
                np.testing.assert_array_equal(getattr(events, field), getattr(published, field), err_msg=field)
        yield name, events, {
            "events": len(keep), "span_days": events.span,
            "rows_before_reducing_epicentres": len(ix),
            "event_types": dict(Counter(typ[keep].tolist())),
            "north_east": int(north_east[keep].sum()),
            "first_utc": str(np.datetime64(int(t[keep[0]]), "us")),
            "last_utc": str(np.datetime64(int(t[keep[-1]]), "us")),
            "events_sha256": common.digest(t[keep], lat[keep], lon[keep], m[keep]),
        }


def valid(row, label):
    """Only sound fits can supply the comparison."""
    row["sound"] = run.sound(row)
    if not row["sound"]:
        raise ValueError(f"Unusable fit: {label}, converged={row['converged']}, at bounds={row['at_the_edge_of_the_box']}")
    return row


def score(events, smoothing):
    """Rebuild G, S and F from rates and integrated intensities, retaining all blocks and early fit diagnostics."""
    first = common.until(events, 0.7 * events.span)
    early = common.smoothed(first, smoothing)
    groups = np.array_split(events.day[len(early.m):], 20)
    counts = np.array(list(map(len, groups)))
    cuts = [early.span] + [(a[-1] + b[0]) * 0.5 for a, b in zip(groups, groups[1:])] + [events.span]
    limits, whole = common.limits(early), common.limits(events)
    card, both = common.on_card(early), run.with_later(events, early)
    try:
        ref = common.fit(card, early)
        ref_fit = valid(run.parts(ref), "complete, early")
        usual, Cb = run.score(both, events, early, ref, common.NONE, cuts)
        body = {"first_events": len(early.m), "later_events": len(usual), "events_by_block": counts.tolist(),
                "edges_days": cuts, "complete": ref_fit, "sound": ref_fit["sound"],
                "integral_of_the_complete_law": float(Cb.sum()), "complete_by_block": Cb.tolist(), "limits": {}}
        for label in regional.SCORED:
            limit = limits[label]
            card.keep(limit.reach2, limit.longest)
            result = common.fit(card, early, limit, ref)
            fit = valid(run.parts(result), f"{label}, early")
            log, Lb = run.score(both, events, early, result, whole[label], cuts)
            D = np.add.reduceat(log - usual, np.r_[0, counts.cumsum()[:-1]])
            G = D - (Lb - Cb)
            S = D - counts * np.log(Lb.sum() / Cb.sum())
            F, _ = scaled_blocks(G, S, counts, Lb.sum(), Cb.sum(), Cb, direct=Lb)
            body["limits"][label] = {"fit": fit, "sound": fit["sound"], "log_ratio_by_block": D.tolist(),
                                     "limited_by_block": Lb.tolist(),
                                     **{key: {**regional.assessed(v), "blocks": v.tolist()} for key, v in zip("GSF", (G, S, F))}}
        return body
    finally:
        card.close()
        both.close()


def calculate(name, events, counts):
    """Reselect the smoothing in each population (50 % for fitting, following 20 % for choice)."""
    run.say(name, counts["events"], "choosing smoothing")
    best, selection = run.by_later_events(events)
    for row in selection.values():
        row["sound"] = run.sound(row)
    valid(selection[best], best)
    differences = {k: v["later_log_likelihood"] - selection[best]["later_log_likelihood"] for k, v in selection.items()}
    run.say(name, best, "fitting limits")
    fits = regional.fitted(events, best)
    for label, fit in fits.items():
        valid(fit, label)
    run.say(name, "scoring later events")
    later = score(events, best)
    run.say(name, "share", fits["complete"]["background_share"], "300 d", fits["300 days, matched"]["change_percent"])
    return {**counts, "smoothing": best, "smoothings": differences, "selection": selection, "fits": fits, "later": later}


def check_main(row):
    """Test the control against the distributed fits and all nine stored scores before adding either variant."""
    if row["smoothing"] != common.chosen(NAME, RESULTS):
        raise ValueError("Control smoothing differs")
    for label, fit in row["fits"].items():
        stored = json.loads((RESULTS / "limits" / f"{NAME}-{FLOOR}" / f"{label}.json").read_text(encoding="utf-8"))
        np.testing.assert_allclose(fit["background_share"], stored["background_share"], rtol=0, atol=1e-5)
        np.testing.assert_allclose(fit["law"]["alpha"], stored["law"]["alpha"], rtol=0, atol=1e-4)
        if label != "complete":
            np.testing.assert_allclose(fit["change_percent"], stored["change_percent"], rtol=0, atol=0.01)
    path = RESULTS / "added" / "score_sensitivity" / "comparisons.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        scores = {r["limit"]: r for r in csv.DictReader(handle) if r["catalogue"] == NAME and r["blocks"] == "20"}
    for label, entry in row["later"]["limits"].items():
        saved = scores[label.split(",")[0]]
        for key in "GSF":
            here = entry[key]
            np.testing.assert_allclose([here["total"], here["dispersion"]], [float(saved[key]), float(saved["spread_" + key])], rtol=0, atol=0.1)
            if here["position"] != {"reject": "below", "prefer": "above", "undecided": "within"}[saved["decision_" + key]]:
                raise ValueError(f"Control position differs: {label}, {key}")


def main(out):
    body = {"catalogue": NAME, "smallest_magnitude": FLOOR, "depth_limit_km": common.SHALLOW[NAME],
            "local_date": datetime.date.today().isoformat(), "analysis": "exploratory, after the main results",
            "north_east": "latitude > -36.5 or longitude < 0 after mapping values above 180 to the negative branch",
            "extra_types": EXTRA, "raw_manifest_sha256": hashlib.sha256((RAW / "manifest.json").read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            "added_sources": common.hashes([common.PACKAGE / "added" / file for file in
                                            ("geonet_sensitivity.py", "regional_events.py", "score_sensitivity.py")])}
    for label, events, counts in populations():
        body[label] = calculate(label, events, counts)
        if label == BASE:
            check_main(body[label])
            run.say("Main fit and nine scores reproduced")
    body.update(common.stamp())
    json.dumps(body, allow_nan=False, default=float)
    common.write_json(out, body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    main(parser.parse_args().out)
