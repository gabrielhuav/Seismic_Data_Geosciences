"""Added after the freeze: the public program of Kasahara (2016) without any change of its source, linked with GeographicLib 2.8 (WGS84), on the 500,000
events and with the depths that its author timed. As he did, the whole process is timed, with the reading and the writing of its text.

    python added/original_unchanged.py --program PROGRAM.exe --work FOLDER --out results/added [--runs 3]
"""
import argparse
import hashlib
import pathlib
import statistics
import subprocess
import time

import numpy as np

import original_program as other
from common import Watch, disturbed, environment, keep_awake, source_hashes, wait_until_idle, write_json
from exact_parent import find_parents

parser = argparse.ArgumentParser()
parser.add_argument("--program", required=True); parser.add_argument("--work", type=pathlib.Path, required=True)
parser.add_argument("--out", type=pathlib.Path, required=True); parser.add_argument("--runs", type=int, default=3)
o = parser.parse_args()
keep_awake(); o.work.mkdir(parents=True, exist_ok=True)
rows, c = {}, other.of_the_author()
for events in (20_000, 40_000, 80_000, 500_000):
    part = tuple(x[-events:] for x in c); source, target = o.work / "unchanged.txt", o.work / "unchanged.out"; other.written(part, source)
    rows[events] = []
    for run in range(o.runs):
        for attempt in range(3):
            wait_until_idle(5.0, 14400); watch, start = Watch(), time.perf_counter()
            with open(source, "rb") as a, open(target, "wb") as b:
                subprocess.run([o.program], stdin=a, stdout=b, check=True)
            seconds = time.perf_counter() - start; bad = disturbed(watch.read(1))
            if not bad:
                break
        rows[events].append({"whole_process_s": seconds, "disturbed": bool(bad)}); print(events, rows[events][-1], flush=True)
table = np.loadtxt(target, usecols=(0, 1, 2)); at = table[:, 0].astype(int)
same = {}
for name, columns in (("with depth", c), ("epicentres", c[:4])):
    ours = np.asarray(find_parents(*columns, d=other.D, w=1.0, r_min=0.0, threads=12).parent)[at]
    same[name] = int((ours != table[:, 1].astype(int)).sum())
write_json(o.out / "unchanged-scsn-hs2016.json", {
    "runs": rows, "median_s": {k: statistics.median(r["whole_process_s"] for r in v) for k, v in rows.items()},
    "published_by_the_author_s": {"20000": 3.2, "40000": 8.5, "80000": 22.7, "500000": 334.1}, "events_compared": len(at),
    "different_parents": same, "program_sha256": hashlib.sha256(open(o.program, "rb").read()).hexdigest(),
    "library": "GeographicLib 2.8, archive SHA-256 e1ed47ba087c4b68ceb6829cb53f018961e5072d26eb1307f9871c8d2a48e463", "compiler": "g++ 13.1.0 -O3 -march=native -ffp-contract=off, C++14 (program) and C++17 (library)",
    "environment": environment(), "sources": source_hashes()})
print("different parents", same, "of", len(at))
