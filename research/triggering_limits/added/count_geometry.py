"""Post-protocol checks of the observed 300 to 1000 day count in strict_count.py.

Run python -B research/triggering_limits/added/count_geometry.py after preparing
the catalogues. Add --check to compare with the stored result without writing.
Uses only NumPy, the prepared catalogues, their seal and strict_count.json.
The calculation uses integer microseconds and great-circle arcs independently
of the study code. A pair consists of a main event and one neighbour. The same
neighbour can occur in pairs with different main events.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


PACKAGE = Path(__file__).resolve().parents[1]
PREPARED = PACKAGE.parents[1] / "outputs" / "exact_parent_search" / "prepared"
ADDED = PACKAGE / "results" / "added"
DAY = 86_400_000_000
SPLIT = np.datetime64("2012-01-01", "us").astype(np.int64)
WINDOW = "300 to 1000 days"


def sample(name, threshold, hashes):
    path = PREPARED / f"{name}.npz"
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path.name]:
        raise ValueError(f"Prepared catalogue differs from the seal: {name}")
    with np.load(path, allow_pickle=False) as raw:
        m = raw["mag"]
        keep = np.isfinite(m) & (m >= threshold - 1e-9)
        if name in ("geonet-nz", "comcat-global"):
            keep &= ~(raw["depth"] > 70)
        t, lat, lon, m, key = (raw[k][keep] for k in ("t_us", "lat", "lon", "mag", "key"))
    # Largest magnitude at each exact epicentre, breaking ties by time and input order.
    order = np.lexsort((t, -m, lon, lat))
    first = np.r_[True, (np.diff(lat[order]) != 0) | (np.diff(lon[order]) != 0)]
    use = order[first]
    use = use[np.lexsort((use, t[use]))]
    return tuple(column[use] for column in (t, lat, lon, m, key))


def distance(lat, lon, lat0, lon0):
    a, b = np.radians(lat), np.radians(lat0)
    h = np.sin((a - b) / 2) ** 2 + np.cos(a) * np.cos(b) * np.sin(np.radians(lon - lon0) / 2) ** 2
    return 2 * 6367.3 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def count(events, threshold, minimum, ring):
    """Largest class, both windows complete and at least one local neighbour."""
    t, lat, lon, m, key = events
    radius = np.maximum(minimum, 10 ** (0.59 * m - 2.44))
    candidates = np.flatnonzero((m >= threshold + 3 - 1e-9) & (t - t[0] >= 1000 * DAY) & (t[-1] - t >= 1000 * DAY))
    main, pairs, blocks = [], [], []
    reaches, shared = 0, 0
    for j in candidates:
        i = np.flatnonzero(np.abs(t - t[j]) < 1000 * DAY)
        i = i[i != j]
        d = distance(lat[i], lon[i], lat[j], lon[j])
        if np.any((m[i] >= m[j]) & (d <= np.maximum(radius[i], radius[j]))):
            continue
        lag = t[i] - t[j]
        local = (d <= radius[j]) & (np.abs(lag) >= 300 * DAY)
        if not local.any():
            continue
        main.append(j)
        blocks.append(int((t[j] - t[0]) // (365.25 * DAY)))
        pairs.append((np.sum(local & (lag > 0)), np.sum(local & (lag < 0))))
        reaches += int(radius[j] >= ring[0])
        shared += int(np.sum(local & (d >= ring[0]) & (d < ring[1])))
    after, before = np.array(pairs).T
    ratios = (after - before) / (after + before)
    groups = len(set(blocks))
    if groups < 2:
        raise ValueError("Fewer than two occupied annual blocks")
    sums = np.bincount(blocks, ratios - ratios.mean())
    error = np.sqrt((sums @ sums) * groups / (groups - 1)) / len(ratios)
    result = dict(mean=float(ratios.mean()), error=float(error), events=len(main), years=groups,
                  after=int(after.sum()), before=int(before.sum()), ring_km=ring,
                  radii_reaching_ring=reaches, pairs_in_both=shared)
    return result, [(key[j].decode(), int(t[j]), float(lat[j]), float(lon[j])) for j in main]


def overlap(hs, gc):
    """Compare all pairs between catalogues independently of the identifier test."""
    if any(len({row[0] for row in rows}) != len(rows) for rows in (hs, gc)):
        raise ValueError("Repeated main-event identifier within a catalogue")
    shared, close = set(), set()
    for a, ta, ya, xa in hs:
        for b, tb, yb, xb in gc:
            if a == b:
                shared.add((a, b))
            if abs(ta - tb) <= 2_000_000 and distance(ya, xa, yb, xb) <= 10:
                close.add((a, b))
    if not close <= shared:
        raise ValueError("A proximity match does not share an identifier")
    return {"identifiers": str(len(shared)), "close": str(len(close))}


def calculate():
    seal = json.loads((PACKAGE / "FREEZE.json").read_text(encoding="utf-8"))["seals"][-1]
    study = json.loads((ADDED / "strict_count.json").read_text(encoding="utf-8"))
    full, periods, california, values = {}, {}, {}, {}
    for name, body in study["catalogues"].items():
        threshold, minimum = body["smallest_magnitude"], study["least radius"][name]
        events = sample(name, threshold, seal["sha256"])
        ring = [300, 1000] if name == "comcat-global" else [100, 300]
        row, main = count(events, threshold, minimum, ring)
        reference = body["observed"]["3"]["by lag"][WINDOW]
        fields = ("mean", "error", "events", "years", "after", "before")
        np.testing.assert_allclose([row[k] for k in fields], reference[:6], rtol=0, atol=1e-12)
        full[name] = row
        if name in ("scsn-hs2011", "scsn-gc2025"):
            california[name] = main
        if name in ("geonet-nz", "comcat-global"):
            values[f"{name}.radii"] = str(row["radii_reaching_ring"])
            values[f"{name}.pairs"] = str(row["pairs_in_both"])
        if name == "geonet-nz":
            # Split after choosing a single record per epicentre, as in old_checks.py.
            for label, use in (("before", events[0] < SPLIT), ("since", events[0] >= SPLIT)):
                part, _ = count(tuple(col[use] for col in events), threshold, minimum, ring)
                periods[label] = part
                values[f"{label}.events"] = str(part["events"])
                values[f"{label}.years"] = str(part["years"])
                values[f"{label}.mean"] = f"{part['mean']:+.3f}".replace("-", "−")
                values[f"{label}.error"] = f"{part['error']:.3f}"
    values.update(overlap(california["scsn-hs2011"], california["scsn-gc2025"]))
    return {"window": "300 <= |lag| < 1000 days", "main_events": "at least 3 magnitude units above the main threshold",
            "catalogues": full, "GeoNet split at 2012-01-01 UTC": periods, "values": values}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    path = ADDED / "count_geometry.json"
    result = calculate()
    if options.check:
        stored = json.loads(path.read_text(encoding="utf-8"))
        for group in ("catalogues", "GeoNet split at 2012-01-01 UTC"):
            for name, row in result[group].items():
                for k in ("mean", "error"):
                    np.testing.assert_allclose(row[k], stored[group][name][k], rtol=0, atol=1e-12)
                    stored[group][name][k] = row[k]
        if stored != result:
            raise ValueError(f"Result differs from {path.name}")
    else:
        path.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result["values"], ensure_ascii=False, indent=2))
