# Protocol: exact search of nearest-neighbour parents in earthquake catalogues

Status: DRAFT. It is frozen when `FREEZE.json` exists: that file holds the date and the SHA-256 of this text above section 10, of
every script and of every input. No parent search is run on an external catalogue before that moment, except those declared in
section 3. The date is that of the clock of this computer, and the external files were here before it: that nothing else was
searched in them rests on the word of the authors. Later changes go to section 10 with date and reason, and with the results that
were already known; nothing above it is rewritten. No rule or limit of section 6 changes after the first result of the plans: if
one turns out to be wrong, its verdict is still printed, with the reason why it is not used. An experiment or an analysis that is
added later is called so in the article.

## 1. What the article may claim

The parent of an event is the earlier event with the smallest proximity `eta`, the product of the lag, a power of the distance and
a non-increasing function of the magnitude of the earlier event. We study how to find it exactly, how fast, and what is lost when
it is not found exactly or when the definition is left incomplete.

Not claimed, whatever the results: a new kind of bound or data structure; the first exact indexed search (a public program by
Kasahara, 2016, does one with latitude strips, and Tamaribuchi et al., 2018, used it); the first computation below quadratic cost;
a proven asymptotic gain; causality between a parent and its child; anything about future earthquakes.

## 2. Definitions

- `eta = g * S`, with `g = (t_i - t_j) * 10^(-w m_j)` and `S = max(r, r_min)^d`. Candidates occurred strictly before the event.
  Equal `eta`: the first event of the catalogue. Epicentral great-circle distance on a sphere of 6367.3 km.
- All values are IEEE 754 doubles, evaluated in the order written in `python/exact_parent/arithmetic.py`. "Exact" means: the same
  parent and the same bits of `eta` as the evaluation of that expression for every earlier event. `EXACTNESS.md` proves it under
  two hypotheses on the compiled program: that no product is fused with a sum, which `experiments/object_code.py` checks in the
  machine code, and a bound on the errors of the arc sine and the power, which `experiments/library_errors.py` measures but cannot
  prove. Another formula for the distance can give another parent when two candidates are nearly equal; section 6, Q1, measures
  it.
- The distance exponent may take any value up to 3, the range covered by the proof.
- Default metric, with w = 1: d = 1.6 and r_min = 10 m. The floor of 10 m, the least distance of every pair, is our choice, of the
  order of the best relative locations. Two public programs, SBI-ETAS and SusClust, also use 10 m, but only in place of a distance
  of exactly zero. Other values are used where a question names them, and in three more places: `comcat-global` is also searched
  with d = 1.3, the value of Zaliapin and Ben-Zion (2016, 2020) for the world; the hypocentral case uses d = 2.6; and the nine
  cohorts of Q1 and the main run of Q8 use r_min = 0, because the results they are compared with have no floor.
- `log10 eta` is reported in years and km^d. A link is strong when `eta` is below a threshold. The trees of strong links are
  clusters: one event alone is a single, two or more are a family. The mainshock is the first event of largest magnitude; the
  events of the family before it are foreshocks and those after it aftershocks (Zaliapin and Ben-Zion, 2013).

## 3. What was already known when this protocol was written

- The development data (section 4) were used to write, tune and debug everything, including the selection of the main design. The
  designs were tuned four times. The first tuning, `results/development/tuning_1.json`, was made with the code as it was before
  its first review. The second, `tuning_2.json`, repeated it with the corrected code and wider grids; five designs were measured
  again in it, because other programs had used the computer. In both, each design had a single choice for w = 1 and w = 0
  together, and the magnitude bands could also use the frontier. That choice made the improved strips 12 % slower than they can be
  with w = 1, and in the second tuning the bands ended so wide that they were the main design under another name. The third
  tuning, `tuning_3.json`, corrected both points. In these three the tree with the frontier was the fastest design, and only its
  leaf and its capacity changed. A review then found that the strips, the forest and the space-time tree could be faster without
  any change of result (section 5), so the designs were tuned a fourth time. That tuning, `tuning.json`, is the one in use;
  `freeze.py` refuses one made with other code. The same design was the fastest again, with a capacity of 4 instead of 6.
- The times on the development data were known when the rules of Q2 and Q3 took their final form. The limits of 2, 10, 1.2 and 1.5
  already stood in a draft of 22 December 2026; that of 1.1 was added later the same day. In the fourth tuning, with w = 1 and one
  thread, the strips as published took 3.4 to 6.5 times as long as the main design, the improved strips 2.8 to 5.1 times, and the
  tree with maxima, with its own leaf, 1.9 to 3.5 times. The magnitude bands came closest, with 0.98 to 1.6 times. These rules therefore ask whether margins already seen hold in other catalogues.
- The exhaustive search on the graphics card (section 5) was written after the third tuning. It was timed on the development data
  first while other programs used the computer and the card (`results/development/card_busy`) and then, after the fourth tuning, on
  the idle computer (`results/development/card`). There it took between 0.4 and 1.4 times as long as the main design with one
  thread, and between 1.03 and 3.1 times as long as with twelve. It was therefore known that this rival is faster than one thread
  of the index in catalogues of up to half a million events, and in one of the four runs with a million.
- The external catalogues had been downloaded and described: number of events, magnitudes, b-values, completeness, depths,
  coincident epicentres and simultaneous events.
- Readers of the literature had searched parents with scripts of their own, not with this package: (a) in `scsn-hs2011` for m >= 3
  and m >= 4, where they reproduced the published counts for m >= 4 and the published families for m >= 3; (b) in the data
  deposits of Bountzis et al. (2026) and of Sirorattanakul and Avouac (2026), which cover California; they saw there which share
  of the exact parents several candidate rules leave out; (c) in the catalogue published with its parents by Zaliapin and Ben-Zion
  (2020): southern California, 1981 to 2018, m >= 2, 123 275 events. They computed the parents of the first 2 000 events and of
  random samples of 500 to 1 500, with w = 0 and w = 1. With the metric of that paper (w = 0, d = 1.6, epicentres) no parent
  differed from the published one. The outcome of Q4 for southern California and a part of that of Q8 were therefore known. The
  outcome of Q4 for `comcat-global` and `geonet-nz` was not.
- The audit of Q4 and Q5, with all its rules and conventions, had been run on the development catalogues `nrcan-full` and
  `ssn-m35`, and its horizon rule also on `ssn-full` for M >= 3.5, while its scripts were written and reviewed. The shares found
  there were known when the measures, limits and thresholds were chosen.
- No nearest-neighbour parent had been searched in `scsn-gc2025`, `scedc-qtm`, `comcat-global`, `geonet-nz`, or in `scsn-hs2011`
  for m >= 2.
- A second study of this project (`research/triggering_limits`) was sealed on 23 December 2026 at 11:18 UTC and run on these five
  catalogues before this protocol was frozen. It fits a triggering model and measures how much a limit of distance or of time
  changes the background share and the most probable parent of every event in that model. It computes no `eta`, but its limits
  resemble those of Q4, so its results could suggest the outcome of Q4. The rules and limits of Q4 and Q5 were written before that
  study began and were not changed afterwards.

## 4. Data

| Name | Label | Events with magnitude | Use |
|---|---|---:|---|
| `ssn-m35` | observed, repository | 170 880 | development; Q7 |
| `ssn-full` | observed, repository | 384 433 | development |
| `nrcan-full` | observed, repository | 101 365 | development |
| nine cohorts: `ssn`, `usgs`, `alaska`, for m >= 3.5, 4.1 and 4.5 | observed, repository | 555 to 170 880 | development; the two earlier engines (Q1) |
| `etas-b<b>-<n>` | synthetic (seed 20261221) | any | development; Q2 up to 10^7; adverse cases |
| `scsn-hs2011` | observed, external | 500 679 | evaluation |
| `scsn-gc2025` | observed, external | 806 005 | evaluation |
| `scedc-qtm` | observed, external | 1 811 362 | evaluation; 60 % of the events share an epicentre |
| `comcat-global` | observed, external | 488 813 | evaluation; crosses the antimeridian |
| `geonet-nz` | observed, external | 698 141 | evaluation; crosses the antimeridian |

Sources, versions, terms, hashes and row rules are in `data/CATALOGS.json` and `research-data/catalogs/`. Events without a
magnitude are left out and never imputed. The external catalogues were chosen for size and variety, and every one that was
prepared is used. They are computational test cases: no seismological statement about their regions is made. What a reader must
know about them:
- *Completeness.* Every event with a magnitude is used, so between 56 and 84 % of the events of each external catalogue lie below
  its completeness magnitude (m = 2 in the two SCSN catalogues, as in the papers reproduced in Q8; 4.6, 2.4 and 0.2, by maximum
  curvature plus 0.2, in `comcat-global`, `geonet-nz` and `scedc-qtm`). Times refer to the complete files; Q4 and Q5 are answered
  also above completeness.
- *Assigned positions.* In `scedc-qtm`, 1 078 283 detections keep the initial position of their template, and in `geonet-nz` two
  rounded positions at Mount Ruapehu hold 8 632 events. These coincident epicentres are assigned, not observed.
- *Magnitudes* are used as reported and are of mixed type: 83 % are mb in `comcat-global`; in `geonet-nz` they are ML before the
  change of system of 2012 and M or MLv after it.
- *Depth* is ignored, except in one adverse case. In `comcat-global` 27 % of the events are deeper than 70 km, and in `geonet-nz`
  18 %.
- The shares in these four points, the count at Mount Ruapehu and, in Q5, the share of events with another epicentre nearer than
  1 m were computed once from the files, without searching any parent, by scripts that are not in this package.

Synthetic catalogues come from `experiments/synthetic.py`, a branching process in space and time. They have the size and the
crowding of a catalogue and are not fitted to a region; `etas-b1.0-100000` joins two independent processes. The branching ratios
are 0.756 for b = 1 and 0.782 for b = 0.75. Random catalogues derived from observed ones are labelled synthetic. The repository
catalogue of Mexico has an apparent b-value near 2 for M >= 3.5 and is used as a computational load only.

## 5. Designs and baselines

The indexed designs share the arithmetic, the distance table, the tie rule, the compiler and the function that reads the events of
a block; only the grouping of the events and the bounds of the groups differ. The scan, the definition and the search on the
graphics card share the arithmetic and the tie rule and use no table; the array rows use NumPy and haversines.

| Design | Summary of a block of events | Origin |
|---|---|---|
| tree, frontier | k-d tree activated in time order; up to K (time, magnitude) pairs per node | this work, after the SKY R-tree |
| tree, maxima | the same tree with the latest time and the largest magnitude | aggregate trees |
| forest, frontier and forest, maxima | static k-d trees over dyadic blocks of consecutive events | logarithmic method |
| magnitude bands | one activated tree with maxima per band of magnitude | |
| space-time tree | one static tree over position and time | generic corner bound |
| strips, as published | sqrt(n) latitude strips read backwards in time with an early stop | Kasahara (2016), rewritten |
| strips, improved | the same with running maxima and a tuned number of strips; a stop outwards was also offered to the tuning | |
| scan | every earlier event, single-precision filter with SIMD instructions, exact evaluation of the survivors | |
| definition | every earlier event, plain double loop | |
| array rows | every earlier event, one NumPy expression per event with haversines | common practice |
| exhaustive on the graphics card | every earlier event; a lower bound in single precision, double precision for the few pairs that it cannot leave out, and the arithmetic of the package for those within 10^-9 of the smallest value | our own kernel |

The common function reads a leaf, a strip or the last events of a forest from the most recent one backwards. It stops when the
lag, times the smallest weight among the events not yet read, times the distance bound of the block, exceeds the best value found
so far. Kasahara (2016) reads his strips in this way, with the smallest weight of the whole strip; the other designs take the idea
from there.

Three of the rivals have a shortcut of their own, and none of these changes a result. The strips keep in two short arrays the time
of the last earlier event of every strip and the smallest weight that goes with it, so that most strips are left without reading
any of their events. The events before a query are the first ones of the catalogue, so the forest needs, of each size, only the
blocks that begin at a multiple of twice that size, and it builds no others. The space-time tree finds by bisection where the
earlier events of a leaf end.

Every index is built by one thread; with several threads only the search is shared among them. This matters to the forest, whose
blocks could be built at the same time. On the development data and with 12 threads, a forest built in that way, by a script that
is not in this package, was as fast as the tree or somewhat faster: the tree took between 0.95 and 1.35 times as long (medians of
seven runs on each of five catalogues). The article says so. That variant is not among the designs, and it is not measured on the
external catalogues.

The strips are our own code. The original program (GPL-3.0, C++, ellipsoidal distance) was read and not run, its published times
are quoted only as its author's, and the article compares with "our implementation of the strip search of Kasahara (2016)".

The search on the graphics card (`experiments/card.py`) tests every pair of events. The card computes a lower bound of `eta` in
single precision, evaluates in double precision the pairs that this bound cannot leave out, and lists those within 10^-9 of the
smallest value; the processor evaluates them with the arithmetic of the package, so the parents and the bits are those of the
definition. An event with more than four such pairs is searched again by the scan. The argument that no parent is lost is in the
text of the script. The kernel is ours, and no public program for graphics cards was run.

Free parameters were chosen with `experiments/tune.py` on the development data by the rule written there, the same for every
design, once for w = 1 and once for w = 0. Its grids reach beyond the chosen values, except where the result file says otherwise.
The main design is the one with the smallest geometric mean of one-thread times over the development catalogues with w = 1; among
the designs that take less than 1.1 times as long as it, the one with fewest free parameters. It keeps its parameters for every
weight, as a user of the library gets them; its rivals use those chosen for w = 0 when w = 0, and those chosen for w = 1 with any
other weight. Choices and ranking: `results/development/tuning.json`.

## 6. Questions, experiments and decision rules

`experiments/summarise.py` computes the medians, ranges, slopes and crossovers of the plans from the result files, and
`experiments/decide.py` computes from them and from the audits the ratios, means and percentages of the rules below and applies
the rules. The files of Q6, Q7 and Q8 hold the figures of those questions.

**Q1. Are the results exact?** Plans `designs`, `definition`, `ablation`, `scaling` and `adverse`. Reference: the scan over all
pairs, for w = 1, w = 0 and w = b of each external catalogue (b as in `data/CATALOGS.json`: maximum likelihood above maximum
curvature plus 0.2, which is m = 1.6 in the two SCSN catalogues, rounded to two decimals) and for every other metric of the plans.
For the synthetic series of Q2 the reference is the tree with one thread, which is compared with the scan for 20 000 random events
of each size. The scan is itself compared with the plain definition, with w = 1, for 20 000 random events of each external
catalogue and for all the events of `scsn-hs2011` with m >= 2. Rule: every cell of every plan must be present as planned, with all
its repetitions, and every comparison must give zero different parents and zero different bits of `eta`. The plans stop at the
first difference, and at a cell without a reference. After a difference its cause is found and corrected, the difference and its
cause are written in section 10 and in the article, and every cell of the plans that used a corrected file is measured again. Two
comparisons are not under this rule, because the distance formula differs and nearly equal candidates may change places; their
differences are counted: the two engines published earlier with this project, on the nine frozen cohorts of the repository
(`experiments/published_engines.py`), and the array rows, on `scsn-hs2011`, m >= 2. The new index must equal the scan on the nine
cohorts too. Every run on the graphics card must equal the reference of the plan `designs`, on the five external catalogues with
w = 1 and with w = 0; its script stops at the first difference. If one of the two checks of section 2 fails, the article does not
say that exactness is proved for this program, only that it was tested.

**Q2. What does the search cost?** Primary measure: median total time (input conversion, construction and search) with one thread,
w = 1, on the five external catalogues. Rules:
- *Main design.* If the main design takes more than 1.1 times as long as another design, in the geometric mean over the five
  catalogues, the article says so and recommends the fastest one.
- *Against the previous exact indexed search.* "Faster than our implementation of the strip search of Kasahara (2016)" is written
  only if the time of the strips as published is at least twice that of the main design in at least four of the five catalogues.
  The improved strips are reported beside them.
- *Against exhaustive search.* "An order of magnitude faster than the exhaustive scan on the same processor" is written only if
  the scan takes at least ten times longer than the main design with the same number of threads (1 and 12) in the five complete
  catalogues. The crossover is the smallest size of the thinned series from which the tree is faster than the scan at that size
  and at all larger ones. These series are uniform random subsets of `scedc-qtm` (1 000 to 1 000 000 events) and of `geonet-nz`
  (1 000 to 300 000); the complete catalogue, from the plan `designs`, is the last point of each one, for the crossover and for
  the slopes. With one thread the scan is timed up to 100 000 events and on the complete catalogue.
- *Growth.* Slopes of log time against log events from 100 000 events on, for each series separately and with at least three
  sizes. "Close to linear" is written only for slopes of at most 1.2.
- *Without magnitudes.* With w = 0 all the weights are equal, every node keeps a single pair and the tree with the frontier is the
  tree with maxima. The article says that the frontier gives nothing there.
- *Graphics card.* The exhaustive search on the card is timed and reported without a rule: five runs on each external catalogue
  with w = 1 and five with w = 0, from the input arrays to the result in memory, with the copies to and from the card. Opening the
  card and compiling the kernel are done once and are not counted; the seconds of the compilation are given apart. The article
  prints the medians beside those of the main design with 1 and 12 threads, whichever are smaller; the result files give the
  ranges.
- Memory, threads, w = 0 and w = b are reported without a rule.

**Q3. What does the frontier add?** Capacities 1, 2, 3, 4, 6, 8, 16 and 64 with the same leaf, and three poorer bounds (space;
space and time; space and magnitude). Rule: "the frontier makes the tree faster" is written only if the tree with the chosen
capacity is at least 1.5 times faster than the tree with maxima, both with the same leaf and with the leaf tuned for the maxima,
in at least four of the five catalogues with w = 1.

**Q4. What do the candidate rules of public programs and articles change?** `python/baselines/rules.py`, `RESTRICTIONS`. They are
the default restrictions of the programs that we read, plus the travel-time rule of two articles. Left out: a prefilter meant for
w = 0 (`bp_add_1.m`); the default of 100 years of StatSei.jl, longer than every external catalogue, in place of which we take the
20 years of its example (`scedc-qtm` lasts 10 years, so there this rule changes nothing and its verdict says nothing); and the 100
days that GNND_Hawkes applies to the links after the search. Two of the rules, `parent not smaller` and `travel time`, are not
shortcuts but another definition of the parent: their changes are reported apart, and the word harmless is not applied to them.

Each rule is applied with our metric and arithmetic to the five external catalogues, complete and above their completeness
magnitude; `comcat-global` also with d = 1.3. Reported: parents changed; strong links changed, lost and gained; events whose type
changes, and how many of them belong to one family; clustered events whose mainshock changes; families broken, that is, whose
events are no longer exactly one family; lag and distance of the lost parents. Each run has one threshold between strong and weak
links, used for both sides: the crossing of a two-normal mixture fitted to `log10 eta` of the exact result by maximum likelihood
(expectation-maximisation on bins of 2^-10, the best of three fixed starts), that is, the point between the means where the two
densities, without their weights, are equal (Zaliapin and Ben-Zion, 2016, equation 7). The fit uses the result without a floor and
leaves out the events with eta = 0; with a floor, the events that share an epicentre would be a third population and would move
the crossing. The value of 10^-5, published for southern California with b = 1 and d = 1.6, is printed beside it for the three
catalogues of that region and decides nothing.

Rule: a restriction is called harmless in a catalogue if, in every run of that catalogue, it changes fewer than 1 % of the strong
links, the type of fewer than 1 % of the events and the mainshock of fewer than 1 % of the clustered events, and breaks fewer than
1 % of the families. If a fit has no crossing, no verdict is given. We judge rules under our settings, not programs or the studies
that used them. The horizon rule is also applied, without a verdict, to the events with M >= 3.5, the setting of its authors, in
the four catalogues other than `comcat-global`, where all events but one are that large. For these four runs and for all the
events of `comcat-global` we print the mainshocks of M 4 to 5, 5 to 6 and 6 or more in both results, singles included, because
that is what its authors take from the parents.

**Q5. What do the open points of the definition change?** Conventions for coincident epicentres, simultaneous events and equal
values: `CONVENTIONS` in the same file, compared with "eta = 0 is admitted and the first event wins", the most frequent one among
the programs that we read. Same catalogues, runs and measures as Q4, and one more, because the rule for equal values turns stars
into chains without changing any type: families of 10 or more events whose average leaf depth (Zaliapin and Ben-Zion, 2013, part
II) changes by more than 0.5. Conventions move the fitted threshold too, since a small floor gives very small finite values to
pairs that had eta = 0. Each is therefore judged with the threshold fitted to its own result, as a user of that program would do;
the shares with the threshold of the reference are printed beside.

Rule: "the definition needs a stated convention" is written if one of the others changes the type of at least 1 % of the events,
or the leaf depth of at least 1 % of those families, in every run of at least one catalogue of at least two of the three regions
(southern California, the world, New Zealand). A run whose fit has no crossing does not count as changed. Only five conventions
decide: `latest`, `skipped`, the two distances for coincident epicentres without the added second, and the floor of 1 m. The
others (floors of 10 and 100 m, the added second, the noise) also change pairs whose epicentres and times are distinct in the
catalogue, so a change could not be attributed to the open points; they are reported and decide nothing. The floor of 1 m does so
too, but fewer than 1 % of the events of each external catalogue have another epicentre nearer than 1 m.

A related choice concerns the types and not the parents. When several events of a family share the largest magnitude, the
mainshock is the first (Zaliapin and Ben-Zion, 2013), but SBI-ETAS takes the last. The types are computed both ways and the
difference is reported, without a rule.

**Q6. What does it mean for analyses that repeat the search?** `experiments/repeated.py`: the sum of the times of all the searches
of one analysis, each with its own construction. (a) 400 searches: the 20 x 20 grid of b and d that Zaliapin and Ben-Zion (2013)
ran on a synthetic catalogue of 29 671 events, here on `scsn-hs2011`, m >= 2. (b) 101 searches with the steps of the declustering
of Zaliapin and Ben-Zion (2020): w = 0, initial threshold 10^-1 and 100 random catalogues, here on all of `scsn-hs2011`. Its
authors used m >= 2.5 and m >= 3.5, for which a larger share of the events passes the threshold, so the number of events of the
random catalogues is reported. The paper does not say how many random catalogues it used; 100 is the value in the code written by
I. Zaliapin and published in the repository `dttrugman/Nearest_Neighbor_Declustering`. All the searches are run, with the index
and the strips as published (1 and 12 threads) and with the scan (12 threads); in (b) without the strips, because our
implementation answers only the search of a catalogue in itself. Every analysis is run once with each method and number of
threads, and every method must give the same results in all of them (Q1). No other rule.

**Q7. Does it work in a browser?** `experiments/javascript.py`, `browser.html`, in Node and in a browser: identity of the
JavaScript index with its own definition in the same program (parents and bits of `eta`, through a 64-bit hash of all of them;
`ssn-m35` and `scsn-hs2011` with m >= 2), under the rule of Q1; parents that differ from Python, which are counted; and times of
five searches on `ssn-m35`, `scsn-hs2011` (complete and m >= 2), `comcat-global` and `scsn-gc2025`. The bits may differ between
Python, Node and the browser, whose library functions round differently.

**Q8. Do the exact parents give the published counts?** `experiments/published_counts.py`: Table 1 and the sequences of Zaliapin
and Ben-Zion (2013, parts I and II, with the auxiliary material of part II for m >= 3 and 4). The script compares every published
number with the computed one. "Reproduced" is written only for equal numbers of the main run, which has no floor; every other
number is printed beside the published one, and so is a second run with the floor of 10 m, without a verdict.

Adverse cases (plan `adverse`): magnitudes that decrease with time, so that no event leaves the frontier; all events at one
epicentre, with and without a floor; random catalogues; w = 2; d = 1 and d = 3; `scedc-qtm` without a floor; hypocentral distance.
They belong to Q1. Their times are given in the article or in its supplement whatever they are, also where the index loses.

## 7. Measurement

- One desktop computer (recorded in every result). Each repetition of a cell is a new process; the compiled code is loaded from a
  cache and exercised on 3000 synthetic events before the clock starts. Time to read files is not included.
- Cells run one at a time and only while the total load of the computer is below 5 %. Repetition k of every cell runs before
  repetition k + 1 of any; within a repetition the references come first, in the order of the plan (the exhaustive scans and, in
  the synthetic series, the tree with one thread), and the others follow in an order shuffled with a fixed seed. The plans give
  the number of repetitions of every cell. There are at least three with w = 1 for the designs and the scan with 12 threads on the
  external catalogues, for the capacities of Q3, for the series up to 300 000 events, for the tree with 1 to 12 threads, for the
  tree, the strips and the scan on `scsn-hs2011` with m >= 2 and for the tree with d = 1.3. There can be fewer with w = 0, in the
  adverse cases and in the longest cells. There is one with w = b, for the scan with one thread on the complete catalogues, for
  the definition and the array rows, for a scan that only serves to compare results, for the poorer bounds of Q3 and for memory.
  The article gives the medians, and says which times are single runs; `results/summary/cells.csv` gives the full ranges.
- The space-time tree and the poorer bounds of Q3 are timed on 20 000 random events; the search time, without the activation of
  the events, which is done once whatever the number of queries, is then scaled to all events and marked as an estimate.
- Memory: size of the arrays of the index, and largest increase of the resident set until the search ends, read every 15 ms or so,
  with the largest value that Windows keeps in between, in separate runs that are not timed. What is taken afterwards to return
  the results, such as the lags and distances of the parents, does not count, as it does not in the times.
- The processor time used by other programs and the time for which the computer was suspended are recorded in every measurement of
  the plans, of Q6, of Q7 and of the graphics card; while a script runs it asks the system not to suspend the computer for lack of
  input. If the computer was suspended for more than a second, or if in a measurement of a second or more other programs used on
  average more than 5 % of it, the measurement is made again, up to three runs in all; the least disturbed one is kept, its
  figures are reported, and the measurements of the plans that are still above these limits are listed. Those of Q6, Q7 and the
  graphics card carry the two figures in their result files. Apart from this and from the correction of a difference (Q1), a
  finished measurement is never made again.
- Repeated analyses (Q6): the methods run one after another, each after a call on 3000 events and once the computer is idle. Only
  the calls to the search are timed; making the random catalogues and hashing the results are not. JavaScript (Q7): one process of
  Node, or one page of a browser that the script opens without a window and with an empty profile, per catalogue and method, whose
  repetitions follow one another. Both under the rule of the previous point.
- Graphics card: one process for all the runs. Each run starts when the computer is idle and after a call on 100 000 synthetic
  events, which wakes the card. The load of the card is read just before; above 5 % it counts as a disturbance under the same
  rule.
- Every result of the plans, of Q6, of Q7 and of the graphics card stores the hashes of its arrays and of the scripts that
  computed and timed it, so that every timing is tied to one state of the code and to a result that is a reference or was compared
  with one. The repetitions of a cell must come from one state, and `decide.py` says whether all the runs of the plans were made
  with the frozen one. The audits, the counts of Q8 and the nine cohorts store the hashes of the scripts, and their times are not
  used.
- Ratios between the times of two designs below 1.1 are not interpreted.

## 8. Gate before the manuscript

Two drafts, with a mark in the place of every number, were written before the freeze: an article on the exact search alone, whose
abstract already has the sentences of a positive answer to Q2, and one that joins it with the study of
`research/triggering_limits`. Which of the two is completed is not fixed here: the authors decide it, and they may then know the
results of both studies. Either article names both studies and gives the answers to Q1 to Q8, whatever they are, in its text or in
its supplement, and every sentence that a rule does not allow is taken out.

The part on the exact search is completed if Q1 holds without exception and the two rules of Q2 on the strips and on the
exhaustive scan are met. The nine cohorts, the graphics card, Q6 and Q7 belong to Q1 too: their scripts stop at the first
difference, and their result files must be complete (one file with nine cohorts, ten for the card, eight for Q6 and fourteen for
Q7). `decide.py` computes this from the plans and counts these files. Otherwise the work stops, the authors decide what is
published, and they say that the gate was closed. The authors see the results before an article is completed in any case.

## 9. Limits known in advance

One computer, one graphics card and one compiler; times say nothing about other hardware. The card is an NVIDIA GeForce RTX 2060
SUPER, sold since 2019, and its kernel is our own: with a newer card or another program the comparison with the index would
change. Two kinds of programs are not measured, and nothing is said about their speed: the original program of Kasahara, which
uses another distance, and the public programs that search on a graphics card. Rules are applied outside the programs they come
from. Three of the five external catalogues cover southern California and share events. The mixture threshold assumes two
populations, which a catalogue may not have; its fit is reported. Location and magnitude errors are not propagated: exactness
refers to the numbers of the catalogue, not to the earthquakes.

## 10. Changes after freezing

- 24 December 2026, added after the results of the plans of Q1 to Q3 were known. The public program of Kasahara (2016) itself is run beside this package
  (`added/original_program.py`), because the strips of section 5 are our own version of its algorithm. Its distance on the ellipsoid is replaced by the
  great circle of this package, so that both programs solve the same problem, and only its search is timed, not the reading and writing of text. The events
  are the 500,000 that its author timed, from the southern California catalogue of 1981 to 2016 (SCEDC), downloaded for this purpose on that day, and the
  five external catalogues. Before this entry was written it had been run on samples of 20,000 to 80,000 events. The comparison has no rule.
  The same program is also run without any change of its source, linked with GeographicLib 2.8, on the 500,000 events with their depths; there the whole
  process is timed, as its author did (`added/original_unchanged.py`).
- 24 December 2026. Windows suspended the computer from 03:59 to 09:41, after the last run of the plans and at the start of the grid of repeated searches,
  which had written nothing. That step was stopped and is made again from the beginning. No kept run includes the suspension.
- 24 December 2026. The two comparisons with the program of Kasahara (2016) ended on this day: `results/added/original-<catalogue>.json` and
  `results/added/unchanged-scsn-hs2016.json`. One of the three runs of the program on the epicentres of its author's events stayed above the limit of load
  after three attempts; no other one did. `added/original_differences.py`, written when four parents of 3,307,233 had turned out to be different, says
  which of them are ties, and how many parents the ellipsoid and the depths change (`results/added/original-differences.json`).
  `added/prepare_original.py` makes the timed version from the source of its author, which is not distributed here.
- 24 December 2026. Two scripts need help when they are run again; no file was changed for them and no result depends on it.
  `experiments/published_engines.py` stops if it has already run on the computer with the same code, because Numba cannot load again the compiled copy of an
  engine that is read from a file: the folder `index_*` of the compiled copies has to be taken away first. `experiments/figures.py` needs the folder
  `python` of this package in `PYTHONPATH`.
- 24 December 2026. Two other language models (OpenAI GPT and Google Gemini) read the programs at the request of the authors and ran their own tests. Neither found a parent that
  differs from the definition under the hypotheses of EXACTNESS.md. `added/code_review.py` looks at what their remarks on the audit change in its 16 runs. The fit of the
  threshold adds the square of the width of a bin to every variance instead of using it as the least one: no threshold moves by more than 2.1e-5 in log10 eta, and one link of
  all the runs lies between the two. A distance of exactly 20 km, a lag of exactly the travel time and the last microsecond of a horizon are decided otherwise than section 5
  says: no count changes. At a pole, or with a longitude beyond 180 degrees, one place could have two positions: no event is there. The field `strong_links_changed` counts the
  links whose parent changes; one that keeps its parent and passes the threshold is only in `strong_links_lost`. Nothing was repeated and no frozen file was changed.
- 24 December 2026. The tests with faults ended (`results/program/faults.json`): of 323 faults planted in the programs, one at a time, the tests noticed 305. Each of the other
  18 has a written reason in that file.
- 24 December 2026. Runs that stayed above the limit of load after three attempts, by kind: none of the 820 of the plans; 16 of 50 on the graphics card; 1 of 8 of the repeated
  searches; 5 of 14 of the JavaScript program. They are kept and marked; no parent depends on them.
- 24 December 2026. `REPEAT.md` and `added/README.md` were written: how to repeat the work from a copy of the repository, what is not distributed, and the small
  defects of the frozen programs that are known.
- 24 December 2026. EXACTNESS.md asks for d <= 3; the proof also needs d > 0, which `python/exact_parent/api.py` demands and the text did not say. Online Resource 1 of the
  article says 0 < d <= 3.
- 24 December 2026. OpenAI GPT read a draft of the article at the request of the authors. One remark was right about the comparison with the program of Kasahara (2016): that
  program was timed without a least distance and our version of its strips with one of 10 m. `added/strips_without_floor.py` times our version again without it, beside the
  index, in the five catalogues (medians of three runs, one thread, times taken as in `added/original_program.py`). It gives the parents and the bits of the index and takes 3.6 to 4.9 times as long,
  and the program takes 20 to 29 times as long as it (`results/added/strips-without-floor.json`); an earlier text of ours said 21 to 27.
- 24 December 2026. The same reading found that Lemma 5 of EXACTNESS.md does not say what happens in the strip that holds the event that is searched: the distance to its nearest edge
  is no lower bound there. The program reads that strip first and with a bound of zero, so no result changes; Online Resource 1 of the article says it.
- 25 December 2026. One of the authors reviewed the proof (Online Resource 1 of the article, whose text follows EXACTNESS.md) and sent six examples, computed apart from the
  programs. They show that some sentences of the text were wrong or not precise: which points make the boxes when there are depths; the inequality of the filter of the scan, true
  for real numbers and not always for computed ones, and its 700 units, which had no derivation; the rounding of a chord much longer than the distance to the edge in Lemma 5; the
  factor of a merged pair, exact only without rounding; what Assumption 2 says of the arcsine; and the order of the products in other scores. `added/proof_review.py` runs the
  examples and many random cases near them inside the frozen programs (`results/added/proof_review.json`): every result is that of the definition, no bound exceeds what it bounds,
  and the largest excess of the filter was 203 units, where the new proof allows 420 and the margin is 2048. The programs did already what the corrected text says, so nothing was
  repeated and no frozen file was changed. Online Resource 1 has the corrected proof, now with a lemma for the filter; EXACTNESS.md keeps the old text. The proof also asks
  for errors of the sine and the cosine below 1e-3, so that no squared chord leaves the table, and for r_min^d <= 2^1023; the old text said neither.
