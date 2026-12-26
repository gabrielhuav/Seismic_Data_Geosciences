"""Added after the freeze: the events to which the program of Kasahara (2016) and this package give another parent, and what the ellipsoid and the depth change.

    python added/original_differences.py --work FOLDER --out results/added

It reads what original_program.py and original_unchanged.py left in FOLDER (the parents and proximities of the last run of each catalogue) and times nothing.
"""
import argparse
import pathlib

import numpy as np

import original_program as other
from common import EXTERNAL, environment, source_hashes, write_json
from exact_parent import find_parents


def read(path, events):
    table = np.loadtxt(path, usecols=(0, 1, 2))
    parent, value, at = np.full(events, -1), np.full(events, np.nan), table[:, 0].astype(int)
    parent[at], value[at] = table[:, 1].astype(int), table[:, 2]
    return parent, value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--work", type=pathlib.Path, required=True); parser.add_argument("--out", type=pathlib.Path, required=True)
    o = parser.parse_args()
    body = {"catalogues": {}}
    for name in EXTERNAL:
        c = other.load(name)
        ours = find_parents(*c, d=other.D, w=1.0, r_min=0.0, threads=6)
        mine, eta = np.asarray(ours.parent), np.asarray(ours.eta)
        parent, value = read(o.work / f"{name}.out", len(mine))
        plain = (parent >= 0) & (mine >= 0) & (eta > 0) & ~np.isneginf(value)
        rows = np.flatnonzero(plain & (parent != mine))
        same = [all(column[parent[i]] == column[mine[i]] for column in c) for i in rows]              # the parent is twice in the catalogue
        body["catalogues"][name] = {"compared": int(plain.sum()), "different": len(rows), "same_time_place_and_magnitude": int(sum(same)),
                                    "event_ours_theirs": [[int(i), int(mine[i]), int(parent[i])] for i in rows]}
        print(name, body["catalogues"][name], flush=True)
    c = other.of_the_author()
    ellipsoid, _ = read(o.work / "unchanged.out", len(c[0]))
    sphere, value = read(o.work / f"{other.OWN}-depth.out", len(c[0]))
    both = (ellipsoid >= 0) & (sphere >= 0)
    places, depths = (np.asarray(find_parents(*columns, d=other.D, w=1.0, r_min=0.0, threads=6).parent) for columns in (c[:4], c))
    linked = (places >= 0) & (depths >= 0)
    body["author_s_events"] = {
        "events": len(c[0]),
        "program_on_the_ellipsoid_and_on_the_sphere": {"compared": int(both.sum()), "different": int((ellipsoid != sphere)[both].sum()),
                                                       "different_with_zero_proximity": int((ellipsoid != sphere)[both & ~np.isfinite(value)].sum())},
        "this_package_with_and_without_depths": {"compared": int(linked.sum()), "different": int((places != depths)[linked].sum())}}
    print(body["author_s_events"])
    write_json(o.out / "original-differences.json", {**body, "environment": environment(), "sources": source_hashes()})


if __name__ == "__main__":
    main()
