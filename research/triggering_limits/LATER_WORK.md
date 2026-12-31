# Work after section 9 of the protocol

Started on 28 December 2026. `PROTOCOL.md` is sealed, and its section 9 ends on 25 December. This file is outside the seal. It records what was added afterwards, in the order of the
clock of our computer. All of it was done with every earlier result known. It changes no rule, no sealed file and no archived result.

## What the dates prove

- `FREEZE.json` and `calibration/SEAL.json` hold hashes and an hour of the clock of our own computer. They let anybody check that the files have not changed since. They do not prove to a
  third party when the files were written, nor that they were written before the results.
- The first public trace of both protocols is the commit `26a04f0` of 26 December 2026, 13:16 (UTC−6). It holds the protocols and the results together. The Zenodo record
  10.5281/zenodo.25699670 is of 27 December.
- The protocols are therefore internal plans with a local seal. They are not a preregistration, and the article does not call them one.
- The rehearsal of the model on the development catalogues, on which section 8 of the protocol relies, is kept as results (`results/development`), without a dated record of its trials.

## 26 December 2026

The hours are those of the files in our working copy.

- `added/count_geometry.py`: the geometry and the overlap of the count between 300 and 1000 days.
- `added/score_sensitivity.py`, with `added/test_score_sensitivity.py`: the scores S and F with 20 and 10 blocks. Section 9 of the protocol uses S under other names
  ("every law scaled to the number of events that occurred") and does not mention F nor this program. The protocol planned G only.
- `added/judge_limit.py`, revised: radii that depend on the source, step 6, S and F. The ten reports of `results/added/judge_limit/` come from the first version, and `results/added/judge_demo.json` from this one.
- `added/test_judge_limit.py`: its tests.

## 28 December 2026

An internal review of the article, done with a language model at the request of the authors, asked for error rates under both laws, for the cost of the number of events, for the dependence between blocks and for the
dates above. The review knew the results, and so did we.

- `calibration/PLAN.md` and its programs: 200 synthetic catalogues, 20 for each of five catalogues and two laws, with narrow sources that change in time. Seeds, measures, the rule for more draws and the treatment of failures
  were sealed at 19:59:50 UTC, before the first draw. A rehearsal with the development catalogue `nrcan-full` came before the seal. The kind of source was known to put a true limit below the band in 14 of 15 archived catalogues.
- A review of these programs by a second language model during the run, without changes to them, found no error in the generator, the fits, the scores or their sums. It noted four limits of the sealed plan. (1) With 20 draws the
  99.5 % interval lies above 5 % only from 6 catalogues on, and the rule for more draws covers 1 to 3, so that 4 or 5 catalogues leave a cell undecided. (2) The bootstrap interval of the separation shrinks to a point when the
  two sets of gains do not overlap. (3) The plan calls a limit of 100 km a false alarm, but neither law ends in space, so that 100 km is a false limit under both. (4) All draws of a cell share one fitted source, and the time width chosen
  for that source lies at the edge of the grid in HS2011, ComCat and, without an end, QTM.
- Result of the 200 catalogues, finished at 18:02 (UTC−6): no failure and no unsound fit. With G and 20 blocks the law that ends at 300 days was below the band in 20 of 20 catalogues in each of the ten cells, whether the limit
  was true or not. The rule for more draws (1 to 3 of 20) was not met anywhere, and none was made. The size of the gain separated the two laws in four catalogues (no overlap) and in part in GeoNet (0.82).
- `calibration/bias.py`: written after the draws, outside the seal. The sealed `summary.py` stores the names of the smoothings chosen under the key where it had stored the errors with those smoothings, so that `summary.json` lacks
  those errors. `bias.py` calculates them from the same files with the same formulas, checks that the rest is equal and writes `results/bias.json`. No sealed file was changed.
- `calibration/sources.py`: written after the draws at the request of a reviewer, outside the seal. It archives the ten fitted models and divides the gains by smoothing chosen. The two laws of a catalogue differ in their constants,
  background shares and, in QTM, in the duration of the sources, so that their comparison does not isolate the end of the law.
- `calibration/offsets.py`: written after the draws at the request of a reviewer, outside the seal. The losses are mainly an offset common to the draws. The correlation of consecutive blocks around their mean mixes a trend with dependence.
  In the four regional catalogues the observed rise of the share lies below every draw of both laws, so that the scenario does not reproduce them.
- `calibration/dependence.py`: cost of the number of events, 20, 10 and 5 blocks and a first-order autoregressive factor, on the observed catalogues and on the archived controls. It is exploratory. It is not in the plan and not sealed.
- `added/judge_limit.py`: the words *reject the limit*, *prefer the limit* and *do not decide* became *below the band*, *above the band* and *within the band*, and the fields `verdict*` became `position*`. The rule and the numbers are the
  same. The program also gives the cost of the number of events. The archived reports keep the old words.
- `added/magnitude_types.py`: types of magnitude in ComCat and GeoNet.
- `../exact_parent_search/added/domain_checks.py`: ties, equal times, trees of one leaf, times that are not integers and distance floors outside the hypotheses of the proof, in the two programs of the index.

## 29 December 2026

A second internal review with language models found that HS2011 holds events that its authors code as regional (`re`), outside the reporting area of the network, and that the article did not say so.

- `added/regional_events.py`: counts of the codes in the original files, counterparts in GC2025 by code, and the main results of HS2011 at M ≥ 2.5 with and without the regional events (fits, scores G, S and F, nearest neighbour,
  count before and after). It was written after all the results were known and is exploratory. It uses the functions of the sealed programs without changes, and stops if the stored results do not come out again with every event.
- Result: the smoothing chosen is the same and the changes by the limits move by at most 1.3 percentage points. Of the nine positions of the scores, one changes: F at 1000 days goes from below the band to within it.
- On 29 December the cross-catalogue comparison was recalculated with M ≥ 2.5 in both catalogues throughout.
  The earlier breakdown by event code admitted GC2025 events below that threshold. The uniform criterion gives
  33,346 matches in 39,741 HS2011 events, comprising 33,283 in 35,075 local events and 63 in 4,666 regional events.
  Only the counterpart section of the regional result was updated. The original fit metadata still describe the fits.
- The sealed results keep the regional events. The other limits and the 200 synthetic catalogues were not repeated without them.

## 29 December 2026 · Catalogue coverage and GeoNet

- `added/catalogue_coverage.py` reads the catalogue types, counts GC2025 codes and applies the descriptive mode plus
  0.2 rule by period and area before reducing repeated epicentres. A sample of at least 200 magnitudes is required for
  this exploratory comparison. The last GeoNet period covers only 2022–2025.
- `added/geonet_sensitivity.py` first repeats the original GeoNet analysis at magnitude 3.0, then excludes the
  north-east or adds the two event types outside of network interest and other to the original selection. Each
  comparison repeats the smoothing choice, the whole-catalogue fits and the later-event scores at 20 blocks.
  The north-east is defined within this catalogue by latitude above −36.5 degrees or negative longitude after
  converting longitudes above 180 degrees to the negative branch. The boundary is exploratory.
- The two changes of selection test sensitivity to coverage and classification. They do not correct the locations
  of distant events or establish that every record represents an earthquake. The simulations, the nearest-neighbour
  search and the before-and-after counts were not repeated for these selections.

## 29 December 2026 · Descriptive checks of the scores

The block scores, conditional counts, changes in share and smoothing choices are from existing fits.
`added/score_diagnostics.py` reads the 200 stationary controls, the 80 further ComCat controls, the
200 full-period comparisons with fixed smoothing, the 200 calibration draws and the five observed
later-event comparisons. It does not refit the models. The separate maxima over smoothings were
computed on the scoring events themselves. They have no independent test set. Ranges for expected
counts divided by observed counts are across draws and distinguish the two generating laws.
For ComCat, grouping by a smoothing selected from the data does not identify a causal effect.

## 30 December 2026 · Concentration of losses and catalogue regimes

After inspecting where the log rates differed, we tabulated the signed rate term by zone and repeated the matched
300-day comparison after geographical exclusions. The five main cases and the HS2011 case without regional events
serve as checks. The additional selections include ten dispersed withdrawals and both catalogue and rounded
coordinates at Darfield. We report the reselected smoothing and retain scores at the original choice where they
differ. The spatial integral still covers the sphere. These are sample changes, not fits conditional on an
observation window. We also combined the HS2011 regional, southern and Hector Mine exclusions and removed the
union of discs around the five largest events in each whole sample. The two lists use the fitting period and
the whole sample respectively. The latter is retrospective and may count events before their assigned centre.
A third version restricts the same whole-sample centres to those strictly earlier than the event being counted.
The archive includes both block partitions for every comparison. The CPU checks described in README.md
distinguish arithmetic on archived event log ratios from fresh evaluation of rates at fixed parameters. See
[the program](added/zone_sensitivity.py) and [the results](results/added/zone_sensitivity.json).
[The counts](results/added/catalogue_regimes.json) from [catalogue_regimes.py](added/catalogue_regimes.py)
describe GeoNet on each side of 2012, depth conventions and overlap of Mexican development events with ComCat.
These checks change none of the sealed rules. No new synthetic catalogues were drawn.

## Words

| Archived files | Article | Meaning |
|---|---|---|
| `reject`, "reject the limit" | below the band | the limited law loses more than two dispersions |
| `undecided`, "do not decide" | within the band | the gain is within two dispersions of zero |
| `prefer`, "prefer the limit" | above the band | the limited law gains more than two dispersions |
| `error` of a gain | dispersion | standard deviation of the block gains times the square root of their number |

The band has no calibrated error rate, and no position says whether triggering ends at the limit.

## What the Zenodo record holds

Version 1 (10.5281/zenodo.25699670) has the protocols, programs and results up to 27 December and lists 138 external files with hashes. It excludes the additions of 28–30 December. Online Resource 6 includes them with the earlier study software and results.
