"""Added after the freeze (section 9 of the protocol): the test with later events when the background goes on learning from them.

    python updated_background.py --out ../results/added [--draws 5] [--only scsn-hs2011 ...] [--keep folder]

In the test of the protocol the background is fitted on the first 70 % of the time and then kept, whereas every later event becomes a source of triggering for the ones after it. A law
without an end so goes on learning where seismicity is; a law that ends at 300 days forgets it, and the background has no Gaussian at a place that became active in the meantime. A part
of the loss of a law that ends could come from this alone. Here the background learns too. When a later event has occurred, its background probability under the law of the test is
computed, and from then on the event has a Gaussian of its own with that weight; its width is the distance to the k-th nearest of the epicentres that came before it, or the least
width, with the k and the least width of the background of the fit. The background rate at the time t is the sum of the weights of all the events up to t, spread by their Gaussians,
divided by the time since the beginning of the catalogue. Nothing that comes after an event is used to predict it. The laws are those of the test, fitted on the first 70 % of the time.

The same is done in synthetic catalogues, drawn again and compared with the stored ones: without an end, and with an end at 300 days and each of the four kinds of background, wide or
narrow and constant or changing in time. They show whether the updated background makes the test reject a true end less often. The background of each one is the one that its own events
chose when it was tested before. The program stops if a gain with the background kept differs from the stored one."""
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
from before_after import drawn, same, sources_of                              # noqa: E402
from later_blocks import BLOCKS, error                                        # noqa: E402

LAWS = ("300 days, matched", "1000 days, matched", "100 km, matched")
WORLDS = {"no end": ("control", "{}, law without end, {}"), "ends at 300 days": ("control", "{}, law that ends at 300 days, {}"), "changing": ("control_local", "{}, {}"),
          "narrow": ("control_patches", "{}, constant, {}"), "narrow and changing": ("control_patches", "{}, changing, {}")}


@nb.njit(parallel=True, cache=True)
def earlier_widths(place, first, neighbour):
    """Distance from every event after the first ones to the ``neighbour``-th nearest of the epicentres before it in the catalogue."""
    out = np.empty(len(place) - first)
    for i in nb.prange(first, len(place)):
        near = np.full(neighbour, np.inf)
        for j in range(i):
            r2 = (place[i, 0] - place[j, 0]) ** 2 + (place[i, 1] - place[j, 1]) ** 2 + (place[i, 2] - place[j, 2]) ** 2
            if r2 < near[-1]:
                k = neighbour - 1
                while k > 0 and near[k - 1] > r2:
                    near[k] = near[k - 1]
                    k -= 1
                near[k] = r2
        out[i - first] = np.sqrt(near[-1])
    return out


@nb.njit(cache=True)
def learn(day, place, first, kept, triggered, width):
    """Rate at every later event and its background probability, when each one adds its Gaussian to the background of those after it. ``kept``: sum of the Gaussians of the first events."""
    n = len(day) - first
    added, rate, share = np.zeros(n), np.empty(n), np.empty(n)
    for i in range(n):
        a = first + i
        ground = (kept[i] + added[i]) / day[a]
        rate[i] = ground + triggered[i]
        share[i] = ground / rate[i]
        narrow = 0.5 / width[i] ** 2
        height = share[i] * narrow / np.pi
        for k in range(i + 1, n):
            b = first + k
            if day[b] > day[a]:
                x = narrow * ((place[a, 0] - place[b, 0]) ** 2 + (place[a, 1] - place[b, 1]) ** 2 + (place[a, 2] - place[b, 2]) ** 2)
                if x < 40.0:
                    added[k] += height * np.exp(-x)
    return rate, share


def scores(events, smoothing, limits):
    """The test of later_ends.split with the background kept and with the one that learns."""
    early = common.smoothed(run.until(events, 0.7 * events.span), smoothing)
    first, (neighbour, least) = len(early.m), run.SMOOTHINGS[smoothing]
    day = events.day[first:]
    blocks = np.array_split(np.arange(len(day)), BLOCKS)
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [events.span])
    width = np.maximum(earlier_widths(events.place, first, neighbour), least)
    card, both, found, whole = common.on_card(early), run.with_later(events, early), {}, None
    for label, limit in {"complete": run.NONE, **limits}.items():
        card.keep(limit.reach2, limit.longest)
        result = common.fit(card, early, limit, whole)
        whole = whole or result
        weight = np.zeros(len(events.m))
        weight[:first] = result["share"]
        log, count = run.score(both, events, early, result, limit, edges)
        triggered = both.sums(result["law"])[first:, 0]                         # score() left the limit on the card
        kept = both.smooth(weight)[first:]
        rate, share = learn(events.day, events.place, first, kept, triggered, width)
        mass, spread = result["share"].sum(), np.log(edges)
        learned = np.diff(spread) * mass + np.array([(share * np.clip(np.log(b) - np.maximum(np.log(a), np.log(day)), 0, None)).sum() for a, b in zip(edges, edges[1:])])
        found[label] = {"kept": (log, count), "learned": (np.log(rate), count - mass / early.span * np.diff(edges) + learned),
                        "sound": run.sound(run.parts(result)), "share": float(share.mean())}
    card.close(), both.close()
    body = {"later_events": len(day), "sound": all(one["sound"] for one in found.values()), "expected": {}, "share of the later events": {k: one["share"] for k, one in found.items()}, "laws": {}}
    for kind in ("kept", "learned"):
        body["expected"][kind] = {label: float(one[kind][1].sum()) for label, one in found.items()}
    for label, one in found.items():
        better = np.array([(one["learned"][0] - one["kept"][0])[block].sum() for block in blocks]) - (one["learned"][1] - one["kept"][1])
        body["laws"][label] = {"gain by learning": float(better.sum()), "error of it": error(better)}
        if label == "complete":
            continue
        for kind in ("kept", "learned"):
            log, count = one[kind][0] - found["complete"][kind][0], one[kind][1] - found["complete"][kind][1]
            gains = np.array([log[block].sum() for block in blocks]) - count
            scaled = log - np.log(one[kind][1].sum() / found["complete"][kind][1].sum())
            placed = np.array([scaled[block].sum() for block in blocks])
            body["laws"][label][kind] = {"gain": float(gains.sum()), "error": error(gains), "gain_by_place_and_time": float(placed.sum()), "error_of_the_gain_by_place_and_time": error(placed)}
    return body


def check(body, stored, name):
    """Stops if a gain with the background kept is not the stored one."""
    for label, row in body["laws"].items():
        if label in stored and "kept" in row and abs(row["kept"]["gain"] - stored[label]["gain"]) > 0.02 * max(1.0, abs(stored[label]["gain"]) ** 0.5):
            raise SystemExit(f"{name}, {label}: {row['kept']['gain']}, not {stored[label]['gain']}")


def told(body):
    return {label: tuple(round(row[kind][key]) for kind in ("kept", "learned") for key in ("gain", "error", "gain_by_place_and_time", "error_of_the_gain_by_place_and_time"))
            for label, row in body["laws"].items() if "kept" in row}, {label: round(row["gain by learning"]) for label, row in body["laws"].items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draws", type=int, default=5)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--keep", type=pathlib.Path)
    options = parser.parse_args()
    results, names = PACKAGE / "results", [name for name in common.EXTERNAL if not options.only or name in options.only]
    where = lambda name, world, draw: options.out / "updated_background" / f"{name}, {world}{f', {draw}' if draw else ''}.json"                                   # noqa: E731
    known = json.loads((results / "added" / "later_ends.json").read_text(encoding="utf-8"))["catalogues"]
    for name in names:
        path = where(name, "observed", 0)
        if path.exists():
            continue
        events, begin = common.load(name, common.main_of(common.EXTERNAL[name])), time.perf_counter()
        table = common.limits(events)
        body = scores(events, common.chosen(name, results), {label: table[label] for label in LAWS})
        check(body, known[name]["laws"], name)
        common.write_json(path, {"catalogue": name, **body, **common.stamp()})
        run.say(name, "observed", body["later_events"], {kind: {k: round(v) for k, v in row.items()} for kind, row in body["expected"].items()}, *told(body), round(time.perf_counter() - begin), "s")
    with tempfile.TemporaryDirectory() as scratch:
        keep = options.keep or pathlib.Path(scratch)
        keep.mkdir(parents=True, exist_ok=True)
        for draw in range(1, options.draws + 1):                                # one of every kind first, so that a part of the work is balanced
            for name in names:
                for world, (folder, stem) in WORLDS.items():
                    path, stored = where(name, world, draw), results / "added" / folder / f"{stem.format(name, draw)}.json"
                    if path.exists() or not stored.exists():
                        continue
                    before = json.loads(stored.read_text(encoding="utf-8"))
                    if "failed" in before:
                        continue
                    begin = time.perf_counter()
                    events, sources = sources_of(name, keep)
                    t, latitude, longitude, magnitude, parent = drawn(world, name, events, sources, draw)
                    if not same(name, world, draw, t, parent):
                        raise SystemExit(f"{name}, {world}, {draw}: nothing to compare with")
                    plain = common.catalogue(t, latitude, longitude, magnitude)
                    body = scores(plain, before["chosen"], {label: common.limits(plain)[label] for label in LAWS[::2]})
                    check(body, (before["test"] if "test" in before else before["tests"]["with the background chosen"])["laws"], f"{name}, {world}, {draw}")
                    common.write_json(path, {"catalogue": name, "world": world, "draw": draw, "chosen": before["chosen"], **body, **common.stamp()})
                    run.say(name, world, draw, *told(body), round(time.perf_counter() - begin), "s")
    if options.only:
        return
    summary = {}
    for name in names:
        summary[name] = {"observed": {k: v for k, v in json.loads(where(name, "observed", 0).read_text(encoding="utf-8")).items() if k in ("later_events", "sound", "expected", "laws", "share of the later events")}, "worlds": {}}
        for world in WORLDS:
            found = [json.loads(path.read_text(encoding="utf-8")) for path in (where(name, world, draw) for draw in range(1, options.draws + 1)) if path.exists()]
            summary[name]["worlds"][world] = {"catalogues": len(found), "not sound": sum(not body["sound"] for body in found), "laws": {
                label: {kind: {key: [body["laws"][label][kind][key] for body in found] for key in ("gain", "error", "gain_by_place_and_time", "error_of_the_gain_by_place_and_time")}
                        for kind in ("kept", "learned")} for label in LAWS[::2]}}
    common.write_json(options.out / "updated_background.json", {"draws": options.draws, "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
