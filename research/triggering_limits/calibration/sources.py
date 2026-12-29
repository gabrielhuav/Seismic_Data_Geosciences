"""The ten models from which the catalogues were drawn, and the gains by smoothing chosen.   python sources.py --sources DIR --draws DIR --out FILE.json

Written after the draws, outside the seal, because two_laws.py keeps the models only in its work folder. It checks each model against the hash in its 20 result files."""
import argparse
import json
import pathlib
import sys

import numpy as np

import summary

for folder in ("python", "experiments"):
    sys.path.insert(0, str(summary.PACKAGE / folder))
import common                                                                   # noqa: E402
from model import NAMES                                                         # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("--sources", "--draws", "--out"):
        parser.add_argument(name, type=pathlib.Path, required=True)
    options, result = parser.parse_args(), {}
    for name in summary.NAMES:
        for law in summary.LAWS:
            with np.load(options.sources / f"{name}, {law}.npz") as kept:
                found = {key: kept[key] for key in kept.files}
            bodies = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(options.draws.glob(f"{name}, {law}, *.json"))]
            if {body["source_sha256"] for body in bodies} != {common.digest(found["law"], found["share"], found["years"])}:
                raise SystemExit(f"{name}, {law}: another source")
            groups = {}
            for body in bodies:
                one = groups.setdefault(body["chosen"], {"gain": [], "dispersion": [], "error_complete": [], "error_limited": []})
                gain = summary.series(body, summary.PRIMARY)["G"]
                one["gain"].append(float(gain.sum()))
                one["dispersion"].append(float(gain.std(ddof=1) * len(gain) ** 0.5))
                one["error_complete"].append(body["fits"]["chosen"]["complete"]["error_percent"])
                one["error_limited"].append(body["fits"]["chosen"][summary.PRIMARY]["error_percent"])
            result.setdefault(name, {})[law] = {
                "constants": dict(zip(NAMES, map(float, found["law"]))), "fitted_background_share": float(found["share"].mean()), "width_in_time_years": float(found["years"]),
                "log_likelihood_by_width": dict(zip(("2", "5", "10"), map(float, found["log_likelihoods"]))), "width_in_space": bodies[0]["width in space"],
                "smoothing": bodies[0]["right"], "true_share_of_the_draws": float(np.mean([body["true_background_share"] for body in bodies])),
                "by_smoothing_chosen": {key: {"catalogues": len(one["gain"]), **{k: {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else None} for k, v in one.items()}}
                                        for key, one in groups.items()}}
    options.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
