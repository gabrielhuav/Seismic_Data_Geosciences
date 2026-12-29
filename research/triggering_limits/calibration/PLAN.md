# Plan: the score with later events under two laws and one difficult background

Written on 28 December 2026, before any catalogue of this experiment was drawn from an external source. `SEAL.json` holds the hashes of this text and of the
programs and the hour of this computer's clock. It is a local seal: it is not a preregistration and proves no order to a third party. The study to which it is added is finished and
its results are known. In particular, with sources of this kind and a law that ends at 300 days, 14 of 15 archived catalogues (`control_patches.py`) fell below the band.
This experiment is therefore not blind to that result. It was asked for by an internal review of 28 December 2026.

## Question

The gain G of a law that ends, on events later than those of the fit, is compared with a band of two spreads of its 20 blocks. How often is a law that ends at 300 days below the band
(a) when the law of the catalogue does end there and (b) when it has no end, if the background is made of narrow places that are active for some years? Does the size of
the score tell the two laws apart? How far are the fitted background shares from the true ones?

## Design

- Five external catalogues at their main smallest magnitude; two laws; 20 draws per cell: 200 catalogues. Seeds `[2026, 12, 28, law, catalogue, draw]`, never used before.
- Source: background, temporal width (2, 5 or 10 years, by likelihood) and seven constants fitted to the observed catalogue for each law separately. Then the Gaussians in
  space are made a tenth as wide (a quarter in `comcat-global`), as in `control_patches.py`. Those widths were chosen on 25 December by trials with the law that ends, and are kept for both laws.
  The sources are thus a stress case built from the data, not a fit of a narrow background nor an estimate of how the Earth is.
- Each draw repeats the procedure: choice among eight smoothings (events between 50 and 70 % of the time), complete and limited fits on the first 70 %, score on the rest, and
  complete and limited fits of the whole catalogue, with the smoothing chosen and with the usual one, against the true parents.
- Kept: seeds, hash of the catalogue, true parents (local), and for each block the number of events, the sum of log ratios and both expected numbers.

## Measures

1. Primary: number of draws in which G at 300 days (matched, 20 blocks) is below minus two spreads, for each cell, with exact 95 % intervals and with intervals that hold for the ten cells at once
   (99.5 % each). Under the law that ends this is a *frequency of false alarms* in this scenario; under the other one a *frequency of detection*. No average over catalogues is
   given as a rate: three of the five overlap in southern California and the scenario is one of many.
2. The same for S and F and for 10 and 5 blocks, and for limits of 1000 days and 100 km (secondary).
3. Separation: probability that G is higher in a draw whose law ends than in one whose law does not, with a bootstrap interval. One half means that the score does not tell them apart.
4. The observed G against the draws of each law: how many are at or below it. These counts are not called p-values, because the scenario was built from the same data.
5. Spread: standard deviation of the totals between draws divided by the mean spread from blocks, for 20, 10 and 5 blocks; autocorrelation of consecutive blocks.
6. Bias: error of the background share of the complete and the limited fit, in percent of the true one; true parents recovered.

## Rules fixed now

- *Fits*. A draw whose sequence does not die out (more than four times the source) or without a sound smoothing is a failure; a comparison with an unsound fit is excluded.
  Neither is replaced. Frequencies use the valid ones, and the range is given if all the failures had gone one way or the other.
- *More draws*. A cell whose law ends and that has 1, 2 or 3 of its first 20 below the band with G gets 20 more (21 to 40); then nothing more is drawn. The first stage is
  reported too. With 20 draws, 4 or more already put the 95 % interval above 5 %, and 0 leaves an upper bound of 17 %.
- *Reading*. If in some catalogue the interval that holds for the ten cells lies above 5 % under the law that ends, the band of two spreads is not a 5 % test. No other threshold is
  derived from these draws, so there is no calibration set and no evaluation set. Whatever comes out, the article calls the score descriptive and does not use "reject" or "prefer" for it: a
  scenario cannot give a universal error rate, and the archived controls already show different frequencies in different scenarios.
- *Comparison with the archive*. The archived controls (smooth background, 20 draws per law; narrow and constant, 3 draws; narrow and changing, 3 draws) are shown beside, never added.
- Runs can be stopped and continued; a finished file is not repeated. Two processes may share the card; it changes no number, only the time.

## Rehearsal

`nrcan-full` (development, Canada), two draws of each law, to check the programs and the time. The tests in `test_two_laws.py` compare the generators with the integrals of both laws.
