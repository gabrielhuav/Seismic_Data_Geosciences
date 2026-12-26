"""Added after the freeze (section 9 of the protocol): the same limits for the two definitions of the parent, on the same events.

    python both_definitions.py --out ../results/added

The audit of the exact search and the experiments of this package use other limits and other events. This program takes the events of experiment E1 at the main
smallest magnitude and gives the nearest neighbour the matched limits of E1. The parent under a limit is the nearest of the earlier events within it. A link is strong
if its proximity is below the threshold fitted to the parents without a limit; an event without a strong link has no origin, as a background event of the
triggering model. For both definitions the file holds the events that keep their origin and the change of the share of events without one. Proximity, floor of 10 m,
fractal dimension 1.6 and weight 1 are those of the audit in research/exact_parent_search, whose programs are used without a change."""
import argparse
import json
import os
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
os.environ.setdefault("NUMBA_CACHE_DIR", str(PACKAGE.parents[1] / "outputs" / "triggering_limits" / "compiled"))
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE.parent / "exact_parent_search" / "python")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
from baselines import rules                                                   # noqa: E402
from exact_parent import find_parents                                         # noqa: E402
from exact_parent.api import log10_eta_years_km                               # noqa: E402
from exact_parent.clusters import summary, two_normals                        # noqa: E402

D, FLOOR_M = 1.6, 10.0
KM, DAYS = (25, 50, 100, 200, 400), (30, 100, 300, 1000, 3000)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for km in KM:
        rules.ALL[f"{km} km, matched"] = {"km": float(km)}
    for days in DAYS:
        rules.ALL[f"{days} days, matched"] = {"days": float(days)}
    for name, floors in common.EXTERNAL.items():
        floor = common.main_of(floors)
        events = common.load(name, floor)
        catalogue = np.rint(events.day * 86_400e6).astype(np.int64), events.latitude, events.longitude, events.magnitude
        threshold = two_normals(log10_eta_years_km(find_parents(*catalogue, d=D, w=1.0, r_min=0.0, threads=12).eta, D))["crossing"]
        exact = find_parents(*catalogue, d=D, w=1.0, r_min=FLOOR_M, threads=12)
        counts, strong, _, kind, _ = summary(exact.parent, log10_eta_years_km(exact.eta, D), events.magnitude, threshold)
        stored = lambda label: json.loads((results / "limits" / f"{name}-{floor}" / f"{label}.json").read_text(encoding="utf-8"))               # noqa: E731
        n, body = len(events.m), {}
        for label in [f"{km} km, matched" for km in KM] + [f"{days} days, matched" for days in DAYS if days < events.span]:
            parent, eta, _ = rules.apply(label, *catalogue, d=D, w=1.0, r_min=FLOOR_M, threads=12)
            _, other, _, other_kind, _ = summary(parent, log10_eta_years_km(eta, D), events.magnitude, threshold)
            keeps = np.where(strong, other & (parent == exact.parent), ~other)
            body[label] = {"nearest_neighbour": {"same_origin": float(keeps.mean()), "change_percent": float(100 * ((~other).sum() / (~strong).sum() - 1)),
                                                 "parents_changed": float(((parent != exact.parent) & (exact.parent >= 0)).sum() / (exact.parent >= 0).sum()),
                                                 "strong_links_changed": float((strong & (parent != exact.parent)).sum() / strong.sum()),
                                                 "types_changed": float((kind != other_kind).mean())},
                           "triggering_model": {key: stored(label)[key] for key in ("same_origin", "change_percent")}}
        rows[name] = {"smallest_magnitude": floor, "events": n, "threshold_log10": threshold, "share_without_a_strong_link": float((~strong).mean()),
                      "background_share": float(run.kept(name, floor, results)["share"].mean()), "exact": counts, "limits": body}
        run.say(name, n, round(threshold, 2), round(100 * rows[name]["share_without_a_strong_link"], 1), {label: [round(x, 2) for d in row.values() if d for x in (100 * d["same_origin"], d["change_percent"])]
                for label, row in body.items()})
    common.write_json(options.out / "both_definitions.json", {"catalogues": rows, "fractal_dimension": D, "floor_m": FLOOR_M, **common.stamp()})


if __name__ == "__main__":
    main()
