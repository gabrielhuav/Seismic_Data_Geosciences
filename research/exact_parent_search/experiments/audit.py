"""What candidate rules and conventions of public programs change, against the exact parents (questions Q4 and Q5 of the protocol).

    python audit.py planned --out <folder>                                       every run of the protocol
    python audit.py <catalogue> --out <folder> [--d 1.6] [--w 1.0] [--min-magnitude M] [--only <rule>]

Restrictions are compared with the exact parents under a floor of 10 m; conventions with the exact parents under the convention
"oldest". Everything is counted at up to three thresholds between strong and weak links: "mixture", fitted to the exact result
without a floor and used for both sides; "refitted", for the conventions, each side with the one fitted to its own result; and
"published", 1e-5, for southern California. With a floor, the events that share an epicentre would be a third population in the fit.
"""
import argparse
import pathlib
import time

import numpy as np

from common import COMPLETE, EXTERNAL, REGION, environment, keep_awake, label, load, source_hashes, take, write_json
from baselines import rules
from exact_parent import find_parents
from exact_parent.api import log10_eta_years_km
from exact_parent.clusters import AFTERSHOCK, FORESHOCK, SINGLE, TYPES, event_types, leaf_depth, summary, two_normals

FLOOR_M = 10.0
PUBLISHED = -5.0                         # log10 of eta0 in years km^1.6, southern California, b = 1 (Zaliapin and Ben-Zion, 2013)
LARGE, HALF = 10, 0.5                    # families whose leaf depth is compared, and the change that counts
MAINSHOCKS = ((4, 5), (5, 6), (6, 11))
PLANNED = ([(name, None, 1.6, None) for name in EXTERNAL] + [(name, COMPLETE[name], 1.6, None) for name in EXTERNAL]
           + [("comcat-global", None, 1.3, None), ("comcat-global", COMPLETE["comcat-global"], 1.3, None)]
           + [(name, 3.5, 1.6, ("horizon",)) for name in EXTERNAL if name != "comcat-global"])


def compare(base, other, catalogue, d, levels):
    """Counts of what differs between two sets of parents, given as (parent, eta). A level is a threshold, or one for each set."""
    mag = catalogue[3]
    linked = base[0] >= 0
    changed = linked & (other[0] != base[0])
    log_a, log_b = (log10_eta_years_km(eta, d) for _, eta in (base, other))
    body = {"linked_events": int(linked.sum()), "changed_parents": int(changed.sum()),
            "changed_eta": int((linked & (other[1] != base[1])).sum()), "left_without_parent": int((linked & (other[0] < 0)).sum()),
            "at_thresholds": {}}
    for name, level in levels.items():
        first, second = level if isinstance(level, tuple) else (level, level)
        a, strong_a, root_a, kind_a, main_a = summary(base[0], log_a, mag, first)
        b, strong_b, root_b, kind_b, main_b = summary(other[0], log_b, mag, second)
        clustered, retyped = kind_a != SINGLE, kind_a != kind_b
        large = np.flatnonzero(np.bincount(root_a, minlength=len(mag)) >= LARGE)                 # first events of the large families
        deeper = np.abs(leaf_depth(base[0], strong_a, root_a)[large] - leaf_depth(other[0], strong_b, root_b)[root_b[large]]) > HALF
        head_a, head_b = main_a == np.arange(len(mag)), main_b == np.arange(len(mag))            # one per family, singles included
        body["at_thresholds"][name] = {
            "exact": a, "rule": b,
            "strong_links_changed": int((strong_a & changed).sum()), "strong_links_lost": int((strong_a & ~strong_b).sum()),
            "strong_links_gained": int((strong_b & ~strong_a).sum()),
            "types_changed": int(retyped.sum()),
            "types_changed_in_one_family": int(max(np.bincount(root[retyped]).max(initial=0) for root in (root_a, root_b))),
            "clustered_events": int(clustered.sum()), "mainshock_changed": int((clustered & (main_a != main_b)).sum()),
            "families_broken": broken(root_a, root_b), "large_families": len(large), "leaf_depth_changed": int(deeper.sum()),
            "mainshocks_by_magnitude": [[int((h & k).sum()) for h in (head_a, head_b, head_a != head_b)]
                                        for k in ((mag >= lo - 1e-9) & (mag < hi - 1e-9) for lo, hi in MAINSHOCKS)],
            "type_table": np.bincount(kind_a * 4 + kind_b, minlength=16).reshape(4, 4).tolist()}
    return body, changed


def broken(root_a, root_b):
    """Families (two or more events) of the first partition whose events do not form exactly one family of the second."""
    n = len(root_a)
    size_a, size_b = np.bincount(root_a, minlength=n), np.bincount(root_b, minlength=n)
    same = root_b == root_b[root_a]                                # the event is with the first event of its family in b
    together = np.bincount(root_a, weights=~same, minlength=n) == 0
    family = np.flatnonzero(size_a > 1)
    return int((~(together[family] & (size_b[root_b[family]] == size_a[family]))).sum())


def equal_mainshocks(root, kind, magnitude):
    """What changes if the last, and not the first, of several events of the largest magnitude is the mainshock."""
    n = len(root)
    other, main = event_types(root, magnitude, last=True)
    first = event_types(root, magnitude)[1]
    family = np.flatnonzero(np.bincount(root, minlength=n) > 1)
    return {"families": len(family), "families_with_equal_largest": int((main[family] != first[family]).sum()),
            "types_changed": int((other != kind).sum()),
            "foreshocks": [int((k == FORESHOCK).sum()) for k in (kind, other)], "aftershocks": [int((k == AFTERSHOCK).sum()) for k in (kind, other)]}


def shape(catalogue, parent, chosen):
    """Lag and distance of the exact parent, for the events whose parent a rule changes."""
    i = np.flatnonzero(chosen)
    if not len(i):
        return None
    t, lat, lon, mag = catalogue[:4]
    j = parent[i]
    la, lb, half = np.radians(lat[i]), np.radians(lat[j]), np.radians(lon[i] - lon[j]) / 2
    a = np.sin((la - lb) / 2) ** 2 + np.cos(la) * np.cos(lb) * np.sin(half) ** 2
    km, days = 2 * 6367.3 * np.arcsin(np.minimum(1, np.sqrt(a))), (t[i] - t[j]) / 86_400e6
    levels = (0.05, 0.25, 0.5, 0.75, 0.95)
    return {"distance_km": np.quantile(km, levels).round(4).tolist(), "lag_days": np.quantile(days, levels).round(4).tolist(),
            "parent_magnitude": np.quantile(mag[j], levels).round(2).tolist(), "quantiles": levels}


def audit(name, cutoff, d, only, *, w=1.0, threads=12):
    catalogue = load(name)
    if cutoff is not None:
        catalogue = take(catalogue, catalogue[3] >= cutoff - 1e-9)
    metric = {"d": d, "w": w}
    body = {"catalogue": name, "label": label(name), "events": len(catalogue[0]), "min_magnitude": cutoff, "metric": metric, "types": TYPES,
            "large_family": LARGE, "groups": {}, "environment": environment(), "sources": source_hashes(),
            "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    unfloored = find_parents(*catalogue, r_min=0.0, threads=threads, **metric)
    mixture = body["mixture"] = two_normals(log10_eta_years_km(unfloored.eta, d))
    for group, table, floor in (("restrictions", rules.RESTRICTIONS, FLOOR_M), ("conventions", rules.CONVENTIONS, 0.0)):
        chosen = [rule for rule in table if not only or rule in only]
        if not chosen:
            continue
        exact = find_parents(*catalogue, r_min=floor, threads=threads, **metric) if floor else unfloored
        base, log_eta = (exact.parent, exact.eta), log10_eta_years_km(exact.eta, d)
        thresholds = {"mixture": mixture["crossing"]} if mixture["crossing"] is not None else {}
        if REGION.get(name) == "southern California" and (d, w) == (1.6, 1.0):
            thresholds["published"] = PUBLISHED
        section = {"floor_m": floor, "zero_eta": int((exact.eta == 0).sum()), "exact": {}, "equal_mainshocks": {}, "rules": {}}
        for threshold, value in thresholds.items():
            counts, _, root, kind, _ = summary(exact.parent, log_eta, catalogue[3], value)
            section["exact"][threshold], section["equal_mainshocks"][threshold] = counts, equal_mainshocks(root, kind, catalogue[3])
        for rule in chosen:
            parent, eta, info = rules.apply(rule, *catalogue, r_min=floor, threads=threads, **metric)
            own = two_normals(log10_eta_years_km(eta, d)) if group == "conventions" else {"crossing": None}
            refitted = {"refitted": (mixture["crossing"], own["crossing"])} if None not in (mixture["crossing"], own["crossing"]) else {}
            result, changed = compare(base, (parent, eta), catalogue, d, {**thresholds, **refitted})
            strong = changed & (log_eta < (mixture["crossing"] if mixture["crossing"] is not None else -np.inf))
            result.update(source=table[rule]["source"], definition=table[rule].get("definition", False), own_mixture=own,
                          pairs=info["pairs"], seconds=round(info["total_s"], 3), changed_links=shape(catalogue, base[0], changed),
                          changed_strong_links=shape(catalogue, base[0], strong))
            section["rules"][rule] = result
            print(f"{name}{'' if cutoff is None else f' m >= {cutoff:g}'} d = {d:g} {rule}: "
                  f"{result['changed_parents']} of {result['linked_events']} parents", flush=True)
        body["groups"][group] = section
    return body


def file_name(name, cutoff, d, w=1.0):
    return f"audit-{name}{'' if cutoff is None else f'-m{cutoff:g}'}-d{d:g}-w{w:g}.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("catalogue")
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--d", type=float, default=1.6)
    parser.add_argument("--w", type=float, default=1.0)
    parser.add_argument("--min-magnitude", type=float)
    parser.add_argument("--threads", type=int, default=12)
    parser.add_argument("--only", action="append")
    o = parser.parse_args()
    keep_awake()
    for name, cutoff, d, only in PLANNED if o.catalogue == "planned" else [(o.catalogue, o.min_magnitude, o.d, o.only)]:
        path = o.out / file_name(name, cutoff, d, o.w)
        if o.catalogue == "planned" and path.exists():
            continue
        write_json(path, audit(name, cutoff, d, only, w=o.w, threads=o.threads))


if __name__ == "__main__":
    main()
