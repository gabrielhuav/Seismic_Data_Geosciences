# The later-event score under two laws and one difficult background

200 synthetic catalogues of 28 December 2026: five observed catalogues, two laws (one that ends at 300 days, one without an end), 20 draws each. `PLAN.md` has the design, and `../LATER_WORK.md` the dates, the result and the limits.

| File | Content |
|---|---|
| `PLAN.md`, `SEAL.json`, `seal.py` | plan, hashes and their check. A local seal, not a preregistration |
| `two_laws.py`, `scores.py`, `summary.py`, `test_two_laws.py` | programs under the seal |
| `bias.py` | errors of the background share with the smoothing chosen, which the sealed `summary.py` overwrites. After the draws |
| `dependence.py` | cost of the count and dependence between blocks in the observed and archived gains. Exploratory, outside the plan |
| `sources.py` | writes the ten models from which the catalogues were drawn and the gains by smoothing chosen. After the draws |
| `offsets.py`, `results/offsets.json` | offset common to the draws, correlation left between blocks and rise of the share. After the draws |
| `results/sources/`, `results/sources.json` | those models: constants, background probabilities, width in time |
| `results/draws/` | one file per catalogue: seed, hash of the catalogue, fits and the terms of each block |
| `results/summary.json`, `results/bias.json`, `results/dependence.json` | tables |
| `check_repeat.py` | read-only comparison with the distributed results, added after the draws |

## Recompute the summaries from the archived draws

Run the PowerShell commands from the repository root in a fresh clone. Use Python 3.10 with NumPy and SciPy as in [the study environment](../../requirements-article.txt). This checks the aggregation for Table 7 and Tables S70–S71 without a GPU. It reads the 200 archived records and writes both summaries to a separate folder.

```powershell
$cal = 'research/triggering_limits/calibration'
$out = 'outputs/calibration-archive'
python -B -X utf8 "$cal/seal.py" --check
python -B -X utf8 "$cal/summary.py" --draws "$cal/results/draws" --out "$out/summary.json"
python -B -X utf8 "$cal/bias.py" --draws "$cal/results/draws" --summary "$out/summary.json" --out "$out/bias.json"
python -B -X utf8 "$cal/check_repeat.py" "$out" --summaries-only
```

## Generate the 200 catalogues again and repeat the fits

Use the full study environment and a compatible NVIDIA card. The original draws took about four hours with two processes. The commands below run one process for the draws. Start with a new work folder. The seed and ten fitted source models determine the simulated catalogues and their true parents. Copy all ten models before drawing. Otherwise the program tries to refit missing ones, which requires the original complete-fit arrays that are absent from a fresh clone.

```powershell
$cal = 'research/triggering_limits/calibration'
$work = 'outputs/calibration-repeat'
if (Test-Path -LiteralPath $work) { throw 'Choose a new work folder.' }
python -I -B -X utf8 research/exact_parent_search/data/package_catalogs.py restore
python -I -B -X utf8 research/exact_parent_search/data/prepare_catalogs.py --summary outputs/exact_parent_search/CATALOGS.json
python -B -X utf8 research/triggering_limits/experiments/freeze.py --check
python -B -X utf8 "$cal/seal.py" --check
python -B -X utf8 "$cal/test_two_laws.py"
New-Item -ItemType Directory -Path "$work/sources" -ErrorAction Stop | Out-Null
Copy-Item -Path "$cal/results/sources/*.npz" -Destination "$work/sources" -ErrorAction Stop
if (@(Get-ChildItem "$work/sources/*.npz").Count -ne 10) { throw 'Expected ten source models.' }
python -B -X utf8 "$cal/two_laws.py" draw --work "$work" --out "$work/results"
python -B -X utf8 "$cal/summary.py" --draws "$work/results/draws" --out "$work/results/summary.json"
python -B -X utf8 "$cal/bias.py" --draws "$work/results/draws" --summary "$work/results/summary.json" --out "$work/results/bias.json"
python -B -X utf8 "$cal/check_repeat.py" "$work/results"
```

Stop if any command fails. To resume an interrupted run, keep the same source models and repeat the last four commands with the same variables. The draw program skips finished files and saves local parent arrays under `$work/parents`. Both analyses use the new draws. In both workflows `summary.py` reads the observed scores from `research/triggering_limits/results/added/score_sensitivity/blocks.csv`, and `bias.py` checks the shared bias fields against the summary just written. Without `--summary` it looks for `summary.json` beside the draws directory.

The last command compares all 200 draw records, including seeds, source and sample hashes, fits and block scores, and the two summaries, including counts per cell. It requires exact agreement of parsed values except for times and machine details. If values differ, inspect the reported files and fields before interpreting aggregate differences. The original `results/` folder remains unchanged.
