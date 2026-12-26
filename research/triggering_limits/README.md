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
| `results/` | one small JSON file for every fit, with date, versions and hashes; `decisions.json`; `timing.json`, the times on an idle computer, by `../../paper/esi/build/time_fits.py`; the rehearsal is in `results/development` |

## Use

It needs Python 3.10 or later with NumPy, SciPy and Numba, an NVIDIA graphics card, and PyTorch with CUDA, of which only the compiler library is used.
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

`added/judge_limit.py` takes a catalogue and a limit through the six steps of the procedure of the article and prints what it finds; `--out` keeps every number.

```
python added/judge_limit.py catalogue.csv --days 300 --magnitude 2.5 --out report.json
python added/judge_limit.py catalogue.csv --km 100 --magnitude 2.5 --deepest 70
```

The first line of the file names its columns: time (ISO 8601, UTC), latitude, longitude and magnitude, and depth if `--deepest` is used. The files of the ComCat and GeoNet
services can be read as they come. `--magnitude` should be a magnitude from which the catalogue is complete; without it the program takes the most frequent one plus 0.2, which
is only a rough rule. The program asks for at least 1000 events and for a time limit shorter than the first 70 % of the catalogue, to which the laws are fitted. Steps 1 to 5 choose the background, fit the model with and without the limit, repeat it with the other seven backgrounds and compare both laws on the
later events. Step 6 draws catalogues from both fits (`--draws`, three of each by default) and takes them through the same steps: there the true share is known, and so is
whether the limit is true. For the five catalogues of the article, with 300 days and with 100 km, the program gives the numbers of its tables (`results/added/judge_limit/`).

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
