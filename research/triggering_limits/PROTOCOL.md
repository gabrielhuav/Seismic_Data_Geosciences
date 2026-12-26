# Protocol: what a limit on distance or time does to the background share and to the parents of earthquakes in a triggering model

Status: frozen when `FREEZE.json` exists. That file holds the date, the SHA-256 of this text above section 9, of every program and test and of
the five external catalogues, and the versions of the software; `experiments/freeze.py --check` compares the files. No model is fitted to an external
catalogue before that moment: the programs do not open one without the seal. Later changes go to section 9 with date and reason; nothing above it is
rewritten. The date is that of the clock of this computer, and the external files were here before it: that no triggering model had been fitted to them
rests on the word of the authors.

## 1. Question

In a space-time triggering (ETAS) model every event is either a background event or a direct aftershock of an earlier one. Many studies and some
public programs look for the parent only within a distance or a time, to save memory or time or because they think that triggering ends there. How
much do the background share and the parents change because of that limit? Does the answer depend on the background of the model? Can the change be
told in advance, from one complete fit?

The reference is the *complete fit*: all the pairs of the catalogue, with the integral of the law over the whole sphere and up to the end of the
catalogue. It is a reference for the effect of a limit, neither the truth about a region nor the best law: in the development catalogues a law that ends
at 400 km fits the same events as well or better, and if triggering really ends somewhere, a fit without that end puts too many events among the
aftershocks (Hainzl et al., 2016). So on real catalogues every number is a change relative to the complete fit, never an error; the truth is known
only in synthetic catalogues (E5).

Not claimed, whatever the results: the model, its fit by turns, sums over all the pairs on a graphics card, the direction of the effect (a limit turns
aftershocks into background events) or its cause, all of them published; anything about future earthquakes.

## 2. Model and fit

- Rate at event i: `background(place_i) + sum over earlier j of k0 exp(a m_j) (1 + lag/c)^-p q/(pi s_j^2) (1 + r^2/s_j^2)^-(1+q)`, with
  `s_j = D exp(g m_j)`, `m` the magnitude above the smallest one of the catalogue and `r` the chord between epicentres on a sphere of 6367.3
  km. The seven constants are free, inside a wide box. Depths are not used. Simultaneous events are not each other's parents.
- The background is constant in time. In space it is a sum of Gaussians centred at the events, each one weighted by the probability that its
  event is a background event (Zhuang et al., 2002). The standard deviation of each one is the distance to its n-th neighbour, but at least some
  distance. Eight versions are compared: 5th neighbour and at least 0.25, 1 and 2 km; 3rd, 5th, 10th, 20th and 40th neighbour and at least 5 km. A
  ninth one is the same everywhere in the smallest box of latitude and longitude with all the events.
- *No event counts for itself*: at the place of an event the sum leaves out its own Gaussian, which is not evidence for the background there. In the
  original method it counts, and an isolated event then explains itself; E4 repeats the fits in that way. What the fit maximizes is thus a product of
  rates in which every event meets the background estimated from the others; it is called likelihood here for short.
- *Choice of the background* (`run.py choose`). For every catalogue, at its main smallest magnitude, each version is fitted completely to the first
  half of the time and scored by the log-likelihood of the events between 50 and 70 % of the time. The best of the eight Gaussian versions is the
  background of that catalogue in everything that follows. The last 30 % of the time is not looked at. No limited fit takes part in the choice.
- Law and background are updated in turns: the first turn with L-BFGS-B, the next ones with Newton steps on the exact gradient, because the value of
  the likelihood in single precision is too noisy for a line search near its maximum; then the probabilities. The fit ends when no constant (in its
  logarithm, or as it is for alpha, p and gamma) moved more than 0.001, the probabilities changed less than 0.000001 on average and no component of
  the gradient per event is above 0.00002, or after 1500 passes over the pairs. A fit that ends without converging, or that touches the box, is
  marked and carries no verdict. At the main magnitude the complete fit is made from two different starts and the better one is kept; limited fits
  start at the complete one.
- All the events above the smallest magnitude are sources and targets, from the first to the last one; E4 measures what the start of the catalogue
  and a background that changes in time do.
- `python/card.py` adds all the pairs on the graphics card, in single precision with sums in double precision; `python/model.py` holds everything
  else. The tests compare both with double loops in double precision. Two starts gave the same background share to four decimals in every development
  catalogue, and a program written apart in double precision the same share and the same changes to 0.001 percentage points (section 8).

## 3. Catalogues

| Catalogue | Smallest magnitudes (main one in bold) | Events that enter | Left out | First and second half of the time, main magnitude | Use |
|---|---|---|---|---|---|
| `scsn-hs2011` | 3.0, **2.5**, 2.0 | 12 104, 39 730, 111 942 | 1, 11, 39 | 23 600, 16 130 | evaluation, southern California |
| `scsn-gc2025` | 3.0, **2.5**, 2.0 | 13 467, 44 660, 129 876 | 10, 56, 280 | 27 430, 17 230 | evaluation, southern California |
| `scedc-qtm` | 2.0, **1.5**, 1.0 | 24 882, 58 459, 137 263 | 3 307, 11 540, 38 076 | 42 379, 16 080 | evaluation, southern California |
| `comcat-global` | 5.5, **5.0**, 4.6 | 17 578, 61 556, 165 897 | 3, 25, 57 | 26 306, 35 250 | evaluation, world |
| `geonet-nz` | 3.5, **3.0**, 2.5 | 28 117, 72 463, 180 429 | 159, 588, 1 970 | 38 780, 33 683 | evaluation, New Zealand |
| `usgs-m35`, `ssn-m45`, `ssn-m35` | 3.5; 4.5; 4.0 | 3 943; 1 780; 26 372 | 2; 0; 8 | 2 100, 1 843; 1 039, 741; 14 875, 11 497 | development, Mexico |
| `nrcan-full` | 3.0, **2.5**, 2.0 | 16 879, 32 461, 52 077 | 458, 749, 1 188 | 10 467, 21 994 | development, Canada |

They are the files prepared by `research/exact_parent_search/data/prepare_catalogs.py`; sources, terms and hashes are in its `CATALOGS.json`.
The smallest magnitudes of the external catalogues lie at or above the completeness magnitude estimated in that file (maximum curvature plus 0.2: 1.6,
1.6, 0.2, 4.6 and 2.4); that of `usgs-m35` does not (4.4). It is one number for the whole period: where the small events become more frequent with time,
as in Canada and in the world, the effect of a limit in time has to be read together with the row of E4 whose background changes in time. For
these counts the external files were opened and counted, nothing else.

*Depth*: `comcat-global` and `geonet-nz` enter down to 70 km. 27 and 18 % of all their events are deeper, and a law of epicentres would lay them on top
of the shallow ones. The other catalogues have no event deeper than that or give no depths. One row of E4 uses all depths.

*Left out*: of the events of a list with exactly the same epicentre only the largest one enters, the first one if several are equally large. The others
have no location of their own (in `scedc-qtm` most of them stand at the place of the event used as template), and at zero distance the rate of such a
pair has no upper bound when D goes to zero: with enough of them the likelihood has no maximum. Keeping the largest one loses few large events: in
`scedc-qtm`, where most is left out, 26 of the 1 064 events of magnitude 3.5 or more, none above 4.2. The background share itself rises, because the
catalogue is thinner. E4 keeps them all, those with a borrowed epicentre moved at random by 0.5 km in each direction, where they are more than 1 %.

Three of the five external catalogues cover southern California, so they count as one region. The development catalogues are two regions, not four:
`ssn-m45` is the part of `ssn-m35` with magnitudes of 4.5 or more, and `usgs-m35` covers the same ten years of Mexico.

## 4. Limits compared (`experiments/common.py`, function `limits`)

- *Matched*: the pairs beyond the limit are left out and the integral of the law covers the same region as the pairs. This is a model whose
  law ends at the limit.
- *Whole*: the pairs are left out but the integral covers everything, as in programs that use the limit only to save memory. What such a fit
  maximizes is not the likelihood of any law, so its log-likelihood is not reported and later events score it only without a limit.
- Distance: 25, 50, 100, 200 and 400 km (matched), 100 km (whole); 100 rupture lengths (matched and whole), 50 and 1000 (whole), with the subsurface
  rupture length of Wells and Coppersmith (1994), log10 L = 0.59 M - 2.44, which is what the examples of the public program `etas` do with 100;
  2.5 lengths, at least 1 km (matched), as in one published study; twice 1.67 x 10^(0.5 M - 2) + 33.3 km (whole), as in HIST-PPM. The regression was
  made for large earthquakes: 100 lengths are 1.4, 5.5 and 21 km at M 1, 2 and 3, so part of what they do comes from extrapolating it.
- Time: 30, 100, 300, 1000 and 3000 days (matched) and 300, 1000 and 3000 days (whole). A limit longer than the catalogue is skipped. `etas` has no
  limit in time: these whole limits show what such a program would do, not what that one does.
- Both: 300 days and 50 km, 300 days and 100 km, 3650 days and 400 km (matched), 500 days and 120 km (whole). In `scedc-qtm`, which lasts 3653 days,
  the third one tests only the distance.
- The ten nearest earlier events, whatever their age (whole).
- *The few*: 100 km and 300 days (matched), 300 days and 100 lengths (whole), where the complete list would take too long.

## 5. Experiments

- **E1, limits.** Every catalogue with its background: all the limits at the main magnitude, the few at the other two.
- **E2, backgrounds.** Main magnitude: complete fit and the few limits with each of the nine backgrounds.
- **E3, later events.** Main magnitude. Law and background are fitted on the events of the first 70 % of the time, completely and with seven
  limits. The log-likelihood of the later events is computed with every law without any limit and, for the matched ones, also with its own limit; all
  the earlier events, also the later ones, are sources. The number of events subtracted is the integral of the same rate. The error of a difference comes
  from 20 consecutive blocks of later events, each one with the logarithms of its events and the number of events expected in its time; the part that
  comes from the worst 1 % of the later events is reported beside it. Because the
  background was chosen with the complete law, the complete law and the one with 300 days (matched) are also fitted and scored with the other seven
  Gaussian backgrounds. The complete fit in which every event counts for itself is scored too.
- **E4, other changes.** Main magnitude, complete fits: epicentres moved at random with a standard deviation of 2 km (10 km for the global catalogue)
  in each direction; magnitudes moved at random with one of 0.1; the second half of the time fitted alone, compared with a fit of the same events with the
  same Gaussians in which those of the first half are sources. Then the complete fit and the few limits again, with the events of the first 35 % of the
  time only as sources; with a background that also changes in time, smoothed with Gaussians of 4 years; with a background in which every event
  counts for itself; with the events that share an epicentre, where they are more than 1 %; and with the events of all depths.
- **E5, known parents.** Four models of every catalogue at its largest smallest magnitude: a fine background (5th neighbour, at least 1 km) or a smooth one
  (20th neighbour, at least 5 km), and a law without end or one that ends at 300 days and 100 km. Each one is fitted to the catalogue and three synthetic
  catalogues are drawn from it. Every one is fitted with both backgrounds, completely, with 100 km, with 300 days and with both, and compared with
  the truth. The *right* background is the one from which the catalogue was drawn. The choice of section 2 is also repeated in every one.
- **E6, size.** One complete fit of `scedc-qtm` for m >= 0.5 (299 560 events), with its time on this computer.

## 6. Measures

- *Change*: background share of the limited fit divided by that of the complete fit, minus one, in percent. The background share is the mean
  probability of being a background event; the article gives both shares too.
- *Same origin*: share of the events whose most probable origin (background or a given parent) is the same in both fits. *Right origins* (E5): share
  of the events whose most probable origin is the true one.
- *Direct aftershocks per event*, always with a horizon: within 300 days and within 10 years. With p near 1 the number without a horizon has no
  meaning, so no branching ratio is given.
- *Share lost*: share of the direct aftershocks expected on the whole sphere and up to the end of the catalogue that lie beyond the limit,
  according to the law of the complete fit or to that of the limited fit; also by magnitude of the source.
- *Predicted change*: share lost, according to the complete law, times (1 - b)/b, with b the background share of the complete fit. It is what
  happens if every lost aftershock becomes a background event, because at the maximum of the likelihood the background events and the expected
  direct aftershocks add up to the number of events. The rule is known. It needs the complete fit, so it explains a change and does not repair a limited fit.
- *Change with the same shapes*: the change when only two factors are fitted again, one on the background and one on the triggering. It needs one pass.
- *Restored change*: the same as the change, after counting again the aftershocks that the limited law expects beyond its limit.

## 7. Rules

A rule holds in a catalogue when its statement is true at the main magnitude with the background of that catalogue, unless the table says otherwise. A
region agrees when more than half of its catalogues do. A rule is supported when the three regions (southern California, world, New Zealand) agree. A rule
that fails is reported as failed, with its numbers.

| Rule | Statement tested |
|---|---|
| R1 | The change by 300 days (matched) is at least five times that by 100 km (matched), signs aside |
| R2 | 100 km (matched) change the background share by at most 2 %, up or down, with the background of the catalogue and with that of 20 neighbours |
| R3 | For 300 and for 1000 days the whole integral gives a larger rise than the matched one, and the limited law sees less than three quarters of the share lost |
| R4a | The change by 300 days (matched) lies between one half and one and a half times the predicted one with each of the eight Gaussian backgrounds |
| R4b | The change by 100 km (matched) is at most half of the predicted one or 0.5 %, signs aside: what is lost in space finds another parent |
| R5a | The later events reject the law with 300 days (matched): its log-likelihood is lower by more than twice the error |
| R5b | They do not reject the law with 100 km (matched) |
| R6a | Looking too near: in synthetic catalogues whose law has no end, 300 days (matched) add at least 2 points to the mean error of the background share, with the right background, be it fine or smooth |
| R6b | With the right background, be it fine or smooth, the change by 300 days (matched) is larger in every catalogue whose law has no end than in every one whose law ends there |
| R6c | A background that is too smooth makes a harmless limit look harmful: in the catalogues with a fine background whose law ends, 300 days (matched) raise the share by at least 3 % with the background of 20 neighbours, and by at least 1.5 times what they do with the right one |
| R6d | Looking too far: in the catalogues whose law ends, the mean error of the complete fit exceeds that of the fit that ends at the right place by at most 3 points, with the right background, be it fine or smooth |
| R7 | The rise with 100 rupture lengths (whole) is larger for the smallest magnitude than for the largest one |
| R8 | With the background that is the same everywhere, 100 rupture lengths (whole) raise the share by more than 10 % |
| R9 | The rise with 300 days (matched) grows from 5 neighbours and 1 km to 10 and to 40 neighbours |
| R10 | The parents hardly notice: in the catalogues whose law has no end, 300 days (matched) lower the share of right origins by at most 3 points, with the right background, be it fine or smooth |

Everything else is described without a rule. `experiments/decide.py` applies the table; it stops if a planned file is missing or was made with other programs.

## 8. What was known when this was written, and what this cannot show

- The rules were written after a rehearsal of everything on the four development catalogues, which are therefore no evidence for them. The backgrounds
  chosen there were those of 3 neighbours (`usgs-m35`, `ssn-m45`), of 5 neighbours and at least 2 km (`ssn-m35`) and of 5 neighbours (`nrcan-full`). In
  this order, 300 days (matched) raised the background share by 6.3, 4.1, 8.5 and 23.1 %, 1000 days by 2.3, 1.6, 1.7 and 11.2 %, and 300 days with
  the whole integral by 14.1, 9.4, 30.4 and 37.5 %; 100 km (matched) changed it by -0.3, -0.1, -0.2 and +0.6 % and 100 lengths (whole) raised it by 1.4, 0.3,
  1.7 and 8.0 %. With the finest background 300 days raised it by 6.6 to 18.6 % and with that of 40 neighbours by 28 to 53 %.
- With these rules `decide.py --development` finds four that fail there. R4b fails in Canada, where 100 km changed the share by 0.65 % against 1.08 %
  predicted. R5a fails in the three Mexican catalogues: with 300 days the log-likelihood of the later events was lower by 10.7, 3.1 and 9.9, less than
  twice the errors of 5.6, 2.3 and 16.9; in Canada it was lower by 1197, with an error of 129. R5b fails in Canada: 100 km lowered it by 34, with an
  error of 15. R6d fails in Canada by 0.04 points. The rules were left as they are.
- If every event counts for its own background, the background share of the complete fit is 7 to 19 % higher and 300 days (matched) add only 0.2 to
  1.4 % in Mexico and 17.7 % in Canada. In all four catalogues that background gives the later events a lower likelihood.
- The complete fit is not the truth. In the synthetic catalogues fitted with the right background its share was between 5 % too low and 12 % too high. The
  second half of a catalogue alone gave a share 4 to 24 % higher than the same events with the first half as sources: the start of a catalogue acts
  as a limit in time.
- In two synthetic catalogues much more crowded than the development ones, fitted with an earlier version of the programs, 100 km raised the share by
  6 and 12 %: R2 may fail in southern California.
- Three reviews were made before the freeze, one of them with a program written apart in double precision, which gave the same fits. They led to the choice
  of the background by later events, to leaving out the own Gaussian of each event, to the rule for shared epicentres, to the limit in depth, to the
  criteria that end a fit, to the error of E3, to the four models of E5 and to the count by regions. The rules on synthetic catalogues were written with
  the reviewer's first trials of that kind in view.
- One reviewer tried other changes on development catalogues, one at a time and with an earlier version of the programs. An integral over the region
  of the catalogue instead of the sphere changed the share by 0.1 and 2.3 %; leaving out the days with aftershocks missing after large events, by 0.3 to
  2.6 %; magnitude errors that move events across the smallest magnitude, by less than 1 %. None moved the effect of 300 days by more than 3 points. After
  the largest earthquakes of `scedc-qtm` the missing aftershocks may matter more.
- The external catalogues had been counted by magnitude, depth and repeated epicentre, and searched for nearest-neighbour parents by others (see the
  protocol of `exact_parent_search`); no triggering model had been fitted to them in this work.
- A parent here is a statistical association under one isotropic model with epicentres. Aftershocks missing right after large events, errors
  that change with time, depth, faults longer than wide and seismicity outside the region of each network are not modelled.
- If p is near 1, the direct aftershocks expected by a law without end keep growing with the length of the catalogue; the background share is
  then a property of the catalogue and its span, not of the region.

## 9. Changes after the freeze

No file under the seal has been changed, and no rule of section 7 uses anything of this section. The article marks these calculations as added. The first two were
made on 23 December 2026 when the results of experiments E1 to E4 were known for the catalogues that they use, the others between that day and 25 December 2026,
when every result was known. Their programs are in `added/` and their results in `results/added/`.

- `strict_detections.py`. We read in Moutote et al. (2021) that the complete version of `scedc-qtm` contains bursts of false detections, and that they use the
  version whose detections pass 12 times the median absolute deviation instead of 9.5. The program repeats the few limits of E1 in that stricter version.
  53,244 events remain instead of 58,459; 217 of them stand in for a larger one at the same epicentre that does not pass. The background share is 27.5 instead of
  27.6 %. 300 days (matched) raise it by 10.0 instead of 12.6 %, and 100 rupture lengths with the whole integral by 4.7 instead of 8.1 %.
- `worst_events.py`. E3 says how much of the loss with 300 days comes from the worst one per cent of the later events, not what these events are. The program repeats
  those two fits and looks at them with the complete law. As must happen, the most probable origin of most of them (79 to 100 %) is older than 300 days. In
  southern California it is typically a small event at 60 to 150 m and 690 to 960 days earlier (medians).
- `apart.py` and `compare_apart.py`. A second program, written independently and in double precision, repeats the fits of two development catalogues. The background
  shares agree. The changes by 23 limits (`ssn-m45`) and 21 limits (`usgs-m35`) agree to 0.001 percentage points if $q$ is inside its range, and to 0.012 if it is at the
  edge. Two limits of `usgs-m35` with 50 km were left out: with them $q$ runs to the edge, the second program has no edge, and the first of the two fits had not
  ended after 45 minutes.
- `later_blocks.py`. The gains of E3 in each of the 20 blocks, the error from ten blocks of double size, and the gain split in two: by the number of events that a law
  expects, and by the place and time that it gives them. With ten blocks the law that ends at 300 days still loses 2.8 to 14.6 times the error. In `scedc-qtm` the law
  that ends at 1000 days gains only by the number of events; by place and time it loses in the five catalogues.
- `from_results.py`. Four calculations on the results that existed already. *Like for like*: the rise of the background share by an end at 300 days and 100 km in the
  observed catalogue and in the synthetic ones made from it, always with the same background. The observed rise exceeds that of every synthetic catalogue whose law
  ends, in the five catalogues and with both backgrounds. An earlier version of this note compared the change by 300 days with the background chosen in each
  catalogue, which is not the one of the synthetic catalogues; there the observed change was larger in three catalogues and not in `scedc-qtm` and `comcat-global`.
  *Choice*: the background chosen in the synthetic catalogues by the events between 50 and 70 % of the time is the right one in 13 of 60, and in none of the 30 drawn
  with the fine one; the share with it is at most 9.8 % away from that with the right
  one. *Shared events*: 84 % of the events of `scsn-hs2011` with m ≥ 2.5 are also in `scsn-gc2025`. *Reach*: the distance within which a small old event has a higher rate
  than the background.
- `finer_backgrounds.py`. The background chosen in `scedc-qtm` and in `comcat-global` is at the edge of the list. Of four finer ones in the first and three in the second only
  one predicts better, by 8 units of log-likelihood in `scedc-qtm`. With the finer ones 300 days raise the share by 8.0 to 14.7 % and by 8.4 to 12.0 %. The choice of the
  study does not change.
- `other_models.py`. Two other forms of the model. With $\alpha$ fixed at ln 10 the fits are much worse (5157 to 25,367 units), 300 days still raise the share, by 5.0 to
  20.5 %, and 100 km lower it by 3.4 to 26.0 %: the small effect of 100 km in E1 needs $\alpha$ to be fitted. With a background that also changes in time from place to place
  (2, 5 or 10 years wide) the four regional catalogues are fitted better, by 95 to 2230 units, and 300 days raise the share by 10.9 to 35.4 %; `comcat-global` is fitted worse.
- `ends.py`. Laws that end at 13 lags from 100 to 10,000 days and at 11 distances from 25 to 2000 km, each with its own integral, against the law without an end. In time
  the later events are predicted best by an end at 4000 days in `scsn-hs2011`, 10,000 in `scsn-gc2025`, 1500 in `scedc-qtm` and 5000 in `geonet-nz`; in `comcat-global`
  every end predicts worse than none. With these ends the share is 0.7 to 2.2 % higher than in the complete fit. The events to which the laws were fitted prefer
  shorter or equal ends: 1500, 5000, 500 and 5000 days in the same four catalogues, with a share 0.9 to 8.5 % higher. The change of the share stays below 1 % only with
  ends from 7000 days on in `scsn-hs2011`, 10,000 in `scsn-gc2025`, 2000 in `scedc-qtm`, and 5000 in `comcat-global` and `geonet-nz`, that is, 30 to 63 % of the length of
  the catalogue. In 15 synthetic catalogues whose law ends, the likelihood of the fitted events was largest with the right end, in time and in distance, every time; in 15
  whose law has no end, the best end gained less than 8 units.
- `windows.py`. Right after a large event catalogues miss many small ones. The program fits the five catalogues again without explaining the events of the 3 days after
  every event at least 3.5 units above the smallest magnitude, or of the 30 days after one at least 4.5 units above; they are 15.9 to 26.3 % of the events of the regional
  catalogues and 1.9 % of those of `comcat-global`, and they still trigger later ones. 300 days (matched) raise the share by 8.3 to 29.6 % instead of 8.2 to 31.1 %, at most
  1.8 percentage points away from E1; with the whole integral, by 12.2 to 41.6 % instead of 12.1 to 40.7 %, at most 5.2 points away.
- `region.py`. The study integrates the law over the whole sphere, although a regional catalogue has no events outside its region. With the integrals over the box of the
  epicentres the share of the complete fit is 0.7 to 2.1 % lower in the four regional catalogues, and 300 days (matched) raise it by 12.5 to 31.5 %, at most 0.4 points
  away from E1. 100 km (matched) raise it by 0.4 to 0.9 %, where in E1 they lower it by 0.1 to 1.2 %. For the later events the law that ends at 100 km gains 20 ± 9 units in
  `scsn-hs2011`, 4 ± 5 in `scsn-gc2025` and 3 ± 15 in `geonet-nz`, and loses 7 ± 2 in `scedc-qtm`; in E3 it gains 62 ± 13, 2 ± 6, 38 ± 14 and 16 ± 7. The law that ends at
  300 days still loses 215 to 965 units.
- `chance.py`. How much of a change is chance. For each catalogue, 20 synthetic catalogues were drawn from its complete fit and 20 from the fit whose law ends at 300 days,
  and each one was fitted with the background chosen for the observed one. Between catalogues of one model the change by 300 days (matched) has a standard deviation of 0.1 to
  2.1 percentage points, and the change by 100 km (matched) one of 0.1 to 0.5. When the law ends at 300 days the rise by that limit is 3.5 to 15.9 % on average, and in the
  five catalogues the observed rise is above that of all the 20. When the law has no end it is 6.5 to 40.0 %; the observed rise is below that of all the 20 in the two long
  Californian catalogues and `geonet-nz`, above it in `comcat-global`, and within their range in `scedc-qtm`: neither of the two models gives the observed changes exactly.
- `both_definitions.py`. The limits of 100 km and of 300, 1000 and 3000 days for the nearest neighbour, on the events of E1 (d = 1.6, w = 1, least distance 10 m), so that both
  definitions are compared on the same events. Without a limit 30.0 to 58.5 % of the events have no strong link. 300 days raise their number by 2.4 to 6.8 % and 100 km by 1.2
  to 3.7 %: for this definition too the limit in time counts more in the four regional catalogues, but not in `comcat-global`.
- `later_ends.py`. For the laws of `ends.py`, the gain on the later events split as in `later_blocks.py`, and the shortest end that these events do not reject, that is, that
  loses at most twice its error: 1000 days in `scsn-hs2011`, 3000 in `scsn-gc2025`, 500 in `scedc-qtm`, 1500 in `geonet-nz` and none in `comcat-global`. With every law scaled
  to the number of events that occurred it is 300, 4000, 1000, 2000 and none. An earlier text of ours said that the regional catalogues prefer ends of several years; most
  of that gain comes from the number of events that the laws expect.
- `halves.py`. Every catalogue cut into two parts, `geonet-nz` at the start of 2012, when its magnitudes changed, the others at half of their time, each part fitted alone. 300 days
  (matched) raise the share by 3.9 to 24.0 % and 100 km change it by at most 1.5 % in the ten parts. The law that ends at 300 days loses on the later events of the ten parts,
  in eight of them by more than twice its error.
- 24 December 2026. Two other language models (OpenAI GPT and Google Gemini) read the programs at the request of the authors. Their main remark: of two events at one epicentre the
  study keeps the larger one of the whole catalogue, so that a later event can remove one from the part of the catalogue that chooses the background or fits the laws of E3.
  `first_of_repeats.py` repeats these steps with the repeats judged within each part: the same background is chosen in the five catalogues and the later events reject the end at
  300 days in the five. The remark concerns 305 events in `scedc-qtm`, 2 in `scsn-hs2011` and 1 in `scsn-gc2025`; the changes of the share by four limits move by at most
  1.3 percentage points in the first and by less than 0.05 in the others.
- `code_review.py` and `last_step.py`, for the other remarks. At most 38 pairs of a catalogue lie on the wrong side of a limit because the card decides in single precision, and they
  carry less than 0.001 events. Simultaneous events take a place among the ten nearest in 4 cases in `scsn-hs2011` and 1 in `scsn-gc2025`. The gradient that a fit reports is the
  one before its last step; computed again at the law returned it is at most 7.0e-6 in the complete fits and 1.0e-6 in 30 fits with a limit, which give the stored changes again.
  Some rules do not ask whether the complete fit is sound; of the 1826 stored fits one is not, and it is not a complete one. Two events that are not simultaneous are at least
  10 milliseconds apart, and the card keeps steps of 0.08. No verdict changes, and no frozen file was changed.
- 24 December 2026. `results/timing.json` holds the times of the complete fits on the idle computer, measured with `paper/esi/build/time_fits.py`: 5.0, 5.0, 14.3, 7.2 and 14.4 s
  from one start in `scsn-hs2011`, `scsn-gc2025`, `scedc-qtm`, `comcat-global` and `geonet-nz` (medians of three runs), and 269 s for the 299,560 events of the largest fit (one
  run). The times kept with the results were taken while other programs used the computer. Every repeated fit gave the stored background share.
- 24 December 2026. `control.py`. How often the test with later events rejects an end that is true and one that is false. The synthetic catalogues of `chance.py` (20 of each kind for every
  external one) were drawn again with the same seeds and went through every step of E3, the choice of the background included. Where the law has no end, the later events reject an end at
  300 days in 100 of 100. Where it ends there, they reject this true end in 0 of the 80 made from the regional catalogues, in which it gains 157 to 866 units, and in 3 of the 20 made from
  `comcat-global` (2 with the right background), in which it loses up to 94. The observed loss is larger than that of every catalogue made from the same one with a law that ends (exceptions: 0). In
  `comcat-global` the test also rejects ends at 1000, 3000 and 10,000 days where the law ends at 300, in 18, 13 and 12 of 20: that it rejects every end up to 10,000 days in the observed
  catalogue is therefore weak evidence, and an earlier text of ours gave it without this reserve. An end at 100 km, false in all these catalogues, is rejected in 153 of the 160 made from
  the regional ones. The complete law expects between -2.3 and +6.9 % more later events than there are, against -6 to +38 % in the observed catalogues.
- `control_known.py`. Why the test fails in `comcat-global`: the background has to be estimated. The test of `control.py` was repeated with the background from which the synthetic catalogues were
  drawn, which is known, held while the seven constants of each law are fitted. Where the law ends at 300 days, the later events then reject this true end in 0 of the 20 made from
  `comcat-global`, in which it gains 135 to 177 units, and in 0 of the 80 regional ones, and ends at 1000, 3000 and 10,000 days in 0, 0 and 0 of 20 in
  `comcat-global`. A background that is estimated with the right smoothing costs the true end 148 to 237 units there and 29 to 120 in the regional ones. An earlier program, which divided the gain of the true end between the events that are background in truth and the
  aftershocks, was stopped after 37 catalogues and is not kept: the division is similar with the true background, so it does not explain the failures.
- 24 and 25 December 2026. OpenAI GPT and Google Gemini read a draft of the article, as reviewers would, at the request of the authors. The programs that follow answer their remarks.
- `worked_example.py`. The model and its fit, step by step, so that a reader can program them again: every number of the likelihood for eight invented events, computed with plain loops from the equations
  of the article, and the constants after every one of the 13 turns of the fit of `ssn-m45`. The loops and the programs of the study differ by less than 1.5e-7 of the value.
- `later_ends.py` ran a second time to keep the gain of each of the 20 blocks. Every gain and every error came out as before.
- `first_ends.py`. The whole search of the shortest end that the later events do not reject, with the first event of every epicentre instead of the largest one (see `first_of_repeats.py`). The shortest
  ends are the same, 1000, 3000, 500 and 1500 days in the regional catalogues and none in `comcat-global`; with every law scaled to the number of events that occurred, 300, 4000, 700 and 2000 days, where
  the largest events gave 300, 4000, 1000 and 2000.
- `limited_laws.py`. The constants of the laws fitted with a limit, from the stored fits. With 300 days and the whole integral p is 1.11 to 1.27, against 1.03 to 1.12 in the complete fits: the law decays faster.
  With 100 km (matched) q falls by 9.8 to 16.4 %: the law reaches farther inside the limit. With 100 km and the whole integral q rises by 3.2 to 35.3 %.
- A correction of our reading of E3. The loss by an end at 300 days is a sum of two terms, a fall of the logarithms of the rates of the later events and a gain because the law that ends expects fewer events. The
  worst 1 % of the events belongs to the first term. We had compared it with the sum of both, and an earlier text of ours therefore said that in `scedc-qtm` these events explain more than the whole loss and
  that all the others favour the end. That was wrong: the worst 1 % makes 24.0 to 63.5 % of the fall of the first term, and in the five catalogues the others lose too.
- 25 December 2026. `control_more.py`. Among the 20 catalogues that `control.py` made from `comcat-global` with a law that ends at 300 days, the later events rejected this true
  end in 3, too few for a frequency. 80 more were drawn, a number fixed before any of them was seen. Of the 100, the later events reject the true end in 21 (exact 95 % interval
  13.5 to 30.3 %), and ends at 1000, 3000 and 10,000 days in 82, 68 and 59. With the true background they reject none of them in any catalogue.
- `control_local.py`. The test when the law ends at 300 days and the background changes in time from place to place, every source with a bell in time 2, 5 or 10 years wide,
  whichever fits each catalogue best. 5 catalogues were drawn from each external one, and not 20 as the program proposes, for want of time. The later events reject the true end
  in 5 of the 20 regional ones, all of them made from `geonet-nz`, and in 5 of the 5 made from `comcat-global`; it loses at most 267 units.
- `control_patches.py`. The same with sources narrower than those of the fits, constant in time or changing. A first version with sources a quarter as wide was stopped after
  two catalogues, because they were still less concentrated than the observed events; the width used, a tenth, and a quarter in `comcat-global`, was chosen after trials by the
  closeness of the later events to old ones. 3 catalogues of each kind were drawn from each external one. The later events reject the true end in 14 of 15 if the narrow sources
  change in time and in 6 of 15 if they do not. With sources that change it loses 80 to 1071 units, of a size similar to the loss in the observed catalogues (221 to 976). An
  earlier text of ours said that the observed losses were larger than in any simulation of a law that ends. That holds for backgrounds as smooth as those of the fits, and not
  for these.
- `two_scales.py`. The test when the background of the fits may have a second scale, a third or a tenth as wide. The end at 300 days loses 272 units in `scsn-hs2011`, 761 in
  `scsn-gc2025`, 828 in `comcat-global` and 992 in `geonet-nz`, more than twice the error in each; in `scedc-qtm` the result is undecided (+9 ± 62).
- `fitted_gains.py`. The gain of the law that ends at 300 days on the events of the fit, from the stored fits. We had taken its sign for a second proof against that end: it is
  negative in the observed catalogues, except in `scedc-qtm`, and positive in synthetic ones whose law ends and whose background is smooth. With narrow sources that change in
  time it is negative too in 9 of the 12 regional catalogues. It proves nothing.
- `old_parents.py` and `old_checks.py`. Two wider laws: the pairs above a lag have constants of their own, or *p* grows with the magnitude of the parent. The idea came after
  the results. The main magnitude and the synthetic catalogues were calculated for `scsn-hs2011` and `scsn-gc2025` only. Above 300 days alpha is between -1.49 and 0.16 in nine
  of the ten parts of the five catalogues. The tenth, `geonet-nz` since 2012, gave 1.33; we then cut that catalogue by place, with a border chosen after this result. Without
  the sea north-east of the country alpha is 0.57 ± 0.39 since 2012 and -1.23 ± 0.44 for all the years. That alpha is near zero at long lags is not new (Musmeci and Vere-Jones
  1992; Marzocchi and Lombardi 2008), and an alpha of zero does not prove that old events are not parents.
- `geonet_north.py`. How many events of this fit lie north of 34 degrees south, an area that the catalogue hardly held before 2012: 30 before that year, 80 % of them of magnitude
  4.5 or more, and 1059 since then, 51 % of them of that size, so that many smaller ones still seem to be missing.
- `implied_exponent.py`. What a published law whose decay depends on the magnitude (Nandan et al. 2022) gives for the alpha of old pairs: 0.6 above 1 day, 0.4 above 10, 0.2
  above 100 and 0.1 above 300. A law of this kind could thus explain a part of the fall that `old_parents.py` measures. This is a reading of their formula, not a fit.
- `before_after.py`. A count without a model: events near a large one that come after it and before it. The two settings, 1.5 units of magnitude and at least 1 km (5 km in
  `geonet-nz` and 20 km in `comcat-global`), were chosen with synthetic catalogues made from `scsn-hs2011`, after its observed count had been seen, and kept for the other four. Between 300 and 1000 days there were more events after
  large ones than before them in the four long catalogues. `scedc-qtm` gave the opposite sign, and the count of `scsn-gc2025` in the same years was added to see why: it gives
  the same. The errors were first computed as if the large events were independent; taken together by years they are 1.1 to 1.5 times larger, and only these are used in the
  article.
- `strict_count.py`. An independent check of the count above found that many of its large events lie in the zone of a larger one and share its aftershocks: 52, 53, 22 and 39 %
  of those counted between 300 and 1000 days in `scsn-hs2011`, `scsn-gc2025`, `comcat-global` and `geonet-nz`. The first count had therefore overstated the result, and the
  article uses this one, which leaves those events out. Around the large events of all sizes the asymmetry is now +0.10 ± 0.10, +0.19 ± 0.08, +0.08 ± 0.03 and +0.14 ± 0.04 in
  the same order; around the largest, 3 units above the smallest magnitude, a second size that was also added after the results, it is +0.42 ± 0.13, +0.44 ± 0.13, +0.29 ± 0.08
  and +0.28 ± 0.10, and none of the 80 synthetic catalogues made from each one with a law that ends at 300 days reaches it. In `scedc-qtm` nothing is seen. Beyond 1000 days
  nothing is clear.
- `updated_background.py`. In E3 the background is kept after the fit, while every later event becomes a source of triggering, which favours a law without an end. Here every
  later event, once it has occurred, also adds a Gaussian to the background, with the weight of its background probability. The end at 300 days then loses 173 to 733 units, 60
  to 84 % of what it lost before, and is rejected in the five catalogues, and in all but `scsn-hs2011` with every law scaled to the number of events that occurred. In synthetic
  catalogues whose law ends there, this true end is rejected in 0 of 15 with wide sources that are constant in time and in 2 of 15 with wide ones that change (1 and 6 if the
  background is kept), but still in 6 and 14 of 15 with narrow ones.
- `split_count.py`. Whether an alpha near zero for old pairs agrees with more events after the largest earthquakes than before them. In 20 catalogues drawn from the law of
  `old_parents.py` for `scsn-hs2011` and as many for `scsn-gc2025` the asymmetry around the largest events between 300 and 1000 days is +0.27 and +0.34 on average: it does,
  because a sequence goes on through the aftershocks of its aftershocks. Drawn in the same way from two equal parts, the catalogues give +0.35 and +0.34, close to those of the
  law without an end (+0.36 and +0.33).
- `judge_limit.py`. The six steps of the procedure of the article in one program, for a catalogue in a text file and a limit in distance or time. It was written when the article was
  finished, so that the method can be used on other data. Its steps 1 to 5 were run on the five catalogues with the limits of 300 days and of 100 km: the background chosen is the
  same, the shares and their changes agree with the stored results of E1 and E2 to within 0.02 percentage points, and the gains of E3 are the same
  (`results/added/judge_limit`).
