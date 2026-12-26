"""Added after the freeze (section 9 of the protocol): the count of before_after.py with a stricter choice of the large events, and with the magnitudes shuffled.

    python strict_count.py --out ../results/added [--draws 20] [--shuffles 300] [--only scsn-hs2011 ...] [--keep <folder for the fitted sources>]

In before_after.py a main event has no larger event within its own radius, but it can lie in the zone of a larger one whose epicentre is farther away: an aftershock of magnitude 4 at 10 km from an earthquake
of magnitude 7 is a main event there. An independent check of that count showed that half of its main events in southern California are of this kind. Here a main event has, in the whole
window on either side, no other event at least as large (events of the same magnitude count alike before and after) that lies within its radius or whose own radius reaches it. The radii, the
lags, the magnitudes and the mean of (after - before) / (after + before), with its error over the years, are those of before_after.py. New are

classes     main events at least 1, 1.5, 2, 2.5 or 3 units of magnitude above the smallest one of the catalogue, and those from 1.5 to 3 units;
shuffled    the same count after the magnitudes were shuffled among the events, which keeps every time and place: how much of the asymmetry has nothing to do with the magnitude of the main event;
far         the events in a ring of 100 to 300 km (300 to 1000 km in ComCat) around the same main events: changes of the networks would show there;
inside      the share of the main events of before_after.py that lie in the zone of a larger one.

The synthetic catalogues are those of before_after.py. All this was calculated after the results of that count were known. Every catalogue has its own file, so the program can be stopped
and started again."""
import argparse
import json
import pathlib
import sys
import tempfile
import time

import numba as nb
import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
from before_after import LAGS, LEAST, RINGS, USUAL_RINGS, WINDOWS, WORLDS, asymmetry, drawn, same, sources_of, years_of      # noqa: E402

CLASSES = {"1": (1.0, 99.0), "1.5": (1.5, 99.0), "2": (2.0, 99.0), "2.5": (2.5, 99.0), "3": (3.0, 99.0), "1.5 to 3": (1.5, 3.0)}     # units of magnitude above the smallest one of the catalogue
FAR = {"comcat-global": (300.0, 1000.0)}
USUAL_FAR = (100.0, 300.0)
LABELS = [f"{a:g} to {b:g} days" for a, b in zip(LAGS, LAGS[1:])]


@nb.njit(parallel=True)
def counted(who, day, x, y, z, m, reach2, rings2, far2, lags, windows, span):
    """For every main event: neighbours after and before by lag, in the far ring by lag, and by ring and window; and whether each count can be used. reach2: squared chord of the radius of every event."""
    bins, circles, sides = len(lags) - 1, rings2.shape[0] - 1, len(windows)
    by_lag, by_far, by_ring = np.zeros((len(who), bins, 2)), np.zeros((len(who), bins, 2)), np.zeros((len(who), circles, sides, 2))
    good, loose, good_ring = np.zeros((len(who), bins), nb.boolean), np.zeros((len(who), bins), nb.boolean), np.zeros((len(who), circles, sides), nb.boolean)
    for q in nb.prange(len(who)):
        j = who[q]
        larger, own = 1e18, 1e18                                              # lag of the nearest event at least as large whose zone reaches this one; the same with the rule of before_after.py
        around = np.full(circles, 1e18)
        for i in range(np.searchsorted(day, day[j] - lags[-1]), np.searchsorted(day, day[j] + lags[-1], side="right")):
            s = abs(day[i] - day[j])
            if i == j or s >= lags[-1]:
                continue
            r2 = (x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 + (z[i] - z[j]) ** 2
            side = 0 if day[i] > day[j] else 1
            if m[i] >= m[j]:
                if r2 <= max(reach2[i], reach2[j]):
                    larger = min(larger, s)
                if r2 <= reach2[j] and (m[i] > m[j] or i < j):
                    own = min(own, s)
                for k in range(circles):
                    if r2 <= max(rings2[k + 1], reach2[i]):
                        around[k] = min(around[k], s)
            if s >= lags[0] and (r2 <= reach2[j] or far2[0] <= r2 < far2[1]):
                k = 0
                while s >= lags[k + 1]:
                    k += 1
                if r2 <= reach2[j]:
                    by_lag[q, k, side] += 1
                if far2[0] <= r2 < far2[1]:
                    by_far[q, k, side] += 1
            if r2 <= rings2[-1]:
                k = 0
                while r2 > rings2[k + 1]:
                    k += 1
                for w in range(sides):
                    if windows[w, 0] <= s < windows[w, 1]:
                        by_ring[q, k, w, side] += 1
        room = min(day[j], span - day[j])
        for k in range(bins):
            good[q, k], loose[q, k] = larger >= lags[k + 1] and room >= lags[k + 1], own >= lags[k + 1] and room >= lags[k + 1]
        for k in range(circles):
            for w in range(sides):
                good_ring[q, k, w] = around[k] >= windows[w, 1] and room >= windows[w, 1]
    return by_lag, by_far, by_ring, good, loose, good_ring


def measured(name, events, floor, magnitude=None, short=False):
    """The asymmetries of one catalogue by class; short: only by lag, for the shuffled magnitudes."""
    m = events.magnitude if magnitude is None else magnitude
    rings, who = RINGS.get(name, USUAL_RINGS), np.flatnonzero(m >= floor + 1.0 - 1e-9)
    reach = common.chord2(np.maximum(10 ** (0.59 * m - 2.44), LEAST.get(name, 1.0)))
    by_lag, by_far, by_ring, good, loose, good_ring = counted(who, events.day, *events.place.T, m, reach, common.chord2(np.array(rings, float)), common.chord2(np.array(FAR.get(name, USUAL_FAR))), LAGS,
                                                             WINDOWS, events.span)
    body = {}
    for label, (low, high) in CLASSES.items():
        kept = (m[who] >= floor + low - 1e-9) & (m[who] < floor + high - 1e-9)
        day, row = events.day[who][kept], {}
        row["by lag"] = {LABELS[k]: asymmetry(by_lag[kept, k], good[kept, k], day) if good[kept, k].any() else [None] * 7 for k in range(len(LABELS))}
        if not short:
            row["main events"] = int(kept.sum())
            row["far"] = {LABELS[k]: asymmetry(by_far[kept, k], good[kept, k], day) if good[kept, k].any() else [None] * 7 for k in range(len(LABELS))}
            row["by distance"] = {f"{a:g} to {b:g} days": {f"{rings[k]} to {rings[k + 1]} km": asymmetry(by_ring[kept, k, w], good_ring[kept, k, w], day) if good_ring[kept, k, w].any() else [None] * 7
                                                           for k in range(len(rings) - 1)} for w, (a, b) in enumerate(WINDOWS)}
            row["inside"] = {}
            for k in range(len(LABELS)):                                       # among the main events of before_after.py with a neighbour
                used = kept & loose[:, k] & (by_lag[:, k].sum(1) > 0)
                row["inside"][LABELS[k]] = [int((used & ~good[:, k]).sum()), int(used.sum())]
        body[label] = row
    return body


def shuffled(name, events, floor, times):
    """The same count after shuffling the magnitudes among the events: for every class and lag, the values found."""
    found = {label: {lags: [] for lags in LABELS} for label in CLASSES}
    for draw in range(times):
        order = np.random.default_rng([2026, 12, 25, 50, list(common.EXTERNAL).index(name), draw]).permutation(len(events.magnitude))
        for label, row in measured(name, events, floor, events.magnitude[order], short=True).items():
            for lags, one in row["by lag"].items():
                found[label][lags].append(one[0])
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--shuffles", type=int, default=300)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--keep", type=pathlib.Path)
    options = parser.parse_args()
    names, folder = [name for name in common.EXTERNAL if not options.only or name in options.only], options.out / "strict_count"
    folder.mkdir(parents=True, exist_ok=True)
    show = lambda row: {label: None if row[label]["by lag"]["300 to 1000 days"][0] is None else [round(x, 3) for x in row[label]["by lag"]["300 to 1000 days"][:2]] + row[label]["by lag"]["300 to 1000 days"][2:3]  # noqa: E731
                        for label in ("1.5", "1.5 to 3", "3")}
    with tempfile.TemporaryDirectory() as scratch:
        keep = options.keep or pathlib.Path(scratch)
        for name in names:
            floor, begin = common.main_of(common.EXTERNAL[name]), time.perf_counter()
            if not (folder / f"{name}, observed.json").exists():
                events, top = common.load(name, floor), common.EXTERNAL[name][0]
                body = {"catalogue": name, "smallest_magnitude": floor, "asymmetry": measured(name, events, floor),
                        "others": {"above the highest threshold": {"smallest_magnitude": top, "asymmetry": measured(name, common.load(name, top), top)}}}
                if name == "scsn-gc2025":
                    body["others"]["in the years of QTM"] = {"smallest_magnitude": floor, "asymmetry": measured(name, years_of(name, "scedc-qtm", floor), floor)}
                run.say(name, "observed", show(body["asymmetry"]), body["asymmetry"]["1.5"]["inside"]["300 to 1000 days"], round(time.perf_counter() - begin, 1), "s")
                body["shuffled"] = shuffled(name, events, floor, options.shuffles)
                common.write_json(folder / f"{name}, observed.json", {**body, "shuffles": options.shuffles, **common.stamp()})
                run.say(name, "shuffled", {label: [round(float(np.mean([v for v in body["shuffled"][label]["300 to 1000 days"] if v is not None])), 3)] for label in ("1.5", "1.5 to 3", "3")},
                        round(time.perf_counter() - begin), "s")
            missing, events = [world for world in WORLDS if not (folder / f"{name}, {world}.json").exists()], None
            for world in missing:
                begin, rows, checked, failed = time.perf_counter(), [], 0, 0
                if events is None:
                    events, sources = sources_of(name, keep)
                for draw in range(1, options.draws + 1):
                    try:
                        t, latitude, longitude, magnitude, parent = drawn(world, name, events, sources, draw)
                    except RuntimeError:                                        # as in chance.py: the sequence did not die out
                        failed += 1
                        continue
                    checked += same(name, world, draw, t, parent)
                    rows.append(measured(name, common.catalogue(t, latitude, longitude, magnitude), floor))
                common.write_json(folder / f"{name}, {world}.json", {"catalogue": name, "world": world, "draws": len(rows), "failed": failed, "checked against a stored catalogue": checked, "asymmetry": rows,
                                                                   **common.stamp()})
                x = {label: [row[label]["by lag"]["300 to 1000 days"][0] for row in rows if row[label]["by lag"]["300 to 1000 days"][0] is not None] for label in ("1.5", "1.5 to 3", "3")}
                run.say(name, world, len(rows), "draws,", checked, "checked", {label: (round(float(np.mean(v)), 3), round(min(v), 3), round(max(v), 3)) if v else None for label, v in x.items()},
                        round(time.perf_counter() - begin), "s")
    if options.only:
        return
    read, summary = lambda name, what: json.loads((folder / f"{name}, {what}.json").read_text(encoding="utf-8")), {}                                                # noqa: E731
    for name in names:
        seen, worlds = read(name, "observed"), {}
        for world in WORLDS:
            rows = read(name, world)["asymmetry"]
            worlds[world] = {"catalogues": len(rows), "asymmetry": {label: {**{lags: [row[label]["by lag"][lags][0] for row in rows] for lags in LABELS},
                                                                            **{f"{window}, {ring}": [row[label]["by distance"][window][ring][0] for row in rows]
                                                                               for window, table in rows[0][label]["by distance"].items() for ring in table}} for label in CLASSES}}
        summary[name] = {"smallest_magnitude": seen["smallest_magnitude"], "observed": seen["asymmetry"], "others": seen["others"], "shuffled": seen["shuffled"], "worlds": worlds}
    common.write_json(options.out / "strict_count.json", {"draws": options.draws, "shuffles": options.shuffles, "classes": CLASSES, "least radius": {name: LEAST.get(name, 1.0) for name in names},
                                                          "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
