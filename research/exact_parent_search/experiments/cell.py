"""One measurement in a fresh process.

    python cell.py '{"catalogue": "scsn-gc2025", "method": "index", "options": {"w": 1.0, "threads": 1}}' result.json

The compiled kernels are loaded and exercised on a small synthetic catalogue before the clock starts. When a reference
exists (see ``--reference``), the result is compared with it bit by bit after the measurement.
"""
import argparse
import hashlib
import json
import os
import pathlib
import sys
import threading
import time

import numpy as np
import psutil

from common import REPO, Watch, code_state, environment, label, load, synthetic, take, thinned, write_json
from baselines import rules, run as other
from exact_parent import find_parents
from exact_parent.arithmetic import RADIUS_M

REFERENCES = REPO / "outputs" / "exact_parent_search" / "references"


def variant(cell):
    """The catalogue of a cell after its declared transformations, applied in this order."""
    catalogue = load(cell["catalogue"], depth=cell.get("hypocentral", False))
    if "min_magnitude" in cell:
        catalogue = take(catalogue, catalogue[3] >= cell["min_magnitude"] - 1e-9)
    if "randomised_seed" in cell:
        catalogue = synthetic.randomised(*catalogue[:4], cell["randomised_seed"])
    if "decreasing_magnitudes" in cell:                       # adverse case: strictly decreasing, every event stays on the frontier
        catalogue = (*catalogue[:3], np.sort(catalogue[3])[::-1] - 1e-9 * np.arange(len(catalogue[0])))
    if "one_epicentre" in cell:                               # adverse case: no spatial information
        catalogue = (catalogue[0], np.full(len(catalogue[0]), 35.0), np.full(len(catalogue[0]), -117.0), catalogue[3])
    if "thin" in cell and cell["thin"] < len(catalogue[0]):
        catalogue = thinned(catalogue, cell["thin"], cell.get("thin_seed", 1))
    return catalogue


def reference_path(cell):
    """References depend on the catalogue and on d, w and r_min only."""
    keys = ("catalogue", "min_magnitude", "randomised_seed", "decreasing_magnitudes", "one_epicentre", "thin", "thin_seed",
            "hypocentral")
    text = json.dumps({**{k: cell[k] for k in keys if k in cell},
                       **{k: cell["options"].get(k, v) for k, v in (("d", 1.6), ("w", 1.0), ("r_min", 0.0))}}, sort_keys=True)
    return REFERENCES / (cell["catalogue"] + "-" + hashlib.sha256(text.encode()).hexdigest()[:16] + ".npz"), text


def rows_with_numpy(t, lat, lon, mag, d, w, r_min):
    """The usual way to write the exhaustive search in an array language: one vector expression per event."""
    seconds, phi, lam, f = (t - t[0]) * 1e-6, np.radians(lat), np.radians(lon), 10.0 ** (-w * mag)
    cos_phi, parent, eta = np.cos(phi), np.full(len(t), -1, np.int64), np.full(len(t), np.inf)
    for i in range(1, len(t)):
        a = np.sin((phi[:i] - phi[i]) / 2) ** 2 + cos_phi[:i] * cos_phi[i] * np.sin((lam[:i] - lam[i]) / 2) ** 2
        r = np.maximum(2 * RADIUS_M * np.arcsin(np.minimum(1, np.sqrt(a))), r_min)
        lag = seconds[i] - seconds[:i]
        value = np.where(lag > 0, lag * r ** d * f[:i], np.inf)
        k = int(np.argmin(value))
        if value[k] < np.inf:
            parent[i], eta[i] = k, value[k]
    return parent, eta


def watched(process, action):
    """Result of ``action`` and the resident set during it: seconds since its start and bytes at every new maximum. Windows allows a
    reading every 15 ms or so; what lasts less is seen in the largest size that it keeps, once that one has grown."""
    begin, first, stop = time.perf_counter(), process.memory_info(), threading.Event()
    maxima = [(0.0, first.rss)]

    def watch():
        while not stop.wait(0.003):
            now = process.memory_info()
            size = now.peak_wset if getattr(now, "peak_wset", 0) > getattr(first, "peak_wset", 0) else now.rss
            if size > maxima[-1][1]:
                maxima.append((time.perf_counter() - begin, size))

    watcher = threading.Thread(target=watch)
    watcher.start()
    try:
        return action(), maxima
    finally:
        stop.set()
        watcher.join()


def measure(cell, catalogue):
    method, options = cell["method"], dict(cell["options"])
    n, targets = len(catalogue[0]), None
    if "targets" in cell:
        targets = np.sort(np.random.default_rng(cell.get("targets_seed", 7)).choice(n, min(n, cell["targets"]), replace=False))
    if method in ("index", "scan", "definition"):
        queries = None if targets is None else tuple(catalogue[k][targets] for k in ((0, 1, 2, 4) if len(catalogue) == 5 else (0, 1, 2)))
        got = find_parents(*catalogue, method=method, queries=queries, **options)
        return got.parent, got.eta, got.info, targets
    if method in ("strips", "forest", "bands", "spacetime"):
        got = other.find_parents(method, *catalogue, targets=targets, **options)
    elif method == "ablation":
        got = other.ablation(*catalogue, options.pop("use"), targets=np.arange(n) if targets is None else targets, **options)
    elif method == "restricted":
        return *rules.apply(options.pop("rule"), *catalogue[:4], **options), None
    elif method == "numpy-rows":
        begin = time.perf_counter()
        parent, eta = rows_with_numpy(*catalogue[:4], options.get("d", 1.6), options.get("w", 1.0), options.get("r_min", 0.0))
        return parent, eta, {"total_s": time.perf_counter() - begin}, None
    else:
        raise ValueError(method)
    pick = slice(None) if targets is None else targets
    return got.parent[pick], got.eta[pick], got.info, targets


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cell")
    parser.add_argument("result", type=pathlib.Path)
    parser.add_argument("--reference", action="store_true", help="store the arrays as the reference of this catalogue and metric")
    options = parser.parse_args()
    cell = json.loads(options.cell)
    process = psutil.Process()
    small = synthetic.etas(3000, 1)
    if cell.get("hypocentral"):
        small = (*small, np.zeros(3000))
    measure({k: v for k, v in cell.items() if k not in ("targets", "catalogue")} | {"catalogue": "small"}, small)
    catalogue = variant(cell)
    before, watch = process.memory_info().rss, Watch()
    if cell.get("memory"):                                    # not a timing: a second thread samples the resident set
        (parent, eta, info, targets), maxima = watched(process, lambda: measure(cell, catalogue))
        info["peak_increase_bytes"] = max(size for when, size in maxima if when <= info["total_s"]) - before      # until the search ends
    else:
        parent, eta, info, targets = measure(cell, catalogue)
    seen = watch.read()
    path, meaning = reference_path(cell)
    body = {"cell": cell, "label": label(cell["catalogue"]), "events": len(catalogue[0]), "info": info, **seen,
            "parent_sha256": hashlib.sha256(parent.tobytes()).hexdigest(),
            "eta_sha256": hashlib.sha256(eta.tobytes()).hexdigest(), "environment": environment(), "code": code_state(),
            "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if options.reference:
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part.npz")
        np.savez(part, parent=parent, eta=eta)
        os.replace(part, path)
    elif path.exists():
        with np.load(path) as reference:
            pick = slice(None) if targets is None else targets
            body["reference"] = meaning
            body["different_parents"] = int((reference["parent"][pick] != parent).sum())
            body["different_eta"] = int((reference["eta"][pick] != eta).sum())
    write_json(options.result, body)


if __name__ == "__main__":
    sys.exit(main())
