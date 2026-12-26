"""Added after the freeze (section 9 of the protocol): the test with later events, and the changes of the background share, when the background of the fits has a second, finer scale.

    python two_scales.py --out ../results/added [--draws 5] [--only scsn-hs2011 ...] [--part observed synthetic] [--kinds "finer, constant" ...]
    python two_scales.py --out ../results/added --part summary

control_patches.py shows that the test of the article can reject a limit that is true when the real background has details much finer than the smoothing of the fits: the law without an
end then uses the old events as a map of the active places. Here both laws may have that map. The background is (1 - w) times the sum of the Gaussians of the article plus w times the
same sum with Gaussians narrower by one factor, 1/3 or 1/10; each fit finds its own w, the one of largest likelihood for the background probabilities of the turn. Everything else is as
in experiment E3. Every law chooses its own background, with one scale or with two, by the events between 50 and 70 % of the time, is fitted with it on the first 70 % and compared on the
last 30 %.

The test is made on the five observed catalogues, with the background chosen for each one as the wider scale, and on synthetic catalogues whose law is known, with the background that the
events of each one had chosen: the first ones of chance.py (law without an end; law that ends at 300 days), control_local.py (law that ends, background that changes in time) and
control_patches.py (law that ends, narrower sources, constant or changing). The article uses the last two kinds, made from HS2011 and GC2025. For the observed catalogues the complete fit and
three matched limits are repeated on all the events with every factor, for the changes of the background share.

Every catalogue has its own file, so the program can be stopped and started again."""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile
import time

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
import control                                                                # noqa: E402
import control_local                                                          # noqa: E402
import control_patches                                                        # noqa: E402
from chance import WORLDS                                                     # noqa: E402
from later_blocks import BLOCKS, error                                        # noqa: E402

FACTORS = {"one scale": None, "1/3": 1 / 3, "1/10": 1 / 10}
TRUE = "300 days, matched"
SEEN = (TRUE, "1000 days, matched", "100 km, matched")
KINDS = {"law without end": "law without an end", "law that ends at 300 days": "law that ends", "changing": "law that ends, background that changes in time",
         "finer, constant": "law that ends, narrower sources", "finer, changing": "law that ends, narrower sources that change in time"}


class Pair:
    """Two cards with the same events: Gaussians as wide as in the article, with a mass 1 - w, and Gaussians ``factor`` times as wide, with a mass w."""

    def __init__(self, wide, fine, mass=None):
        self.wide, self.fine, self.held, self.mass = wide, fine, mass is not None, 0.3 if mass is None else mass

    passes = property(lambda self: self.wide.passes)

    def keep(self, *arguments):
        self.wide.keep(*arguments)

    def sums(self, law):
        return self.wide.sums(law)

    def smooth(self, weight, own=False):
        b, f = self.wide.smooth(weight, own), self.fine.smooth(weight, own)
        for _ in range(0 if self.held else 2000):                               # expectation and maximization for w alone, until it stands still
            new = float((weight * self.mass * f / np.maximum((1 - self.mass) * b + self.mass * f, 1e-300)).sum() / weight.sum())
            new, moved = min(max(new, 1e-6), 1 - 1e-6), abs(new - self.mass)
            self.mass = new
            if moved < 1e-7:
                break
        return (1 - self.mass) * b + self.mass * f

    def close(self):
        self.wide.close(), self.fine.close()


def cards(events, factor, mass=None):
    wide = common.on_card(events)
    return wide if factor is None else Pair(wide, common.on_card(events._replace(width=factor * events.width)), mass)


def scored(seen, early, result, limit, edges, factor, mass):
    """run.score with the background of the fit on the ``early`` events; the later ones have no Gaussian."""
    both = cards(seen._replace(width=np.concatenate((early.width, np.full(len(seen.m) - len(early.m), 1e3))), area=None), factor, mass)
    out = run.score(both, seen, early, result, limit, edges)
    both.close()
    return out


def tested(events, smoothing, labels):
    """The test of the article for the laws with the limits ``labels``: every law with each background and with the one that it chooses."""
    limits = {"complete": run.NONE, **{label: common.limits(events)[label] for label in labels}}
    seen, half = run.until(events, 0.7 * events.span), common.smoothed(run.until(events, 0.5 * events.span), smoothing)
    early = common.smoothed(seen, smoothing)
    day = events.day[len(early.m):]
    blocks = np.array_split(np.arange(len(day)), BLOCKS)
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [events.span])
    rows, kept = {label: {} for label in limits}, {}
    for key, factor in FACTORS.items():
        a, b, whole = cards(half, factor), cards(early, factor), {}
        for label, limit in limits.items():
            a.keep(limit.reach2, limit.longest), b.keep(limit.reach2, limit.longest)
            first, later = (common.fit(card, part, limit, whole[number]) if whole else None for number, (card, part) in enumerate(((a, half), (b, early))))
            if not whole:
                first, later = common.fit(a, half), common.fit(b, early)
            mass = [getattr(card, "mass", 0.0) for card in (a, b)]
            if label == "complete":
                whole = {0: first, 1: later}
            choice, count = scored(seen, half, first, limit, (half.span, seen.span), factor, mass[0])
            kept[label, key] = scored(events, early, later, limit, edges, factor, mass[1])
            rows[label][key] = {"choice": float(choice.sum() - count.sum()), "mass": mass[1], "share": float(later["share"].mean()), "log_likelihood": later["log_likelihood"],
                                "later_log_likelihood": float(kept[label, key][0].sum() - kept[label, key][1].sum()), "expected": float(kept[label, key][1].sum()),
                                "sound": run.sound(run.parts(first)) and run.sound(run.parts(later))}
        a.close(), b.close()
    best = {label: max(rows[label], key=lambda key: rows[label][key]["choice"]) for label in limits}

    def against(mine, base):
        (log, count), (usual, usual_count) = kept[mine], kept[base]
        gains = np.array([(log - usual)[block].sum() for block in blocks]) - (count - usual_count)
        scaled = log - usual - np.log(count.sum() / usual_count.sum())
        placed = np.array([scaled[block].sum() for block in blocks])
        return {"gain": float(gains.sum()), "error": error(gains), "gain_by_place_and_time": float(placed.sum()), "error_of_the_gain_by_place_and_time": error(placed)}

    return {"later_events": len(day), "chosen": best, "fits": rows, "sound": all(row["sound"] for table in rows.values() for row in table.values()),
            "complete, against one scale": {key: against(("complete", key), ("complete", "one scale")) for key in FACTORS if key != "one scale"},
            "laws": {label: {"each with its choice": against((label, best[label]), ("complete", best["complete"])), **{key: against((label, key), ("complete", key)) for key in FACTORS}}
                     for label in labels}}


def shares(events, smoothing):
    """The complete fit and the matched limits on all the events, with every factor."""
    full, out = common.smoothed(events, smoothing), {}
    for key, factor in FACTORS.items():
        card = cards(full, factor)
        whole = common.fit(card, full)
        out[key] = {"share": float(whole["share"].mean()), "mass": getattr(card, "mass", 0.0), "log_likelihood": whole["log_likelihood"], "sound": run.sound(run.parts(whole)), "limits": {}}
        for label in SEEN:
            limit = common.limits(events)[label]
            card.keep(limit.reach2, limit.longest)
            cut = common.fit(card, full, limit, whole)
            out[key]["limits"][label] = {"change_percent": float(100 * (cut["share"].mean() / whole["share"].mean() - 1)), "gain": cut["log_likelihood"] - whole["log_likelihood"],
                                         "mass": getattr(card, "mass", 0.0), "same_origin": None, "sound": run.sound(run.parts(cut))}
        card.close()
    return out


def models(name, folder):
    """What is needed to draw the synthetic catalogues again, with the same numbers as the programs that made them."""
    path = pathlib.Path(folder) / f"{name}.npz"
    subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, "--sources", name, path], check=True)          # in a process of its own, as in control_local.py
    events = common.smoothed(common.load(name, common.main_of(common.EXTERNAL[name])), common.chosen(name, PACKAGE / "results"))
    with np.load(path) as kept:
        return {"events": events, "limit": common.limits(events)[control_local.END], **{key: kept[key] for key in kept.files}}


def keep_models(name, path):
    with tempfile.TemporaryDirectory() as folder:
        _, _, found = control_patches.sources_of(name, folder)
    np.savez(path, years=found["changing"][2], **{f"{part} {kind}": found[kind][number] for kind in found for number, part in enumerate(("law", "share"))})


def drawn(name, kind, draw, model, worlds):
    """A synthetic catalogue of another program and the background that its events had chosen; None if its sequence did not die out. Stops if it is not the same catalogue."""
    index, results = list(common.EXTERNAL).index(name), PACKAGE / "results" / "added"
    read = lambda folder, stem: json.loads((results / folder / f"{stem}.json").read_text(encoding="utf-8"))                                                     # noqa: E731
    if kind in WORLDS:
        stored = read("chance", f"{name}, {kind}, {draw}")
        if "failed" in stored:
            return None
        return control.drawn(name, kind, draw, index, list(WORLDS).index(kind), worlds, stored)[0], read("control", f"{name}, {kind}, {draw}")["chosen"]
    if kind == "changing":
        stored, seed, which, events = read("control_local", f"{name}, {draw}"), [2026, 12, 24, index, draw], "changing", model["events"]
    else:
        which = kind.split(", ")[1]
        stored, seed = read("control_patches", f"{name}, {which}, {draw}"), [2026, 12, 25, 10, control_patches.KINDS.index(which), index, draw]
        events = model["events"]._replace(width=control_patches.FINER.get(name, control_patches.USUAL) * model["events"].width)
    if "failed" in stored:
        return None
    t, latitude, longitude, magnitude, parent = control_local.simulate(events, model[f"law {which}"], model[f"share {which}"], float(model["years"]) if which == "changing" else None, seed,
                                                                       model["limit"])
    if len(t) != stored["events"] or abs(float((parent < 0).mean()) - stored["true_background_share"]) > 1e-12:
        raise SystemExit(f"{name}, {kind}, {draw}: not the catalogue that was stored")
    return common.catalogue(t, latitude, longitude, magnitude), stored["chosen"]


def said(test):
    return {label: {key: (round(row["gain"]), round(row["error"]), round(row["gain_by_place_and_time"]), round(row["error_of_the_gain_by_place_and_time"])) for key, row in table.items()}
            for label, table in test["laws"].items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--draws", type=int, default=5)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--part", nargs="*", default=["observed", "synthetic"], choices=["observed", "synthetic", "summary"])
    parser.add_argument("--kinds", nargs="*", default=list(KINDS), choices=list(KINDS))
    parser.add_argument("--sources", nargs=2, help=argparse.SUPPRESS)
    options = parser.parse_args()
    if options.sources:
        return keep_models(*options.sources)
    names, results, folder = [name for name in common.EXTERNAL if not options.only or name in options.only], PACKAGE / "results", options.out / "two_scales"
    where = lambda name, kind, draw: folder / f"{name}, {kind}, {draw}.json"                                                                                    # noqa: E731
    for name in names if "observed" in options.part else ():
        path, begin = folder / f"{name}, observed.json", time.perf_counter()
        if path.exists():
            continue
        events, best = common.load(name, common.main_of(common.EXTERNAL[name])), common.chosen(name, results)
        test, whole = tested(events, best, SEEN), shares(events, best)
        common.write_json(path, {"catalogue": name, "background chosen": best, "test": test, "shares": whole, **common.stamp()})
        run.say(name, "observed, chosen", test["chosen"], said(test), {key: (round(row["share"], 4), round(row["mass"], 3), {label: round(cut["change_percent"], 1) for label, cut in row["limits"].items()})
                                                                       for key, row in whole.items()}, round(time.perf_counter() - begin), "s")
    if "synthetic" in options.part:
        waiting, sources, worlds = [(draw, name, kind) for draw in range(1, options.draws + 1) for name in names for kind in options.kinds if not where(name, kind, draw).exists()], {}, {}
        with tempfile.TemporaryDirectory() as scratch:
            for draw, name, kind in waiting:
                if where(name, kind, draw).exists():                            # made by another process in the meantime
                    continue
                if name not in sources:
                    sources[name] = models(name, scratch)
                found, begin = drawn(name, kind, draw, sources[name], worlds), time.perf_counter()
                if found is None:
                    common.write_json(where(name, kind, draw), {"catalogue": name, "kind": kind, "draw": draw, "failed": "the sequence did not die out", **common.stamp()})
                    continue
                test = tested(*found, (TRUE,))
                common.write_json(where(name, kind, draw), {"catalogue": name, "kind": kind, "draw": draw, "background chosen": found[1], "test": test, **common.stamp()})
                run.say(name, kind, draw, "chosen", test["chosen"], said(test)[TRUE], round(time.perf_counter() - begin), "s")
    if options.part != ["summary"]:
        return
    summary = {}
    for name in names:
        summary[name] = {"observed": json.loads((folder / f"{name}, observed.json").read_text(encoding="utf-8")), "synthetic": {}}
        for kind in KINDS:
            files = [where(name, kind, draw) for draw in range(1, options.draws + 1)]
            if not any(path.exists() for path in files):                        # a kind that was not run for this catalogue
                continue
            found = [body for body in (json.loads(path.read_text(encoding="utf-8")) for path in files) if "failed" not in body]
            tables = [body["test"]["laws"][TRUE] for body in found]
            summary[name]["synthetic"][kind] = {"catalogues": len(found), "not sound": sum(not body["test"]["sound"] for body in found), "chosen": [body["test"]["chosen"] for body in found],
                                                "gain of the complete law by a second scale": [max(row["gain"] for row in body["test"]["complete, against one scale"].values()) for body in found],
                                                **{key: {column: [table[key][column] for table in tables] for pair in control.PARTS.values() for column in pair} for key in ("each with its choice", *FACTORS)}}
    common.write_json(options.out / "two_scales.json", {"draws": options.draws, "factors": list(FACTORS), "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
