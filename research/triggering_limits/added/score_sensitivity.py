"""Post-freeze score sensitivity, using the prepared catalogues and saved fits.

Run from the repository root with the article environment:

    python -B -X utf8 research/triggering_limits/added/score_sensitivity.py [--out DIRECTORY]

No fitting or simulation is performed. G is the original log-likelihood gain.
For a block of n events, let D be the sum of log intensity ratios and L_b,
C_b the integrated intensities of the limited and complete laws. With N, L, C
the totals for the entire later period, multiplying intensities by N/L and
N/C gives two retrospective summaries:

    G_b = D - (L_b - C_b)
    S_b = D - n log(L/C)
    F_b = S_b - N (L_b/L - C_b/C)

S describes the distribution of the event contributions. F includes the
rescaled interval integrals. Their totals agree because the integrated terms
sum to zero. The descriptive spread of the block sums can differ. Neither
scaled summary is a prospective forecast or a calibrated significance test.
"""
import argparse
import csv
import json
import sys
from collections import Counter
from math import fsum, log, sqrt
from pathlib import Path
from statistics import stdev

import numpy as np

PACKAGE = Path(__file__).resolve().parent.parent
RESULTS = PACKAGE / "results"
ADDED = RESULTS / "added"
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import decide                                                                 # noqa: E402
import ends                                                                   # noqa: E402
from model import NAMES                                                       # noqa: E402

PARTITIONS = (20, 10)
DIRECT = ("300 days", "1000 days", "100 km")
EXAMPLES = ("300 days", "100 km")
CONTROLS = ("control", "control_known", "control_more", "control_local", "control_patches", "updated_background")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def close(actual, expected, where):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-6, equal_nan=False, err_msg=where)


def assess(values, blocks):
    """For ten blocks join adjacent pairs of the original twenty, preserving their boundaries."""
    check(2 <= blocks <= len(values) and len(values) % blocks == 0, "Cannot group the supplied blocks")
    grouped = [fsum(group) for group in np.array_split(values, blocks)]
    total, spread = fsum(grouped), sqrt(blocks) * stdev(grouped)
    check(np.isfinite([total, spread]).all(), "Nonfinite score or spread")
    label = "reject" if total < -2 * spread else "prefer" if total > 2 * spread else "undecided"
    return total, spread, label


def integrate(fit, events, edges, first, limit):
    """As in run.score, integrate from the start of the catalogue and take differences."""
    check(fit["converged"] and not fit["at_the_edge_of_the_box"], "Invalid early fit")
    law = [fit["law"][key] for key in NAMES]
    rate = first * fit["background_share"] / edges[0]
    return np.diff([common.expected(law, events.m, np.maximum(t - events.day, 0), limit).sum()
                    + t * rate for t in edges])


def stored_blocks(score, where):
    G = np.asarray(score["gain_by_block"], float)
    S = np.asarray(score["gain_by_place_and_time_by_block"], float)
    check(G.shape == S.shape == (20,), f"{where}: expected 20 block contributions")
    close(assess(G, 20)[:2], [score["gain"], score["error"]], where)
    close(assess(S, 20)[:2], [score["gain_by_place_and_time"], score["error_of_the_gain_by_place_and_time"]], where)
    return G, S


def scaled_blocks(G, S, counts, L, C, Cb, direct=None):
    """Recover L_b = S_b + n log(L/C) - G_b + C_b. Prefer independent integration where available."""
    check(L > 0 and C > 0, "Expected totals must be positive")
    check(G.shape == S.shape == counts.shape == Cb.shape, "Different block partitions")
    N, correction = int(sum(counts)), counts * log(L / C)
    close(fsum(Cb), C, "Complete expected count")
    Lb = S + correction - G + Cb
    if direct is not None:
        close(Lb, direct, "Reconstruction against independent integration")
        Lb = direct
    close(fsum(Lb), L, "Limited expected count")
    check(np.all(Cb >= 0) and np.all(Lb >= 0), "Negative expected count in a block")
    # Start from G and replace both log rates and integrals. Compare with the expression from S.
    F = G - correction + (1 - N / L) * Lb - (1 - N / C) * Cb
    close(F, S - N * (Lb / L - Cb / C), "Scaled contributions")
    close(fsum(F), fsum(S), "Scaled totals")
    return F, Lb


def compare(name, row):
    """One catalogue, the selected fixed background, and every tested distance and lag."""
    floor = common.main_of(common.EXTERNAL[name])
    check(row["sound"] and row["smallest_magnitude"] == floor, f"{name}: invalid reference or threshold")
    saved = read(RESULTS / "later" / f"{name}-{floor}.json")
    events = common.load(name, floor)
    end = 0.7 * events.span
    first = len(common.until(events, end).m)
    parts = np.array_split(events.day[first:], 20)
    counts = np.array([len(part) for part in parts])
    edges = [end] + [(a[-1] + b[0]) / 2 for a, b in zip(parts, parts[1:])] + [events.span]
    check(first == saved["first_events"] and sum(counts) == saved["later_events"] == row["later_events"],
          f"{name}: different sample")
    limits = ends.ends(events.span)
    check(row["laws"].keys() == limits.keys(), f"{name}: incomplete limit grid")
    reference = saved["scores"]["complete; without a limit"]
    C = row["expected_without_an_end"]
    close(reference["later_expected"], C, name)
    Cb = integrate(reference["fit"], events, edges, first, common.NONE)
    rows, contributions = [], []
    for label, score in row["laws"].items():
        where = f"{name}, {label}"
        check(score["sound"], f"{where}: invalid fit")
        L = score["expected_later_events"]
        G, S = stored_blocks(score, where)
        direct = None
        if label in DIRECT:
            original = saved["scores"][label + ", matched; with its limit"]
            close([score["gain"], score["error"], L],
                  [original["gain"], original["gain_error"], original["later_expected"]], where)
            direct = integrate(original["fit"], events, edges, first, limits[label])
        if label in EXAMPLES:
            example = read(ADDED / "judge_limit" / f"{where}.json")["later"]
            check(example["sound"] and example["later_events"] == row["later_events"], f"{where}: invalid example")
            close(assess(G, 20)[:2], [example["gain"], example["error"]], where)
            close(assess(S, 20)[:2], [example["gain_scaled"], example["error_scaled"]], where)
        F, Lb = scaled_blocks(G, S, counts, L, C, Cb, direct)
        for i in range(20):
            contributions.append(dict(catalogue=name, limit=label, block=i + 1, events=counts[i],
                                      C_b=Cb[i], L_b=Lb[i], G_b=G[i], S_b=S[i], F_b=F[i]))
        for blocks in PARTITIONS:
            line = dict(catalogue=name, limit=label, blocks=blocks,
                        integral="direct" if direct is not None else "reconstructed")
            for key, values in zip("GSF", (G, S, F)):
                line[key], line["spread_" + key], line["decision_" + key] = assess(values, blocks)
            line["changed"] = int(line["decision_S"] != line["decision_F"])
            rows.append(line)
    return rows, contributions


def horizon(rows, key):
    """First tested lag at and above which no tested lag is rejected, or None."""
    days = sorted((int(r["limit"].split()[0]), r["decision_" + key]) for r in rows if r["limit"].endswith(" days"))
    last_rejected = max((t for t, decision in days if decision == "reject"), default=0)
    return next((t for t, _ in days if t > last_rejected), None)


def summarize(rows):
    changed = [r for r in rows if r["changed"]]
    transitions = Counter(f'{r["decision_S"]} to {r["decision_F"]}' for r in changed)
    by_name = {}
    for name in common.EXTERNAL:
        series = [r for r in rows if r["catalogue"] == name]
        day300 = next(r for r in series if r["limit"] == "300 days")
        by_name[name] = dict(cases=len(series), changed=sum(r["changed"] for r in series),
                             horizon_days={key: horizon(series, key) for key in "GSF"},
                             decision_300={key: day300["decision_" + key] for key in "GSF"})
    return dict(cases=len(rows), changed=len(changed), transitions=dict(transitions),
                changed_days=sum(r["limit"].endswith(" days") for r in changed),
                changed_km=sum(r["limit"].endswith(" km") for r in changed),
                max_abs_F_minus_S=max(abs(r["F"] - r["S"]) for r in rows),
                rejections_300={key: sum(r["decision_300"][key] == "reject" for r in by_name.values()) for key in "GSF"},
                catalogues=by_name)


def control_scores(body):
    """Yield stored control variants separately, even when the same draw is used more than once."""
    if "expected" in body:  # updated_background: both the fixed and the updating background
        check(body["sound"], "Invalid background comparison")
        for kind, expected in body["expected"].items():
            for label, law in body["laws"].items():
                if label != "complete":
                    yield kind, label, law[kind], body["later_events"], expected[label], expected["complete"]
    else:
        tests = body["tests"] if "tests" in body else {"test": body.get("test", body)}
        for kind, test in tests.items():
            for label, law in test["laws"].items():
                check(test["sound"] and law["sound"], "Invalid synthetic comparison")
                yield kind, label, law, test["later_events"], law["expected_later_events"], test["expected_without_an_end"]


def check_controls(rows):
    """Check S = G + L - C - N log(L/C) from totals. G_b and S_b alone give only L_b - C_b.

    Synthetic and updating-background scores lack absolute block integrals or
    the inputs to reproduce them. Only the observed fixed-background arm of
    updated_background has a match in the main grid. Do not impute F spreads.
    """
    observed = {(r["catalogue"], r["limit"]): r for r in rows if r["blocks"] == 20}
    checks = {}
    for folder in CONTROLS:
        files = sorted((ADDED / folder).glob("*.json"))
        check(files, f"Missing control files in {folder}")
        errors, paired, matched = [], 0, 0
        for path in files:
            body = read(path)
            for kind, label, score, N, L, C in control_scores(body):
                total = score["gain"] + (L - C) - N * log(L / C)
                delta = abs(total - score["gain_by_place_and_time"])
                check(delta < 1e-6, f"{path.name}, {label}, {kind}: inconsistent scaled total")
                errors.append(delta)
                if "gain_by_block" in score:
                    stored_blocks(score, path.name)
                    paired += 1
                if folder == "updated_background" and "draw" not in body and kind == "kept":
                    row = observed[body["catalogue"], label.removesuffix(", matched")]
                    close([score["gain"], score["error"], total, score["error_of_the_gain_by_place_and_time"]],
                          [row["G"], row["spread_G"], row["S"], row["spread_S"]], path.name)
                    matched += 1
        checks[folder] = dict(files=len(files), score_records=len(errors), with_G_and_S_blocks=paired,
                              matched_to_fixed_grid=matched, max_abs_total_difference=max(errors))
    return checks


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=common.ARRAYS / "added" / "score_sensitivity")
    args = parser.parse_args()
    sources = {key: value for key, value in common.sealed()["sha256"].items() if key.startswith(("python/", "experiments/"))}
    rules = decide.rules(RESULTS, common.EXTERNAL, sources)
    check(rules == read(RESULTS / "decisions.json"), "Original protocol decisions did not reproduce")
    source = read(ADDED / "later_ends.json")["catalogues"]
    check(source.keys() == common.EXTERNAL.keys(), "Incomplete catalogue set")
    rows, contributions = [], []
    for name in common.EXTERNAL:
        scores, series = compare(name, source[name])
        rows.extend(scores)
        contributions.extend(series)
    partitions = {str(k): summarize([r for r in rows if r["blocks"] == k]) for k in PARTITIONS}
    original = [r for r in rows if r["blocks"] == 20]
    direct = sum(r["integral"] == "direct" for r in original)
    examples = sum(r["limit"] in EXAMPLES for r in original)
    check((len(original), direct, examples) == (116, 15, 10), "Incomplete comparison set")
    controls = check_controls(rows)
    summary = dict(protocol_rules=len(rules), supported=sum(v["supported"] for v in rules.values()),
                   direct_checks=direct, example_checks=examples, partitions=partitions, controls=controls,
                   control_scope="Totals checked across records, including repeated draws and variants. "
                                 "F spreads available only for observed fixed-background matches in the grid.")
    args.out.mkdir(parents=True, exist_ok=True)
    write_table(args.out / "comparisons.csv", rows)
    write_table(args.out / "changes.csv", [r for r in rows if r["changed"]])
    write_table(args.out / "blocks.csv", contributions)
    common.write_json(args.out / "summary.json", summary)
    for k, result in partitions.items():
        print(k, "blocks,", result["changed"], "changes in", result["cases"], "cases,", result["rejections_300"], "reject 300 days")
    print(direct, "direct checks,", examples, "example checks,", sum(c["score_records"] for c in controls.values()), "control scores")


if __name__ == "__main__":
    main()
