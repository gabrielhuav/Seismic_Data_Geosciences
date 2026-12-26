"""Write the plans of the timed experiments. The plans are part of the protocol; ``execute.py`` runs them.

    python plans.py --out <folder>

Every cell runs in its own process and is compared bit by bit with the reference of its catalogue and metric (cells with
"reference": true): an exhaustive scan over all pairs or, for the synthetic series up to 10^7 events, the tree with one thread,
which is itself compared with the scan for a random sample of events. The plan ``designs`` goes first: ``scaling`` uses its references.
"""
import argparse
import json
import pathlib

from common import EXTERNAL, PACKAGE, write_json

FLOOR = {"r_min": 10.0}
ALL = 12
SAMPLE = 20_000
REGISTRY = json.loads((PACKAGE / "data" / "CATALOGS.json").read_text(encoding="utf-8"))["catalogs"]
B_VALUE = {c["name"]: round(c["gutenberg_richter"]["b"], 2) for c in REGISTRY if c["name"] in EXTERNAL}


def configurations(w=1):
    """Chosen on the development data by ``tune.py``; the fastest design there comes first. For w = 0 the main design keeps what it uses
    for w = 1, as the library does, and the designs that have no use there are left out."""
    tuned = json.loads((PACKAGE / "results" / "development" / "tuning.json").read_text(encoding="utf-8"))
    main, designs = tuned["main_design"], tuned["designs"]
    chosen = {name: body["w=1" if name == main else f"w={w}"] for name, body in designs.items() if name == main or f"w={w}" in body}
    return {name: (designs[name]["method"], chosen[name]["chosen"]) for name in sorted(chosen, key=lambda name: chosen[name]["geometric_mean_s"])}


class Plan(list):
    def add(self, name, catalogue, method, options, repetitions=3, reference=False, **variant):
        self.append({"id": name, "cell": {"catalogue": catalogue, **variant, "method": method, "options": options},
                     "repetitions": repetitions, "reference": reference})


def designs(tuned):
    """Q1 and Q2: identity and cost of every exact design on the five external catalogues."""
    plan = Plan()
    for name in EXTERNAL:
        for w in (1.0, 0.0):
            metric, repetitions, chosen_for = {"w": w, **FLOOR}, 3 if w else 1, tuned if w else configurations(0)
            key = f"{name}.w{w:g}"
            plan.add(f"{key}.scan-{ALL}", name, "scan", {**metric, "threads": ALL}, repetitions, reference=True)
            for design, (method, chosen) in chosen_for.items():
                extra = {"targets": SAMPLE} if design == "space-time tree" else {}
                plan.add(f"{key}.{design.replace(', ', '-').replace(' ', '-')}", name, method, {**metric, **chosen, "threads": 1}, repetitions, **extra)
            for design in ("tree, frontier", "forest, frontier" if w else "forest, maxima", "strips, as published"):
                method, chosen = chosen_for[design]
                plan.add(f"{key}.{design.replace(', ', '-').replace(' ', '-')}-{ALL}", name, method, {**metric, **chosen, "threads": ALL}, repetitions)
        plan.add(f"{name}.w1.scan-1", name, "scan", {"w": 1.0, **FLOOR, "threads": 1}, 1)
        for design, threads in (("tree, frontier", 1), ("tree, frontier", ALL), ("tree, maxima", 1), ("forest, frontier", 1),
                                ("forest, maxima", 1), ("strips, as published", 1), ("magnitude bands", 1), ("space-time tree", 1)):
            method, chosen = tuned[design]
            extra = {"targets": SAMPLE} if design == "space-time tree" else {}
            plan.add(f"{name}.memory.{design.replace(', ', '-').replace(' ', '-')}-{threads}", name, method,
                     {"w": 1.0, **FLOOR, **chosen, "threads": threads}, 1, memory=True, **extra)
        metric = {"w": B_VALUE[name], **FLOOR}
        plan.add(f"{name}.wb.scan-{ALL}", name, "scan", {**metric, "threads": ALL}, 1, reference=True)
        for design in ("tree, frontier", "tree, maxima", "strips, as published"):
            method, chosen = tuned[design]
            plan.add(f"{name}.wb.{design.replace(', ', '-').replace(' ', '-')}", name, method, {**metric, **chosen, "threads": 1}, 1)
    plan.add("comcat-global.d1.3.scan-12", "comcat-global", "scan", {"w": 1.0, "d": 1.3, **FLOOR, "threads": ALL}, 1, reference=True)
    plan.add("comcat-global.d1.3.tree", "comcat-global", "index", {"w": 1.0, "d": 1.3, **FLOOR, **tuned["tree, frontier"][1], "threads": 1}, 3)
    return plan


def definition(tuned):
    """Q1: the scan against the plain double loop, and what a row-by-row array program costs."""
    plan = Plan()
    metric = {"w": 1.0, **FLOOR}
    for name in EXTERNAL:                                                     # random queries, all their earlier events
        plan.add(f"{name}.w1.scan-{ALL}", name, "scan", {**metric, "threads": ALL}, 1, reference=True)
        plan.add(f"{name}.w1.definition-sample", name, "definition", {**metric, "threads": ALL}, 1, targets=SAMPLE)
    small = {"min_magnitude": 2.0}
    plan.add("hs2011-m2.scan", "scsn-hs2011", "scan", {**metric, "threads": ALL}, 3, reference=True, **small)
    plan.add("hs2011-m2.definition", "scsn-hs2011", "definition", {**metric, "threads": 1}, 1, **small)
    plan.add("hs2011-m2.numpy-rows", "scsn-hs2011", "numpy-rows", metric, 1, **small)
    plan.add("hs2011-m2.tree", "scsn-hs2011", "index", {**metric, **tuned["tree, frontier"][1], "threads": 1}, 3, **small)
    plan.add("hs2011-m2.strips", "scsn-hs2011", "strips", {**metric, "threads": 1}, 3, **small)
    return plan


def ablation(tuned):
    """Q3: what the frontier adds, as a function of its capacity, and bounds with one factor."""
    plan = Plan()
    leaf, chosen = tuned["tree, frontier"][1]["leaf"], tuned["tree, frontier"][1]["cap"]
    for name in EXTERNAL:
        metric = {"w": 1.0, **FLOOR}
        plan.add(f"{name}.scan", name, "scan", {**metric, "threads": ALL}, 1, reference=True)
        for cap in sorted({1, 2, 3, 4, 6, 8, 16, 64, chosen}):
            plan.add(f"{name}.cap{cap}", name, "index", {**metric, "leaf": leaf, "cap": cap, "threads": 1}, 3)
        for use, label in ((1, "space"), (2, "space-time"), (3, "space-magnitude")):
            plan.add(f"{name}.{label}", name, "ablation", {**metric, "use": use, "leaf": leaf, "cap": chosen}, 1, targets=SAMPLE)
    return plan


def scaling(tuned):
    """Q2: growth with the number of events, crossover with the scan at equal threads, threads."""
    plan = Plan()
    metric = {"w": 1.0, **FLOOR}
    tree, strips = tuned["tree, frontier"][1], tuned["strips, as published"][1]
    forest = next(chosen for name, (_, chosen) in tuned.items() if name.startswith("forest"))              # the faster one of the two
    for name, sizes in (("scedc-qtm", (1000, 3000, 10_000, 30_000, 100_000, 300_000, 1_000_000)),
                        ("geonet-nz", (1000, 3000, 10_000, 30_000, 100_000, 300_000))):
        for n in sizes:
            key, thin = f"{name}.n{n}", {"thin": n}
            plan.add(f"{key}.scan-{ALL}", name, "scan", {**metric, "threads": ALL}, 3 if n < 10 ** 6 else 1, reference=True, **thin)
            plan.add(f"{key}.tree-1", name, "index", {**metric, **tree, "threads": 1}, 3, **thin)
            plan.add(f"{key}.tree-{ALL}", name, "index", {**metric, **tree, "threads": ALL}, 3, **thin)
            plan.add(f"{key}.forest-1", name, "forest", {**metric, **forest, "threads": 1}, 3, **thin)
            plan.add(f"{key}.strips-1", name, "strips", {**metric, **strips, "threads": 1}, 3 if n < 10 ** 6 else 1, **thin)
            if n <= 100_000:
                plan.add(f"{key}.scan-1", name, "scan", {**metric, "threads": 1}, 3, **thin)
    for n in (100_000, 300_000, 1_000_000, 3_000_000, 10_000_000):
        name = f"etas-b1.0-{n}"
        plan.add(f"etas.n{n}.tree-1", name, "index", {**metric, **tree, "threads": 1}, 3, reference=True)
        plan.add(f"etas.n{n}.scan-sample", name, "scan", {**metric, "threads": ALL}, 1, targets=SAMPLE)
        plan.add(f"etas.n{n}.tree-{ALL}", name, "index", {**metric, **tree, "threads": ALL}, 3)
        if n <= 3_000_000:
            plan.add(f"etas.n{n}.forest-1", name, "forest", {**metric, **forest, "threads": 1}, 3)
            plan.add(f"etas.n{n}.strips-1", name, "strips", {**metric, **strips, "threads": 1}, 3 if n < 10 ** 6 else 1)
    for name in ("scsn-gc2025", "scedc-qtm"):
        for threads in (1, 2, 3, 4, 6, 12):
            plan.add(f"{name}.threads{threads}.tree", name, "index", {**metric, **tree, "threads": threads}, 3)
    return plan


def adverse(tuned):
    """Q1 and Q2: inputs that work against the bounds, and other exponents."""
    plan = Plan()
    cases = {"decreasing-magnitudes": ("etas-b1.0-200000", {"decreasing_magnitudes": True}, {"w": 1.0, **FLOOR}),
             "random-catalogue-w1": ("etas-b1.0-200000", {"randomised_seed": 5}, {"w": 1.0, **FLOOR}),
             "random-catalogue-w0": ("etas-b1.0-200000", {"randomised_seed": 5}, {"w": 0.0, **FLOOR}),
             "one-epicentre": ("etas-b1.0-200000", {"one_epicentre": True}, {"w": 1.0, **FLOOR}),
             "one-epicentre-no-floor": ("etas-b1.0-200000", {"one_epicentre": True}, {"w": 1.0, "r_min": 0.0}),
             "heavy-weight": ("scsn-hs2011", {}, {"w": 2.0, **FLOOR}), "small-d": ("scsn-hs2011", {}, {"w": 1.0, "d": 1.0, **FLOOR}),
             "large-d": ("scsn-hs2011", {}, {"w": 1.0, "d": 3.0, **FLOOR}), "qtm-no-floor": ("scedc-qtm", {}, {"w": 1.0, "r_min": 0.0}),
             "hypocentral": ("scsn-hs2011", {"hypocentral": True}, {"w": 1.0, "d": 2.6, **FLOOR})}
    for key, (name, variant, metric) in cases.items():
        chosen = tuned if metric["w"] else configurations(0)
        tree, maxima, forest = (chosen[k][1] for k in ("tree, frontier", "tree, maxima", "forest, frontier" if metric["w"] else "forest, maxima"))
        plan.add(f"{key}.scan", name, "scan", {**metric, "threads": ALL}, 1, reference=True, **variant)
        plan.add(f"{key}.tree-frontier", name, "index", {**metric, **tree, "threads": 1}, 1, **variant)
        plan.add(f"{key}.tree-maxima", name, "index", {**metric, **maxima, "threads": 1}, 1, **variant)
        if key != "hypocentral":
            plan.add(f"{key}.forest", name, "forest", {**metric, **forest, "threads": 1}, 1, **variant)
            plan.add(f"{key}.strips", name, "strips", {**metric, "threads": 1}, 1, **variant)
    return plan


PLANS = {"designs": designs, "definition": definition, "ablation": ablation, "scaling": scaling, "adverse": adverse}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=pathlib.Path, default=PACKAGE / "experiments" / "plans")
    options = parser.parse_args()
    tuned = configurations()
    for name, make in PLANS.items():
        plan = make(tuned)
        assert len({item["id"] for item in plan}) == len(plan)
        write_json(options.out / f"{name}.json", plan)
        print(name, len(plan), "cells", sum(item["repetitions"] for item in plan), "runs")


if __name__ == "__main__":
    main()
