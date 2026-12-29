"""Read the added score audit. A changed label must be supported by the unrounded blocks."""
import csv
import json
import math

# The archived files keep the words of the protocol; the article gives the position against the descriptive band, without a decision.
POSITIONS = {"reject": "below the band", "undecided": "within the band", "prefer": "above the band"}


def load(folder):
    """Index the two partitions by block count, catalogue and limit."""
    path = folder / "score_sensitivity"
    summary = json.loads((path / "summary.json").read_text(encoding="utf-8"))
    saved = json.loads((folder / "later_ends.json").read_text(encoding="utf-8"))["catalogues"]
    cases = {}
    with (path / "comparisons.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            blocks, name, limit = row["blocks"], row["catalogue"], row["limit"]
            key = blocks, name, limit
            if key in cases:
                raise ValueError(f"repeated score: {key}")
            case = saved[name]["laws"][limit]
            if not (case["sound"] and saved[name]["sound"]):
                raise ValueError(f"invalid grid fit: {key}")
            for letter in "GSF":
                gain, spread = float(row[letter]), float(row["spread_" + letter])
                if not (math.isfinite(gain) and math.isfinite(spread) and spread >= 0):
                    raise ValueError(f"invalid gain or dispersion: {key}")
                label = "prefer" if gain > 2 * spread else "reject" if gain < -2 * spread else "undecided"
                if label != row["decision_" + letter]:
                    raise ValueError(f"inconsistent decision for {letter}: {key}")
                target = case["gain" if letter == "G" else "gain_by_place_and_time"]
                if not math.isclose(gain, target, abs_tol=1e-7):
                    raise ValueError(f"gain differs from stored fit: {key}")
            if blocks == "20":
                for letter, field in (("G", "error"), ("S", "error_of_the_gain_by_place_and_time")):
                    if not math.isclose(float(row["spread_" + letter]), case[field], abs_tol=1e-7):
                        raise ValueError(f"dispersion differs from stored fit: {key}")
            if int(row["changed"]) != (row["decision_S"] != row["decision_F"]):
                raise ValueError(f"inconsistent change: {key}")
            cases[key] = row
    expected = {(b, n, limit) for b in ("20", "10") for n in saved for limit in saved[n]["laws"]}
    if set(cases) != expected:
        raise ValueError("score grid does not match the two partitions of later_ends.json")
    for b in ("20", "10"):
        part = summary["partitions"][b]
        rows = [r for (k, _, _), r in cases.items() if k == b]
        if part["cases"] != len(rows) or part["changed"] != sum(int(r["changed"]) for r in rows):
            raise ValueError(f"incorrect partition counts: {b}")
        for n in saved:
            days = sorted(int(r["limit"].split()[0]) for r in rows if r["catalogue"] == n and r["limit"].endswith(" days"))
            for letter in "GSF":
                first = next((lag for lag in days if all(cases[b, n, f"{t} days"]["decision_" + letter] != "reject"
                                                         for t in days if t >= lag)), None)
                if part["catalogues"][n]["horizon_days"][letter] != first:
                    raise ValueError(f"incorrect grid horizon: {b}, {n}, {letter}")
    return summary, cases
