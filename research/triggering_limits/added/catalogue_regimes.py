"""Exploratory counts added after the fits. Only NumPy and the CPU are needed.

    python -I -B research/triggering_limits/added/catalogue_regimes.py
    python -I -B research/triggering_limits/added/catalogue_regimes.py --check

Read both providers' packed CSV files, verify the eligible records against the
sealed prepared arrays and compare sample sizes with the archived fits. No refit.
"""
import argparse
import csv
import hashlib
import io
import json
import lzma
from collections import Counter
from pathlib import Path

import numpy as np


PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]
PREPARED = ROOT / "outputs" / "exact_parent_search" / "prepared"
RESULTS = PACKAGE / "results"
NZ, WORLD = "geonet-nz", "comcat-global"
FLOORS = {NZ: (2.5, 3.0, 3.5), WORLD: (4.6, 5.0, 5.5)}
PERIODS = ((1987, 2011), (1988, 2011), (2012, 2025), (2013, 2025))
DAY_US = 86_400_000_000


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def utc(t):
    return str(np.datetime64(int(t), "us")) + "Z"


def provider(name):
    """Read all ComCat rows for the ID check and GeoNet from the lowest threshold."""
    folder = ROOT / "research-data" / "catalogs" / name
    files = read_json(folder / "manifest.json")["files"]
    start = end = files[0]["window"][0]
    records, dates = [], []
    total = 0
    for entry in files:
        require(entry["window"][0] == end, f"Non-contiguous windows in {name}")
        end = entry["window"][1]
        packed = entry["packed"]
        payload = (folder / packed["file"]).read_bytes()
        require(hashlib.sha256(payload).hexdigest() == packed["sha256"], packed["file"])
        raw = lzma.decompress(payload)
        require(hashlib.sha256(raw).hexdigest() == entry["sha256"], entry["file"])
        rows = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""))
        count = 0
        for row in rows:
            count += 1
            if name == NZ:
                time = row["origintime"]
                if time.startswith("1987-"):
                    dates.append(time)
                if row["eventtype"] not in ("earthquake", ""):
                    continue
                key, m = row["publicid"], row["magnitude"]
                depth_type, mag_type = row["depthtype"], row["magnitudetype"]
            else:
                require(row["type"] == "earthquake", f"Unexpected type for {row['id']}")
                time, key, m = row["time"], row["id"], row["mag"]
                depth_type, mag_type = "", row["magType"]
            mag = float(m or "nan")
            if name == NZ and (not np.isfinite(mag) or mag < FLOORS[name][0] - 1e-9):
                continue
            lon = float(row["longitude"])
            records.append((time.rstrip("Z"), key, float(row["latitude"]), lon - 360 if lon > 180 else lon,
                            mag, float(row["depth"] or "nan"), depth_type, mag_type))
        require(count == entry["service_count"], f"Row count mismatch for {entry['file']}")
        total += count
    source = {"windows": len(files), "start_utc": start, "end_utc": end, "rows": total}
    if name == NZ:
        source["raw_1987"] = {"n": len(dates), "first_utc": min(dates), "last_utc": max(dates),
                              "by_month": dict(sorted(Counter(t[:7] for t in dates).items()))}
    time, key, lat, lon, m, depth, kind, scale = zip(*records)
    data = dict(t_us=np.array(time, dtype="datetime64[us]").astype(np.int64), key=np.asarray(key, dtype=np.bytes_),
                lat=np.asarray(lat), lon=np.asarray(lon), mag=np.asarray(m), depth=np.asarray(depth),
                depth_type=np.asarray(kind), mag_type=np.asarray(scale))
    order = np.lexsort((data["key"], data["t_us"]))
    return source, {k: x[order] for k, x in data.items()}


def check_prepared(name, data):
    path = PREPARED / f"{name}.npz"
    seal = read_json(PACKAGE / "FREEZE.json")["seals"][-1]["sha256"][path.name]
    require(hashlib.sha256(path.read_bytes()).hexdigest() == seal, f"Prepared input digest mismatch for {name}")
    with np.load(path) as d:
        m = d["mag"]
        mask = np.isfinite(m) & (m >= FLOORS[name][0] - 1e-9) if name == NZ else slice(None)
        for key in ("key", "t_us", "lat", "lon", "mag", "depth"):
            np.testing.assert_array_equal(data[key], d[key][mask], err_msg=f"{name} {key}")
    return seal


def sample(data, floor, all_depths=False):
    """Reduce once across the full time span. Input is ordered by time then ID."""
    take = np.isfinite(data["mag"]) & (data["mag"] >= floor - 1e-9)
    if not all_depths:
        take &= ~(data["depth"] > 70)
    ii = np.flatnonzero(take)
    lat, lon, m = (data[k] for k in ("lat", "lon", "mag"))
    order = ii[np.lexsort((ii, -m[ii], lon[ii], lat[ii]))]
    first = np.r_[True, (np.diff(lat[order]) != 0) | (np.diff(lon[order]) != 0)]
    return len(ii), np.sort(order[first])


def scoring(name, floor, t):
    """The fit includes the 70% boundary. Compare the exact split with the days in the model."""
    elapsed = t - t[0]
    days = elapsed / DAY_US
    fit = 10 * elapsed <= 7 * elapsed[-1]
    np.testing.assert_array_equal(fit, days <= 0.7 * days[-1])
    n = int(fit.sum())
    split, remainder = divmod(7 * int(elapsed[-1]), 10)
    require(remainder == 0, "The split cannot be represented in whole microseconds")
    archived = read_json(RESULTS / "later" / f"{name}-{floor}.json")
    require((n, len(t) - n) == (archived["first_events"], archived["later_events"]), f"Scoring split for {name}")
    result = {"first_utc": utc(t[0]), "last_utc": utc(t[-1]), "split_utc": utc(t[0] + split),
              "last_fit_utc": utc(t[n - 1]), "first_later_utc": utc(t[n]), "fit_n": n, "later_n": len(t) - n,
              "fit_days": split / DAY_US, "later_days": (int(elapsed[-1]) - split) / DAY_US}
    if name == NZ:
        since = t >= np.datetime64("2012-01-01", "us").astype(np.int64)
        result.update(fit_before_2012_n=int((fit & ~since).sum()), fit_since_2012_n=int((fit & since).sum()),
                      later_before_2012_n=int((~fit & ~since).sum()), later_since_2012_n=int((~fit & since).sum()))
    return result


def counts(values):
    return dict(sorted(Counter(values.tolist()).items()))


def usgs_mx(data, main, fit_n):
    """Compare unique provider IDs and origin times, without a time or distance tolerance."""
    frozen = read_json(PACKAGE.parent / "exact_parent_search" / "FREEZE.json")
    path = PREPARED / "usgs-m35.npz"
    source = "system/dist/sequences/data/inputs_3_5.json"
    raw_sha = frozen["engines_published_earlier"][source]
    prepared_sha = frozen["prepared_catalogues"][path.name]
    require(hashlib.sha256((ROOT / source).read_bytes()).hexdigest() == raw_sha, source)
    require(hashlib.sha256(path.read_bytes()).hexdigest() == prepared_sha, path.name)
    rows = read_json(ROOT / source)["sources"]["usgs"]
    ids = np.asarray([r["record_id"] for r in rows], dtype=np.bytes_)
    times = np.array([r["time_utc"].rstrip("Z") for r in rows], dtype="datetime64[us]").astype(np.int64)
    mag = np.asarray([r["magnitude"] for r in rows])
    order = np.lexsort((ids, times))
    with np.load(path) as d:
        for k, x in (("key", ids), ("t_us", times), ("mag", mag)):
            np.testing.assert_array_equal(d[k], x[order], err_msg=f"usgs-m35 {k}")
    prefix = b"usgs-mx-historical~"
    require(all(k.startswith(prefix) for k in ids), "Unexpected development ID prefix")
    mx = np.asarray([k[len(prefix):] for k in ids])
    world = data["key"]
    for keys in (mx, world):
        require(len(np.unique(keys)) == len(keys) and np.all(keys != b""), "Missing or repeated USGS ID")
    _, left, right = np.intersect1d(mx, world, assume_unique=True, return_indices=True)
    common = np.zeros(len(world), dtype=bool)
    same_time = np.zeros_like(common)
    common[right] = True
    same_time[right] = times[left] == data["t_us"][right]
    result = {"n": len(mx), "at_least_4_n": int((mag >= 4).sum()),
              "at_least_4_shared_n": int(((mag[left] >= 4) & same_time[right]).sum()),
              "source_sha256": raw_sha, "prepared_sha256": prepared_sha}
    for name, ix in (("full", slice(None)), ("main", main), ("fit", main[:fit_n]), ("later", main[fit_n:])):
        both, n = int(same_time[ix].sum()), len(world[ix])
        result[name] = {"comcat_n": n, "id_n": int(common[ix].sum()), "id_and_time_n": both,
                        "percent_of_comcat": 100 * both / n, "percent_of_usgs_mx": 100 * both / len(mx)}
    return result


def depths(name, data, ix):
    z = data["depth"][ix]
    km = (12, 5, 33) if name == NZ else (10, 33, 35)
    exact = {str(v): int((z == v).sum()) for v in km}
    total = sum(exact.values())
    result = {"n": len(z), "missing_n": int(np.isnan(z).sum()), "exact_by_km": exact, "exact_n": total,
              "exact_percent": 100 * total / len(z)}
    if name == NZ:
        kinds = data["depth_type"][ix]
        assigned = z[kinds == "operator assigned"]
        by_km = {str(v): int((assigned == v).sum()) for v in km}
        result.update(depthtype=counts(kinds), operator_assigned_n=len(assigned),
                      operator_assigned_percent=100 * len(assigned) / len(z), operator_assigned_by_km=by_km,
                      operator_assigned_at_three_depths_percent=100 * sum(by_km.values()) / len(assigned))
    return result


def catalogue(name):
    source, data = provider(name)
    source["prepared_sha256"] = check_prepared(name, data)
    floors = FLOORS[name]
    result = {"source": source, "main_threshold": floors[1], "samples": {}, "annual": {}}
    if name == NZ:
        result.update(medians={}, change_percent={})
    years = data["t_us"].astype("datetime64[us]").astype("datetime64[Y]").astype(int) + 1970
    for floor in (*floors, 5.0) if name == NZ else floors:
        key = str(floor)
        n, ix = sample(data, floor)
        t, y = data["t_us"][ix], years[ix]
        result["samples"][key] = {"before_reduction": n, "n": len(ix)}
        if floor in floors:
            archived = read_json(RESULTS / "limits" / f"{name}-{floor}" / "complete.json")
            require((len(ix), n - len(ix)) == (archived["events"], archived["events_left_out"]),
                    f"Sample differs from archived fit for {name}, M >= {floor}")
        years_in_query = range(int(source["start_utc"][:4]), int(source["end_utc"][:4]))
        zones = {"all": np.ones(len(ix), dtype=bool)}
        if name == NZ:
            ne = (data["lat"][ix] > -36.5) | (data["lon"][ix] < 0)
            zones.update(north_east=ne, remainder=~ne)
            result["medians"][key], result["change_percent"][key] = {}, {}
        annual = result["annual"][key] = {}
        for zone, mask in zones.items():
            by_year = Counter(y[mask].tolist())
            annual[zone] = {str(year): by_year[year] for year in years_in_query}
            require(sum(annual[zone].values()) == int(mask.sum()), "Event outside query years")
            if name == NZ:
                med = {f"{a}-{b}": float(np.median([by_year[j] for j in range(a, b + 1)])) for a, b in PERIODS}
                result["medians"][key][zone] = med
                result["change_percent"][key][zone] = 100 * (med["2012-2025"] / med["1987-2011"] - 1)
        if floor == floors[1]:
            before, deep = sample(data, floor, all_depths=True)
            result["all_depths"] = {"before_reduction": before, "n": len(deep)}
            result["depth"] = depths(name, data, ix)
            result["score"] = scoring(name, floor, t)
            if name == WORLD:
                result["usgs_mx"] = usgs_mx(data, ix, result["score"]["fit_n"])
            if name == NZ:
                result["main_1987_by_month"] = counts(t[y == 1987].astype("datetime64[us]").astype("datetime64[M]").astype(str))
                result["periods"] = {}
                for label, mask in (("1987-2011", y < 2012), ("2012-2025", y >= 2012)):
                    result["periods"][label] = {"n": int(mask.sum()), "magnitudetype": counts(data["mag_type"][ix[mask]]),
                                                "depthtype": counts(data["depth_type"][ix[mask]])}
    return result


def calculate():
    return {"criteria": {
        "selection": "ComCat earthquake or GeoNet earthquake or blank. Finite reported M >= threshold minus 1e-9. Exclude depth > 70 km except in all_depths.",
        "reduction": "Largest M at each exact epicentre across the full selection, earliest time then smallest identifier on ties.",
        "annual": "UTC calendar years after reduction, including zero counts. GeoNet M >= 5.0 is descriptive only.",
        "north_east": "GeoNet latitude > -36.5 or longitude < 0 after subtracting 360 from longitudes > 180.",
        "medians": "Median annual count, inclusive calendar years. The year 2012 groups events by date, not individual processing method.",
        "change_percent": "100 times (median for 2012-2025 divided by median for 1987-2011 minus one).",
        "score": "Main sample. Fit through 70% of elapsed time from first to last retained event, score strictly later events.",
        "usgs_mx": "All usgs-m35 development rows against full ComCat, its reduced main sample and its two scoring periods. Remove only the local usgs-mx-historical~ prefix. Count exact USGS IDs, then require identical UTC origin times in microseconds. Percentages use these joint matches and the indicated sample sizes. M >= 4 refers to the Mexican file.",
        "depth": "Main sample after reduction. Exact reported km, without rounding. Only GeoNet supplies depthtype. Empty means unlabelled. No assignment is inferred from the value."
    }, "geonet": catalogue(NZ), "comcat": catalogue(WORLD)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=RESULTS / "added" / "catalogue_regimes.json")
    parser.add_argument("--check", action="store_true", help="Compare with the archived counts without writing.")
    args = parser.parse_args()
    result = calculate()
    if args.check:
        require(read_json(args.out) == result, "Stored counts differ from the new calculation")
        print("Verified", args.out.name)
    else:
        args.out.write_text(json.dumps(result, allow_nan=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("Wrote", args.out.name)
