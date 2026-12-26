"""Errors of the library functions behind hypotheses A2 and A3 of EXACTNESS.md, measured on this computer.

    python library_errors.py --out <folder> [--values 60000]

The sine and cosine of the positions, and the arc sine and power of the distance factor, are compared with 130-bit values
(mpmath) on arguments that cover every squared chord of the search: the whole range of the distance table, the antipodes,
arguments next to one half, and the edges of the cells. Errors are relative and given in units of 2^-52; A2 allows 256
of them and A3 allows 3. JavaScript is run in Node with the optimising compiler, with the baseline one and with none,
because the three must return the same bits.
"""
import argparse
import math
import pathlib
import subprocess
import tempfile

import numpy as np
from mpmath import libmp

from common import HERE, environment, source_hashes, write_json
from numba import njit

from exact_parent.arithmetic import CELLS, EMIN, RADIUS_M, SUB, positions

BITS, EXPONENTS = 130, (1.0, 1.3, 1.6, 2.3, 2.6, 3.0)
TIERS = {"optimised": [], "baseline": ["--no-turbofan", "--no-maglev", "--always-sparkplug"], "interpreted": ["--jitless"]}


def squared_chords(n):
    rng = np.random.default_rng(20261222)
    edges = np.concatenate([2.0 ** e * (1 + np.arange(1 << SUB) / (1 << SUB)) for e in range(EMIN, 3)])
    c2 = np.concatenate([2.0 ** rng.uniform(EMIN, 2, n), rng.uniform(0, 4, n), 1 + rng.normal(0, 1e-3, n // 4), 1 + rng.normal(0, 1e-12, n // 4),
                         4 - 2.0 ** rng.uniform(-52, 0, n // 4), edges, np.nextafter(edges, 0)])
    assert len(edges) >= CELLS - 1
    return c2[(c2 > 0) & (c2 <= 4)]


@njit
def compiled(c2, d, half, asin, r, power):
    """The distance factor as the search evaluates it, keeping the intermediate values."""
    for i in range(len(c2)):
        half[i] = min(1.0, 0.5 * math.sqrt(c2[i]))
        asin[i] = math.asin(half[i])
        r[i] = 2.0 * asin[i] * RADIUS_M
        power[i] = r[i] ** d


def largest(x, y, function):
    """Largest relative error of y = function(x), in units of 2^-52, over normal results."""
    worst = 0.0
    for a, b in zip(x.tolist(), y.tolist()):
        if abs(b) >= 2.0 ** -1022:
            true = function(libmp.from_float(a))
            if true != libmp.fzero:
                error = libmp.mpf_div(libmp.mpf_sub(libmp.from_float(b), true, BITS, "n"), true, 60, "n")
                worst = max(worst, abs(libmp.to_float(error)))
    return round(worst * 2 ** 52, 4)


def in_node(c2, d, folder, flags):
    np.concatenate([[d], c2]).tofile(folder / "in.f64")
    subprocess.run(["node", *flags, str(HERE / "library-errors.cjs"), str(folder / "in.f64"), str(folder / "out.f64")], check=True, capture_output=True)
    return np.fromfile(folder / "out.f64").reshape(4, -1)


def errors_of_positions(n):
    """Sine, cosine and distance of every computed position from the point of the sphere with its rounded angles."""
    rng = np.random.default_rng(20261223)
    lat = np.concatenate([rng.uniform(-90, 90, n), 10.0 ** rng.uniform(-12, 1.9, n // 4), 90 - 10.0 ** rng.uniform(-13, 1, n // 4)])
    lon = rng.uniform(-180, 180, len(lat))
    lon[::7] = 90 + 10.0 ** rng.uniform(-13, 1, len(lon[::7]))
    a, o, got = np.radians(lat), np.radians(lon), positions(lat, lon)
    sine, cosine = (lambda v: libmp.mpf_sin(v, BITS, "n")), (lambda v: libmp.mpf_cos(v, BITS, "n"))
    away = 0.0
    for i in range(len(lat)):
        p, q = libmp.from_float(float(a[i])), libmp.from_float(float(o[i]))
        c = cosine(p)
        true = libmp.mpf_mul(c, cosine(q)), libmp.mpf_mul(c, sine(q)), sine(p)
        gaps = [libmp.to_float(libmp.mpf_sub(libmp.from_float(float(got[i, k])), true[k], BITS, "n")) for k in range(3)]
        away = max(away, math.sqrt(sum(v * v for v in gaps)))
    return {"positions": len(lat), "sine": max(largest(a, np.sin(a), sine), largest(o, np.sin(o), sine)),
            "cosine": max(largest(a, np.cos(a), cosine), largest(o, np.cos(o), cosine)), "distance_from_the_sphere_point": round(away * 2 ** 52, 4)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--values", type=int, default=60_000)
    o = parser.parse_args()
    c2 = squared_chords(o.values)
    body = {"unit": "2^-52, relative; distances absolute on the unit sphere", "squared_chords": len(c2), "python": {}, "node": {},
            "positions": errors_of_positions(o.values), "environment": environment(), "sources": source_hashes()}
    body["environment"]["node"] = subprocess.run(["node", "--version"], capture_output=True, text=True, check=True).stdout.strip()
    with tempfile.TemporaryDirectory() as temporary:
        for d in EXPONENTS:
            half, asin, r, power = (np.empty(len(c2)) for _ in range(4))
            compiled(c2, d, half, asin, r, power)
            runs = {tier: in_node(c2, d, pathlib.Path(temporary), flags) for tier, flags in TIERS.items()}
            node = runs["optimised"]
            same = all((run.view(np.int64) == node.view(np.int64)).all() for run in runs.values())
            raised = lambda v: libmp.mpf_pow(v, libmp.from_float(d), BITS, "n")                                             # noqa: E731
            arc = lambda v: libmp.mpf_asin(v, BITS, "n")                                                                    # noqa: E731
            body["python"][f"d = {d:g}"] = {"asin": largest(half, asin, arc), "pow": largest(r, power, raised)}
            body["node"][f"d = {d:g}"] = {"asin": largest(node[0], node[1], arc), "pow": largest(node[2], node[3], raised), "same_bits_in_every_tier": same}
            print(f"d = {d:g}", body["python"][f"d = {d:g}"], body["node"][f"d = {d:g}"], flush=True)
    print(body["positions"])
    write_json(o.out / "library-errors.json", body)


if __name__ == "__main__":
    main()
