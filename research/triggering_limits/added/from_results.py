"""Added after the freeze (section 9 of the protocol): four calculations on the results that exist already; nothing is fitted.

    python from_results.py --out ../results/added

like_for_like       How much the background share rises when the law ends at 300 days and 100 km, in the observed catalogue and in the synthetic ones made from
                    it, always with the same background. The observed values come from the four fits from which the synthetic catalogues were drawn.
choice              The background that later events choose in every synthetic catalogue, where the right one is known (experiment E5).
shared_events       How many events of scsn-hs2011 are also in scsn-gc2025: at most 2 s and 10 km apart.
reach               How near a small old event has to be for its rate to exceed the background rate, for the median age and magnitude of worst_events.json."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402

RESULTS = PACKAGE / "results"
RIGHT = {"fine": "5 neighbours, at least 1 km", "smooth": "20 neighbours"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def synthetic(name, floor, background, law):
    return [read(path) for path in sorted((RESULTS / "synthetic").glob(f"{name}-{floor}, {background} background, law {law}, *.json"))]


def like_for_like():
    body = {}
    for name, floors in common.EXTERNAL.items():
        for background, smoothing in RIGHT.items():
            endless, ends = (synthetic(name, floors[0], background, law) for law in ("without end", "that ends"))
            assert len(endless) == len(ends) == 3 and all(run.sound(rows[0]["source"]) for rows in (endless, ends))
            of = lambda rows, key: [row["fits"][smoothing][common.ENDS][key] for row in rows]                                           # noqa: E731
            a, b = endless[0]["source"], ends[0]["source"]
            body[f"{name}, {background}"] = {
                "smallest_magnitude": floors[0], "observed_change_percent": 100 * (b["background_share"] / a["background_share"] - 1),
                "observed_log_likelihood_gain": b["log_likelihood"] - a["log_likelihood"],
                "synthetic_change_percent": {"law that ends": of(ends, "change_percent"), "law without end": of(endless, "change_percent")},
                "synthetic_log_likelihood_gain": {"law that ends": of(ends, "log_likelihood_gain"), "law without end": of(endless, "log_likelihood_gain")}}
    return body


def choices():
    body = {}
    for name, floors in common.EXTERNAL.items():
        for background, right in RIGHT.items():
            for law in ("without end", "that ends"):
                for number, row in enumerate(synthetic(name, floors[0], background, law), 1):
                    best, true = row["choice"][row["chosen"]], row["choice"][right]
                    body[f"{name}, {background} background, law {law}, {number}"] = {
                        "right": right, "chosen": row["chosen"], "log_likelihood_of_later_events_against_the_right_one": best["later_log_likelihood"] - true["later_log_likelihood"],
                        "background_share_against_the_right_one_percent": 100 * (best["background_share"] / true["background_share"] - 1)}
    assert len(body) == 60
    return body


def shared_events(floor=2.5, seconds=2.0, kilometres=10.0):
    a, b = (common.load(name, floor, repeated=True) for name in ("scsn-hs2011", "scsn-gc2025"))
    with np.load(common.PREPARED / "scsn-hs2011.npz") as one, np.load(common.PREPARED / "scsn-gc2025.npz") as two:
        start = [min(data["t_us"][np.nan_to_num(data["mag"], nan=-9.0) >= floor - 1e-9]) for data in (one, two)]
    day = a.day + (start[0] - start[1]) / 86_400e6                               # both catalogues in days from the first event of the second one
    found = np.zeros(len(day), bool)
    low, high = (np.searchsorted(b.day, day + sign * seconds / 86_400, side) for sign, side in ((-1, "left"), (1, "right")))
    for i in np.flatnonzero(high > low):
        found[i] = np.linalg.norm(b.place[low[i]:high[i]] - a.place[i], axis=1).min() <= kilometres
    return {"smallest_magnitude": floor, "seconds": seconds, "kilometres": kilometres, "events": len(day), "shared": int(found.sum()), "shared_percent": float(100 * found.mean())}


def reach():
    body, worst = {}, read(RESULTS / "added" / "worst_events.json")["catalogues"]
    for name, floors in common.EXTERNAL.items():
        floor, old = common.main_of(floors), worst[name]["older_origins_of_the_worst"]
        fit = run.kept(name, floor, RESULTS)
        k0, alpha, c, p, d, gamma, q = fit["law"]
        above, km = old["magnitude_median"] - floor, np.logspace(-3, 3, 60_001)
        s2 = (d * np.exp(gamma * above)) ** 2
        rate = k0 * np.exp(alpha * above) * (1 + old["lag_days_median"] / c) ** -p * q / (np.pi * s2) * (1 + km ** 2 / s2) ** -(1 + q)
        near = km[rate > np.median(fit["background"])]
        body[name] = {"km": float(near.max()) if len(near) else 0.0, "median_distance_of_the_origins_km": old["distance_km_median"]}
    return body


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    body = {"like_for_like": like_for_like(), "choice": choices(), "shared_events": shared_events(), "reach": reach()}
    common.write_json(options.out / "from_results.json", {**body, **common.stamp()})
    for key, row in body["like_for_like"].items():
        print(f"{key:24s} observed {row['observed_change_percent']:+6.1f} %  ends {np.round(row['synthetic_change_percent']['law that ends'], 1)}  without end "
              f"{np.round(row['synthetic_change_percent']['law without end'], 1)}  log-likelihood {row['observed_log_likelihood_gain']:+8.0f}  "
              f"ends {np.round(row['synthetic_log_likelihood_gain']['law that ends'])}  without {np.round(row['synthetic_log_likelihood_gain']['law without end'])}")
    for background, right in RIGHT.items():
        rows = [row for key, row in body["choice"].items() if f"{background} background" in key]
        far = [abs(row["background_share_against_the_right_one_percent"]) for row in rows]
        print(background, "right in", sum(row["chosen"] == right for row in rows), "of", len(rows), "; share apart: mean", round(np.mean(far), 2), "largest", round(max(far), 2))
    print(body["shared_events"], {name: (round(row["km"], 3), round(row["median_distance_of_the_origins_km"], 3)) for name, row in body["reach"].items()})


if __name__ == "__main__":
    main()
