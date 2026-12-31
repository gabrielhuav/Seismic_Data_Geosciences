"""Values and tables of the additional calculations from 28 December 2026 onwards, including the HS2011 and GeoNet catalogue checks.
Used by model_values.py, collect_values.py and model_tables.py.

    cost.<catalogue>.complete|limited, cost.regional.<which>.least|most      log-likelihood lost by the number of events that a law expects (300 days, matched)
    dep.<G|S|F>.<20|10|5|ar1>.days|below|within|above|times.least|most       catalogues below the band at 300 days; positions of the 116 comparisons; loss over dispersion
    dep.<G|S|F>.same; dep.G.5.t.names                                        comparisons with one position in the three partitions; catalogues beyond Student's 2.78 with 5 blocks
    cal.<catalogue>.<ends|endless>.<G|S|F>.<20|10|5>.below|of|low|high|all.low|all.high     draws below the band, exact 95 % interval and the one that holds for the ten cells (%)
    cal.<catalogue>.<ends|endless>.gain.least|gain.most|scatter|1000.below|1000.of        range of G at 300 days, its scatter over the dispersion, draws below the band at 1000 days
    cal.<catalogue>.<ends|endless>.<complete|limited>.error|error.least|error.most          error of the background share with the smoothing chosen (%, mean and range)
    cal.<catalogue>.<G|S|F>.separation[.low|.high]; cal.<catalogue>.reach.<ends|endless>    separation of the two laws; draws with a G at or below the observed one
    re.*                                                                     HS2011 with and without the events coded as regional
    re.<all|le|re>.counterparts|matched|total                                per cent, numerator and denominator for the same HS2011 to GC2025 comparison
    geo.<main|core|extra>.*                                                  GeoNet with the main selection, without the north-east or with two extra event types
    domain.*, types.*, choice.<catalogue>.margin                             see the programs that write those files"""
import json
from datetime import date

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


def score_diagnostics(values, model):
    """Descriptive checks made after seeing the results, for Online Resource 5."""
    body = read(model / "results" / "added" / "score_diagnostics.json")
    later = read(model / "results" / "added" / "count_geometry.json")["GeoNet split at 2012-01-01 UTC"]["since"]
    for key in ("after", "before"):
        values["diag.pooled." + key] = str(later[key])
    audit = read(model / "results" / "added" / "code_review.json")["catalogues"]
    lost = {name: audit[name]["simultaneous"]["among_the_ten_nearest"] for name in SETS}
    if any(n for k, n in lost.items() if k not in ("scsn-hs2011", "scsn-gc2025")):
        raise ValueError("check simultaneous candidates")
    values["diag.ties.hs"] = str(lost["scsn-hs2011"])
    values["diag.ties.gc"] = str(lost["scsn-gc2025"])
    controls = body["stationary"]
    varying = body["varying"]
    if len(controls) != 10 or len(varying) != 10 or set(body["best"]) != set(SETS):
        raise ValueError("unexpected score diagnostic groups")

    def span(key, numbers, digits):
        numbers = list(numbers)
        values["diag." + key] = f"{min(numbers):.{digits}f} to {max(numbers):.{digits}f}"

    span("loss", (-v for v in body["best"].values()), 0)
    span("scatter", (r["300 days, matched"] for r in controls.values()), 1)
    span("rise", (r["rise_sd"] for r in controls.values()), 1)
    span("endless", (v for k, r in controls.items() if k.endswith("law without end") for v in r["ratio_range"]), 2)
    span("ends", (v for k, r in controls.items() if k.endswith("ends at 300 days") for v in r["ratio_range"]), 2)
    span("varying", (v for k, r in varying.items() if not k.startswith("comcat-") for v in r["ratio_range"]), 2)
    for law, key in (("ends at 300 days", "ends"), ("has no end", "endless")):
        cell = varying["comcat-global / " + law]
        values["diag.comcat." + key] = f"{cell['scatter']:.1f}"
        if set(cell["by_choice"]) != {"3 neighbours", "5 neighbours"}:
            raise ValueError("unexpected ComCat smoothings")
        for neighbour in ("3", "5"):
            _, g = cell["by_choice"][neighbour + " neighbours"]
            values[f"diag.{key}.{neighbour}"] = f"{g:.0f}".replace("-", "−")
    more = body["comcat_extension"]
    values["diag.mean"] = f"{more['mean']:.2f}".replace("-", "−")
    values["diag.sd"] = f"{more['sd']:.2f}"
    values["diag.below"] = str(more["n_below"])


def collect(values, model):
    """``model`` is research/triggering_limits."""
    score_diagnostics(values, model)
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
    coded_regional(values, model)
    geonet_values(values, model)
    calibration(values, calibration_body(model), read(model / "calibration" / "results" / "sources.json"), read(model / "calibration" / "results" / "offsets.json"), observed_rise(model), block_lengths(model))


def coded_regional(values, model):
    """re.*: scsn-hs2011 with and without the events coded as regional (added/regional_events.py)."""
    body = read(model / "results" / "added" / "regional_events.json")
    if not body:
        return
    for key, name in (("hs", "scsn-hs2011"), ("gc", "scsn-gc2025")):
        seen = body["codes"][name]["events"]["2.5"]
        values[f"re.{key}.events"], values[f"re.{key}.all"], values[f"re.{key}.percent"] = f"{seen['re']:,}", f"{sum(seen.values()):,}", f"{100 * seen['re'] / sum(seen.values()):.1f}"
    codes = body["codes"]["scsn-hs2011"]
    values["re.latitude"], values["re.longitude"] = f"{codes['re']['median_latitude']:.1f}", f"{-codes['re']['median_longitude']:.1f}"
    for code in ("le", "re"):
        values[f"re.{code}.mode"], values[f"re.{code}.threshold"] = f"{codes[code]['mode']:.1f}", f"{codes[code]['mode'] + 0.2:.1f}"
    matches = body["counterparts_in_scsn_gc2025"]
    rule = matches["criteria"]
    if (rule["smallest_magnitude_in_both"], rule["seconds"], rule["kilometres"]) != (2.5, 2, 10):
        raise ValueError("The HS2011 to GC2025 counterpart criteria have changed")
    for field in ("events", "with_a_counterpart"):
        if matches["all"][field] != matches["le"][field] + matches["re"][field]:
            raise ValueError(f"Inconsistent HS2011 counterpart counts for {field}")
    for code in ("all", "le", "re"):
        row = matches[code]
        matched, total = row["with_a_counterpart"], row["events"]
        values[f"re.{code}.counterparts"] = f"{100 * matched / total:.0f}"
        values[f"re.{code}.matched"], values[f"re.{code}.total"] = f"{matched:,}", f"{total:,}"
    apart = body["largest_main_events"]
    if set(apart["shared"]) != {"le"} or set(apart["only_in_hs2011"]) != {"re"}:
        raise ValueError("the largest events of HS2011 that GC2025 lacks are not just the regional ones")
    values["re.largest.only"] = {5: "five"}[apart["only_in_hs2011"]["re"]]
    moved, loss, later = [], [], []
    for key, which in (("with", "every event"), ("without", "without regional events")):
        one = body[which]
        if not (one["fits"]["complete"]["converged"] and one["later"]["sound"] and all(row["sound"] for row in one["later"]["limits"].values())):
            raise ValueError("unsound fit")
        values[f"re.{key}.share"] = f"{100 * one['fits']['complete']['background_share']:.1f}"
        gain = one["later"]["limits"][MAIN]["G"]
        loss.append(-gain["total"])
        later.append(one["later"]["later_events"])
        values[f"re.{key}.loss"] = f"{loss[-1]:,.0f}"
        values[f"re.{key}.times"] = f"{loss[-1] / gain['dispersion']:.1f}"
        for limit in ("100 km", "300 days", "1000 days"):
            values[f"re.{key}.{limit}"] = signed(one["fits"][f"{limit}, matched"]["change_percent"], 1)
        moved.append({(limit, score): row[score]["position"] for limit, row in one["later"]["limits"].items() for score in "GSF"})
    if not (loss[0] > loss[1] > 0 and later[0] > later[1] > 0):
        raise ValueError("the comparison of HS2011 losses and later events has changed")
    values["re.loss.fall"] = f"{100 * (1 - loss[1] / loss[0]):.0f}"
    values["re.later.fall"] = f"{100 * (1 - later[1] / later[0]):.1f}"
    if body["every event"]["smoothing"] != body["without regional events"]["smoothing"]:
        raise ValueError("another smoothing was chosen")
    differ = [key for key in moved[0] if moved[0][key] != moved[1][key]]
    if differ != [("1000 days, matched", "F")] or (moved[0][differ[0]], moved[1][differ[0]]) != ("below", "within"):
        raise ValueError("the text on the positions without the regional events no longer holds")


def regional_table(table, model):
    """The main results of HS2011 with and without the events coded as regional."""
    body = read(model / "results" / "added" / "regional_events.json")
    both, rows = [body["every event"], body["without regional events"]], []
    add = lambda label, show: rows.append([label, *(show(one) for one in both)])                                                            # noqa: E731
    gain = lambda row: f"{signed(row['total'], 1)} \u00b1 {row['dispersion']:.1f}, {row['position']}"                                          # noqa: E731
    mean = lambda row: f"{signed(row['mean'], 2)} \u00b1 {row['error']:.2f} ({row['events']})"                                                # noqa: E731
    rows.append(group("Triggering model, whole catalogue", 3))
    add("Events of the fit", lambda one: f"{one['events']:,}")
    add("Smoothing chosen", lambda one: one["smoothing"])
    add("Background share of the complete fit (%)", lambda one: f"{100 * one['fits']['complete']['background_share']:.1f}")
    for label in ("100 km, matched", "300 days, matched", "1000 days, matched", "300 days, whole"):
        add(f"Change by {label} (%)", lambda one, label=label: signed(one["fits"][label]["change_percent"], 1))
    rows.append(group("Later events, 20 blocks: gain, dispersion and position", 3))
    add("Later events", lambda one: f"{one['later']['later_events']:,}")
    add("Intensity integral of the complete law over their number", lambda one: f"{one['later']['integral_of_the_complete_law'] / one['later']['later_events']:.2f}")
    for label in ("100 km", "300 days", "1000 days"):
        for score in "GSF":
            add(f"{label}, {score}", lambda one, label=label, score=score: gain(one["later"]["limits"][f"{label}, matched"][score]))
    rows.append(group("Nearest neighbour", 3))
    add("Events without a strong link (%)", lambda one: f"{100 * one['nearest_neighbour']['share_without_a_strong_link']:.1f}")
    for label in ("100 km", "300 days"):
        add(f"Change of their number by {label} (%)", lambda one, label=label: signed(one["nearest_neighbour"]["limits"][f"{label}, matched"]["change_percent"], 1))
        add(f"Strong links changed by {label} (%)", lambda one, label=label: f"{100 * one['nearest_neighbour']['limits'][f'{label}, matched']['strong_links_changed']:.1f}")
    rows.append(group("Count before and after, 300 to 1000 days: asymmetry and main events", 3))
    add("Main events of all sizes", lambda one: mean(one["count_300_to_1000_days"]["1.5"]))
    add("The largest ones", lambda one: mean(one["count_300_to_1000_days"]["3"]))
    return table("HS2011 at $M$ ≥ 2.5 with every event, as in the main analysis, and without the events coded as regional. Calculated on 29 December 2026, after the main results were known", "regional-events",
                 ["Quantity", "Every event", "Without regional events"], rows, [80, 47, 47],
                 ["The programs and the choice of the smoothing are those of the other tables, and the first column gives their results again. The position is that against the band of two dispersions. The threshold of the strong links was fitted again. "
                  "The 200 synthetic catalogues of @tbl:calibration-scores were drawn from the fits with every event and were not repeated."])


GEONET_CASES = {"main": "every event", "core": "without the north-east", "extra": "with the two extra types"}
GEONET_MATCHED = ("100 km, matched", MAIN, "1000 days, matched")


def geonet_results(model):
    """Check the positions from the unrounded blocks before using them in the article or the table."""
    body = read(model / "results" / "added" / "geonet_sensitivity.json")
    if not body:
        raise ValueError("missing GeoNet sensitivity results")
    if (body["catalogue"], body["smallest_magnitude"], body["depth_limit_km"]) != ("geonet-nz", 3, 70):
        raise ValueError("the GeoNet selection has changed")
    cases = {key: body[name] for key, name in GEONET_CASES.items()}
    outside, other = "outside of network interest", "other"
    main, core, extra = cases.values()
    if (main["events"] - core["events"] != main["north_east"] or core["north_east"] != 0
            or extra["events"] - main["events"] != extra["event_types"][outside] + extra["event_types"][other]):
        raise ValueError("the GeoNet selections no longer reproduce the stated event counts")
    if len({(case["first_utc"], case["last_utc"]) for case in cases.values()}) != 1:
        raise ValueError("the GeoNet fits no longer cover the same period")
    positions = {}
    for key, case in cases.items():
        later = case["later"]
        counts = np.array(later["events_by_block"])
        if counts.shape != (20,) or counts.sum() != later["later_events"] or later["later_events"] + later["first_events"] != case["events"]:
            raise ValueError(f"invalid GeoNet block counts in {key}")
        if not case["selection"][case["smoothing"]]["sound"] or not later["sound"] or not all(case["fits"][label]["sound"] for label in ("complete", *GEONET_MATCHED, "300 days, whole")):
            raise ValueError(f"unsound GeoNet fit in {key}")
        for label in GEONET_MATCHED:
            rule = later["limits"][label]
            if not rule["sound"]:
                raise ValueError(f"unsound GeoNet scoring fit in {key}, {label}")
            for score in "GSF":
                row = rule[score]
                blocks = np.array(row["blocks"])
                if blocks.shape != (20,) or not np.allclose([blocks.sum(), blocks.std(ddof=1) * np.sqrt(20)],
                                                          [row["total"], row["dispersion"]], rtol=0, atol=1e-8):
                    raise ValueError(f"inconsistent GeoNet blocks in {key}, {label}, {score}")
                value, width = row["total"], 2 * row["dispersion"]
                if not np.isfinite([value, width]).all() or width < 0:
                    raise ValueError(f"invalid GeoNet score in {key}, {label}, {score}")
                where = "below" if value < -width else "above" if value > width else "within"
                if where != row["position"] or where != positions.setdefault((label, score), where):
                    raise ValueError(f"check the GeoNet band positions in {key}, {label}, {score}")
    return date.fromisoformat(body["local_date"]), cases


def geonet_values(values, model):
    """The three selections at the main GeoNet threshold, and the differences in their sizes."""
    if not (model / "results" / "added" / "geonet_sensitivity.json").exists():
        return
    _, cases = geonet_results(model)
    for key, case in cases.items():
        complete = case["fits"]["complete"]
        values[f"geo.{key}.events"] = f"{case['events']:,}"
        values[f"geo.{key}.later"] = f"{case['later']['later_events']:,}"
        values[f"geo.{key}.alpha"] = f"{complete['law']['alpha']:.2f}"
        values[f"geo.{key}.share"] = f"{100 * complete['background_share']:.1f}"
        for label in GEONET_MATCHED:
            limit = label.split(",")[0]
            values[f"geo.{key}.{limit}"] = signed(case["fits"][label]["change_percent"], 1)
    main = cases["main"]["events"]
    removed = main - cases["core"]["events"]
    values["geo.ne.events"] = f"{removed:,}"
    values["geo.ne.percent"] = f"{100 * removed / main:.1f}"
    values["geo.extra.added"] = f"{cases['extra']['events'] - main:,}"


def geonet_table(table, model):
    """ETAS only. Nineteen rows so that the three selections and the nine band comparisons stay on the same page."""
    when, cases = geonet_results(model)
    rows = []

    def add(label, show):
        rows.append([label, *(show(case) for case in cases.values())])

    def score_cell(row):
        return f"{signed(row['total'], 1)} ± {row['dispersion']:.1f}, {row['position']}"

    add("Events of the fit", lambda one: f"{one['events']:,}")
    add("Smoothing chosen", lambda one: one["smoothing"])
    add(r"Complete fit, $\alpha$, $q$, $\gamma$", lambda one: ", ".join(f"{one['fits']['complete']['law'][k]:.2f}" for k in ("alpha", "q", "gamma")))
    add("Complete background share (%)", lambda one: f"{100 * one['fits']['complete']['background_share']:.1f}")
    for label in (*GEONET_MATCHED, "300 days, whole"):
        add(f"Change by {label} (%)", lambda one, label=label: signed(one["fits"][label]["change_percent"], 1))
    add("Later events", lambda one: f"{one['later']['later_events']:,}")
    add("Integral per later event", lambda one: f"{one['later']['integral_of_the_complete_law'] / one['later']['later_events']:.2f}")
    for label in GEONET_MATCHED:
        for score in "GSF":
            add(f"{label.split(',')[0]}, {score}", lambda one, label=label, score=score: score_cell(one["later"]["limits"][label][score]))
    caption = (f"GeoNet triggering model at $M$ ≥ 3.0, depth up to 70 km. Exploratory fits on {when.day} {when:%B %Y} (local date), after the main results were known. "
               "Each change is relative to the complete fit of the same selection")
    extra = cases["extra"]["event_types"]
    notes = ["The main selection keeps records classified as earthquakes or left untyped. The second column of results removes the north-east of @tbl:old-parts "
             f"(north of 36.5° S or east of 180°). The third adds {extra['outside of network interest']:,} records coded “outside of network interest” and {extra['other']:,} coded “other” to the main selection. "
             "These counts retain the largest event at each epicentre. All three selections span the same period. We selected the smoothing anew for each as in @tbl:choices.",
             "The integral is that of the complete law over the last 30 % of the time divided by the event count in that interval. "
             "The last nine rows give the matched limits, with each score ± its dispersion over 20 blocks and its position relative to the band of two dispersions. "
             "All nine positions were unchanged in both variants. The nearest-neighbour analysis and simulations were not repeated."]
    return "# Sensitivity to event selection in GeoNet\n\n" + table(caption, "geonet-sensitivity", ["Quantity", "Main selection", "Without north-east", "Two types added"], rows, [51, 41, 41, 41], notes)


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
        rows.append([f"Intensity integral, {words}", *(f"{seen[name][f'expected_{which}']:,.0f}" for name in SETS)])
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
    return table("The law that ends at 300 days, matched, against the complete law on the later events, with four ways to treat the dependence between blocks. The *cost of the count* is $X-N-N\\ln(X/N)$ for integrated conditional intensity $X$ along the observed history and $N$ "
                 "observed events. The gain G is that of S or F plus the first cost minus the second. Calculated after the results were known", "dependence", ["Quantity", *SETS.values()], rows, [54, 24, 24, 24, 24, 24],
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
                 "proportion in per cent. Under the first law the limit of 300 days is true, and under the second one it is false. Planned on 28 December 2026, after the main results were known", "calibration-scores",
                 ["Quantity", *SETS.values()], rows, [50, 25, 25, 25, 25, 25],
                 ["*Separation*: probability that a draw with a true limit scores higher than one without a limit (ties count half), with a bootstrap interval. At 0.5 neither law tends to rank higher. *Scatter*: standard deviation of the gain between "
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
