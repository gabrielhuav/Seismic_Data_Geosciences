"""Additional post-protocol checks for the time-weight frontier (30 December 2026).

Synthetic stress inputs only. Compare each implementation with its own exhaustive
definition. Tiny nonzero weights and distances can yield equal zero proximities.
Run with Python and Node from the repository root. Neither source is modified.
"""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
from exact_parent.api import find_parents  # noqa: E402

JS = """
const {findParents} = require(process.argv[1]);
const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));
let tied = 0;
for (const t of cases) {
  const run = method => findParents(t.events, {d: 1.6, w: 1, rMin: 0, leaf: t.leaf, cap: t.cap, method});
  const a = run('index'), b = run('definition');
  for (let i=0; i<a.parent.length; i++) {
    if (a.parent[i] !== b.parent[i] || !Object.is(a.eta[i],b.eta[i])) throw Error(t.kind+' at '+i);
    if (i>1 && a.eta[i]===0) tied++;
  }
}
if (!tied) throw Error('expected underflow cases');
console.log(cases.length, 'Node comparisons passed, zero scores after first two events:', tied);
"""


def cases():
    for seed in range(5):
        n = 97
        rng = np.random.default_rng([2026, 12, 30, 13, seed])
        x = rng.permutation(n)
        for kind in ("subnormal", "increasing"):
            events = {"time": list(range(n)), "latitude": np.zeros(n).tolist(),
                      "longitude": (x * (1e-8 if kind == "subnormal" else 0.013)).tolist(),
                      "magnitude": ([322.0] * n if kind == "subnormal" else np.linspace(8., 1., n).tolist())}
            for leaf in (1, 5, 16):
                for cap in (1, 2, 4):
                    yield {"kind": kind, "events": events, "leaf": leaf, "cap": cap}


def main():
    trials = list(cases())
    zeros = 0
    for one in trials:
        data = {k: np.array(x) for k, x in one["events"].items()}
        fit = lambda method: find_parents(**data, w=1., d=1.6, r_min=0., method=method,
                                          leaf=one["leaf"], cap=one["cap"])
        a, b = fit("index"), fit("definition")
        np.testing.assert_array_equal(a.parent, b.parent)
        np.testing.assert_array_equal(a.eta.view(np.uint64), b.eta.view(np.uint64))
        zeros += np.count_nonzero(a.eta[2:] == 0)
    if not zeros:
        raise AssertionError("expected underflow cases")
    print(len(trials), "Python comparisons passed, zero scores after first two events:", zeros)
    subprocess.run(["node", "-e", JS, str(ROOT / "js" / "exact-parent.js")],
                   input=json.dumps(trials), text=True, check=True, timeout=150)


if __name__ == "__main__":
    main()
