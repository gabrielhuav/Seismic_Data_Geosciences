"""Write online_resource_5.md: every result of the triggering model, from the result files of research/triggering_limits.

    python model_tables.py --model <triggering_limits> --out ../online_resource_5.md [--development] [--draft]
"""
import argparse
import json
import pathlib
import re
import statistics
import sys

import numpy as np

import block_scores
import calibration_values
import zone_values
from model_values import SHORT, commas, interval, signed, together

NAMES = {"scsn-hs2011": "HS2011", "scsn-gc2025": "GC2025", "scedc-qtm": "QTM", "comcat-global": "ComCat", "geonet-nz": "GeoNet",
         "usgs-m35": "USGS", "ssn-m45": "SSN 4.5", "ssn-m35": "SSN 4.0", "nrcan-full": "NRCan"}
VERSIONS = {key: "same everywhere" if short == "even" else f"{short.split()[0]}{'rd' if short == '3' else 'th'} neighbour, {short.split()[2] if 'from' in short else 5} km"
            for key, short in SHORT.items()}
ORDER = ["25 km, matched", "50 km, matched", "100 km, matched", "100 km, whole", "200 km, matched", "400 km, matched", "30 days, matched", "100 days, matched",
         "300 days, matched", "300 days, whole", "1000 days, matched", "1000 days, whole", "3000 days, matched", "3000 days, whole", "300 days and 50 km, matched",
         "300 days and 100 km, matched", "500 days and 120 km, whole", "3650 days and 400 km, matched", "2.5 lengths, matched", "50 lengths, whole", "100 lengths, matched",
         "100 lengths, whole", "1000 lengths, whole", "34 to 200 km, twice, whole", "10 nearest, whole"]
MISSING = "–"
HEAD = """Resource: 5 Complete results of the limits in the triggering model

# How to read the tables

*Share* is the background share in per cent. *Change* is the relative change of the background share against the complete fit of the same catalogue, in per cent. A limit is *matched* if the integral of the law covers the region of the pairs that are kept, and *whole* if the integral covers everything. *Same*: events that keep their most probable origin (background or a given parent), in per cent. *Lost*: share of the expected direct aftershocks that lie beyond the limit, in per cent, according to the complete law. *Own*: the same according to the limited law. *Predicted*: change that Eq. 5 of the article gives. *Shapes*: change when only one factor on the background and one on the triggering are fitted again. *Restored* gives the percentage change from the complete background share to the residual $1-\\sum_j N_j(\\infty,\\infty)/n$ for the fitted parameters of the limited law, extended without refitting. This count balance can be negative if the expected offspring exceed the observed events. It is not a fitted probability. *Gain*: log-likelihood minus that of the complete fit; a dash where the fit does not maximize the likelihood of a law. *Pairs*: pairs kept, in per cent of all. Lengths are subsurface rupture lengths, log10 L = 0.59 M − 2.44. The protocol (Online Resource 3) defines every quantity. An asterisk marks a fit that did not converge or that touched the edge of the range allowed for a constant. The ranges are −12 to 9 for $\\ln k_0$ ($k_0$ per day), −2 to 6 for $\\alpha$, −14 to 4 for $\\ln c$ ($c$ in days), 0.3 to 3 for $p$, −9 to 8 for $\\ln D$ ($D$ in km), −2 to 3 for $\\gamma$ and −4 to 3 for $\\ln q$. The distance limit for HIST-PPM is 2 × (1.67 × $10^{0.5M - 2}$ + 33.3) km.

For later events, *gain* without scaling (G) uses fitted conditional intensities and their integrals along the observed history. Each new event can trigger others during the scoring period. The number after ± on a gain is its *dispersion*, the sample standard deviation of the 20 block gains times the square root of 20. The protocol and the programs call it error. A gain is *below the band* if it is less than minus twice its dispersion, *above the band* if it is more than twice the dispersion, and *within the band* otherwise. The band describes the scores. It has no calibrated error rate, and a position is no decision on whether triggering ends at the limit. The protocol, its programs and the archived files say reject, prefer and undecided for the three positions. Throughout these tables, *scaled*, *by place and time* and the second number in a pair of counts below the band refer to the retrospective sum of normalized event log ratios (S), unless F is specified. F also subtracts the difference of the rescaled integrals in each block. Only G uses the originally fitted rates without normalizing to the observed total. All three scores are defined below.

On an observed catalogue a change is not an error: nobody knows the true share, and the complete fit is only the reference. The names of some rules in the first table speak of harm; they are the names that the frozen program gives them.

GUIDE

# Tables
"""


def guide(tables):
    """Which table holds what: every table is named in the order of its number."""
    keys = re.findall(r"(?m)^Table:.*\{#tbl:([\w-]+)", "\n".join(tables))
    at = lambda key: f"@tbl:{key}" if key in keys else MISSING                                                                                          # noqa: E731
    limits_ = [key for key in keys if key.startswith("limits-")]
    first, last = keys.index(limits_[0]) + 1, keys.index(limits_[-1]) + 1
    text = (f"{at('verdicts')} gives the rules of the protocol, {at('choices')} the choice of the background, {at('complete')} the complete fits and {at('constants')} the constants of the main fits with a limit. Tables S{first} to S{last} give the limits, first at the main "
            f"magnitude threshold of every catalogue and then at the other two. {at('sizes')} gives the shares lost by magnitude of the source, {at('backgrounds')} the other backgrounds, {at('later')} the later events and "
            f"{at('others')} the other changes. {at('synthetic')} is on the synthetic catalogues, and {at('errors')} on the errors of the share in them.")
    if "chosen" in keys:
        text += (f" The calculations that were added after the results were known follow. {at('chosen')} gives the choice of the background in the synthetic catalogues, and {at('compared')} the same limit in them and in "
                 f"the observed ones. Laws that end at each lag or distance are in {at('ends-later')} for the later events, in {at('ends-place')} by place and time only, in {at('ends')} for the whole catalogues, and in "
                 f"{at('ends-known-endless')} and {at('ends-known-ends')} for synthetic ones. {at('parts')}, {at('terms')}, {at('blocks')} and {at('worst')} give the later events in more detail, {at('finer')} finer backgrounds, {at('forms')} other forms of "
                 f"the model and {at('chance')} the effect of chance. {at('control')} says how often a true end falls below the band of the later-event score, and {at('control-endless')} how often a false one does; the former is repeated in {at('control-more')} for ComCat with 100 catalogues, in {at('control-local')} for backgrounds that change in time and in {at('control-patches')} for backgrounds that are finer than those of the fits, whose width is judged in {at('closeness')}. {at('scales')} gives the fits a second, finer scale, {at('learned')} lets the background learn from the later events, {at('learned-synthetic')} does the same in synthetic catalogues, and {at('fitted')} compares the same laws on the events of the fit. {at('before')} counts the events after large ones and before them by lag, {at('before-largest')} does so for the largest ones, {at('before-distance')} by distance and {at('before-choices')} with other choices. {at('old')} asks whether the magnitude of an old event counts as much as that of a recent one, {at('old-synthetic')} asks the same of synthetic catalogues, {at('old-parts')} repeats it in parts of the observed ones and with other backgrounds, and {at('growing')} lets $p$ grow with the magnitude. {at('windows')} leaves out the days after large events, {at('region')} cuts the integrals at the borders of the regions, {at('halves')} divides every "
                 f"catalogue into two parts, and {at('first')} and {at('first-ends')} keep the first event of every epicentre. {at('strict')} is on the stricter version of QTM, {at('both')} gives the nearest neighbour the same limits, and "
                 f"{at('checks')} looks at the arithmetic again. {at('programs')} lists the programs that we read. {at('score-grid')} and {at('score-changes')} compare the dispersions of scaled gains, and {at('dependence')} gives the cost of the count and four ways to treat the dependence between blocks. {at('calibration-scores')}, {at('calibration-bias')} and {at('calibration-sources')} are on the synthetic catalogues of 28 December 2026, drawn under two laws, and {at('regional-events')} repeats the main results of HS2011 without the events that its authors code as regional. "
                 f"The next sections describe the later events, the simulations and the fitting procedure, with an example in {at('example')} and the turns of a fit in {at('turns')}. "
                 f"{at('geonet-sensitivity')} tests the sensitivity of the GeoNet fits to geographical coverage and event type. "
                 f"{at('zones')} locates the losses, {at('zone-refits')} repeats the fits after geographical exclusions and "
                 f"{at('duration')} compares the spans of blocks and gives scores with equal durations.")
    return text


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def number(x, digits=1):
    return MISSING if x is None else f"{x:,.{digits}f}"


def table(caption, key, head, rows, widths, notes=()):
    marks = "|" + "---|" + "---:|" * (len(head) - 1)
    return "\n".join([f"Table: {caption} {{#tbl:{key} widths={','.join(map(str, widths))}}}", "| " + " | ".join(head) + " |", marks,
                      *("| " + " | ".join(row) + " |" for row in rows), *(f"Note: {note}" for note in notes)]) + "\n"


def starred(fit, text):
    return text if fit["converged"] and not fit["at_the_edge_of_the_box"] else text + "*"


def main_of(floors):
    return floors[min(1, len(floors) - 1)]


def choices(folder, sets):
    found = {name: read(folder / "choice" / f"{name}.json") for name in sets}
    rows = []
    for version in SHORT:
        row = [VERSIONS[version]]
        for name in sets:
            scores = found[name]["smoothings"]
            row.append(signed(scores[version]["later_log_likelihood"] - scores[found[name]["chosen"]]["later_log_likelihood"], 0))
        rows.append(row)
    return table("Choice of the background. Log-likelihood of the events between 50 and 70 % of the time, minus that of the version chosen, for fits to the first "
                 "half of the time. A version is named by the neighbour that gives the width of the Gaussians and by their least width", "choices",
                 ["Background", *(NAMES[name] for name in sets)], rows, [50] + [120 // len(sets)] * len(sets))


LAW = ("k0", "{:#.4g}"), ("alpha", "{:.2f}"), ("c", "{:.4f}"), ("p", "{:.3f}"), ("D", "{:#.3g}"), ("gamma", "{:.2f}"), ("q", "{:.2f}")


def laws(name, floor, fit):
    return [f"{NAMES[name]}, $M$ ≥ {floor:g}", f"{fit['events']:,}", f"{fit['events_left_out']:,}" if "events_left_out" in fit else MISSING, starred(fit, number(100 * fit["background_share"])),
            *(show.format(fit["law"][key]) for key, show in LAW)]


def complete(folder, sets):
    rows = []
    for name, floors in sets.items():
        for floor in floors:
            fit = read(folder / "limits" / f"{name}-{floor}" / "complete.json")
            within = fit["direct_aftershocks_per_event_within_days"]
            rows.append(laws(name, floor, fit) + [number(within["300"], 2), number(within["3650"], 2)])
    for path in sorted((folder / "largest").glob("*.json")):
        fit = read(path)
        rows.append(laws(fit["catalogue"], fit["smallest_magnitude"], fit) + [MISSING] * 2)
    return table("Complete fits. The last two columns give the direct aftershocks expected per event within 300 and 3650 days. The last row is the largest fit", "complete",
                 ["Catalogue", "Events", "Left out", "Share", "$k_0$ (1/day)", "$\\alpha$", "$c$ (days)", "$p$", "$D$ (km)", "$\\gamma$", "$q$", "300 d", "3650 d"], rows,
                 [31, 15, 11, 12, 14, 10, 13.5, 11.5, 13, 9.5, 9.5, 10.5, 12])


def constants(folder, sets):
    """The constants of the law in the fits with a limit, beside those of the complete fit."""
    found, head = read(folder / "added" / "limited_laws.json")["catalogues"], ["Fit", "$k_0$ (1/day)", "$\\alpha$", "$c$ (days)", "$p$", "$D$ (km)", "$\\gamma$", "$q$", "300 d", "3650 d"]
    rows = []
    for name in sets:
        rows.append(group(f"{NAMES[name]}, M ≥ {found[name]['smallest_magnitude']:g}", len(head)))
        for label, law in found[name]["laws"].items():
            within = law["direct_aftershocks_per_event_within_days"]
            rows.append([starred(law, label.capitalize()), *(show.format(law[key]) for key, show in LAW), number(within["300"], 2), number(within["3650"], 2)])
    return table("Triggering laws at each catalogue’s main threshold. The last two columns, added after the fits, give expected direct aftershocks per event within 300 and 3650 days, "
                 "inside the limit for matched integrals and everywhere for whole integrals", "constants",
                 head, rows, [36, 18, 14, 18, 15, 17, 14, 14, 14, 14])


def limits(folder, name, floor, labels):
    whole = read(folder / "limits" / f"{name}-{floor}" / "complete.json")
    rows = []
    for label in labels:
        fit = read(folder / "limits" / f"{name}-{floor}" / f"{label}.json")
        if fit:
            # Keep the archived file key separate from the magnitude-dependent distance shown in the table.
            display = "HIST-PPM, whole" if label == "34 to 200 km, twice, whole" else label
            rows.append([display, starred(fit, signed(fit["change_percent"])), number(100 * fit["same_origin"]), number(fit.get("lost_percent")), number(fit.get("lost_percent_by_its_own_law")),
                         *(MISSING if fit.get(key) is None else signed(fit[key]) for key in ("predicted_change_percent", "change_with_the_same_shapes_percent", "restored_change_percent")),
                         MISSING if fit.get("log_likelihood_gain") is None else signed(fit["log_likelihood_gain"], 0), number(100 * fit["pairs"] / whole["pairs"], 2)])
    return table(f"Limits, {NAMES[name]}, $M$ ≥ {floor:g}. Background share of the complete fit: {100 * whole['background_share']:.2f} %", f"limits-{name}-{str(floor).replace('.', '-')}",
                 ["Limit", "Change", "Same", "Lost", "Own", "Predicted", "Shapes", "Restored", "Gain", "Pairs"], rows,
                 [50, 16, 13, 12, 12, 19, 16, 18, 17, 13])


def by_size(folder, sets, labels):
    sizes, rows = None, []
    for name, floors in sets.items():
        for label in labels:
            fit = read(folder / "limits" / f"{name}-{main_of(floors)}" / f"{label}.json")
            if fit:
                sizes = sizes or list(fit["lost_percent_by_magnitude_of_the_source"])
                rows.append([f"{NAMES[name]}, {label}", *(number(fit["lost_percent_by_magnitude_of_the_source"][size]) for size in sizes)])
    return table("Share of the expected direct aftershocks beyond the limit by magnitude of the source, according to the complete law, in per cent", "sizes",
                 ["Catalogue and limit", *sizes], rows, [70, 25, 25, 25, 25])


def backgrounds(folder, sets, labels):
    rows = []
    for name, floors in sets.items():
        for version in SHORT:
            body = read(folder / "smoothings" / f"{name}-{main_of(floors)}" / f"{version}.json")
            fits = [body["limits"][label] for label in labels]
            rows.append([f"{NAMES[name]}, {VERSIONS[version]}", starred(body["complete"], number(100 * body["complete"]["background_share"])), f"{body['complete']['law']['p']:.3f}",
                         *(starred(fit, signed(fit["change_percent"])) for fit in fits), signed(body["limits"]["300 days, matched"]["predicted_change_percent"]),
                         number(100 * body["limits"]["300 days, matched"]["same_origin"])])
    return table("The same limits with every background: share and exponent $p$ of the complete fit, change by each limit, and, for 300 days, matched, the change predicted and the events that keep "
                 "their most probable origin. These fits were made again, so that a last digit can differ by one from the tables of the limits", "backgrounds",
                 ["Catalogue and background", "Share", "$p$", *labels, "Predicted", "Same"], rows, [52, 14, 12] + [17] * len(labels) + [18, 12])


def score_fields(value, *errors, minimum=0):
    """Print sufficient digits for the strict two-dispersion rule, including shared gains."""
    def decision(x, spread):
        return 1 if x > 2 * spread else -1 if x < -2 * spread else 0

    for digits in range(minimum, 9):
        shown = signed(value, digits)
        spreads = [f"{e:.{digits}f}" for e in errors]
        rounded = float(shown.replace(",", "").replace("−", "-"))
        if all((float(s) > 0 or e == 0) and decision(rounded, float(s)) == decision(value, e)
               for s, e in zip(spreads, errors)):
            return [shown, *spreads]
    raise ValueError(f"Score too close to threshold to display: {value}, {errors}")


def score(value, error, minimum=0):
    return " ± ".join(score_fields(value, error, minimum=minimum))


def gain(row):
    digits = 0 if row["gain_error"] >= 10 else 1
    return score(row['gain'], row['gain_error'], digits)


def later(folder, sets):
    found = {name: read(folder / "later" / f"{name}-{main_of(floors)}.json") for name, floors in sets.items()}
    labels = list(dict.fromkeys(label for body in found.values() for label in body["scores"]))
    rows = [["Later events", *(f"{body['later_events']:,}" for body in found.values())]]
    for label in labels[1:]:
        rows.append([label] + [gain(row) if (row := body["scores"].get(label)) else MISSING for body in found.values()])
    for version in SHORT:
        if version != "even":
            row = [f"300 days, matched; {VERSIONS[version]}"]
            for body in found.values():
                other = body["other_backgrounds"].get(version)
                row.append(signed(other["300 days, matched; with its limit"]["gain"] - other["complete; without a limit"]["gain"], 0) if other else "chosen")
            rows.append(row)
    return table("Later events: log-likelihood of the last 30 % of the time minus that of the complete law, with its dispersion, for laws and backgrounds fitted on the first "
                 "70 %. The last rows repeat the comparison of 300 days with other backgrounds, always against the complete law with the same background", "later",
                 ["Law; how it is used", *(NAMES[name] for name in sets)], rows, [60] + [112 // len(sets)] * len(sets))


def others(folder, sets):
    found = {name: read(folder / "others" / f"{name}-{main_of(floors)}.json")["fits"] for name, floors in sets.items()}
    labels = list(dict.fromkeys((label, limit) for fits in found.values() for label, rows in fits.items() for limit in rows))
    rows = []
    for label, limit in labels:
        row = [f"{label}: {limit}"]
        for fits in found.values():
            fit = fits.get(label, {}).get(limit)
            same = f" ({100 * fit['same_origin']:.1f})" if fit and fit.get("same_origin") is not None else ""
            row.append(MISSING if fit is None else f"share {100 * fit['background_share']:.1f}" if fit["change_percent"] is None else signed(fit["change_percent"]) + same)
        rows.append(row)
    return table("Sensitivity of the background share (%). *Complete* gives the relative change from the main fit for the same targets, or the share itself where marked. For *second half alone*, the reference is a separate fit to the same targets with first-half events retained as potential parents. Both fits use full-catalogue bandwidths. With the first 35 % of the time used only for sources, the main fit is evaluated on the remaining targets. "
                 "Each limit is compared with the complete fit in its own group", "others", ["Change", *(NAMES[name] for name in sets)], rows, [80] + [90 // len(sets)] * len(sets))


def strict(folder):
    """The test added after the freeze: the stricter version of the catalogue of template matching."""
    body = read(folder / "added" / "strict_detections.json")
    usual = folder / "limits" / f"{body['catalogue']}-{body['smallest_magnitude']}"
    whole = read(usual / "complete.json")
    rows = [["Events", f"{whole['events']:,}", f"{body['events']:,}"],
            ["Background share", number(100 * whole["background_share"]), starred(body["complete"], number(100 * body["complete"]["background_share"]))]]
    for label in sorted(body["limits"], key=ORDER.index):
        other, row = read(usual / f"{label}.json"), body["limits"][label]
        rows.append([f"Change by {label}", *(f"{starred(one, signed(one['change_percent']))} ({100 * one['same_origin']:.1f})" for one in (other, row))])
    return table("QTM and its stricter version, whose detections pass 12 instead of 9.5 times the median absolute deviation of the correlation, in per cent; in brackets, the events that keep their most probable origin. This test was added after "
                 "the results were known (Online Resource 3, section 9)", "strict", ["Quantity", "Complete version", "Stricter version"], rows, [70, 50, 50])


def worst(folder, sets):
    """The other test added after the freeze: which later events the law that ends at 300 days predicts worst."""
    found = read(folder / "added" / "worst_events.json")["catalogues"]
    lines = [("Later events", lambda row: f"{row['later_events']:,}"), ("Worst one per cent of them", lambda row: str(row["worst_events"])),
             ("Change of their log rates", lambda row: signed(row["their_gain"], 0)),
             ("Most probable origin older than 300 days, worst events (%)", lambda row: number(row["most_probable_origin_older_than_300_days_percent"]["worst"])),
             ("Most probable origin older than 300 days, all later events (%)", lambda row: number(row["most_probable_origin_older_than_300_days_percent"]["all"])),
             ("Older origins of the worst events: different ones", lambda row: str(row["older_origins_of_the_worst"]["different_origins"])),
             ("Their magnitude, median", lambda row: number(row["older_origins_of_the_worst"]["magnitude_median"])),
             ("Their distance, median (km)", lambda row: number(row["older_origins_of_the_worst"]["distance_km_median"], 2)),
             ("Their lag, median (days)", lambda row: number(row["older_origins_of_the_worst"]["lag_days_median"], 0))]
    return table("The one per cent of the later events whose rate falls most under the law that ends at 300 days, matched, and their most probable origin under the complete law. This test was added "
                 "after the results were known (Online Resource 3, section 9)", "worst", ["Quantity", *(NAMES[name] for name in sets)],
                 [[label, *(show(found[name]) for name in sets)] for label, show in lines], [75] + [95 // len(sets)] * len(sets))


def short(world):
    background, law = world.split(", ")
    return f"{background.split()[0]}, {'ends' if law.endswith('ends') else 'no end'}"


def synthetic(folder, sets, worlds, seeds):
    rows = []
    for name, floors in sets.items():
        for world, (right, _) in worlds.items():
            bodies = [read(folder / "synthetic" / f"{name}-{floors[0]}, {world}, {seed}.json") for seed in range(1, seeds + 1)]
            bodies = [body for body in bodies if body and "fits" in body]
            if not bodies:
                rows.append([f"{NAMES[name]}, {short(world)}"] + [MISSING] * 9)
                continue
            for version in dict.fromkeys(key for body in bodies for key in body["fits"]):
                mean = lambda label, key: np.mean([body["fits"][version][label][key] for body in bodies])                                     # noqa: E731
                rows.append([f"{NAMES[name]}, {short(world)}, {'right' if version == right else 'other'}", str(len(bodies)),
                             *(signed(mean(label, "error_percent")) for label in ("complete", "100 km, matched", "300 days, matched", "300 days and 100 km, matched")),
                             *(signed(mean(label, "change_percent")) for label in ("100 km, matched", "300 days, matched")),
                             *(number(100 * mean(label, "right_origin")) for label in ("complete", "300 days, matched"))])
    return table("Synthetic catalogues with known parents, means over the $n$ catalogues of one model, in per cent. Model: fine or smooth background; law without end or that ends at 300 days "
                 "and 100 km; fitted with the right background or with the other one. E: error of the background share, for the complete fit, 100 km (R), 300 days (T) and both, matched. C: change of "
                 "the share by the limit. O: events whose most probable origin is the true one", "synthetic",
                 ["Model", "$n$", "E", "E, R", "E, T", "E, both", "C, R", "C, T", "O", "O, T"], rows,
                 [52, 8, 14, 14, 14, 16, 14, 14, 14, 14])


def like_for_like(folder):
    """The rise with the end at 300 days and 100 km, observed and in the synthetic catalogues made from the same catalogue, with one background."""
    rows, several = [], lambda values, show: ", ".join(show(x) for x in values)
    for key, row in read(folder / "added" / "from_results.json")["like_for_like"].items():
        name, kind = key.split(", ")
        change, gain = row["synthetic_change_percent"], row["synthetic_log_likelihood_gain"]
        rows.append([f"{NAMES[name]}, $M$ ≥ {row['smallest_magnitude']:g}, {kind}", signed(row["observed_change_percent"]), several(change["law that ends"], signed), several(change["law without end"], signed),
                     signed(row["observed_log_likelihood_gain"], 0), several(gain["law that ends"], lambda x: signed(x, 0)), several(gain["law without end"], lambda x: signed(x, 0))])
    return table("The same end in the observed catalogue and in the synthetic ones made from it: a law that ends at 300 days and 100 km, matched, against the law without an end, both fitted with the same "
                 "background, fine (5th neighbour, at least 1 km) or smooth (20th neighbour, at least 5 km). Change of the background share in per cent, and difference of the log-likelihood of the "
                 "whole catalogue (positive if the law that ends fits better). Three synthetic catalogues of each model. This comparison was added after the results were known", "compared",
                 ["Catalogue and background", "Change, observed", "Change, synthetic: law ends", "Change, synthetic: no end", "Log-lik., observed", "Log-lik., synthetic: law ends",
                  "Log-lik., synthetic: no end"], rows, [37, 17, 25, 29, 16, 26, 26])


def chosen_backgrounds(folder):
    """Which background later events chose in the synthetic catalogues, where the right one is known."""
    choice, rows = read(folder / "added" / "from_results.json")["choice"], []
    versions = [version for version in SHORT if version != "even"]
    for kind in ("fine", "smooth"):
        for law in ("without end", "that ends"):
            made = [row for key, row in choice.items() if f"{kind} background, law {law}" in key]
            apart = [abs(row["background_share_against_the_right_one_percent"]) for row in made]
            count = [sum(row["chosen"] == version for row in made) for version in versions]
            rows.append([f"{kind}, law {law}", *(f"**{n}**" if version == made[0]["right"] else str(n) for n, version in zip(count, versions)), number(float(np.mean(apart))), number(max(apart))])
    return table("The background chosen in the synthetic catalogues, by the events between 50 and 70 % of the time as in the observed ones: number of catalogues, of 15 in each row, that chose each version; in bold, the "
                 "version from which they were drawn. The last two columns give the distance, in per cent, between the background share fitted with the chosen version and that fitted with the right one, "
                 "both on the first half of the time. This count was added after the results were known", "chosen",
                 ["Background and law", *(VERSIONS[version].replace(" neighbour", "") for version in versions), "Mean", "Largest"], rows, [38] + [14] * 8 + [12, 14])


def later_parts(folder, sets):
    """What the gains on later events consist of, and how sure they are."""
    found, rows = read(folder / "added" / "later_blocks.json")["catalogues"], []
    for name in sets:
        for label, row in found[name]["laws"].items():
            first = label.startswith("complete; ")
            rows.append([f"{NAMES[name]}, {label.split(';')[0].replace('every event counts for itself', 'own Gaussian included')}", f"{row['expected_later_events']:,.0f}",
                         *([MISSING] * 6 if first else [*score_fields(row["gain"], row["error_from_20_blocks"], row["error_from_10_blocks"]), signed(row["correlation_of_neighbouring_blocks"], 2),
                                                       signed(row["gain_by_the_number_of_events"], 0), score(row['gain_by_place_and_time'], row['error_of_the_gain_by_place_and_time'])])])
    counts = "; ".join(f"{NAMES[name]} {found[name]['later_events']:,}" for name in sets)
    return table("For each law, the integral of its conditional intensity over the later period as events occurred, the gain G against the complete law, its dispersion in 20 and 10 consecutive blocks and the correlation of adjacent gains in the 20 blocks. "
                 "*By count* gives the reduction in the cost of matching the observed count. *By place and time* gives the remaining gain S after scaling both integrals to that count. The 10-block dispersions, correlations and decomposition were added after the results were known", "parts",
                 ["Catalogue and law", "Integral", "Gain", "Spread, 20", "Spread, 10", "Correlation", "By count", "By place and time"], rows, [54, 17, 16, 15, 15, 19, 17, 23], [f"Later events observed: {counts}. Laws that end (matched) are used with their limit."])


def finer(folder):
    """Backgrounds beyond the edge of the list."""
    rows = []
    for name, body in read(folder / "added" / "finer_backgrounds.json")["catalogues"].items():
        for version, row in body["backgrounds"].items():
            k, least = row["neighbour_and_least_width_km"]
            label = f"{NAMES[name]}, {k}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(k, 'th')} neighbour, {least:g} km" + (" (chosen)" if version == body["chosen"] else "")
            rows.append([label, signed(row["gain_against_the_chosen_one"], 0), starred(row["complete"], number(100 * row["complete"]["background_share"])),
                         *(starred(fit, signed(fit["change_percent"])) for fit in row["limits"].values())])
        limits_shown = list(row["limits"])
    return table("Backgrounds finer than those of the list, for the two catalogues that chose the finest one. *Score*: log-likelihood of the events between 50 and 70 % of the time, minus that of the version "
                 "chosen. The other columns are for fits to the whole catalogue. These fits were added after the results were known", "finer",
                 ["Catalogue and background", "Score", "Share", *limits_shown], rows, [62, 14, 14] + [21] * len(limits_shown))


def other_models(folder):
    rows = []
    for name, body in read(folder / "added" / "other_models.json")["catalogues"].items():
        for form, row in body["models"].items():
            whole = {**row["complete"], "at_the_edge_of_the_box": [key for key in row["complete"]["at_the_edge_of_the_box"] if not (key == "alpha" and form.startswith("alpha"))]}
            shown = []
            for fit in row["limits"].values():
                fit = {**fit, "at_the_edge_of_the_box": [key for key in fit["at_the_edge_of_the_box"] if not (key == "alpha" and form.startswith("alpha"))]}
                shown.append(starred(fit, signed(fit["change_percent"])))
            rows.append([f"{NAMES[name]}, " + ("$\\alpha$ = ln 10" if form.startswith("alpha") else form.replace("local background,", "background in time,")), signed(row["gain_against_the_complete_fit"], 0),
                         starred(whole, number(100 * row["complete"]["background_share"])), f"{row['complete']['law']['p']:.3f}", *shown, number(100 * row["limits"]["300 days, matched"]["same_origin"])])
        limits_shown = list(row["limits"])
    return table("Limits in two other forms of the model. $\\alpha$ = ln 10: the productivity factor increases tenfold per magnitude unit, matching the inverse Gutenberg–Richter frequency scaling for $b$ = 1. *Background in time*: every Gaussian in space "
                 "is multiplied by one in time around its event, with a standard deviation of 2, 5 or 10 years, so that the background changes in time in a different way at every place. *Gain*: log-likelihood "
                 "minus that of the complete fit of the article. The changes are against the complete fit of the same form. *Same*: events that keep their most probable origin with 300 days, matched. These fits "
                 "were added after the results were known", "forms",
                 ["Catalogue and form", "Gain", "Share", "$p$", *limits_shown, "Same"], rows, [59, 16, 12, 11] + [15.5] * len(limits_shown) + [11])


def end_labels(found, sets):
    labels = list(dict.fromkeys(label for name in sets for label in found[name]["observed"]))
    return sorted(labels, key=lambda label: (label.endswith("km"), float(label.split()[0])))


def shown_end(label):
    """10,000 days."""
    size, unit = label.split()
    return f"{int(size):,} {unit}"


def ends(folder, sets, later):
    """Where the law ends according to the data: the later events, or the events to which the law was fitted."""
    found, rows = read(folder / "added" / "ends.json")["catalogues"], []
    for label in end_labels(found, sets):
        row = [shown_end(label)]
        for name in sets:
            one = found[name]["observed"].get(label)
            if one is None:
                row.append(MISSING)
            elif later:
                row.append(score(one['later_gain'], one['later_error']) + ("" if one["later_sound"] else "*"))
            else:
                row.append(f"{signed(one['gain'], 0)} ({signed(one['change_percent'])})" + ("" if one["sound"] else "*"))
        rows.append(row)
    widths, head = [25] + [29] * len(sets), ["End", *(NAMES[name] for name in sets)]
    small = lambda name: next(label for label in end_labels(found, sets) if label.endswith("days") and label in found[name]["observed"]                              # noqa: E731
                              and all(abs(found[name]["observed"][other]["change_percent"]) < 1 for other in found[name]["observed"] if other.endswith("days") and float(other.split()[0]) >= float(label.split()[0])))
    under = "; ".join(f"{NAMES[name]} {shown_end(small(name))} ({abs(found[name]['observed'][small(name)]['change_percent']):.2f} %)" for name in sets)
    if later:
        return table("Laws that end at one lag or at one distance, matched, against the law without an end: difference of the log-likelihood of the later events with its dispersion, for laws and backgrounds fitted "
                     "on the first 70 % of the time. Positive if the law that ends predicts better. These fits were added after the results were known", "ends-later", head, rows, widths)
    return table("The same laws fitted to the whole catalogue: difference of the log-likelihood and, in brackets, change of the background share in per cent, both against the law without an end", "ends", head, rows, widths,
                 [f"The change becomes smaller than 1 %, before rounding, from these time limits on: {under}."])


def ends_by_place(folder, sets):
    """The gain of the same laws that does not come from the number of events."""
    found = read(folder / "added" / "later_ends.json")["catalogues"]
    labels = sorted(dict.fromkeys(label for name in sets for label in found[name]["laws"]), key=lambda label: (label.endswith("km"), float(label.split()[0])))
    rows = [["None: integral and count", *(f"{found[name]['expected_without_an_end']:,.0f} and {found[name]['later_events']:,}" for name in sets)]]
    for label in labels:
        row = [shown_end(label)]
        for name in sets:
            one = found[name]["laws"].get(label)
            row.append(MISSING if one is None else score(one['gain_by_place_and_time'], one['error_of_the_gain_by_place_and_time']) + ("" if one["sound"] else "*"))
        rows.append(row)
    return table("Retrospective event scores S with their dispersion. Each law was scaled to the total number of later events observed. For changes with the rescaled block integral see @tbl:score-changes. "
                 "The first row gives the integrated intensity of the complete law before scaling and the observed count. The gains of @tbl:ends-later add the reduction in the cost of matching that count", "ends-place",
                 ["End", *(NAMES[name] for name in sets)], rows, [36] + [27] * len(sets))


def ends_known(folder, sets, law, words):
    """The same ends in synthetic catalogues whose law is known."""
    found, rows = read(folder / "added" / "ends.json")["catalogues"], []
    for label in end_labels(found, sets):
        row = [shown_end(label)]
        for name in sets:
            made = next(rows for world, rows in found[name]["gains_in_synthetic_catalogues"].items() if world.endswith(law))
            values = [one[label] for one in made if label in one]
            row.append(f"{signed(min(values), 0)} to {signed(max(values), 0)}" if values else MISSING)
        rows.append(row)
    return table(f"The same laws fitted to 15 synthetic catalogues with the fine background whose law {words}, three made from each catalogue: smallest and largest difference of the log-likelihood of the whole "
                 "synthetic catalogue", "ends-known-" + ("endless" if law == "without end" else "ends"), ["End", *(NAMES[name] for name in sets)], rows, [25] + [29] * len(sets))


def chance(folder, sets):
    """What chance does to a change: the observed one beside those of catalogues drawn from two models."""
    body, rows = read(folder / "added" / "chance.json"), []
    found = body["catalogues"]
    for limit in next(iter(found.values()))["worlds"]["law without end"][0]["limits"]:
        rows.append([f"{limit}: observed", *(signed(read(folder / "limits" / f"{name}-{main_of(floors)}" / f"{limit}.json")["change_percent"]) for name, floors in sets.items())])
        for world, words in (("law without end", "drawn, law without end"), ("law that ends at 300 days", "drawn, law ends at 300 days")):
            row = [words]
            for name in sets:
                changes = [one["limits"][limit]["change_percent"] for one in found[name]["worlds"][world] if one["sound"] and one["limits"][limit]["sound"]]
                row.append(f"{signed(np.mean(changes))} ± {np.std(changes, ddof=1):.1f} ({signed(min(changes))} to {signed(max(changes))})")
            rows.append(row)
    for world, words in (("law without end", "error of the share, law without end"), ("law that ends at 300 days", "error of the share, law ends at 300 days")):
        errors = {name: [one["error_percent"] for one in found[name]["worlds"][world] if one["sound"]] for name in sets}
        rows.append([words, *(f"{signed(np.mean(errors[name]))} ± {np.std(errors[name], ddof=1):.1f}" for name in sets)])
    count = [sum(one["sound"] for one in found[name]["worlds"][world]) for name in sets for world in ("law without end", "law that ends at 300 days")]
    return table(f"What chance does to the changes. For every catalogue, {body['draws']} synthetic catalogues were drawn from the complete fit and {body['draws']} from the law that ends at 300 days, at the main magnitude "
                 "threshold. Each synthetic fit used one starting point and the smoothing chosen for the observed catalogue. Change of the background share by each limit in per cent: observed, and mean ± standard deviation of the "
                 "synthetic catalogues, with the smallest and the largest one in brackets. The last two rows give the error of the share in their complete fits, in per cent of the true share. These fits were added after the results were known", "chance",
                 ["Limit", *(NAMES[name] for name in sets)], rows, [40] + [26] * len(sets),
                 () if min(count) == body["draws"] else (f"Fits that did not converge are left out; {min(count)} to {max(count)} catalogues remain in each case.",))


def group(words, columns):
    """A row that names the rows below it; the Word file gives it the whole width."""
    return [f"*{words}*", *("" for _ in range(columns - 1))]


def control(folder, sets, world):
    """How the later events judge laws that end in synthetic catalogues whose law is known: those whose law ends at 300 days, or those whose law has no end."""
    body, observed, known = read(folder / "added" / "control.json"), read(folder / "added" / "later_ends.json")["catalogues"], read(folder / "added" / "control_known.json")["catalogues"]
    found, first = {name: {**body["catalogues"][name][world], "true": known[name].get(world, {})} for name in sets}, world == "law that ends at 300 days"
    versions = [(which, head) for which, head in (("with the background chosen", "Background chosen by the events"), ("with the right background", "Background smoothed like the true one"),
                                                  ("true", "Generating parameters held fixed")) if all(found[name][which] for name in sets)]
    head, rows = ["Catalogue", *(head for _, head in versions), "Observed: gain"], []
    for limit in ("300 days, matched", "1000 days, matched", "3000 days, matched", "10000 days, matched", "100 km, matched"):
        short = limit.split(",")[0]
        rows.append(group(f"Law that ends at {short.replace('10000', '10,000')}" + (" (true)" if first and short == "300 days" else ""), len(head)))
        for name in sets:
            if limit not in found[name][versions[0][0]]:
                continue
            row = [NAMES[name]]
            for which, _ in versions:
                one = found[name][which][limit]
                lost, placed = (sum(x < -2 * e for x, e in zip(one[a], one[b])) for a, b in (("gain", "error"), ("gain_by_place_and_time", "error_of_the_gain_by_place_and_time")))
                row.append(f"{lost}, {placed} ({signed(min(one['gain']), 0)} to {signed(max(one['gain']), 0)})")
            rows.append([*row, signed(observed[name]["laws"][short]["gain"], 0)])
    right = f"{sum(found[name]['right_background_chosen'] for name in sets)} of the {sum(found[name]['catalogues'] for name in sets)} catalogues"
    excess = [100 * (x / n - 1) for name in sets for x, n in zip(*(found[name]["with the background chosen"][key] for key in ("expected_without_an_end", "later_events")))]
    real = [100 * (observed[name]["expected_without_an_end"] / observed[name]["later_events"] - 1) for name in sets]
    note = (f"The events chose the neighbour and least width of the true background in {right}. With the chosen background, the complete law’s integrated intensity differed from the observed later count by "
            f"{signed(min(excess))} to {signed(max(excess))} % in the simulations and {signed(min(real))} to {signed(max(real))} % in the observed catalogues. A law that ends at 10,000 days does not fit into QTM")
    if not first:
        return table(f"The same as @tbl:control for the {body['draws']} synthetic catalogues made from each observed one whose law has no end, so that every law that ends is false. Calculated after the results were known", "control-endless",
                     head, rows, [26] + [42] * len(versions) + [28], (note + ".",))
    return table(f"The test with later events in synthetic catalogues whose law ends at 300 days: the {body['draws']} of @tbl:chance for each observed catalogue, taken through all the steps of the observed ones. For each law that ends (matched "
                 "limits): number of catalogues in which its gain is below the band, that is, it loses more than twice the dispersion, as the laws stand and, after the comma, with retrospective event scores S; in "
                 "brackets, range of its gain as the laws stand. The background is the one that the events of each synthetic catalogue between 50 and 70 % of the time chose; one with the neighbour and least width of the background from "
                 "which the catalogue was drawn; or the generating centres, weights and widths held fixed with the chord approximation described under Background. Calculated after the results were known", "control",
                 head, rows, [22] + [39] * len(versions) + [25],
                 (note + ". With fixed generating parameters the losses at 100 km are large because the background is almost zero far from its centres, where some aftershocks fall that have no earlier event within 100 km.",))


def windows(folder, sets):
    """The fits without the days after large events."""
    found = read(folder / "added" / "windows.json")["catalogues"]
    rows = [["Windows", *(f"{found[name]['windows']:,}" for name in sets)], ["Days in them", *(number(found[name]["days_left_out"], 0) for name in sets)],
            ["Events in them, %", *(number(found[name]["events_left_out_percent"]) for name in sets)],
            ["Share of the other events, %", *(starred(found[name]["complete"], number(100 * found[name]["complete"]["background_share"])) for name in sets)]]
    for limit in next(iter(found.values()))["limits"]:
        row = [f"{limit}: change, %"]
        for name, floors in sets.items():
            fit, usual = found[name]["limits"][limit], read(folder / "limits" / f"{name}-{main_of(floors)}" / f"{limit}.json")
            row.append(starred(fit, f"{signed(fit['change_percent'])} ({signed(usual['change_percent'])})"))
        rows.append(row)
    return table("Fits that do not have to explain the days after large events, when catalogues miss many aftershocks. A window lasts 3 days after every event at least 3.5 units above the magnitude threshold and 30 days if it is "
                 "at least 4.5 units above. The events in a window still trigger later ones. In brackets, the change in the fits of the article. These fits were added after the results were known", "windows",
                 ["Quantity", *(NAMES[name] for name in sets)], rows, [54] + [24] * len(sets))


def region(folder, sets):
    """The integrals inside the region of a catalogue."""
    found = read(folder / "added" / "region.json")["catalogues"]
    names = [name for name in sets if name in found]
    rows = [["Share, %", *(starred(found[name]["complete"], number(100 * found[name]["complete"]["background_share"])) for name in names)],
            ["Against the integral over the sphere, %", *(signed(found[name]["complete"]["change_percent"]) for name in names)],
            ["Events with the same origin, %", *(number(100 * found[name]["complete"]["same_origin"]) for name in names)]]
    for limit in found[names[0]]["limits"]:
        row = [f"{limit}: change, %"]
        for name in names:
            fit, usual = found[name]["limits"][limit], read(folder / "limits" / f"{name}-{main_of(sets[name])}" / f"{limit}.json")
            row.append(starred(fit, f"{signed(fit['change_percent'])} ({signed(usual['change_percent'])})"))
        rows.append(row)
    for end in found[names[0]]["later"]["ends"]:
        cells = [found[name]["later"]["ends"][end] for name in names]
        rows.append([f"Law that ends at {end}: later events", *(score(one['later_gain'], one['later_error']) + ("" if one["sound"] else "*") for one in cells)])
    return table("The four regional catalogues with the integral of the law and every Gaussian of the background cut at the border of the box of the epicentres, and not over the whole sphere. In brackets, the change in the fits of the article. "
                 "Last rows: laws that end at one distance or one lag, difference of the log-likelihood of the later events against the law without an end. These fits were added after the results were known", "region",
                 ["Quantity", *(NAMES[name] for name in names)], rows, [66] + [27] * len(names))


def halves(folder, sets):
    """Every catalogue in two parts, each fitted as a catalogue of its own."""
    rows, found = [], read(folder / "added" / "halves.json")["catalogues"]
    if found["geonet-nz"]["date_of_the_cut"] != "2012-01-01":
        raise ValueError("the GeoNet cut differs from the date in the caption")
    for name in sets:
        body = found[name]
        for part, words in (("first", "first part"), ("second", f"second part ({body['date_of_the_cut']})")):
            one, limits_ = body[part], body[part]["limits"]
            law = one["later"]["laws"]["300 days, matched"]
            rows.append([f"{NAMES[name]}, {words}", f"{one['events']:,}", starred(one["complete"], number(100 * one["complete"]["background_share"])), *(starred(fit, signed(fit["change_percent"])) for fit in limits_.values()),
                         number(100 * limits_["300 days, matched"]["same_origin"]), score(law['gain'], law['error'])])
    return table("We fitted each part separately at the main magnitude threshold with background smoothing chosen using both parts. Dates mark the UTC day of the cut, midway between the first and last retained event times except in GeoNet, "
                 "where we cut at 00:00 UTC on 1 January 2012. Events before the cut form the first part and all others the second. Each limit gives the percentage change in background share. *Same* gives the percentage of events retaining "
                 "their most probable origin at 300 days, matched. *Later* gives the log-likelihood gain of the 300-day law over the law without an end in the last 30 % of each part by time. Added after the results were known", "halves",
                 ["Part", "Events", "Share", *limits_, "Same", "Later"], rows, [48, 15, 13] + [17] * len(limits_) + [13, 21])


def first_of_repeats(folder, sets):
    """The first event of every epicentre instead of the largest one."""
    found = read(folder / "added" / "first_of_repeats.json")["catalogues"]
    study = {name: found[name]["backgrounds"][found[name]["background_of_the_study"]] for name in sets}
    chosen_ = {name: found[name]["background_chosen"] == found[name]["background_of_the_study"] for name in sets}
    rows = [["Events", *(f"{found[name]['events']:,} ({found[name]['events_of_the_study']:,})" for name in sets)],
            *([f"Left out before {100 * float(cut):.0f} % of the time because of a later event, of the events before it", *(f"{found[name]['left_out'][cut]['left_out_because_of_a_later_event']} of {found[name]['left_out'][cut]['events_before']:,}" for name in sets)]
              for cut in ("0.5", "0.7")),
            ["The same background is chosen", *("yes" if chosen_[name] else "no" for name in sets)],
            ["Share, %", *(f"{100 * study[name]['complete']['background_share']:.2f} ({100 * read(folder / 'limits' / f'{name}-{main_of(sets[name])}' / 'complete.json')['background_share']:.2f})" for name in sets)]]
    for limit in next(iter(study.values()))["limits"]:
        rows.append([f"{limit}: change, %", *(f"{signed(study[name]['limits'][limit]['change_percent'], 2)} ({signed(study[name]['limits'][limit]['change_percent_of_the_study'], 2)})" for name in sets)])
    for limit in next(iter(study.values()))["later"]["laws"]:
        cells = [study[name]["later"]["laws"][limit] for name in sets]
        rows.append([f"{limit}: later events", *(score(one["gain"], one["error"]) for one in cells)])
    return table("The first event of every epicentre instead of the largest one. The article keeps the largest event of each epicentre, which is known only at the end of a catalogue: an event of the first part can be missing "
                 "because of a later one. Here the choice depends only on the past. In brackets, the numbers of the article. Last rows: log-likelihood of the later events minus that under the law without an end. These fits were "
                 "added after the results were known", "first", ["Quantity", *(NAMES[name] for name in sets)], rows, [52] + [25] * len(sets))


def both(folder, sets):
    """The same limits for the two definitions of the parent, on the same events."""
    body, rows = read(folder / "added" / "both_definitions.json"), []
    found = body["catalogues"]
    for name in sets:
        for limit, row in found[name]["limits"].items():
            near, model = row["nearest_neighbour"], row["triggering_model"]
            rows.append([f"{NAMES[name]}, {limit.split(',')[0]}", number(100 * near["parents_changed"]), number(100 * near["strong_links_changed"]), number(100 * near["types_changed"]), signed(near["change_percent"]),
                         number(100 * near["same_origin"]), signed(model["change_percent"]), number(100 * model["same_origin"])])
    shares = "; ".join(f"{NAMES[name]} {100 * found[name]['share_without_a_strong_link']:.1f} and {100 * found[name]['background_share']:.1f}" for name in sets)
    return table("The same limits for both definitions of the parent, on the same events (main magnitude threshold), in per cent. Nearest neighbour, with $w$ = 1, $d$ = 1.6 and a 10 m distance floor, with the threshold fitted to the unrestricted search without a floor: parents, strong links and event types "
                 "that change, change of the number of events without a strong link, and events with the same strong link or without one in both searches. Triggering model, matched limits and the chosen background: change of the "
                 "background share, and events with the same most probable origin. The numbers for the nearest neighbour were added after the results were known", "both",
                 ["Catalogue and limit", "Parents", "Links", "Types", "No parent", "Same", "Share", "Same"], rows, [44, 18, 16, 16, 21, 16, 18, 16],
                 [f"Events without a strong link and background share without a limit: {shares}."])


def power(x):
    """4.0 × 10^-6 for a small number."""
    digits, exponent = f"{x:.1e}".split("e")
    return f"{digits} × $10^{{{int(exponent)}}}$"


def checks(folder, sets):
    """What rounding does to the fits, looked at again after two outside reviews of the programs."""
    body, last = read(folder / "added" / "code_review.json"), read(folder / "added" / "last_step.json")["catalogues"]
    found, fits = body["catalogues"], body["stored_fits"]
    wrong = lambda name: [row["kept_by_error"] + row["left_out_by_error"] for row in found[name]["pairs"].values()]                                                 # noqa: E731
    rows = [["Pairs on the wrong side of a limit, largest number", *(str(max(wrong(name))) for name in sets)],
            ["Aftershocks that such pairs carry, largest number", *(power(max(row["events_that_they_carry"] for row in found[name]["pairs"].values())) for name in sets)],
            ["Events with an earlier one in the same instant", *(str(found[name]["simultaneous"]["events_with_a_simultaneous_one_before"]) for name in sets)],
            ["Largest gradient per event at the complete fit", *(power(max(found[name]["gradient"].values())) for name in sets)],
            ["Largest gradient per event at six fits with a limit", *(power(max(fit["gradient_at_the_law_returned"] for fit in last[name]["fits"].values())) for name in sets)],
            ["Shortest time between events not simultaneous (s)", *(f"{last[name]['shortest_time_between_two_others_us'] / 1e6:g}" for name in sets)]]
    again = [fit for name in sets for fit in last[name]["fits"].values()]
    if any(abs(fit["change_percent"] - fit["change_percent_stored"]) > 1e-6 or not fit["converged"] for fit in again) or any(len(last[name]["fits"]) != 6 for name in sets):
        raise ValueError("the fits that were repeated are not the stored ones")
    return table("Arithmetic checks added after the results were known. For five time limits, eight distance rules and a control without limits, we compared single-precision pair selection on the CPU with double-precision distances and integer microsecond lags. "
                 "Gradients at the returned parameters use the mixed-precision GPU sums of the fit. For complete fits we took the maximum over free components in absolute value and over two backgrounds, the fitted one and its update from final probabilities. The update gave the larger value in every catalogue. For limited fits we used the fitted background",
                 "checks", ["Quantity", *(NAMES[name] for name in sets)], rows, [66] + [21] * len(sets),
                 [f"Of the {fits['fits']:,} stored fits, none has a number that is not finite, the longest took {fits['most_passes']} passes over the pairs, and {len(fits['not_sound']) if isinstance(fits['not_sound'], list) else fits['not_sound']} "
                  "cannot carry a verdict, because $q$ reached the edge of its range. The six fits with a limit were repeated: matched limits of 100 km and of 300, 1000 and 3000 days, and limits of 100 km and 300 days with the whole integral; "
                  f"the {len(again)} changes of the background share are those stored before. The card keeps times in steps of 80 microseconds, far below the shortest time of the last row."])


def failures(found):
    """Why a rule does not hold in a catalogue, in the words of the protocol and with the numbers of the decision."""
    of = {rule.split()[0]: row["by_catalogue"] for rule, row in found.items()}
    numbers = lambda rule, name: of[rule][name]["numbers"]
    q, w, z = "scedc-qtm", "comcat-global", "geonet-nz"
    if any(name not in of["R2"] for name in (q, w, z)):
        return ()
    expected = {("R2", q), ("R3", q), ("R4a", q), ("R4b", q), ("R5b", w), ("R6c", z), ("R10", q), ("R10", w)} | {("R6d", name) for name in of["R6d"] if name != q}
    if {(rule, name) for rule, row in of.items() for name, one in row.items() if not one["holds"]} != expected:
        raise ValueError("the verdicts are not those that the notes explain")
    ratios = numbers("R4a", q)
    return (f"In QTM, R2 fails with 20 neighbours ({signed(numbers('R2', q)[1])} %, where 2 % are allowed); R3 with 1000 days and the whole integral, where the share lost according to the limited fit is {numbers('R3', q)[5]:.2f} of that according to the complete fit, and the rule asks for less than 0.75; "
            f"R4a with {sum(x < 0.5 for x in ratios)} of the eight backgrounds, because there the change is {min(ratios):.2f} to {max(x for x in ratios if x < 0.5):.2f} times the predicted one instead of 0.5 to 1.5; and R4b, because 100 km change the share by "
            f"{signed(numbers('R4b', q)[0])} %, more than half of the {numbers('R4b', q)[1]:.1f} % predicted.",
            f"In ComCat, R5b fails because the later events give the law that ends at 100 km {signed(numbers('R5b', w)[0], 0)} ± {numbers('R5b', w)[1]:.0f} units. In GeoNet, R6c fails because 300 days raise the share by {numbers('R6c', z)[0]:.1f} % with the "
            f"right background and by {numbers('R6c', z)[1]:.1f} % with one that is too smooth. R6d compares the error of the complete fit with that of the fit with both limits where the law ends: the difference with the fine and with the smooth background is "
            + "; ".join(f"{NAMES[name]} {signed(one['numbers'][0])} and {signed(one['numbers'][1])}" for name, one in of["R6d"].items()) + " % of the share, where 3 % are allowed.",
            f"R10 allows the part of right origins to fall by three percentage points with 300 days; with the smooth background it falls by {numbers('R10', w)[1]:.1f} in ComCat and by {numbers('R10', q)[1]:.2f} in QTM. In GeoNet, R8 holds only in form: with the uniform "
            "background the share is so small that a small change is a large percentage.")


def verdicts(folder, sets):
    rows, decided = [], read(folder / "decisions.json")
    for rule, row in decided.items():
        cells = []
        for name in sets:
            one = row["by_catalogue"].get(name)
            cells.append(MISSING if one is None else "yes" if one["holds"] else "no" if one["sound"] else "?")
        label = rule
        if rule.startswith("R4b "):
            label = "R4b bounded change in background share at 100 km"
        rows.append([label, "yes" if row["supported"] else "no", *cells])
    return table("Rules of the protocol: whether each one is supported and holds in each catalogue. A question mark: a fit that did not converge or touched the edge of a range, so that the rule cannot be evaluated", "verdicts",
                 ["Rule", "Supported", *(NAMES[name] for name in sets)], rows, [78, 21] + [75 // len(sets)] * len(sets), [*failures(decided),
                 "R4b asks whether the absolute relative change at 100 km is at most the larger of 0.5 % and half the absolute relative change predicted by Eq. 5 of the article. The protocol and result file give this rule a mechanistic label. It checks a bound on the net change in the background share. It does not count reassignments to other parents."])


def terms(folder, sets):
    """The two terms of a gain on later events, and the part of the first one that comes from few events."""
    rows = []
    for name, floors in sets.items():
        body = read(folder / "later" / f"{name}-{main_of(floors)}.json")
        few = -(-body["later_events"] // 100)                                      # as in run.py
        for limit in ("100 km", "300 days", "1000 days"):
            row = body["scores"][f"{limit}, matched; with its limit"]
            saved = body["scores"]["complete; without a limit"]["later_expected"] - row["later_expected"]
            logs, worst_ = row["gain"] - saved, row["gain_of_the_worst_percent_of_the_events"]
            rows.append([f"{NAMES[name]}, {limit}", signed(row["gain"], 1), signed(logs, 1), signed(saved, 1), str(few), signed(worst_, 1), signed(logs - worst_, 1), number(100 * worst_ / logs) if logs < 0 else MISSING])
    return table("Gain on later events as the sum of two terms. *Log rates* gives the change in the sum of log rates at the events. *Integral* gives the integrated intensity of the complete law minus that of the limited law over the later period. "
                 "*Worst* denotes the one per cent of later events with the largest losses in log rate. We give their number, the change in their log rates, the change for the other events and their share of the total change in log rates. "
                 "The integral is not allocated to individual events. This table was added after the results were known", "terms",
                 ["Catalogue and law", "Gain", "Log rates", "Integral", "Worst: number", "Worst: log rates", "Others: log rates", "Worst, %"], rows, [40, 18, 20, 22, 17, 20, 22, 15],
                 ["Matched limits. A dash: the log rates do not fall."])


def score_grid(folder, sets):
    """Compare horizons using identical estimates and identical later events."""
    audit, cases = block_scores.load(folder / "added")
    rows = []
    for b in ("20", "10"):
        for name in sets:
            data = audit["partitions"][b]["catalogues"][name]
            horizons = [str(data["horizon_days"][k] or "none") for k in "GSF"]
            changes = [sum(int(row["changed"]) for (n, cat, end), row in cases.items()
                           if n == b and cat == name and end.endswith(unit)) for unit in ("days", "km")]
            rows.append([NAMES[name], b, *horizons, *map(str, changes)])
    return table("First tested time limit from which no longer tested limit is below the band, including the limit itself (days). "
                 "Changes count positions that differ between S and F over the full grid of time and distance limits. Added after the protocol",
                 "score-grid", ["Catalogue", "Blocks", "G", "S", "F", "Changed, time", "Changed, distance"],
                 rows, [29, 19, 20, 20, 20, 30, 34],
                 ["The 10 blocks join consecutive pairs of the original 20. Both partitions use the same events. "
                  "None means that even the longest available lag is below the band. The grid stops at 3000 days for QTM and 10,000 days elsewhere."])


def score_changes(folder, sets):
    _, grid = block_scores.load(folder / "added")
    rows = []
    for (b, name, limit), r in grid.items():
        if b == "20" and name in sets and int(r["changed"]):
            rows.append([NAMES[name], limit, signed(float(r["S"]), 2), number(float(r["spread_S"]), 2),
                         number(float(r["spread_F"]), 2), block_scores.POSITIONS[r["decision_S"]], block_scores.POSITIONS[r["decision_F"]]])
    return table("All changes of position between S and F with 20 blocks at the main magnitude threshold and fixed chosen background. "
                 "The two scores have the same total. Positions use unrounded values. Added after the protocol",
                 "score-changes", ["Catalogue", "Limit", "Gain", "Dispersion S", "Dispersion F", "Position S", "Position F"],
                 rows, [25, 25, 21, 22, 22, 28, 28],
                 ["S and F rescale both laws retrospectively to the observed count of later events. Only G compares the original fitted rates. "
                  "Above or below the band, the limited law scores higher or lower than the complete law, respectively, by more than twice the dispersion for that allocation across blocks."])


def blocks(folder, sets):
    """The gain of the law that ends at 300 days in each of the 20 blocks."""
    found = read(folder / "added" / "later_blocks.json")["catalogues"]
    laws_ = {name: found[name]["laws"]["300 days, matched; with its limit"] for name in sets}
    rows = [[str(k + 1), *(cell for name in sets for cell in (number(found[name]["days_of_the_blocks"][k], 1), signed(laws_[name]["gain_by_block"][k], 1)))] for k in range(20)]
    rows.append(["All", *(cell for name in sets for cell in (number(sum(found[name]["days_of_the_blocks"]), 0), signed(laws_[name]["gain"], 1)))])
    counts = "; ".join(f"{NAMES[name]} {found[name]['later_events'] // 20} or {-(-found[name]['later_events'] // 20)}" for name in sets)
    return table("Length in days of the 20 blocks of later events, and gain in each one of the law that ends at 300 days, matched, against the complete law", "blocks",
                 ["Block", *(head for name in sets for head in (f"{NAMES[name]}, days", "gain"))], rows, [12] + [17, 15] * len(sets),
                 [f"Consecutive blocks of nearly equal size ({counts} events). A border lies halfway between the last event of one block and the first of the next. Each gain sums the changes in log rates at the events and adds the complete law’s "
                  "integrated intensity minus the limited law’s in that block. The gains of the other laws are in later_blocks.json and later_ends.json."])


def errors(folder, worlds, sets, seeds):
    """Errors of the share in the synthetic catalogues, with their sign, without it, and their range, and the changes by the limits."""
    head, shown, changes = ["Model", "$n$", "Complete", "100 km", "300 days", "300 days and 100 km"], ("complete", "100 km, matched", "300 days, matched", "300 days and 100 km, matched"), []
    rows = [group("Error of the share: mean; mean of the absolute errors (smallest to largest error)", len(head))]
    for world, (right, _) in worlds.items():
        bodies = [body for name, floors in sets.items() for seed in range(1, seeds + 1) if (body := read(folder / "synthetic" / f"{name}-{floors[0]}, {world}, {seed}.json")) and "fits" in body]
        for version in sorted({key for body in bodies for key in body["fits"]}, key=lambda key: key != right):
            row = [f"{short(world)}, {'right' if version == right else 'other'}", str(len(bodies))]
            for label in shown:
                values = [body["fits"][version][label]["error_percent"] for body in bodies]
                row.append(f"{signed(np.mean(values))}; {np.mean(np.abs(values)):.1f} ({signed(min(values))} to {signed(max(values))})")
            rows.append(row)
            moved = [[body["fits"][version][label]["change_percent"] for body in bodies] for label in shown[1:]]
            changes.append([*row[:2], MISSING, *(f"{signed(np.mean(values))} ({signed(min(values))} to {signed(max(values))})" for values in moved)])
    rows += [group("Change of the share by the limit: mean (smallest to largest change)", len(head)), *changes]
    return table("Errors and changes of the background share over all the synthetic catalogues of one kind; errors in per cent of the true share, changes in per cent of the share of the complete fit, limits matched. The article quotes "
                 "the mean absolute errors. Kinds and fits as in @tbl:synthetic", "errors", head, rows, [32, 8, 33, 33, 34, 33])


def more(folder):
    """The control of ComCat with 100 catalogues whose law ends at 300 days: the 20 of the first control and 80 more."""
    found, seen, rows = together(folder / "added"), read(folder / "added" / "later_ends.json")["catalogues"]["comcat-global"]["laws"], []
    if not found:
        raise ValueError("the larger control is missing")
    versions = {"with the background chosen": "background chosen by the events", "with the right background": "background smoothed like the true one", "with the true background": "generating parameters held fixed"}
    for limit in ("300 days", "1000 days", "3000 days", "10000 days"):
        rows.append(group(f"Law that ends at {shown_end(limit)}{' (true)' if limit == '300 days' else ''}", 7))
        for which, words in versions.items():
            parts, cells = found[which, limit], []
            for part in ("raw", "placed"):
                n, lost = len(parts[part]), sum(gain < -2 * error for gain, error in parts[part])
                cells += [str(lost), " to ".join(interval(lost, n))]
            gains = [gain for gain, _ in parts["raw"]]
            rows.append([words[0].upper() + words[1:], *cells, f"{signed(min(gains), 0)} to {signed(max(gains), 0)}", signed(seen[limit]["gain"], 0)])
    return table("Later-event scores in {{more.of}} synthetic ComCat catalogues generated with a 300-day limit. Counts below the band for G and for the retrospective score S (scaled), nominal 95 % binomial intervals "
                 "assuming a fixed sample size, range of G and G in the observed catalogue. We chose to extend the experiment after seeing the first {{control.draws}} results (@tbl:control) and fixed the number of further draws before making them", "control-more",
                 ["Background of the fit", "Below", "Interval, %", "Scaled", "Interval, %", "Gain", "Observed"], rows, [58, 17, 21, 15, 21, 23, 18],
                 ["Only the first row of each group applies to observed data. In the first group and row, G fell below the band in {{comcat.stage1.k}} of {{control.draws}} initial draws and {{comcat.stage2.k}} of {{more.draws}} further draws "
                  "(95 % interval for the latter, {{comcat.stage2.low}} to {{comcat.stage2.high}} %). The pooled intervals ignore the decision to extend the experiment. Limits longer than 300 days leave out no true pair but differ from the generating law."])


CHANGING = {"control_local": ("control-local", "whose background changes in time", "Every Gaussian of the background is multiplied by one in time around its event, of 2, 5 or 10 years, the width that fits the observed catalogue best. The catalogues "
                                "went through the test as if they had been observed, that is, with a background constant in time.",
                              "The width is the best of three; in ComCat a background constant in time fits better than any of them. A law that ends at 10,000 days does not fit into QTM."),
            "control_patches": ("control-patches", "whose background is finer than those of the fits", "Every Gaussian in space is a tenth as wide as in the background chosen, or a quarter in ComCat; the background is constant in time or changes as in "
                                "@tbl:control-local. The test was given the same eight backgrounds as for an observed catalogue and no finer one.",
                                "The widths were chosen after trials, by the closeness of the later events to old ones (@tbl:closeness). A law that ends at 10,000 days does not fit into QTM.")}


def changing(folder, sets, part):
    """The same test in synthetic catalogues whose law ends at 300 days and whose background changes in time from place to place, and is also finer than that of the fits."""
    path, (key, words, how, note) = folder / "added" / f"{part}.json", CHANGING[part]
    if not path.exists():
        raise ValueError(f"{part} is missing")
    found, seen, rows = read(path), read(folder / "added" / "later_ends.json")["catalogues"], []
    shown = [("300 days", "300 days (true)"), ("1000 days", "1000 days"), ("3000 days", "3000 days"), ("10000 days", "10,000 days"), ("100 km", "100 km")]
    bodies = [(name, body) for name in sets for body in (found["catalogues"][name]["kinds"].values() if "kinds" in found["catalogues"][name] else (found["catalogues"][name],))]
    for name, body in bodies:
        years, span = body["width in time (years)"], lambda x, digits=1: f"{signed(min(x), digits)} to {signed(max(x), digits)}"                                  # noqa: E731
        rows.append(group(f"{NAMES[name]}, {'constant in time' if years is None else f'width in time {years:g} years'}: error {span(body['error_percent'])}, rise {span(body['limits']['300 days, matched'])}; "
                          f"gain observed with 300 days {signed(seen[name]['laws']['300 days']['gain'], 0)}", len(shown) + 1))
        lost, gains = ["Below the band"], ["Gain"]
        for limit, _ in shown:
            one = body["test"].get(f"{limit}, matched")
            lost.append(", ".join(str(sum(x < -2 * e for x, e in zip(one[a], one[b]))) for a, b in (("gain", "error"), ("gain_by_place_and_time", "error_of_the_gain_by_place_and_time"))) if one else MISSING)
            gains.append(span(one["gain"], 0) if one else MISSING)
        rows += [lost, gains]
    drawn, each = {body["catalogues"] for _, body in bodies}, f"{found['draws']} {'of each kind ' if len(bodies) > len(sets) else ''}made from each observed catalogue"
    assert drawn == {found["draws"]}, drawn
    return table(f"The test with later events in synthetic catalogues whose law ends at 300 days and {words}: {each}. {how} For *error* and *rise*, full-period fits used one starting point and the smoothing chosen for the observed catalogue. For *below the band* and *gain*, we chose the smoothing anew for each simulation. *Error*: of the share in the complete fit, in per cent of the "
                 "true one; *rise*: by a matched limit of 300 days, in per cent; ranges over the catalogues. *Below the band*: number of catalogues in which the law that ends there is below the band, as the laws stand and, after the comma, with event scores S after scaling to the number "
                 "of events that occurred; *gain*: its range as the laws stand. Calculated after the results were known", key,
                 ["Law that ends at", *(head for _, head in shown)], rows, [30, 28, 28, 28, 28, 28], [note])


def closeness(folder, sets):
    """How close the later events are to old ones, in observed and in synthetic catalogues."""
    found, rows = read(folder / "added" / "control_patches.json"), []
    share = {1: "as wide", 0.25: "a quarter as wide", 0.1: "a tenth as wide"}
    for name in sets:
        body, width = found["catalogues"][name]["closeness"], found["width in space"][name]
        distances = list(body["observed"])
        rows.append(group(NAMES[name], len(distances) + 1))
        for key, words in (("observed", "Observed"), ("constant, 1 times as wide", "Synthetic, sources as wide as in the fits"), (f"constant, {width:.3g} times as wide", f"Synthetic, {share[width]}"),
                           (f"changing, {width:.3g} times as wide", f"Synthetic, {share[width]}, changing in time")):
            rows.append([words, *(number(body[key][distance]) for distance in distances)])
    return table("Closeness of later events to old ones: percentage of the events of the last 30 % of the time that have an event older than 300 days within each distance, in the observed catalogues and in one synthetic catalogue of each kind whose law ends at 300 "
                 "days. These numbers served to choose the width of the sources in @tbl:control-patches. In QTM later events are closer to old ones than with any width tried, down to one thirtieth. Calculated after the results were known", "closeness",
                 ["Catalogue", *distances], rows, [64, *[17] * len(distances)])


def two_scales(folder, sets):
    """The test with later events when the background of the fits may have a second, finer scale."""
    path = folder / "added" / "two_scales.json"
    if not path.exists():
        raise ValueError("the fits with two scales are missing")
    found, rows, labels = {name: one["observed"] for name, one in read(path)["catalogues"].items()}, [], {"one scale": "none", "1/3": "a third as wide", "1/10": "a tenth as wide"}
    for name in sets:
        test, whole = found[name]["test"], found[name]["shares"]
        rows.append(group(NAMES[name], 7))
        for key, words in labels.items():
            fit = whole[key]
            rows.append([f"Second scale: {words}{' (chosen)' if test['chosen']['complete'] == key else ''}", number(100 * fit["mass"]) if key != "one scale" else MISSING, number(100 * fit["share"]),
                         *(signed(fit["limits"][limit]["change_percent"]) for limit in ("300 days, matched", "100 km, matched")),
                         *(score(test['laws'][limit][key]['gain'], test['laws'][limit][key]['error']) for limit in ("300 days, matched", "100 km, matched"))])
        rows.append(["Every law with the version that it chooses", *[MISSING] * 4, *(score(test['laws'][limit]['each with its choice']['gain'], test['laws'][limit]['each with its choice']['error']) for limit in ("300 days, matched", "100 km, matched"))])
    return table("The limits when the background of the fits may have a second, finer scale: every Gaussian is a mixture of the one chosen and of another one with the same centre, a third or a tenth as wide, whose weight has the largest likelihood. Weight of the "
                 "second scale (%), background share of the complete fit (%), its change by two matched limits (%), and gain of the laws with these limits on the later events, each one against the complete law with the same background. "
                 "The version called *chosen* is the one with which the complete law predicts best the events between 50 and 70 % of the time; the law with a limit makes its own choice in the same way, used in the last line. Calculated after the results were known", "scales",
                 ["Catalogue", "Weight", "Share", "300 days", "100 km", "Later, 300 days", "Later, 100 km"], rows, [54, 14, 14, 18, 18, 28, 28])


ENDING = ("ends at 300 days", "changing", "narrow", "narrow and changing")


def counted_rows(found, sets, label, columns):
    """The rows of the count by lag for one class of main events."""
    rows, mean, reach = [], lambda x: signed(statistics.mean(x), 2) if len(x) > 1 else MISSING, lambda x, value: str(sum(one >= value for one in x))            # noqa: E731
    for name in sets:
        body = found["catalogues"][name]
        seen = body["observed"][label]
        rows.append(group(f"{NAMES[name]}, {seen['main events']:,} candidate main events ($M$ ≥ {body['smallest_magnitude'] + float(label):.1f}), at least {found['least radius'][name]:g} km", columns))
        for lags, (value, error, events, *_) in seen["by lag"].items():
            if value is None or not error:
                continue
            if events is None or not 0 < events <= seen["main events"]:
                raise ValueError(f"contributor count outside candidate range: {name}, {label}, {lags}")
            worlds = {world: [v for v in row["asymmetry"][label][lags] if v is not None] for world, row in body["worlds"].items()}
            x, mixed = sum((worlds[world] for world in ENDING), []), sorted(v for v in body["shuffled"][label][lags] if v is not None)
            assert (len(worlds["no end"]), len(x)) == (20, 80), (name, label, lags)                                                                                # as the head of the table says
            low, high = (mixed[round(share * (len(mixed) - 1))] for share in (0.025, 0.975)) if mixed else (None, None)
            rows.append([lags.replace(" days", "").replace(" to ", "–"), f"{signed(value, 2)} ± {error:.2f}", f"{events:,}", f"{signed(low, 2)} to {signed(high, 2)}" if mixed else MISSING, mean(worlds["no end"]),
                         *(mean(worlds[world]) for world in ENDING), reach(worlds["no end"], value), reach(x, value)])
    return rows


COUNTED = ["Lag (days)", "Observed", "Events", "Shuffled", "No end", "Ends", "Changing", "Narrow", "Both", "As large, no end", "As large, ends"]
COUNTED_WIDTHS = [19, 22, 14, 25, 13, 13, 18, 15, 13, 14, 14]


def before_after(folder, sets):
    """More events after large events than before them? By lag, in the observed catalogues and in every kind of synthetic one."""
    found = read(folder / "added" / "strict_count.json")
    return table("Asymmetry by lag. Group totals count candidates selected by magnitude. *Events* counts those with full coverage on both sides, no competing event and at least one neighbour in the lag interval. A neighbour lies within one rupture length "
                 "or the stated minimum radius, whichever is larger. A competitor is at least as large as the candidate, within the larger of their radii and closer in time than the upper lag bound. *Observed* gives the mean of (*A* − *B*)/(*A* + *B*) over contributors "
                 f"with errors grouped by year. *A* and *B* count neighbours after and before each event. *Shuffled* gives the central 95 % of {found['shuffles']} counts with magnitudes shuffled. Synthetic means use {found['draws']} catalogues per case, "
                 "without an end or with an end at 300 days and four backgrounds (original, changing in time, narrower or both, @tbl:control-local and @tbl:control-patches). *As large* counts how many of the 20 without an end and the 80 with an end reach the "
                 "observed value. Calculated after the results were known", "before", COUNTED, counted_rows(found, sets, "1.5", len(COUNTED)), COUNTED_WIDTHS)


def before_largest(folder, sets):
    """The same count around the largest events only."""
    found = read(folder / "added" / "strict_count.json")
    return table("The count of @tbl:before for candidates at least 3 units above the magnitude threshold. Group totals precede the filters for each lag. *Events* counts contributors after all filters. Calculated after the results were known", "before-largest",
                 COUNTED, counted_rows(found, sets, "3", len(COUNTED)), COUNTED_WIDTHS)


def before_distance(folder, sets):
    """The same count in rings around the main events."""
    found, rows, notes = read(folder / "added" / "strict_count.json"), [], []
    main_, windows = "1.5", ("0 to 10 days", "10 to 100 days", "100 to 1000 days")
    mean = lambda x: f"{signed(statistics.mean(x), 2)} ± {statistics.stdev(x):.2f}" if len(x) > 1 else MISSING                                                  # noqa: E731
    for name in sets:
        body = found["catalogues"][name]
        seen, worlds = body["observed"][main_]["by distance"], {world: rows["asymmetry"][main_] for world, rows in body["worlds"].items()}
        rows.append(group(NAMES[name], 7))
        for ring in seen[windows[0]]:
            row = [ring]
            for window in windows:
                value, error = seen[window][ring][:2]
                row.append(MISSING if value is None else f"{signed(value, 2)} ± {error:.2f}")
            for world, window in (("no end", windows[0]), ("ends at 100 km", windows[0]), ("no end", windows[2])):
                draws = worlds[world][f"{window}, {ring}"]
                if len(draws) != found["draws"]:
                    raise ValueError(f"unexpected number of simulations: {name}, {world}, {window}, {ring}")
                values = [x for x in draws if x is not None]
                row.append(mean(values))
                if len(values) < len(draws):
                    law = "without an end" if world == "no end" else "with an end at 100 km"
                    note = (f"For {NAMES[name]} at {ring.replace(' to ', '–')} and lags of {window.replace(' to ', '–')}, {len(values)} of the {len(draws)} synthetic catalogues {law} "
                            "yielded an estimate. Estimates require contributions from at least two annual blocks.")
                    if seen[window][ring][:4] == [None, None, 1, 1]:
                        note += " Only one main event contributed in the observed catalogue, so no estimate is shown."
                    notes.append(note)
            rows.append(row)
    return table("Asymmetry of @tbl:before by distance and lag. Throughout the window on either side, no other event at least as large may lie within the outer edge of the ring or include the main event within its own radius. Main events thus vary by ring. "
                 f"Observed values include errors grouped by year. Synthetic means and sample standard deviations use the available estimates from {found['draws']} catalogues per case. Calculated after the results were known", "before-distance",
                 ["Distance (km)", *(f"Observed, {window.replace(' days', ' d')}" for window in windows), "No end, 0 to 10 d", "Ends at 100 km, 0 to 10 d", "No end, 100 to 1000 d"], rows, [27, 25, 25, 27, 23, 25, 25], notes)


def before_choices(folder, sets):
    """The same count with other main events and other neighbours, and in the first form in which it was made."""
    found, first, rows = read(folder / "added" / "strict_count.json"), read(folder / "added" / "before_after.json"), []
    lags = ("30 to 100 days", "100 to 300 days", "300 to 1000 days", "1000 to 3000 days")
    cells = lambda row: [MISSING if row[key][0] is None or not row[key][1] else f"{signed(row[key][0], 2)} ± {row[key][1]:.2f}" for key in lags]                 # noqa: E731
    for name in sets:
        body = found["catalogues"][name]
        least, inside = body["smallest_magnitude"], body["observed"]["1.5"]["inside"]["300 to 1000 days"]
        rows.append(group(NAMES[name], 7))
        for label, one in body["observed"].items():
            low, _, high = label.partition(" to ")
            rows.append([f"{least:g}", (f"[{least + float(low):.1f}, {least + float(high):.1f})" if high else f"{least + float(low):.1f}"), f"{one['main events']:,}", *cells(one["by lag"])])
        for label, other in body["others"].items():
            one = other["asymmetry"]["1.5"]
            rows.append([f"{other['smallest_magnitude']:g}{', years of QTM' if 'QTM' in label else ''}", f"{other['smallest_magnitude'] + 1.5:.1f}", f"{one['main events']:,}", *cells(one["by lag"])])
        far = "300 to 1000 km" if name == "comcat-global" else "100 to 300 km"
        rows.append([f"{least:g}, at {far}", f"{least + 1.5:.1f}", f"{body['observed']['1.5']['main events']:,}", *cells(body["observed"]["1.5"]["far"])])
        rows.append([f"{least:g}, first count ({100 * inside[0] / inside[1]:.0f} %)", f"{least + 1.5:.1f}", f"{first['catalogues'][name]['observed']['1.5']['main events']:,}", *cells(first["catalogues"][name]["observed"]["1.5"]["by lag"])])
    return table("The asymmetry of @tbl:before with other choices: smallest magnitude of the neighbours, magnitude and number of candidates before the filters for each lag, and asymmetry with annual block errors for four lag windows (days). A single magnitude is a lower bound. Intervals include only the lower endpoint. For GC2025, also the events of the years "
                 "that QTM covers. *At 100 to 300 km*, or 300 to 1000 km in ComCat: annular counts for the broader class (at least 1.5 units above the threshold), restricted to main events with neighbours there. Local and annular counts can overlap. *First count*: main events only had no larger event within their own radius, so that they could lie "
                 "in the zone of a larger one; in brackets, the share of those counted between 300 and 1000 days that did. Calculated after the results were known", "before-choices",
                 ["Neighbours", "Candidate M", "Number", *(key.replace(" days", "") for key in lags)], rows, [44, 23, 16, 23, 23, 23, 23])


WORLDS_OF = {"no end": "No end", "ruptures": "Ruptures", "past": "No past", "growing p": "Growing $p$", "places": "Places"}


def of_old(row, what="alpha"):
    """alpha, or gamma, of the old pairs with its error; an asterisk marks a fit that cannot be trusted."""
    value, error = signed(row[f"{what} of the old pairs"], 2).lstrip("+"), row[f"error of {what} of the old pairs"]
    if error is None or error != error:                                         # at the edge of its range there is no second derivative to give an error
        return f"{value}*"
    return f"{value} ± {error:.2f}{'' if row['converged'] and not row['at_the_edge'] else '*'}"


def old_pairs(folder, sets):
    """alpha of the pairs above a boundary, with a law of their own, in the observed catalogues."""
    path = folder / "added" / "old_parents.json"
    if not path.exists():
        raise ValueError("the laws of the old pairs are missing")
    found, rows, checks = read(path), [], read(folder / "added" / "old_checks.json")["catalogues"]

    def scatter(days):
        """Scatter of alpha of the old pairs among synthetic catalogues of one kind over its error, all kinds together."""
        spread, error, kinds = 0, 0, [{**body["worlds"], "past": checks[name]["past"]} for name, body in found["catalogues"].items() if body["worlds"]]
        for row in (world["forms"].get(f"own law after {days} days") for one in kinds for world in one.values()):
            pairs = [(a, e) for a, e in zip(row["alpha of the old pairs"], row["error of alpha of the old pairs"]) if e is not None and e == e] if row else []
            if len(pairs) > 2:
                spread += (len(pairs) - 1) * statistics.variance(a for a, _ in pairs)
                error += (len(pairs) - 1) * statistics.mean(e * e for _, e in pairs)
        return f"{np.sqrt(spread / error):.1f}"

    for name in sets:
        body = found["catalogues"][name]
        first, main_ = body["observed"], body.get("main")
        rows.append(group(f"{NAMES[name]}: $M$ ≥ {first['smallest_magnitude']:g}, {first['events']:,} events; complete law, $\\alpha$ = {first['complete']['law']['alpha']:.2f} and $\\gamma$ = {first['complete']['law']['gamma']:.2f}", 7))
        for days in found["boundaries"]:
            label = f"own law after {days} days"
            one, other = first["forms"].get(label), main_["forms"].get(label) if main_ else None
            if one:
                rows.append([f"{days:,} day{'s' if days > 1 else ''}", f"{one['alpha']:.2f}", of_old(one), of_old(one, "gamma"), f"{one['p of the old pairs']:.2f}", f"{one['expected'][1]:,.0f}",
                             of_old(other) if other else MISSING])
    return table("Does the magnitude of an old event count? The pairs with a lag above a boundary have a law of their own. At the largest magnitude threshold of each catalogue: $\\alpha$ of the pairs below the boundary; $\\alpha$ and $\\gamma$, with their errors, and $p$ of those above "
                 "it; and the number of direct aftershocks expected from them. Last, $\\alpha$ of the pairs above the boundary at the main threshold, calculated for two catalogues. Calculated after the results were known", "old",
                 ["Pairs above", "$\\alpha$ below", "$\\alpha$ above", "$\\gamma$ above", "$p$ above", "Number above", "$\\alpha$ above, main threshold"], rows, [24, 19, 28, 28, 18, 22, 31],
                 ["The errors come from the second derivatives of the likelihood, with the background held, and are somewhat too small: among the synthetic catalogues of one kind (@tbl:old-synthetic) $\\alpha$ above 300 days scattered "
                  f"{scatter(300)} times as much, and above 1000 days {scatter(1000)} times. An asterisk marks a fit that had not settled or that touched the edge of its range."])


def old_synthetic(folder, sets):
    """The same laws in synthetic catalogues, where the truth is known."""
    path, other = folder / "added" / "old_parents.json", folder / "added" / "old_checks.json"
    if not path.exists() or not other.exists():
        raise ValueError("the synthetic catalogues of the laws of the old pairs are missing")
    found, checks, rows = read(path), read(other), []
    span = lambda x, digits=2: f"{min(x):.{digits}f} to {max(x):.{digits}f}".replace("-", "\u2212")                                                               # noqa: E731
    for name in (name for name in sets if found["catalogues"][name]["worlds"]):
        worlds = {**found["catalogues"][name]["worlds"], "past": checks["catalogues"][name]["past"]}
        counts = {len(row["alpha of the old pairs"]) for body in worlds.values() for label, row in body["forms"].items() if label != "growing p"}
        if len(counts) != 1:
            raise ValueError(f"the kinds of synthetic catalogue of {name} are not equally many: {counts}")
        rows.append(group(f"{NAMES[name]}: {counts.pop()} catalogues of each kind; true $\\alpha$ = {worlds['no end']['true law'][1]:.2f}, with growing $p$ {worlds['growing p']['true law'][1]:.2f}, "
                          f"in the last column {worlds['places']['true law'][1]:.2f}", len(WORLDS_OF) + 1))
        for days in found["boundaries"]:
            label = f"own law after {days} days"
            rows.append([f"$\\alpha$, pairs above {days:,} day{'s' if days > 1 else ''}", *(span(worlds[world]["forms"][label]["alpha of the old pairs"]) if label in worlds[world]["forms"] else MISSING for world in WORLDS_OF)])
        rows.append(["$\\gamma$, pairs above 300 days", *(span(worlds[world]["forms"]["own law after 300 days"]["gamma of the old pairs"]) for world in WORLDS_OF)])
        rows.append(["$\\kappa$ (@tbl:growing)", *(span(worlds[world]["forms"]["growing p"]["kappa"], 3) if "growing p" in worlds[world]["forms"] else MISSING for world in WORLDS_OF)])
    return table("The laws of @tbl:old and @tbl:growing in synthetic catalogues: range of $\\alpha$ of the pairs above each boundary, of $\\gamma$ of those above 300 days, and of the growth $\\kappa$ of $p$ per unit of magnitude, which is zero in every kind but one. *No end*: the law of the article without an "
                 "end. *Ruptures*: the same, with aftershocks that start along a straight rupture. *No past*: the same law, drawn over twice the time, of which only the second half is kept. *Growing $p$*: a decay that is faster after larger events, as fitted to the "
                 "observed catalogue. *Places*: a law that ends at 300 days, and the finer background that changes in time of @tbl:control-patches. Calculated after the results were known", "old-synthetic",
                 ["Quantity", *WORLDS_OF.values()], rows, [45, *[25] * len(WORLDS_OF)])


def old_parts(folder, sets):
    """The laws of the old pairs in the parts of each observed catalogue and with other backgrounds."""
    path = folder / "added" / "old_checks.json"
    if not path.exists():
        raise ValueError("the checks of the laws of the old pairs are missing")
    found, seen, rows = read(path), read(folder / "added" / "old_parents.json"), []
    days = (10, 100, 300)
    for name in sets:
        one, whole = found["catalogues"][name], seen["catalogues"][name]["observed"]
        words = {"first part": "Until 2012", "second part": "Since 2012"} if name == "geonet-nz" else {"first part": "First half of the time", "second part": "Second half of the time"}
        words["all the years"] = "All the years"
        rows.append(group(f"{NAMES[name]}, $M$ ≥ {whole['smallest_magnitude']:g}", 8))
        for part, body in one["halves"].items():
            start = next(start for start in words if part.startswith(start))
            rows.append([words[start] + {"": "", " without the north-east": ", rest", " only the north-east": ", north-east"}[part[len(start):]], f"{body['events']:,}", f"{body['b_value']:.2f}", f"{body['complete']['alpha']:.2f}", *(of_old(body["forms"][f"own law after {d} days"]) for d in days),
                         f"{body['forms']['own law after 300 days']['alpha']:.2f}"])
        others = list(one.get("backgrounds", {}).values())
        if others:
            span = lambda x: f"{signed(min(x), 2).lstrip('+')}{'–' if min(x) > 0 else ' to '}{signed(max(x), 2).lstrip('+')}"                                    # noqa: E731
            rows.append([f"All, {len(others)} backgrounds", f"{whole['events']:,}", MISSING, span([body["complete"]["alpha"] for body in others]),
                         *(span([body["forms"][f"own law after {d} days"]["alpha of the old pairs"] for body in others]) for d in days), span([body["forms"]["own law after 300 days"]["alpha"] for body in others])])
    return table("The comparison of @tbl:old in parts of each catalogue, every one fitted as a catalogue of its own: events, b-value, $\\alpha$ of the complete law, $\\alpha$ of the pairs above 10, 100 and 300 days, "
                 "and of those below 300 days. The parts are those of @tbl:halves. *North-east*: the events of GeoNet north of 36.5° S or east of 180°; *rest*: the others. In two catalogues, the last row gives the range over the eight Gaussian backgrounds of the study and "
                 "two with a second scale (@tbl:scales). Calculated after the results were known; the border of the north-east was chosen after the result of the parts", "old-parts",
                 ["Events used", "Number", "b", "$\\alpha$", "Above 10", "Above 100", "Above 300", "Below 300"], rows, [38, 16, 11, 19, 22, 24, 24, 16],
                 ["An asterisk marks a fit that had not settled or that touched the edge of its range."])


def growing(folder, sets):
    """A decay that depends on the magnitude, and what the two wider forms gain on the later events."""
    path = folder / "added" / "old_parents.json"
    if not path.exists():
        raise ValueError("the laws of the old pairs are missing")
    found, rows = read(path)["catalogues"], []
    pm = lambda x, e, digits=0: f"{signed(x, digits)} ± {e:.{digits}f}"                                                                                                                                                          # noqa: E731
    for part in ("observed", "main"):
        for name in (name for name in sets if part in found[name]):
            body = found[name][part]
            one, tested = body["forms"]["growing p"], body["later"]["forms"]
            row = [f"{NAMES[name]}, $M$ ≥ {body['smallest_magnitude']:g}", pm(one["kappa"], one["error of kappa"], 3).lstrip("+"), signed(one["gain_on_the_fitted_events"], 0)]
            for label in ("growing p", "own law after 10 days", "own law after 300 days"):
                r = tested[label]
                row.append(f"{score(r['gain'], r['error'])} ({score(r['gain_by_place_and_time'], r['error_of_the_gain_by_place_and_time'])})")
            rows.append(row)
    return table("A decay that depends on the magnitude of the parent, $p_j$ = $p_0$ + $\\kappa m_j$: growth $\\kappa$ per unit of magnitude with its error, and gain of the log-likelihood of the fitted events over the complete law of the article. Then the gain on the "
                 "later events, with its dispersion, of this law and of two laws in which the pairs above 10 or 300 days have a law of their own, all of them fitted on the first 70 % of the time, against the law of the article; in brackets, with event scores S after scaling to the "
                 "number of events that occurred. Calculated after the results were known", "growing",
                 ["Catalogue", "$\\kappa$", "Fitted", "Later, growing $p$", "Later, above 10 days", "Later, above 300 days"], rows, [32, 26, 16, 34, 34, 34])


LEARNING = {"300 days, matched": "Ends at 300 days", "1000 days, matched": "Ends at 1000 days", "100 km, matched": "Ends at 100 km"}


def learned(folder, sets):
    """The test with later events when the background goes on learning from them."""
    path = folder / "added" / "updated_background.json"
    if not path.exists():
        raise ValueError("the test with a background that learns is missing")
    found, rows, pair = read(path), [], lambda one, a, b: score(one[a], one[b])                                                              # noqa: E731
    plain, placed = ("gain", "error"), ("gain_by_place_and_time", "error_of_the_gain_by_place_and_time")
    for name in sets:
        laws = found["catalogues"][name]["observed"]["laws"]
        rows.append(group(NAMES[name], 6))
        rows.append(["Complete law", MISSING, MISSING, MISSING, MISSING, score(laws['complete']['gain by learning'], laws['complete']['error of it'])])
        for label, words in LEARNING.items():
            row = laws[label]
            rows.append([words, *(pair(row[kind], *keys) for keys in (plain, placed) for kind in ("kept", "learned")), score(row['gain by learning'], row['error of it'])])
    return table("The later events with a background that is kept after the fit, as in the article, and with one that goes on learning from them. Gain of each law against the complete one, both with the same kind of background: as fitted, and with event scores S after scaling to the "
                 "number of events that occurred. Last column: what the learning adds to the log-likelihood of the law itself. Calculated after the results were known", "learned",
                 ["Law", "Kept", "Learning", "Kept, scaled", "Learning, scaled", "Added by learning"], rows, [40, 26, 26, 28, 28, 26])


def learned_synthetic(folder, sets):
    """The same comparison in synthetic catalogues, where the law is known."""
    path = folder / "added" / "updated_background.json"
    if not path.exists():
        raise ValueError("the test with a background that learns is missing")
    found, rows = read(path), []
    words = {"no end": "Law without an end", "ends at 300 days": "Law that ends at 300 days, background wide and constant", "changing": "Law that ends at 300 days, background wide and changing in time",
             "narrow": "Law that ends at 300 days, background narrow and constant", "narrow and changing": "Law that ends at 300 days, background narrow and changing in time"}
    for world, heading in words.items():
        rows.append(group(heading, 6))
        for name in sets:
            body = found["catalogues"][name]["worlds"][world]
            cells = []
            for kind in ("kept", "learned"):
                one = body["laws"]["300 days, matched"][kind]
                cells += [f"{signed(min(one['gain']), 0)} to {signed(max(one['gain']), 0)}", str(sum(a < -2 * b for a, b in zip(one["gain"], one["error"])))]
            rows.append([NAMES[name], str(body["catalogues"]), *cells])
    return table("The same comparison in synthetic catalogues, for the law that ends at 300 days: number of catalogues, range of its gain against the complete law, and number of catalogues in which it is below the band. In the first group this limit is false, in the "
                 "others it is the true one. The background has the neighbour and least width that the events of each catalogue chose. Calculated after the results were known", "learned-synthetic",
                 ["Made from", "Number", "Gain, kept", "Below, kept", "Gain, learning", "Below, learning"], rows, [32, 18, 36, 26, 36, 26])


def fitted(folder, sets):
    """The gain of the law that ends at 300 days on the events of the fit, in observed and in synthetic catalogues."""
    path, limit = folder / "added" / "fitted_gains.json", "300 days, matched"
    if not path.exists():
        raise ValueError("the gains on the events of the fit are missing")
    found, span = read(path)["catalogues"], lambda x: f"{signed(min(x), 0)} to {signed(max(x), 0)}"                                                                                                                  # noqa: E731
    rows = [["Observed, background chosen", *(signed(found[name]["observed"][limit], 0) for name in sets)],
            ["Observed, eight Gaussian backgrounds", *(span([row[limit] for version, row in found[name]["observed, other backgrounds"].items() if version != "even"]) for name in sets)],
            group("Synthetic, fitted with the smoothing of the background chosen for the observed catalogue", len(sets) + 1)]
    words = {"law without end": "Law without an end", "law that ends at 300 days": "Law that ends at 300 days", "law that ends at 300 days, background that changes in time": "The same, background that changes in time",
             "law that ends at 300 days, finer background": "The same, background finer than that of the fit", "law that ends at 300 days, finer background that changes in time": "The same, finer background that changes in time"}
    for kind, short_ in words.items():
        drawn = {len(found[name]["synthetic"][kind][limit]) for name in sets}
        assert len(drawn) == 1, (kind, drawn)
        rows.append([f"{short_} ({drawn.pop()} each)", *(span(found[name]["synthetic"][kind][limit]) for name in sets)])
    return table("Gain of the law that ends at 300 days, matched, over the complete law on the events to which both were fitted: difference of the log-likelihood, with ranges over the backgrounds or over the synthetic catalogues. Both laws have seven constants. "
                 "Calculated after the results were known", "fitted", ["Catalogues", *(NAMES[name] for name in sets)], rows, [60, 25, 25, 25, 25, 25])


def first_ends(folder, sets):
    """The comparison of the laws that end, with the first event of every epicentre."""
    found = read(folder / "added" / "first_ends.json")["catalogues"]
    labels = sorted(dict.fromkeys(label for name in sets for label in found[name]["laws"]), key=lambda label: (label.endswith("km"), float(label.split()[0])))
    rows = []
    for label in labels:
        row = [shown_end(label)]
        for name in sets:
            one = found[name]["laws"].get(label)
            row.append(MISSING if one is None else score(one["gain"], one["error"]) + ("" if one["sound"] else "*"))
        rows.append(row)
    days = lambda key: "; ".join(f"{NAMES[name]} {found[name][key] or 'none'}" for name in sets)                                                                                                                                     # noqa: E731
    return table("The laws of @tbl:ends-later fitted and tested with the first event of every epicentre instead of the largest one, a choice that depends only on the past: difference of the log-likelihood of the later events with its dispersion, against the law without "
                 "an end. These fits were added after the results were known", "first-ends", ["End", *(NAMES[name] for name in sets)], rows, [25] + [29] * len(sets),
                 [f"Shortest time limit, in days, from which on none is below the band: {days('shortest_end_not_rejected_days')}. The same with retrospective event scores S: "
                  f"{days('shortest_end_not_rejected_by_place_and_time_days')}."])


def scientific(x, digits=4):
    """9.0638 × 10^-6, in one line."""
    head, exponent = f"{x:.{digits}e}".split("e")
    return f"{head}\u00a0×\u00a0$10^{{{int(exponent)}}}$".replace("-", "\u2212") if int(exponent) else head.replace("-", "\u2212")


DETAILS = "<<details>>"                                                          # the text of online_resource_5_text.md, whose values the builder fills in


def details():
    return DETAILS + "\n"


def specification(folder):
    """What is needed to program the fits again, with a small example."""
    body = read(folder / "added" / "worked_example.json")
    small, turns = body["small_example"], body["fit_by_turns"]
    if max(small["largest_difference_from_the_program"].values()) >= 2e-7:
        raise ValueError("the text says that the differences are below 2e-7")
    wider = read(folder / "added" / "old_parents.json")["catalogues"].values()
    fits = [body[part] for body in wider for part in ("observed", "main") if part in body]
    equal = max(one["largest_difference_with_equal_laws"] for one in fits)
    if max(one["later"]["difference_from_the_program_of_the_study"] for one in fits) > 1e-3:
        raise ValueError("the wider laws do not score like the program of the study")
    of, whole, wide = small["complete"], small["limited"], max(body["widest_gaussians"].items(), key=lambda pair: pair[1]["widest_gaussian_km"])
    steps = lambda values, digits=4: ", ".join(scientific(x, digits) for x in values)                                                                                                                                              # noqa: E731
    minus = lambda x, digits: f"{x:.{digits}f}".replace("-", "\u2212")                                                                                                                                                                # noqa: E731
    slope = "; ".join(f"{name} {minus(value, 5)}" for name, value in zip(("ln $k_0$", "$\\alpha$", "ln $c$", "$p$", "ln $D$", "$\\gamma$", "ln $q$"), small["gradient"].values()))
    text = f"""# Specification of the fit, with a small example

This section, added after the results were known, gives what is needed to program the fits again. The symbols and the numbers of the equations are those of the article.

**Data.** Times are in days, from the first event of the fit to the last one. Epicentres are points on a sphere of radius $R_E$ = 6367.3 km, and $r_{{ij}}$ is the chord between two of them. A surface limit $\\ell$ below $\\pi R_E$ km is converted to a chord $2 R_E \\sin(\\ell / 2 R_E)$. Longer limits and equality cover the entire sphere. A pair is kept if its lag and its chord do not exceed the limits. The magnitudes $m_j$ count from the smallest one among the events of the fit.

**Constants.** The program works with ln $k_0$, $\\alpha$, ln $c$, $p$, ln $D$, $\\gamma$ and ln $q$, with $k_0$ in events per day, $c$ in days and $D$ in km. They may move within −12 to 9, −2 to 6, −14 to 4, 0.3 to 3, −9 to 8, −2 to 3 and −4 to 3. A complete fit starts from $k_0$ = 3, $\\alpha$ = 1.5, $c$ = 0.02, $p$ = 1.2, $D$ = 0.3, $\\gamma$ = 0.5 and $q$ = 0.8, with background probabilities of 0.5. The second start is $k_0$ = 0.5, $\\alpha$ = 1, $c$ = 0.1, $p$ = 1, $D$ = 2, $\\gamma$ = 0.2 and $q$ = 1.5, with probabilities of 0.2. A fit with a limit starts from the complete fit of the same events.

**Background.** The width $h_j$ of a Gaussian is the chord from event $j$ to its $k$-th nearest event, or the least width if that is larger. At the epicentre of event $i$ the background is the sum of Eq. 6 over the other events, divided by the length of the catalogue; the sum is never taken below $10^{{-30}}$ per km². $B$ is the sum of the probabilities. We take the integral over the sphere as 1. With chords it is $1 - \\exp(-2 R_E^2 / h_j^2)$. Among the five full-catalogue fits at their main magnitude thresholds with the selected smoothing, the widest Gaussian ({wide[1]['widest_gaussian_km']:,.0f} km in {NAMES[wide[0]]}) has a shortfall of about {scientific(wide[1]['part_missing'], 0)}.

The mass difference above concerns normalization only. To simulate background events, the program draws a planar Gaussian offset and uses its length as a great-circle arc. Equation 6 evaluates the kernel at the chord. Even when the generating centres, weights and widths are supplied in the controls, this kernel only approximates the generating density. We have not measured the effect of the distinction on the scores. For triggered offspring the simulated chord is converted to an arc before displacement.

**One turn.** (1) The background follows from the latest probabilities. (2) The law is fitted with that background held. In the first turn this is done by L-BFGS-B, with at most 40 iterations, or 6 if the fit starts from another one. In the next turns it is done by at most 12 Newton steps. The second derivatives are differences of the analytic gradient, with steps of $10^{{-3}}$ in each constant, made symmetric; an eigenvalue is replaced by its absolute value, or by $10^{{-4}}$ if that is larger. They are kept from one turn to the next and computed again after a step that leaves more than 0.3 of the largest slope. A step is shortened so that no constant moves by more than 0.3, and cut at the edges of the ranges. A constant at an edge whose slope points outwards is held. Before each step we stop if the largest absolute free slope per event is below 2 × $10^{{-6}}$. (3) The rates are computed again, and the probabilities are $\\varphi_i = \\mu_i / \\lambda_i$.

**End.** The fit has converged when, in one turn, no constant moved by $10^{{-3}}$ or more, the probabilities changed by less than $10^{{-6}}$ on average, and the largest absolute free slope per event at the last check was below 2 × $10^{{-5}}$. If all 12 steps are taken this check precedes the last step. An unconverged fit stops at the end of a turn once it has reached 1500 passes over the pairs.

**Later events.** For the test with later events the law and the background are fitted to the events of the first 70 % of the time, as a catalogue that ends there. The widths $h_j$ are computed among those events only, and the magnitudes still count from the smallest one of the whole catalogue. The fit is held fixed. The background at a later event is the sum of the Gaussians of the fitted part, weighted by its final probabilities and divided by its length. All earlier events can contribute aftershocks, including those observed during scoring. The integral of the conditional intensity in a block is $B$ times its duration divided by that of the fitted part, plus the increase in $\\sum_j N_j$ between its two borders. The first block begins at the end of the fitted part and the last one ends with the catalogue. For the choice of the background, the fitted part is the first half of the time and the events between 50 and 70 % are the later ones.

**Two wider laws.** In @tbl:old a pair with a lag above the boundary $L$ has the rate of Eq. 2 with constants of its own, $k_0'$, $\\alpha'$, $p'$, $D'$, $\\gamma'$ and $q'$; $c$ is common. The expected number of aftershocks of event $j$ below the boundary is that of Eq. 3 with $W = L$. Above it, if $\\tau_j > L$, it is $k_0' \\mathrm{{e}}^{{\\alpha' m_j}} c\\, [H'(\\tau_j / c) - H'(L / c)]\\, [1 - (1 + 4 R_E^2 / s_j'^2)^{{-q'}}]$, where $H'$ is $H$ with the exponent $p'$ and $s_j' = D' \\mathrm{{e}}^{{\\gamma' m_j}}$. The second law means nothing at a lag of zero. The program therefore works with ln $A$, where $A = k_0' (1 + 3L / c)^{{-p'}}$, instead of ln $k_0'$; ln $A$, $\\alpha'$, $p'$, ln $D'$, $\\gamma'$ and ln $q'$ may move within −60 to 20, −5 to 6, 0.02 to 4, −9 to 8, −2 to 3 and −4 to 3. In @tbl:growing the exponent is $p_j = p_0 + \\kappa m_j$, in the rate and in the integral, and $\\kappa$ may move within −1 to 1. Both fits start from the complete fit, with two equal laws or with $\\kappa$ = 0, which give the rates of Eq. 2 (largest relative difference {scientific(equal, 0) if equal else 0}). They go on by the turns above, except that Newton steps are used from the first turn on, that the least eigenvalue is $10^{{-6}}$, and that the limits for the end of the fit are 2 × $10^{{-3}}$ for the constants and 2 × $10^{{-6}}$ for the probabilities. The errors in the tables are the square roots of the diagonal of the inverse of the second derivatives with the background held; they do not contain the uncertainty of the background. A boundary longer than half of the catalogue is not used. For the test with later events the wider laws are fitted to the first 70 % of the time, like the others.

**Example.** @tbl:example gives every number of the likelihood for eight invented events and the first starting point, with Gaussians as wide as the {small['neighbour']}rd neighbour and at least {small['least_width_km']:g} km. They were computed with plain loops written from the equations. The program of the study gives the same with differences below 2 × $10^{{-7}}$, because the graphics card sums the background in single precision. @tbl:turns shows the turns of a whole fit, that of the SSN catalogue from magnitude {turns['smallest_magnitude']:g} on, whose events are in the repository.
"""
    events, rows = small["events"], []
    for k, event in enumerate(events):
        rows.append([str(k + 1), f"{event['day']:g}", f"{event['latitude']:g}", f"{event['longitude']:g}".replace("-", "\u2212"), f"{event['magnitude']:.1f}", f"{of['width_km'][k]:.3f}", scientific(of["background"][k]), scientific(of["rate"][k]),
                     f"{of['aftershocks'][k]:.5f}", f"{of['background_probability'][k]:.5f}" if of["background_probability"][k] > 1e-4 else scientific(of["background_probability"][k], 2)])
    example = table("Eight invented events with the constants of the first starting point and background probabilities of 0.5: width of the Gaussian, background and rate at the epicentre (per day and km²), expected number of direct aftershocks, and new "
                    "background probability", "example", ["Event", "Day", "Latitude", "Longitude", "$M$", "$h$ (km)", "Background $\\mu$", "Rate $\\lambda$", "$N$", "$\\varphi$"], rows, [11, 14, 15, 17, 9, 16, 26, 26, 17, 23],
                    [f"Sum of the expected aftershocks {sum(of['aftershocks']):.5f}, $B$ = {of['expected_background']:g}, log-likelihood {minus(of['log_likelihood'], 5)}. Its derivatives: {slope}. Background of the next turn: {steps(small['next_background'], 3)}. "
                     f"With limits of {small['limit_days']:g} days and {small['limit_km']:g} km the share lost ($\\Lambda$) is {100 * small['share_lost']:.3f} %, and the log-likelihood is {minus(whole['matched']['log_likelihood'], 5)} with the "
                     f"integral matched ({sum(whole['matched']['aftershocks']):.5f} aftershocks expected) and {minus(whole['whole integral']['log_likelihood'], 5)} with the whole integral."])
    rows = [[str(row["turn"]), f"{row['law']['k0']:.4f}", f"{row['law']['alpha']:.4f}", f"{row['law']['c']:.5f}", f"{row['law']['p']:.4f}", f"{row['law']['D']:.4f}", f"{row['law']['gamma']:.4f}", f"{row['law']['q']:.4f}", f"{100 * row['background_share']:.3f}",
             minus(row["log_likelihood"] - turns["turns"][-1]["log_likelihood"], 3).replace("\u22120.000", "0.000"), scientific(row["law_moved"], 1), scientific(row["probabilities_changed"], 1)] for row in turns["turns"]]
    followed = table(f"Turns of the complete fit of the SSN catalogue from magnitude {turns['smallest_magnitude']:g} on ({turns['events']:,} events in {turns['span_days']:,.2f} days, 3rd neighbour, at least 5 km; {turns['passes']} passes over the pairs): constants, background share, "
                     f"log-likelihood less that of the last turn (\u2212{-turns['turns'][-1]['log_likelihood']:,.3f}), largest change of a constant and mean change of the probabilities", "turns",
                     ["Turn", "$k_0$", "$\\alpha$", "$c$ (days)", "$p$", "$D$ (km)", "$\\gamma$", "$q$", "Share", "Log-lik.", "Moved", "Changed"], rows, [11.5, 13, 13, 16.3, 13, 13, 13, 13, 13, 14.6, 18.3, 18.3])
    return "\n".join((text, example, followed))


PROGRAMS = """
etas, 4.1.0, commit a644aae | distance: a multiple of the rupture length, 100 in every example; none in time | whole plane, whole period
EarthquakeNPP, commit 26d1804, reference fits with etas 3.0.0 | the same, 100 in its ten configurations | whole plane, whole period
petai, commit 056f91f | the same, 50 in its example | whole plane, whole period
HIST-PPM, V3 of 2021 | distance: 2 × (1.67 × $10^{0.5M - 2}$ + 33.3) km in the files that come with it; the manual advises 4 or 8 instead of 2 for a more accurate estimate | study region, whole period
etas_toolkit, commit dd14fe1 | 120 km and 500 days by default | whole plane, whole period
ETASanisotropic, commit 01ee9f9 | distance and time, given by the user; the manual advises 1 to 5 rupture lengths and 100 to 365 days | ends at the limit
ETAS for R, 0.7.2, commit 53b8fe0 | none | study region, whole period
etasFLP, 2.4.0, commit f5c060b | none | study region, whole period
bayesianETAS, 2.0.1, commit b0193f4 | none | whole plane, whole period
SPDE-ETAS, commit 6858e6f | none | whole plane, whole period
TorchSTPP, commit 31b8919 | none | study region, or the whole plane as an option
"""


def programs():
    return table("Programs for the triggering model in space and time whose source code or manual we read on 23 December 2026: which pairs they leave out and where the integral of the law ends. We ran none of them, and the list is not complete", "programs",
                 ["Program and version", "Limit on the pairs", "Integral of the law"], [line.split(" | ") for line in PROGRAMS.strip().split("\n")], [52, 74, 48],
                 ["The commits are those of these repositories of https://github.com: lmizrahi/etas, ss15859/EarthquakeNPP, lmizrahi/petai, nisarg3176/etas_toolkit, ChrGrimm/ETASanisotropic, jalilian/ETAS, "
                  "cran/etasFLP, cran/bayesianETAS, sofiane-T-rahmani/SPDE-ETAS and LingfeiGe-UCAS/TorchSTPP. HIST-PPM comes with its manual [@ogata2021]."]).replace("---:|", "---|")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--development", action="store_true")
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--draft", action="store_true", help="leave out the tables whose results are missing")
    options = parser.parse_args()
    sys.path.insert(0, str(options.model / "experiments"))
    import common
    import run
    folder, sets = options.model / "results", common.EXTERNAL
    if options.development:
        folder, sets = folder / "development", common.DEVELOPMENT
    sets = {name: floors for name, floors in sets.items() if not options.only or name in options.only}
    few = ["100 km, matched", "300 days, matched", "300 days, whole", "100 lengths, whole"]
    labels = {name: sorted((path.stem for path in (folder / "limits" / f"{name}-{main_of(floors)}").glob("*.json") if path.stem != "complete"),
                           key=ORDER.index) for name, floors in sets.items()}
    tables = [(verdicts, folder, sets), (choices, folder, sets), (complete, folder, sets), (constants, folder, sets)]
    tables += [(limits, folder, name, main_of(floors), labels[name]) for name, floors in sets.items()]
    tables += [(limits, folder, name, floor, few) for name, floors in sets.items() for floor in floors if floor != main_of(floors)]
    tables += [(by_size, folder, sets, [label for label in few if label != "300 days, whole"]), (backgrounds, folder, sets, few), (later, folder, sets), (others, folder, sets), (synthetic, folder, sets, run.WORLDS, run.SEEDS), (errors, folder, run.WORLDS, sets, run.SEEDS)]
    if not options.development:
        tables += [(chosen_backgrounds, folder), (like_for_like, folder), (ends, folder, sets, True), (ends_by_place, folder, sets), (ends, folder, sets, False),
                   (ends_known, folder, sets, "without end", "has no end"), (ends_known, folder, sets, "that ends", "ends at 300 days and 100 km"),
                   (later_parts, folder, sets), (terms, folder, sets), (blocks, folder, sets), (worst, folder, sets), (finer, folder), (other_models, folder), (chance, folder, sets), (control, folder, sets, "law that ends at 300 days"), (control, folder, sets, "law without end"), (more, folder), (changing, folder, sets, "control_local"), (changing, folder, sets, "control_patches"), (closeness, folder, sets), (two_scales, folder, sets), (learned, folder, sets), (learned_synthetic, folder, sets), (fitted, folder, sets), (before_after, folder, sets), (before_largest, folder, sets), (before_distance, folder, sets), (before_choices, folder, sets), (old_pairs, folder, sets), (old_synthetic, folder, sets), (old_parts, folder, sets), (growing, folder, sets), (windows, folder, sets), (region, folder, sets), (halves, folder, sets), (first_of_repeats, folder, sets), (first_ends, folder, sets),
                   (strict, folder), (both, folder, sets), (checks, folder, sets), (programs,), (score_grid, folder, sets), (score_changes, folder, sets), (calibration_values.dependence_table, table, options.model), (calibration_values.calibration_table, table, options.model), (calibration_values.bias_table, table, options.model), (calibration_values.sources_table, table, options.model), (calibration_values.regional_table, table, options.model), (details,), (specification, folder),
                   (calibration_values.geonet_table, table, options.model), (zone_values.zones, table, options.model),
                   (zone_values.refits, table, options.model, common.SMOOTHINGS), (zone_values.duration, table, options.model)]
    parts = [HEAD]
    for make, *arguments in tables:
        try:
            parts.append(make(*arguments))
        except (AttributeError, KeyError, StopIteration, TypeError, ValueError):
            if not options.draft:
                raise
            print("left out:", make.__name__)
    parts[0] = parts[0].replace("GUIDE", guide(parts))
    text = commas("\n".join(parts)).replace(DETAILS, (pathlib.Path(__file__).resolve().parents[1] / "online_resource_5_text.md").read_text(encoding="utf-8"))
    options.out.write_text(text, encoding="utf-8", newline="\n")
    print(sum(part.startswith("Table:") for part in parts), "tables")


if __name__ == "__main__":
    main()
