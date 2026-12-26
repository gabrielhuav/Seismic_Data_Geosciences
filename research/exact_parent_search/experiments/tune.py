"""Development only: choose the free parameters of every design, and the main design, on the development catalogues.

Rule (fixed in the protocol). The cost of a configuration on a catalogue is its one-thread time for build and search, with the floor of
10 m. Every design is tuned for w = 1 and again for w = 0. Stage 1 runs the whole grid once on three catalogues; stage 2 runs the five
best configurations three times on all the development catalogues and keeps medians. Costs are divided by the smallest one of the design
on the same catalogue; the configuration with the smallest geometric mean of the ratios is chosen. A grid must reach beyond the chosen
value: ``edges`` lists the parameters whose chosen value is the largest or the smallest one offered, unless no smaller one exists. The
main design of the article is the one whose chosen configuration for w = 1 has the smallest geometric mean of costs; among designs
within 10 per cent of it, the one with fewer parameters. With w = 0 a frontier holds one pair, which makes it the design with maxima,
and bands of magnitude have no use: those designs are not tuned for it.

Each design waits for an idle computer; the use that other programs made of it is recorded for each stage, and a design with a stage
above 5 per cent is tuned again, up to three runs in all (``--only`` allows more). ``freeze.py`` seals only a tuning of the present code.
This script never opens an external catalogue.
"""
import argparse
import itertools
import json
import pathlib
import time

import numpy as np

from common import DEVELOPMENT, PACKAGE, Watch, disturbed, environment, keep_awake, label, load, source_hashes, wait_until_idle, write_json
from baselines import run as other
from exact_parent import find_parents

grid = itertools.product
ONE_TREE = [dict(leaf=leaf, cap=1) for leaf in (16, 32, 64, 128, 256, 512, 1024)]
FOREST = [dict(base=base, leaf=leaf, cap=1) for base, leaf in grid((32, 64, 128, 256, 512), (16, 32, 64, 128, 256)) if leaf <= base]
STRIPS = [dict(factor=factor, running=True, stop_outward=stop) for factor, stop in grid((0.25, 0.5, 1.0, 2.0, 4.0), (False, True))]
PUBLISHED = [dict(factor=1.0, running=False, stop_outward=False)]
SPACE = {                                                  # method, and the configurations to try for w = 1 and for w = 0
    "tree, frontier": ("index", {1: [dict(leaf=leaf, cap=cap) for leaf, cap in grid((16, 32, 64, 128, 256), (2, 3, 4, 6, 8, 64))]}),
    "tree, maxima": ("index", {1: ONE_TREE, 0: ONE_TREE}),
    "forest, frontier": ("forest", {1: [dict(base=base, leaf=leaf, cap=cap) for base, leaf, cap
                                        in grid((32, 64, 128, 256, 512), (16, 32, 64, 128), (2, 3, 4, 8)) if leaf <= base]}),
    "forest, maxima": ("forest", {1: FOREST, 0: FOREST}),
    "magnitude bands": ("bands", {1: [dict(width=width, leaf=leaf, cap=1)
                                      for width, leaf in grid((0.5, 1.0, 1.5, 2.0, 3.0, 4.0), (32, 64, 128, 256))]}),
    "space-time tree": ("spacetime", {w: [dict(leaf=leaf, time_scale=ts, magnitude_scale=ms) for leaf, ts, ms
                                          in grid((16, 32, 64, 128, 256), (0.03, 0.1, 0.3, 1.0, 3.0), (0.0, 0.3)[:1 + w])] for w in (1, 0)}),
    "strips, as published": ("strips", {1: PUBLISHED, 0: PUBLISHED}),
    "strips, improved": ("strips", {1: STRIPS, 0: STRIPS}),
}
PARAMETERS = {"tree, frontier": 2, "tree, maxima": 1, "forest, frontier": 3, "forest, maxima": 2, "magnitude bands": 2, "space-time tree": 3,
              "strips, as published": 0, "strips, improved": 2}
LEAST = {"cap": 2, "magnitude_scale": 0.0}                 # no smaller value exists: with one pair, a frontier is the maxima
FIRST = ("nrcan-full", "ssn-m35", "etas-b1.0-500000")
KEPT, PASSES, ATTEMPTS = 5, 3, 3
FLOOR_M = 10.0
TIMED = ("arithmetic.py", "tree.py", "structures.py", "synthetic.py", "tune.py")      # not api.py and run.py, where the choices are written later
PATIENCE_S = 6 * 3600.0
SAMPLE = 10_000          # queries used for the space-time tree, which is much slower; its search time is scaled to all queries


def cost(method, catalogue, w, options):
    n = len(catalogue[0])
    if method == "index":
        info = find_parents(*catalogue, w=w, r_min=FLOOR_M, **options).info
        return info["build_s"] + info["search_s"]
    targets = np.sort(np.random.default_rng(3).choice(n, min(n, SAMPLE), replace=False)) if method == "spacetime" else None
    info = other.find_parents(method, *catalogue, w=w, r_min=FLOOR_M, targets=targets, **options).info
    return info["build_s"] + info["search_s"] * (1 if targets is None else n / len(targets))


def ranked(table):
    score = np.exp(np.log(table / table.min(axis=0)).mean(axis=1))
    return np.argsort(score, kind="stable"), score


def at_the_edge(name, value, configurations):
    offered = {c[name] for c in configurations}
    if isinstance(value, bool) or len(offered) == 1:
        return False
    return value == max(offered) or (value == min(offered) and value > LEAST.get(name, -1))


def main_design(mean):
    """The fastest one, or the one with fewest parameters among those that take less than 1.1 times as long."""
    return min((name for name in mean if mean[name] <= 1.1 * min(mean.values())), key=lambda name: (PARAMETERS[name], mean[name]))


def tuned(design, w, sets, warm):
    """Both stages of one design for one weight."""
    method, configurations = SPACE[design][0], SPACE[design][1][w]
    for config in configurations:
        cost(method, warm, 1.0, config)
    wait_until_idle(patience_s=PATIENCE_S)
    watch = Watch()
    table = np.array([[cost(method, sets[name], w, config) for name in FIRST] for config in configurations])
    order, score = ranked(table)
    first = {"catalogues": FIRST, **watch.read(), "ranking": [
        {**configurations[k], "score": round(float(score[k]), 4), "seconds": np.round(table[k], 4).tolist()} for k in order]}
    kept = [configurations[k] for k in order[:KEPT]]
    times, watch = np.empty((PASSES, len(kept), len(DEVELOPMENT))), Watch()
    for step in range(PASSES):
        for c, name in enumerate(DEVELOPMENT):
            for k in np.roll(np.arange(len(kept)), step):
                times[step, k, c] = cost(method, sets[name], w, kept[k])
    table = np.median(times, axis=0)
    order, score = ranked(table)
    chosen = kept[order[0]]
    second = {"catalogues": DEVELOPMENT, **watch.read(), "ranking": [
        {**kept[k], "score": round(float(score[k]), 4), "seconds": np.round(table[k], 4).tolist()} for k in order]}
    return {"chosen": chosen, "edges": [name for name, value in chosen.items() if at_the_edge(name, value, configurations)],
            "geometric_mean_s": float(np.exp(np.log(table[order[0]]).mean())), "stage_1": first, "stage_2": second}


def was_disturbed(result):
    return disturbed(result["stage_1"]) or disturbed(result["stage_2"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=pathlib.Path, default=PACKAGE / "results" / "development" / "tuning.json")
    parser.add_argument("--only", nargs="*", choices=SPACE, help="tune these designs again and keep the others of the file")
    options = parser.parse_args()
    keep_awake()
    sets = {name: load(name) for name in DEVELOPMENT}
    warm = tuple(column[:3000] for column in sets["ssn-m35"])
    body = {"label": "development data", "rule": __doc__, "environment": environment(),
            "sources": {name: value for name, value in source_hashes().items() if name.split("/")[-1] in TIMED},
            "catalogues": {name: {"events": len(c[0]), "label": label(name)} for name, c in sets.items()}, "designs": {}}
    if options.only:
        earlier = json.loads(options.out.read_text(encoding="utf-8"))
        if any(earlier.get(key) != body[key] for key in ("environment", "catalogues", "sources")):
            raise SystemExit("the file comes from another computer, other catalogues or other code: tune every design again")
        body["designs"] = earlier["designs"]
    for design in options.only or SPACE:
        body["designs"][design] = {"method": SPACE[design][0]}
        for w in SPACE[design][1]:
            for attempt in range(1, ATTEMPTS + 1):
                result = body["designs"][design][f"w={w}"] = {**tuned(design, w, sets, warm), "attempts": attempt}
                print(time.strftime("%H:%M:%S"), f"{design}, w = {w}:", json.dumps(result["chosen"]), round(result["geometric_mean_s"], 4),
                      "at the edge of the grid:", result["edges"], "others", result["stage_1"]["others_percent"],
                      result["stage_2"]["others_percent"], "%", flush=True)
                if not was_disturbed(result):
                    break
        body["main_design"] = main_design({name: b["w=1"]["geometric_mean_s"] for name, b in body["designs"].items()})
        write_json(options.out, body)
    print("main design:", body["main_design"], "; disturbed:", [(name, w) for name, b in body["designs"].items() for w in ("w=1", "w=0")
                                                                if w in b and was_disturbed(b[w])], flush=True)


if __name__ == "__main__":
    main()
