"""Added after the freeze. Compare a time limit, a distance limit, or both, with the complete model on a catalogue.

    python judge_limit.py catalogue.csv [--days 300] [--km 100 | --lengths 2.5] [--magnitude 2.5] [--deepest 70] [--draws 3] [--out report.json]

The first line of the file names its columns, among them time (ISO 8601, UTC), latitude, longitude and magnitude; the files that the ComCat and GeoNet services give
can be read as they come. The name of a prepared catalogue, such as ssn-m45, can stand in place of the file. ``--lengths`` is a number of rupture lengths of the
earlier event. Only 2.5 lengths has a minimum of 1 km. Without --magnitude the events from the most frequent magnitude plus 0.2 on are used.

1. The background that predicts best is chosen among the eight of the study, by the events between 50 and 70 % of the time.
2. The model is fitted with all the pairs.
3. It is fitted with the limit, with an integral that ends where the pairs end (matched) and with the whole integral.
4. The background share and the most probable origins are compared, also with the other seven backgrounds.
5. The complete law and the one that ends are fitted to the first 70 % of the time and compared on the later events.
6. Catalogues drawn from the complete and matched fits repeat steps 1 to 5. The true share and law are known. Use --draws 0 to skip this step.

Like the other programs in this folder this one needs an NVIDIA graphics card. The numbers say what the limit does to this model on
this catalogue. The scores are descriptive. They are compared with a band of two dispersions of 20 blocks, which has no known error rate: in synthetic
catalogues with small places that stay active for years, the limit with which the catalogue was made falls below the band as well. A score below the band
says that the limited law predicted these later events worse; it does not say that triggering goes on after the limit.

The version archived before 28 December 2026 wrote "reject the limit", "prefer the limit" and "do not decide" in the fields verdict, verdict_scaled and
verdict_F. The rule and the numbers are the same; the reports in results/added keep the old words."""
import argparse
from contextlib import closing
import csv
from dataclasses import dataclass
import pathlib
import sys
import time

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
from later_blocks import BLOCKS, error                                        # noqa: E402
from model import RADIUS_KM, _moved                                           # noqa: E402

COLUMNS = {"time": ("time", "origintime", "datetime"), "latitude": ("latitude", "lat"), "longitude": ("longitude", "lon"), "magnitude": ("magnitude", "mag"),
           "depth": ("depth", "depth_km"), "kind": ("type", "eventtype", "event_type")}
NEEDED = ("time", "latitude", "longitude", "magnitude")
SMOOTHINGS = tuple(name for name, spec in common.SMOOTHINGS.items() if spec)
LIMITED = ("matched", "whole integral")
BELOW, ABOVE, WITHIN = "below the band", "above the band", "within the band"
POSITIONS = {"G": "position", "S": "position_S", "F": "position_F"}


@dataclass(frozen=True)
class Rule:
    """One rule for fitting, scoring, drawing offspring and refitting synthetic catalogues."""
    days: float = np.inf
    km: float | None = None
    lengths: float | None = None

    def __call__(self, events):
        if self.lengths is None:
            reach = np.inf if self.km is None else float(common.chord2(self.km))
        else:
            reach = common.lengths(events, self.lengths)
            if self.lengths == 2.5:  # common.limits, "2.5 lengths, matched"
                reach = np.maximum(reach, float(common.chord2(1)))
        return common.Limit(reach, self.days, True)

    def __str__(self):
        parts = [(self.days, "days"), (self.km, "km"), (self.lengths, "rupture lengths")]
        words = [f"{value:g} {unit}" for value, unit in parts if value is not None and np.isfinite(value)]
        return " and ".join(words) + (", at least 1 km" if self.lengths == 2.5 else "")


def read(path, deepest):
    """Times (microseconds since 1970), latitudes, longitudes and magnitudes of a file. Lines without a magnitude and, if the file tells the kind of its events, those
    that are no earthquakes are left out."""
    with open(path, newline="", encoding="utf-8-sig") as file:
        lines = csv.reader(file)
        head = [name.strip().lower() for name in next(lines, [])]
        place = {what: next((head.index(name) for name in names if name in head), None) for what, names in COLUMNS.items()}
        absent = [what for what in (*NEEDED, *["depth"] * (deepest is not None)) if place[what] is None]
        if absent:
            raise SystemExit(f"{path} has no column for {', '.join(absent)}; its columns are {', '.join(head)}")
        rows = []
        for number, line in enumerate(lines, 2):
            try:
                if not line or not line[place["magnitude"]].strip():
                    continue
                if place["kind"] is not None and line[place["kind"]].strip().lower() not in ("", "earthquake", "eq"):
                    continue
                when = np.datetime64(line[place["time"]].strip().replace(" ", "T").removesuffix("Z").removesuffix("+00:00"), "us").astype(np.int64)
                latitude, longitude, magnitude = (float(line[place[what]]) for what in ("latitude", "longitude", "magnitude"))
                if not np.isfinite(magnitude):
                    continue
                if when == np.iinfo(np.int64).min or not np.isfinite([latitude, longitude]).all() or abs(latitude) > 90:
                    raise ValueError("invalid time or location")
                depth = float(line[place["depth"]] or "nan") if deepest is not None else 0.0
            except (IndexError, ValueError) as reason:
                raise SystemExit(f"{path}, line {number}: {reason}")
            if not depth > (np.inf if deepest is None else deepest):            # an event without a depth stays
                rows.append((when, latitude, longitude, magnitude))
    return np.array([row[0] for row in rows], np.int64), *np.array([row[1:] for row in rows], float).T


def complete_from(magnitude):
    """The most frequent magnitude, in steps of 0.1, plus 0.2."""
    steps, counts = np.unique(np.rint(10 * magnitude), return_counts=True)
    return float(steps[counts.argmax()] + 2) / 10


def prepared(t, latitude, longitude, magnitude, floor):
    """Events from ``floor`` on in order of time, one for each epicentre, as in common.load, and how many were left out for sharing one."""
    order = np.argsort(t, kind="stable")
    order = order[magnitude[order] >= floor - 1e-9]
    t, latitude, longitude, magnitude = (x[order] for x in (t, latitude, longitude, magnitude))
    again = common.repeats(latitude, longitude, magnitude)
    return common.catalogue(*(x[~again] for x in (t, latitude, longitude, magnitude))), int(again.sum())


def diagnostics(result):
    """The same convergence and boundary criteria as run.sound. Keep unsuccessful fits for inspection."""
    row = run.parts(result)
    row["sound"] = bool(run.sound(row) and np.isfinite([row["log_likelihood"], row["background_share"], *result["law"]]).all())
    return row


def choose(plain):
    """Step 1, as in run.by_later_events. Keep all eight diagnostics even if none can be chosen."""
    first, seen = run.until(plain, 0.5 * plain.span), run.until(plain, 0.7 * plain.span)
    rows = {}
    for smoothing in SMOOTHINGS:
        early = common.smoothed(first, smoothing)
        with closing(common.on_card(early)) as card:
            result = common.fit(card, early)
        row = rows[smoothing] = diagnostics(result)
        if row["sound"]:
            with closing(run.with_later(seen, early)) as both:
                log, count = run.score(both, seen, early, result, run.NONE, (early.span, seen.span))
            score = float(log.sum() - count.sum())
            if np.isfinite(score):
                row.update(first_events=len(early.m), later_events=len(log), later_expected=float(count.sum()), later_log_likelihood=score)
    eligible = [name for name, row in rows.items() if "later_log_likelihood" in row]
    return max(eligible, key=lambda name: rows[name]["later_log_likelihood"], default=None), rows


def position(gain, error_of_it):
    """Place unrounded numbers against the descriptive band of two dispersions. None has no place in a count."""
    if not np.isfinite([gain, error_of_it]).all() or error_of_it < 0:
        return None
    return BELOW if gain < -2 * error_of_it else ABOVE if gain > 2 * error_of_it else WITHIN


def number_cost(expected, happened):
    """Log-likelihood that a law loses because it expects another number of events than there were, against itself scaled to that number."""
    return float(expected - happened - happened * np.log(expected / happened))


def invalid(reason, **details):
    return {**details, "sound": False, "reason": reason, **dict.fromkeys(POSITIONS.values())}


def on_later_events(plain, smoothing, limit):
    """Step 5. Use ordinary likelihood blocks and, separately, the retrospective per-event score S."""
    early = common.smoothed(run.until(plain, 0.7 * plain.span), smoothing)
    day = plain.day[len(early.m):]
    if len(day) < BLOCKS:
        return invalid(f"fewer than {BLOCKS} later events", later_events=len(day))
    blocks = np.array_split(np.arange(len(day)), BLOCKS)
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [plain.span])
    here = limit(early)
    with closing(common.on_card(early)) as card:
        whole = common.fit(card, early)
        fits = {"complete": diagnostics(whole)}
        if not fits["complete"]["sound"]:
            return invalid("invalid early complete fit", later_events=len(day), fits=fits)
        card.keep(here.reach2, here.longest)
        ended = common.fit(card, early, here, whole)
        fits["matched"] = diagnostics(ended)
        if not fits["matched"]["sound"]:
            return invalid("invalid early matched fit", later_events=len(day), fits=fits)
    with closing(run.with_later(plain, early)) as both:
        usual, usual_count = run.score(both, plain, early, whole, run.NONE, edges)
        log, count = run.score(both, plain, early, ended, limit(plain), edges)
    if not all(np.isfinite(v).all() for v in (usual, usual_count, log, count)) or min(count.sum(), usual_count.sum()) <= 0:
        return invalid("invalid later rate or expectation", later_events=len(day), fits=fits)
    gains = np.array([(log - usual)[block].sum() for block in blocks]) - (count - usual_count)
    scaled = log - usual - np.log(count.sum() / usual_count.sum())
    placed = np.array([scaled[block].sum() for block in blocks])
    gain, spread, gain_s, spread_s = float(gains.sum()), error(gains), float(placed.sum()), error(placed)
    # Keep the two block integrals so that the rescaled likelihood can be checked later.
    integrated = placed - len(day) * (count / count.sum() - usual_count / usual_count.sum())
    gain_f, spread_f = float(integrated.sum()), error(integrated)
    if not np.isfinite([gain, spread, gain_s, spread_s, gain_f, spread_f]).all():
        return invalid("invalid block totals or dispersions", later_events=len(day), fits=fits)
    if not np.isclose(gain_s, gain_f, rtol=1e-12, atol=1e-8):
        return invalid("rescaled totals differ", later_events=len(day), fits=fits)
    return {"later_events": len(day), "expected_by_the_complete_law": float(usual_count.sum()), "expected_by_the_law_that_ends": float(count.sum()),
            "number_cost_of_the_complete_law": number_cost(usual_count.sum(), len(day)), "number_cost_of_the_law_that_ends": number_cost(count.sum(), len(day)),
            "gain": gain, "error": spread, "position": position(gain, spread), "gain_by_block": gains.tolist(),
            "gain_scaled": gain_s, "error_scaled": spread_s, "position_S": position(gain_s, spread_s),
            "expected_complete_by_block": usual_count.tolist(), "expected_limited_by_block": count.tolist(),
            "gain_F": gain_f, "error_F": spread_f, "position_F": position(gain_f, spread_f),
            "retrospective_F_by_block": integrated.tolist(), "retrospective_S_by_block": placed.tolist(), "fits": fits, "sound": True}


def fitted(events, limit, parent):
    """Steps 2 to 4 for one smoothing. Never interpret a comparison with an invalid fit."""
    with closing(common.on_card(events)) as card:
        whole = common.fit(card, events)
        rows = {"complete": diagnostics(whole)}
        if not rows["complete"]["sound"]:
            return rows, None
        sources = {"complete": whole}
        here = limit(events)
        for label in LIMITED:
            end = here._replace(match=label == "matched")
            card.keep(end.reach2, end.longest)
            result = common.fit(card, events, end, whole)
            row = rows[label] = diagnostics(result)
            if label == "whole integral":
                row["log_likelihood"] = None
            if row["sound"]:
                row.update(run.compared(events, end, result, whole, card))
                sources[label] = result
        if parent is not None:
            truth = float((parent < 0).mean())
            for label, result in sources.items():
                rows[label].update(error_percent=100 * (rows[label]["background_share"] / truth - 1),
                                   right_origin=float((result["origin"] == parent).mean()))
    generators = (events, whole, sources["matched"]) if "matched" in sources else None
    return rows, generators


def judged(plain, limit, parent=None):
    """Run the same steps 1 to 5 for input and simulated data. Only the chosen fits can generate draws."""
    body = {"background": None, "choice": {}, "fits": {}}
    first, seen = (len(run.until(plain, frac * plain.span).m) for frac in (0.5, 0.7))
    if first <= max(common.SMOOTHINGS[name][0] for name in SMOOTHINGS) or seen == first:
        return {**body, "later": invalid("too few events to choose the smoothing")}, None
    if 0.7 * plain.span <= limit.days < np.inf:
        return {**body, "later": invalid("time limit outside the fitting interval")}, None
    best, body["choice"] = choose(plain)
    if best is None:
        return {**body, "later": invalid("no valid smoothing on the first half")}, None
    body["background"] = best
    for smoothing in (best, *(key for key in SMOOTHINGS if key != best)):
        rows, fits = fitted(common.smoothed(plain, smoothing), limit, parent)
        body["fits"][smoothing] = rows
        if smoothing == best:
            sources = fits
    body["later"] = on_later_events(plain, best, limit) if sources else invalid("invalid selected complete or matched fit")
    return body, sources


def simulate_lengths(events, result, seed, limit, most=4):
    """Adapt model.simulate to variable radii without changing the sealed generator.

    Each generation has its own source magnitudes. Use its radii both in the
    offspring mean and in the conditional spatial distribution of each child.
    The same seed and a constant radius reproduce model.simulate.
    """
    rng = np.random.default_rng(seed)
    law, share, least = result["law"], result["share"], events.magnitude.min()
    _, _, c, p, D, g, q = law
    count = rng.poisson(share.sum())
    centre = rng.choice(len(share), count, p=share / share.sum())
    offset = rng.standard_normal((count, 2)) * events.width[centre, None]
    place = _moved(events.place[centre], np.hypot(*offset.T), np.arctan2(offset[:, 1], offset[:, 0]))
    day, magnitude = rng.random(count) * events.span, rng.choice(events.magnitude, count)
    parts, base, at = [(day, place, magnitude, np.full(count, -1))], 0, count
    while len(day):
        left = events.span - day
        # common.lengths uses only the absolute parent magnitudes in this generation.
        end = limit(events._replace(magnitude=magnitude))
        children = rng.poisson(common.expected(law, magnitude - least, left, end))
        if at + children.sum() > most * len(share):
            raise RuntimeError(f"more than {most} times the events of the original catalogue")
        who = np.repeat(np.arange(len(day)), children)
        x = np.minimum(left[who], end.longest) / c
        u = rng.random(len(who))
        lag = c * (np.expm1(u * np.log1p(x)) if abs(p - 1) < 1e-6 else np.expm1(np.log1p(u * np.expm1((1 - p) * np.log1p(x))) / (1 - p)))
        s2 = (D * np.exp(g * (magnitude[who] - least))) ** 2
        reach2 = np.broadcast_to(end.reach2, magnitude.shape)[who]
        inside = -np.expm1(-q * np.log1p(reach2 / s2))
        r = np.sqrt(np.minimum(s2 * np.expm1(-np.log1p(-rng.random(len(who)) * inside) / q), reach2))
        place = _moved(place[who], 2 * RADIUS_KM * np.arcsin(r / (2 * RADIUS_KM)), 2 * np.pi * rng.random(len(who)))
        day, magnitude = day[who] + lag, rng.choice(events.magnitude, len(who))
        parts.append((day, place, magnitude, who + base))
        base, at = at, at + len(who)
    day, place, magnitude, parent = (np.concatenate(x) for x in zip(*parts))
    order = np.argsort(day, kind="stable")
    rank = np.empty(len(order), np.int64)
    rank[order] = np.arange(len(order))
    parent = np.where(parent >= 0, rank[parent], -1)[order]
    latitude, longitude = np.degrees(np.arcsin(place[:, 2] / RADIUS_KM)), np.degrees(np.arctan2(place[:, 1], place[:, 0]))
    return np.rint(day[order] * 86_400e6).astype(np.int64), latitude[order], longitude[order], magnitude[order], parent


def drawn(sources, limit, draws, seed):
    """Step 6. Each requested draw has a record, even if simulation or a fit failed."""
    (events, whole, ended), rows = sources, {}
    kinds = {"the law has no end": (whole, run.NONE), "the law ends at the limit": (ended, limit(events))}
    for number, (kind, (source, end)) in enumerate(kinds.items()):
        rows[kind] = []
        for draw in range(1, draws + 1):
            keys = [seed, number, draw]
            row = {"seed": keys}
            rows[kind].append(row)
            try:
                if np.ndim(end.reach2):
                    sample = simulate_lengths(events, source, keys, limit)
                else:
                    sample = run.simulate(events, source, keys, min(end.reach2, run.WHOLE), end.longest)
            except RuntimeError as reason:
                row["failed"] = str(reason)
                run.say(f"no catalogue, {kind}:", draw, "of", draws, reason)
                continue
            *columns, parent = sample
            if len(parent) < 2:
                row["failed"] = "fewer than two simulated events"
                continue
            synthesis, _ = judged(common.catalogue(*columns), limit, parent)
            row.update(synthesis, events=len(parent), true_background_share=float((parent < 0).mean()),
                       sample_sha256=common.digest(*sample))
            run.say(f"drawn, {kind}:", draw, "of", draws)
    return rows


def summary(rows):
    """Count only comparisons with valid fits. Use the same rule as in the observed catalogue."""
    valid = [row["later"] for row in rows if row.get("later", {}).get("sound")]
    out = {"requested": len(rows), "failed_draws": sum("failed" in row for row in rows),
           "valid_comparisons": len(valid), "excluded": len(rows) - len(valid)}
    for field in POSITIONS.values():
        out[field] = {place: sum(row[field] == place for row in valid) for place in (BELOW, ABOVE, WITHIN)}
    return out


def signed(x, digits=1):
    text = f"{x:+,.{digits}f}"
    return text if float(text.replace(",", "")) else text[1:]


def span(values):
    if not values:
        return "no valid fits"
    return f"{signed(min(values))} to {signed(max(values))} %" if len(values) > 1 else f"{signed(values[0])} %"


def difference(gain, error_of_it):
    return f"{gain:+.6g} (dispersion {error_of_it:.6g}), {position(gain, error_of_it)}"


def tell(body):
    """Steps 1 to 5 in words. Never turn invalid fits into a reported effect or score."""
    best, later = body["fits"].get(body["background"], {}), body["later"]
    lines = [f"{body['events']:,} events from magnitude {body['smallest_magnitude']:g} on, in {body['years']:.1f} years "
             f"({body['left_out']:,} repeated epicentres left out). Limit of {body['limit']}",
             f"1  chosen background {body['background']}"]
    if best:
        full = best["complete"]
        if full["sound"]:
            lines.append(f"2  complete fit, background share {100 * full['background_share']:.1f} %, "
                         f"p = {full['law']['p']:.2f}, alpha = {full['law']['alpha']:.2f}")
        else:
            lines.append("2  invalid complete fit")
        for label in LIMITED:
            row = best.get(label)
            if row and row["sound"]:
                lines.append(f"3  limit, {label}, background share {100 * row['background_share']:.1f} %, a change of {signed(row['change_percent'])} % "
                             f"(predicted {signed(row['predicted_change_percent'])} %). {100 * row['same_origin']:.1f} % keep their most probable origin")
            else:
                lines.append(f"3  {label}, invalid or unavailable")
        for label in LIMITED:
            values = [fits[label]["change_percent"] for fits in body["fits"].values() if fits.get(label, {}).get("sound")]
            lines.append(f"4  {label}, change across {len(values)} of {len(SMOOTHINGS)} valid comparisons, {span(values)}")
    if later["sound"]:
        lines.append(f"5  {later['later_events']:,} later events, {later['expected_by_the_complete_law']:,.0f} expected by the complete law and "
                     f"{later['expected_by_the_law_that_ends']:,.0f} by the law that ends (cost {later['number_cost_of_the_complete_law']:.0f} and {later['number_cost_of_the_law_that_ends']:.0f}). "
                     f"Gain of the law that ends {difference(later['gain'], later['error'])}. "
                     f"Retrospective per-event score S {difference(later['gain_scaled'], later['error_scaled'])}. "
                     f"Rescaled block likelihood F {difference(later['gain_F'], later['error_F'])}")
    else:
        lines.append(f"5  no score ({later['reason']})")
    return "\n".join(lines)


def tell_synthetic(synthetic):
    """Step 6 in words. Share errors require valid full-period fits, scores also require valid early fits."""
    lines = []
    for kind, rows in synthetic.items():
        counts = summary(rows)
        lines.append(f"6  {kind}, requested draws {counts['requested']}, {counts['failed_draws']} failed, "
                     f"{counts['excluded']} excluded in total. Valid comparisons {counts['valid_comparisons']}, "
                     f"below the band {counts['position'][BELOW]} (G), {counts['position_S'][BELOW]} (S), {counts['position_F'][BELOW]} (F)")
        for label in ("complete", *LIMITED):
            fits = [row["fits"][row["background"]].get(label, {}) for row in rows if row.get("background")]
            errors = [fit["error_percent"] for fit in fits if fit.get("sound")]
            lines.append(f"   {label}, valid fits {len(errors)}, share error {span(errors)}")
    return "\n".join(lines)


def finite_report(value):
    """Use JSON null for undefined diagnostics, e.g. a magnitude class with zero exposure."""
    if isinstance(value, dict):
        return {key: finite_report(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [finite_report(item) for item in value]
    if isinstance(value, (float, np.floating)) and not np.isfinite(value):
        return None
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("catalogue", help="a CSV file, or the name of a prepared catalogue")
    parser.add_argument("--days", type=float)
    reach = parser.add_mutually_exclusive_group()
    reach.add_argument("--km", type=float)
    reach.add_argument("--lengths", type=float, help="multiple of parent rupture length, with a 1 km minimum only for 2.5")
    parser.add_argument("--magnitude", type=float)
    parser.add_argument("--deepest", type=float, help="km")
    parser.add_argument("--draws", type=int, default=3, help="catalogues per law (default 3, use 0 to skip step 6)")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--out", type=pathlib.Path)
    options = parser.parse_args()
    if options.draws < 0 or options.seed < 0:
        parser.error("--draws and --seed must be nonnegative")
    for value in (options.km, options.lengths, options.days):
        if value is not None and (not np.isfinite(value) or value <= 0):
            parser.error("limits must be finite and positive")
    if options.days is None and options.km is None and options.lengths is None:
        parser.error("give a limit: --days, --km or --lengths")
    if options.days is None:
        options.days = np.inf
    if (common.PREPARED / f"{options.catalogue}.npz").exists():
        with np.load(common.PREPARED / f"{options.catalogue}.npz") as data:
            known = np.isfinite(data["mag"]) & (True if options.deepest is None else ~(data["depth"] > options.deepest))
            columns = [data[key][known] for key in ("t_us", "lat", "lon", "mag")]
    else:
        columns = read(options.catalogue, options.deepest)
    if not len(columns[0]):
        parser.error("no events with a magnitude")
    floor = complete_from(columns[3]) if options.magnitude is None else options.magnitude
    if not (columns[3] >= floor - 1e-9).any():
        parser.error("no events at or above the magnitude threshold")
    plain, left_out = prepared(*columns, floor)
    if len(plain.m) < 1000:
        raise SystemExit(f"{len(plain.m)} events from magnitude {floor:g} on: too few for this procedure")
    if 0.7 * plain.span <= options.days < np.inf:
        raise SystemExit(f"the laws are fitted to the first 70 % of {plain.span:.0f} days: this limit leaves nothing out there")

    limit = Rule(options.days, options.km, options.lengths)
    run.say("steps 1 to 5")
    begin = time.perf_counter()
    body, sources = judged(plain, limit)
    state = "not requested" if not options.draws else "pending" if sources else "invalid source fits"
    body = {"catalogue": pathlib.Path(options.catalogue).name, "events": len(plain.m), "left_out": left_out,
            "smallest_magnitude": floor, "deepest_km": options.deepest, "years": plain.span / 365.25, "limit": str(limit),
            "seconds": time.perf_counter() - begin, **body, "seed": options.seed, "draws_per_law": options.draws,
            "step_6": state, "synthetic": {}, "synthetic_summary": {}}
    print(tell(body), flush=True)
    if options.out:  # Step 6 takes longer. Save the first five steps before starting it.
        body.update(common.stamp(), added_sources=common.hashes([pathlib.Path(__file__).resolve(), PACKAGE / "added" / "later_blocks.py"]))
        common.write_json(options.out, finite_report(body))
    if options.draws and sources:
        run.say("step 6")
        body["synthetic"] = drawn(sources, limit, options.draws, options.seed)
        body["synthetic_summary"] = {kind: summary(rows) for kind, rows in body["synthetic"].items()}
        body["step_6"] = "finished"
        print(tell_synthetic(body["synthetic"]))
        if options.out:
            common.write_json(options.out, finite_report(body))
    elif options.draws:
        run.say("step 6 skipped, invalid source fits")


if __name__ == "__main__":
    main()
