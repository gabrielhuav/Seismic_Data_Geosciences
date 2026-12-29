"""What both implementations accept, against what the proposition assumes (added on 28 December 2026, every result known).

    python domain_checks.py [--out FILE]

For small catalogues made to have ties, equal times and shared epicentres, the index is compared with the plain double loop of the same implementation,
parent by parent and bit by bit, in Python (Numba) and in JavaScript (Node). The cases go on purpose beyond the hypotheses of the proposition: times that are
not integers, floors whose power is subnormal, zero or infinite, and trees that are one leaf. Agreement in these cases is an observation, not a proof;
the sealed programs are not changed. The script also says which hypotheses the programs check themselves."""
import argparse
import json
import pathlib
import platform
import subprocess
import sys
import tempfile
import time

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "python"))
from exact_parent.api import find_parents                                      # noqa: E402

D = 1.6
TINY = 2.0 ** (-1022 / D)                                                       # its power is the least normal number, about 2^-1022
FLOORS = {"zero": 0.0, "below the range, power zero": 1e-300, "below the range, power subnormal": TINY * 0.01, "least of the range": TINY * 1.0001, "0.1 m": 0.1, "10 m": 10.0,
          "farther than the antipode": 3e7, "near the largest of the range": 2.0 ** (1023 / D) * 1e-6, "above the range, power infinite": 1e300}
SCRIPT = """
const {findParents} = require(process.argv[2]);
const cases = JSON.parse(require('fs').readFileSync(process.argv[3], 'utf8')), out = [];
for (const one of cases) {
  const run = method => findParents(one.catalogue, {d: one.d, w: one.w, rMin: one.floor, leaf: one.leaf, cap: one.cap, method});
  const a = run('index'), b = run('definition');
  let parents = 0, bits = 0;
  for (let i = 0; i < a.parent.length; i++) { if (a.parent[i] !== b.parent[i]) parents++; if (!Object.is(a.eta[i], b.eta[i])) bits++; }
  out.push([a.parent.length, parents, bits]);
}
const accepts = f => { try { f(); return true; } catch (e) { return false; } }, two = {time: [0, 1], latitude: [0, 1], longitude: [0, 1], magnitude: [1, 1]};
const close = {time: [-1, 0, 1e-17], latitude: [0, 10, 10], longitude: [0, 10, 10], magnitude: [1, 1, 1]};
const inverted = {time: [-1e10, 1.0000001, 1.0], latitude: [0, 1, 2], longitude: [0, 1, 2], magnitude: [1, 1, 1]};
const rounding = Object.fromEntries(['index', 'definition'].map(method => [method, Array.from(findParents(close, {method}).parent)]));
console.log(JSON.stringify({rounding, version: process.version, v8: process.versions.v8, cases: out, accepts: {
  'times that are not integers': accepts(() => findParents({...two, time: [0, 0.5]})), 'a span of 2^53 ticks or more': accepts(() => findParents({...two, time: [0, 2 ** 54]})),
  'a floor whose power is zero': accepts(() => findParents(two, {rMin: 1e-300})), 'a floor whose power is infinite': accepts(() => findParents(two, {rMin: 1e300})),
  'd above 3': accepts(() => findParents(two, {d: 3.1})), 'a negative floor': accepts(() => findParents(two, {rMin: -1})), 'events out of order': accepts(() => findParents({...two, time: [1, 0]})), 'an inversion lost by rounding': accepts(() => findParents(inverted))}}));
"""


def catalogue(seed, n, times):
    """Few epicentres, many equal times and few magnitudes, so that equal proximities are frequent."""
    rng = np.random.default_rng([2026, 12, 28, 5, seed])
    t = np.sort(rng.integers(0, max(3, n // 3), n)) * 1_000_003
    t = t.astype(np.int64) if times == "integers" else t / 7.0 + 0.1            # quotients that binary64 rounds
    places = max(2, n // 6)
    where = rng.integers(0, places, n)
    lat, lon = np.round(rng.uniform(-90, 90, places), 1), np.round(rng.uniform(-180, 180, places), 1)
    lat[0], lon[1] = 90.0, 180.0
    return {"time": t, "latitude": lat[where], "longitude": lon[where], "magnitude": rng.integers(2, 5, n).astype(float)}


def cases():
    for times in ("integers", "not integers"):
        for name, floor in FLOORS.items():
            for seed in range(12):
                for n, leaf, cap in ((40, 128, 4), (300, 128, 4), (300, 1, 1)):  # the first tree is a single leaf, read without a bound of its own
                    yield {"times": times, "floor_name": name, "floor": floor, "d": D, "w": (0.0, 1.0)[seed % 2], "leaf": leaf, "cap": cap, "catalogue": catalogue(seed, n, times)}


def accepts(**change):
    given = {"time": np.array([0, 1]), "latitude": [0.0, 1.0], "longitude": [0.0, 1.0], "magnitude": [1.0, 1.0], **change}
    try:
        with np.errstate(all="ignore"):
            find_parents(**given)
    except ValueError:
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, default=PACKAGE / "results" / "added" / "domain_checks.json")
    out = parser.parse_args().out
    every, table = list(cases()), {}
    for one in every:
        a, b = (find_parents(**one["catalogue"], d=one["d"], w=one["w"], r_min=one["floor"], leaf=one["leaf"], cap=one["cap"], method=method) for method in ("index", "definition"))
        one["python"] = [len(a.parent), int((a.parent != b.parent).sum()), int((a.eta.view(np.int64) != b.eta.view(np.int64)).sum())]
    with tempfile.TemporaryDirectory() as folder:
        script, data = pathlib.Path(folder) / "domain.cjs", pathlib.Path(folder) / "cases.json"
        script.write_text(SCRIPT, encoding="utf-8")
        data.write_text(json.dumps([{**{k: one[k] for k in ("d", "w", "floor", "leaf", "cap")}, "catalogue": {k: v.tolist() for k, v in one["catalogue"].items()}} for one in every]), encoding="utf-8")
        node = json.loads(subprocess.run(["node", str(script), str(PACKAGE / "js" / "exact-parent.js"), str(data)], capture_output=True, text=True, check=True, timeout=300).stdout)
    for one, script_ in zip(every, node["cases"], strict=True):
        row = table.setdefault(f"times: {one['times']}; floor: {one['floor_name']}", {"floor_m": one["floor"], "comparisons": 0, "python": [0, 0, 0], "javascript": [0, 0, 0]})
        row["comparisons"] += 1
        for key, values in (("python", one["python"]), ("javascript", script_)):
            row[key] = [x + y for x, y in zip(row[key], values)]
    different = {tuple(np.asarray(v).tobytes() for v in one["catalogue"].values()): len(one["catalogue"]["time"]) for one in every}
    without = sum(int((find_parents(**one["catalogue"], d=one["d"], w=one["w"], r_min=one["floor"], method="definition").parent >= 0).sum()) for one in every if one["floor"] == 1e300)
    checks = {"python": {"times that are not integers": accepts(time=np.array([0, 0.5])), "a span of 2^53 ticks or more": accepts(time=np.array([0, 2 ** 54])), "the same span, times in floating point": accepts(time=np.array([0.0, 2.0 ** 54])),
                         "a floor whose power is zero": accepts(r_min=1e-300),
                         "a floor whose power is infinite": accepts(r_min=1e300), "d above 3": accepts(d=3.1), "a negative floor": accepts(r_min=-1.0), "events out of order": accepts(time=np.array([1, 0])),
                         "an inversion lost by rounding": accepts(time=np.array([-1e10, 1.0000001, 1.0]), latitude=[0.0, 1.0, 2.0], longitude=[0.0, 1.0, 2.0], magnitude=[1.0, 1.0, 1.0])}, "javascript": node["accepts"]}
    close = {"time": [-1.0, 0.0, 1e-17], "latitude": [0.0, 10.0, 10.0], "longitude": [0.0, 10.0, 10.0], "magnitude": [1.0, 1.0, 1.0]}
    rounding = {"times": close["time"], "python": {method: find_parents(**{k: np.array(v) for k, v in close.items()}, method=method).parent.tolist() for method in ("index", "definition")}, "javascript": node["rounding"]}
    body = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "environment": {"python": platform.python_version(), "machine": platform.machine(), "system": platform.system(), "node": node["version"], "v8": node["v8"]},
            "columns": ["events", "other parents", "other bits of eta"], "exponent_of_the_distance": D, "distinct_catalogues": len(different), "events_of_the_distinct_catalogues": sum(different.values()), "parents_with_an_infinite_power": without, "cases": table, "accepted_without_an_error": checks, "times_that_javascript_makes_equal": rounding}
    out.write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8", newline="\n")
    for key, row in table.items():
        print(key, row["comparisons"], row["python"], row["javascript"])
    print(checks)
    print(rounding)


if __name__ == "__main__":
    main()
