"""Added after the freeze: our version of the strips of Kasahara (2016) without a floor of the distance, beside the index.

    python added/strips_without_floor.py --out results/added [--runs 3]

The article timed the program of Kasahara without a floor (original_program.py) and our version of his strips with the floor of 10 m of the study, so that the ratio of
the two mixed two settings, as a reviewer pointed out. Here our version runs with one thread and without a floor, as his program did: total time of the search in this
process, three runs that alternate with those of the index, repeated when other programs disturb them, as in original_program.py."""
import argparse
import json
import pathlib
import statistics
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "experiments"))
from common import EXTERNAL, Watch, disturbed, environment, keep_awake, load, source_hashes, wait_until_idle, write_json   # noqa: E402
from baselines import run as other   # noqa: E402
from exact_parent import find_parents   # noqa: E402

SETTINGS = {"d": 1.6, "w": 1.0, "r_min": 0.0, "threads": 1}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--idle", type=float, default=5.0)
    options = parser.parse_args()
    keep_awake()
    ways, rows = {"strips": lambda c: other.find_parents("strips", *c, **SETTINGS), "index": lambda c: find_parents(*c, **SETTINGS)}, {}
    small = tuple(x[:3000] for x in load("scsn-hs2011"))
    for way in ways.values():
        way(small)                                                              # compiles
    for name in EXTERNAL:
        c, runs, parents = load(name), {way: [] for way in ways}, {}
        for _ in range(options.runs):
            for way, search in ways.items():
                for attempt in range(3):
                    before, watch, start = wait_until_idle(options.idle, 14400)[0], Watch(), time.perf_counter()
                    got = search(c)
                    seconds, seen = time.perf_counter() - start, watch.read()
                    if not disturbed(seen):
                        break
                runs[way].append({"s": seconds, "disturbed": bool(disturbed(seen)), "load_before": before, "others_percent": seen["others_percent"]})
                parents[way] = got
        same = bool(np.array_equal(parents["strips"].parent, parents["index"].parent) and parents["strips"].eta.tobytes() == parents["index"].eta.tobytes())
        original = json.loads((options.out / f"original-{name}.json").read_text(encoding="utf-8"))["median_s"]["original"]
        median = {way: statistics.median(run["s"] for run in runs[way]) for way in ways}
        rows[name] = {"events": len(c[0]), "runs": runs, "median_s": median, "same_parents_and_bits": same, "original_program_s": original,
                      "original_over_strips": original / median["strips"], "strips_over_index": median["strips"] / median["index"]}
        print(time.strftime("%H:%M:%S"), name, {k: round(v, 3) for k, v in median.items()}, "original / strips", round(rows[name]["original_over_strips"], 1), "strips / index",
              round(rows[name]["strips_over_index"], 2), "same", same, "disturbed", [run["disturbed"] for way in ways for run in runs[way]], flush=True)
    write_json(options.out / "strips-without-floor.json", {"settings": SETTINGS, "catalogues": rows, "environment": environment(), "sources": source_hashes()})


if __name__ == "__main__":
    main()
