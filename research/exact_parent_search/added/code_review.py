"""Added after the freeze (section 10 of the protocol): what the remarks of a review of the code change in the real catalogues.

    python code_review.py --out ../results/added

Another language model read the programs and built invented catalogues in which they do not do exactly what their description says. For every planned run of the
audit this program does the same work as described and compares every count (parents, links, families, types) with the stored one:

threshold   the fit of the two populations adds the square of a bin (2^-10) to every variance; here it is only the least variance;
20 km       a distance of exactly 20 km is admitted ("up to 20 km"); the program leaves it out;
travel time a distance of exactly 6 km/s times the lag is left out ("below"); the program admits it;
horizon     the lag is compared with the duration in whole microseconds; the program adds the duration to the time of the event in double precision.

It also checks that the 16 files of the audit hold every rule, and looks for coordinates whose rounding could separate equal places (poles, longitudes beyond 180
degrees)."""
import argparse
import inspect
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "python")]
from common import EXTERNAL, environment, load, source_hashes, take, write_json                                                          # noqa: E402
import audit                                                                  # noqa: E402
from baselines import rules                                                   # noqa: E402
from exact_parent import clusters, find_parents, scan                         # noqa: E402
from exact_parent.api import log10_eta_years_km, prepare, scan_search, self_queries                                                       # noqa: E402
from exact_parent.arithmetic import RADIUS_M                                  # noqa: E402

TICK = 1e-6


def two_normals(values):
    """clusters.two_normals with a least variance instead of an added one."""
    usual = clusters._fit
    source = inspect.getsource(usual)
    old = "sigma = np.sqrt((share * (x[:, None] - mean) ** 2).sum(axis=0) / mass + BIN ** 2)"
    assert source.count(old) == 1
    space = dict(vars(clusters))
    exec(source.replace(old, "sigma = np.sqrt(np.maximum((share * (x[:, None] - mean) ** 2).sum(axis=0) / mass, BIN ** 2))"), space)   # our own source, with one change
    clusters._fit = space["_fit"]
    try:
        return clusters.two_normals(values)
    finally:
        clusters._fit = usual


def as_described(name, catalogue, d, w):
    """Parents and proximities under a rule with its border where the description puts it."""
    events, _ = prepare(*catalogue[:4], w)
    q, n = self_queries(events), len(events.t)
    eta, parent, counts = np.full(n, np.inf), np.full(n, -1, np.int64), np.zeros(2, np.int64)
    if name == "horizon":
        c0, c1 = rules.RESTRICTIONS[name]["horizon"]
        duration = np.floor(c0 / TICK * 10.0 ** (c1 * np.asarray(catalogue[3], np.float64)))
        whole = events.t.astype(np.int64)
        expiry = np.where(duration < 2.0 ** 52, whole + np.minimum(duration, 2.0 ** 52).astype(np.int64), 2 ** 52).astype(np.float64)
        x, y, z = (np.ascontiguousarray(events.xyz[:, k]) for k in range(3))
        scan.scan_expiring(events.t, x, y, z, events.f, expiry, q.earlier, float(d), audit.FLOOR_M, True, eta, parent, counts)
        return parent, eta * TICK
    limits = scan.no_rule(n)
    if name == "20 km":
        limits = limits._replace(c2_max=float((2 * np.sin(20_000 / RADIUS_M / 2)) ** 2))
    else:                                                                       # the least speed below which the same pairs stay, except those at the border
        limits = limits._replace(speed=rules.RESTRICTIONS[name]["km_per_s"] * 1000.0 * TICK * (1 - 4e-16))
    scan_search(events, q, float(d), audit.FLOOR_M, True, 12, None, eta, parent, limits)
    return parent, eta * TICK


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    rows, files, places = {}, {}, {}
    for name in EXTERNAL:
        latitude, longitude = load(name)[1:3]
        places[name] = {"at_a_pole": int((np.abs(latitude) == 90).sum()), "longitude_beyond_180": int((np.abs(longitude) > 180).sum()),
                        "longitude_exactly_-180_or_180": int((np.abs(longitude) == 180).sum())}
    for name, cutoff, d, only in audit.PLANNED:
        body = json.loads((PACKAGE / "results" / "audit" / f"{audit.file_name(name, cutoff, d)}").read_text(encoding="utf-8"))
        held = {group: list(section["rules"]) for group, section in body["groups"].items()}
        wanted = {"restrictions": [r for r in rules.RESTRICTIONS if not only or r in only], "conventions": [r for r in rules.CONVENTIONS if not only or r in only]}
        key = f"{name}, {'all events' if cutoff is None else f'M >= {cutoff:g}'}, d = {d:g}"
        files[key] = all(held.get(group, []) == names for group, names in wanted.items())
        catalogue = load(name)
        if cutoff is not None:
            catalogue = take(catalogue, catalogue[3] >= cutoff - 1e-9)
        unfloored = find_parents(*catalogue, r_min=0.0, threads=12, d=d, w=1.0)
        log_eta = log10_eta_years_km(unfloored.eta, d)
        new, old = two_normals(log_eta)["crossing"], body["mixture"]["crossing"]
        row = {"events": len(log_eta), "threshold": old, "threshold_with_a_least_variance": new,
               "links_between_the_two_thresholds": int(((log_eta < max(old, new)) != (log_eta < min(old, new))).sum()), "same_counts": {}}
        exact = find_parents(*catalogue, r_min=audit.FLOOR_M, threads=12, d=d, w=1.0)
        for rule in ("20 km", "travel time", "horizon"):
            if only and rule not in only:
                continue
            again = audit.compare((exact.parent, exact.eta), as_described(rule, catalogue, d, 1.0), catalogue, d, {"mixture": old})[0]
            stored = body["groups"]["restrictions"]["rules"][rule]
            row["same_counts"][rule] = all(again[key] == stored[key] for key in ("changed_parents", "changed_eta", "left_without_parent")) \
                and json.loads(json.dumps(again["at_thresholds"]["mixture"])) == stored["at_thresholds"]["mixture"]
        rows[key] = row
        print(key, "complete file" if files[key] else "INCOMPLETE FILE", f"threshold {old:.7f} {new:.7f}", row["links_between_the_two_thresholds"], row["same_counts"], flush=True)
    write_json(options.out / "code_review.json", {"audits": rows, "audit_files_with_every_rule": files, "coordinates": places, "environment": environment(), "sources": source_hashes()})


if __name__ == "__main__":
    main()
