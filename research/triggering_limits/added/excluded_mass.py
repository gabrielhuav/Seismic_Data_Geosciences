"""Post hoc E1 check at fixed parameters and fixed background, with no fitting.

From research/triggering_limits, after preparing the five catalogues as in
../exact_parent_search/REPEAT.md, run:

    python added/excluded_mass.py --check

This CPU calculation reads the complete laws, the five background rate vectors
in results/added/excluded_mass_backgrounds.npz and the sealed catalogues. It
checks the numbers in results/added/excluded_mass.json. No GPU is needed.
Use --out DIRECTORY to write the summary elsewhere. To recreate the small NPZ
from the original local E1 arrays, add --archive-backgrounds to --out. That
step alone requires outputs/triggering_limits/*.npz matching complete.json.

For each target, sum excluded source rates directly and divide by the full
rate including the background. Each limit is applied separately. The relative
change in background share after renormalising the remaining probabilities is
reported separately. Neither quantity is the integral of the triggering law.
"""
import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
from numba import njit, prange

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "experiments"))
import common  # noqa: E402
import run  # noqa: E402

RESULTS = PACKAGE / "results"
ADDED = RESULTS / "added"
ARCHIVE = "excluded_mass_backgrounds.npz"
SUMMARY = "excluded_mass.json"
LABELS = ("100 km", "300 days")
DAY_US = 86_400_000_000


@njit(parallel=True)
def sums(time_us, place, s2, height, c, p, q, reach2, longest_us):
    """Float64 sums of all, distant, old, nearby and recent sources, respectively."""
    n = len(time_us)
    out = np.empty((n, 5))
    for k in prange(n):
        # Interlace the ends to balance the number of pairs across threads.
        j0 = np.int64(k) // 2
        i = j0 if k % 2 == 0 else n - 1 - j0
        total = distant = old = nearby = recent = 0.0
        for j in range(i):
            lag = time_us[i] - time_us[j]
            if lag <= 0:
                continue
            r2 = ((place[i, 0] - place[j, 0]) ** 2 + (place[i, 1] - place[j, 1]) ** 2
                  + (place[i, 2] - place[j, 2]) ** 2)
            value = height[j] * math.exp(-p * math.log(1 + lag / DAY_US / c)
                                        - (1 + q) * math.log(1 + r2 / s2[j]))
            total += value
            if r2 > reach2:
                distant += value
            else:
                nearby += value
            if lag > longest_us:
                old += value
            else:
                recent += value
        out[i, 0], out[i, 1], out[i, 2] = total, distant, old
        out[i, 3], out[i, 4] = nearby, recent
    return out


def probabilities(events, law, background):
    """Re-evaluate Eq. 2 in double precision, keeping the final E1 background."""
    k0, alpha, c, p, D, gamma, q = law
    s2 = (D * np.exp(gamma * events.m)) ** 2
    height = k0 * np.exp(alpha * events.m) * q / (np.pi * s2)
    time_us = np.rint(events.day * DAY_US).astype(np.int64)
    rates = sums(time_us, events.place, s2, height, c, p, q, float(common.chord2(100)), 300 * DAY_US)
    full = background + rates[:, 0]
    excluded, kept = rates[:, 1:3], rates[:, 3:5]
    if not np.isfinite(full).all() or np.any(full <= 0):
        raise ValueError("invalid full rates")
    for column in range(2):
        np.testing.assert_allclose(background + excluded[:, column] + kept[:, column], full, rtol=2e-11)
    # Direct sums avoid subtraction of almost equal rates, even for rare events
    # at which one of the limits removes nearly all the probability mass.
    return background / full, excluded / full[:, None], background[:, None] / (background[:, None] + kept)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def backgrounds():
    """Extract only mu_i, with run.kept checking the digest over all five arrays."""
    vectors = {}
    for name, floors in common.EXTERNAL.items():
        floor = common.main_of(floors)
        original = run.kept(name, floor, RESULTS)
        info = read(RESULTS / "limits" / f"{name}-{floor}" / "complete.json")
        events = common.load(name, floor)
        if common.digest(events.day, events.place, events.magnitude) != info["input_sha256"]:
            raise ValueError(f"{name}: the input differs from the complete fit")
        np.testing.assert_array_equal(original["law"], [info["law"][k] for k in run.NAMES])
        np.testing.assert_array_equal(original["background"] / original["rate"], original["share"])
        vectors[name] = original["background"]
    return vectors


def summarise(name, floor, background):
    events = common.load(name, floor)
    directory = RESULTS / "limits" / f"{name}-{floor}"
    info = read(directory / "complete.json")
    if (info["catalogue"] != name or info["smallest_magnitude"] != floor
            or info["events"] != len(events.m) or not run.sound(info)
            or info["background"] != common.chosen(name, RESULTS)):
        raise ValueError(f"{name}: wrong E1 reference")
    if (background.shape != events.m.shape or not np.isfinite(background).all()
            or np.any(background <= 0)):
        raise ValueError(f"{name}: invalid background")
    law = np.array([info["law"][k] for k in run.NAMES])
    share, excluded, renormalised = probabilities(events, law, background)
    # The archived E1 fit used mixed precision. Check that the new evaluation
    # reproduces its catalogue mean, without replacing any background rate.
    np.testing.assert_allclose(share.mean(), info["background_share"], rtol=0, atol=1e-5)
    limits = {}
    for col, label in enumerate(LABELS):
        values = 100 * excluded[:, col]
        if np.any((values < 0) | (values > 100)) or np.any(renormalised[:, col] < share):
            raise ValueError(f"{name}: invalid mass at {label}")
        limits[label] = {
            "mean_percent": float(values.mean()),
            "median_percent": float(np.median(values)),
            "p95_percent": float(np.quantile(values, 0.95)),
            "renormalized_background_change_percent": float(100 * (renormalised[:, col].mean() / share.mean() - 1)),
        }
    return {
        "smallest_magnitude": floor, "events": len(share), "background": info["background"],
        "E1_arrays_sha256": info["arrays_sha256"],
        "ordered_day_lat_lon_magnitude_sha256": common.digest(events.day, events.latitude, events.longitude, events.magnitude),
        "background_sha256": common.digest(background),
        "complete_background_share": float(share.mean()), "limits": limits,
    }


def verify(found, saved, path=""):
    """Require the same inputs and agreement up to floating-point roundoff."""
    if isinstance(found, dict) and found.keys() == saved.keys():
        for key, value in found.items():
            verify(value, saved[key], f"{path}/{key}")
    elif isinstance(found, float):
        if not math.isclose(found, saved, abs_tol=1e-9, rel_tol=1e-11):
            raise ValueError(f"{path}: {found} differs from {saved}")
    elif found != saved:
        raise ValueError(f"{path}: data or metadata differ")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="recompute and verify the archived summary")
    mode.add_argument("--out", type=Path, help="directory for a newly computed summary")
    parser.add_argument("--archive-backgrounds", action="store_true", help="extract the original E1 backgrounds into --out")
    args = parser.parse_args()
    if args.archive_backgrounds and not args.out:
        parser.error("--archive-backgrounds requires --out")
    if args.archive_backgrounds:
        vectors = backgrounds()
    else:
        with np.load(ADDED / ARCHIVE, allow_pickle=False) as data:
            vectors = dict(data)
    if set(vectors) != set(common.EXTERNAL):
        raise ValueError(f"{ARCHIVE}: expected one vector per external catalogue")
    rows = {}
    for name, floors in common.EXTERNAL.items():
        row = summarise(name, common.main_of(floors), vectors[name])
        rows[name] = row
        print(name, row["limits"], flush=True)
    result = {
        "mass": "Excluded parent rates / full rate at each observed target. Each limit is applied separately.",
        "summary": "Equal weights for all targets including zeros. Quantiles use linear interpolation.",
        "renormalization": "Relative change in mean background probability after dropping parents and renormalizing, without refitting.",
        "catalogues": rows,
    }
    if args.check:
        verify(result, read(ADDED / SUMMARY))
        print("Verified", SUMMARY)
    else:
        args.out.mkdir(parents=True, exist_ok=True)
        if args.archive_backgrounds:
            np.savez_compressed(args.out / ARCHIVE, **vectors)
        common.write_json(args.out / SUMMARY, result)


if __name__ == "__main__":
    main()
