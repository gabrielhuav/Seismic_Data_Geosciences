# How to repeat this work from a copy of the repository

### Additional checks of the search domain

The theorem in Online Resource 1 is conditional. Do not treat a successful call as a certificate that the inputs,
platform or library meet every assumption. Before applying the routines to other catalogues, check the time span,
finite positive weights, coordinate and distance ranges, rounding behaviour and library errors against that resource.
The bound below 420 units in Lemma 6 tightens the original estimate below 700 in the frozen scan comment.
The margin in the code is unchanged. From the repository root, with Node and Python available, run
`python -I -B -X utf8 research/exact_parent_search/added/check_frontier_edges.py` for comparisons against the exhaustive
scan with distinct but very close sites, underflow to zero, increasing weights and small capacities.
These are post-protocol tests and do not extend the proof to other domains.


`README.md` is one of the files that `FREEZE.json` seals, so it stays as it was when the protocol was frozen. This page adds what it does not say.

## From an empty copy

The commands are run from this folder, with Python 3.10 and the versions of `../requirements-article.txt`.

```
python -I -X utf8 data/package_catalogs.py restore
python -I -X utf8 data/prepare_catalogs.py --summary ../../outputs/exact_parent_search/CATALOGS.json
python experiments/freeze.py --check
```

The first command unpacks the five external catalogues of `../../research-data/catalogs` into `../../data/raw/catalogs`. The second one writes the arrays that the programs
read. Give it `--summary` as shown: without it the program writes over `data/CATALOGS.json`, which is sealed, with a new date. The third one says whether the protocol, the
programs, the tests and the prepared catalogues are those of the study. The folders must keep the ends of line that they have in the repository, because the seal compares bytes.

Then follow the list of `README.md`, but give every `--out` a new folder, for example `../../outputs/repeat`. The programs keep a result that they find, so in the folder
`results` they would leave the published files as they are.

- `experiments/figures.py` needs the folder `python` in `PYTHONPATH`.
- `experiments/published_engines.py` stops if it has already run on the same computer with the same code. Take away the folder `index_*` of
  `../../outputs/exact_parent_search/compiled` first.
- Times are only useful on an idle computer. The programs wait for it, and repeat a disturbed run up to three times.
- The programs of `added/` were written after the freeze; `added/README.md` explains them.

## Small defects of the frozen programs

They were found after the results were known, most of them by two other language models that read the programs. The frozen files were not changed. The effect on the study was
measured with `added/code_review.py` and `added/proof_review.py`, whose results are in `results/added`, or follows from the data. Online Resource 1 of the article has the
corrected proof.

| Where | What it does | Effect on the study |
|---|---|---|
| `python/exact_parent/clusters.py`, fit of the threshold | adds the square of the width of a bin to every variance, instead of using it as the least variance | no threshold moves by more than 0.000021 in log10 eta; one link of the 16 runs lies between the two |
| `python/baselines/rules.py`, 20 km | leaves out a distance of exactly 20 km, where the text says "up to" | no count changes |
| `python/baselines/rules.py`, travel time | admits a distance of exactly 6 km/s times the lag, where the text says "below" | no count changes |
| `python/baselines/rules.py`, horizon | adds the duration to the time of the event in double precision, so that the last microsecond can be decided otherwise | no count changes |
| `python/exact_parent/arithmetic.py` | an event at a pole, or two equal places with longitudes 0 and 360 degrees, can have two positions 1e-10 m apart | no event of the catalogues is there |
| `python/exact_parent/api.py` | subtracts the first time before it checks the range, so times near 2^63 microseconds overflow | none; the dates of the catalogues are far from it |
| `python/baselines/run.py` | the other designs need the events that are searched in order of time and do not sort them | none; `experiments/cell.py` sorts them |
| `experiments/audit.py`, `strong_links_changed` | counts the links whose parent changes; a link that keeps its parent and becomes weak is only in `strong_links_lost` | only the name; the article says what is counted |
| `experiments/audit.py`, `--only` | writes a partial audit under the name of the complete one | none; the 16 files hold every rule |
| `experiments/object_code.py` | lists the functions compiled or loaded in its own process, so with an empty folder of compiled functions it lists 20 instead of 17 | none; the three more are called by the others and are searched with them, and no list has a fused operation outside the filter |
| `EXACTNESS.md`, assumption on d | says d <= 3, but the proof also needs d > 0, because a negative power would reverse the order of the distances | none; `python/exact_parent/api.py` accepts only 0 < d <= 3 |
| `EXACTNESS.md`, Lemma 5 | does not say that the strip that holds the query needs a bound of zero, because its nearest edge can be farther than an event inside it | none; `python/baselines` reads that strip first, with a bound of zero; Online Resource 1 says it |
| `EXACTNESS.md`, Lemma 2 | says that the boxes are made from the epicentres; with depths that would be wrong | none; the programs make them from the same points as the distances |
| `EXACTNESS.md`, Assumption 2 | seems to ask for the error of the arcsine only where the power is a normal number | none |
| `EXACTNESS.md`, Lemma 5, last sentence | bounds the rounding of both squares by the distance to the edge, but the event can be much farther away; and the 6.5 units of the positions are 6.51 | none; the lemma holds, with another ending |
| `EXACTNESS.md`, merged pair and capacity | gives the factor of a merged pair without its rounding, and speaks of the largest magnitude where the programs compare weights | none; the factor only chooses the pair |
| `python/exact_parent/scan.py`, comment on GUARD | the earlier estimate is preserved in the frozen code | see Lemma 6 of Online Resource 1 for the bound below 420 units under the stated assumptions, versus a margin of 2048 |
| `EXACTNESS.md`, exhaustive scan | gives as true for computed numbers an inequality that can fail in the last bits, and an error of 700 units without a derivation | none; the new proof gives 420 units and the margin is 2048 |

## Additional CPU checks of 30 December 2026

After catalogue preparation, run the following from the repository root.

```text
python -I -B -X utf8 research/exact_parent_search/added/strips12.py --check
python -I -B -X utf8 research/exact_parent_search/added/check_scalar_math.py
```

The first compares both output hashes against the exhaustive scans and recomputes the summaries from
the 60 archived measurements (five catalogues, two weights, two designs and three runs each).
The second checks a fresh local compilation for scalar asin and pow and for SVML symbols. This does not
identify the libraries actually loaded by earlier processes or prove bounds on rounding errors.

To repeat the added timings in a separate directory on an otherwise idle machine, use
`python -I -B -X utf8 research/exact_parent_search/added/strips12.py --measure outputs/new12`.
Check the new directory with `--check outputs/new12`. Report the load record as well as the times.
A five-run pilot using the original 5 % pre-run threshold was stopped and excluded. The complete new series
uses a pre-run threshold of 10 % and the original rules for load during the run. The ratios compare the
median total for the improved strips with that for the frontier tree in this new series. The original
plan, thresholds and results are unchanged.
