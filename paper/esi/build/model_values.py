"""Values of the triggering model for the manuscript, from the results of research/triggering_limits. Used by collect_values.py.

    model.<catalogue>.<smallest magnitude or main>.share|events|years|left_out|seconds|minutes|passes|p|c|alpha       complete fit
                                                                       halves (events of each half of the time), within.300 and within.3650
                                                                       (direct aftershocks per event within so many days), within.ever (the same in
                                                                       infinite time), decade (how many fewer with every tenfold increase of the lag, %)
    model.<catalogue>.<smallest magnitude or main>.<limit>.<measure>   change (signed, %), size (without sign), points, same (%), lost (%), own (%),
                                                                       predicted (signed, %), shapes (signed, %), restored (signed, %), gain, pairs,
                                                                       lost.below 5 ... lost.7 or more (%, by magnitude of the source),
                                                                       mark (the footnote letter b if the fit cannot carry a verdict, else nothing),
                                                                       shapes_over_predicted (%), moved (events that change side, two figures), own_over_lost
                                                                       (%, what the limited fit sees of the share lost)
    mass.<catalogue>.<100 km or 300 days>.mean|renormalized             mean excluded parent probability and relative change in background share at fixed rates (%)
    model.<catalogue>.main.<100 km or 300 days>, matched.share         background share after the matched refit (%)
    background.<catalogue>.<version>.share|<limit>                     every background: share (%) and change (signed, %); .chosen: its name
    gaussians.<catalogue>.<limit>.least|most[.size]                    change by the limit (%): smallest and largest one over the eight Gaussian backgrounds
    choice.<catalogue>.<version>                                       later log-likelihood below that of the chosen background
    later.<catalogue>.<limit>[ without].gain|size|error|errors|times|per_thousand    later events against the complete law, each law with its own limit or without one;
                                                                       .logs|saved[.size]: the two terms of the gain, the change of the sum of the log rates and the events that
                                                                       the law does not expect; .worst|rest[.size]: the first term of the one per cent of the events with the
                                                                       largest losses and that of the others; .worst_of_logs: the former in per cent of the first term
    later.<catalogue>.300 days, matched.lower[.fine]|median|trimmed    later events with a lower rate under the limited law (%, whole or one decimal), median
                                                                       log rate ratio and sum after removing floor(n/20) events from each end of the ordered ratios
    later.<catalogue>.300 days, matched.tail|without_losses             events removed per tail and sum when only the lower tail is removed
    later.<catalogue>.300 days, matched.crossover[.percent]             losses removed in descending order of size until the sum first becomes positive (events and %)
    later.but.scsn-hs2011.300 days, matched.trimmed.smallest|largest   range of the trimmed sum outside HS2011
    ratio.<catalogue>.least|most                                       measured change by 300 days over the predicted one, over the Gaussian backgrounds
    rough.<catalogue>.300|1000[.times]                                 share lost of the formula without a fit (%), and over that of the complete law
    later.others.300 days, matched.least|most                          loss by 300 days with the other seven Gaussian backgrounds, over the five catalogues
    later.<catalogue>.<version>.300 days, matched.gain                 the same with another background, against the complete law with that background
    others.<catalogue>.<change>[.<limit>]                              other changes of the data and of the model (signed, %); .share of the complete fit (%)
    known.<fine or smooth>.<endless or ends>.<right or wrong>.<limit>.error|miss|right|change|least|most     synthetic catalogues: mean error (signed, %),
                                                                       mean error without sign, right origins (%), change by the limit (mean, smallest, largest)
    known.<...>.<limit>.least.size|most.size|miss_most|fall_least|fall_most     the same key: least and most without sign; largest mean error without sign of
                                                                       the synthetic catalogues made from one catalogue; fall of the right origins against
                                                                       the complete fit (points), likewise
    known.from.<catalogue>.<endless or ends>.<limit>.least|most        the same for the synthetic catalogues made from one catalogue, whatever the background and
                                                                       the one of the fit: smallest and largest change by the limit (%, without sign when all rise)
    same.main.least                                                    events that keep their most probable origin with 100 km, 300 days or 1000 days (%, rounded down)
    span.<key>.smallest|largest|most                                   over the catalogues, for every key above with a catalogue in it
    regional.<key>.smallest|largest|most                               the same without the global catalogue
    largest.events|minutes|share|passes;  rule.<rule>.supported|regions|catalogues;  rules.all|supported     rules of the protocol, and how many are supported;
                                                                       rule.<rule>.<catalogue>.<1, 2...>[.fine]: the numbers that decide it
    california.5 km.300 days, matched.least|most                       change by 300 days in southern California with the five backgrounds of at least 5 km (%)
    strict.events|share|<limit>                                        the stricter version of QTM, added after the freeze
    worst.<catalogue>.old|old_of_all|magnitude|metres|km|days          the later events that 300 days predict worst, added after the freeze: most probable
                                                                       origin older than the limit (%, among them and among all), and what it is (medians)
    every.<limit>.least|most[.size]                                    change by a limit (%) over every fit with a background that varies in space: magnitudes,
                                                                       backgrounds, other changes and stricter QTM; .same.least: least part of equal origins
    known.all.<endless or ends>.<limit>.least|most                     mean errors without sign: smallest and largest over the two backgrounds, fitted right or wrong;
                                                                       .change.least|most: change by the limit over all the fits (%, without sign when all rise)
    known.too_high.<endless or ends>                                   synthetic catalogues whose share is too high in the complete fit with the right background
    signs.<endless or ends>.<limit>.negative|positive|fits             sign of the gain of the likelihood by a matched limit in the synthetic catalogues
    known.spread.<limit>                                               largest difference between the errors of the three catalogues of one model (points)
    match.<catalogue>.<fine or smooth>.<endless or ends>.gain.least|most    gain of the likelihood by the end at 300 days and 100 km in the synthetic catalogues
    gaussians.<catalogue>.<limit>.factor                               largest change over the smallest one, over the eight Gaussian backgrounds
    others.but.scedc-qtm.gain.least|most                               loss of the likelihood by 300 days in the fitted events, in the four catalogues but QTM
  added after the freeze (section 9 of the protocol), each one from its file in results/added:
    blocks.<catalogue>.<limit>.place|place_error|number|error|times|expected|neighbours     a gain on later events split in two: by place and time (with its error) and by
                                                                       the number of events; error from ten blocks, and size of the gain over it; expected later events;
                                                                       correlation of the gains of neighbouring blocks
    match.<catalogue>.<fine or smooth>.observed|ends.least|ends.most|endless.least|endless.most|gain     change by the end at 300 days and 100 km with one background:
                                                                       observed catalogue and the three synthetic ones of each law (%); observed log-likelihood gain
    chosen.<fine or smooth>.right|apart|apart_most                     synthetic catalogues whose right background was chosen, of 30; mean and largest distance of
                                                                       the share from that with the right one (%)
    shared.percent|events;  reach.<catalogue>.metres                   events of HS2011 also in GC2025; distance at which a small old event equals the background
    finer.<catalogue>.<version>.gain|share|<limit>                     backgrounds finer than those of the list; finer.<catalogue>.<limit>.least|most: all of them
    other.<catalogue>.<form>.gain|share|<limit>|<limit>.same|alpha     other forms of the model: "alpha" fixed, "local 2|5|10" background that changes in time
    chance.<catalogue>.<endless or ends>.<limit>[.size|spread|top|bottom|apart]    change by a limit in catalogues drawn from the complete fit or from the law that ends
                                                                       at 300 days: mean, spread (standard deviation), largest, smallest, and distance of the observed
                                                                       change from the mean in spreads; .error[.spread]: error of the share in the complete fit
    windows.<catalogue>.count|days|out|share|<limit>[.size|same]       without the days after large events: windows, their days, events in them (%), share, changes
    windows|region.moved.<limit>            largest difference, in points, between the change by a limit in that check and in the fits of the article
    region.<catalogue>.share|against|same|<limit>|<end>.later[_error]|best     integrals inside the region: share, change against the integral over the sphere, changes by
                                                                       the limits, later events for the laws that end, and the distance that predicts them best
    local.regional.<limit>.least|most;  local.regional.gain.least|most  a background that changes in time from place to place, over its three widths and the
                                                                       four regional catalogues: change by the limit (%, without sign), and gain
    end.<catalogue>.<end>.gain|change|later|later_error                laws that end at each lag or distance of a list
    settled.<catalogue>.days|length                                    first end in time from which on the share is less than 1 % away from that of the complete
                                                                       fit, and in per cent of the length of the catalogue; settled.length.least|most;
                                                                       settled.others.least|most: without QTM, which lasts ten years
    best.<catalogue>.<days or km>.<later or fitted>[.gain|.error]      the end that predicts the later events best, and the one that fits the catalogue best;
                                                                       best.regional.<days or km>.<end, gain, change or same>.least|most, best.regional.years.*:
                                                                       the first one, without ComCat
    found.<endless or ends>.<days or km>.catalogues|right|largest_gain synthetic catalogues: how many have their largest likelihood with the end from which they
                                                                       were drawn, and the largest gain of the likelihood by any end
    apart.<catalogue>.limits;  apart.inside|edge                       the program written apart: limits compared; largest difference of a change (points)
    both.<catalogue>.share;  both.<catalogue>.<nearest or model>.<limit>[.size|same]    the same limits for both definitions on the same events: events without a
                                                                       strong link (%), change of the share of events without a parent (%), events with the same origin (%);
                                                                       both.<catalogue>.nearest.<limit>.links: strong links that get another parent (%)
    end.<catalogue>.<end>.place|place_error|number;  best.<catalogue>.<days or km>.later.place|place_error|place_times     gain of a law that ends on later
                                                                       events, by place and time and by the number of events
    kept.<catalogue>.days;  kept_by_place.<catalogue>.days             shortest end in time from which on later events reject none (or "none"), with the whole gain or
                                                                       with the one by place and time; kept.regional.days.least|most without the global catalogue
    part.<catalogue>.<first or second>.<limit>;  parts.<limit>.least|most|largest;  parts.all|lose|rejected     every catalogue in two parts: change by a limit (%), and
                                                                       parts in which the law that ends at 300 days loses, and loses more than twice the error
    first.moved|same_background|rejected;  first.<catalogue>.before|removed  the first event of every epicentre instead of the largest: largest difference of a change
                                                                       (points), catalogues with the same background chosen and that reject the end at 300 days
    first_ends.<catalogue>.days|place.days                             as kept.* and kept_by_place.*, with the first event of every epicentre
    fitted.<catalogue or group>.<kind>.<limit>.least|most[.size]|of|negative|positive     gain of a law that ends on the events of the fit; kind: observed, versions (the eight
                                                                       Gaussian backgrounds), endless, ends, moving, patchy.constant, patchy.changing (synthetic catalogues)
    patchy.<constant or changing>.*                                    as moving.*, for a background that is finer than that of the fits, constant in time or changing
    near.*, scales.*, old.*, kappa.*, tested.*, before.*               see nearness, scales, old_parents and before_after
    moving.<catalogue, regional, california, long or all>.<limit>.raw|placed.*     the control whose background changes in time from place to place: .rejected|favoured|of|beyond as in control.*,
                                                                       .low|high exact interval of the proportion rejected; moving.<...>.error|rise.<limit>|excess.least|most
    law.<limit or complete>.<constant>.least|most                      a constant of the law in the fits with that limit: smallest and largest one among the five catalogues;
                                                                       .change.least|most, .size.least|most: change against the complete fit (%, with and without sign)
    more.draws|of|cost.least|cost.most;  more.<chosen, right or known>.<limit>.<raw or placed>.rejected|low|high|least|most[.size]|beyond     the control of ComCat with 100
                                                                       catalogues whose law ends at 300 days: catalogues that reject the limit, exact 95 % interval of
                                                                       their proportion (%), smallest and largest gain, and catalogues that lose as much as the observed one;
                                                                       cost: units that the true limit gains with the true background and not with one smoothed like it
"""
import json

import block_scores
import calibration_values
import mass_values
import score_table_revision
import zone_values
import math
import re
import statistics

SHORT = {"5 neighbours, at least 0.25 km": "5 from 0.25 km", "5 neighbours, at least 1 km": "5 from 1 km", "5 neighbours, at least 2 km": "5 from 2 km", "3 neighbours": "3",
         "5 neighbours": "5", "10 neighbours": "10", "20 neighbours": "20", "40 neighbours": "40", "even": "even"}

SHOWN = {key: f"{short.split()[0]}{'rd' if short == '3' else 'th'}, {short.split()[2] if 'from' in short else 5} km" for key, short in SHORT.items() if key != "even"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def commas(text):
    """The numbers of a text with one rule: no comma in four digits, a comma from 10,000 on."""
    return re.sub(r"(?<![\d,.])(\d),(\d{3})(?!\d|,\d)", r"\1\2", text)


def whole_number(n):
    return commas(f"{n:,}")


def signed(x, digits=1):
    text = f"{abs(x):,.{digits}f}"
    return text if float(text.replace(",", "")) == 0 else ("+" if x > 0 else "\u2212") + text


def interval(k, n):
    """Exact 95 % interval of a proportion, in per cent (Clopper and Pearson)."""
    from scipy.stats import beta
    return tuple(f"{100 * x:.1f}" if x else "0" for x in ((0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)), (1.0 if k == n else beta.ppf(0.975, k + 1, n - k))))


def together(folder):
    """The synthetic catalogues made from ComCat whose law ends at 300 days: the 20 of the first control and those that were drawn later. For every background of the fit and every limit,
    the gains and their errors."""
    name, world = "comcat-global", "law that ends at 300 days"
    first, known, later = (read(folder / f"{part}.json") for part in ("control", "control_known", "control_more"))
    if not (first and known and later):
        return None
    old, new, found = {**first["catalogues"][name][world], "with the true background": known["catalogues"][name][world]}, later["catalogues"][name][world], {}
    for which in ("with the background chosen", "with the right background", "with the true background"):
        for limit in ("300 days", "1000 days", "3000 days", "10000 days", "100 km"):
            if any(f"{limit}, matched" not in body[which] for body in (old, new)):
                continue
            found[which, limit] = {part: list(zip(*(old[which][f"{limit}, matched"][key] + new[which][f"{limit}, matched"][key] for key in keys)))
                                   for part, keys in {"raw": ("gain", "error"), "placed": ("gain_by_place_and_time", "error_of_the_gain_by_place_and_time")}.items()}
    return found


def added(values, folder, put):
    """What was calculated after the freeze; every file may be missing."""
    for name, body in (read(folder / "later_blocks.json") or {"catalogues": {}})["catalogues"].items():
        for label, row in body["laws"].items():
            limit, use = label.split("; ")
            key = f"blocks.{name}.{limit}"
            put(name, f"{key}.place", row["gain_by_place_and_time"], signed(row["gain_by_place_and_time"], 0))
            put(name, f"{key}.place.size", abs(row["gain_by_place_and_time"]), f"{abs(row['gain_by_place_and_time']):,.0f}")
            put(name, f"{key}.place_error", row["error_of_the_gain_by_place_and_time"], f"{row['error_of_the_gain_by_place_and_time']:.0f}")
            if row["error_of_the_gain_by_place_and_time"]:
                times = abs(row["gain_by_place_and_time"]) / row["error_of_the_gain_by_place_and_time"]
                put(name, f"{key}.place_times", times, f"{times:.1f}")
                values[f"{key}.place_times.fine"] = f"{times:.2f}"
            put(name, f"{key}.number", row["gain_by_the_number_of_events"], signed(row["gain_by_the_number_of_events"], 0))
            put(name, f"{key}.error", row["error_from_10_blocks"], f"{row['error_from_10_blocks']:.0f}")
            put(name, f"{key}.expected", row["expected_later_events"], f"{row['expected_later_events']:,.0f}")
            if row["correlation_of_neighbouring_blocks"] is not None:
                put(name, f"{key}.neighbours", row["correlation_of_neighbouring_blocks"], signed(row["correlation_of_neighbouring_blocks"], 2).lstrip("+"))
            put(name, f"{key}.expected_over_observed", row["expected_later_events"] / body["later_events"], signed(100 * (row["expected_later_events"] / body["later_events"] - 1), 0))
            more = 100 * abs(row["expected_later_events"] / body["later_events"] - 1)
            put(name, f"{key}.expected_over_observed.size", more, f"{more:.0f}")
            if row["error_from_10_blocks"]:
                put(name, f"{key}.times", abs(row["gain"]) / row["error_from_10_blocks"], f"{abs(row['gain']) / row['error_from_10_blocks']:.1f}")
    for name, body in (read(folder / "later_ends.json") or {"catalogues": {}})["catalogues"].items():      # ten blocks of double size, with the numbers of events made equal
        row = body["laws"]["300 days"]["gain_by_place_and_time_by_block"]
        double = [sum(row[k:k + 2]) for k in range(0, len(row), 2)]
        times = abs(sum(double)) / (statistics.stdev(double) * len(double) ** 0.5)
        put(name, f"blocks.{name}.300 days, matched.place_times_of_ten", times, f"{times:.1f}")
    learned(values, read(folder / "updated_background.json"))
    simple = read(folder / "from_results.json")
    if simple:
        for key, row in simple["like_for_like"].items():
            name, kind = key.split(", ")
            put(name, f"match.{name}.{kind}.observed", row["observed_change_percent"], f"{row['observed_change_percent']:.1f}")
            put(name, f"match.{name}.{kind}.gain", row["observed_log_likelihood_gain"], signed(row["observed_log_likelihood_gain"], 0))
            values[f"match.{name}.{kind}.gain.size"] = f"{abs(row['observed_log_likelihood_gain']):,.0f}"
            for law, short in (("law that ends", "ends"), ("law without end", "endless")):
                rises = row["synthetic_change_percent"][law]
                put(name, f"match.{name}.{kind}.{short}.least", min(rises), f"{min(rises):.1f}")
                put(name, f"match.{name}.{kind}.{short}.most", max(rises), f"{max(rises):.1f}")
        for kind in ("fine", "smooth"):
            rows = [row for key, row in simple["choice"].items() if f"{kind} background" in key]
            apart = [abs(row["background_share_against_the_right_one_percent"]) for row in rows]
            values[f"chosen.{kind}.right"], values[f"chosen.{kind}.all"] = str(sum(row["chosen"] == row["right"] for row in rows)), str(len(rows))
            values[f"chosen.{kind}.apart"], values[f"chosen.{kind}.apart_most"] = f"{statistics.mean(apart):.1f}", f"{max(apart):.1f}"
        values["shared.percent"], values["shared.events"] = f"{simple['shared_events']['shared_percent']:.0f}", f"{simple['shared_events']['shared']:,}"
        for name, row in simple["reach"].items():
            put(name, f"reach.{name}.metres", row["km"], f"{round(1000 * row['km'], -1):.0f}")
    for name, body in (read(folder / "finer_backgrounds.json") or {"catalogues": {}})["catalogues"].items():
        for version, row in body["backgrounds"].items():
            values[f"finer.{name}.{version}.gain"] = signed(row["gain_against_the_chosen_one"], 0)
            values[f"finer.{name}.{version}.gain.size"] = f"{abs(row['gain_against_the_chosen_one']):.0f}"
            values[f"finer.{name}.{version}.share"] = f"{100 * row['complete']['background_share']:.1f}"
            for limit, fit in row["limits"].items():
                values[f"finer.{name}.{version}.{limit}"], values[f"finer.{name}.{version}.{limit}.size"] = signed(fit["change_percent"]), f"{abs(fit['change_percent']):.1f}"
        others = [row["limits"]["300 days, matched"]["change_percent"] for row in body["backgrounds"].values() if abs(row["gain_against_the_chosen_one"]) > 0.5]
        values[f"finer.{name}.300 days, matched.least"], values[f"finer.{name}.300 days, matched.most"] = f"{min(others):.1f}", f"{max(others):.1f}"
    local, world = {}, {}
    for name, body in (read(folder / "other_models.json") or {"catalogues": {}})["catalogues"].items():
        for form, row in body["models"].items():
            if form.startswith("local") and name != "comcat-global":
                local.setdefault("gain", []).append(row["gain_against_the_complete_fit"])
                for limit, fit in row["limits"].items():
                    local.setdefault(limit, []).append(fit["change_percent"])
            elif form.startswith("local"):
                for limit, fit in row["limits"].items():
                    world.setdefault(limit, []).append(fit["change_percent"])
            key = f"other.{name}." + ("alpha" if form.startswith("alpha") else f"local {form.split()[2]}")
            put(name, f"{key}.gain", row["gain_against_the_complete_fit"], signed(row["gain_against_the_complete_fit"], 0))
            put(name, f"{key}.share", row["complete"]["background_share"], f"{100 * row['complete']['background_share']:.1f}")
            for limit, fit in row["limits"].items():
                put(name, f"{key}.{limit}", fit["change_percent"], signed(fit["change_percent"]))
                put(name, f"{key}.{limit}.size", abs(fit["change_percent"]), f"{abs(fit['change_percent']):.1f}")
                put(name, f"{key}.{limit}.same", fit["same_origin"], f"{100 * fit['same_origin']:.1f}")
                if "change_with_the_same_shapes_percent" in fit:
                    put(name, f"{key}.{limit}.shapes", fit["change_with_the_same_shapes_percent"], signed(fit["change_with_the_same_shapes_percent"]))
                    put(name, f"{key}.{limit}.shapes.size", abs(fit["change_with_the_same_shapes_percent"]), f"{abs(fit['change_with_the_same_shapes_percent']):.1f}")
    for limit, changes in local.items():
        digits = 0 if limit == "gain" else 1
        values[f"local.regional.{limit}.least"], values[f"local.regional.{limit}.most"] = f"{min(changes):,.{digits}f}", f"{max(changes):,.{digits}f}"
        values[f"local.regional.{limit}.size.most"] = f"{max(map(abs, changes)):,.{digits}f}"
    for limit, changes in world.items():
        values[f"local.comcat-global.{limit}.least"], values[f"local.comcat-global.{limit}.most"] = f"{min(changes):.1f}", f"{max(changes):.1f}"
    inside, edge = [], []
    for path in sorted(folder.glob("apart-*.json")):
        body = read(path)
        values[f"apart.{body['catalogue']}.limits"] = str(len(body["limits"]))
        inside.append(body["largest_difference_of_a_change"]["q inside its range"]), edge.append(body["largest_difference_of_a_change"]["q at the edge"])
    if inside:
        values["apart.inside"], values["apart.edge"] = f"{math.ceil(1000 * max(inside)) / 1000:.3f}", f"{math.ceil(1000 * max(edge)) / 1000:.3f}"
    found, preferred, fitted, settled = {}, [], [], []
    for name, body in (read(folder / "ends.json") or {"catalogues": {}})["catalogues"].items():
        for unit in ("days", "km"):
            rows = {end: row for end, row in body["observed"].items() if end.endswith(unit)}
            for judged, field in (("later", "later_gain"), ("fitted", "gain")):
                end = max(rows, key=lambda one: rows[one][field])
                values[f"best.{name}.{unit}.{judged}"], values[f"best.{name}.{unit}.{judged}.gain"] = whole_number(int(end.split()[0])), signed(rows[end][field], 0)
                values[f"best.{name}.{unit}.{judged}.change"] = signed(rows[end]["change_percent"])
                values[f"best.{name}.{unit}.{judged}.change.size"] = f"{abs(rows[end]['change_percent']):.1f}"
            end = max(rows, key=lambda one: rows[one]["later_gain"])
            values[f"best.{name}.{unit}.later.error"] = f"{rows[end]['later_error']:.0f}"
            if name != "comcat-global":                                          # in the world no end predicts better than none
                preferred.append((unit, int(end.split()[0]), rows[end]["later_gain"], rows[end]["change_percent"], 100 * rows[end]["same_origin"], rows[end]["later_gain"] / rows[end]["later_error"]))
                end = max(rows, key=lambda one: rows[one]["gain"])
                fitted.append((unit, int(end.split()[0]), rows[end]["gain"], rows[end]["change_percent"]))
        lags = sorted((int(end.split()[0]), abs(row["change_percent"])) for end, row in body["observed"].items() if end.endswith("days"))
        first = next((lag for k, (lag, _) in enumerate(lags) if all(size < 1 for _, size in lags[k:])), None)
        if first:                                                               # from this end on, the share is less than one per cent away from the complete fit
            length = 100 * first / body["span_days"]
            values[f"settled.{name}.days"], values[f"settled.{name}.length"] = whole_number(first), f"{length:.0f}"
            settled.append((name, first, length))
        for end, row in body["observed"].items():
            put(name, f"end.{name}.{end}.gain", row["gain"], signed(row["gain"], 0))
            put(name, f"end.{name}.{end}.change", row["change_percent"], signed(row["change_percent"]))
            put(name, f"end.{name}.{end}.later", row["later_gain"], signed(row["later_gain"], 0))
            put(name, f"end.{name}.{end}.later_error", row["later_error"], f"{row['later_error']:.0f}")
        for world, drawn in body["gains_in_synthetic_catalogues"].items():       # the end with the largest likelihood in each synthetic catalogue
            law = "ends" if world.endswith("ends") else "endless"
            for unit, right in (("days", "300 days"), ("km", "100 km")):
                for gains in drawn if isinstance(drawn, list) else ():
                    of = {end: gain for end, gain in gains.items() if end.endswith(unit)}
                    found.setdefault((law, unit), []).append((max(of, key=of.get) == right, max(of.values())))
    for unit in ("days", "km"):
        rows = [row[1:] for row in preferred if row[0] == unit]
        for field, column, digits in zip(("end", "gain", "change", "same", "times"), zip(*rows), (0, 0, 1, 1, 1)):
            values[f"best.regional.{unit}.{field}.least"], values[f"best.regional.{unit}.{field}.most"] = f"{min(column):,.{digits}f}", f"{max(column):,.{digits}f}"
        for field, column, digits in zip(("end", "gain", "change"), zip(*(row[1:] for row in fitted if row[0] == unit)), (0, 0, 1)):
            values[f"best.regional.{unit}.fitted.{field}.least"], values[f"best.regional.{unit}.fitted.{field}.most"] = f"{min(column):,.{digits}f}", f"{max(column):,.{digits}f}"
        if rows and unit == "days":
            values["best.regional.years.least"], values["best.regional.years.most"] = (f"{end([row[0] for row in rows]) / 365.25:.0f}" for end in (min, max))
    if settled:
        long = [row for row in settled if row[0] != "scedc-qtm"]                # QTM lasts only ten years
        values["settled.length.least"], values["settled.length.most"] = (f"{end(row[2] for row in settled):.0f}" for end in (min, max))
        values["settled.others.least"], values["settled.others.most"] = (whole_number(end(row[1] for row in long)) for end in (min, max))
    drawn = read(folder / "chance.json")
    for name, body in (drawn or {"catalogues": {}})["catalogues"].items():        # what chance does to a change: catalogues drawn from a fitted model
        values["chance.draws"] = str(drawn["draws"])
        for world, short in (("law without end", "endless"), ("law that ends at 300 days", "ends")):
            made, key = [row for row in body["worlds"][world] if row["sound"]], f"chance.{name}.{short}"
            values[f"{key}.sound"], errors = str(len(made)), [row["error_percent"] for row in made]
            put(name, f"{key}.error", statistics.mean(errors), signed(statistics.mean(errors)))
            put(name, f"{key}.error.size", abs(statistics.mean(errors)), f"{abs(statistics.mean(errors)):.1f}")
            put(name, f"{key}.error.spread", statistics.stdev(errors), f"{statistics.stdev(errors):.1f}")
            for limit in made[0]["limits"]:
                changes = [row["limits"][limit]["change_percent"] for row in made if row["limits"][limit]["sound"]]
                middle, spread = statistics.mean(changes), statistics.stdev(changes)
                seen = read(folder.parent / "limits" / f"{name}-{body['smallest_magnitude']}" / f"{limit}.json")["change_percent"]
                put(name, f"{key}.{limit}", middle, signed(middle))
                put(name, f"{key}.{limit}.size", abs(middle), f"{abs(middle):.1f}")
                put(name, f"{key}.{limit}.spread", spread, f"{spread:.1f}")
                put(name, f"{key}.{limit}.top", max(changes), signed(max(changes)))
                put(name, f"{key}.{limit}.bottom", min(changes), signed(min(changes)))
                put(name, f"{key}.{limit}.bottom.size", min(changes), signed(min(changes)).lstrip("+"))                # without the plus sign, for "raised by"
                put(name, f"{key}.{limit}.top.size", max(changes), signed(max(changes)).lstrip("+"))
                put(name, f"{key}.{limit}.apart", (seen - middle) / spread, f"{abs(seen - middle) / spread:.0f}")    # from the observed change, in spreads
    control(values, read(folder / "control.json"), read(folder / "later_ends.json"), read(folder / "control_known.json"), put)
    for name, body in (read(folder / "windows.json") or {"catalogues": {}})["catalogues"].items():    # without the days after large events
        put(name, f"windows.{name}.count", body["windows"], f"{body['windows']:,}")
        put(name, f"windows.{name}.days", body["days_left_out"], f"{body['days_left_out']:,.0f}")
        put(name, f"windows.{name}.out", body["events_left_out_percent"], f"{body['events_left_out_percent']:.1f}")
        put(name, f"windows.{name}.share", body["complete"]["background_share"], f"{100 * body['complete']['background_share']:.1f}")
        for limit, row in body["limits"].items():
            put(name, f"windows.{name}.{limit}", row["change_percent"], signed(row["change_percent"]))
            put(name, f"windows.{name}.{limit}.size", abs(row["change_percent"]), f"{abs(row['change_percent']):.1f}")
            put(name, f"windows.{name}.{limit}.same", row["same_origin"], f"{100 * row['same_origin']:.1f}")
    for name, body in (read(folder / "region.json") or {"catalogues": {}})["catalogues"].items():     # integrals inside the box of a regional catalogue
        put(name, f"region.{name}.share", body["complete"]["background_share"], f"{100 * body['complete']['background_share']:.1f}")
        put(name, f"region.{name}.against", body["complete"]["change_percent"], signed(body["complete"]["change_percent"]))
        put(name, f"region.{name}.against.size", abs(body["complete"]["change_percent"]), f"{abs(body['complete']['change_percent']):.1f}")
        put(name, f"region.{name}.same", body["complete"]["same_origin"], f"{100 * body['complete']['same_origin']:.1f}")
        for limit, row in body["limits"].items():
            put(name, f"region.{name}.{limit}", row["change_percent"], signed(row["change_percent"]))
            put(name, f"region.{name}.{limit}.size", abs(row["change_percent"]), f"{abs(row['change_percent']):.1f}")
        for end, row in body["later"]["ends"].items():
            put(name, f"region.{name}.{end}.later", row["later_gain"], signed(row["later_gain"], 0))
            put(name, f"region.{name}.{end}.later_error", row["later_error"], f"{row['later_error']:.0f}")
        rows = {end: row for end, row in body["later"]["ends"].items() if end.endswith("km")}
        best = max(rows, key=lambda one: rows[one]["later_gain"])
        values[f"region.{name}.best"], values[f"region.{name}.best.gain"] = whole_number(int(best.split()[0])), signed(rows[best]["later_gain"], 0)
        values[f"region.{name}.best.error"] = f"{rows[best]['later_error']:.0f}"
    for kind in ("windows", "region"):                                         # how far each check moves the change by a limit, against the fits of the article
        moved = {}
        for name, body in (read(folder / f"{kind}.json") or {"catalogues": {}})["catalogues"].items():
            for limit, row in body["limits"].items():
                seen = read(folder.parent / "limits" / f"{name}-{body['smallest_magnitude']}" / f"{limit}.json")["change_percent"]
                moved.setdefault(limit, []).append(abs(row["change_percent"] - seen))
        for limit, apart in moved.items():
            values[f"{kind}.moved.{limit}"] = f"{max(apart):.1f}"
    for name, body in (read(folder / "both_definitions.json") or {"catalogues": {}})["catalogues"].items():     # the same limits for both definitions
        put(name, f"both.{name}.share", body["share_without_a_strong_link"], f"{100 * body['share_without_a_strong_link']:.1f}")
        for limit, row in body["limits"].items():
            for definition, short in (("nearest_neighbour", "nearest"), ("triggering_model", "model")):
                put(name, f"both.{name}.{short}.{limit}", row[definition]["change_percent"], signed(row[definition]["change_percent"]))
                put(name, f"both.{name}.{short}.{limit}.size", abs(row[definition]["change_percent"]), f"{abs(row[definition]['change_percent']):.1f}")
                put(name, f"both.{name}.{short}.{limit}.same", row[definition]["same_origin"], f"{100 * row[definition]['same_origin']:.1f}")
            links = 100 * row["nearest_neighbour"]["strong_links_changed"]
            put(name, f"both.{name}.nearest.{limit}.links", links, f"{links:.1f}")
    kept = {}
    for name, body in (read(folder / "later_ends.json") or {"catalogues": {}})["catalogues"].items():            # what the gains of the laws that end consist of
        for end, row in body["laws"].items():
            put(name, f"end.{name}.{end}.place", row["gain_by_place_and_time"], signed(row["gain_by_place_and_time"], 0))
            put(name, f"end.{name}.{end}.place_error", row["error_of_the_gain_by_place_and_time"], f"{row['error_of_the_gain_by_place_and_time']:.0f}")
            put(name, f"end.{name}.{end}.number", row["gain_by_the_number_of_events"], signed(row["gain_by_the_number_of_events"], 0))
        for unit in ("days", "km"):
            rows = {end: row for end, row in body["laws"].items() if end.endswith(unit)}
            best = rows[max(rows, key=lambda one: rows[one]["gain"])]
            values[f"best.{name}.{unit}.later.place"] = signed(best["gain_by_place_and_time"], 0)
            values[f"best.{name}.{unit}.later.place_error"] = f"{best['error_of_the_gain_by_place_and_time']:.0f}"
            values[f"best.{name}.{unit}.later.place_times"] = f"{best['gain_by_place_and_time'] / best['error_of_the_gain_by_place_and_time']:.2f}"
        lags = sorted((int(end.split()[0]), row) for end, row in body["laws"].items() if end.endswith("days"))
        for label, gain, error in (("kept", "gain", "error"), ("kept_by_place", "gain_by_place_and_time", "error_of_the_gain_by_place_and_time")):
            first = next((lag for k, (lag, _) in enumerate(lags) if all(row[gain] >= -2 * row[error] for _, row in lags[k:])), None)
            values[f"{label}.{name}.days"] = whole_number(first) if first else "none"                             # from this end on the later events reject none
            if first and name != "comcat-global":
                kept.setdefault(label, []).append(first)
    for label, lags in kept.items():
        values[f"{label}.regional.days.least"], values[f"{label}.regional.days.most"] = whole_number(min(lags)), whole_number(max(lags))
    parts, lost = {}, []
    for name, body in (read(folder / "halves.json") or {"catalogues": {}})["catalogues"].items():                  # two parts of every catalogue
        for part in ("first", "second"):
            for limit, fit in body[part]["limits"].items():
                parts.setdefault(limit, []).append(fit["change_percent"])
                values[f"part.{name}.{part}.{limit}"] = signed(fit["change_percent"])
                values[f"part.{name}.{part}.{limit}.size"] = f"{abs(fit['change_percent']):.1f}"
            row = body[part]["later"]["laws"]["300 days, matched"]
            lost.append((row["gain"], row["error"]))
    for limit, changes in parts.items():
        values[f"parts.{limit}.least"], values[f"parts.{limit}.most"] = f"{min(changes):.1f}", f"{max(changes):.1f}"
        values[f"parts.{limit}.largest"] = f"{max(map(abs, changes)):.1f}"
    if lost:
        words = ("none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
        values["parts.all"], values["parts.lose"] = words[len(lost)], words[sum(gain < 0 for gain, _ in lost)]
        values["parts.rejected"] = words[sum(gain < -2 * error for gain, error in lost)]
    first = (read(folder / "first_of_repeats.json") or {"catalogues": {}})["catalogues"]                           # the first event of every epicentre, not the largest one
    if first:
        apart, same, rejected = [], 0, 0
        for name, body in first.items():
            rows = body["backgrounds"][body["background_of_the_study"]]
            apart += [abs(row["change_percent"] - row["change_percent_of_the_study"]) for row in rows["limits"].values()]
            same += body["background_chosen"] == body["background_of_the_study"]
            law = rows["later"]["laws"]["300 days, matched"]
            rejected += law["gain"] < -2 * law["error"]
            change = rows["limits"]["300 days, matched"]
            if not (law["sound"] and change["sound"]):
                raise ValueError(f"Unreliable first-occurrence control for {name}")
            values[f"first.{name}.rise"] = f"{change['change_percent']:.2f}"
            values[f"first.{name}.original"] = f"{change['change_percent_of_the_study']:.2f}"
            values[f"first.{name}.gain"] = signed(law["gain"], 0)
            values[f"first.{name}.error"] = f"{law['error']:.0f}"
            early = body["left_out"]["0.7"]                                      # of the events used to fit the laws that later events test
            values[f"first.{name}.before"], values[f"first.{name}.removed"] = f"{early['events_before']:,}", str(early["left_out_because_of_a_later_event"])
        values["first.moved"], values["first.same_background"], values["first.rejected"] = f"{max(apart):.1f}", str(same), str(rejected)
        others = [abs(row["change_percent"] - row["change_percent_of_the_study"]) for name, body in first.items() if name != "scedc-qtm"
                  for row in body["backgrounds"][body["background_of_the_study"]]["limits"].values()]
        values["first.moved.but.scedc-qtm"] = f"{math.ceil(100 * max(others)) / 100:.2f}"
    for name, body in (read(folder / "first_ends.json") or {"catalogues": {}})["catalogues"].items():            # the laws that end, with the first event of every epicentre
        for key, part in (("shortest_end_not_rejected_days", "days"), ("shortest_end_not_rejected_by_place_and_time_days", "place.days")):
            values[f"first_ends.{name}.{part}"] = whole_number(body[key]) if body[key] else "none"
    laws = read(folder / "limited_laws.json")                                 # the constants of the law in the fits with a limit
    for limit in laws["ratio_to_the_complete_fit"]["p"] if laws else ():
        for key, digits in (("k0", ".3g"), ("alpha", ".2f"), ("c", ".2g"), ("p", ".2f"), ("D", ".2g"), ("gamma", ".2f"), ("q", ".2f")):
            for one, row in (("law", [body["laws"][limit][key] for body in laws["catalogues"].values()]), ("law.complete", [body["laws"]["complete"][key] for body in laws["catalogues"].values()])):
                start = f"{one}.{key}" if one == "law.complete" else f"law.{limit}.{key}"
                values[f"{start}.least"], values[f"{start}.most"] = f"{min(row):{digits}}", f"{max(row):{digits}}"
            low, high = (100 * (ratio - 1) for ratio in laws["ratio_to_the_complete_fit"][key][limit])
            values[f"law.{limit}.{key}.change.least"], values[f"law.{limit}.{key}.change.most"] = signed(low), signed(high)
            values[f"law.{limit}.{key}.size.least"], values[f"law.{limit}.{key}.size.most"] = (f"{x:.0f}" for x in sorted((abs(low), abs(high))))
    larger = together(folder)                                                 # the control of ComCat with more catalogues
    if larger:
        seen = read(folder / "later_ends.json")["catalogues"]["comcat-global"]["laws"]
        # ComCat was extended after the first draws. Report the second stage on its own.
        initial = int(read(folder / "control.json")["draws"])
        extension = read(folder / "control_more.json")["catalogues"]["comcat-global"]["law that ends at 300 days"]
        ordered = larger["with the background chosen", "300 days"]["raw"]
        if extension["draws"] != [initial + 1, len(ordered)] or len(ordered) != initial + extension["catalogues"]:
            raise ValueError("Unexpected draw ranges in the two ComCat stages")
        for stage, sample in enumerate((ordered[:initial], ordered[initial:]), start=1):
            k = sum(gain < -2 * dispersion for gain, dispersion in sample)
            values[f"comcat.stage{stage}.k"] = str(k)
            if stage == 2:
                values["comcat.stage2.low"], values["comcat.stage2.high"] = interval(k, len(sample))
        for (which, limit), parts_ in larger.items():
            short = {"with the background chosen": "chosen", "with the right background": "right", "with the true background": "known"}[which]
            for part, rows in parts_.items():
                key, k, n = f"more.{short}.{limit}.{part}", sum(gain < -2 * error for gain, error in rows), len(rows)
                gains, observed = [gain for gain, _ in rows], seen[limit][{"raw": "gain", "placed": "gain_by_place_and_time"}[part]]
                values[f"{key}.rejected"], values["more.of"], values["more.draws"] = str(k), str(n), str(n - 20)
                values[f"{key}.low"], values[f"{key}.high"] = interval(k, n)
                assert n == 20 + read(folder / "control_more.json")["catalogues"]["comcat-global"]["law that ends at 300 days"]["catalogues"]
                values[f"{key}.beyond"] = str(sum(gain <= observed for gain in gains))
                for end, x in (("least", min(gains)), ("most", max(gains))):
                    values[f"{key}.{end}"], values[f"{key}.{end}.size"] = signed(x, 0), f"{abs(x):,.0f}"
        costs = [known - right for (known, _), (right, _) in zip(*(larger[which, "300 days"]["raw"] for which in ("with the true background", "with the right background")))]
        values["more.cost.least"], values["more.cost.most"] = f"{min(costs):,.0f}", f"{max(costs):,.0f}"
    changing(values, "moving", read(folder / "control_local.json"), read(folder / "later_ends.json"))      # the same test when the background changes in time from place to place
    finer = read(folder / "control_patches.json")                                # and when it is finer than those of the fits
    for kind in ("constant", "changing") if finer else ():
        changing(values, f"patchy.{kind}", {"draws": finer["draws"], "catalogues": {name: body["kinds"][kind] for name, body in finer["catalogues"].items()}}, read(folder / "later_ends.json"))
    if finer:
        nearness(values, finer)
    scales(values, read(folder / "two_scales.json"))
    old_parents(values, read(folder / "old_parents.json"))
    implied = read(folder / "implied_exponent.json")                               # alpha that the law of Nandan et al. (2022) implies for the pairs above a lag: implied.<days>
    values.update({f"implied.{days}": signed(value, 1).lstrip("+") for days, value in (implied["alpha"].items() if implied else ())})
    old_checks(values, read(folder / "old_checks.json"), read(folder / "old_parents.json"))
    before_after(values, read(folder / "strict_count.json"), read(folder / "before_after.json"))
    demo = read(folder / "judge_demo.json")
    if demo:
        worlds = ("the law has no end", "the law ends at the limit")
        if demo["draws_per_law"] != 1 or demo["limit"] != "2.5 rupture lengths, at least 1 km":
            raise ValueError("unexpected demonstration")
        for label, row in zip(("sample", "complete", "limited"), [demo] + [demo["synthetic"][w][0] for w in worlds]):
            checks = [fit["sound"] for group in row["fits"].values() for fit in group.values()]
            if len(row["choice"]) != 8 or len(checks) != 24 or not all(checks) or not row["later"]["sound"]:
                raise ValueError(f"invalid demonstration fits: {label}")
            values[f"demo.{label}.events"] = whole_number(row["events"])
            values[f"demo.{label}.position"] = {"reject the limit": "below the band", "do not decide": "within the band", "prefer the limit": "above the band"}[row["later"]["verdict"]]  # words of the archived report
        values["demo.fits"] = str(len(checks))
    geometry = read(folder / "count_geometry.json")
    if geometry:
        values.update({f"geometry.{key}": value for key, value in geometry["values"].items()})
    if (folder / "score_sensitivity").exists():
        score_audit(values, folder)
    split_count(values, read(folder / "split_count.json"))
    north = read(folder / "geonet_north.json")                                    # events of GeoNet in the fit north of 34 degrees south: north.before|since[.large]
    for when in ("before", "since") if north else ():
        row = north["counts"][f"north, {when}"]
        values[f"north.{when}"], values[f"north.{when}.large"], values[f"north.{when}.large.share"] = whole_number(row["events"]), whole_number(row["large"]), f"{100 * row['large'] / row['events']:.0f}"
    fitted_gains(values, read(folder / "fitted_gains.json"))
    judge_reports(values, folder)
    for (law, unit), rows in found.items():
        values[f"found.{law}.{unit}.catalogues"], values[f"found.{law}.{unit}.right"] = str(len(rows)), str(sum(right for right, _ in rows))
        values[f"found.{law}.{unit}.largest_gain"] = signed(max(gain for _, gain in rows), 0)
        values[f"found.{law}.{unit}.largest_gain.size"] = f"{abs(max(gain for _, gain in rows)):,.0f}"
    for law in {law for law, _ in found}:                                       # a whole number that no gain reaches, in time or in distance
        values[f"found.{law}.gain_below"] = str(math.floor(max(gain for (one, _), rows in found.items() if one == law for _, gain in rows)) + 1)


def score_audit(values, folder):
    """The post-protocol comparison of the two allocations of scaled gain."""
    audit, grid = block_scores.load(folder)
    for b, part in audit["partitions"].items():
        for key in ("cases", "changed", "changed_days", "changed_km"):
            values[f"audit.{b}.{key}"] = str(part[key])
        for key, count in part["rejections_300"].items():
            values[f"audit.{b}.reject.{key}"] = str(count)
    for reason, count in audit["partitions"]["20"]["transitions"].items():
        values[f"audit.20.{reason.split()[-1]}"] = str(count)
    values["audit.direct"] = str(audit["direct_checks"])
    values["audit.control"] = whole_number(sum(group["score_records"] for group in audit["controls"].values()))
    for name, cat in audit["partitions"]["20"]["catalogues"].items():
        horizon = cat["horizon_days"]["F"]
        values[f"audit.{name}.horizon"] = whole_number(horizon) if horizon else "none"
        for limit in ("100 km", "300 days", "1000 days"):
            case = grid["20", name, limit]
            for key in ("S", "spread_S", "spread_F"):
                x = float(case[key])
                values[f"audit.{name}.{limit}.{key}"] = signed(x, 2) if key == "S" else f"{x:.2f}"
            values[f"audit.{name}.{limit}.F"] = block_scores.POSITIONS[case["decision_F"]]
            values[f"audit.{name}.{limit}.label"] = block_scores.POSITIONS[case["decision_S"]]


def moved_q(values, folder):
    """Change of q (%) by a matched limit of 100 km outside the main fits: moved_q.region.least|most: with integrals over the regions of the four regional catalogues, size of the fall;
    moved_q.synthetic.most: largest size in the synthetic catalogues of the protocol made from the regional ones with a law without an end, fitted with the right background;
    moved_q.world.least|most: size of the fall in those made from ComCat, with either background in the fit."""
    change = lambda complete, limited: 100 * (limited["law"]["q"] / complete["law"]["q"] - 1)                                     # noqa: E731
    region, x = read(folder / "added" / "region.json"), []
    if region:
        x = [change(body["complete"], body["limits"]["100 km, matched"]) for body in region["catalogues"].values()]
        assert max(x) < 0, x
        values["moved_q.region.least"], values["moved_q.region.most"] = f"{min(map(abs, x)):.1f}", f"{max(map(abs, x)):.1f}"
    right, x = {"fine background": "5 neighbours, at least 1 km", "smooth background": "20 neighbours"}, []
    for path in sorted((folder / "synthetic").glob("*law without end*.json")):
        if not path.name.startswith("comcat"):
            fits = read(path)["fits"][right[path.name.split(", ")[1]]]
            x.append(change(fits["complete"], fits["100 km, matched"]))
    if x:
        assert len(x) == 24, len(x)                                             # four catalogues, two backgrounds, three draws
        values["moved_q.synthetic.most"] = f"{max(map(abs, x)):.1f}"
    x = [change(fits["complete"], fits["100 km, matched"]) for path in sorted((folder / "synthetic").glob("comcat*law without end*.json")) for fits in read(path)["fits"].values()]
    if x:
        assert len(x) == 12 and max(x) < 0, x                                   # two backgrounds, three draws, two backgrounds in the fit
        values["moved_q.world.least"], values["moved_q.world.most"] = f"{min(map(abs, x)):.1f}", f"{max(map(abs, x)):.1f}"


def groups_of(names):
    """The catalogues of which a value speaks."""
    return {**{name: [name] for name in names}, "all": list(names), "regional": [name for name in names if name != "comcat-global"], "california": [name for name in names if name.startswith("sc")],
            "long": [name for name in names if name != "scedc-qtm"], "two": [name for name in names if name in ("scsn-hs2011", "scsn-gc2025")], "others": [name for name in names if name != "geonet-nz"]}


def changing(values, first, body, seen):
    """A control whose synthetic catalogues have a background that changes in time: moving.* and patchy.*"""
    if not body:
        return
    seen, every = seen["catalogues"], body["catalogues"]
    values[f"{first}.draws"] = str(body["draws"])
    for group, names in groups_of(every).items():
        start = f"{first}.{group}"
        values[f"{start}.of"] = str(sum(every[name]["catalogues"] for name in names))
        for key, x in (("error", sum((every[name]["error_percent"] for name in names), [])), *((f"rise.{limit}", sum((every[name]["limits"][limit] for name in names), [])) for limit in every[names[0]]["limits"]),
                       ("excess", [100 * (x / n - 1) for name in names for x, n in zip(*(every[name]["later events"][key] for key in ("expected_without_an_end", "later_events")))])):
            values[f"{start}.{key}.least"], values[f"{start}.{key}.most"] = signed(min(x)), signed(max(x))
            values[f"{start}.{key}.least.size"], values[f"{start}.{key}.most.size"] = (f"{abs(one):.1f}" for one in (min(x), max(x)))
        for limit in sorted({limit for name in names for limit in every[name]["test"]}):
            for part, (gain, error) in {"raw": ("gain", "error"), "placed": ("gain_by_place_and_time", "error_of_the_gain_by_place_and_time")}.items():
                rows = [(name, x, e) for name in names if limit in every[name]["test"] for x, e in zip(every[name]["test"][limit][gain], every[name]["test"][limit][error])]
                key, gains = f"{start}.{limit}.{part}", [x for _, x, _ in rows]
                values[f"{key}.rejected"], values[f"{key}.favoured"], values[f"{key}.of"] = str(sum(x < -2 * e for _, x, e in rows)), str(sum(x > 2 * e for _, x, e in rows)), str(len(rows))
                values[f"{key}.beyond"] = str(sum(x <= seen[name]["laws"][limit.split(",")[0]][gain] for name, x, _ in rows))
                values[f"{key}.low"], values[f"{key}.high"] = interval(sum(x < -2 * e for _, x, e in rows), len(rows))
                for end, x in (("least", min(gains)), ("most", max(gains))):
                    values[f"{key}.{end}"], values[f"{key}.{end}.size"], values[f"{key}.{end}.gained"] = signed(x, 0), f"{abs(x):,.0f}", signed(x, 0).lstrip("+")
                losses = [abs(x) for _, x, e in rows if x < -2 * e]             # only where the limit was rejected
                if losses:
                    values[f"{key}.loss.least"], values[f"{key}.loss.most"] = f"{min(losses):,.0f}", f"{max(losses):,.0f}"


KINDS = {"endless": "law without end", "ends": "law that ends at 300 days", "moving": "law that ends at 300 days, background that changes in time",
         "patchy.constant": "law that ends at 300 days, finer background", "patchy.changing": "law that ends at 300 days, finer background that changes in time"}


def nearness(values, body):
    """How many later events have an event older than 300 days close to them (%): near.<catalogue>.<observed, wide or chosen>.<distance>; wide: background as smooth as that of the fits,
    chosen: the finer one that changes in time."""
    for name, one in body["catalogues"].items():
        width = body["width in space"][name]
        for key, row in (("observed", "observed"), ("wide", "constant, 1 times as wide"), ("chosen", f"changing, {width:.3g} times as wide")):
            for distance, share in one["closeness"][row].items():
                values[f"near.{name}.{key}.{distance}"] = f"{share:.1f}"


def scales(values, body):
    """The test when the background of the fits may have a second, finer scale: scales.<catalogue>.<limit>.gain|error|place|place_error|times|one, the same as .size, and scales.gain.least|most;
    scales.<catalogue>.rise: change of the background share by 300 days with the second scale of largest likelihood."""
    if not body:
        return
    sizes = []
    every = {name: one["observed"] for name, one in body["catalogues"].items()}
    for name, one in every.items():
        for limit, rows in one["test"]["laws"].items():
            mine, start = rows["each with its choice"], f"scales.{name}.{limit}"
            values[f"{start}.gain"], values[f"{start}.error"], values[f"{start}.times"] = signed(mine["gain"], 0), f"{mine['error']:.0f}", f"{abs(mine['gain']) / mine['error']:.1f}"
            values[f"{start}.place"], values[f"{start}.place_error"] = signed(mine["gain_by_place_and_time"], 0), f"{mine['error_of_the_gain_by_place_and_time']:.0f}"
            values[f"{start}.place_times"] = f"{abs(mine['gain_by_place_and_time']) / mine['error_of_the_gain_by_place_and_time']:.1f}"
            values[f"{start}.one"], values[f"{start}.size"] = signed(rows["one scale"]["gain"], 0), f"{abs(mine['gain']):,.0f}"
            if limit.startswith("300 days"):
                sizes.append(mine["gain"])
    values["scales.gain.least"], values["scales.gain.most"] = f"{min(map(abs, sizes)):,.0f}", f"{max(map(abs, sizes)):,.0f}"
    for kind, short in (("finer, constant", "constant"), ("finer, changing", "changing")):                  # synthetic catalogues whose law ends at 300 days, with narrow sources
        rows = [one["synthetic"][kind] for one in body["catalogues"].values() if kind in one["synthetic"]]
        for key, words in (("chosen", "each with its choice"), ("one", "one scale")) if rows else ():
            pairs = [pair for row in rows for pair in zip(row[words]["gain"], row[words]["error"])]
            start, gains = f"scales.synthetic.{short}.{key}", [gain for gain, _ in pairs]
            values[f"{start}.rejected"], values[f"{start}.of"] = str(sum(gain < -2 * error for gain, error in pairs)), str(len(pairs))
            values[f"{start}.least"], values[f"{start}.most"] = signed(min(gains), 0), signed(max(gains), 0)
            values[f"{start}.least.size"], values[f"{start}.most.size"] = f"{abs(min(gains)):,.0f}", f"{abs(max(gains)):,.0f}"


def away(values, key, x):
    """Differences between the alpha found for the old pairs and the one with which the catalogue was drawn."""
    values[f"{key}.away.least"], values[f"{key}.away.most"], values[f"{key}.away.mean"] = signed(min(x), 2), signed(max(x), 2), signed(statistics.mean(x), 2)


def old_parents(values, body):
    """Whether the magnitude of an old event still counts. For the pairs above a boundary in days, with a law of their own:
    old.<catalogue>.<observed or main>.<days>.alpha|error|recent|recent_error|gamma|gamma_error|p|share|count|times (times: distance between the two alphas in units of the error of their difference), and in the
    synthetic catalogues old.<catalogue or group>.<none, places, growing or ruptures>.<days>.least|most|mean|recent.least|most|of|below (below: with an alpha not above the observed one) and
    .gamma.least|most; old.others.observed.<days>.gamma.least|most and old.others.observed.gamma.least|most (complete law): all the catalogues but GeoNet.
    kappa.<catalogue>.<observed or main>[.error|times|gain]: growth of p per unit of magnitude, its error and the gain on the events of the fit; kappa.<catalogue or group>.<world>.least|most;
    tested.<kappa or days>.<catalogue>.<observed or main>.gain|error|place|place_error|times: gain on the later events against the law of the article."""
    if not body:
        return
    values["old.draws"] = str(body["draws"])
    every, worlds = body["catalogues"], {"none": "no end", "places": "places", "growing": "growing p", "ruptures": "ruptures"}
    for name, one in every.items():
        for part in (part for part in ("observed", "main") if part in one):
            for label, row in one[part]["forms"].items():
                if label == "growing p":
                    start = f"kappa.{name}.{part}"
                    values[start], values[f"{start}.error"], values[f"{start}.times"] = f"{row['kappa']:.3f}", f"{row['error of kappa']:.3f}", f"{row['kappa'] / row['error of kappa']:.1f}"
                    values[f"{start}.gain"] = signed(row["gain_on_the_fitted_events"], 0)
                    continue
                start = f"old.{name}.{part}.{label.split()[-2]}"
                a, e, b, f = row["alpha of the old pairs"], row["error of alpha of the old pairs"], row["alpha"], row["error of alpha"]
                values[f"{start}.alpha"], values[f"{start}.error"], values[f"{start}.recent"], values[f"{start}.recent_error"] = signed(a, 2).lstrip("+"), f"{e:.2f}", f"{b:.2f}", f"{f:.2f}"
                values[f"{start}.gamma"], values[f"{start}.gamma_error"] = signed(row["gamma of the old pairs"], 2).lstrip("+"), f"{row['error of gamma of the old pairs']:.2f}"
                values[f"{start}.p"], values[f"{start}.share"] = f"{row['p of the old pairs']:.2f}", f"{100 * row['background_share']:.1f}"
                values[f"{start}.count"], values[f"{start}.times"] = f"{row['expected'][1]:,.0f}", f"{(b - a) / math.hypot(e, f):.1f}"
                values[f"{start}.zero_times"] = f"{a / e:.1f}"
            for label, row in one[part]["later"]["forms"].items():
                start = f"tested.{'kappa' if label == 'growing p' else label.split()[-2]}.{name}.{part}"
                values[f"{start}.gain"], values[f"{start}.error"], values[f"{start}.times"] = signed(row["gain"], 0), f"{row['error']:.0f}", f"{row['gain'] / row['error']:.1f}"
                values[f"{start}.place"], values[f"{start}.place_error"] = signed(row["gain_by_place_and_time"], 0), f"{row['error_of_the_gain_by_place_and_time']:.0f}"
                values[f"{start}.place_times"] = f"{row['gain_by_place_and_time'] / row['error_of_the_gain_by_place_and_time']:.1f}"
    for label in every["scsn-hs2011"]["observed"]["forms"]:                                                    # growth of the distances with the magnitude in all the catalogues but GeoNet
        if label != "growing p":
            for word, field in (("gamma", "gamma of the old pairs"), ("alpha", "alpha of the old pairs"), ("recent", "alpha")):
                key, x = f"old.others.observed.{label.split()[-2]}.{word}", [one["observed"]["forms"][label][field] for name, one in every.items() if name != "geonet-nz"]
                values[f"{key}.least"], values[f"{key}.most"] = (signed(v, 2).lstrip("+") for v in (min(x), max(x)))
    x = [one["observed"]["complete"]["law"]["gamma"] for name, one in every.items() if name != "geonet-nz"]
    values["old.others.observed.gamma.least"], values["old.others.observed.gamma.most"] = f"{min(x):.2f}", f"{max(x):.2f}"
    for group, names in groups_of([name for name in every if every[name]["worlds"]]).items():
        for short, world in worlds.items():
            for label in every[names[0]]["worlds"][world]["forms"]:
                rows = {name: every[name]["worlds"][world]["forms"].get(label) for name in names}
                rows = {name: row for name, row in rows.items() if row}
                if label == "growing p":
                    key, x = f"kappa.{group}.{short}", sum((row["kappa"] for row in rows.values()), [])
                    values[f"{key}.least"], values[f"{key}.most"], values[f"{key}.mean"] = f"{min(x):.3f}", f"{max(x):.3f}", f"{statistics.mean(x):.3f}"
                    continue
                key, x = f"old.{group}.{short}.{label.split()[-2]}", sum((row["alpha of the old pairs"] for row in rows.values()), [])
                y, g = sum((row["alpha"] for row in rows.values()), []), sum((row["gamma of the old pairs"] for row in rows.values()), [])
                values[f"{key}.gamma.least"], values[f"{key}.gamma.most"] = (signed(v, 2).lstrip("+") for v in (min(g), max(g)))
                values[f"{key}.least"], values[f"{key}.most"], values[f"{key}.mean"] = (signed(v, 2).lstrip("+") for v in (min(x), max(x), statistics.mean(x)))
                values[f"{key}.recent.least"], values[f"{key}.recent.most"], values[f"{key}.of"] = f"{min(y):.2f}", f"{max(y):.2f}", str(len(x))
                values[f"{key}.below"] = str(sum(v <= every[name]["observed"]["forms"][label]["alpha of the old pairs"] for name, row in rows.items() for v in row["alpha of the old pairs"]))
                away(values, key, [v - every[name]["worlds"][world]["true law"][1] for name, row in rows.items() for v in row["alpha of the old pairs"]])


def old_checks(values, body, seen):
    """The laws of the old pairs with other backgrounds, varied.<catalogue or group>.<days>.least|most (alpha of the old pairs over the versions of the background), varied.versions, and
    varied.<catalogue>.<days>.apart: smallest distance, in units of the error, between alpha below and above the boundary; and in synthetic catalogues without an end that lack their past,
    old.<catalogue or group>.past.<days>.least|most|mean|of|below. And in one part of a catalogue: split.<catalogue>.<first, second, or in GeoNet near.all, near.first, near.second, far.all,
    far.first, far.second>.events|b|alpha and .<days>.alpha|error|recent|times (distance to alpha below the boundary, in errors)|zero_times; split.<others or nine>.<days>.least|most|times.least|zero_times.most
    over the parts of all but GeoNet (others) or over all but the second one of GeoNet (nine)."""
    if not body or not seen:
        return
    every, kept = body["catalogues"], {}
    names_of = {"first part": "first", "second part": "second", **{f"{part} {where}": f"{short}.{key}" for part, key in (("all the years", "all"), ("first part", "first"), ("second part", "second"))
                                                                   for where, short in (("without the north-east", "near"), ("only the north-east", "far"))}}
    for name, one in every.items():
        for part, row in one["halves"].items():
            start = f"split.{name}.{names_of[part]}"
            values[f"{start}.events"], values[f"{start}.b"], values[f"{start}.alpha"] = f"{row['events']:,}", f"{row['b_value']:.2f}", f"{row['complete']['alpha']:.2f}"
            for label, form in row["forms"].items():
                a, e, b, f = form["alpha of the old pairs"], form["error of alpha of the old pairs"], form["alpha"], form["error of alpha"]
                key = f"{start}.{label.split()[-2]}"
                values[f"{key}.alpha"], values[f"{key}.error"], values[f"{key}.recent"] = signed(a, 2).lstrip("+"), f"{e:.2f}", f"{b:.2f}"
                values[f"{key}.times"], values[f"{key}.zero_times"] = f"{(b - a) / math.hypot(e, f):.1f}", f"{abs(a) / e:.1f}"
                if part in ("first part", "second part"):
                    kept.setdefault(label.split()[-2], {})[name, part] = (a, (b - a) / math.hypot(e, f), abs(a) / e, b)
    for days, rows in kept.items():
        for group, inside in (("others", [row for (name, _), row in rows.items() if name != "geonet-nz"]), ("nine", [row for key, row in rows.items() if key != ("geonet-nz", "second part")])):
            start, (x, times, zero, recent) = f"split.{group}.{days}", zip(*inside)
            values[f"{start}.recent.least"], values[f"{start}.recent.most"] = f"{min(recent):.2f}", f"{max(recent):.2f}"
            values[f"{start}.of"], values[f"{start}.least"], values[f"{start}.most"] = str(len(x)), signed(min(x), 2).lstrip("+"), signed(max(x), 2).lstrip("+")
            values[f"{start}.times.least"], values[f"{start}.zero_times.most"] = f"{min(times):.1f}", f"{max(zero):.1f}"
    values["varied.versions"] = str(len(next(iter(every.values()))["backgrounds"]))
    for group, names in groups_of([name for name in every if "past" in every[name]]).items():
        for label in next(iter(every[names[0]]["backgrounds"].values()))["forms"]:
            rows, key = [row["forms"][label] for name in names for row in every[name]["backgrounds"].values()], f"varied.{group}.{label.split()[-2]}"
            x = [row["alpha of the old pairs"] for row in rows]
            values[f"{key}.least"], values[f"{key}.most"] = (signed(v, 2).lstrip("+") for v in (min(x), max(x)))
            values[f"{key}.apart"] = f"{min((row['alpha'] - row['alpha of the old pairs']) / math.hypot(row['error of alpha'], row['error of alpha of the old pairs']) for row in rows):.1f}"
        for label in every[names[0]]["past"]["forms"]:
            rows = {name: every[name]["past"]["forms"].get(label) for name in names}
            rows = {name: row for name, row in rows.items() if row}
            if label == "growing p":
                x = sum((row["kappa"] for row in rows.values()), [])
                values[f"kappa.{group}.past.least"], values[f"kappa.{group}.past.most"] = f"{min(x):.3f}", f"{max(x):.3f}"
                continue
            key, x = f"old.{group}.past.{label.split()[-2]}", sum((row["alpha of the old pairs"] for row in rows.values()), [])
            values[f"{key}.least"], values[f"{key}.most"], values[f"{key}.mean"] = (signed(v, 2).lstrip("+") for v in (min(x), max(x), statistics.mean(x)))
            values[f"{key}.of"] = str(len(x))
            away(values, key, [v - every[name]["past"]["true law"][1] for name, row in rows.items() for v in row["alpha of the old pairs"]])
            values[f"{key}.below"] = str(sum(v <= seen["catalogues"][name]["observed"]["forms"][label]["alpha of the old pairs"] for name, row in rows.items() for v in row["alpha of the old pairs"]))
            apart = [v - one["true law"][1] for name in names for one in (seen["catalogues"][name]["worlds"]["no end"], seen["catalogues"][name]["worlds"]["ruptures"], every[name]["past"])
                     for v in one["forms"].get(label, {}).get("alpha of the old pairs", [])]                   # the three kinds in which the magnitude of an old event counts like that of a recent one
            for end, x in (("least", min(apart)), ("most", max(apart))):
                values[f"old.{group}.known.{label.split()[-2]}.away.{end}"], values[f"old.{group}.known.{label.split()[-2]}.away.{end}.size"] = signed(x, 2), f"{abs(x):.2f}"


ENDED = ("ends at 300 days", "changing", "narrow", "narrow and changing")        # the synthetic catalogues whose law ends at 300 days
LAGS_OF_THE_COUNT = [f"{a} to {b} days" for a, b in ((1, 3), (3, 10), (10, 30), (30, 100), (100, 300), (300, 1000), (1000, 3000))]


def before_after(values, body, first):
    """The count of events after and before large events (strict_count.py), by class of main event: the ones at least 1.5 units above the magnitude threshold (no word), .large (2.5 units), .largest (3 units) and .smaller
    (1.5 to 3 units). before.<catalogue>[.<class>].<lags>.value|error|times (error with the main events of one year taken together)|events|years; .endless.mean|spread|least|most|reach|of and
    .ends.mean|least|most|reach|of|apart over the four worlds whose law ends at 300 days (reach: catalogues with a value as large as the observed one; apart: distance from the observed value to the
    closest of the four means, in units of its error); .shuffled.mean|least|most|reach: with the magnitudes shuffled, 95 % range and per cent of the shuffles with a value as large.
    before.<catalogue>.inside|far.<lags>.value|error: main events of the first count that lie in the zone of a larger one (%), and the far ring around the same main events.
    before.ring.<catalogue>.<ring>.value|error|times|endless|endless.spread|near|near.spread, the first ten days by distance (near: law that ends at 100 km); before.ring.<catalogue>.reach: end, in km, of
    the last ring from the epicentre on whose value is above twice its error; before.top.<catalogue>[.<class>].<lags>.value|error, with the events above the highest threshold;
    before.years.<lags>.value|error, GC2025 in the years of QTM; before.long[.<class>].<lags>.least|most|times.least|times.most|ends.most|reach|shuffled.reach.most: all but QTM;
    before.long.far.<lags>.times.most: the same for the far ring, without the sign;
    before.sizes.<catalogue>.<lags>.least|most|first|last: over the smallest magnitudes of the main events, from 1 to 3 units above that of the catalogue.
    loose.*: the same as before.<catalogue>.<lags>.* for the first count (before_after.py), whose main events may lie in the zone of a larger one."""
    if not body or not first:
        return
    numbers = lambda x, digits=2: signed(x, digits)                                                                                                           # noqa: E731
    values["before.draws"], values["before.above"], values["before.shuffles"] = str(body["draws"]), "1.5", str(body["shuffles"])
    long, ring_beyond = {}, {}
    for name, one in body["catalogues"].items():
        values[f"before.{name}.radius"], worlds = f"{body['least radius'][name]:g}", one["worlds"]
        for label, word in (("1.5", ""), ("2.5", ".large"), ("3", ".largest"), ("1.5 to 3", ".smaller")):
            seen = one["observed"][label]
            values[f"before.{name}{word}.events"], values[f"before.{name}{word}.magnitude"] = whole_number(seen["main events"]), f"{one['smallest_magnitude'] + float(label.split()[0]):.1f}"
            for lags, (value, error, events, years, after, before, _) in seen["by lag"].items():
                if value is None:
                    continue
                start = f"before.{name}{word}.{lags}"
                values[f"{start}.value"], values[f"{start}.error"], values[f"{start}.times"] = numbers(value), f"{error:.2f}", f"{abs(value) / error:.1f}" if error else "0"
                values[f"{start}.events"], values[f"{start}.years"], values[f"{start}.after"], values[f"{start}.before"] = whole_number(events), str(years), whole_number(after), whole_number(before)
                kinds = [[x for x in worlds[world]["asymmetry"][label][lags] if x is not None] for world in ENDED]
                for key, x in (("endless", [x for x in worlds["no end"]["asymmetry"][label][lags] if x is not None]), ("ends", sum(kinds, []))):
                    if len(x) < 2:
                        continue
                    values[f"{start}.{key}.mean"], values[f"{start}.{key}.spread"] = numbers(statistics.mean(x)), f"{statistics.stdev(x):.2f}"
                    values[f"{start}.{key}.least"], values[f"{start}.{key}.most"] = numbers(min(x)), numbers(max(x))
                    values[f"{start}.{key}.of"], values[f"{start}.{key}.reach"] = str(len(x)), str(sum(v >= value for v in x))
                if all(len(x) > 1 for x in kinds) and error:
                    values[f"{start}.ends.apart"] = f"{(value - max(statistics.mean(x) for x in kinds)) / error:.1f}"
                mixed = sorted(x for x in one["shuffled"][label][lags] if x is not None)
                if len(mixed) > 100:
                    values[f"{start}.shuffled.mean"], values[f"{start}.shuffled.reach"] = numbers(statistics.mean(mixed)), f"{100 * sum(x >= value for x in mixed) / len(mixed):.1f}"
                    values[f"{start}.shuffled.least"], values[f"{start}.shuffled.most"] = numbers(mixed[round(0.025 * (len(mixed) - 1))]), numbers(mixed[round(0.975 * (len(mixed) - 1))])
                if name != "scedc-qtm" and error:
                    long.setdefault((word, lags), []).append((value, value / error, max(sum(kinds, [])), sum(x >= value for x in sum(kinds, [])), 100 * sum(x >= value for x in mixed) / len(mixed)))
        for lags in LAGS_OF_THE_COUNT:                                          # with larger and larger main events
            x = [one["observed"][label]["by lag"][lags][0] for label in ("1", "1.5", "2", "2.5", "3")]
            if None not in x:
                for key, value in (("least", min(x)), ("most", max(x)), ("first", x[0]), ("last", x[-1])):
                    values[f"before.sizes.{name}.{lags}.{key}"] = numbers(value)
            value, error = one["observed"]["1.5"]["far"][lags][:2]
            if value is not None:
                values[f"before.{name}.far.{lags}.value"], values[f"before.{name}.far.{lags}.error"] = numbers(value), f"{error:.2f}"
                if name != "scedc-qtm":
                    ring_beyond.setdefault(lags, []).append(abs(value) / error)
            inside, of = one["observed"]["1.5"]["inside"][lags]
            if of:
                values[f"before.{name}.inside.{lags}"] = f"{100 * inside / of:.0f}"
        reach, open_ = None, True
        for ring, (value, error, *_) in one["observed"]["1.5"]["by distance"]["0 to 10 days"].items():
            start, path = f"before.ring.{name}.{ring}", f"0 to 10 days, {ring}"
            values[f"{start}.value"], values[f"{start}.error"], values[f"{start}.times"] = numbers(value), f"{error:.2f}", f"{value / error:.1f}"
            for key, world in (("endless", "no end"), ("near", "ends at 100 km")):
                x = [v for v in worlds[world]["asymmetry"]["1.5"][path] if v is not None]
                values[f"{start}.{key}"], values[f"{start}.{key}.spread"] = numbers(statistics.mean(x)), f"{statistics.stdev(x):.2f}"
                values[f"{start}.{key}.least"], values[f"{start}.{key}.most"] = numbers(min(x)), numbers(max(x))
            open_ = open_ and value > 2 * error
            reach = ring.split()[2] if open_ else reach
        values[f"before.ring.{name}.reach"] = reach
        for label, short in (("above the highest threshold", f"top.{name}"), ("in the years of QTM", "years")):
            for kind, word in (("1.5", ""), ("3", ".largest")) if label in one["others"] else ():
                for lags, (value, error, *_) in one["others"][label]["asymmetry"][kind]["by lag"].items():
                    if value is not None:
                        values[f"before.{short}{word}.{lags}.value"], values[f"before.{short}{word}.{lags}.error"] = numbers(value), f"{error:.2f}"
    wider = [row[1] / row[6] for name, one in body["catalogues"].items() if name != "scedc-qtm" for row in (one["observed"]["1.5"]["by lag"]["300 to 1000 days"],)]
    values["before.wider.least"], values["before.wider.most"] = f"{min(wider):.1f}", f"{max(wider):.1f}"
    for lags, times in ring_beyond.items():
        values[f"before.long.far.{lags}.times.most"] = f"{max(times):.1f}"
    for (word, lags), rows in long.items():
        value, times, most, reached, mixed = zip(*rows)
        start = f"before.long{word}.{lags}"
        values[f"{start}.of"], values[f"{start}.least"], values[f"{start}.most"] = str(len(rows)), numbers(min(value)), numbers(max(value))
        values[f"{start}.times.least"], values[f"{start}.times.most"] = f"{min(times):.1f}", f"{max(times):.1f}"
        values[f"{start}.ends.most"], values[f"{start}.reach"], values[f"{start}.shuffled.reach.most"] = numbers(max(most)), str(sum(reached)), f"{max(mixed):.1f}"
    for name, one in first["catalogues"].items():
        for lags, (value, error, events, *_) in one["observed"]["1.5"]["by lag"].items():
            if value is None:
                continue
            start = f"loose.{name}.{lags}"
            values[f"{start}.value"], values[f"{start}.error"], values[f"{start}.events"] = numbers(value), f"{error:.2f}", whole_number(events)
            x = one["worlds"]["no end"]["asymmetry"]["1.5"][lags]
            values[f"{start}.endless.mean"], values[f"{start}.endless.least"], values[f"{start}.endless.most"] = numbers(statistics.mean(x)), numbers(min(x)), numbers(max(x))


def split_count(values, body):
    """The count before and after large events in catalogues drawn from the law with two parts (split_count.py): two.<catalogue>[.largest|.smaller].<lags>.mean|least|most|of|reach, reach being the
    number of catalogues with a value as large as the observed one; equal.* the same for two equal parts, the complete law; two.<catalogue>.alpha: alpha of the pairs above the boundary."""
    if not body:
        return
    for name, one in body["catalogues"].items():
        values[f"two.{name}.alpha"] = signed(one["alpha of the old pairs"], 2).lstrip("+")
        for world, word in (("two parts", "two"), ("equal parts", "equal")):
            for label, kind in (("1.5", ""), ("3", ".largest"), ("1.5 to 3", ".smaller")):
                for lags, x in one["worlds"][world]["asymmetry"][label].items():
                    seen, x = one["observed"][label]["by lag"][lags][0], [v for v in x if v is not None]
                    if len(x) < 2 or seen is None:
                        continue
                    key = f"{word}.{name}{kind}.{lags}"
                    values[f"{key}.mean"], values[f"{key}.least"], values[f"{key}.most"] = signed(statistics.mean(x), 2), signed(min(x), 2), signed(max(x), 2)
                    values[f"{key}.of"], values[f"{key}.reach"] = str(len(x)), str(sum(v >= seen for v in x))


def learned(values, body):
    """The test with later events when the background goes on learning from them (updated_background.py): learned.<catalogue>.<limit>.gain|size|error|times|place|place_error|place_times, the gain against the
    complete law with the same kind of background; learned.<limit>.least|most.size and .times.least|most over the catalogues; learned.<catalogue>.<law>.better: what learning adds to the log-likelihood of a law;
    learned.worlds.<world>.<limit>.rejected|kept_rejected|of|least|most (gains; "kept": with the background of the protocol), over the synthetic catalogues."""
    if not body:
        return
    rejected = lambda gain, error: gain < -2 * error                                                                                                           # noqa: E731
    every, worlds = {}, {}
    for name, one in body["catalogues"].items():
        for limit, row in one["observed"]["laws"].items():
            values[f"learned.{name}.{limit}.better"] = f"{row['gain by learning']:,.0f}"
            if "learned" not in row:
                continue
            new, key = row["learned"], f"learned.{name}.{limit}"
            values[f"{key}.gain"], values[f"{key}.size"], values[f"{key}.error"] = signed(new["gain"], 0), f"{abs(new['gain']):,.0f}", f"{new['error']:.0f}"
            values[f"{key}.place"], values[f"{key}.place_error"] = signed(new["gain_by_place_and_time"], 0), f"{new['error_of_the_gain_by_place_and_time']:.0f}"
            values[f"{key}.times"], values[f"{key}.place_times"] = f"{abs(new['gain']) / new['error']:.1f}", f"{abs(new['gain_by_place_and_time']) / new['error_of_the_gain_by_place_and_time']:.1f}"
            values[f"{key}.rejected"], values[f"{key}.place_rejected"] = ("yes" if rejected(new[a], new[b]) else "no" for a, b in (("gain", "error"), ("gain_by_place_and_time", "error_of_the_gain_by_place_and_time")))
            every.setdefault(limit, []).append((new["gain"], abs(new["gain"]) / new["error"], 100 * new["gain"] / row["kept"]["gain"], rejected(new["gain"], new["error"]),
                                                rejected(new["gain_by_place_and_time"], new["error_of_the_gain_by_place_and_time"])))
        for world, rows in one["worlds"].items():
            for limit, row in rows["laws"].items():
                worlds.setdefault((world, limit), []).extend(zip(row["learned"]["gain"], row["learned"]["error"], row["kept"]["gain"], row["kept"]["error"]))
    for limit, rows in every.items():
        gain, times, part, lost, placed = zip(*rows)
        values[f"learned.{limit}.size.least"], values[f"learned.{limit}.size.most"] = f"{min(map(abs, gain)):,.0f}", f"{max(map(abs, gain)):,.0f}"
        values[f"learned.{limit}.times.least"], values[f"learned.{limit}.times.most"] = f"{min(times):.1f}", f"{max(times):.1f}"
        values[f"learned.{limit}.part.least"], values[f"learned.{limit}.part.most"] = f"{min(part):.0f}", f"{max(part):.0f}"
        values[f"learned.{limit}.rejected"], values[f"learned.{limit}.place_rejected"] = str(sum(lost)), str(sum(placed))
    better = [one["observed"]["laws"]["complete"]["gain by learning"] for one in body["catalogues"].values()]
    values["learned.complete.better.least"], values["learned.complete.better.most"] = f"{min(better):,.0f}", f"{max(better):,.0f}"
    for (world, limit), rows in worlds.items():
        key = f"learned.worlds.{world}.{limit}"
        values[f"{key}.of"], values[f"{key}.rejected"], values[f"{key}.kept_rejected"] = str(len(rows)), str(sum(rejected(a, b) for a, b, _, _ in rows)), str(sum(rejected(c, d) for _, _, c, d in rows))
        values[f"{key}.least"], values[f"{key}.most"] = signed(min(a for a, *_ in rows), 0), signed(max(a for a, *_ in rows), 0)


def fitted_gains(values, body):
    """The gain of a law that ends on the events of the fit, in observed and in synthetic catalogues: fitted.*"""
    if not body:
        return
    every = body["catalogues"]
    for group, names in groups_of(every).items():
        for limit in next(iter(every.values()))["observed"]:
            rows = {"observed": [every[name]["observed"][limit] for name in names],
                    "versions": [row[limit] for name in names for version, row in every[name]["observed, other backgrounds"].items() if version != "even" and limit in row],
                    **{kind: sum((every[name]["synthetic"][words][limit] for name in names if words in every[name]["synthetic"]), []) for kind, words in KINDS.items()}}
            for kind, x in rows.items():
                if not x:
                    continue
                key = f"fitted.{group}.{kind}.{limit}"
                values[f"{key}.of"], values[f"{key}.negative"], values[f"{key}.positive"] = str(len(x)), str(sum(one < 0 for one in x)), str(sum(one > 0 for one in x))
                for end, one in (("least", min(x)), ("most", max(x))):
                    values[f"{key}.{end}"], values[f"{key}.{end}.size"] = signed(one, 0), f"{abs(one):,.0f}"


def judge_reports(values, folder):
    """The reports of judge_limit.py for the catalogues of the article against the stored results: judge.reports, how many; judge.points and judge.units, the largest difference of a share,
    a change or a gain; judge.minutes.least|most, what they took without synthetic catalogues."""
    paths, blocks = sorted((folder / "judge_limit").glob("*.json")), read(folder / "later_blocks.json")
    if not (paths and blocks):
        return
    points, units, minutes = [], [], []
    for path in paths:
        name, limit = path.stem.split(", ")
        body, place = read(path), next(folder.parent.glob(f"limits/{name}-{blocks['catalogues'][name]['smallest_magnitude']}"))
        assert body["background"] == background_of(folder.parent, name) and not body["synthetic"], path.name
        whole, fits = read(place / "complete.json"), body["fits"][body["background"]]
        assert body["events"] == whole["events"], path.name
        points.append(100 * abs(fits["complete"]["background_share"] - whole["background_share"]))
        for mine, theirs in (("matched", "matched"), ("whole integral", "whole")):
            stored = read(place / f"{limit}, {theirs}.json")
            points += [abs(fits[mine]["change_percent"] - stored["change_percent"]), 100 * abs(fits[mine]["same_origin"] - stored["same_origin"])]
        for version, rows in body["fits"].items():                              # the other backgrounds
            stored = read(folder.parent / "smoothings" / place.name / f"{version}.json")["limits"]
            points += [abs(rows[mine]["change_percent"] - stored[f"{limit}, {theirs}"]["change_percent"]) for mine, theirs in (("matched", "matched"), ("whole integral", "whole"))
                       if f"{limit}, {theirs}" in stored]
        law = blocks["catalogues"][name]["laws"][f"{limit}, matched; with its limit"]
        units += [abs(body["later"][mine] - law[theirs]) for mine, theirs in (("gain", "gain"), ("error", "error_from_20_blocks"), ("gain_scaled", "gain_by_place_and_time"),
                                                                                ("error_scaled", "error_of_the_gain_by_place_and_time"))]
        minutes.append(body["seconds"] / 60)
    values["judge.reports"], values["judge.points"], values["judge.units"] = str(len(paths)), f"{math.ceil(100 * max(points)) / 100:.2f}", f"{max(units):.1f}"
    values["judge.minutes.least"], values["judge.minutes.most"] = f"{min(minutes):.0f}", f"{max(minutes):.0f}"


def background_of(folder, name):
    """The background that the later events chose for a catalogue."""
    return json.loads((folder / "choice" / f"{name}.json").read_text(encoding="utf-8"))["chosen"]


def control(values, found, observed, known, put):
    """How the later events judge an end in synthetic catalogues whose law is known. For the laws without an end ("endless") and those that end at 300 days ("ends"), with the background that the
    events of each catalogue chose ("chosen"), one smoothed like the true one ("right") or the true one itself ("known"), as the laws stand ("raw") or by place and time only ("placed"):
    control.<world>.<background>.<limit>.<part>.rejected|favoured|of|least|most, the same with "regional" or the name of a catalogue after control., and for a catalogue also .beyond, the number of synthetic
    catalogues that lose at least as much as the observed one. control.<world>.<background>.excess.least|most|mean: by how many per cent the law without an end expects more later events
    than there are. control.<catalogue or regional>.ends.cost.least|most: units that the end at 300 days, which is true, gains with the true background and not with one smoothed like it."""
    if not found:
        return
    values["control.draws"] = str(found["draws"])
    for name, body in (known or {"catalogues": {}})["catalogues"].items():
        for world, one in body.items():
            found["catalogues"][name][world]["with the background known"] = one
    costs = {name: [k - r for k, r in zip(*(body["law that ends at 300 days"][of]["300 days, matched"]["gain"] for of in ("with the background known", "with the right background")))]
             for name, body in found["catalogues"].items() if "with the background known" in body["law that ends at 300 days"]}      # of estimating the background, for the end that is true
    for start, x in (*((f"control.{name}", one) for name, one in costs.items()), ("control.regional", sum((one for name, one in costs.items() if name != "comcat-global"), []))):
        if x:
            values[f"{start}.ends.cost.least"], values[f"{start}.ends.cost.most"] = signed(min(x), 0).lstrip("+"), signed(max(x), 0).lstrip("+")
    limits = ("300 days, matched", "1000 days, matched", "3000 days, matched", "10000 days, matched", "100 km, matched")
    for world, short in (("law without end", "endless"), ("law that ends at 300 days", "ends")):
        values[f"control.{short}.catalogues"] = str(sum(body[world]["catalogues"] for body in found["catalogues"].values()))
        values[f"control.{short}.right_chosen"] = str(sum(body[world]["right_background_chosen"] for body in found["catalogues"].values()))
        for which, of in (("chosen", "with the background chosen"), ("right", "with the right background"), ("known", "with the background known")):
            excess = {name: [100 * (x / n - 1) for x, n in zip(body[world][of]["expected_without_an_end"], body[world][of]["later_events"])] for name, body in found["catalogues"].items()
                      if of in body[world]}
            if not excess:
                continue
            for start, x in ((f"control.{short}.{which}", sum(excess.values(), [])), *((f"control.{name}.{short}.{which}", one) for name, one in excess.items())):
                values[f"{start}.excess.least"], values[f"{start}.excess.most"], values[f"{start}.excess.mean"] = signed(min(x), 1), signed(max(x), 1), signed(statistics.mean(x), 1)
            for limit in limits:
                for part, (gain, error) in {"raw": ("gain", "error"), "placed": ("gain_by_place_and_time", "error_of_the_gain_by_place_and_time")}.items():
                    every, beyond = {}, {}
                    for name, body in found["catalogues"].items():
                        if limit not in body[world].get(of, ()):
                            continue
                        rows, key = list(zip(body[world][of][limit][gain], body[world][of][limit][error])), f"control.{name}.{short}.{which}.{limit}.{part}"
                        gains, seen = [x for x, _ in rows], observed["catalogues"][name]["laws"][limit.split(",")[0]][gain]
                        values[f"{key}.rejected"], values[f"{key}.favoured"] = str(sum(x < -2 * e for x, e in rows)), str(sum(x > 2 * e for x, e in rows))
                        beyond[name] = sum(x <= seen for x in gains)
                        values[f"{key}.beyond"], values[f"{key}.of"] = str(beyond[name]), str(len(rows))
                        for end, x in (("least", min(gains)), ("most", max(gains)), ("mean", statistics.mean(gains))):
                            put(name, f"{key}.{end}", x, signed(x, 0))
                            put(name, f"{key}.{end}.size", abs(x), f"{abs(x):,.0f}")
                        every[name] = rows
                    for start, rows in (("control", sum(every.values(), [])), ("control.regional", sum((rows for name, rows in every.items() if name != "comcat-global"), []))):
                        if rows:
                            key, gains = f"{start}.{short}.{which}.{limit}.{part}", [x for x, _ in rows]
                            values[f"{key}.rejected"], values[f"{key}.favoured"], values[f"{key}.of"] = str(sum(x < -2 * e for x, e in rows)), str(sum(x > 2 * e for x, e in rows)), str(len(rows))
                            values[f"{key}.least"], values[f"{key}.most"] = signed(min(gains), 0), signed(max(gains), 0)
                            values[f"{key}.least.gained"], values[f"{key}.most.gained"] = signed(min(gains), 0).lstrip("+"), signed(max(gains), 0).lstrip("+")
                            values[f"{key}.beyond"] = str(sum(n for name, n in beyond.items() if start == "control" or name != "comcat-global"))
    regional = [body[world]["with the background chosen"]["100 km, matched"] for name, body in found["catalogues"].items() if name != "comcat-global" for world in body]
    values["control.regional.chosen.100 km.rejected"] = str(sum(x < -2 * e for one in regional for x, e in zip(one["gain"], one["error"])))          # false in both kinds of catalogues
    values["control.regional.chosen.100 km.of"] = str(sum(len(one["gain"]) for one in regional))


def later_event_terms(name, key, base, later, logs, put):
    """Summarise log(rate under the 300-day law / rate under the complete law) without refitting."""
    ratios = base["log_ratio_by_event"]
    n = len(ratios)
    if (not base["catalogue"] == name == later["catalogue"] or base["smoothing"] != later["background"] or
            any(base[field] != later[field] for field in ("smallest_magnitude", "first_events", "later_events")) or
            n != later["later_events"] or not n or not all(map(math.isfinite, ratios))):
        raise ValueError(f"Invalid later log rate ratios for {name}")
    total = math.fsum(ratios)
    if not all(math.isclose(total, x, rel_tol=0, abs_tol=1e-7) for x in (base["D"], logs)):
        raise ValueError(f"Later log rate ratios do not reproduce the rate term for {name}")

    ordered = sorted(ratios)
    losses = sum(x < 0 for x in ordered)
    lower = 100 * losses / n
    median = statistics.median(ordered)
    tail = n // 20
    trimmed = math.fsum(ordered[tail:n - tail])
    without_losses = math.fsum(ordered[tail:])
    put(name, f"{key}.lower", lower, f"{lower:.0f}")
    put(name, f"{key}.lower.fine", lower, f"{lower:.1f}")
    put(name, f"{key}.median", median, signed(median, 4))
    put(name, f"{key}.tail", tail, whole_number(tail))
    put(name, f"{key}.trimmed", trimmed, signed(trimmed, 0))
    put(name, f"{key}.without_losses", without_losses, signed(without_losses, 0))
    if total < 0 < ordered[-1]:
        # Keep every gain. The remaining sum increases with each successive loss removed.
        low, high = 0, losses
        while high - low > 1:
            mid = (low + high) // 2
            if math.fsum(ordered[mid:]) > 0:
                high = mid
            else:
                low = mid
        put(name, f"{key}.crossover", high, whole_number(high))
        put(name, f"{key}.crossover.percent", 100 * high / n, f"{100 * high / n:.2f}")


def collect(values, folder, sets):
    widest = {}                                                                 # limit -> changes with the eight Gaussian backgrounds of every catalogue
    numbers = {}                                                                # key without the catalogue -> its numbers, for the spans
    timed = (read(folder / "timing.json") or {"fits": {}})["fits"]                # by time_fits.py, on the idle computer

    def put(name, key, x, shown):
        values[key] = shown
        numbers.setdefault(key.replace(f".{name}.", "."), {})[name] = (x, shown)

    for path in sorted((folder / "development" / "limits").glob("*/complete.json")):                              # the catalogues with which the programs were written
        name, floor = path.parent.name.rsplit("-", 1)
        values[f"model.{name}.{floor}.events"] = f"{read(path)['events']:,}"
    losses, california = [], []                                                # by 300 days: with every Gaussian background but the chosen one; with at least 5 km
    event_rows = zone_values.load(folder.parent)["catalogues"]
    for name, floors in sets.items():
        main, counts = floors[min(1, len(floors) - 1)], []
        for floor in floors:
            place = folder / "limits" / f"{name}-{floor}"
            whole = read(place / "complete.json")
            if not whole:
                continue
            counts.append(f"{whole['events']:,}")
            b = whole["background_share"]
            for at in {str(floor), "main"} if floor == main else {str(floor)}:
                start = f"model.{name}.{at}"
                put(name, f"{start}.share", 100 * b, f"{100 * b:.1f}")
                put(name, f"{start}.events", whole["events"], f"{whole['events']:,}")
                put(name, f"{start}.years", whole["span_days"], f"{whole['span_days'] / 365.25:.0f}")
                for days, count in whole["direct_aftershocks_per_event_within_days"].items():
                    put(name, f"{start}.within.{days}", count, f"{count:.2f}")
                values[f"{start}.halves"] = " and ".join(f"{n:,}" for n in whole["events_in_each_half_of_the_time"])
                p, c = whole["law"]["p"], whole["law"]["c"]                         # the power law can be summed to infinite time only if p > 1
                ever = whole["direct_aftershocks_per_event_within_days"]["3650"] / (1 - (1 + 3650 / c) ** (1 - p)) if p > 1 else math.inf
                put(name, f"{start}.within.ever", ever, f"{ever:.2f}")
                put(name, f"{start}.decade", 100 * (1 - 10 ** (1 - p)), f"{100 * (1 - 10 ** (1 - p)):.0f}")
                put(name, f"{start}.years_until_one", c * (1 - 1 / ever) ** (-1 / (p - 1)) / 365.25 if 1 < ever < math.inf else math.inf,
                    f"{c * (1 - 1 / ever) ** (-1 / (p - 1)) / 365.25:,.0f}" if 1 < ever < math.inf else "never")
                left_out = 100 * whole["events_left_out"] / (whole["events_left_out"] + whole["events"])
                put(name, f"{start}.left_out", left_out, f"{left_out:.1f}")
                spent = timed.get(f"{name}-{floor}", whole)["seconds"]
                put(name, f"{start}.seconds", spent, f"{spent:.0f}")
                put(name, f"{start}.minutes", spent, f"{spent / 60:.1f}")
                put(name, f"{start}.passes", whole["passes"], f"{whole['passes']:,}")
                put(name, f"{start}.outside", whole["expected_outside_the_region_percent"], f"{whole['expected_outside_the_region_percent']:.1f}")
                for days in (300, 1000) if at == "main" else ():
                    row, span, c = read(place / f"{days} days, matched.json"), whole["span_days"], whole["law"]["c"]
                    if row:
                        rough = 100 * (math.log(span / days) - 1 + days / span) / (math.log(span / c) - 1)
                        put(name, f"rough.{name}.{days}", rough, f"{rough:.1f}")
                        put(name, f"rough.{name}.{days}.times", rough / row["lost_percent"], f"{rough / row['lost_percent']:.1f}")
                for constant, digits in (("k0", ".3g"), ("alpha", ".2f"), ("c", ".2g"), ("p", ".2f"), ("D", ".2g"), ("gamma", ".2f"), ("q", ".2f")):
                    put(name, f"{start}.{constant}", whole["law"][constant], f"{whole['law'][constant]:{digits}}")
                for path in place.glob("*.json"):
                    row = read(path)
                    if "limit" not in row:
                        continue
                    key, change = f"{start}.{row['limit']}", row["change_percent"]
                    put(name, f"{key}.change", change, signed(change))
                    put(name, f"{key}.size", abs(change), f"{abs(change):.1f}")
                    values[f"{key}.mark"] = "" if row["converged"] and not row["at_the_edge_of_the_box"] else "^a^"
                    put(name, f"{key}.points", change * b, signed(change * b))
                    put(name, f"{key}.points.size", abs(change * b), f"{abs(change * b):.1f}")
                    put(name, f"{key}.same", row["same_origin"], f"{100 * row['same_origin']:.1f}")
                    moved = abs(change / 100 * b * whole["events"])
                    put(name, f"{key}.moved", moved, f"{round(moved, 2 - len(str(int(moved)))):,.0f}")
                    put(name, f"{key}.pairs", row["pairs"] / whole["pairs"], f"{100 * row['pairs'] / whole['pairs']:.1f}")
                    if "log_likelihood_gain" in row:
                        put(name, f"{key}.gain", row["log_likelihood_gain"], signed(row["log_likelihood_gain"], 0))
                        put(name, f"{key}.gain.size", abs(row["log_likelihood_gain"]), f"{abs(row['log_likelihood_gain']):,.0f}")
                    if "lost_percent" in row:
                        for measure, field, show in (("lost", "lost_percent", "{:.1f}".format), ("own", "lost_percent_by_its_own_law", "{:.1f}".format), ("predicted", "predicted_change_percent", signed),
                                                     ("shapes", "change_with_the_same_shapes_percent", signed), ("restored", "restored_change_percent", signed)):
                            put(name, f"{key}.{measure}", row[field], show(row[field]))
                        if row["lost_percent"]:
                            seen = 100 * row["lost_percent_by_its_own_law"] / row["lost_percent"]
                            put(name, f"{key}.own_over_lost", seen, f"{seen:.0f}")
                        shapes, predicted = row["change_with_the_same_shapes_percent"], row["predicted_change_percent"]
                        put(name, f"{key}.shapes.size", abs(shapes), f"{abs(shapes):.1f}")
                        put(name, f"{key}.predicted.size", abs(predicted), f"{abs(predicted):.1f}")
                        put(name, f"{key}.restored.size", abs(row["restored_change_percent"]), f"{abs(row['restored_change_percent']):.1f}")
                        if predicted:
                            put(name, f"{key}.shapes_over_predicted", 100 * shapes / predicted, f"{100 * shapes / predicted:.0f}")
                            put(name, f"{key}.change_over_predicted", 100 * change / predicted, f"{100 * change / predicted:.0f}")
                        for size, lost in row["lost_percent_by_magnitude_of_the_source"].items():
                            if lost is not None:
                                put(name, f"{key}.lost.{size}", lost, f"{lost:.1f}")
        if counts:
            values[f"model.events.{name}"] = ", ".join(counts)
        choice = read(folder / "choice" / f"{name}.json")
        if choice:
            values[f"background.{name}.chosen"] = SHOWN[choice["chosen"]]
            best = choice["smoothings"][choice["chosen"]]["later_log_likelihood"]
            for version, row in choice["smoothings"].items():
                put(name, f"choice.{name}.{SHORT[version]}", row["later_log_likelihood"] - best, signed(row["later_log_likelihood"] - best, 0))
        ratios, gaussians = [], {}
        for version, short in SHORT.items():
            row = read(folder / "smoothings" / f"{name}-{main}" / f"{version}.json")
            if row:
                share = row["complete"]["background_share"]
                put(name, f"background.{name}.{short}.share", 100 * share, f"{100 * share:.1f}")
                put(name, f"background.{name}.{short}.share.fine", 100 * share, f"{100 * share:.2f}")
                for limit, fit in row["limits"].items():
                    put(name, f"background.{name}.{short}.{limit}", fit["change_percent"], signed(fit["change_percent"]))
                    put(name, f"background.{name}.{short}.{limit}.points", fit["change_percent"] * share, signed(fit["change_percent"] * share))
                    put(name, f"background.{name}.{short}.{limit}.points.size", abs(fit["change_percent"] * share), f"{abs(fit['change_percent'] * share):.1f}")
                    put(name, f"background.{name}.{short}.{limit}.predicted", fit["predicted_change_percent"], signed(fit["predicted_change_percent"]))
                    put(name, f"background.{name}.{short}.{limit}.size", abs(fit["change_percent"]), f"{abs(fit['change_percent']):.1f}")
                    put(name, f"background.{name}.{short}.{limit}.same", fit["same_origin"], f"{100 * fit['same_origin']:.1f}")
                    put(name, f"background.{name}.{short}.{limit}.share", 100 * fit["background_share"], f"{100 * fit['background_share']:.1f}")
                    if limit == "300 days, matched" and short.isdigit() and name.startswith("sc"):
                        california.append(fit["change_percent"])
                    if short != "even":
                        gaussians.setdefault(limit, []).append(fit["change_percent"])
                    if limit == "300 days, matched" and short != "even":
                        ratios.append(fit["change_percent"] / fit["predicted_change_percent"])
        for limit, changes in gaussians.items():
            widest.setdefault(limit, []).extend(changes)
            if min(changes) > 0:
                put(name, f"gaussians.{name}.{limit}.factor", max(changes) / min(changes), f"{max(changes) / min(changes):.1f}")
            for end, x in (("least", min(changes)), ("most", max(changes))):
                values[f"gaussians.{name}.{limit}.{end}"], values[f"gaussians.{name}.{limit}.{end}.size"] = signed(x), f"{abs(x):.1f}"
        if ratios:                                                              # measured change over predicted change, all the Gaussian backgrounds
            put(name, f"ratio.{name}.least", min(ratios), f"{min(ratios):.2f}")
            put(name, f"ratio.{name}.most", max(ratios), f"{max(ratios):.2f}")
        later = read(folder / "later" / f"{name}-{main}.json")
        if later:
            put(name, f"later.{name}.events", later["later_events"], f"{later['later_events']:,}")
            for limit in ("300 days", "1000 days"):                             # the law fitted with the whole integral against the matched one, each one as it is used
                whole, matched = (later["scores"].get(key, {}).get("gain") for key in (f"{limit}, whole; without a limit", f"{limit}, matched; with its limit"))
                if whole is not None and matched is not None:
                    values[f"later.{name}.{limit}, whole.better"] = "yes" if whole > matched else "no"
            for label, row in later["scores"].items():
                limit, use = label.split("; ")
                if use == "with its limit" or f"{limit}; with its limit" not in later["scores"]:
                    key = f"later.{name}.{limit}"
                else:
                    key = f"later.{name}.{limit} without"
                put(name, f"{key}.gain", row["gain"], signed(row["gain"], 0))
                put(name, f"{key}.size", abs(row["gain"]), f"{abs(row['gain']):,.0f}")
                put(name, f"{key}.error", row["gain_error"], f"{row['gain_error']:.0f}")
                put(name, f"{key}.times", abs(row["gain"]) / (row["gain_error"] or 1), f"{abs(row['gain']) / (row['gain_error'] or 1):.1f}")
                put(name, f"{key}.errors", row["gain"] / (row["gain_error"] or 1), signed(row["gain"] / (row["gain_error"] or 1)))
                put(name, f"{key}.per_thousand", 1000 * row["gain"] / later["later_events"], signed(1000 * row["gain"] / later["later_events"]))
                saved = later["scores"]["complete; without a limit"]["later_expected"] - row["later_expected"]     # expected by the complete law and not by this one
                logs, worst = row["gain"] - saved, row["gain_of_the_worst_percent_of_the_events"]
                if label == "300 days, matched; with its limit":
                    later_event_terms(name, key, event_rows.pop(name), later, logs, put)
                for term, x in (("logs", logs), ("saved", saved), ("worst", worst), ("rest", logs - worst)):
                    put(name, f"{key}.{term}", x, signed(x, 0))
                    put(name, f"{key}.{term}.size", abs(x), f"{abs(x):,.0f}")
                if logs < 0:
                    put(name, f"{key}.worst_of_logs", 100 * worst / logs, f"{100 * worst / logs:.0f}")
            for version, rows in later["other_backgrounds"].items():
                gain = rows["300 days, matched; with its limit"]["gain"] - rows["complete; without a limit"]["gain"]
                put(name, f"later.{name}.{SHORT[version]}.300 days, matched.gain", gain, signed(gain, 0))
                losses.append(-gain)
        others = read(folder / "others" / f"{name}-{main}.json")
        if others:
            for label, rows in others["fits"].items():
                label = "epicentres" if label.startswith("epicentres moved") else label              # 2 km, 10 km in the global catalogue
                put(name, f"others.{name}.{label}.share", 100 * rows["complete"]["background_share"], f"{100 * rows['complete']['background_share']:.1f}")
                for limit, row in rows.items():
                    if row["change_percent"] is not None:
                        key = f"others.{name}.{label}" + ("" if limit == "complete" else f".{limit}")
                        put(name, key, row["change_percent"], signed(row["change_percent"]))
                        put(name, f"{key}.size", abs(row["change_percent"]), f"{abs(row['change_percent']):.1f}")
    if event_rows:
        raise ValueError(f"Missing 300-day scores for {sorted(event_rows)}")
    trimmed = [pair for name, pair in numbers["later.300 days, matched.trimmed"].items() if name != "scsn-hs2011"]
    values["later.but.scsn-hs2011.300 days, matched.trimmed.smallest"] = min(trimmed)[1]
    values["later.but.scsn-hs2011.300 days, matched.trimmed.largest"] = max(trimmed)[1]
    for name, row in (read(folder / "added" / "worst_events.json") or {"catalogues": {}})["catalogues"].items():
        origin, share = row["older_origins_of_the_worst"], row["most_probable_origin_older_than_300_days_percent"]
        put(name, f"worst.{name}.old", share["worst"], f"{share['worst']:.0f}")
        put(name, f"worst.{name}.old_of_all", share["all"], f"{share['all']:.0f}")
        put(name, f"worst.{name}.magnitude", origin["magnitude_median"], f"{origin['magnitude_median']:.1f}")
        put(name, f"worst.{name}.metres", origin["distance_km_median"], f"{round(1000 * origin['distance_km_median'], -1):.0f}")
        put(name, f"worst.{name}.km", origin["distance_km_median"], f"{origin['distance_km_median']:.1f}")
        put(name, f"worst.{name}.days", origin["lag_days_median"], f"{round(origin['lag_days_median'], -1):.0f}")
    others = [x for name, (x, _) in numbers.get("model.main.300 days, matched.gain.size", {}).items() if name != "scedc-qtm"]
    if others:                                                                  # QTM is the one where the law that ends fits better
        values["others.but.scedc-qtm.gain.least"], values["others.but.scedc-qtm.gain.most"] = f"{min(others):,.0f}", f"{max(others):,.0f}"
    if california:
        values["california.5 km.300 days, matched.least"], values["california.5 km.300 days, matched.most"] = f"{min(california):.0f}", f"{max(california):.0f}"
    if losses:
        values["later.others.300 days, matched.least"], values["later.others.300 days, matched.most"] = f"{min(losses):,.0f}", f"{max(losses):,.0f}"
        values["later.others.300 days, matched.number"] = str(len(losses))
    same = [x for limit in ("100 km, matched", "300 days, matched", "1000 days, matched") for x, _ in numbers.get(f"model.main.{limit}.same", {}).values()]
    if same:
        values["same.main.least"] = str(math.floor(100 * min(same)))
    added(values, folder / "added", put)
    mass_values.collect(folder, sets, put)
    moved_q(values, folder)
    times = [x for name, (x, _) in numbers.get("blocks.300 days, matched.place_times", {}).items() if name != "scsn-hs2011"]
    if times:                                                                   # in HS2011 it is just below two
        values["blocks.but.scsn-hs2011.300 days, matched.place_times.least"], values["blocks.but.scsn-hs2011.300 days, matched.place_times.most"] = f"{min(times):.1f}", f"{max(times):.1f}"
    for key, rows in numbers.items():
        if len(rows) == len(sets):
            pairs = list(rows.values())
            values[f"span.{key}.smallest"], values[f"span.{key}.largest"] = min(pairs)[1], max(pairs)[1]
            values[f"span.{key}.most"] = max(pairs, key=lambda pair: abs(pair[0]))[1].lstrip("+\u2212")
        regional = [pair for name, pair in rows.items() if name != "comcat-global"]
        if len(regional) == len(sets) - 1:
            values[f"regional.{key}.smallest"], values[f"regional.{key}.largest"] = min(regional)[1], max(regional)[1]
            values[f"regional.{key}.most"] = max(regional, key=lambda pair: abs(pair[0]))[1].lstrip("+\u2212")
    known, changes, by_source, signs, failed, spread, right_gains, wrong_gains = {}, {}, {}, {}, 0, {}, {}, {}
    for path in sorted((folder / "synthetic").glob("*.json")):
        body = read(path)
        if "fits" not in body:
            failed += 1
            continue
        kind, law = body["world"].split()[0], "ends" if body["world"].endswith("ends") else "endless"
        for version, rows in body["fits"].items():
            fitted = "right" if (kind == "smooth") == (version == "20 neighbours") else "wrong"
            for limit, row in rows.items():
                known.setdefault((kind, law, fitted, limit), []).append((row["error_percent"], abs(row["error_percent"]), 100 * row["right_origin"], row.get("change_percent", 0.0)))
                source = body["catalogue"].split()[2]
                by_source.setdefault((kind, law, fitted, limit), {}).setdefault(source, []).append((abs(row["error_percent"]), 100 * (rows["complete"]["right_origin"] - row["right_origin"])))
                changes.setdefault((source, law, limit), []).append(row.get("change_percent", 0.0))
                if "log_likelihood_gain" in row:
                    signs.setdefault((law, limit), []).append(row["log_likelihood_gain"])
                    if limit == "300 days and 100 km, matched" and fitted == "right":
                        right_gains.setdefault((body["catalogue"].split()[2], kind, law), []).append(row["log_likelihood_gain"])
                    if (law, fitted, limit) == ("ends", "wrong", "300 days, matched"):
                        wrong_gains.setdefault((source, kind), []).append(row["log_likelihood_gain"])
                if fitted == "right":
                    spread.setdefault(limit, {}).setdefault((source, kind, law), []).append(row["error_percent"])
    for (kind, law, fitted, limit), rows in known.items():
        key = f"known.{kind}.{law}.{fitted}.{limit}"
        error, miss, right, change = (statistics.mean(column) for column in zip(*rows))
        values[f"{key}.error"], values[f"{key}.miss"], values[f"{key}.right"], values[f"{key}.change"] = signed(error), f"{miss:.1f}", f"{right:.1f}", signed(change)
        values[f"{key}.least"], values[f"{key}.most"], values[f"{key}.size"] = signed(min(row[3] for row in rows)), signed(max(row[3] for row in rows)), f"{abs(change):.1f}"
        values[f"{key}.least.size"], values[f"{key}.most.size"] = (f"{abs(end(row[3] for row in rows)):.1f}" for end in (min, max))
        values[f"known.{kind}.{law}.catalogues"] = str(len(rows))
        misses, falls = zip(*((statistics.mean(x) for x in zip(*made)) for made in by_source[kind, law, fitted, limit].values()))
        values[f"{key}.miss_most"], values[f"{key}.fall_least"], values[f"{key}.fall_most"] = f"{max(misses):.1f}", f"{min(falls):.1f}", f"{max(falls):.1f}"
    for (source, law, limit), rows in changes.items():
        show = (lambda x: f"{x:.1f}") if min(rows) > 0 else signed
        values[f"known.from.{source}.{law}.{limit}.least"], values[f"known.from.{source}.{law}.{limit}.most"] = show(min(rows)), show(max(rows))
    values["known.failed"] = str(failed)
    for (source, kind), gains in wrong_gains.items():                           # a law with the true end in time against one without an end, on the fitted events, with the other background
        key = f"known.other_background.{source}.{kind}"
        values[f"{key}.lost"], values[f"{key}.of"] = str(sum(x < 0 for x in gains)), str(len(gains))
        if max(gains) < 0:
            values[f"{key}.loss.least"], values[f"{key}.loss.most"] = f"{-max(gains):.0f}", f"{-min(gains):.0f}"
    for limit, groups in spread.items():                                        # largest difference between the errors of the three catalogues of one model
        apart = max(max(errors) - min(errors) for errors in groups.values())
        values[f"known.spread.{limit}"] = f"{apart:.0f}"
    for (source, kind, law), gains in right_gains.items():
        values[f"match.{source}.{kind}.{law}.gain.least"], values[f"match.{source}.{kind}.{law}.gain.most"] = signed(min(gains), 0), signed(max(gains), 0)
        values[f"match.{source}.{kind}.{law}.gain.least.size"], values[f"match.{source}.{kind}.{law}.gain.most.size"] = f"{abs(min(gains)):,.0f}", f"{abs(max(gains)):,.0f}"
    for (law, limit), gains in signs.items():
        values[f"signs.{law}.{limit}.negative"], values[f"signs.{law}.{limit}.positive"] = str(sum(x < 0 for x in gains)), str(sum(x > 0 for x in gains))
        values[f"signs.{law}.{limit}.fits"] = str(len(gains))
    for law in ("endless", "ends"):
        errors = [row[0] for (_, one, fitted, limit), rows in known.items() if (one, fitted, limit) == (law, "right", "complete") for row in rows]
        values[f"known.too_high.{law}"], values[f"known.too_high.{law}.of"] = str(sum(x > 0 for x in errors)), str(len(errors))
    for law, limit in {(law, limit) for _, law, limit in changes}:
        every_one = [x for (_, one, other), rows in changes.items() if (one, other) == (law, limit) for x in rows]
        show = (lambda x: f"{x:.1f}") if min(every_one) > 0 else signed
        values[f"known.all.{law}.{limit}.change.least"], values[f"known.all.{law}.{limit}.change.most"] = show(min(every_one)), show(max(every_one))
    drawn = read(folder / "added" / "chance.json")
    if drawn and changes:                                                       # by 100 km in every synthetic catalogue whose law has no end
        rises = [x for (_, one, other), rows in changes.items() if (one, other) == ("endless", "100 km, matched") for x in rows]
        rises += [row["limits"]["100 km, matched"]["change_percent"] for body in drawn["catalogues"].values() for row in body["worlds"]["law without end"] if row["limits"]["100 km, matched"]["sound"]]
        values["synthetic.endless.100 km, matched.least"], values["synthetic.endless.100 km, matched.most"] = f"{min(rises):.1f}", f"{max(rises):.1f}"
    for law, limit in {(law, limit) for _, law, _, limit in known}:
        means = [statistics.mean(row[1] for row in rows) for (_, one, _, other), rows in known.items() if (one, other) == (law, limit)]
        values[f"known.all.{law}.{limit}.least"], values[f"known.all.{law}.{limit}.most"] = f"{min(means):.1f}", f"{max(means):.1f}"
    for limit, changes in widest.items():
        values[f"gaussians.{limit}.least"], values[f"gaussians.{limit}.most"] = f"{min(changes):.1f}", f"{max(changes):.1f}"
    calibration_values.collect(values, folder.parent)
    zone_values.collect(values, folder.parent)
    score_table_revision.collect(values, folder)
    every, same_origin = {}, {}
    for path in [path for part in ("limits", "smoothings", "others") for path in sorted((folder / part).rglob("*.json"))] + [folder / "added" / "strict_detections.json"]:
        body = read(path)
        if not body or path.stem == "even" or path.parent.parent.name == "smoothings" and body["background"] == background_of(folder, body["catalogue"]):
            continue
        groups = [{body["limit"]: body}] if "limit" in body else [body["limits"]] if "limits" in body else list(body.get("fits", {}).values())
        for rows in groups:
            for limit, row in rows.items():
                if limit != "complete" and row.get("change_percent") is not None and row["converged"] and not row["at_the_edge_of_the_box"]:
                    every.setdefault(limit, []).append(row["change_percent"])
                    if "same_origin" in row:
                        same_origin.setdefault(limit, []).append(100 * row["same_origin"])
    for limit, changes in every.items():
        for end, x in (("least", min(changes)), ("most", max(changes))):
            values[f"every.{limit}.{end}"], values[f"every.{limit}.{end}.size"] = signed(x), f"{abs(x):.1f}"
        values[f"every.{limit}.fits"] = str(len(changes))
        if limit in same_origin:
            values[f"every.{limit}.same.least"], values[f"every.{limit}.same.fits"] = f"{min(same_origin[limit]):.1f}", str(len(same_origin[limit]))
    for path in (folder / "largest").glob("*.json"):
        body = read(path)
        spent = timed.get(f"{body['catalogue']}-{body['smallest_magnitude']}", body)["seconds"]
        values["largest.events"], values["largest.minutes"] = f"{body['events']:,}", f"{spent / 60:.1f}"
        values["largest.share"], values["largest.passes"] = f"{100 * body['background_share']:.1f}", f"{body['passes']:,}"
    strict = read(folder / "added" / "strict_detections.json")
    if strict:
        values["strict.events"], values["strict.share"] = f"{strict['events']:,}", f"{100 * strict['complete']['background_share']:.1f}"
        for limit, row in strict["limits"].items():
            values[f"strict.{limit}"] = signed(row["change_percent"])
            values[f"strict.{limit}.size"] = f"{abs(row['change_percent']):.1f}"
    decided = read(folder / "decisions.json") or {}
    if decided:
        values["rules.all"], values["rules.supported"] = str(len(decided)), str(sum(row["supported"] for row in decided.values()))
        names = set(next(iter(decided.values()))["by_catalogue"])
        if len(names) != 5 or any(set(row["by_catalogue"]) != names for row in decided.values()):
            raise ValueError("Inconsistent coverage in rule counts")
        values["rules.unanimous"] = str(sum(all(x["holds"] for x in row["by_catalogue"].values())
                                             for row in decided.values()))
        for name in sorted(names):
            values[f"rules.{name}"] = str(sum(row["by_catalogue"][name]["holds"] for row in decided.values()))
    for rule, row in decided.items():
        start = f"rule.{rule.split()[0]}"
        values[f"{start}.supported"] = "yes" if row["supported"] else "no"
        values[f"{start}.regions"] = str(sum(row["by_region"].values()))
        values[f"{start}.catalogues"] = str(sum(x["holds"] for x in row["by_catalogue"].values()))
        for name, x in row["by_catalogue"].items():
            for k, number in enumerate(x["numbers"], 1):
                values[f"{start}.{name}.{k}"], values[f"{start}.{name}.{k}.fine"] = f"{number:.1f}", f"{number:.2f}"
                values[f"{start}.{name}.{k}.size"] = f"{abs(number):.1f}"
            values[f"{start}.{name}.below_half"] = str(sum(number < 0.5 for number in x["numbers"]))
            if len(x["numbers"]) == 2 and x["numbers"][1]:
                values[f"{start}.{name}.ratio"] = f"{abs(x['numbers'][0] / x['numbers'][1]):.1f}"
