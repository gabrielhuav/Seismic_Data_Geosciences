"""Added after the freeze: the procedure of the article, all its steps, for any catalogue and any limit.

    python judge_limit.py catalogue.csv --days 300 [--km 100 | --lengths 100] [--magnitude 2.5] [--deepest 70] [--draws 3] [--out report.json]

The first line of the file names its columns, among them time (ISO 8601, UTC), latitude, longitude and magnitude; the files that the ComCat and GeoNet services give
can be read as they come. The name of a prepared catalogue, such as ssn-m45, can stand in place of the file. ``--lengths`` is a number of rupture lengths of the
earlier event. Without ``--magnitude`` the events from the most frequent magnitude plus 0.2 on are used.

1. The background that predicts best is chosen among the eight of the study, by the events between 50 and 70 % of the time.
2. The model is fitted with all the pairs.
3. It is fitted with the limit, with an integral that ends where the pairs end (matched) and with the whole integral.
4. The background share and the most probable origins are compared, also with the other seven backgrounds.
5. The complete law and the one that ends are fitted to the first 70 % of the time and compared on the later events.
6. Catalogues are drawn from both fits and go through the same steps: there the true share is known, and so is the law.

A few minutes for some tens of thousands of events. It needs the graphics card, as the rest of this folder. The numbers say what the limit does to this model on
this catalogue. A rejected limit is no proof that triggering goes on: small places that stay active for years have the same effect."""
import argparse
import csv
import json
import pathlib
import sys
import time

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
from later_blocks import BLOCKS, error                                        # noqa: E402

COLUMNS = {"time": ("time", "origintime", "datetime"), "latitude": ("latitude", "lat"), "longitude": ("longitude", "lon"), "magnitude": ("magnitude", "mag"),
           "depth": ("depth", "depth_km"), "kind": ("type", "eventtype", "event_type")}
NEEDED = ("time", "latitude", "longitude", "magnitude")


def read(path, deepest):
    """Times (microseconds since 1970), latitudes, longitudes and magnitudes of a file. Lines without a magnitude and, if the file tells the kind of its events, those
    that are no earthquakes are left out."""
    with open(path, newline="", encoding="utf-8-sig") as file:
        lines = csv.reader(file)
        head = [name.strip().lower() for name in next(lines)]
        place = {what: next((head.index(name) for name in names if name in head), None) for what, names in COLUMNS.items()}
        absent = [what for what in (*NEEDED, *["depth"] * (deepest is not None)) if place[what] is None]
        if absent:
            raise SystemExit(f"{path} has no column for {', '.join(absent)}; its columns are {', '.join(head)}")
        rows = []
        for number, line in enumerate(lines, 2):
            if not line or not line[place["magnitude"]].strip() or place["kind"] is not None and line[place["kind"]].strip().lower() not in ("", "earthquake", "eq"):
                continue
            try:
                when = np.datetime64(line[place["time"]].strip().replace(" ", "T").removesuffix("Z").removesuffix("+00:00"), "us").astype(np.int64)
                latitude, longitude, magnitude = (float(line[place[what]]) for what in ("latitude", "longitude", "magnitude"))
                depth = float(line[place["depth"]] or "nan") if deepest is not None else 0.0
            except ValueError as reason:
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


def on_later_events(plain, smoothing, limit):
    """Step 5: the gain of the law that ends over the complete one, with its error, as they stand and scaled to the number of events that occurred."""
    early = common.smoothed(run.until(plain, 0.7 * plain.span), smoothing)
    day = plain.day[len(early.m):]
    blocks = np.array_split(np.arange(len(day)), BLOCKS)                        # consecutive blocks with the same number of events
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [plain.span])
    card, both, here = common.on_card(early), run.with_later(plain, early), limit(early)
    whole = common.fit(card, early)
    card.keep(here.reach2, here.longest)
    ended = common.fit(card, early, here, whole)
    (usual, usual_count), (log, count) = run.score(both, plain, early, whole, run.NONE, edges), run.score(both, plain, early, ended, limit(plain), edges)
    card.close(), both.close()
    gains = np.array([(log - usual)[block].sum() for block in blocks]) - (count - usual_count)
    scaled = log - usual - np.log(count.sum() / usual_count.sum())
    placed = np.array([scaled[block].sum() for block in blocks])
    return {"later_events": len(day), "expected_by_the_complete_law": float(usual_count.sum()), "expected_by_the_law_that_ends": float(count.sum()),
            "gain": float(gains.sum()), "error": error(gains), "gain_scaled": float(placed.sum()), "error_scaled": error(placed),
            "sound": run.sound(run.parts(whole)) and run.sound(run.parts(ended))}


def judged(plain, limit, others):
    """Steps 1 to 5. Returns the numbers, and the events with the chosen background, the complete fit and the one with the limit, for step 6."""
    best = run.by_later_events(plain)[0]
    body, sources = {"background": best, "fits": {}}, None
    for smoothing in (best, *(key for key in run.SMOOTHINGS if others and key != best)):
        events = common.smoothed(plain, smoothing)
        card = common.on_card(events)
        whole = common.fit(card, events)
        ended, matched = run.cut(card, events, limit(events), whole)
        body["fits"][smoothing] = {"complete": run.parts(whole), "matched": matched, "whole integral": run.cut(card, events, limit(events)._replace(match=False), whole)[1]}
        card.close()
        sources = sources or (events, whole, ended)
    return {**body, "later": on_later_events(plain, best, limit)}, sources


def verdict(gain, error_of_it):
    """The rule of the article; it says nothing about two laws that are practically the same."""
    return "do not tell the two laws apart" if abs(gain) < 0.5 else "reject the limit" if gain < -2 * error_of_it else "prefer the limit" if gain > 2 * error_of_it else "do not decide"


def drawn(sources, limit, draws, seed):
    """Step 6: catalogues drawn from the complete law and, if the reach of the limit is the same for every event, from the law that ends. A sequence that does not die out gives
    no catalogue."""
    (events, whole, ended), rows = sources, {}
    kinds = {"the law has no end": (whole, run.NONE)}
    if np.ndim(limit(events).reach2) == 0:
        kinds["the law ends at the limit"] = ended, limit(events)
    for number, (kind, (source, end)) in enumerate(kinds.items()):
        rows[kind] = []
        for draw in range(1, draws + 1):
            try:
                t, latitude, longitude, magnitude, parent = run.simulate(events, source, [seed, number, draw], min(end.reach2, run.WHOLE), end.longest)
            except RuntimeError as reason:
                run.say(f"no catalogue, {kind}:", draw, "of", draws, reason)
                continue
            body = judged(common.catalogue(t, latitude, longitude, magnitude), limit, False)[0]
            fits, truth = body["fits"][body["background"]], float((parent < 0).mean())
            rows[kind].append({"events": len(t), "true_background_share": truth, "background": body["background"], "later": body["later"],
                               **{f"error_percent, {label}": 100 * (fits[label]["background_share"] / truth - 1) for label in ("complete", "matched", "whole integral")},
                               **{f"change_percent, {label}": fits[label]["change_percent"] for label in ("matched", "whole integral")}})
            run.say(f"drawn, {kind}:", draw, "of", draws)
    return rows


def signed(x, digits=1):
    text = f"{x:+,.{digits}f}"
    return text if float(text.replace(",", "")) else text[1:]


def span(values):
    return f"{signed(min(values))} to {signed(max(values))} %" if len(values) > 1 else f"{signed(values[0])} %"


def difference(gain, error_of_it):
    digits = 0 if abs(gain) >= 10 else 2
    return f"{signed(gain, digits)} \u00b1 {error_of_it:.{digits}f}, they {verdict(gain, error_of_it)}"


def tell(body):
    """Steps 1 to 5 in words."""
    best, later = body["fits"][body["background"]], body["later"]
    lines = [f"{body['events']:,} events from magnitude {body['smallest_magnitude']:g} on, in {body['years']:.1f} years ({body['left_out']:,} more were left out, with exactly the epicentre of another one); limit: {body['limit']}",
             f"1  background that predicts best: {body['background']}",
             f"2  complete fit: background share {100 * best['complete']['background_share']:.1f} %, p = {best['complete']['law']['p']:.2f}, alpha = {best['complete']['law']['alpha']:.2f}"]
    for label in ("matched", "whole integral"):
        row = best[label]
        lines.append(f"3  limit, {label}: background share {100 * row['background_share']:.1f} %, a change of {signed(row['change_percent'])} % (predicted {signed(row['predicted_change_percent'])} %); "
                     f"{100 * row['same_origin']:.1f} % of the events keep their most probable origin")
    lines.append("4  the same change with the eight backgrounds: " + "; ".join(f"{label}, {span([fits[label]['change_percent'] for fits in body['fits'].values()])}" for label in ("matched", "whole integral")))
    lines.append(f"5  {later['later_events']:,} later events, {later['expected_by_the_complete_law']:,.0f} expected by the complete law: gain of the law that ends "
                 f"{difference(later['gain'], later['error'])}; scaled to the number that occurred {difference(later['gain_scaled'], later['error_scaled'])}")
    if not all(run.sound(fits[label]) for fits in body["fits"].values() for label in fits) or not later["sound"]:
        lines.append("   Some fit did not converge or touched the edge of the range of a constant: see \"converged\" and \"at_the_edge_of_the_box\" in the file of --out")
    return "\n".join(lines)


def tell_synthetic(synthetic):
    """Step 6 in words."""
    lines = []
    for kind, rows in ((kind, rows) for kind, rows in synthetic.items() if rows):
        no = sum(row["later"]["gain"] < -2 * row["later"]["error"] for row in rows)
        lines.append(f"6  {len(rows)} synthetic {'catalogue' if len(rows) == 1 else 'catalogues'} in which {kind}: error of the share {span([row['error_percent, complete'] for row in rows])} without the limit, "
                     f"{span([row['error_percent, matched'] for row in rows])} with it (matched); the later events reject the limit, which is {'false' if 'no end' in kind else 'true'} there, in {no}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("catalogue", help="a CSV file, or the name of a prepared catalogue")
    parser.add_argument("--days", type=float, default=np.inf)
    reach = parser.add_mutually_exclusive_group()
    reach.add_argument("--km", type=float)
    reach.add_argument("--lengths", type=float)
    parser.add_argument("--magnitude", type=float)
    parser.add_argument("--deepest", type=float, help="km")
    parser.add_argument("--draws", type=int, default=3)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--out", type=pathlib.Path)
    options = parser.parse_args()
    if np.isinf(options.days) and options.km is None and options.lengths is None:
        parser.error("give a limit: --days, --km or --lengths")
    if (common.PREPARED / f"{options.catalogue}.npz").exists():
        with np.load(common.PREPARED / f"{options.catalogue}.npz") as data:
            known = np.isfinite(data["mag"]) & (True if options.deepest is None else ~(data["depth"] > options.deepest))
            columns = [data[key][known] for key in ("t_us", "lat", "lon", "mag")]
    else:
        columns = read(options.catalogue, options.deepest)
    floor = complete_from(columns[3]) if options.magnitude is None else options.magnitude
    plain, left_out = prepared(*columns, floor)
    if len(plain.m) < 1000:
        raise SystemExit(f"{len(plain.m)} events from magnitude {floor:g} on: too few for this procedure")
    if 0.7 * plain.span <= options.days < np.inf:
        raise SystemExit(f"the laws are fitted to the first 70 % of {plain.span:.0f} days: this limit leaves nothing out there")

    def limit(events):
        """The limit for these events; a reach in rupture lengths has one value for each of them."""
        return common.Limit(common.lengths(events, options.lengths) if options.lengths else np.inf if options.km is None else float(common.chord2(options.km)), options.days, True)

    run.SMOOTHINGS = {key: value for key, value in run.SMOOTHINGS.items() if value}                       # the even background cannot be chosen
    run.say("steps 1 to 5")
    begin = time.perf_counter()
    body, sources = judged(plain, limit, True)
    words = [f"{value:g} {unit}" for value, unit in ((options.days, "days"), (options.km, "km"), (options.lengths, "rupture lengths")) if value is not None and np.isfinite(value)]
    body = {"catalogue": pathlib.Path(options.catalogue).name, "events": len(plain.m), "left_out": left_out, "smallest_magnitude": floor, "years": plain.span / 365.25, "limit": " and ".join(words),
            "seconds": time.perf_counter() - begin, **body, "synthetic": {}}
    print(tell(body), flush=True)
    if options.out:                                                             # step 6 takes longer: what is known is kept first
        common.write_json(options.out, {**body, **common.stamp()})
    if options.draws:
        run.say("step 6")
        body["synthetic"] = drawn(sources, limit, options.draws, options.seed)
        print(tell_synthetic(body["synthetic"]))
        if options.out:
            common.write_json(options.out, {**body, **common.stamp()})


if __name__ == "__main__":
    main()
