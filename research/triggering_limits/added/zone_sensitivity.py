"""Where is the 300-day log-rate difference? Exploratory analysis, after inspection.

From the repository root, after preparing the five catalogues:

    python -B research/triggering_limits/added/zone_sensitivity.py --out NEW.json
    python -B research/triggering_limits/added/zone_sensitivity.py --check
    python -B research/triggering_limits/added/zone_sensitivity.py --deep

The first command refits all laws on the GPU. It needs no earlier zone file.
The second checks the distributed file on CPU (or use --check --out NEW.json).
It verifies selections, zonal counts, integrals, background mass balance,
the stored rate-vector digests and both score partitions. The third also
reconstructs the background and rates on CPU. Neither check optimizes laws
or repeats selection fits. No new synthetic catalogues are drawn.

The optional --extend OLD.json with --out reuses the original 237 fits,
including timings, from the identified earlier archive. Only the added
geographical selections are fitted in that mode.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

import regional_events as regional
from count_geometry import DAY, distance
import common
import run
from model import LEAST
import rate_validation


RESULTS = common.PACKAGE / "results"
OUTPUT = RESULTS / "added/zone_sensitivity.json"
HS, GC, NZ = "scsn-hs2011", "scsn-gc2025", "geonet-nz"
LIMIT = "300 days, matched"
HECTOR = (34.59, -116.27)
DARFIELD = (-43.52731, 172.16794)
DARFIELD_ROUNDED = (-43.53, 172.17)
BOXES = {"coso": (35.90, 36.20, -118.00, -117.60),
         "salton_brawley": (32.85, 33.35, -115.80, -115.35),
         "landers_hector_big_bear": (33.90, 34.90, -116.95, -116.00)}
SEED = [2026, 12, 30, 7]
TRIALS = 10
PREVIOUS_FILE = "26763f043e7ebdb61a8867a268be72dc73366259edabac312f6aeed26c642bcd"
PREVIOUS_DATA = "1f4280a0dbf405395699bf29c3051a6bda5983180143a29320508f455e8a27bd"
PREVIOUS_REFITS = ("gc_north", "darfield", "hector_30", "local_hector_20", "local_hector_30", "local_hector_40")
CONTROLS = ("regional_control", "hs_north", "darfield_rounded")
SCORES = ("D", "blocks", "G", "S", "F")
MORE_ZONES = ("largest_whole", "unassigned_whole", "largest_prior", "unassigned_prior", "kaikoura")
WHOLE = "whole_sample_"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def utc(t):
    return str(np.datetime64(int(t), "us"))


def inputs(name):
    """Check originals and prepared arrays. Read the original event codes for HS2011."""
    common.sealed()
    raw = regional.RAW / name
    for entry in read(raw / "manifest.json")["files"]:
        packed = entry["packed"]
        if hashlib.sha256((raw / packed["file"]).read_bytes()).hexdigest() != packed["sha256"]:
            raise ValueError(f"Original differs from manifest: {packed['file']}")
    floor = common.main_of(common.EXTERNAL[name])
    with np.load(common.PREPARED / f"{name}.npz") as data:
        keep = np.isfinite(data["mag"]) & (data["mag"] >= floor - 1e-9)
        if name in common.SHALLOW:
            keep &= ~(data["depth"] > common.SHALLOW[name])
        t, lat, lon, mag, key = (data[k][keep] for k in ("t_us", "lat", "lon", "mag", "key"))
    order = np.argsort(t, kind="stable")
    t, lat, lon, mag, key = (x[order] for x in (t, lat, lon, mag, key))
    regional_mask = np.zeros(len(t), bool)
    if name == HS:
        codes = regional.codes(HS)
        types = np.array([codes[k.decode()] for k in key])
        if not np.isin(types, ("le", "re")).all():
            raise ValueError("Unexpected event code in HS2011")
        regional_mask = types == "re"
    return (t, lat, lon, mag, key), regional_mask


def box(lat, lon, bounds):
    south, north, west, east = bounds
    return (lat >= south) & (lat < north) & (lon >= west) & (lon < east)


def areas(name, lat, lon):
    """These fixed masks can overlap. The centre used for Hector Mine is rounded."""
    masks = {key: box(lat, lon, bounds) for key, bounds in BOXES.items()}
    masks["geothermal"] = masks["coso"] | masks["salton_brawley"]
    if name in (HS, GC):
        masks["south_32_6"] = lat < 32.6
    if name == HS:
        km = distance(lat, lon, *HECTOR)
        masks.update({f"hector_{r}": km <= r for r in (20, 30, 40)})
    if name == NZ:
        masks["darfield"] = distance(lat, lon, *DARFIELD) <= 128.5
        masks["darfield_rounded"] = distance(lat, lon, *DARFIELD_ROUNDED) <= 128.5
    return masks


def random_cells(lat, lon, re, target):
    """Draw occupied local cells without replacement in each trial, before reducing repeats.

    Include the regional group as the first stratum in the seeded permutation,
    always skipping it. The target is the number of local events in the larger
    reference box, not the number in the Hector Mine disc.
    """
    cells = np.rint(np.column_stack((lat, lon)) / 0.05).astype(np.int64)
    cells[re] = (-10000, 0)
    centres, ids, counts = np.unique(cells, axis=0, return_inverse=True, return_counts=True)
    if centres[0, 0] != -10000:
        raise ValueError("Regional stratum missing")
    rng = np.random.default_rng(SEED)
    for _ in range(TRIALS):
        selected = np.zeros(len(counts), bool)
        total = 0
        for i in rng.permutation(len(counts)):
            if i and total + counts[i] <= 1.05 * target:
                selected[i] = True
                total += counts[i]
                if total >= target:
                    break
        if total < target:
            raise ValueError("Cell sample too small")
        yield selected[ids.ravel()], {"cells": int(selected.sum()), "target": target, "local_rows_removed": int(total),
                                      "cells_sha256": common.digest(centres[selected])}


def exclusions(name, columns, re):
    """Geographical exclusions, including all combinations for the 30 km disc."""
    _, lat, lon, _, _ = columns
    z = areas(name, lat, lon)
    if name == HS:
        yield "regional_control", re, {}
        yield "hector_30", z["hector_30"], {}
        for r in (20, 30, 40):
            yield f"local_hector_{r}", re | z[f"hector_{r}"], {}
        yield "hs_north", z["south_32_6"], {}
        south = z["south_32_6"]
        yield "local_north", re | south, {}
        yield "hector_30_north", z["hector_30"] | south, {}
        for r in (20, 30, 40):
            yield f"local_hector_{r}_north", re | z[f"hector_{r}"] | south, {}
        target = int((z["landers_hector_big_bear"] & ~re).sum())
        for i, (removed, detail) in enumerate(random_cells(lat, lon, re, target), 1):
            yield f"random_{i}", re | removed, {"draw": i, **detail}
    elif name == GC:
        yield "gc_north", z["south_32_6"], {}
    elif name == NZ:
        yield "darfield", z["darfield"], {}
        yield "darfield_rounded", z["darfield_rounded"], {}


def largest_five(magnitude):
    """Select by descending reported magnitude, breaking ties in catalogue order."""
    ix = np.argsort(-magnitude, kind="stable")[:5]
    return ix, 10 ** (0.59 * magnitude[ix] - 2.44)


def whole_exclusion(name, columns):
    """Freeze centres in the reduced main sample, then mask all periods of the input."""
    main, _, keys, _ = select(name, columns, np.zeros(len(columns[0]), bool))
    ix, lengths = largest_five(main.magnitude)
    lat, lon = columns[1:3]
    removed = np.zeros(len(lat), bool)
    for i, length in zip(ix, lengths):
        removed |= distance(lat, lon, main.latitude[i], main.longitude[i]) <= 2 * length
    return removed, {"centre_keys": [keys[i].decode() for i in ix], "radii_km": (2 * lengths).tolist()}


def populations():
    """First reproduce all five unrestricted cases, then fit the changed populations."""
    samples = {}
    for name in common.EXTERNAL:
        columns, re = samples[name] = inputs(name)
        yield name, "base", columns, np.zeros(len(re), bool), {}
    for name in (GC, NZ, HS):
        columns, re = samples[name]
        for label, removed, detail in exclusions(name, columns, re):
            yield name, label, columns, removed, detail
    for name, (columns, _) in samples.items():
        removed, detail = whole_exclusion(name, columns)
        yield name, WHOLE + name, columns, removed, detail


def select(name, columns, removed):
    ix = np.flatnonzero(~removed)
    again = common.repeats(*(x[ix] for x in columns[1:4]))
    t, lat, lon, mag, key = (x[ix[~again]] for x in columns)
    ev = common.catalogue(t, lat, lon, mag)
    if not removed.any():
        saved = read(RESULTS / "limits" / f"{name}-{common.main_of(common.EXTERNAL[name])}" / "complete.json")
        if common.digest(ev.day, ev.place, ev.magnitude) != saved["input_sha256"]:
            raise ValueError(f"Main event sample differs: {name}")
    info = {"catalogue": name, "smallest_magnitude": common.main_of(common.EXTERNAL[name]),
            "depth_limit_km": common.SHALLOW.get(name), "rows_removed": int(removed.sum()),
            "rows_before_reducing_epicentres": len(ix), "events": len(t),
            "first_utc": utc(t[0]), "last_utc": utc(t[-1]), "span_days": ev.span,
            "cut_utc": utc(t[0] + round(0.7 * ev.span * DAY)), "events_sha256": common.digest(t, lat, lon, mag, key),
            "first_events": len(common.until(ev, 0.7 * ev.span).m)}
    info["later_events"] = len(t) - info["first_events"]
    return ev, t, key, info


def partition(events, equal_duration=False):
    """Use the original number-based groups, or equally long time intervals (left open)."""
    start = 0.7 * events.span
    days = events.day[events.day > start]
    if equal_duration:
        edges = np.linspace(start, events.span, 21)
        counts = np.diff(np.searchsorted(days, edges, side="right"))
    else:
        groups = np.array_split(days, 20)
        edges = np.array([start] + [(a[-1] + b[0]) / 2 for a, b in zip(groups, groups[1:])] + [events.span])
        counts = np.array(list(map(len, groups)))
    return edges, counts


def assess(d, C, L, counts, edges):
    G = d - (L - C)
    S = d - counts * np.log(L.sum() / C.sum())
    F = S - counts.sum() * (L / L.sum() - C / C.sum())
    result = {"D": float(d.sum()), "blocks": {"D": d.tolist(), "C": C.tolist(), "L": L.tolist(),
                                               "n": counts.tolist(), "edges_days": edges.tolist()}}
    for label, values in zip("GSF", (G, S, F)):
        item = result[label] = regional.assessed(values)
        item["ratio"] = item["total"] / item["dispersion"]
    return result


def diagnostics(fit):
    parts = run.parts(fit)
    if not run.sound(parts):
        raise ValueError(f"Invalid 70 % fit: {parts}")
    return parts


def scores(events, row, by_time):
    """Both partitions use the same event vector, laws and background masses."""
    edges, counts = partition(events, by_time)
    C = integral(events, edges, row["complete"], common.NONE)
    L = integral(events, edges, row["limited"], common.limits(events)[LIMIT])
    delta = np.asarray(row["log_ratio_by_event"])
    if delta.shape != (counts.sum(),) or not np.isfinite(delta).all() or min(C.min(), L.min()) <= 0:
        raise ValueError("Malformed score blocks")
    d = np.array([x.sum() for x in np.split(delta, counts.cumsum()[:-1])])
    return assess(d, C, L, counts, edges)


def recover_rates(events, row):
    """Restore missing log rates with the laws held fixed. Do not optimise again.

    For older exclusions only the 20 sums of log ratios were retained. Iterate
    the Gaussian weights at each stored law, leaving out the centre itself.
    Retain the original integrated intensities, which only need the saved mass.
    Compare the restored vector against the earlier block sums and scores.
    """
    early = common.smoothed(common.until(events, 0.7 * events.span), row["smoothing"])
    train, score = common.on_card(early), run.with_later(events, early)
    recovered, logs = {}, {}
    try:
        for key, limit in (("complete", common.NONE), ("limited", common.limits(events)[LIMIT])):
            fit = row[key]
            law = np.array([fit["law"][k] for k in run.NAMES])
            train.keep(limit.reach2, limit.longest)
            triggering = train.sums(law)[:, 0]
            share = np.full(len(early.m), 0.5)
            for step in range(1, 501):
                ground = np.maximum(train.smooth(share), LEAST) / early.span
                updated = ground / (ground + triggering)
                change = float(np.abs(updated - share).mean())
                share = updated
                if change < 5e-8:
                    break
            else:
                raise ValueError(f"Fixed-law background did not converge: {key}, {change}")
            recovered[key] = {"steps": step, "mean_abs_change": change, "background_share": float(share.mean())}
            logs[key], _ = run.score(score, events, early, {"law": law, "share": share}, limit, [early.span, events.span])
    finally:
        train.close()
        score.close()
    row["fit_equal_counts"] = {k: row[k] for k in SCORES}
    row["rate_recovery"] = recovered
    row["log_ratio_by_event"] = (logs["limited"] - logs["complete"]).tolist()
    row.update(scores(events, row, False))
    row["equal_duration"] = scores(events, row, True)
    check_recovery(row)


def check_recovery(row):
    """Compare with the scores at the stopping point of the original fit."""
    old = row["fit_equal_counts"]
    for key in ("complete", "limited"):
        restored = row["rate_recovery"][key]
        if not (1 <= restored["steps"] <= 500 and 0 <= restored["mean_abs_change"] < 5e-8
                and abs(restored["background_share"] - row[key]["background_share"]) < 2e-5):
            raise ValueError(f"Inconsistent restored weights for {key}")
    for k in ("C", "L", "n", "edges_days"):
        compare(row["blocks"][k], old["blocks"][k], k)
    compare(old, assess(*(np.asarray(old["blocks"][key]) for key in ("D", "C", "L", "n", "edges_days"))), "fit scores")
    np.testing.assert_allclose(row["blocks"]["D"], old["blocks"]["D"], rtol=0, atol=0.1)
    # The 0.1 tolerance applies to each D block. Differences can accumulate
    # over the 20 blocks. Bound changes in totals and spreads by the triangle
    # inequality and report the actual maxima for all restored comparisons.
    residuals = np.subtract(row["blocks"]["D"], old["blocks"]["D"])
    total_bound = np.abs(residuals).sum()
    spread_bound = np.std(residuals, ddof=1) * np.sqrt(len(residuals))
    for k in "GSF":
        if (abs(row[k]["total"] - old[k]["total"]) > total_bound + 1e-8
                or abs(row[k]["dispersion"] - old[k]["dispersion"]) > spread_bound + 1e-8):
            raise ValueError(f"Inconsistent change in {k} during rate recovery")
        if row[k]["position"] != old[k]["position"]:
            raise ValueError(f"Rate recovery changed the position of {k}")


def fit_scores(events, smoothing):
    """Fit on the first 70 % of the retained span. Only retained later events can become new sources."""
    early = common.smoothed(common.until(events, 0.7 * events.span), smoothing)
    train, score = common.on_card(early), run.with_later(events, early)
    try:
        limit = common.limits(early)[LIMIT]
        ref = common.fit(train, early)
        train.keep(limit.reach2, limit.longest)
        limited = common.fit(train, early, limit, ref)
        row = {"smoothing": smoothing, "complete": diagnostics(ref), "limited": diagnostics(limited)}
        edges = [early.span, events.span]
        log_c, _ = run.score(score, events, early, ref, common.NONE, edges)
        log_l, _ = run.score(score, events, early, limited, common.limits(events)[LIMIT], edges)
        row["log_ratio_by_event"] = (log_l - log_c).tolist()
        row.update(scores(events, row, False))
        row["equal_duration"] = scores(events, row, True)
        return row
    finally:
        train.close()
        score.close()


def calculate(name, label, events):
    """Archive the original smoothing choice only for a main reference."""
    original = common.chosen(name, RESULTS)
    row = {}
    if label == "base":
        chosen = original
    else:
        chosen, row["selection"] = run.by_later_events(events)
    row.update(fit_scores(events, chosen))
    if chosen != original:
        row["original_smoothing"] = fit_scores(events, original)
    run.say(name, label, chosen, "G, S, F", *[round(row[k]["ratio"], 3) for k in "GSF"])
    return row


def tabulate(name, events, times, keys, delta):
    """Assign a later event once per list of five epicentres.

    Rank by decreasing catalogue magnitude, then by prepared order. Minimize
    great-circle distance divided by the source's empirical rupture length
    (Wells and Coppersmith, as in common.lengths), breaking ties by that rank.
    The signed sum D is additive. Its shares can be negative, unlike counts.
    The whole-sample list is retrospective, even when restricting assignments
    to strictly earlier centres. An assignment is not an inferred parent.
    """
    cut = 0.7 * events.span
    n = len(common.until(events, cut).m)
    lat, lon, mag = events.latitude, events.longitude, events.magnitude
    delta = np.asarray(delta)
    if len(delta) != len(mag) - n or not np.isfinite(delta).all() or delta.sum() == 0:
        raise ValueError("Invalid vector of later log-rate differences")
    worst = np.argsort(delta, kind="stable")[:(len(delta) + 99) // 100]

    def contribution(mask):
        d, k = float(delta[mask].sum()), int(mask[worst].sum())
        return {"events": int(mask.sum()), "events_percent": 100 * float(mask.mean()),
                "D": d, "D_percent": 100 * d / float(delta.sum()),
                "worst": k, "worst_percent": 100 * k / len(worst)}

    def assignments(magnitudes, prior=False):
        primary, lengths = largest_five(magnitudes)
        arcs = distance(lat[n:, None], lon[n:, None], lat[primary], lon[primary])
        relative = arcs / lengths
        if prior:
            relative[times[n:, None] <= times[primary]] = np.inf
        winner = np.argmin(relative, axis=1)
        inside = relative.min(axis=1) <= 2
        sources = []
        for j, i in enumerate(primary):
            sources.append({"key": keys[i].decode(), "utc": utc(times[i]), "magnitude": mag[i],
                            "latitude": lat[i], "longitude": lon[i], "length_km": lengths[j],
                            "years_before_cut": (cut - events.day[i]) / 365.25,
                            **contribution(inside & (winner == j))})
        unassigned = contribution(~inside)
        for k, total in (("events", len(delta)), ("worst", len(worst)), ("D", delta.sum())):
            np.testing.assert_allclose(sum(s[k] for s in sources) + unassigned[k], total, rtol=0, atol=1e-9)
        return sources, unassigned

    largest, unassigned = assignments(mag[:n])
    whole, outside = assignments(mag)
    prior, no_prior = assignments(mag, True)
    zones = areas(name, lat[n:], lon[n:])
    extra = {}
    if name == HS:
        i, = np.flatnonzero(keys == b"9108652")
        zones["hector_30_unrounded"] = distance(lat[n:], lon[n:], lat[i], lon[i]) <= 30
        j, = np.flatnonzero(keys == b"14607652")
        if j < n:
            raise ValueError("El Mayor-Cucapah not in later HS2011 period")
        after = times[n:] > times[j]
        extra["el_mayor"] = {"key": keys[j].decode(), "utc": utc(times[j]), "magnitude": mag[j],
                             "strictly_after": int(after.sum()),
                             "south_strictly_after": int((after & zones["south_32_6"]).sum()),
                             "south_at_or_after": int(((times[n:] >= times[j]) & zones["south_32_6"]).sum())}
    if name == NZ:
        i, = np.flatnonzero(keys == b"3366146")
        if (lat[i], lon[i]) != DARFIELD:
            raise ValueError("Darfield centre differs from original epicentre")
        j, = np.flatnonzero(keys == b"2016p858000")
        if j < n or not zones["darfield"][j - n]:
            raise ValueError("Kaikoura not in the later period inside the Darfield disc")
        extra["kaikoura"] = {
            "key": keys[j].decode(), "utc": utc(times[j]), "magnitude": mag[j],
            "darfield_distance_km": float(distance(lat[j], lon[j], lat[i], lon[i])),
            "darfield_strictly_after": int(((times[n:] > times[j]) & zones["darfield"]).sum()),
            "darfield_at_or_after": int(((times[n:] >= times[j]) & zones["darfield"]).sum()),
        }
    return {**extra, "worst_events": len(worst), "worst_D": float(delta[worst].sum()), "largest": largest,
            "unassigned": unassigned, "largest_whole": whole, "unassigned_whole": outside,
            "largest_prior": prior, "unassigned_prior": no_prior,
            "zones": {key: contribution(mask) for key, mask in zones.items()}}


def compare(a, b, location):
    """A structural comparison with a small allowance for floating-point summation."""
    if isinstance(b, dict):
        if set(a) != set(b):
            raise ValueError(f"{location}: keys differ")
        for k, v in b.items():
            compare(a[k], v, f"{location}/{k}")
    elif isinstance(b, list) and b and isinstance(b[0], dict):
        if len(a) != len(b):
            raise ValueError(f"{location}: lengths differ")
        for i, v in enumerate(b):
            compare(a[i], v, f"{location}/{i}")
    elif isinstance(b, (float, np.floating)) or (isinstance(b, list) and b and isinstance(b[0], float)):
        np.testing.assert_allclose(a, b, rtol=1e-11, atol=1e-8, equal_nan=False, err_msg=location)
    elif a != b:
        raise ValueError(f"{location}: {a} differs from {b}")


def check_control(row, label):
    """Check all three totals, dispersions and positions against earlier results."""
    name = row["catalogue"]
    if label == "base":
        data = read(RESULTS / "later" / f"{name}-{row['smallest_magnitude']}.json")
        if (row["smoothing"], row["later_events"]) != (data["background"], data["later_events"]):
            raise ValueError(f"Main selection changed: {name}")
        archived = data["scores"][f"{LIMIT}; with its limit"]
        np.testing.assert_allclose(row["worst_D"], archived["gain_of_the_worst_percent_of_the_events"], rtol=0, atol=0.1)
        with (RESULTS / "added/score_sensitivity/comparisons.csv").open(encoding="utf-8", newline="") as fh:
            ref, = [r for r in csv.DictReader(fh) if (r["catalogue"], r["limit"], r["blocks"]) == (name, "300 days", "20")]
        position = {"reject": "below", "undecided": "within", "prefer": "above"}
        saved = {k: {"total": float(ref[k]), "dispersion": float(ref["spread_" + k]),
                     "position": position[ref["decision_" + k]]} for k in "GSF"}
    elif label == "regional_control":
        data = read(RESULTS / "added/regional_events.json")["without regional events"]
        if (row["smoothing"], row["later_events"]) != (data["smoothing"], data["later"]["later_events"]):
            raise ValueError("Regional control changed")
        saved = data["later"]["limits"][LIMIT]
    else:
        return
    for k in "GSF":
        np.testing.assert_allclose([row[k][v] for v in ("total", "dispersion")],
                                   [saved[k][v] for v in ("total", "dispersion")], rtol=0, atol=0.1)
        if row[k]["position"] != saved[k]["position"]:
            raise ValueError(f"{name}: {k} control position changed")


def check_fit(fit):
    if not run.sound(fit) or not np.all(np.asarray(fit["last"]) < (1e-3, 1e-6, 2e-5)):
        raise ValueError("Unusable fit")
    v = run.to_vector([fit["law"][k] for k in run.NAMES])
    if not all(low + 1e-3 <= x <= high - 1e-3 for x, (low, high) in zip(v, run.BOX)):
        raise ValueError("Parameter at a bound")


def integral(events, edges, fit, limit):
    """Sum fitted immigrants and direct offspring over the sphere, including the locations omitted."""
    law = [fit["law"][k] for k in run.NAMES]
    training = common.until(events, edges[0])
    background = len(training.m) * fit["background_share"] / training.span
    cumulative = [common.expected(law, events.m, np.maximum(edge - events.day, 0), limit).sum()
                  + background * edge for edge in edges]
    return np.diff(cumulative)


def check_scores(events, row, restored, deep=False):
    for k in ("complete", "limited"):
        check_fit(row[k])
    if restored:
        check_recovery(row)
    elif "rate_recovery" in row or "fit_equal_counts" in row:
        raise ValueError("Unexpected rate recovery")
    rate_validation.check_rates(events, row, deep)
    for by_time in (False, True):
        saved = row["equal_duration"] if by_time else row
        expected = scores(events, row, by_time)
        compare({k: saved[k] for k in expected}, expected, "scores")


def check_choices(events, row, restored, deep=False):
    options = row["selection"]
    if set(options) != set(common.SMOOTHINGS):
        raise ValueError("Incomplete smoothing comparison")
    n50 = len(common.until(events, 0.5 * events.span).m)
    for fit in options.values():
        if (fit["first_events"], fit["later_events"]) != (n50, row["first_events"] - n50):
            raise ValueError("Selection interval changed")
        if run.sound(fit):
            check_fit(fit)
    legal = [k for k, value in common.SMOOTHINGS.items() if value and run.sound(options[k])]
    chosen = max(legal, key=lambda k: options[k]["later_log_likelihood"])
    if chosen != row["smoothing"]:
        raise ValueError("Smoothing differs from best eligible fit")
    original = common.chosen(row["catalogue"], RESULTS)
    if (chosen != original) != ("original_smoothing" in row):
        raise ValueError("Missing or unexpected comparison with the original smoothing")
    if chosen != original:
        if row["original_smoothing"]["smoothing"] != original:
            raise ValueError("Wrong fixed smoothing")
        check_scores(events, row["original_smoothing"], restored, deep)


def settings():
    return {
        "analysis": "exploratory, zones chosen after inspection, no new simulations",
        "limit": LIMIT,
        "design": "Remove rows before reducing repeated epicentres, in all periods, as both sources and targets. "
                  "Recompute the retained span and use the whole sphere for spatial integrals. "
                  "No geographic mask is applied to expected counts.",
        "smoothing": "Use the archived choice in each base sample. Otherwise fit to 50 % of the retained time, "
                     "select by the following 20 % among sound Gaussian fits and refit both laws on the first 70 %. "
                     "Also score the original smoothing if different. Hold background fixed in the last 30 %.",
        "scoring": "20 consecutive blocks of nearly equal counts and 20 equal durations for every smoothing scored. "
                   "D sums log(limited rate / complete rate) on later events. C and L are corresponding expected counts "
                   "under the complete and limited laws. Worst means the lowest ceil(later events / 100) contributions.",
        "recovery": "For pre-existing exclusions, fit_equal_counts preserves scores at the stopping point. "
                    "Both reported partitions use a common event vector restored at the archived laws. "
                    "Start all immigrant probabilities at 0.5 and iterate the leave-one-out background until "
                    "the mean absolute change is below 5e-8. Integrals retain the original fitted background mass. "
                    "Compare with fit_equal_counts to 0.1 per D block. Report the resulting deviations of totals "
                    "and dispersions and require unchanged equal-count band positions. "
                    "For main samples and new exclusions both partitions use the fit's own event vector.",
        "largest": "First five by descending training magnitude, ties in prepared order. Assign by minimum arc / L "
                   "if at most 2, ties by rank. L = 10^(0.59 M - 2.44) km. Independent of the fixed masks.",
        "largest_whole": "Use the five largest of the full main sample, including the later period. "
                         "Geographical assignment may include the centre itself and events preceding it.",
        "largest_prior": "Same five full-sample centres, requiring a strictly earlier centre before ranking distances. "
                         "Both full-sample lists are retrospective. None of the assignments establishes parentage.",
        "whole_sample_refits": "Remove the union of discs of radius 2 L around the largest_whole epicentres "
                               "from the input in all periods. Do not choose new centres after removal.",
        "distance": "great-circle arc, radius 6367.3 km, inclusive discs",
        "hector_centre": list(HECTOR), "hector_radii_km": [20, 30, 40],
        "darfield_centre": list(DARFIELD), "darfield_rounded": list(DARFIELD_ROUNDED), "darfield_radius_km": 128.5,
        "south": "latitude < 32.6 degrees in HS2011 and GC2025",
        "boxes_south_north_west_east": {k: list(v) for k, v in BOXES.items()},
        "edges": "boxes include south and west, exclude north and east",
        "random": "After excluding regional rows in HS2011, sample whole occupied 0.05 degree cells, "
                  "indexed by nearest integer (ties to even) of latitude and longitude divided by 0.05. "
                  "Target the local row count of the larger Landers-Hector-Big Bear box, allowing up to 5 % overshoot.",
        "trials": TRIALS, "seed": SEED,
    }


def earlier_exclusion(label):
    return label in PREVIOUS_REFITS or label in CONTROLS or label.startswith("random_")


def index_rows(data):
    return {**data["catalogues"], **data["refits"], **{k: data[k] for k in CONTROLS},
            **{f"random_{i}": v for i, v in enumerate(data["random_controls"], 1)},
            **{WHOLE + name: row for name, row in data.get("whole_sample_refits", {}).items()}}


def variants(row):
    yield row
    if "original_smoothing" in row:
        yield row["original_smoothing"]


def file_data_digest(document):
    payload = json.dumps(document, sort_keys=True, allow_nan=False, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def check_previous(result):
    """Project the extended file onto the complete original archive, including fit times."""
    previous = result["provenance"]["previous"]
    if not previous:
        return
    if previous["sha256"] != PREVIOUS_FILE:
        raise ValueError("Unexpected source file for the earlier fits")

    def initial(row):
        drop = {"fit_equal_counts", "rate_recovery", "log_ratio_by_event", "rate_sha256", "equal_duration"}
        original = {k: v for k, v in row.items() if k not in drop}
        original.update(row["fit_equal_counts"])
        if "original_smoothing" in row:
            original["original_smoothing"] = initial(row["original_smoothing"])
        return original

    archive = {**previous["metadata"],
               "catalogues": {name: {k: v for k, v in row.items() if k not in (*MORE_ZONES, "rate_sha256")}
                              for name, row in result["catalogues"].items()},
               "refits": {k: initial(result["refits"][k]) for k in PREVIOUS_REFITS},
               "random_controls": [initial(row) for row in result["random_controls"]],
               **{k: initial(result[k]) for k in CONTROLS}}
    if file_data_digest(archive) != PREVIOUS_DATA:
        raise ValueError("Earlier results or provenance changed")


def provenance(rows, previous):
    """A fit is one smoothing-selection fit or one of the two laws for a score."""
    reused, new = {}, {}
    for label, row in rows.items():
        destination = reused if previous and (label in common.EXTERNAL or earlier_exclusion(label)) else new
        destination[label] = len(row.get("selection", {})) + sum(2 for _ in variants(row))
    return {"previous": previous, "fits_reused": sum(reused.values()), "fits_new": sum(new.values()),
            "reused_by_selection": reused, "new_by_selection": new}


def recovery_summary(rows):
    """Maximum absolute differences from the original equal-count results."""
    restored = [v for label, row in rows.items() if earlier_exclusion(label) for v in variants(row)]
    def differences(field):
        return max(abs(v[k][field] - v["fit_equal_counts"][k][field]) for v in restored for k in "GSF")
    return {"comparisons": len(restored),
            "max_block_D": max(abs(a - b) for v in restored for a, b in
                               zip(v["blocks"]["D"], v["fit_equal_counts"]["blocks"]["D"])),
            "max_background_share": max(abs(v[k]["background_share"] - v["rate_recovery"][k]["background_share"])
                                        for v in restored for k in ("complete", "limited")),
            "max_total": differences("total"), "max_dispersion": differences("dispersion"),
            "positions_changed": sum(v[k]["position"] != v["fit_equal_counts"][k]["position"]
                                     for v in restored for k in "GSF")}


def assemble(rows, stamp, previous=None, deep=False):
    result = {"settings": settings(), "catalogues": {}, "refits": {}, "random_controls": [], "whole_sample_refits": {},
              "provenance": provenance(rows, previous), "recovery_summary": recovery_summary(rows),
              "added_sources": common.hashes([Path(__file__).with_name(k) for k in
                                              ("zone_sensitivity.py", "regional_events.py", "count_geometry.py",
                                               "rate_validation.py")]), **stamp}
    for name, label, columns, removed, detail in populations():
        events, t, key, info = select(name, columns, removed)
        row = rows.pop(name if label == "base" else label)
        compare({k: row[k] for k in {**info, **detail}}, {**info, **detail}, label)
        restored = earlier_exclusion(label)
        check_scores(events, row, restored, deep)
        if label == "base":
            table = tabulate(name, events, t, key, row["log_ratio_by_event"])
            result["catalogues"][name] = {**row, **table}
            check_control(result["catalogues"][name], label)
        else:
            check_choices(events, row, restored, deep)
            check_control(row, label)
            if label.startswith("random_"):
                result["random_controls"].append(row)
            elif label in CONTROLS:
                result[label] = row
            elif label == WHOLE + name:
                if row["centre_keys"] != [s["key"] for s in result["catalogues"][name]["largest_whole"]]:
                    raise ValueError(f"Exclusion centres changed: {name}")
                result["whole_sample_refits"][name] = row
            else:
                result["refits"][label] = row
    if rows:
        raise ValueError("Unexpected additional calculations")
    check_previous(result)
    return result


def check(saved, deep=False):
    """Verify stored data without repeating selection fits, optimisation or timing."""
    rows = index_rows(saved)
    count = sum(1 for row in rows.values() for _ in variants(row))
    result = assemble(rows, {k: saved[k] for k in ("utc", "environment", "sources")},
                      saved["provenance"]["previous"], deep)
    compare(saved["sources"], common.sources(), "sealed sources")
    compare(saved, result, "archive")
    print(f"Verified selections, zones, training mass balance, integrated intensities, rate-vector digests "
          f"and both partitions for {count} score comparisons on CPU.")
    print("Recomputed background probabilities and rates." if deep else
          "Used stored log ratios and background shares. Use --deep to recompute rates.")
    print("No optimization, fitting of smoothing candidates or timing was repeated.")


def generate(extend=None):
    """Reproduce from scratch or extend the identified earlier results without refitting them."""
    previous, earlier = None, {}
    if extend:
        raw = extend.read_bytes()
        if hashlib.sha256(raw).hexdigest() != PREVIOUS_FILE:
            raise ValueError("Expected the original zone archive for --extend")
        document = json.loads(raw)
        previous = {"sha256": PREVIOUS_FILE,
                    "metadata": {k: document[k] for k in ("utc", "sources", "environment", "added_sources", "settings")}}
        earlier = index_rows(document)
    rows = {}
    # Check the reused calculations before any new optimisation.
    plans = sorted(populations(), key=lambda p: not (p[1] == "base" or earlier_exclusion(p[1])))
    for name, label, columns, removed, detail in plans:
        events, _, _, info = select(name, columns, removed)
        key = name if label == "base" else label
        if previous and (label == "base" or earlier_exclusion(label)):
            row = earlier.pop(key)
            compare({k: row[k] for k in {**info, **detail}}, {**info, **detail}, key)
        else:
            row = {**info, **detail, **calculate(name, label, events)}
        for variant in variants(row):
            if earlier_exclusion(label):
                recover_rates(events, variant)
            variant["rate_sha256"] = rate_validation.rate_digest(variant)
        rows[key] = row
        if earlier_exclusion(label):
            run.say(key, "restored", recovery_summary({key: row}))
    if earlier:
        raise ValueError("Incomplete reuse of the previous fits")
    return assemble(rows, common.stamp(), previous)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--deep", action="store_true", help="Include CPU reconstruction of the rates. Implies --check.")
    parser.add_argument("--extend", type=Path, help="Reuse the original 237 fits from the earlier zone archive.")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.check or args.deep:
        if args.extend:
            parser.error("--extend is only for GPU runs")
        check(read(args.out or OUTPUT), args.deep)
        return
    if not args.out:
        parser.error("--out is required for a full run")
    result = generate(args.extend)
    json.dumps(result, allow_nan=False, default=float)
    common.write_json(args.out, result)
    meta = result["provenance"]
    print(f"Archived {meta['fits_new']} new fits and {meta['fits_reused']} reused fits.")


if __name__ == "__main__":
    main()
