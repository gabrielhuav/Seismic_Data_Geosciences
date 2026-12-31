"""CPU checks for the archived sensitivity calculations, without optimisation.

zone_sensitivity.py calls check_rates for both the selected and fixed smoothings.
The short check uses the archived log ratios. The deep check evaluates the
fitted laws again, including their background probabilities, on CPU.

    python -B research/triggering_limits/added/rate_validation.py --supplements

This separate check reads regional_events.json and geonet_sensitivity.json.
Use --regional FILE and/or --geonet FILE to compare new GPU runs with them.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

import regional_events as regional
import common
import run
from numba import njit, prange


LIMIT = "300 days, matched"
RESULTS = common.PACKAGE / "results" / "added"


def rate_digest(row):
    """Bind the two fits and smoothing to the ordered event vector before tabulation.

    This guards against accidental changes. The deep check also tests a vector
    whose checksum has been regenerated after a change.
    """
    fits = [{key: row[name][key] for key in ("law", "background_share")} for name in ("complete", "limited")]
    header = json.dumps([row["smoothing"], *fits], sort_keys=True, allow_nan=False).encode("ascii")
    digest = hashlib.sha256(header)
    digest.update(np.asarray(row["log_ratio_by_event"], dtype="<f8").tobytes())
    return digest.hexdigest()


def _law(fit):
    return np.array([fit["law"][key] for key in run.NAMES], dtype=float)


def check_mass(training, fit, limit):
    """Check the integral and the first-order condition for log(k0).

    At an interior optimum, the integrated number of direct offspring equals
    the sum of 1 - background probability, up to the fitted gradient per event.
    """
    n = len(training.m)
    cover = limit if limit.match else common.NONE
    expected = common.expected(_law(fit), training.m, training.span - training.day, cover).sum()
    if not np.isclose(expected, fit["expected"], atol=1e-8, rtol=1e-11):
        raise ValueError("Training integral differs from the archived fit")
    share = fit["background_share"]
    if not (0 <= share <= 1 and abs(share + expected / n - 1) < 2e-5):
        raise ValueError("Background share inconsistent with the fitted productivity")


def check_rates(events, row, deep):
    training = common.until(events, 0.7 * events.span)
    delta = np.asarray(row["log_ratio_by_event"], dtype=float)
    if delta.shape != (len(events.day) - len(training.day),) or not np.isfinite(delta).all():
        raise ValueError("Invalid number or value of later log ratios")
    if row["rate_sha256"] != rate_digest(row):
        raise ValueError("Changed log ratios, fitted laws, background shares or smoothing")
    check_mass(training, row["complete"], common.NONE)
    check_mass(training, row["limited"], common.limits(training)[LIMIT])
    if deep:
        check_fixed_point(events, common.smoothed(training, row["smoothing"]), row)


@njit(inline="always")
def _chord2(place, i, j):
    return ((place[i, 0] - place[j, 0]) ** 2 + (place[i, 1] - place[j, 1]) ** 2
            + (place[i, 2] - place[j, 2]) ** 2)


@njit(parallel=True, cache=True)
def _triggered(day, place, s2, height, c, p, q, longest):
    """Sum over every eligible earlier source, in double precision on the CPU."""
    n = len(day)
    rate = np.empty(n)
    for k in prange(n):
        # Alternate late and early targets to balance the number of sources.
        half = np.int64(k // 2)
        i = half if k % 2 == 0 else n - 1 - half
        total = 0.0
        for j in range(i - 1, -1, -1):
            lag = day[i] - day[j]
            if lag > longest:
                break
            if lag > 0:
                total += np.exp2(height[j] - p * np.log2(lag + c)
                                 - (1 + q) * np.log2(_chord2(place, i, j) + s2[j]))
        rate[i] = total
    return rate


def triggered(events, fit, longest):
    k0, alpha, c, p, D, gamma, q = _law(fit)
    s2 = (D * np.exp(gamma * events.m)) ** 2
    height = np.log2(k0 * c ** p * q / np.pi) + alpha * events.m / np.log(2) + q * np.log2(s2)
    return _triggered(events.day, events.place, s2, height, c, p, q, longest)


@njit(parallel=True, cache=True)
def _counts(place, cutoff2):
    """Size a sparse Gaussian matrix without a dense pairwise allocation."""
    counts = np.zeros(len(place) + 1, dtype=np.int64)
    for i in prange(len(place)):
        n = 0
        for j in range(len(cutoff2)):
            if j != i and _chord2(place, i, j) <= cutoff2[j]:
                n += 1
        counts[i + 1] = n
    return counts.cumsum()


@njit(parallel=True, cache=True)
def _gaussians(place, cutoff2, scale, starts):
    source = np.empty(starts[-1], np.int32)
    density = np.empty(starts[-1])
    for i in prange(len(place)):
        pos = starts[i]
        for j in range(len(scale)):
            r2 = _chord2(place, i, j)
            if j != i and r2 <= cutoff2[j]:
                source[pos] = j
                density[pos] = scale[j] / math.pi * math.exp(-r2 * scale[j])
                pos += 1
    return source, density


def gaussian_matrix(events, training):
    """Use only training sources. Omit self terms and tails beyond ten widths.

    Each discarded Gaussian value is below exp(-50) times its peak. This
    truncation is confined to the CPU check. Triggering has no spatial cut.
    """
    cutoff2 = (10 * training.width) ** 2
    starts = _counts(events.place, cutoff2)
    return starts, *_gaussians(events.place, cutoff2, 0.5 / training.width ** 2, starts)


@njit(parallel=True, cache=True)
def _smooth(starts, source, density, weights, begin, end):
    out = np.empty(end - begin)
    for i in prange(begin, end):
        value = 0.0
        for j in range(starts[i], starts[i + 1]):
            value += density[j] * weights[source[j]]
        out[i - begin] = value
    return out


def fixed_rates(events, training, matrix, fit, longest):
    """Iterate the training background at fixed law, then score every later event."""
    n = len(training.m)
    offspring = triggered(events, fit, longest)
    weight = np.full(n, 0.5)
    for _ in range(1500):
        background = np.maximum(_smooth(*matrix, weight, 0, n), 1e-30) / training.span
        update = background / (background + offspring[:n])
        change = np.mean(np.abs(update - weight))
        weight = update
        if change < 1e-9:
            break
    else:
        raise ValueError("Training background did not converge at the archived law")
    np.testing.assert_allclose(weight.mean(), fit["background_share"], rtol=0, atol=2e-5,
                               equal_nan=False, err_msg="CPU fixed point differs from archived background share")
    rate = offspring[n:] + _smooth(*matrix, weight, n, len(events.m)) / training.span
    if not np.all(np.isfinite(rate) & (rate > 0)):
        raise ValueError("Invalid later rate at the CPU fixed point")
    return np.log(rate)


def check_fixed_point(events, training, row):
    """Compare both partitions with the same recomputed vector of log ratios."""
    run.say("CPU rate check", len(events.m), "events", row["smoothing"])
    matrix = gaussian_matrix(events, training)
    ref = fixed_rates(events, training, matrix, row["complete"], np.inf)
    delta = fixed_rates(events, training, matrix, row["limited"], 300.0) - ref
    np.testing.assert_allclose(delta, row["log_ratio_by_event"], rtol=0, atol=0.1, equal_nan=False,
                               err_msg="CPU log ratios differ at later events")
    for result in (row, row["equal_duration"]):
        blocks = result["blocks"]
        sums = [group.sum() for group in np.split(delta, np.cumsum(blocks["n"])[:-1])]
        np.testing.assert_allclose(sums, blocks["D"], rtol=0, atol=0.1, equal_nan=False,
                                   err_msg="CPU block log ratios differ")


def check_fits(events, row):
    """Full-period fits and the diagnostics common to Tables S73 and S76."""
    fits, later = row["fits"], row["later"]
    if (set(fits) != {"complete", *regional.FITS} or set(later["limits"]) != set(regional.SCORED)
            or row["events"] != len(events.m) or not later["sound"]):
        raise ValueError("Unexpected population, fits or scoring limits")
    limits = common.limits(events)
    for label, fit in fits.items():
        if not run.sound(fit):
            raise ValueError(f"Unusable full-period fit for {label}")
        check_mass(events, fit, common.NONE if label == "complete" else limits[label])
        if label != "complete":
            change = 100 * (fit["background_share"] / fits["complete"]["background_share"] - 1)
            np.testing.assert_allclose(change, fit["change_percent"], rtol=0, atol=1e-8)
    for label, entry in later["limits"].items():
        if not entry["sound"]:
            raise ValueError(f"Unusable early fit for {label}")
        for key in "GSF":
            total, spread = entry[key]["total"], entry[key]["dispersion"]
            if not (math.isfinite(total) and math.isfinite(spread) and spread >= 0):
                raise ValueError("Invalid score or dispersion")
            position = "below" if total < -2 * spread else "above" if total > 2 * spread else "within"
            if position != entry[key]["position"]:
                raise ValueError(f"Wrong band position for {label} {key}")
        np.testing.assert_allclose(entry["S"]["total"], entry["F"]["total"], rtol=0, atol=1e-8)


def check_regional(data, zones):
    """S73 stores score summaries. Only the 300-day rows also appear in the zone archive."""
    import zone_sensitivity as zone

    if data["catalogue"] != regional.NAME or data["smallest_magnitude"] != regional.FLOOR:
        raise ValueError("Unexpected HS2011 catalogue or threshold")
    columns, mask = zone.inputs(regional.NAME)
    for label, removed, match in (("every event", np.zeros_like(mask), zones["catalogues"][regional.NAME]),
                                  ("without regional events", mask, zones["regional_control"])):
        events, _, _, info = zone.select(regional.NAME, columns, removed)
        row = data[label]
        if (row["smoothing"] != match["smoothing"] or match["events_sha256"] != info["events_sha256"]
                or row["later"]["later_events"] != info["later_events"]):
            raise ValueError(f"HS2011 selection differs for {label}")
        check_fits(events, row)
        for key in "GSF":
            score = row["later"]["limits"][LIMIT][key]
            quantities = ("total", "dispersion")
            np.testing.assert_allclose([score[k] for k in quantities], [match[key][k] for k in quantities],
                                       rtol=0, atol=0.1, equal_nan=False, err_msg=f"{label} {key}")
            if score["position"] != match[key]["position"]:
                raise ValueError(f"Different 300-day positions for {label} {key}")


def check_geonet(data):
    """S76 stores the early laws and block rate terms. Rebuild integrals and all scores."""
    import geonet_sensitivity as geo
    import zone_sensitivity as zone

    if (data["catalogue"] != geo.NAME or data["smallest_magnitude"] != geo.FLOOR
            or data["depth_limit_km"] != common.SHALLOW[geo.NAME]):
        raise ValueError("Unexpected GeoNet catalogue or thresholds")
    for name, events, counts in geo.populations():
        row = data[name]
        zone.compare({k: row[k] for k in counts}, counts, name)
        if name == geo.BASE:
            geo.check_main(row)
        eligible = [k for k, spec in common.SMOOTHINGS.items() if spec and run.sound(row["selection"][k])]
        if row["smoothing"] != max(eligible, key=lambda k: row["selection"][k]["later_log_likelihood"]):
            raise ValueError(f"Wrong GeoNet smoothing for {name}")
        check_fits(events, row)
        later = row["later"]
        edges, n = zone.partition(events, False)
        training = common.until(events, edges[0])
        if (later["events_by_block"] != n.tolist() or later["later_events"] != n.sum()
                or later["first_events"] != len(training.m)):
            raise ValueError(f"Wrong GeoNet event counts for {name}")
        zone.compare(later["edges_days"], edges.tolist(), name)
        check_mass(training, later["complete"], common.NONE)
        C = zone.integral(events, edges, later["complete"], common.NONE)
        zone.compare(later["complete_by_block"], C.tolist(), name)
        zone.compare(later["integral_of_the_complete_law"], float(C.sum()), name)
        limits = common.limits(events)
        for label, entry in later["limits"].items():
            check_mass(training, entry["fit"], limits[label])
            L = zone.integral(events, edges, entry["fit"], limits[label])
            zone.compare(entry["limited_by_block"], L.tolist(), label)
            D = np.asarray(entry["log_ratio_by_block"])
            if D.shape != (20,) or not np.isfinite(D).all():
                raise ValueError("Invalid GeoNet log-ratio blocks")
            G = D - (L - C)
            S = D - n * np.log(L.sum() / C.sum())
            F = S - n.sum() * (L / L.sum() - C / C.sum())
            for key, values in zip("GSF", (G, S, F)):
                expected = {**regional.assessed(values), "blocks": values.tolist()}
                zone.compare(entry[key], expected, f"{name} {label} {key}")


def compare_replay(new, saved, path=""):
    """Compare a GPU rerun. Preserve the 2-second event matching criterion."""
    if isinstance(saved, dict):
        if not isinstance(new, dict) or set(saved) != set(new):
            raise ValueError(f"Different fields at {path}")
        for key, value in saved.items():
            if not path and key in ("utc", "local_date"):
                continue
            if key == "seconds" and "law" in saved:
                continue
            compare_replay(new[key], value, f"{path}/{key}")
    elif new != saved:
        raise ValueError(f"Regenerated value differs at {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--supplements", action="store_true", help="Check the archived S73 and S76 calculations on CPU")
    parser.add_argument("--regional", type=Path, help="Compare a fresh regional_events.py result with its archive")
    parser.add_argument("--geonet", type=Path, help="Compare a fresh geonet_sensitivity.py result with its archive")
    args = parser.parse_args()
    if not (args.supplements or args.regional or args.geonet):
        parser.error("Choose --supplements, --regional FILE or --geonet FILE")

    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))

    if args.supplements:
        check_regional(read(RESULTS / "regional_events.json"), read(RESULTS / "zone_sensitivity.json"))
        check_geonet(read(RESULTS / "geonet_sensitivity.json"))
        print("S73 and S76: checked selections, fit diagnostics, background changes and band positions. "
              "Compared 300-day S73 scores with the zone archive and rebuilt S76 scores from archived log ratios "
              "and recomputed integrals. No new rates or optimisation.")
    for path, archive in ((args.regional, "regional_events.json"), (args.geonet, "geonet_sensitivity.json")):
        if path:
            compare_replay(read(path), read(RESULTS / archive))
            print(f"{archive} matches the supplied file apart from dates and fit times.")


if __name__ == "__main__":
    main()
