"""Exploratory checks of catalogue coverage, added on 29 December 2026 after the main fits.

    python -I -B catalogue_coverage.py
    python -I -B catalogue_coverage.py --check

Only the packed originals, the prepared catalogues and NumPy are needed. No fitted
model, threshold or frozen file is changed. The modal rule is a descriptive proxy.
"""
import argparse
import csv
import hashlib
import json
import lzma
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]
RAW = ROOT / "research-data" / "catalogs"
PREPARED = ROOT / "outputs" / "exact_parent_search" / "prepared"
sys.path.insert(0, str(PACKAGE.parent / "exact_parent_search" / "data"))
from prepare_catalogs import b_value, iso_us, number  # noqa: E402

NZ, GC = "geonet-nz", "scsn-gc2025"
FLOORS = {"scsn-hs2011": (2.0, 2.5), GC: (2.0, 2.5), "scedc-qtm": (1.0, 1.5),
          "comcat-global": (4.6, 5.0), NZ: (2.5, 3.0)}
KEEP = ("earthquake", "blank")
ADD = ("outside of network interest", "other")


def checked(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Input digest mismatch: {path.name}")
    return path


def originals(name):
    files = json.loads((RAW / name / "manifest.json").read_text(encoding="utf-8"))["files"]
    for entry in files:
        packed = entry["packed"]
        yield checked(RAW / name / packed["file"], packed["sha256"])


def gc_codes(keys, mag):
    """The event type precedes the magnitude type in GC rows and the solution in 1D/3D rows."""
    path, = originals(GC)
    codes, rare = Counter(), {}
    with lzma.open(path, "rt", encoding="ascii") as stream:
        for row in map(str.split, stream):
            if len(row) == 29 and row[-2] == "gc":
                typ = row[-4]
            elif len(row) in (18, 19) and row[-1] in ("1d", "3d"):
                typ = row[-2]
            else:
                raise ValueError(f"Unknown solution layout for event {row[6]}")
            codes[typ] += 1
            if typ not in ("le", "re"):
                rare[row[6].encode("ascii")] = float(row[10])
    found = {k: float(m) for k, m in zip(keys, mag) if k in rare}
    if (found != rare or sum(codes.values()) != len(keys)
            or len(rare) != sum(v for k, v in codes.items() if k not in ("le", "re"))):
        raise ValueError("GC2025 type counts or magnitudes disagree with the prepared events")
    return {"codes": dict(sorted(codes.items())), "other_codes_n": len(rare),
            "other_codes_min_m": min(rare.values()), "other_codes_max_m": max(rare.values()),
            "other_codes_at_lowest_threshold": sum(m >= FLOORS[GC][0] - 1e-9 for m in rare.values())}


def north_east(lat, lon):
    # The query straddles the dateline. Longitudes must first be in [-180, 180].
    return (lat > -36.5) | (lon < 0)


def describe(m, low, main):
    n = len(m)
    result = {"n": n, "at_lowest": int((m >= low - 1e-9).sum()), "at_main": int((m >= main - 1e-9).sum())}
    if n >= 200:
        modal = b_value(m)["mc_max_curvature_plus_0.2"]
        result.update(mode=round(modal - 0.2, 1), mc=modal)
    return result


def periods(name, arrays):
    year = arrays["t_us"].astype("datetime64[us]").astype("datetime64[Y]").astype(int) + 1970
    mag, lat, lon = (arrays[k] for k in ("mag", "lat", "lon"))
    take = np.isfinite(mag)
    if name in (NZ, "comcat-global"):
        take &= ~(arrays["depth"] > 70)
    zones = {"all": take}
    if name == NZ:
        ne = north_east(lat, lon)
        zones.update(north_east=take & ne, remainder=take & ~ne)
    elif name == "comcat-global":
        zones.update(south=take & (lat < 0))
    result = {}
    last = int(year.max())
    for start in range(int(year.min()), last + 1, 5):
        end = min(last, start + 4)
        within = (year >= start) & (year <= end)
        record = {"first_year": start, "last_year": end}
        for label, mask in zones.items():
            sample = mag[mask & within]
            summary = describe(sample, *FLOORS[name])
            if name == NZ and summary["at_main"] >= 50:
                # Descriptive slope at the common floor using unbinned magnitudes.
                above = sample[sample >= FLOORS[NZ][1] - 1e-9]
                summary["b_at_3"] = float(np.log10(np.e) / (above.mean() - 2.95))
            record[label] = summary
        result[str(start)] = record
    return result


def summarise(rows):
    n = len(rows)
    ne = sum(north_east(a, b) for m, t, key, a, b, kind in rows)
    peak = max(rows, key=lambda r: r[0])
    return {"n": n, "north_east": ne, "north_east_percent": 100 * ne / n,
            "m5": sum(r[0] >= 5 - 1e-9 for r in rows), "m6": sum(r[0] >= 6 - 1e-9 for r in rows),
            "max_m": peak[0], "max_m_time": peak[1], "types": dict(sorted(Counter(r[5] for r in rows).items()))}


def geonet(arrays):
    dates = defaultdict(Counter)
    recent = {cut: {"n": 0, "blank": 0, "automatic_blank": 0} for cut in FLOORS[NZ]}
    kept, extra = [], []
    for path in originals(NZ):
        with lzma.open(path, "rt", encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                typ, time = row["eventtype"] or "blank", row["origintime"]
                year = int(time[:4])
                dates[typ][time[:10]] += 1
                if typ not in KEEP + ADD or number(row["depth"]) > 70:
                    continue
                m = number(row["magnitude"])
                if not np.isfinite(m):
                    continue
                if year >= 2012 and typ in KEEP:
                    for threshold, stats in recent.items():
                        if m >= threshold - 1e-9:
                            stats["n"] += 1
                            stats["blank"] += int(typ == "blank")
                            stats["automatic_blank"] += int(typ == "blank" and row["evaluationmode"] == "automatic")
                if m >= FLOORS[NZ][1] - 1e-9:
                    a, b = float(row["latitude"]), float(row["longitude"])
                    group = kept if typ in KEEP else extra
                    group.append((m, time, row["publicid"], a, b - 360 if b > 180 else b, typ))
    raw = {typ: {"n": sum(counts.values()), "first_year": int(min(counts)[:4]), "last_year": int(max(counts)[:4]),
                 "first_utc_date": min(counts), "last_utc_date": max(counts)}
           for typ, counts in sorted(dates.items())}
    for stats in recent.values():
        stats["blank_percent"] = 100 * stats["blank"] / stats["n"]
        stats["automatic_percent_of_blank"] = 100 * stats["automatic_blank"] / stats["blank"]

    # Check the original data against the sealed main sample before reducing epicentres.
    eligible = (arrays["mag"] >= FLOORS[NZ][1] - 1e-9) & ~(arrays["depth"] > 70)
    if sum(raw[k]["n"] for k in KEEP) != len(eligible) or len(kept) != eligible.sum():
        raise ValueError("GeoNet selection differs from the prepared catalogue")
    if len({r[2] for r in kept + extra}) != len(kept) + len(extra):
        raise ValueError("Repeated GeoNet identifiers at the main threshold")
    by_key = {r[2].encode("ascii"): r for r in kept}
    ordered = [by_key[k] for k in arrays["key"][eligible]]
    for label, index in (("mag", 0), ("t_us", 1), ("lat", 3), ("lon", 4)):
        values = [r[index] for r in ordered]
        np.testing.assert_array_equal(iso_us(values) if label == "t_us" else values, arrays[label][eligible])

    # Largest magnitude per epicentre, breaking ties by time and then by identifier.
    def reduce(rows):
        points = {}
        for row, t in zip(rows, iso_us([r[1] for r in rows])):
            key = row[3:5]
            rank = (-row[0], t, row[2])
            if key not in points or rank < points[key][0]:
                points[key] = rank, row
        return [r for rank, r in points.values()]

    main, combined = reduce(kept), reduce(kept + extra)
    added = [r for r in combined if r[5] in ADD]
    if len(main) + len(added) != len(combined):
        raise ValueError("Additional types have displaced original events at shared epicentres")
    return {"raw_types": raw, "since_2012": {str(k): v for k, v in recent.items()},
            "main_before_reduction": summarise(kept), "added_before_reduction": summarise(extra),
            "added_by_type_before_reduction": {k: summarise([r for r in extra if r[5] == k]) for k in ADD},
            "main": summarise(main), "added": summarise(added), "combined": summarise(combined)}


def calculate():
    seals = json.loads((PACKAGE / "FREEZE.json").read_text(encoding="utf-8"))["seals"][-1]["sha256"]
    result = {"added": "2026-12-29", "criteria": {
        "periods": "UTC calendar years, five at a time from the first year, through the last available date",
        "period_sample": "Finite assigned magnitudes before reducing repeated epicentres, excluding depths > 70 km in ComCat and GeoNet",
        "mc": "Mode in 0.1 bins plus 0.2 for n >= 200, lower mode on ties. Descriptive only.",
        "b_at_3": "log10(e) / (mean M - 2.95) for at least 50 events with M >= 3.0, descriptive only",
        "lowest_and_main_magnitudes": FLOORS,
        "north_east": "GeoNet latitude > -36.5 or longitude < 0 after subtracting 360 from longitudes > 180",
        "south": "ComCat latitude < 0",
        "raw_types": "All original GeoNet rows, blank denotes the empty type",
        "since_2012": "Earthquake or blank type, before reducing epicentres, excluding depths > 70 km",
        "geonet_selection": "M >= 3.0 excluding depths > 70 km. Main types: earthquake or blank. Additional types: outside of network interest and other.",
        "reduction": "Keep largest per epicentre, earliest on ties, then lowest identifier. Added counts refer to surviving additional types."
    }, "periods": {}}
    for name in FLOORS:
        path = PREPARED / f"{name}.npz"
        with np.load(checked(path, seals[path.name])) as data:
            arrays = {k: data[k] for k in ("t_us", "mag", "lat", "lon", "depth", "key")}
        result["periods"][name] = periods(name, arrays)
        if name == GC:
            result["gc2025"] = gc_codes(arrays["key"], arrays["mag"])
        elif name == NZ:
            result["geonet"] = geonet(arrays)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=PACKAGE / "results" / "added" / "catalogue_coverage.json")
    parser.add_argument("--check", action="store_true", help="Recalculate and compare without writing.")
    args = parser.parse_args()
    payload = json.dumps(calculate(), allow_nan=False, indent=1) + "\n"
    if args.check:
        if json.loads(args.out.read_text(encoding="utf-8")) != json.loads(payload):
            raise ValueError("Stored counts or estimates differ from the new calculation")
        print("Verified", args.out.name)
    else:
        args.out.write_text(payload, encoding="utf-8", newline="\n")
        print("Wrote", args.out.name)
