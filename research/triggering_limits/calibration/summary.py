"""Tables of the plan from the files of two_laws.py. No fits.   python summary.py --draws DIR --out FILE.json [--development]"""
import argparse
import csv
import json
import pathlib
import time

import numpy as np

import scores

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
LAWS = ("ends at 300 days", "has no end")
PRIMARY, FIRST = "300 days, matched", 20
CELLS = 10                                                                      # primary cells: the simultaneous intervals share 5 % among them
NAMES = ("scsn-hs2011", "scsn-gc2025", "scedc-qtm", "comcat-global", "geonet-nz")


def observed(name, label):
    with open(PACKAGE / "results" / "added" / "score_sensitivity" / "blocks.csv", encoding="utf-8", newline="") as file:
        rows = [row for row in csv.DictReader(file) if row["catalogue"] == name and row["limit"] == label.removesuffix(", matched")]
    return {key: [float(row[key + "_b"]) for row in sorted(rows, key=lambda row: int(row["block"]))] for key in "GSF"} if rows else None


def usable(body, label):
    return "failed" not in body and body["later"]["sound"] and label in body["later"]["laws"] and body["later"]["laws"][label]["sound"]


def series(body, label):
    later, law = body["later"], body["later"]["laws"][label]
    return scores.series(law["log_ratio_by_block"], later["events_by_block"], law["expected_limited_by_block"], later["expected_complete_by_block"])


def described(values):
    values = np.asarray(values, float)
    return {"mean": float(values.mean()), "sd": float(values.std(ddof=1)) if len(values) > 1 else None, "least": float(values.min()), "median": float(np.median(values)), "most": float(values.max()),
            "standard_error": float(values.std(ddof=1) / np.sqrt(len(values))) if len(values) > 1 else None}


def cell(bodies, label):
    good = [body for body in bodies if usable(body, label)]
    out = {"requested": len(bodies), "failed": sum("failed" in body for body in bodies), "not_sound": len(bodies) - len(good) - sum("failed" in body for body in bodies), "valid": len(good), "scores": {}}
    if not good:
        return out
    all_ = [series(body, label) for body in good]
    for key in "GSF":
        row = out["scores"][key] = {"totals": [float(s[key].sum()) for s in all_], "partitions": {}, "autocorrelation_lag_1": described([scores.autocorrelation(s[key]) for s in all_])}
        for blocks in scores.PARTITIONS:
            placed = [scores.place(s[key], blocks) for s in all_]
            part = row["partitions"][str(blocks)] = {"mean_spread": float(np.mean([p[1] for p in placed]))}
            for where in (scores.BELOW, scores.WITHIN, scores.ABOVE):
                k = sum(p[2] == where for p in placed)
                part[where] = {"count": k, "interval_95": scores.exact(k, len(good)), "interval_simultaneous": scores.exact(k, len(good), 1 - 0.05 / CELLS),
                               "with_failures_out": k / len(good), "range_if_failures_counted": [k / len(bodies), (k + len(bodies) - len(good)) / len(bodies)]}
            if len(good) > 1:
                part["sd_between_catalogues_over_mean_spread"] = float(np.std(row["totals"], ddof=1) / part["mean_spread"])
    out["later_events_expected_over_observed"] = described([sum(b["later"]["expected_complete_by_block"]) / b["later"]["later_events"] for b in good])
    return out


def bias(bodies):
    """Shares against the known truth: with the smoothing chosen in each catalogue and with that of the source."""
    good, out = [body for body in bodies if "failed" not in body], {}
    for which in ("chosen", "right"):
        rows = [body["fits"].get(which, body["fits"]["chosen"]) for body in good]
        rows = [row for row in rows if row["complete"]["sound"] and row[PRIMARY]["sound"]]
        if rows:
            out[which] = {"catalogues": len(rows), "error_of_the_complete_fit_percent": described([row["complete"]["error_percent"] for row in rows]),
                          "error_of_the_limited_fit_percent": described([row[PRIMARY]["error_percent"] for row in rows]),
                          "change_by_the_limit_percent": described([row[PRIMARY]["change_percent"] for row in rows]),
                          "right_origin_complete": described([row["complete"]["right_origin"] for row in rows]), "right_origin_limited": described([row[PRIMARY]["right_origin"] for row in rows])}
    out["smoothing_of_the_source_chosen"] = sum(body["chosen"] == body["right"] for body in good)
    out["chosen"] = [body["chosen"] for body in good]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--development", action="store_true")
    options = parser.parse_args()
    result = {}
    for name in ("nrcan-full",) if options.development else NAMES:
        kept = {}
        for law in LAWS:
            files = sorted(options.draws.glob(f"{name}, {law}, *.json"), key=lambda path: int(path.stem.split(", ")[-1]))
            kept[law] = [json.loads(path.read_text(encoding="utf-8")) for path in files]
            if [body["draw"] for body in kept[law]] != list(range(1, len(files) + 1)):
                raise SystemExit(f"{name}, {law}: draws are missing")
        row = result[name] = {"laws": {law: {"first_stage": cell(bodies[:FIRST], PRIMARY), "bias": bias(bodies),
                                             "tests": {label: cell(bodies, label) for label in (PRIMARY, "1000 days, matched", "100 km, matched")}} for law, bodies in kept.items()}}
        seen = observed(name, PRIMARY)
        for key in "GSF":
            low, high = (np.array(row["laws"][law]["tests"][PRIMARY]["scores"][key]["totals"]) for law in LAWS)
            rng = np.random.default_rng([2026, 12, 28, 77])
            again = [scores.separation(rng.choice(low, len(low)), rng.choice(high, len(high))) for _ in range(4000)]
            # a value above one half: the score is higher, as it should, when the law ends
            compared = row.setdefault("comparison", {})[key] = {"separation": scores.separation(high, low), "interval_95": np.quantile([1 - x for x in again], (0.025, 0.975)).tolist()}
            if seen:
                total = float(np.sum(seen[key]))
                compared["observed"] = total
                compared["simulated_at_or_below_observed"] = {law: [int((v <= total).sum()), len(v)] for law, v in zip(LAWS, (low, high))}
        if seen:
            row["observed"] = {key: {"autocorrelation_lag_1": scores.autocorrelation(v), "partitions": {str(b): scores.place(v, b) for b in scores.PARTITIONS}} for key, v in seen.items()}
    options.out.parent.mkdir(parents=True, exist_ok=True)
    options.out.write_text(json.dumps({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "catalogues": result}, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
