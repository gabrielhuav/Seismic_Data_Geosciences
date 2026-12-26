"""Added after the freeze: the public program of Kasahara (2016) beside this package, on the same events and the same computer.

    python added/original_program.py --program PROGRAM.exe --work FOLDER --out results/added [--only NAME ...] [--events N] [--runs 3]

The program is not distributed here (GPL-3.0, github.com/kshramt/trial_kshramt, commit a885880). Two things differ from its source: the distance,
which GeographicLib gives on the WGS84 ellipsoid, is the great circle of this package, so that both programs solve the same problem, and the
seconds of the search are written to the error stream: they begin when the catalogue has been read and end before anything is written, because the
result is kept in memory and written afterwards (parent and proximity only). Reading and writing text are therefore not counted against it; the time
of the whole process is kept apart. It is single-threaded. Both programs search with d = 1.6, w = 1, epicentres and no floor. The catalogue
that the author timed is searched twice, by epicentres and with the depths, as he did; with depths his program joins the arc and the difference of depth
as the sides of a right triangle and ours takes the straight line, so that a few parents may differ.
"""
import argparse
import datetime
import hashlib
import os
import pathlib
import statistics
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "experiments"))
from common import EXTERNAL, PACKAGE, Watch, disturbed, environment, keep_awake, load, source_hashes, wait_until_idle, write_json   # noqa: E402
from exact_parent import find_parents   # noqa: E402

D, OWN = 1.6, "scsn-hs2016-last-500000"


AUTHOR = PACKAGE.parents[1] / "data/raw/catalogs/scsn-hs2016/hs_1981_2016_comb_K4_A.cat_so_SCSN_v2q"


def of_the_author():
    """The 500,000 events that the author timed (334.1 s in the README): the last ones, in time, of the file that have a magnitude; read as his script does."""
    rows, first = [], datetime.datetime(1970, 1, 1)
    with open(AUTHOR, encoding="ascii") as stream:
        for line in stream:
            v = line.split(maxsplit=11)
            if float(v[10]) != 0:
                time_us = (datetime.datetime(int(v[0]), int(v[1]), int(v[2]), int(v[3])) - first) // datetime.timedelta(microseconds=1)
                rows.append((time_us + int(v[4]) * 60_000_000 + round(float(v[5]) * 1e6), float(v[7]), float(v[8]), float(v[10]), float(v[9])))
    rows.sort(key=lambda row: row[0])
    columns = list(zip(*rows[-500_000:]))
    return (np.array(columns[0], dtype=np.int64), *(np.array(c, dtype=np.float64) for c in columns[1:]))


def written(catalogue, path):
    t, latitude, longitude, magnitude, *depth = catalogue
    depth = depth[0] if depth else np.zeros(len(t))
    seconds = (t - t[0]) / 1e6
    with open(path, "w", encoding="ascii", newline="\n") as stream:
        stream.write(f"1.0 {D}\n")
        for row in zip(seconds.tolist(), magnitude.tolist(), latitude.tolist(), longitude.tolist(), depth.tolist()):
            stream.write("%r %r %r %r %r\n" % row)


def original(program, source, target):
    start = time.perf_counter()
    with open(source, "rb") as a, open(target, "wb") as b:
        done = subprocess.run([program], stdin=a, stdout=b, stderr=subprocess.PIPE, check=True)
    return float(done.stderr.split()[-1]), time.perf_counter() - start


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--program", required=True); parser.add_argument("--work", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True); parser.add_argument("--only", nargs="*")
    parser.add_argument("--events", type=int); parser.add_argument("--runs", type=int, default=3); parser.add_argument("--idle", type=float, default=5.0)
    o = parser.parse_args()
    keep_awake(); o.work.mkdir(parents=True, exist_ok=True)
    for name in o.only or (OWN, OWN + "-depth", *EXTERNAL):
        out = o.out / f"original-{name}{'-' + str(o.events) if o.events else ''}.json"
        if out.exists():
            continue
        c = load(name) if not name.startswith(OWN) else of_the_author() if name.endswith("-depth") else of_the_author()[:4]
        if o.events:
            c = tuple(x[:o.events] for x in c)
        source = o.work / f"{name}.txt"; written(c, source)
        search = lambda threads: find_parents(*c, d=D, w=1.0, r_min=0.0, threads=threads)
        search(1)                                                                       # compiles
        rows = []
        for run in range(o.runs):
            row = {}
            for kind in ("original", "index-1", "index-12"):
                for attempt in range(3):
                    before = wait_until_idle(o.idle, 14400)[0]
                    watch = Watch()
                    if kind == "original":
                        row[kind], row["original_with_reading_s"] = original(o.program, source, os.devnull)
                    else:
                        start = time.perf_counter(); search(int(kind[6:])); row[kind] = time.perf_counter() - start
                    bad = disturbed(watch.read(1 if kind == "original" else 0))
                    if not bad:
                        break
                row[kind + "_disturbed"], row[kind + "_load_before"] = bool(bad), before
            rows.append(row); print(name, run, row, flush=True)
        original(o.program, source, o.work / f"{name}.out")
        table = np.loadtxt(o.work / f"{name}.out", usecols=(0, 1, 2))
        n = len(c[0]); parent = np.full(n, -1); value = np.full(n, np.inf)
        parent[table[:, 0].astype(int)] = table[:, 1].astype(int); value[table[:, 0].astype(int)] = table[:, 2]
        ours = search(12)
        with np.errstate(divide="ignore"):
            mine = np.log10(ours.eta) - 3 * D
        zero, both = np.isneginf(mine), (parent >= 0) & (np.asarray(ours.parent) >= 0)
        plain = both & ~zero & ~np.isneginf(value)
        body = {"catalogue": name, "events": n, "d": D, "w": 1.0, "r_min": 0.0, "runs": rows,
                "median_s": {k: statistics.median(r[k] for r in rows) for k in ("original", "original_with_reading_s", "index-1", "index-12")},
                "events_with_a_parent": [int((parent >= 0).sum()), int((np.asarray(ours.parent) >= 0).sum())],
                "zero_proximity": [int(np.isneginf(value).sum()), int(zero.sum())],
                "compared": int(plain.sum()), "different_parents": int((parent[plain] != np.asarray(ours.parent)[plain]).sum()),
                "largest_difference_of_log10_eta": float(np.abs(value[plain] - mine[plain]).max()),
                "program_sha256": hashlib.sha256(open(o.program, "rb").read()).hexdigest(), "environment": environment(), "sources": source_hashes()}
        write_json(out, body)
        print(name, {k: body[k] for k in ("events", "median_s", "events_with_a_parent", "zero_proximity", "compared", "different_parents", "largest_difference_of_log10_eta")}, flush=True)


if __name__ == "__main__":
    main()
