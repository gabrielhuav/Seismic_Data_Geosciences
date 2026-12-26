"""Added after the freeze (section 9 of the protocol): the gain of the laws that end on the events to which they were fitted, in observed and in synthetic catalogues.

    python fitted_gains.py [--results ../results]

The test with later events can reject an end that is true when the background is finer than the fits suppose and changes with time (control_local.py, control_patches.py). The events of the
fit give a second comparison: the two laws have the same number of constants, so the larger log-likelihood shows which one describes those events better. It is no independent witness: the
same backgrounds can deceive both comparisons. This program makes no fit. It puts together the gains that are already stored: of the observed catalogues with the background chosen (experiment E1) and with every other one (experiment E2), and of the synthetic catalogues whose
law and background are known, always fitted with the smoothing of the background that was chosen for the observed catalogue from which they were made."""
import argparse
import json
import pathlib
import sys

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402

LIMITS = ("300 days, matched", "1000 days, matched", "100 km, matched")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=pathlib.Path, default=PACKAGE / "results")
    folder, found = parser.parse_args().results, {}
    of = lambda body: {limit: [row["limits"][limit]["gain"] for row in body] for limit in LIMITS}                                # noqa: E731
    for name, floors in common.EXTERNAL.items():
        here = f"{name}-{common.main_of(floors)}"
        whole = read(folder / "limits" / here / "complete.json")["log_likelihood"]
        observed = {limit: read(folder / "limits" / here / f"{limit}.json")["log_likelihood"] - whole for limit in LIMITS}
        versions = {}
        for path in sorted((folder / "smoothings" / here).glob("*.json")):
            body = read(path)
            versions[path.stem] = {limit: body["limits"][limit]["log_likelihood"] - body["complete"]["log_likelihood"] for limit in LIMITS if limit in body["limits"]}
        worlds = read(folder / "added" / "chance.json")["catalogues"][name]["worlds"]
        kinds = {"law without end": worlds["law without end"], "law that ends at 300 days": worlds["law that ends at 300 days"]}
        for kind, part, stem in (("law that ends at 300 days, background that changes in time", "control_local", name), ("law that ends at 300 days, finer background", "control_patches", f"{name}, constant"),
                                 ("law that ends at 300 days, finer background that changes in time", "control_patches", f"{name}, changing")):
            bodies = [read(path) for path in sorted((folder / "added" / part).glob(f"{stem}, *.json"), key=lambda path: int(path.stem.split(", ")[-1]))]
            kinds[kind] = [body for body in bodies if "failed" not in body]
        for kind, bodies in kinds.items():
            assert all(row["limits"][limit]["sound"] for row in bodies for limit in LIMITS), (name, kind)
        found[name] = {"background chosen": common.chosen(name, folder), "observed": observed, "observed, other backgrounds": versions, "synthetic": {kind: of(bodies) for kind, bodies in kinds.items() if bodies}}
        gains = {"observed": [observed[LIMITS[0]]], "eight backgrounds": [row[LIMITS[0]] for key, row in versions.items() if key != "even"], **{kind: rows[LIMITS[0]] for kind, rows in found[name]["synthetic"].items()}}
        print(name, " | ".join(f"{kind}: {len(x)}, {min(x):+.0f} to {max(x):+.0f}" for kind, x in gains.items()))
    common.write_json(folder / "added" / "fitted_gains.json", {"catalogues": found, **common.stamp()})


if __name__ == "__main__":
    main()
