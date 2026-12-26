"""Turn every source catalogue into one array layout and describe it.

The downloaded files are treated as untrusted text: they are only split and converted to
numbers. Run with ``python -I -X utf8``. Output (``--out``, default
``outputs/exact_parent_search/prepared``, ignored by Git) holds one ``.npz`` per
catalogue with

    t_us   int64    origin time, integer microseconds since 1970-01-01 UTC
    lat    float64  degrees
    lon    float64  degrees
    depth  float64  km, NaN when absent
    mag    float64  reported magnitude, NaN when absent (never imputed here)
    key    bytes    provider identifier, or the source row number when none exists

Rows are ordered by (t_us, key bytes). ``CATALOGS.json`` records counts, rejected rows,
duplicates, coincident hypocentres, time and magnitude resolution, and input hashes.
No parent search is run in this script.

    python -I -X utf8 prepare_catalogs.py --name scsn-hs2011 --name geonet-nz
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
RAW = REPO / "data" / "raw" / "catalogs"
SSN = REPO / "research-data" / "catalogs" / "ssn-mx" / "ssn_19000101_20261106.csv"
NRCAN = REPO / "research-data" / "catalogs" / "nrcan-ca" / "eqarchive-en.csv"
FROZEN = REPO / "system" / "dist" / "sequences" / "data"
DAY_US = 86_400_000_000


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def civil_us(year, month, day, hour, minute, second):
    """Integer microseconds since 1970 from civil fields; seconds may be fractional or 60."""
    months = (np.asarray(year, dtype=np.int64) - 1970) * 12 + np.asarray(month, dtype=np.int64) - 1
    days = months.astype("datetime64[M]").astype("datetime64[D]").astype(np.int64) + np.asarray(day, dtype=np.int64) - 1
    seconds = np.rint(np.asarray(second, dtype=np.float64) * 1e6).astype(np.int64)
    return days * DAY_US + np.asarray(hour, dtype=np.int64) * 3_600_000_000 + np.asarray(minute, dtype=np.int64) * 60_000_000 + seconds


def iso_us(text):
    return np.array([s.rstrip("Z") for s in text], dtype="datetime64[us]").astype(np.int64)


def number(text):
    try:
        return float(text)
    except ValueError:
        return np.nan


def unassigned(mag, code, note, why):
    """Replace a provider's code for "no magnitude" by NaN and record how many rows had it."""
    rows = mag == code
    note[f"magnitude {code} set to missing: {why}"] = int(rows.sum())
    mag[rows] = np.nan
    return mag


def pack(t_us, lat, lon, depth, mag, key, extra=None):
    return dict(t_us=np.asarray(t_us, dtype=np.int64), lat=np.asarray(lat, dtype=np.float64),
                lon=np.asarray(lon, dtype=np.float64), depth=np.asarray(depth, dtype=np.float64),
                mag=np.asarray(mag, dtype=np.float64), key=np.asarray(key, dtype=np.bytes_), **(extra or {}))


# ---------------------------------------------------------------- readers
def read_hs2011():
    path = RAW / "scsn-hs2011" / "hs_1981_2011_06_comb_K2_A.cat_so_SCSN_v01"
    rows = [line.split() for line in open(path, encoding="ascii")]
    columns = list(zip(*[r[:11] for r in rows]))
    note = {}
    mag = unassigned(np.array(columns[10], dtype=np.float64), 0.0, note, "unassigned according to the format note")
    return [path], pack(civil_us(*[np.array(c, dtype=np.float64) for c in columns[:6]]), columns[7], columns[8],
                        columns[9], mag, columns[6]), len(rows), note


def read_gc2025():
    path = RAW / "scsn-gc2025" / "sc_1981_2025_1d_3d_gc_soda_noqb_10_1_SCSN.gc"
    rows = [line.split() for line in open(path, encoding="ascii")]
    columns = list(zip(*[r[:11] for r in rows]))
    solution = np.array([r[-2] if r[-2] in ("gc", "1d", "3d") else r[-1] for r in rows], dtype=np.bytes_)
    kinds, counts = np.unique(solution, return_counts=True)
    note = {"solution type": {k.decode(): int(c) for k, c in zip(kinds, counts)}}
    mag = unassigned(np.array(columns[10], dtype=np.float64), 0.0, note,
                     "2512 rows against about 240 at each neighbouring hundredth; 1651 of the 1656 events that the "
                     "2011 catalogue lists as unassigned and that are present here have it")
    return [path], pack(civil_us(*[np.array(c, dtype=np.float64) for c in columns[:6]]), columns[7], columns[8],
                        columns[9], mag, columns[6], {"solution": solution}), len(rows), note


def read_qtm():
    path = RAW / "scedc-qtm" / "qtm_final_9.5dev.hypo"
    with open(path, encoding="ascii") as handle:
        header = handle.readline().split()
        assert header[6:11] == ["EVENTID", "LATITUDE", "LONGITUDE", "DEPTH", "MAGNITUDE"] and header[-1] == "RELOCATED?"
        rows = [line.split() for line in handle]
    columns = list(zip(*rows))
    relocated = np.array(columns[16], dtype=np.int64).astype(np.uint8)
    key = [k.zfill(8) for k in columns[6]]
    detection = np.array([i != j for i, j in zip(columns[6], columns[13])])
    note = {"relocated": int(relocated.sum()),
            "not relocated, at the initial position of their template": int((detection & (relocated == 0)).sum()),
            "not relocated, network events at their own position": int((~detection & (relocated == 0)).sum())}
    return [path], pack(civil_us(*[np.array(c, dtype=np.float64) for c in columns[:6]]), columns[7], columns[8],
                        columns[9], columns[10], key, {"relocated": relocated}), len(rows), note


def read_windows(folder, fields):
    paths = sorted((RAW / folder).glob("*.csv"))
    rows, short = [], []
    receipt = {f["file"]: f for f in json.loads((RAW / folder / "RECEIPT.json").read_text(encoding="utf-8"))["files"]}
    for path in paths:
        with open(path, encoding="utf-8", newline="") as handle:
            block = list(csv.DictReader(handle))
        if len(block) != receipt[path.name]["service_count"]:
            short.append({"file": path.name, "rows": len(block), "service_count": receipt[path.name]["service_count"]})
        rows += [[r[f] for f in fields] for r in block]
    return paths, rows, {"windows whose row count differs from the service count": short}


def read_comcat():
    paths, rows, note = read_windows("comcat-global", ["time", "latitude", "longitude", "depth", "mag", "id", "type"])
    assert {r[6] for r in rows} == {"earthquake"}
    c = list(zip(*rows))
    return paths, pack(iso_us(c[0]), [number(v) for v in c[1]], [number(v) for v in c[2]], [number(v) for v in c[3]],
                       [number(v) for v in c[4]], c[5]), len(rows), note


def read_geonet():
    paths, rows, note = read_windows("geonet-nz", ["origintime", "latitude", "longitude", "depth", "magnitude", "publicid", "eventtype"])
    kinds, counts = np.unique([r[6] or "(blank)" for r in rows], return_counts=True)
    note["event type"] = {str(k): int(n) for k, n in zip(kinds, counts)}
    kept = [r for r in rows if r[6] in ("earthquake", "")]
    note["rows kept: event type earthquake or blank"] = len(kept)
    c = list(zip(*kept))
    mag = unassigned(np.array([number(v) for v in c[4]]), -9.0, note, "code, all before 2012")
    mag = unassigned(mag, 0.0, note, "59 rows, 2008-2011, and none at the neighbouring thousandths")
    return paths, pack(iso_us(c[0]), [number(v) for v in c[1]], [number(v) for v in c[2]], [number(v) for v in c[3]],
                       mag, c[5]), len(rows), note


def read_ssn():
    with open(SSN, encoding="utf-8", errors="replace", newline="") as handle:
        rows = [r for r in csv.reader(handle.read().splitlines()[5:]) if len(r) == 10]
    c = list(zip(*rows))
    key = ["%06d" % i for i in range(len(rows))]
    return [SSN], pack(iso_us([a + "T" + b for a, b in zip(c[0], c[1])]), [number(v) for v in c[3]], [number(v) for v in c[4]],
                       [number(v) for v in c[5]], [number(v) for v in c[2]], key), len(rows), {}


def read_nrcan():
    with open(NRCAN, encoding="utf-8-sig", errors="replace", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert all(r["date"].endswith("+0000") for r in rows)
    key = ["%06d" % i for i in range(len(rows))]
    return [NRCAN], pack(iso_us([r["date"][:-5] for r in rows]), [number(r["latitude"]) for r in rows],
                         [number(r["longitude"]) for r in rows], [np.nan] * len(rows), [number(r["magnitude"]) for r in rows],
                         key), len(rows), {"depth": "left missing: the source does not state its unit"}


def read_frozen(cut, source):
    path = FROZEN / f"inputs_{cut}.json"
    rows = json.loads(path.read_text(encoding="utf-8"))["sources"][source]
    extra = {"t_year": np.array([r["t_year"] for r in rows])}
    return [path], pack(iso_us([r["time_utc"] for r in rows]), [r["latitude"] for r in rows], [r["longitude"] for r in rows],
                        [np.nan] * len(rows), [r["magnitude"] for r in rows], [r["record_id"] for r in rows], extra), len(rows), {}


READERS = {
    "scsn-hs2011": ("observed, external", read_hs2011),
    "scsn-gc2025": ("observed, external", read_gc2025),
    "scedc-qtm": ("observed, external", read_qtm),
    "comcat-global": ("observed, external", read_comcat),
    "geonet-nz": ("observed, external", read_geonet),
    "ssn-full": ("observed, repository", read_ssn),
    "nrcan-full": ("observed, repository", read_nrcan),
    **{f"{s}-m{cut.replace('_', '')}": ("observed, repository", lambda c=cut, s=s: read_frozen(c, s))
       for cut in ("3_5", "4_1", "4_5") for s in ("ssn", "usgs", "alaska")},
}


# ---------------------------------------------------------------- description
def b_value(mag, step=0.1):
    """Maximum curvature + 0.2 and the Aki-Utsu estimate on 0.1 bins; descriptive only."""
    bins = np.rint(mag[np.isfinite(mag)] / step).astype(np.int64)
    low = bins.min()
    counts = np.bincount(bins - low)
    cut = low + int(np.argmax(counts)) + 2
    above = bins[bins >= cut]
    mean = above.mean() * step
    return {"mc_max_curvature_plus_0.2": round(cut * step, 1), "events_at_or_above": int(len(above)),
            "b": round(float(np.log10(np.e) / (mean - (cut * step - step / 2))), 3)}


def resolution(values, steps):
    """Largest listed step of which every value is a multiple."""
    for step in steps:
        if np.all(np.abs(values / step - np.rint(values / step)) < 1e-6):
            return step
    return None


def describe(data):
    t, lat, lon, mag = data["t_us"], data["lat"], data["lon"], data["mag"]
    n = len(t)
    place = np.stack([lat, lon], axis=1)
    _, inverse, counts = np.unique(place, axis=0, return_inverse=True, return_counts=True)
    size = counts[inverse]
    whole = np.concatenate([[False], (np.diff(t) == 0)])
    groups = np.unique(t, return_counts=True)[1]
    seconds = t.astype(np.float64)
    finite = mag[np.isfinite(mag)]
    gap = np.sort(np.where(lon < 0, lon + 360, lon))
    return {
        "events": int(n), "first_utc": str(np.datetime64(int(t[0]), "us")), "last_utc": str(np.datetime64(int(t[-1]), "us")),
        "magnitude_missing": int(np.isnan(mag).sum()),
        "magnitude_quantiles_0_1_50_99_100": [round(float(q), 3) for q in np.quantile(finite, [0, .01, .5, .99, 1])],
        "magnitude_step": resolution(finite, [0.1, 0.01, 0.001]), "gutenberg_richter": b_value(mag),
        "time_step_us": resolution(seconds, [1_000_000, 100_000, 10_000, 1_000, 1]),
        "events_sharing_time_with_the_previous": int(whole.sum()), "largest_equal_time_group": int(groups.max()),
        "equal_time_pairs": int((groups * (groups - 1) // 2).sum()),
        "distinct_epicentres": int(len(counts)), "events_sharing_an_epicentre": int((size > 1).sum()),
        "largest_shared_epicentre": int(counts.max()),
        "latitude_range": [float(lat.min()), float(lat.max())], "longitude_range": [float(lon.min()), float(lon.max())],
        "longitude_range_0_360": [float(gap[0]), float(gap[-1])],
        "both_sides_of_the_antimeridian": bool((lon > 179).any() and (lon < -179).any()),
    }


def prepare(name, out):
    label, reader = READERS[name]
    paths, data, rows, note = reader()
    good = np.isfinite(data["lat"]) & np.isfinite(data["lon"]) & (np.abs(data["lat"]) <= 90) & (np.abs(data["lon"]) <= 360)
    note["rows without a usable epicentre"] = int((~good).sum())
    data = {k: v[good] for k, v in data.items()}
    data["lon"] = np.where(data["lon"] > 180, data["lon"] - 360, data["lon"])
    order = np.lexsort((data["key"], data["t_us"]))
    data = {k: v[order] for k, v in data.items()}
    _, first = np.unique(data["key"], return_index=True)
    keep = np.zeros(len(data["key"]), dtype=bool)
    keep[first] = True
    note["repeated identifiers removed (first kept)"] = int((~keep).sum())
    data = {k: v[keep] for k, v in data.items()}
    out.mkdir(parents=True, exist_ok=True)
    target = out / f"{name}.npz"
    np.savez(target, **data)
    arrays = hashlib.sha256(b"".join(data[k].tobytes() for k in ("t_us", "lat", "lon", "mag"))).hexdigest()
    return {"name": name, "label": label, "rows_read": rows, "notes": note, "arrays_sha256": arrays,
            "inputs": [{"path": p.relative_to(REPO).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p)} for p in paths]
            if len(paths) < 4 else {"receipt": (paths[0].parent / "RECEIPT.json").relative_to(REPO).as_posix(), "files": len(paths)},
            **describe(data)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", action="append", choices=sorted(READERS))
    parser.add_argument("--out", type=pathlib.Path, default=REPO / "outputs" / "exact_parent_search" / "prepared")
    parser.add_argument("--summary", type=pathlib.Path, default=pathlib.Path(__file__).with_name("CATALOGS.json"))
    options = parser.parse_args()
    known = json.loads(options.summary.read_text(encoding="utf-8"))["catalogs"] if options.summary.exists() else []
    table = {entry["name"]: entry for entry in known}
    for name in options.name or READERS:
        table[name] = prepare(name, options.out)
        print(json.dumps({k: v for k, v in table[name].items() if k != "inputs"}, ensure_ascii=False, indent=1), flush=True)
    body = {"schema": "prepared-catalogues/1", "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "order": "t_us ascending, then key bytes ascending", "catalogs": [table[k] for k in READERS if k in table]}
    options.summary.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.exit(main())
