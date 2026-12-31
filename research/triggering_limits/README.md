# What a limit on distance or time does to the parents of earthquakes in a triggering model

A space-time triggering (ETAS) model gives every earthquake a probability of being a background event and a probability of being a direct
aftershock of each earlier one. Many studies and some programs look for the parent only within a distance or a time. This folder measures what such a
limit changes, against a fit that leaves no pair of events out. `PROTOCOL.md` says what is compared, with which data and which rules, and what was
known before the evaluation; it was frozen (`FREEZE.json`) before any model was fitted to the external catalogues.

| Folder | Content |
|---|---|
| `python/card.py` | sums over all the pairs of a catalogue on an NVIDIA graphics card |
| `python/model.py` | the law, its integrals, the fit, limits, synthetic catalogues |
| `experiments/common.py` | catalogues, backgrounds, limits, seal |
| `experiments/run.py` | the experiments; what is finished is kept, so a run can be stopped and started again |
| `experiments/decide.py` | applies the rules of the protocol to the results |
| `experiments/freeze.py` | seals the protocol, the programs, the tests and the catalogues; `--check` compares them |
| `tests/` | 32 tests; they need the card and take about three minutes in all |
| `added/` | analyses added after the freeze, each one explained in section 9 of the protocol; their results are in `results/added` |
| `calibration/` | two laws and narrow sources that change in time, planned and drawn on 28 December 2026; see its README |
| `results/` | one small JSON file for every fit, with date, versions and hashes; `decisions.json`; `timing.json`, the times on an idle computer, by `../../paper/esi/build/time_fits.py`; the rehearsal is in `results/development` |

## Use

The fitting programs and `added/judge_limit.py` require Windows, Python 3.10 or later with NumPy, SciPy and Numba, an NVIDIA GPU and a CUDA build of PyTorch. There is no CPU fallback for fitting.
`python/card.py` calls `os.add_dll_directory` and loads `nvcuda.dll` from the NVIDIA driver and `nvrtc64_*_0.dll` from PyTorch. Other operating systems would require changes to this loader. CPU checks of archived results do not refit the models.
The versions of the study are in `../requirements-article.txt`. The catalogues are prepared by `../exact_parent_search/data/prepare_catalogs.py`;
`../exact_parent_search/REPEAT.md` gives the two commands for a new copy of the repository.

```
python -m unittest discover -s tests
python experiments/freeze.py --check
python experiments/run.py all --out ../../outputs/repeat
python experiments/decide.py ../../outputs/repeat
```

`run.py all` takes a few hours on an RTX 2060 SUPER. Use a new folder: `results` holds the published files, which the program would keep, and the arrays of the complete
fits (the probabilities of every event) are not in the repository, because of their size. The development catalogues do not need the seal:
`python experiments/run.py all --development --out ../../outputs/repeat_development`.

The programs of `added/` are run with `--out results/added`, for example `python added/control.py --out results/added`; the first lines of each one say what it does. Those that
draw many synthetic catalogues (`chance.py`, `control.py`, `control_known.py`, `control_more.py`, `control_local.py`, `control_patches.py`, `two_scales.py`, `updated_background.py`, `old_parents.py`, `old_checks.py`, `before_after.py`,
`strict_count.py`) keep a file for each one, so they can be stopped and started again; most of them take one to three hours. Four of them were run shorter than they propose: `control_local.py --draws 5`,
`control_patches.py --draws 3`, `updated_background.py --draws 3` and `two_scales.py --part observed`; `strict_count.py` was run with `--shuffles 500`. `control_patches.py` needs the results of `control_local.py`; `two_scales.py`, `updated_background.py`, `before_after.py` and `strict_count.py` need those of both; and
`old_checks.py`, `geonet_north.py` and `split_count.py` need those of `old_parents.py`. `fitted_gains.py` comes after them: it makes no fit and puts together what they stored. The article uses the count of `strict_count.py`; that of
`before_after.py` is the first one, which overstated the result, and is kept to show the difference. `old_parents.py` changes the kernel of the card to fit two wider laws, so do not import it in a program that needs the parent of every event.

## Judge a limit on your own catalogue

`added/judge_limit.py` applies the six steps to a catalogue and a limit. These two examples run from `research/triggering_limits`.

```
python added/judge_limit.py catalogue.csv --days 300 --magnitude 2.5 --out report.json
python added/judge_limit.py catalogue.csv --km 100 --magnitude 2.5 --deepest 70
```

The CSV header must identify time (ISO 8601, UTC), latitude, longitude, magnitude and, for `--deepest`, depth in km.
The program also accepts the name of a prepared catalogue. Set `--magnitude` to a threshold of completeness.
Specify `--magnitude` to reproduce a fit. The optional default is only a guide. Both conventions use the lowest
modal bin centre plus 0.2, rounding to the nearest integer with ties to even. The catalogue-wide indicator
in `prepare_catalogs.py` and the period indicators in `catalogue_coverage.py` use `np.rint(m / 0.1)`.
The optional default of `judge_limit.py` uses `np.rint(10 * m)`, which may differ at bin boundaries in binary64.
The two HS2011 subgroup modes in `regional_events.py` also use multiplication. For the same finite catalogue
magnitudes before depth cuts, the descriptive and default thresholds are 1.6 and 1.2 in GC2025, 0.2 and 0.0
in QTM, and identical for the other three evaluation catalogues. Check the five pairs after catalogue preparation
with `python -I -B research/triggering_limits/added/check_magnitude_bins.py`. The study fits used explicit thresholds.

At least 1000 input events must remain after
selection and removal of repeated epicentres. A time limit must be shorter than 70 % of the catalogue duration.
The separate grid in `added/ends.py` and `added/later_ends.py` also examines lags up to, but excluding, 95 %.
Lags at or above 70 % can affect evaluation without limiting any pair in the early fit.
Use `--days` alone or combine it with one distance rule, `--km` or `--lengths`. Both distance rules also work alone.
The latter multiplies the earlier event's rupture length in km, 10^(0.59 M − 2.44). Only `--lengths 2.5` has a 1 km minimum.

1. Fit eight smoothings on the first 50 % of the time and select the valid one with the highest log-likelihood over the next 20 %.
2. Fit the complete model over the full time span.
3. Refit with the limit, once with the integral ending at the limit (matched) and once with the whole integral.
4. Compare background shares and most probable origins. Repeat steps 2 and 3 with the seven other smoothings.
5. With the chosen smoothing, fit the complete and matched models on the first 70 % of the time and score the last 30 %.
   The gain is matched minus complete. It is below the band under −2 dispersions, above it over +2 and within it otherwise.
   The band is descriptive and has no calibrated error rate. The report also gives what each law loses by the number of events that it expects.
   Each dispersion is the sample standard deviation of 20 consecutive block sums times √20. The separate retrospective
   score S subtracts the log ratio of the two total expected counts from each event's log rate ratio before summing by block.
6. Draw catalogues from the complete and matched full-period fits at the chosen smoothing, each with its own fitted
   background, constant in time. Every simulated parent gets a radius based on its own magnitude when using `--lengths`.
   Repeat steps 1 to 5, including the background selection and all eight smoothings, and compare the fitted shares and
   origins with the known ones. `--draws` defaults to three per law. Zero omits step 6.

The JSON report retains the fit diagnostics. Fits that fail to converge or reach a parameter boundary are invalid.
Only valid comparisons enter the sensitivity ranges. A score requires valid complete and matched fits for both the
full period and the first 70 % with the selected smoothing. The generators also require valid full-period source fits.
For each law, `synthetic_summary` reports requested draws, failed draws, exclusions, valid comparisons and counts of positions.
Use the valid count as the denominator. The report separates positions for G, S and F. For F the program also
subtracts the difference between the two rescaled block expectations and stores both original block integrals.
The new example includes all three scores for both simulations. The historical control files report G and S only.

### Reproduce the post-protocol checks

From the repository root with the prepared catalogues, run

```
python -B -X utf8 research/triggering_limits/added/count_geometry.py --check
python -B -X utf8 research/triggering_limits/added/test_score_sensitivity.py
python -B -X utf8 research/triggering_limits/added/regional_events.py --check-counterparts
python -B -X utf8 research/triggering_limits/added/regional_events.py --out outputs/repeat/regional_events.json
python -B -X utf8 research/triggering_limits/added/score_sensitivity.py
```

The CPU check counts HS2011 events with at least one GC2025 counterpart within 2 s and 10 km. Both catalogues
are restricted to M ≥ 2.5 before matching, with repeated epicentres retained at their original coordinates.
The overall, local and regional counts come from the same matches. The full regional sensitivity run with
`--out` requires an NVIDIA card. To recalculate just the match counts in a separate copy of the regional
result, pass `--update-counterparts --out PATH_TO_COPY`. This preserves the archived fits.

The score comparison writes to `outputs/triggering_limits/added/score_sensitivity/`. Compare the four files
with `results/added/score_sensitivity/` in this package. The reference files supply the added comparisons of
Online Resource 5. The original protocol uses G, with the difference of expected counts in every block.
S and F are retrospective diagnostics with the same total and different allocations to blocks.
Only the main grid of the observed catalogues has enough archived information to reconstruct all three series.
The control check compares totals. See the module docstring for the equations.

### Catalogue coverage and the GeoNet sensitivity analysis

For the added analyses of 29 December 2026, run from the repository root after preparing the catalogues.

```powershell
python -I -B -X utf8 research/triggering_limits/added/catalogue_coverage.py --check
python -I -B -X utf8 research/triggering_limits/added/score_diagnostics.py --check
python -B -X utf8 research/triggering_limits/added/test_geonet_sensitivity.py
python -B -X utf8 research/triggering_limits/added/geonet_sensitivity.py --out outputs/repeat/geonet_sensitivity.json
```

`catalogue_coverage.py --check` checks counts and descriptive completeness estimates against the original and prepared catalogues.
`score_diagnostics.py --check` recomputes descriptive comparisons from archived scores and fits.
`test_geonet_sensitivity.py` tests the archived GeoNet results, including the block scores. These three checks run on the CPU.
Only `geonet_sensitivity.py` requires the NVIDIA environment above for the fits. It first checks the main fit and its scores
and then fits each exploratory selection separately. The raw observations come from
the GeoNet windows in `research-data/catalogs/geonet-nz`. See the [provider's notes on event types and location quality](https://www.geonet.org.nz/data/faqs).
The descriptive comparisons from the stored fits are in `results/added/score_diagnostics.json`. Run `added/score_diagnostics.py` without options to print them.
The files for the catalogue checks in the text and Online Resource 5 are `results/added/catalogue_coverage.json` and `results/added/geonet_sensitivity.json`.
Use a different output path for a new run. Times and environment metadata will vary.

In the original `results/later/*.json` files, every `gain` under `other_backgrounds` is relative to the complete law
with the selected smoothing. For a comparison at a fixed alternative smoothing, subtract the gain of the complete
law at that same alternative smoothing. The scores in Table S76 use the smoothing chosen separately for each selection.

### Geographical checks of 30 December 2026

From the repository root first follow the restore and preparation steps in
[the catalogue instructions](../exact_parent_search/REPEAT.md), including the Mexican development sample.
An absent prepared array means that the catalogue steps must be completed first.

```text
python -I -B -X utf8 research/triggering_limits/added/catalogue_regimes.py --check
python -B -X utf8 research/triggering_limits/added/test_zone_sensitivity.py
python -B -X utf8 research/triggering_limits/added/zone_sensitivity.py --check
```

The first command recomputes annual counts, depths and catalogue overlap. The other two test and check the archived
geographical scores on the CPU. The quick check uses stored event log ratios and background shares. It checks
vector digests and fit consistency, repeats the selections and integrals and recomputes the scores for both partitions.
The following commands include the stronger fixed-parameter check.

```text
python -B -X utf8 research/triggering_limits/added/test_rate_validation.py
python -B -X utf8 research/triggering_limits/added/rate_validation.py --supplements
python -B -X utf8 research/triggering_limits/added/zone_sensitivity.py --deep
```

The second command checks selections, diagnostics, background changes and band positions for Tables S73 and S76.
It cross-checks S73 at 300 days against the zone archive and rebuilds S76 scores from stored log ratios and
fresh integrals. It does not repeat the individual rates. To compare fresh GPU results with the archives,
use rate_validation.py with --regional FILE and/or --geonet FILE. The last command reconstructs the training
background probabilities and later rates at the archived parameters for the geographical analyses. It omits
Gaussian tails beyond ten bandwidths but keeps all triggering pairs allowed by the law. The absolute tolerance
for a block sum of log ratios is 0.1. None of these CPU checks repeats optimisation. To repeat the fits using the NVIDIA environment,
use a separate destination and check the new archive.

```text
python -B -X utf8 research/triggering_limits/added/zone_sensitivity.py --out outputs/repeat/zone_sensitivity.json
python -B -X utf8 research/triggering_limits/added/zone_sensitivity.py --check --out outputs/repeat/zone_sensitivity.json
```

The distributed extension reuses the first 237 fits. Running from scratch fits all selections again.
Compare estimates, scores and positions, allowing for the documented rate reconstruction in the extension.
Fresh times, provenance and stopping tolerances preclude a byte comparison. Use --deep with --out and the
new file to evaluate its rates on the CPU.

### Reproduce the six-step example

From the repository root, after preparing QTM, run the following commands. The tests can also run without a GPU or catalogue files.

```
python -B -X utf8 research/triggering_limits/added/test_judge_limit.py
python -B -X utf8 research/triggering_limits/added/judge_limit.py scedc-qtm --magnitude 3 --lengths 2.5 --draws 1 --seed 1 --out outputs/repeat/judge_demo.json
```

The post-freeze example in `results/added/judge_demo.json` uses QTM at M ≥ 3 and one draw per law to exercise both
generators. A single draw cannot estimate a frequency. Compare the event counts, selected backgrounds, fits,
sample hashes and positions. Sample hashes depend on the refitted source as well as the seed. Before starting
Python, set `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `OMP_NUM_THREADS` and `NUMBA_NUM_THREADS` to `2` each
to reproduce the configuration that matched both hashes in a check with the recorded software and GPU.
Setting all four to `1` changed both hashes but preserved the event counts and band positions. Compare the
source fits first if the hashes differ. The 200 calibration draws instead use saved sources.

The archived report says reject, prefer and undecided for below, above and within the band
(see `LATER_WORK.md`). Run times and timestamps vary. The ten older reports in `results/added/judge_limit/`
cover steps 1 to 5 for 100 km and 300 days with the earlier program. The article's larger simulation experiments use
the separate programs listed above.

## Use the model in your own program

A fit of a catalogue, with all the pairs and with a limit:

```python
import sys; sys.path[:0] = ["python"]
from card import Card
from model import Limit, catalogue, chord2, fit, widths

events = catalogue(microseconds, latitude, longitude, magnitude)      # integers and degrees; magnitudes above the smallest complete one
events = events._replace(width=widths(events.place, 5, 5.0))          # Gaussians as wide as the distance to the 5th neighbour, at least 5 km
card = Card(events.day, events.place, events.m, events.width)
complete = fit(card, events)
print(complete["share"].mean(), complete["law"])                      # background share; k0, alpha, c (days), p, D (km), gamma, q

limit = Limit(chord2(100.0), 300.0, True)                             # 100 km and 300 days, with the integral over the same region
card.keep(limit.reach2, limit.longest)
limited = fit(card, events, limit, complete)
```

`complete["share"]` holds the probability of every event of being a background event and `complete["origin"]` its most probable parent (-1: background).
A parent is a statistical association under the model; it does not show that one earthquake caused another, and nothing here predicts earthquakes.

## Small defects of the frozen programs

They were found after the results were known, by two other language models that read the programs. The frozen files were not changed. What they change in the study was
measured with the programs `first_of_repeats.py`, `code_review.py` and `last_step.py` of `added/`: no verdict changes.

| Where | What it does | Effect on the study |
|---|---|---|
| `experiments/common.py`, events that share an epicentre | keeps the largest event of the whole catalogue, so that a later event can remove an earlier one from the part that chooses the background or fits the laws of E3 | the same background is chosen and 300 days are rejected in the five catalogues; the changes by four limits move by at most 1.3 percentage points in `scedc-qtm` and less than 0.05 in the others |
| `python/card.py`, limits | decides in single precision, and in steps of 80 microseconds, whether a pair lies within a limit | at most 38 pairs of a catalogue on the wrong side, with less than 0.001 expected aftershocks; the shortest time between two events that are not simultaneous is 0.01 s |
| `python/model.py`, ten nearest events | a simultaneous event takes one of the ten places and is then left out | 4 events of `scsn-hs2011` and 1 of `scsn-gc2025` |
| `python/model.py`, end of a fit | reports the gradient before the last step, and looks at the limit of 1500 passes only after a whole turn | the gradient at the law returned is at most 7.0e-6 in the complete fits, where 2e-5 are allowed; no fit took more than 321 passes |
| `experiments/run.py`, score of later events | has no least value for a background that vanishes | every stored score is finite |
| `experiments/decide.py`, R6b, R6c, R9 | do not ask whether the complete fit is sound | of 1826 stored fits only one is not sound, and it is not a complete one |

Programs: MIT licence, as the rest of the repository. The catalogues keep the terms of their providers (`../exact_parent_search/data/CATALOGS.json`).
