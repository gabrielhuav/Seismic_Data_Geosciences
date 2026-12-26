# Exact search of nearest-neighbour parents

Finds, for every earthquake of a catalogue, the earlier event with the smallest magnitude-weighted space-time proximity
(Baiesi and Paczuski, 2004; Zaliapin and Ben-Zion, 2013), without leaving out any candidate. The result is the one of the
exhaustive search bit by bit; the index only avoids work.

```python
from exact_parent import find_parents
from exact_parent.api import log10_eta_years_km

result = find_parents(time_us, latitude, longitude, magnitude, d=1.6, w=1.0, r_min=10.0, threads=4)
result.parent                              # index of the parent, -1 without an earlier event
log10_eta_years_km(result.eta, d=1.6)      # proximity in the usual units
```

`time_us` holds integer microseconds in increasing order. Events without a magnitude must be removed or imputed by the
caller. `r_min` is the smallest distance in metres; with 0, an event at the epicentre of an earlier one gets `eta = 0`.

| Folder | Content |
|---|---|
| `python/exact_parent` | engine: arithmetic, index, exhaustive scan, public call, families and event types |
| `python/baselines` | other exact designs, and candidate rules and conventions of public programs |
| `js/exact-parent.js` | the index for browsers and Node, without dependencies |
| `tests` | identity with the definition on inputs made to break an incorrect bound; small cases worked out by hand; decisions |
| `data` | download, packaging and preparation of the catalogues, with their provenance |
| `experiments` | scripts of `PROTOCOL.md`; `results` holds their output |

`EXACTNESS.md` proves that the index gives the result of the exhaustive search. It assumes two properties of the compiled
program, which `experiments/object_code.py` and `experiments/library_errors.py` check on the computer where they run: do so
after changing the compiler, the processor or the mathematical library.

Requirements: Python 3.10, NumPy and Numba (tested with 1.24.3 and 0.57.1); psutil for the tests and the experiments; mpmath and
Matplotlib for some experiments; Node 22 for JavaScript. `experiments/card.py`, the exhaustive search on a graphics card, also needs
Windows, an NVIDIA card of 2018 or later (Turing or newer) and the compiler library that comes with PyTorch (tested with 2.0.1);
its test is skipped without them.

```
python -B -m unittest discover -s research/exact_parent_search/tests
node research/exact_parent_search/tests/test_engine.cjs
node research/exact_parent_search/tests/test_small_cases.cjs
```

`tests/faults.py` tests the tests: it puts the faults listed in `tests/faults.json` in a copy of the package, one at a time, and reports
those that the tests do not notice. The faults of `card.py` need the graphics card.

The experiments, in order, from this folder. `data/prepare_catalogs.py`, `experiments/tune.py`, `experiments/card.py development` and
`experiments/plans.py` come before the freeze. The plan `scaling` and `card.py run` use references of the plan `designs`.

```
python experiments/freeze.py --check
python tests/faults.py                   --out results/program
python experiments/object_code.py        --out results/program
python experiments/library_errors.py     --out results/program
python experiments/execute.py experiments/plans/<plan>.json --out results/runs/<plan>       designs, definition, ablation, scaling, adverse
python experiments/audit.py planned      --out results/audit
python experiments/published_counts.py   --out results/counts
python experiments/published_engines.py  --out results/published
python experiments/repeated.py grid      --out results/repeated
python experiments/repeated.py randomised --out results/repeated
python experiments/card.py run            --out results/card
python experiments/javascript.py export  --out <folder>
python experiments/javascript.py node    --inputs <folder> --out results/javascript
python experiments/javascript.py browser --inputs <folder> --out results/javascript --program <msedge.exe or chrome.exe>
python experiments/summarise.py          --runs results/runs --out results/summary
python experiments/decide.py             --summary results/summary --audit results/audit --out results/decisions
python experiments/figures.py            --summary results/summary --audit results/audit --out results/figures
```

`execute.py`, `repeated.py`, `card.py`, `javascript.py` and `audit.py planned` keep what is finished, so they can be interrupted and
started again. While a script that takes long runs, it asks Windows not to suspend the computer for lack of input; it cannot prevent a
suspension from the Start menu. Compiled functions go to `outputs/exact_parent_search/compiled`, one folder for each state of the code.

The parent is a statistical association between events, not a cause. The code is under the MIT licence of the repository.
Catalogues keep the terms of their providers.
