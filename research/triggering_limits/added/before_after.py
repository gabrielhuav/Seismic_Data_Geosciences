"""Added after the freeze (section 9 of the protocol): is there more activity after a large event than before it, up to which lag and up to which distance?

    python before_after.py --out ../results/added [--draws 20] [--only scsn-hs2011 ...] [--keep <folder for the fitted sources>]

The later events of experiment E3 can reject a limit in time because triggering goes on after it, or because small places stay active for years for another reason (control_patches.py).
A place whose activity rises as fast as it falls has as many events before a given event as after it, on average; a sequence of aftershocks starts at once and fades slowly. This program
counts, and fits nothing to the counts. A main event is one at least 1.5 units of magnitude above the smallest magnitude of the catalogue, with no larger event near it in the whole window on
either side, a condition that is the same before and after. For each window of lags, with both sides inside the catalogue, the events near it are counted after (A) and before (B) it, and
every main event with any neighbour gives (A - B) / (A + B) once, whatever their number. The mean of these values, the asymmetry, is 1 if all the neighbours come after and 0 if as many come
before. Main events of one year often belong to the same sequence, so the error of the mean is computed over the years of the catalogue and not over the main events.

By lag, "near" is within one rupture length of the main event (Wells and Coppersmith, 1994), or within 1 km in the catalogues of southern California, 5 km in GeoNet and 20 km in ComCat if
that is longer. By distance, the neighbours are counted in rings around the epicentre. The counts are repeated in synthetic catalogues drawn from the laws fitted to the observed catalogue: a
law without an end and one that ends at 300 days (those of chance.py), one that ends at 100 km, and laws that end at 300 days with a background that changes in time from place to place
(control_local.py) and with narrower sources, constant or changing (control_patches.py).

The magnitude of 1.5 units and the least radius of 1 km were chosen with the synthetic catalogues made from HS2011, as those that best tell the first two laws apart. Three more counts of
observed events test the result: with the events above the highest magnitude threshold, and in GC2025 cut to the years of QTM, which lasts only ten. Every catalogue has its own file, so the
program can be stopped and started again."""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile
import time

import numba as nb
import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
import control_local                                                          # noqa: E402
import control_patches                                                        # noqa: E402

LAGS = np.array([1, 3, 10, 30, 100, 300, 1000, 3000], float)
RINGS = {"comcat-global": (0, 10, 30, 100, 300, 1000, 3000)}
USUAL_RINGS = (0, 1, 3, 10, 30, 100, 300)
WINDOWS = np.array([[0, 10], [10, 100], [100, 1000]], float)                   # of the lag, for the rings
LEAST = {"geonet-nz": 5.0, "comcat-global": 20.0}                             # smallest radius, in km
ABOVE = (1.0, 1.5, 2.0, 2.5)                                                  # smallest magnitude of a main event, above that of the catalogue
WORLDS = ("no end", "ends at 300 days", "ends at 100 km", "changing", "narrow", "narrow and changing")


@nb.njit(parallel=True)
def counted(who, day, x, y, z, m, near2, rings2, lags, windows, span):
    """For every main event: neighbours after and before by lag, and by ring and window, and whether each count can be used."""
    n, bins, circles, sides = len(day), len(lags) - 1, rings2.shape[0] - 1, len(windows)
    by_lag, by_ring = np.zeros((len(who), bins, 2)), np.zeros((len(who), circles, sides, 2))
    good_lag, good_ring = np.zeros((len(who), bins), nb.boolean), np.zeros((len(who), circles, sides), nb.boolean)
    for q in nb.prange(len(who)):
        j, larger = who[q], 1e18                                              # lag of the nearest larger event within the radius, and within every ring
        around = np.full(circles, 1e18)
        for i in range(n):
            lag = day[i] - day[j]
            s = abs(lag)
            if i == j or s >= lags[-1]:
                continue
            r2 = (x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 + (z[i] - z[j]) ** 2
            if r2 > rings2[-1] and r2 > near2[q]:
                continue
            side, above = (0 if lag > 0 else 1), m[i] > m[j] or (m[i] == m[j] and i < j)
            if above:
                if r2 <= near2[q]:
                    larger = min(larger, s)
                for k in range(circles):
                    if r2 <= rings2[k + 1]:
                        around[k] = min(around[k], s)
            if r2 <= near2[q] and s >= lags[0]:
                k = 0
                while s >= lags[k + 1]:
                    k += 1
                by_lag[q, k, side] += 1
            if r2 <= rings2[-1]:
                k = 0
                while r2 > rings2[k + 1]:
                    k += 1
                for w in range(sides):
                    if windows[w, 0] <= s < windows[w, 1]:
                        by_ring[q, k, w, side] += 1
        room = min(day[j], span - day[j])
        for k in range(bins):
            good_lag[q, k] = larger >= lags[k + 1] and room >= lags[k + 1]
        for k in range(circles):
            for w in range(sides):
                good_ring[q, k, w] = around[k] >= windows[w, 1] and room >= windows[w, 1]
    return by_lag, by_ring, good_lag, good_ring


def asymmetry(pairs, good, day):
    """Mean of (after - before) / (after + before) over the main events with a neighbour; its standard error, with the main events of one year taken together; the number of these events and of
    years; the sums after and before; and the error if the main events were independent."""
    after, before = pairs[good, 0], pairs[good, 1]
    some = after + before > 0
    values, year = (after[some] - before[some]) / (after[some] + before[some]), np.unique(np.floor(day[good][some] / 365.25), return_inverse=True)[1]
    sums, years = [float(after.sum()), float(before.sum())], int(year.max()) + 1 if len(year) else 0
    if years < 2:
        return [None, None, int(len(values)), years, *sums, None]
    left = np.bincount(year, values - values.mean())
    return [float(values.mean()), float(np.sqrt((left ** 2).sum() * years / (years - 1)) / len(values)), int(len(values)), years, *sums, float(values.std(ddof=1) / np.sqrt(len(values)))]


def measured(name, events, floor):
    rings = RINGS.get(name, USUAL_RINGS)
    who = np.flatnonzero(events.magnitude >= floor + ABOVE[0] - 1e-9)
    near = np.maximum(10 ** (0.59 * events.magnitude[who] - 2.44), LEAST.get(name, 1.0))
    by_lag, by_ring, good_lag, good_ring = counted(who, events.day, *events.place.T, events.magnitude, common.chord2(near), common.chord2(np.array(rings, float)), LAGS, WINDOWS, events.span)
    body = {}
    for above in ABOVE:
        kept = events.magnitude[who] >= floor + above - 1e-9
        day = events.day[who][kept]
        body[f"{above:g}"] = {"main events": int(kept.sum()),
                              "by lag": {f"{LAGS[k]:g} to {LAGS[k + 1]:g} days": asymmetry(by_lag[kept, k], good_lag[kept, k], day) for k in range(len(LAGS) - 1)},
                              "by distance": {f"{a:g} to {b:g} days": {f"{rings[k]} to {rings[k + 1]} km": asymmetry(by_ring[kept, k, w], good_ring[kept, k, w], day)
                                                                       for k in range(len(rings) - 1)} for w, (a, b) in enumerate(WINDOWS)}}
    return body


def years_of(name, other, floor):
    """The events of a catalogue between the first and the last one that the fits use of another catalogue."""
    first, last = (common.load(name, floor), common.load(other, common.main_of(common.EXTERNAL[other])))
    with np.load(common.PREPARED / f"{name}.npz") as mine, np.load(common.PREPARED / f"{other}.npz") as theirs:
        used = theirs["mag"] >= common.main_of(common.EXTERNAL[other]) - 1e-9
        start = np.nanmin(mine["t_us"][mine["mag"] >= floor - 1e-9])          # day 0 of the catalogue is its first event
        low, high = (theirs["t_us"][used].min() - start) / 86_400e6, (theirs["t_us"][used].max() - start) / 86_400e6
    inside = (first.day >= low) & (first.day <= high)
    assert last.span <= high - low + 1e-6 and inside.sum() > 1000
    return common.catalogue(np.rint(first.day[inside] * 86_400e6).astype(np.int64), first.latitude[inside], first.longitude[inside], first.magnitude[inside])


def sources_of(name, keep):
    """The laws and the background probabilities from which the synthetic catalogues are drawn, fitted as in chance.py, control_local.py and control_patches.py."""
    floor, results, path = common.main_of(common.EXTERNAL[name]), PACKAGE / "results", keep / f"{name}.npz"
    events = common.smoothed(common.load(name, floor), common.chosen(name, results))
    if not path.exists():
        whole, table, found = run.kept(name, floor, results), common.limits(events), {}
        for world, end in (("ends at 300 days", "300 days, matched"), ("ends at 100 km", "100 km, matched")):
            card = common.on_card(events)
            card.keep(table[end].reach2, table[end].longest)
            fitted = common.fit(card, events, table[end], whole)
            card.close()
            if not run.sound(run.parts(fitted)):
                raise SystemExit(f"{name}, {world}: the fit is not sound")
            found[f"{world}, law"], found[f"{world}, share"] = fitted["law"], fitted["share"]
        moving = keep / f"{name}, changing.npz"                                # in a process of its own, as in control_local.py
        subprocess.run([sys.executable, "-B", "-X", "utf8", control_local.__file__, "--source", name, str(moving)], check=True)
        with np.load(moving) as data:
            found.update({"changing, law": data["law"], "changing, share": data["share"], "years": data["years"]})
        np.savez(path, **found, **{"no end, law": whole["law"], "no end, share": whole["share"]})
    with np.load(path) as data:
        return events, {key: data[key] for key in data.files}


def drawn(world, name, events, sources, draw):
    """A synthetic catalogue; those of chance.py, control_local.py and control_patches.py have the same seeds as there."""
    index, table = list(common.EXTERNAL).index(name), common.limits(events)
    if world in ("no end", "ends at 300 days", "ends at 100 km"):
        limit = {"no end": run.NONE, "ends at 300 days": table["300 days, matched"], "ends at 100 km": table["100 km, matched"]}[world]
        seed = [2026, 12, 25, 30, index, draw] if world == "ends at 100 km" else [2026, 12, 23, index, ("no end", "ends at 300 days").index(world), draw]
        return run.simulate(events, {"law": sources[f"{world}, law"], "share": sources[f"{world}, share"]}, seed, min(limit.reach2, run.WHOLE), limit.longest)
    which = "ends at 300 days" if world == "narrow" else "changing"
    seed = [2026, 12, 24, index, draw] if world == "changing" else [2026, 12, 25, 10, control_patches.KINDS.index("constant" if world == "narrow" else "changing"), index, draw]
    fine = events if world == "changing" else events._replace(width=control_patches.FINER.get(name, control_patches.USUAL) * events.width)
    return control_local.simulate(fine, sources[f"{which}, law"], sources[f"{which}, share"], None if world == "narrow" else float(sources["years"]), seed, table["300 days, matched"])


def same(name, world, draw, t, parent):
    """Stops if the catalogue is not the one that another program stored under this name."""
    folder, stem = {"no end": ("chance", f"{name}, law without end, {draw}"), "ends at 300 days": ("chance", f"{name}, law that ends at 300 days, {draw}"), "changing": ("control_local", f"{name}, {draw}"),
                    "narrow": ("control_patches", f"{name}, constant, {draw}"), "narrow and changing": ("control_patches", f"{name}, changing, {draw}")}.get(world, ("", ""))
    path = PACKAGE / "results" / "added" / folder / f"{stem}.json"
    if folder and path.exists():
        stored = json.loads(path.read_text(encoding="utf-8"))
        if stored["events"] != len(t) or abs(stored["true_background_share"] - float((parent < 0).mean())) > 1e-12:
            raise SystemExit(f"{name}, {world}, {draw}: not the catalogue that was stored")
        return True
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--worlds", nargs="*", default=list(WORLDS), choices=list(WORLDS))
    parser.add_argument("--keep", type=pathlib.Path)
    options = parser.parse_args()
    names = [name for name in common.EXTERNAL if not options.only or name in options.only]
    with tempfile.TemporaryDirectory() as scratch:
        keep = options.keep or pathlib.Path(scratch)
        keep.mkdir(parents=True, exist_ok=True)
        for name in names:
            floor = common.main_of(common.EXTERNAL[name])
            seen = options.out / "before_after" / f"{name}, observed.json"
            if not seen.exists():
                body, top = measured(name, common.load(name, floor), floor), common.EXTERNAL[name][0]
                others = {"above the highest threshold": {"smallest_magnitude": top, "asymmetry": measured(name, common.load(name, top), top)}}
                if name == "scsn-gc2025":
                    others["in the years of QTM"] = {"smallest_magnitude": floor, "asymmetry": measured(name, years_of(name, "scedc-qtm", floor), floor)}
                common.write_json(seen, {"catalogue": name, "smallest_magnitude": floor, "asymmetry": body, "others": others, **common.stamp()})
                run.say(name, "observed", {key: (round(row[0], 3), round(row[1], 3), row[2]) for key, row in body["1.5"]["by lag"].items() if row[0] is not None})
            missing, events = [world for world in options.worlds if not (options.out / "before_after" / f"{name}, {world}.json").exists()], None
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
                common.write_json(options.out / "before_after" / f"{name}, {world}.json", {"catalogue": name, "world": world, "draws": len(rows), "failed": failed, "checked against a stored catalogue": checked,
                                                                                         "asymmetry": rows, **common.stamp()})
                lags = [[row["1.5"]["by lag"][key][0] for row in rows] for key in rows[0]["1.5"]["by lag"]]
                run.say(name, world, len(rows), "draws,", checked, "checked", [None if None in x else (round(float(np.mean(x)), 3), round(float(np.std(x, ddof=1)), 3)) for x in lags],
                        round(time.perf_counter() - begin), "s")
    if options.only or options.worlds != list(WORLDS):
        return
    read = lambda name, what: json.loads((options.out / "before_after" / f"{name}, {what}.json").read_text(encoding="utf-8"))                                     # noqa: E731
    summary = {}
    for name in names:
        seen, worlds = read(name, "observed"), {}
        for world in WORLDS:
            rows = read(name, world)["asymmetry"]
            value = lambda row, above, path: (row[above]["by lag"][path[0]] if len(path) == 1 else row[above]["by distance"][path[0]][path[1]])[0]                # noqa: E731
            paths = [(key,) for key in rows[0]["1.5"]["by lag"]] + [(window, ring) for window, table in rows[0]["1.5"]["by distance"].items() for ring in table]
            worlds[world] = {"catalogues": len(rows), "asymmetry": {above: {", ".join(path): [value(row, above, path) for row in rows] for path in paths} for above in rows[0]}}
        summary[name] = {"smallest_magnitude": seen["smallest_magnitude"], "observed": seen["asymmetry"], "others": seen["others"], "worlds": worlds}
    common.write_json(options.out / "before_after.json", {"draws": options.draws, "above": ABOVE, "least radius": {name: LEAST.get(name, 1.0) for name in names}, "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
