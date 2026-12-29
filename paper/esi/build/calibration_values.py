"""Values and tables of the work of 28 December 2026: the simulations under two laws (research/triggering_limits/calibration), the dependence between blocks, the cost of the count,
the domain of the two programs of the index and the types of magnitude. Used by model_values.py, collect_values.py and model_tables.py.

    cost.<catalogue>.complete|limited, cost.regional.<which>.least|most      log-likelihood lost by the number of events that a law expects (300 days, matched)
    dep.<G|S|F>.<20|10|5|ar1>.days|below|within|above|times.least|most       catalogues below the band at 300 days; positions of the 116 comparisons; loss over dispersion
    dep.<G|S|F>.same; dep.G.5.t.names                                        comparisons with one position in the three partitions; catalogues beyond Student's 2.78 with 5 blocks
    cal.<catalogue>.<ends|endless>.<G|S|F>.<20|10|5>.below|of|low|high|all.low|all.high     draws below the band, exact 95 % interval and the one that holds for the ten cells (%)
    cal.<catalogue>.<ends|endless>.gain.least|gain.most|scatter|1000.below|1000.of        range of G at 300 days, its scatter over the dispersion, draws below the band at 1000 days
    cal.<catalogue>.<ends|endless>.<complete|limited>.error|error.least|error.most          error of the background share with the smoothing chosen (%, mean and range)
    cal.<catalogue>.<G|S|F>.separation[.low|.high]; cal.<catalogue>.reach.<ends|endless>    separation of the two laws; draws with a G at or below the observed one
    domain.*, types.*, choice.<catalogue>.margin                             see the programs that write those files"""
import json

import numpy as np

LAWS = {"ends": "ends at 300 days", "endless": "has no end"}
WHERE = {"below": "below the band", "within": "within the band", "above": "above the band"}
SETS = {"scsn-hs2011": "HS2011", "scsn-gc2025": "GC2025", "scedc-qtm": "QTM", "comcat-global": "ComCat", "geonet-nz": "GeoNet"}
MAIN = "300 days, matched"
STUDENT = 2.7764451051977987                                                    # two-sided 5 %, four degrees of freedom


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def signed(x, digits=0):
    text = f"{x:+,.{digits}f}"
    return (text if float(text.replace(",", "")) else text[1:]).replace("-", "\u2212")


def percent(pair):
    return tuple(f"{100 * x:.0f}" if x in (0, 1) else f"{100 * x:.1f}" for x in pair)


def collect(values, model):
    """``model`` is research/triggering_limits."""
    results = model / "results"
    for name in SETS:
        found = read(results / "choice" / f"{name}.json")
        scores = sorted((row["later_log_likelihood"] for row in found["smoothings"].values() if row.get("later_log_likelihood") is not None), reverse=True)
        values[f"choice.{name}.margin"] = f"{scores[0] - scores[1]:.0f}"
    dependence = read(model / "calibration" / "results" / "dependence.json")
    if dependence:
        cost = {name: dependence["observed"][name]["300 days"]["number_cost"] for name in SETS}
        for which in ("complete", "limited"):
            for name in SETS:
                values[f"cost.{name}.{which}"] = f"{cost[name][which]:,.0f}"
            regional = [cost[name][which] for name in SETS if name != "comcat-global"]
            values[f"cost.regional.{which}.least"], values[f"cost.regional.{which}.most"] = f"{min(regional):,.0f}", f"{max(regional):,.0f}"
        for score in "GSF":
            for way in ("20", "10", "5", "ar1"):
                counted = dependence["counts"][f"{score}, {way}"]
                values[f"dep.{score}.{way}.days"] = str(len(counted["300 days"]))
                for key, words in WHERE.items():
                    values[f"dep.{score}.{way}.{key}"] = str(counted["all"][words])
                rows = [dependence["observed"][name]["300 days"][score] for name in SETS]
                times = [-row["20"]["total"] / row[way]["spread"] for row in rows]
                values[f"dep.{score}.{way}.times.least"], values[f"dep.{score}.{way}.times.most"] = f"{min(times):.1f}", f"{max(times):.1f}"
            values[f"dep.{score}.same"] = str(dependence["counts"][f"{score}, same place with 20, 10 and 5"])
        beyond = [words for name, words in SETS.items() if -(row := dependence["observed"][name]["300 days"]["G"]["5"])["total"] / row["spread"] > STUDENT]
        values["dep.G.5.t.names"] = " and ".join([", ".join(beyond[:-1]), beyond[-1]] if len(beyond) > 1 else beyond)
    types = read(results / "added" / "magnitude_types.json")
    if types:
        body = types["catalogues"]["comcat-global"]
        kinds = {"mb": ("mb",), "mw": tuple(key for key in body["types"] if key.lower().startswith("mw"))}
        share = lambda row, keys: 100 * sum(row.get(key, 0) for key in keys) / sum(row.values())                                          # noqa: E731
        for key, names in kinds.items():
            values[f"types.comcat-global.{key}"] = f"{share(body['types'], names):.0f}"
        values["types.comcat-global.other"] = f"{100 - share(body['types'], kinds['mb'] + kinds['mw']):.0f}"
        decades = {}
        for year, row in body["by_year"].items():
            for key, count in row.items():
                decades.setdefault(year[:3], {}).setdefault(key, 0)
                decades[year[:3]][key] += count
        x = [share(row, ("mb",)) for row in decades.values()]
        values["types.comcat-global.mb.least"], values["types.comcat-global.mb.most"] = f"{min(x):.0f}", f"{max(x):.0f}"
    calibration(values, calibration_body(model), read(model / "calibration" / "results" / "sources.json"), read(model / "calibration" / "results" / "offsets.json"), observed_rise(model), block_lengths(model))


def domain(values, exact):
    """``exact`` is research/exact_parent_search."""
    body = read(exact / "results" / "added" / "domain_checks.json")
    if body:
        if any(sum(row[program][1:]) for row in body["cases"].values() for program in ("python", "javascript")):
            raise ValueError("the index differs from the definition in a small catalogue")
        if body["parents_with_an_infinite_power"]:
            raise ValueError("a parent was found with an infinite floor power")
        values["domain.catalogues"], values["domain.events"] = str(body["distinct_catalogues"]), f"{body['events_of_the_distinct_catalogues']:,}"
        values["domain.comparisons"] = str(sum(row["comparisons"] for row in body["cases"].values()))
        values["domain.searches"] = f"{sum(row['python'][0] for row in body['cases'].values()):,}"


def block_lengths(model):
    """Days and gain G of the 20 blocks of later events, for the law that ends at 300 days."""
    found = read(model / "results" / "added" / "later_blocks.json")["catalogues"]
    return {name: (found[name]["days_of_the_blocks"], found[name]["laws"]["300 days, matched; with its limit"]["gain_by_block"]) for name in SETS}


def observed_rise(model):
    """Rise of the background share by the matched limit of 300 days in the observed catalogues, in per cent."""
    return {name: read(model / "results" / "added" / "two_scales" / f"{name}, observed.json")["shares"]["one scale"]["limits"][MAIN]["change_percent"] for name in SETS}


def calibration_body(model):
    """summary.json with the errors of bias.json: the sealed summary.py lost those with the smoothing chosen (see calibration/bias.py)."""
    folder = model / "calibration" / "results"
    body, errors = read(folder / "summary.json"), read(folder / "bias.json")
    if body:
        for name, laws in errors.items():
            for law, row in laws.items():
                body["catalogues"][name]["laws"][law]["bias"] = row
    return body


def calibration(values, body, sources, offsets, observed, lengths):
    if not body:
        return
    found = body["catalogues"]
    total = failed = excluded = 0
    for name in SETS:
        for law, words in LAWS.items():
            cell, start = found[name]["laws"][words], f"cal.{name}.{law}"
            test = cell["tests"][MAIN]
            total, failed, excluded = total + test["requested"], failed + test["failed"], excluded + test["not_sound"]
            for score in "GSF":
                for blocks, part in test["scores"][score]["partitions"].items():
                    row, key = part[WHERE["below"]], f"{start}.{score}.{blocks}"
                    values[f"{key}.below"], values[f"{key}.of"] = str(row["count"]), str(test["valid"])
                    values[f"{key}.low"], values[f"{key}.high"] = percent(row["interval_95"])
                    values[f"{key}.all.low"], values[f"{key}.all.high"] = percent(row["interval_simultaneous"])
            for which in ("complete", "limited"):
                error = cell["bias"]["chosen"][f"error_of_the_{which}_fit_percent"]
                values[f"{start}.{which}.error"], values[f"{start}.{which}.error.least"], values[f"{start}.{which}.error.most"] = (signed(error[key], 1) for key in ("mean", "least", "most"))
        for score in "GSF":
            row = found[name]["comparison"][score]
            values[f"cal.{name}.{score}.separation"] = f"{row['separation']:.2f}"
            values[f"cal.{name}.{score}.separation.low"], values[f"cal.{name}.{score}.separation.high"] = (f"{x:.2f}" for x in row["interval_95"])
        for law, words in LAWS.items():
            values[f"cal.{name}.reach.{law}"] = " of ".join(map(str, found[name]["comparison"]["G"]["simulated_at_or_below_observed"][words]))
    values["cal.catalogues"], values["cal.failed"], values["cal.excluded"] = str(total), str(failed), str(excluded)
    for law, words in LAWS.items():
        shares = [found[name]["laws"][words]["tests"][MAIN]["scores"]["G"]["partitions"]["20"][WHERE["below"]] for name in SETS]
        values[f"cal.{law}.above5"] = str(sum(row["interval_simultaneous"][0] > 0.05 for row in shares))
        x = [100 * row["with_failures_out"] for row in shares]
        values[f"cal.{law}.least"], values[f"cal.{law}.most"] = f"{min(x):.0f}", f"{max(x):.0f}"
        for which in ("complete", "limited"):
            x = [found[name]["laws"][words]["bias"]["chosen"][f"error_of_the_{which}_fit_percent"]["mean"] for name in SETS]
            values[f"cal.{law}.{which}.least"], values[f"cal.{law}.{which}.most"] = signed(min(x), 1), signed(max(x), 1)
        for name in SETS:
            test = found[name]["laws"][words]["tests"][MAIN]["scores"]["G"]
            values[f"cal.{name}.{law}.gain.least"], values[f"cal.{name}.{law}.gain.most"] = signed(min(test["totals"])), signed(max(test["totals"]))
            longer = found[name]["laws"][words]["tests"]["1000 days, matched"]
            values[f"cal.{name}.{law}.1000.below"], values[f"cal.{name}.{law}.1000.of"] = str(longer["scores"]["G"]["partitions"]["20"][WHERE["below"]]["count"]), str(longer["valid"])
            values[f"cal.{name}.{law}.scatter"] = f"{test['partitions']['20']['sd_between_catalogues_over_mean_spread']:.1f}"
    ratios = [found[name]["laws"][words]["tests"][MAIN]["scores"]["G"]["partitions"]["20"]["sd_between_catalogues_over_mean_spread"] for name in SETS for words in LAWS.values()]
    values["cal.scatter.least"], values["cal.scatter.most"], values["cal.scatter.below"] = f"{min(ratios):.1f}", f"{max(ratios):.1f}", str(sum(x < 1 for x in ratios))
    for name in SETS:
        for law, words in LAWS.items():
            values[f"cal.{name}.{law}.width"] = f"{sources[name][words]['width_in_time_years']:.0f}"
    regional = [name for name in SETS if name != "comcat-global"]
    size = lambda name, law, which: abs(found[name]["laws"][LAWS[law]]["bias"]["chosen"][f"error_of_the_{which}_fit_percent"]["mean"])               # noqa: E731
    every = [found[name]["laws"][words]["bias"]["chosen"]["error_of_the_complete_fit_percent"]["mean"] for name in SETS for words in LAWS.values()]
    closer = [name for name in SETS if size(name, "endless", "limited") < size(name, "endless", "complete")]
    if max(every) >= 0 or closer != ["scsn-hs2011", "scedc-qtm", "geonet-nz"]:
        raise ValueError("the text on the errors of the complete fit no longer holds")
    values["cal.complete.size.least"], values["cal.complete.size.most"] = f"{-max(every):.1f}", f"{-min(every):.1f}"
    values["cal.closer.count"] = {3: "three"}[len(closer)]
    values["cal.blocks.days.least"], values["cal.blocks.days.most"] = f"{min(min(x[0]) for x in lengths.values()):.1f}", f"{max(max(x[0]) for x in lengths.values()):.0f}"
    link = {name: float(np.corrcoef(*x)[0, 1]) for name, x in lengths.items()}
    values["cal.blocks.length.least"], values["cal.blocks.length.most"] = (signed(f(link[name] for name in regional if name != "scedc-qtm"), 2) for f in (min, max))
    values["cal.blocks.length.comcat"] = signed(link["comcat-global"], 2)
    values["cal.blocks.length.qtm"] = signed(link["scedc-qtm"], 2)
    outside = [name for name in SETS if all(observed[name] < offsets[name][words]["rise_of_the_share_percent"]["least"] for words in LAWS.values())]
    if outside != regional:
        raise ValueError("the observed rise is not below all the draws in the four regional catalogues")
    values["cal.rise.outside"] = str(len(outside))
    values["cal.rise.observed.least"], values["cal.rise.observed.most"] = (f"{f(observed[name] for name in regional):.1f}" for f in (min, max))
    left = {(name, law): offsets[name][words]["autocorrelation_after_the_mean_profile"] for name in SETS for law, words in LAWS.items()}
    small = [x for x in left.values() if abs(x) < 0.15]
    values["cal.residual.small"], values["cal.residual.most"] = str(len(small)), f"{max(small):.2f}"
    values["cal.residual.qtm"] = f"{left['scedc-qtm', 'ends']:.2f}"
    values["cal.residual.comcat.ends"], values["cal.residual.comcat.endless"] = f"{left['comcat-global', 'ends']:.2f}", f"{left['comcat-global', 'endless']:.2f}"
    level = [offsets[name][LAWS[law]]["autocorrelation_after_the_mean_profile_and_the_level_of_each_draw"] for name, law in (("scedc-qtm", "ends"), ("comcat-global", "ends"), ("comcat-global", "endless"))]
    values["cal.level.size"] = f"{max(map(abs, level)):.2f}"
    raw = [offsets[name][words]["autocorrelation_around_the_mean_of_each_draw"] for name in SETS for law, words in LAWS.items() if abs(left[name, law]) < 0.15]
    values["cal.raw.least"], values["cal.raw.most"] = f"{min(raw):.2f}", f"{max(raw):.2f}"
    times = {name: -offsets[name][LAWS["ends"]]["mean_gain"] / offsets[name][LAWS["ends"]]["sd_between_draws"] for name in SETS}
    values["cal.offset.qtm"] = f"{times.pop('scedc-qtm'):.1f}"
    values["cal.offset.least"], values["cal.offset.most"] = f"{min(times.values()):.0f}", f"{max(times.values()):.0f}"
    groups = sources["scedc-qtm"][LAWS["ends"]]["by_smoothing_chosen"]
    if set(groups) != {"5 neighbours, at least 0.25 km", "5 neighbours, at least 1 km"}:
        raise ValueError("other smoothings were chosen in QTM")
    for key, words in (("fine", "5 neighbours, at least 0.25 km"), ("coarse", "5 neighbours, at least 1 km")):
        one = groups[words]
        values[f"cal.qtm.{key}.catalogues"], values[f"cal.qtm.{key}.gain"] = str(one["catalogues"]), signed(one["gain"]["mean"])
        values[f"cal.qtm.{key}.ratio"] = f"{one['gain']['sd'] / one['dispersion']['mean']:.1f}"
        values[f"cal.qtm.{key}.complete"], values[f"cal.qtm.{key}.limited"] = signed(one["error_complete"]["mean"], 1), signed(one["error_limited"]["mean"], 1)
    x = [found[name]["comparison"]["G"]["separation"] for name in SETS]
    values["cal.separation.least"], values["cal.separation.most"] = f"{min(x):.2f}", f"{max(x):.2f}"


def group(words, columns):
    return [f"*{words}*", *("" for _ in range(columns - 1))]


def dependence_table(table, model):
    """Loss over dispersion at 300 days, by score and by the treatment of the dependence between blocks."""
    body = read(model / "calibration" / "results" / "dependence.json")
    rows, seen = [], {name: body["observed"][name]["300 days"] for name in SETS}
    rows.append(["Later events", *(f"{seen[name]['events']:,.0f}" for name in SETS)])
    for which, words in (("complete", "complete law"), ("limited", "law that ends")):
        rows.append([f"Expected, {words}", *(f"{seen[name][f'expected_{which}']:,.0f}" for name in SETS)])
    for which, words in (("complete", "complete law"), ("limited", "law that ends")):
        rows.append([f"Cost of the count, {words}", *(f"{seen[name]['number_cost'][which]:,.1f}" for name in SETS)])
    names = {"G": "G, fitted rates", "S": "S, event scores after scaling", "F": "F, block likelihood after scaling"}
    for score, words in names.items():
        rows.append(group(words, 6))
        rows.append(["Gain", *(signed(seen[name][score]["20"]["total"], 1) for name in SETS)])
        for way, label in (("20", "20 blocks"), ("10", "10 blocks"), ("5", "5 blocks"), ("ar1", "20 blocks, correlated")):
            rows.append([f"Over the dispersion, {label}", *(signed(seen[name][score]["20"]["total"] / seen[name][score][way]["spread"], 2) for name in SETS)])
        rows.append(["Autocorrelation, one block and two", *("; ".join(signed(x, 2) for x in seen[name][score]["autocorrelation"]) for name in SETS)])
        counts = {way: body["counts"][f"{score}, {way}"]["all"] for way in ("20", "10", "5", "ar1")}
        rows.append(group("All 116 comparisons, below, within and above the band: " + "; ".join(f"{label} {', '.join(str(counts[way][where]) for where in WHERE.values())}"
                                                                                               for way, label in (("20", "20 blocks"), ("10", "10"), ("5", "5"), ("ar1", "correlated"))), 6))
    return table("The law that ends at 300 days, matched, against the complete law on the later events, with four ways to treat the dependence between blocks. The *cost of the count* is $X-N-N\\ln(X/N)$ for a law that expects $X$ events when $N$ "
                 "occurred. The gain G is that of S or F plus the first cost minus the second. Calculated after the results were known", "dependence", ["Quantity", *SETS.values()], rows, [54, 24, 24, 24, 24, 24],
                 ["*Correlated*: the dispersion of 20 blocks multiplied by $\\sqrt{(1+r)/(1-r)}$, the factor for a long first-order autoregressive series, with the autocorrelation $r$ observed at one block, if positive. The autocorrelation is divided by the sum of squares of the 20 "
                  "blocks around their common mean; @tbl:parts gives the same coefficient. It mixes a trend of the expected gain with dependence, so that the enlarged dispersion is a sensitivity calculation. The 116 comparisons are the 13 time limits (nine in QTM) and 11 distances of @tbl:ends-later. "
                  "They share events, reference and catalogue, and no correction was made for their number."])


def calibration_table(table, model):
    """The draws below the band for the three scores and partitions and the other limits, with the separation of the two laws."""
    body, rows = calibration_body(model), []
    found = body["catalogues"]
    for law, words in LAWS.items():
        rows.append(group(f"Law that {words}" if law == "ends" else "Law without an end", 6))
        tests = {name: found[name]["laws"][words]["tests"] for name in SETS}
        rows.append(["Catalogues: drawn, failed, excluded", *(", ".join(str(tests[name][MAIN][key]) for key in ("requested", "failed", "not_sound")) for name in SETS)])
        for score in "GSF":
            for blocks in ("20", "10", "5"):
                cells = []
                for name in SETS:
                    row = tests[name][MAIN]["scores"][score]["partitions"][blocks][WHERE["below"]]
                    cells.append(f"{row['count']} ({' to '.join(percent(row['interval_95']))})")
                rows.append([f"300 days, {score}, {blocks} blocks", *cells])
        for limit in ("1000 days, matched", "100 km, matched"):
            rows.append([f"{limit.split(',')[0]}, G, 20 blocks", *(f"{(row := tests[name][limit])['scores']['G']['partitions']['20'][WHERE['below']]['count']} of {row['valid']}" for name in SETS)])
        rows.append(["Gain G at 300 days, range", *(f"{signed(min(x))} to {signed(max(x))}" for x in (tests[name][MAIN]["scores"]["G"]["totals"] for name in SETS))])
        rows.append(["Scatter of G over its mean dispersion, 20; 10; 5 blocks", *("; ".join(f"{tests[name][MAIN]['scores']['G']['partitions'][b]['sd_between_catalogues_over_mean_spread']:.1f}" for b in ("20", "10", "5")) for name in SETS)])
        rows.append(["Autocorrelation of G, one block, mean", *(signed(tests[name][MAIN]["scores"]["G"]["autocorrelation_lag_1"]["mean"], 2) for name in SETS)])
    rows.append(group("The two laws compared", 6))
    for score in "GSF":
        rows.append([f"Separation, {score}", *(f"{(one := found[name]['comparison'][score])['separation']:.2f} ({one['interval_95'][0]:.2f} to {one['interval_95'][1]:.2f})" for name in SETS)])
    rows.append(["Observed gain G", *(signed(found[name]["comparison"]["G"]["observed"]) for name in SETS)])
    for law, words in LAWS.items():
        rows.append([f"G at or below the observed one, law that {words}" if law == "ends" else "The same, law without an end",
                     *(" of ".join(map(str, found[name]["comparison"]["G"]["simulated_at_or_below_observed"][words])) for name in SETS)])
    return table("The later-event score under two laws, with a background of narrow sources that change in time. For each catalogue and score, number of synthetic catalogues in which the law that ends falls below the band, with the exact 95 % interval of the "
                 "proportion in per cent. Under the first law the limit of 300 days is true, and under the second one it is false. Planned on 28 December 2026, after all the other results were known", "calibration-scores",
                 ["Quantity", *SETS.values()], rows, [50, 25, 25, 25, 25, 25],
                 ["*Separation*: probability that the score is higher in a catalogue whose law ends than in one whose law does not, with a bootstrap interval; one half means that the score does not tell the two laws apart. *Scatter*: standard deviation of the gain between "
                  "catalogues over the mean dispersion from blocks; it would be near one if the blocks measured the uncertainty of the gain. The laws, constants and background come from the observed catalogue, so that the last two rows are no $p$-values. A limit of "
                  "1000 days leaves out no true pair under the first law, although it is not the generating law, and is false under the second one; one of 100 km is false under both, because neither law ends in space. Their positions for S and F are in the file calibration/results/summary.json. The interval that holds for "
                  f"the ten cells of G with 20 blocks at once is {' to '.join(percent(found['scsn-hs2011']['laws'][LAWS['ends']]['tests'][MAIN]['scores']['G']['partitions']['20'][WHERE['below']]['interval_simultaneous']))} % in each of them."])


def sources_table(table, model):
    """The ten models from which the catalogues were drawn."""
    body, rows = read(model / "calibration" / "results" / "sources.json"), []
    names = (("k0", "Factor $k_0$ (1/day)", 2), ("alpha", "Growth of the number, $\\alpha$", 2), ("c", "Constant $c$ (days)", 4), ("p", "Exponent $p$ in time", 3), ("D", "Reach $D$ (km)", 3), ("gamma", "Growth of the reach, $\\gamma$", 2), ("q", "Exponent $q$ with distance", 2))
    for law, words in LAWS.items():
        cells = [body[name][words] for name in SETS]
        rows.append(group(f"Law that {words}" if law == "ends" else "Law without an end", 6))
        rows += [[label, *(f"{cell['constants'][key]:.{digits}f}" for cell in cells)] for key, label, digits in names]
        rows.append(["Background share of the fit (%)", *(f"{100 * cell['fitted_background_share']:.1f}" for cell in cells)])
        rows.append(["True share of the draws, mean (%)", *(f"{100 * cell['true_share_of_the_draws']:.1f}" for cell in cells)])
        rows.append(["Width in time chosen (years)", *(f"{cell['width_in_time_years']:.0f}" for cell in cells)])
        for years in ("2", "5", "10"):
            rows.append([f"Log-likelihood, {years} years, less the best", *(signed(cell["log_likelihood_by_width"][years] - max(cell["log_likelihood_by_width"].values())) for cell in cells)])
        rows.append(["Factor of the widths in space", *(f"{cell['width_in_space']:g}" for cell in cells)])
    return table("The ten models from which the catalogues of @tbl:calibration-scores were drawn, each fitted to the whole observed catalogue. The symbols are those of Eq. 2 of the article. The Gaussians in space were multiplied by the factor of the last row "
                 "after the fit", "calibration-sources", ["Quantity", *SETS.values()], rows, [54, 24, 24, 24, 24, 24],
                 ["The width in time is the best of three. In ComCat a background constant in time fits better than any of them (@tbl:control-local). The files are in calibration/results/sources of research/triggering_limits, with the background probability of each event."])


def bias_table(table, model):
    """Errors of the background share against the known truth."""
    body, rows = calibration_body(model), []
    show = lambda row, scale=1, digits=1, sign=signed: f"{sign(scale * row['mean'], digits)} ({sign(scale * row['least'], digits)} to {sign(scale * row['most'], digits)})"                                  # noqa: E731
    plain = lambda x, digits: f"{x:.{digits}f}"                                                                                             # noqa: E731
    observed = observed_rise(model)
    rows.append(["Observed catalogue: change by 300 days", *(signed(observed[name], 1) for name in SETS)])
    for law, words in LAWS.items():
        cells = {name: body["catalogues"][name]["laws"][words]["bias"] for name in SETS}
        rows.append(group(f"Law that {words}" if law == "ends" else "Law without an end", 6))
        rows.append(["The events chose the smoothing of the source", *(f"{cells[name]['smoothing_of_the_source_chosen']} of {len(cells[name]['smoothings_chosen'])}" for name in SETS)])
        for which, label in (("chosen", "smoothing chosen"), ("right", "smoothing of the source")):
            for key, start in (("error_of_the_complete_fit_percent", "Error, complete fit"), ("error_of_the_limited_fit_percent", "Error, 300 days"), ("change_by_the_limit_percent", "Change by 300 days")):
                rows.append([f"{start}, {label}", *(show(cells[name][which][key]) for name in SETS)])
        for key, start in (("right_origin_complete", "Right origins, complete fit"), ("right_origin_limited", "Right origins, 300 days")):
            rows.append([f"{start}, smoothing chosen", *(show(cells[name]["chosen"][key], 100, 1, plain) for name in SETS)])
    return table("The background share in the synthetic catalogues of @tbl:calibration-scores against the known truth, in per cent of the true share: mean and range over the catalogues with valid fits to the whole period. *Change* is that of the limited fit against the "
                 "complete one, the only quantity that an observed catalogue gives. *Right origins*: events, in per cent, whose most probable origin is the true one", "calibration-bias",
                 ["Quantity", *SETS.values()], rows, [44, 26, 26, 26, 26, 26],
                 ["*Smoothing of the source*: the neighbour and least width of the background from which the sources were made, before they were narrowed. No background of the list is as narrow as the sources, so that an error remains even with that smoothing."])
