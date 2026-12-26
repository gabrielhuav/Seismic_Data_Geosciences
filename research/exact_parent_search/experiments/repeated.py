"""Two published analyses that repeat the parent search (question Q6 of the protocol).

    python repeated.py grid       --out <folder>      400 searches: 20 x 20 values of b in [0, 2] and d in [1, 3], the grid of
                                                      Zaliapin and Ben-Zion (2013, auxiliary Fig. D6), here on scsn-hs2011, m >= 2
    python repeated.py randomised --out <folder>      1 + 100 searches with w = 0, the random catalogues of the declustering of
                                                      Zaliapin and Ben-Zion (2020), here on the complete scsn-hs2011

Each search is one call of the public interface, so the tree is built every time. The time is the sum of those calls; making the
random catalogues and hashing the results are left out. Every method must give the same bits in every search. A disturbed run is
made again as in ``execute.py``. ``--share 20`` runs one search of every 20, chosen at random: only for rehearsals.
"""
import argparse
import hashlib
import json
import pathlib
import time

import numpy as np

from common import disturbed, environment, keep_awake, load, source_hashes, take, wait_until_idle, Watch, write_json
from baselines import run as other
from exact_parent import find_parents
from exact_parent.api import log10_eta_years_km

FLOOR_M = 10.0
ETA0_UNWEIGHTED = -1.0                      # log10 of the initial threshold of the 2020 paper for w = 0 (Table 3)
RANDOM_CATALOGUES, SEED, ATTEMPTS = 100, 20261223, 3
METHODS = {"index, 1 thread": ("index", 1), "index, all threads": ("index", 12), "scan, all threads": ("scan", 12),
           "strips, 1 thread": ("strips", 1), "strips, all threads": ("strips", 12)}


class Searches:
    """Searches with one method: their number, the sum of their times and one hash of all their results."""

    def __init__(self, method, threads):
        self.method, self.threads, self.count, self.seconds, self.digest = method, threads, 0, 0.0, hashlib.sha256()

    def __call__(self, catalogue, **options):
        begin = time.perf_counter()
        if self.method == "strips":
            got = other.find_parents("strips", *catalogue, threads=self.threads, **options)
        else:
            got = find_parents(*catalogue, method=self.method, threads=self.threads, **options)
        self.seconds += time.perf_counter() - begin
        self.count += 1
        self.digest.update(got.parent.tobytes())
        self.digest.update(got.eta.tobytes())
        return got


def grid(method, threads, share):
    catalogue = load("scsn-hs2011")
    catalogue = take(catalogue, catalogue[3] >= 2 - 1e-9)
    pairs = [(b, d) for b in np.linspace(0, 2, 20) for d in np.linspace(1, 3, 20)]
    Searches(method, threads)(tuple(column[:3000] for column in catalogue))                  # compiled before the clock starts
    search = Searches(method, threads)
    for k in np.random.default_rng(SEED).permutation(len(pairs))[:len(pairs) // share]:
        search(catalogue, w=float(pairs[k][0]), d=float(pairs[k][1]), r_min=FLOOR_M)
    return search, len(pairs), len(catalogue[0]), None


def randomised(method, threads, share):
    catalogue = load("scsn-hs2011")
    t, lat, lon, _ = catalogue
    n, rng = len(t), np.random.default_rng(SEED)
    Searches(method, threads)(tuple(column[:3000] for column in catalogue))
    search = Searches(method, threads)
    first = search(catalogue, w=0.0, r_min=FLOOR_M)
    background = np.flatnonzero(log10_eta_years_km(first.eta, 1.6) > ETA0_UNWEIGHTED)
    order_of = np.full(n, -1, np.int64)
    for _ in range(RANDOM_CATALOGUES // share):
        when = np.sort(rng.integers(int(t[0]), int(t[-1]) + 1, len(background)))
        place = background[rng.permutation(len(background))]
        order_of[:] = -1
        order_of[place] = np.arange(len(place))                              # the random event at the location of event i
        search((when, lat[place], lon[place], np.zeros(len(place))), queries=(t, lat, lon), exclude=order_of, w=0.0, r_min=FLOOR_M)
    return search, 1 + RANDOM_CATALOGUES, n, len(background)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("workload", choices=("grid", "randomised"))
    parser.add_argument("--method", choices=sorted(METHODS), action="append")
    parser.add_argument("--share", type=int, default=1)
    parser.add_argument("--idle", type=float, default=5.0)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    o = parser.parse_args()
    keep_awake()
    for name in o.method or METHODS:
        method, threads = METHODS[name]
        path = o.out / f"repeated-{o.workload}-{name.replace(', ', '-').replace(' ', '-')}.json"
        if path.exists() or (o.workload == "randomised" and method == "strips"):            # the strips answer the self-search only
            continue
        body = None
        for number in range(1, ATTEMPTS + 1):
            load_before = wait_until_idle(o.idle)[0]
            watch = Watch()
            search, total, events, background = (grid if o.workload == "grid" else randomised)(method, threads, o.share)
            seen = {**watch.read(), "load_before_percent": load_before, "seconds": search.seconds, "digest": search.digest.hexdigest()}
            if body is None or (seen["suspended_s"], seen["others_percent"]) < (body["suspended_s"], body["others_percent"]):
                body = seen
            body["attempts"] = number
            if not disturbed(body):
                break
        body = {"workload": o.workload, "method": name, "threads": threads, "events": events, "events_of_a_random_catalogue": background,
                "searches_run": search.count, "searches_of_the_analysis": total, "seconds_scaled": body["seconds"] * total / search.count,
                "scaled": search.count < total, **body, "label": "observed, external; random catalogues are synthetic",
                "environment": environment(), "sources": source_hashes()}
        write_json(path, body)
        print(o.workload, name, f"{search.count} of {total} searches, {body['seconds']:.1f} s, others {body['others_percent']} %", flush=True)
        for rival in o.out.glob(f"repeated-{o.workload}-*.json"):
            if json.loads(rival.read_text(encoding="utf-8"))["digest"] != body["digest"]:
                raise SystemExit(f"{name}: results different from those of {rival.name}. Stop: question Q1 of the protocol")
    if len({json.loads(path.read_text(encoding="utf-8"))["digest"] for path in o.out.glob(f"repeated-{o.workload}-*.json")}) > 1:         # of earlier calls
        raise SystemExit(f"{o.workload}: the methods gave different results. Stop: question Q1 of the protocol")


if __name__ == "__main__":
    main()
