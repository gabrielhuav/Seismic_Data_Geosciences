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
| `results/summary.json`, `bias.json`, `dependence.json` | tables |

From the root of the repository (the draws need an NVIDIA card and took four hours with two processes; finished files are not repeated):

```
python -B -X utf8 research/triggering_limits/calibration/seal.py --check
python -B -X utf8 research/triggering_limits/calibration/test_two_laws.py
python -B -X utf8 research/triggering_limits/calibration/two_laws.py draw --work WORK --out WORK/results
python -B -X utf8 research/triggering_limits/calibration/summary.py --draws research/triggering_limits/calibration/results/draws --out research/triggering_limits/calibration/results/summary.json
python -B -X utf8 research/triggering_limits/calibration/bias.py --draws research/triggering_limits/calibration/results/draws --out research/triggering_limits/calibration/results/bias.json
```

The simulated catalogues and their true parents are not kept here. The seeds make them again from the models of `results/sources/`, copied into `WORK/sources`.
