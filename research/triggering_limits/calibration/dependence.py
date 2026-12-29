"""What the band of two spreads owes to its 20 blocks, and what each law pays for its expected number of events. No fits here.

    python dependence.py [--out DIRECTORY]

Written on 28 December 2026, with every archived result known: exploratory, outside PLAN.md. It reads results/added/score_sensitivity/blocks.csv
(the 116 comparisons of the observed catalogues) and the archived synthetic catalogues that keep the gains G and S of each block.

number_cost: X - N - N log(X / N) for a law that expects X events when N occur, the log-likelihood that the law loses with respect to itself scaled to N.
The total gains obey  G = S + number_cost(complete) - number_cost(limited).
ar1_factor: sqrt((1 + r) / (1 - r)), by which the spread would grow if the blocks were a first-order autoregression with the lag-1 autocorrelation r (only for r > 0).
With 20 blocks r is itself uncertain and biased low, so that this is a sensitivity check and not a corrected error."""
import argparse
import csv
import json
import pathlib
from collections import Counter, defaultdict
from math import log, sqrt

import scores

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
ADDED = PACKAGE / "results" / "added"
ARCHIVES = {"control_more": "smooth and constant", "control_local": "smooth and changing", "control_patches": "narrow"}


def number_cost(expected, happened):
    return expected - happened - happened * log(expected / happened)


def assessed(values):
    out = {str(b): dict(zip(("total", "spread", "place"), scores.place(values, b))) for b in scores.PARTITIONS}
    r1, r2 = scores.autocorrelation(values, 1), scores.autocorrelation(values, 2)
    total, s, _ = scores.place(values, 20)
    factor = sqrt((1 + r1) / (1 - r1)) if r1 > 0 else 1.0
    out["autocorrelation"] = [r1, r2]
    out["ar1"] = {"factor": factor, "spread": s * factor, "place": scores.BELOW if total < -2 * s * factor else scores.ABOVE if total > 2 * s * factor else scores.WITHIN}
    return out


def observed():
    rows = defaultdict(list)
    with open(ADDED / "score_sensitivity" / "blocks.csv", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            rows[row["catalogue"], row["limit"]].append(row)
    out = {}
    for (name, limit), part in rows.items():
        part.sort(key=lambda row: int(row["block"]))
        assert [int(row["block"]) for row in part] == list(range(1, 21))
        N, C, L = (sum(float(row[key]) for row in part) for key in ("events", "C_b", "L_b"))
        series = {key: [float(row[key + "_b"]) for row in part] for key in "GSF"}
        cost = {"complete": number_cost(C, N), "limited": number_cost(L, N)}
        assert abs(sum(series["G"]) - sum(series["S"]) - cost["complete"] + cost["limited"]) < 1e-6
        out.setdefault(name, {})[limit] = {"events": N, "expected_complete": C, "expected_limited": L, "number_cost": cost, **{key: assessed(v) for key, v in series.items()}}
    return out


def counts(table):
    """How the 116 classifications move with the partition: none of these is corrected for the number of comparisons."""
    out = {}
    for key in "GSF":
        for how in ("20", "10", "5", "ar1"):
            out[f"{key}, {how}"] = {"all": Counter(row[key][how]["place"] for rows in table.values() for row in rows.values()),
                                    "300 days": sorted(name for name, rows in table.items() if rows["300 days"][key][how]["place"] == scores.BELOW)}
        out[f"{key}, same place with 20, 10 and 5"] = sum(len({row[key][b]["place"] for b in ("20", "10", "5")}) == 1 for rows in table.values() for row in rows.values())
    out["comparisons"] = sum(map(len, table.values()))
    return out


def archived():
    """The same partitions on the archived synthetic catalogues whose law ends at 300 days (G and S only: no integral by block was kept)."""
    out = {}
    for folder, words in ARCHIVES.items():
        for path in sorted((ADDED / folder).glob("*.json")):
            body = json.loads(path.read_text(encoding="utf-8"))
            tests = body["tests"] if "tests" in body else {"test": body.get("test", body)}
            for kind, test in tests.items():
                for limit, law in test["laws"].items():
                    if "gain_by_block" not in law or not limit.startswith("300 days"):
                        continue
                    source = path.stem.rsplit(", ", 1)[0]
                    row = out.setdefault(f"{words}; {source}; {kind}; {limit}", {"catalogues": 0, "totals": [], **{f"{key}, {how}": 0 for key in "GS" for how in ("20", "10", "5", "ar1")}, "autocorrelation": []})
                    row["catalogues"] += 1
                    row["totals"].append(law["gain"])
                    for key, field in (("G", "gain_by_block"), ("S", "gain_by_place_and_time_by_block")):
                        seen = assessed(law[field])
                        for how in ("20", "10", "5", "ar1"):
                            row[f"{key}, {how}"] += seen[how]["place"] == scores.BELOW
                        if key == "G":
                            row["autocorrelation"].append(seen["autocorrelation"][0])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parent / "results")
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    table = observed()
    body = {"observed": table, "counts": counts(table), "archived": archived()}
    (out / "dependence.json").write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
