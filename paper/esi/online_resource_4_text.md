Resource: 4 Further results of the exact search

# Questions of the protocol

The protocol of the exact search (Online Resource 2) asks eight questions. @tbl:answers gives the answers to those that have a rule, whatever they are. Questions 6, 7 and 8 have none; their results are in the sections on repeated searches, on JavaScript and on published counts. The names of the rules and conventions are explained in “Sources of the rules and conventions”.

<!-- answers -->

# Equality with the exhaustive search

The plans of the protocol have {{identity.planned}} entries. One is the exhaustive search written with array operations and another formula for the distance; it gave the same parents, but no equal bits are expected from it (see “Other weights, pairs examined and memory”). The other {{identity.cells}} are {{identity.combinations}} different combinations of data, design and settings, measured in {{identity.runs}} runs. Of these, {{identity.compared}} were compared with a reference in every run, {{identity.parents_millions}} million parents in all, repetitions included; the other {{identity.references}} are the references themselves. <!-- holds: identity.different = 0; adverse.different = 0 --> No run gave another parent or another bit of $\eta$.

The unit tests compare every method with the definition. To see whether they would notice a mistake, we put {{faults.total}} faults in the programs, one at a time. They noticed {{faults.noticed}}. The other {{faults.harmless}} change only the amount of work, except two, which matter only for two events at exactly a limit of distance and for dates more than 285 years from 1970. <!-- holds: faults.noticed = 305; faults.harmless = 18 -->

# Designs compared and their times

The indexed designs of @tbl:designs share the arithmetic, the distance table, the rule for ties, the compiler and the function that reads the events of a group backwards in time, so that their times can be compared. The strips are our version of the search of @kasahara2016. It keeps the grouping, the order and the stop of the program, and adds our arithmetic, our distance table and a short list with the last event of each strip, so that it leaves most strips after one test. The program itself is the subject of the next section. The free parameters and the main design were chosen by their times on the development data, with the rules of the protocol. @tbl:alltimes gives the times of all the designs; Fig. {{figure.article.growth}} of the article shows how the times grow with the number of events.

Table: Designs compared {#tbl:designs widths=34,78,58}
| Design | Search | Source |
|---|---|---|
| Tree with frontier | static tree activated in time order, up to {{design.cap}} pairs per group | this work, after @sasaki2014 |
| Tree with maxima | the same tree, latest time and least stored weight | [@cong2009; @zhang2018] |
| Forest with frontier | static trees over blocks of consecutive events whose sizes are powers of two | [@bentleysaxe1980] |
| Magnitude bands | one activated tree with maxima per band of magnitude | this work |
| Space–time tree | one static tree over position and time | generic |
| Strips, our version | $\sqrt{n}$ latitude strips read backwards in time with an early stop, with our distance table | [@kasahara2016] |
| Strips, improved | prefix minimum of stored weights, tuned strip count and an outward stop for $w$ = 0 | this work |
| Exhaustive scan | all earlier events, with a logarithmic filter and vector instructions | this work |
| Exhaustive, graphics card | separate filter and shortlist on the card, final comparisons on the processor | this work |
| Definition | all earlier events, plain double loop | proximity as defined in the article |

Table: Total time of the search in seconds for $w$ = 1, $d$ = 1.6 and $r_{\min}$ = 10 m, with one thread unless stated {#tbl:alltimes widths=50,24,24,24,24,24}
| Design | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Tree with frontier | {{time.designs.scsn-hs2011.w1.tree-frontier}} | {{time.designs.scsn-gc2025.w1.tree-frontier}} | {{time.designs.scedc-qtm.w1.tree-frontier}} | {{time.designs.comcat-global.w1.tree-frontier}} | {{time.designs.geonet-nz.w1.tree-frontier}} |
| Tree with maxima | {{time.designs.scsn-hs2011.w1.tree-maxima}} | {{time.designs.scsn-gc2025.w1.tree-maxima}} | {{time.designs.scedc-qtm.w1.tree-maxima}} | {{time.designs.comcat-global.w1.tree-maxima}} | {{time.designs.geonet-nz.w1.tree-maxima}} |
| Forest with frontier | {{time.designs.scsn-hs2011.w1.forest-frontier}} | {{time.designs.scsn-gc2025.w1.forest-frontier}} | {{time.designs.scedc-qtm.w1.forest-frontier}} | {{time.designs.comcat-global.w1.forest-frontier}} | {{time.designs.geonet-nz.w1.forest-frontier}} |
| Magnitude bands | {{time.designs.scsn-hs2011.w1.magnitude-bands}} | {{time.designs.scsn-gc2025.w1.magnitude-bands}} | {{time.designs.scedc-qtm.w1.magnitude-bands}} | {{time.designs.comcat-global.w1.magnitude-bands}} | {{time.designs.geonet-nz.w1.magnitude-bands}} |
| Space–time tree^a^ | {{time.designs.scsn-hs2011.w1.space-time-tree}} | {{time.designs.scsn-gc2025.w1.space-time-tree}} | {{time.designs.scedc-qtm.w1.space-time-tree}} | {{time.designs.comcat-global.w1.space-time-tree}} | {{time.designs.geonet-nz.w1.space-time-tree}} |
| Strips, our version | {{time.designs.scsn-hs2011.w1.strips-as-published}} | {{time.designs.scsn-gc2025.w1.strips-as-published}} | {{time.designs.scedc-qtm.w1.strips-as-published}} | {{time.designs.comcat-global.w1.strips-as-published}} | {{time.designs.geonet-nz.w1.strips-as-published}} |
| Strips, improved | {{time.designs.scsn-hs2011.w1.strips-improved}} | {{time.designs.scsn-gc2025.w1.strips-improved}} | {{time.designs.scedc-qtm.w1.strips-improved}} | {{time.designs.comcat-global.w1.strips-improved}} | {{time.designs.geonet-nz.w1.strips-improved}} |
| Strips, our version, 12 threads | {{time.designs.scsn-hs2011.w1.strips-as-published-12}} | {{time.designs.scsn-gc2025.w1.strips-as-published-12}} | {{time.designs.scedc-qtm.w1.strips-as-published-12}} | {{time.designs.comcat-global.w1.strips-as-published-12}} | {{time.designs.geonet-nz.w1.strips-as-published-12}} |
| Exhaustive scan^b^ | {{time.designs.scsn-hs2011.w1.scan-1}} | {{time.designs.scsn-gc2025.w1.scan-1}} | {{time.designs.scedc-qtm.w1.scan-1}} | {{time.designs.comcat-global.w1.scan-1}} | {{time.designs.geonet-nz.w1.scan-1}} |
| Tree with frontier, 12 threads | {{time.designs.scsn-hs2011.w1.tree-frontier-12}} | {{time.designs.scsn-gc2025.w1.tree-frontier-12}} | {{time.designs.scedc-qtm.w1.tree-frontier-12}} | {{time.designs.comcat-global.w1.tree-frontier-12}} | {{time.designs.geonet-nz.w1.tree-frontier-12}} |
| Exhaustive scan, 12 threads | {{time.designs.scsn-hs2011.w1.scan-12}} | {{time.designs.scsn-gc2025.w1.scan-12}} | {{time.designs.scedc-qtm.w1.scan-12}} | {{time.designs.comcat-global.w1.scan-12}} | {{time.designs.geonet-nz.w1.scan-12}} |
| Exhaustive, graphics card | {{time.card.scsn-hs2011.w1}} | {{time.card.scsn-gc2025.w1}} | {{time.card.scedc-qtm.w1}} | {{time.card.comcat-global.w1}} | {{time.card.geonet-nz.w1}} |
Note: ^a^ Estimate: search time of {{sample.queries}} random events, scaled to all the events. ^b^ Single runs; the other times are medians of three runs or, on the graphics card, of five.

<!-- holds: crossover.scedc-qtm-1-threads = crossover.geonet-nz-1-threads --> In the random subsets of QTM and GeoNet (Fig. {{figure.article.growth}} of the article), the tree with frontier was faster than the exhaustive scan with one thread from {{crossover.scedc-qtm-1-threads}} events on in both catalogues, and with 12 threads from {{crossover.scedc-qtm-12-threads}} events on in QTM and from {{crossover.geonet-nz-12-threads}} in GeoNet.

After three attempts, no run of the plans was still above the limits of load that the protocol sets (Online Resource 2, section 7), but {{load.card.above}} of the {{load.card.of}} runs on the graphics card, {{load.repeated.above}} of the {{load.repeated.of}} repeated analyses and {{load.script.above}} of the {{load.script.of}} runs in JavaScript were. As the protocol says, the least disturbed attempt was kept. The card also draws the screen, and most of its runs count as disturbed only because it had some work just before; the five runs of a catalogue differ from their median by at most {{load.card.spread}} %. One of the three runs of the program of @kasahara2016 on the epicentres of its author’s events stayed above the limit too. In JavaScript they are the five short searches in the browser: other processes used {{load.script.least}} to {{load.script.most}} % of the computer, and our count takes everything beyond one thread for another process, also the start of the browser itself.

# The program of Kasahara (2016)

The program of @kasahara2016 (https://github.com/kshramt/trial_kshramt, ZaliapinBen-Zion2013, commit a885880) was run beside the tree when the results of the plans were known (added); @tbl:original gives the times. It uses one thread. We replaced its distance on the ellipsoid by the great-circle arc of the article. The function is ours: it evaluates the haversine formula from the latitudes and longitudes at every call, as the program calls its own library. A version with stored unit vectors, like the one in our programs, could be faster; we did not try it. We timed the search of that program alone, from the moment when the catalogue is in memory until all the parents are known. The time of the tree is that of the whole call, with the preparation of the data and the construction of the index, so that this difference can only harm the tree. Both programs searched epicentres with $d$ = 1.6, $w$ = 1 and no floor. Our version of the strips has a floor of 10 m in @tbl:alltimes; to compare it with the program of its author, we timed it again without one, in the same way as the tree (added; script added/strips_without_floor.py). It gave the parents and the bits of the tree in the five catalogues and took {{original.strips_over_index.smallest}} to {{original.strips_over_index.largest}} times as long, and the program took {{original.over_strips.smallest}} to {{original.over_strips.largest}} times as long as it.

The program is under the licence GPL-3.0 and is not in our repository; the script added/prepare_original.py makes the timed version from its source. It was compiled with GNU C++ 13.1.0 and the options -O3 -march=native, and the unchanged program below with the further option -ffp-contract=off. GeographicLib is under the MIT licence and is not copied either.

Table: The program of Kasahara (2016), our version of its strips and the tree with frontier on the same events, without a floor. Times in seconds, medians of three runs; the strips use one thread {#tbl:original widths=39,18,18,18,16,16,16,17,15}
| Catalogue | Events | Its search | Our strips | Tree, 1 thread | Tree, 12 threads | Ratio, 1 thread | Events compared^a^ | Other parent |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HS2011 | {{original.scsn-hs2011.events}} | {{original.scsn-hs2011.search}} | {{original.scsn-hs2011.strips}} | {{original.scsn-hs2011.index-1}} | {{original.scsn-hs2011.index-12}} | {{original.scsn-hs2011.ratio}} | {{original.scsn-hs2011.compared}} | {{original.scsn-hs2011.different}} |
| GC2025 | {{original.scsn-gc2025.events}} | {{original.scsn-gc2025.search}} | {{original.scsn-gc2025.strips}} | {{original.scsn-gc2025.index-1}} | {{original.scsn-gc2025.index-12}} | {{original.scsn-gc2025.ratio}} | {{original.scsn-gc2025.compared}} | {{original.scsn-gc2025.different}} |
| QTM | {{original.scedc-qtm.events}} | {{original.scedc-qtm.search}} | {{original.scedc-qtm.strips}} | {{original.scedc-qtm.index-1}} | {{original.scedc-qtm.index-12}} | {{original.scedc-qtm.ratio}} | {{original.scedc-qtm.compared}} | {{original.scedc-qtm.different}} |
| ComCat | {{original.comcat-global.events}} | {{original.comcat-global.search}} | {{original.comcat-global.strips}} | {{original.comcat-global.index-1}} | {{original.comcat-global.index-12}} | {{original.comcat-global.ratio}} | {{original.comcat-global.compared}} | {{original.comcat-global.different}} |
| GeoNet | {{original.geonet-nz.events}} | {{original.geonet-nz.search}} | {{original.geonet-nz.strips}} | {{original.geonet-nz.index-1}} | {{original.geonet-nz.index-12}} | {{original.geonet-nz.ratio}} | {{original.geonet-nz.compared}} | {{original.geonet-nz.different}} |
| 1981–2016, epicentres | {{original.author.events}} | {{original.author.search}} | – | {{original.author.index-1}} | {{original.author.index-12}} | {{original.author.ratio}} | {{original.author.compared}} | {{original.author.different}} |
| 1981–2016, with depths | {{original.author-depth.events}} | {{original.author-depth.search}} | – | {{original.author-depth.index-1}} | {{original.author-depth.index-12}} | {{original.author-depth.ratio}} | {{original.author-depth.compared}} | {{original.author-depth.different}}^b^ |
Note: ^a^ Events with a proximity above zero. Among several candidates with a proximity of zero each program chooses by its own rule. ^b^ The program joins the arc and the difference of depth as the sides of a right triangle, ours takes the straight line.

<!-- holds: original.different = 4; original.different.repeated = 4 --> The {{original.different.word}} other parents in the five catalogues are ties: the catalogue holds the parent twice, with the same time, place and magnitude; that program takes the last of the two rows and ours the first. The last two lines are the 500,000 events that the author of the program timed: the last ones with a magnitude in a later version of the catalogue of @hauksson2012, for 1981 to 2016 [@scedc2013], file hs_1981_2016_comb_K4_A.cat_so_SCSN_v2q of https://service.scedc.caltech.edu/ftp/catalogs/hauksson/Socal_DD/, SHA-256 a16fc457b7da15d723f357a50422493df72f57cc681fd3594cf000ed8966ba9c.

The program was also run without any change of its source, linked with GeographicLib 2.8 (https://geographiclib.sourceforge.io), which gives its distances on the ellipsoid WGS84, and with depths, as its author did. The time of the whole process, which reads and writes text too, was {{unchanged.20000.here}}, {{unchanged.40000.here}}, {{unchanged.80000.here}} and {{unchanged.500000.here}} s for the last 20,000, 40,000, 80,000 and 500,000 of these events. The author gives 3.2, 8.5, 22.7 and 334.1 s for another computer. These runs also tell what the shape of the Earth and the depths change in the parents. On the ellipsoid, {{ellipsoid.different}} of {{ellipsoid.compared}} events ({{ellipsoid.share}} %) have another parent than on the sphere, both with depths. Our program gives {{depths.different}} of the same events ({{depths.share}} %) another parent with depths than with epicentres.

# Other weights, pairs examined and memory

@tbl:alltimes gives the times for $w$ = 1. @tbl:other gives those of the two trees and of our version of the strips for $w$ = 0 and for $w$ equal to the b-value of each catalogue, the pairs examined and the memory. These times are single runs, except those of the graphics card, which are medians of five. With $w$ = 0 all the weights are equal and every list holds a single pair, so that the frontier adds nothing: the two trees differ only in the number of events per leaf. The advantage over the strips is smaller too. Our version of them took {{ratio.smallest.w0.strips-as-published}} to {{ratio.largest.w0.strips-as-published}} times as long as the tree with one thread and {{ratio.smallest.w0.strips-as-published-12.against-12}} to {{ratio.largest.w0.strips-as-published-12.against-12}} times with 12, and the improved strips {{ratio.smallest.w0.strips-improved}} to {{ratio.largest.w0.strips-improved}} times with one. The definition, a plain double loop, and the same loop with array operations were timed only on HS2011 with $M$ ≥ 2, where they took {{time.definition.hs2011-m2.definition}} and {{time.definition.hs2011-m2.numpy-rows}} s against {{time.definition.hs2011-m2.tree}} s of the tree with frontier.

Other programs with another formula for the distance can give another parent where two candidates are nearly equal. <!-- holds: array_rows.different = 0; cohorts.published_python.different = 2; cohorts.published_javascript.different = 2 --> The array operations, which use haversines, gave the same parents for the {{counts.m2.floor0.all.events}} events of HS2011 with $M$ ≥ 2. In {{cohorts.number}} catalogues of Mexico and Alaska, each of the two engines of the earlier public version of this project (Python and JavaScript; see “Code availability” in the article) gave another parent to the same two events; there the two candidates have exactly the same proximity.

Table: Other weights, pairs examined and memory {#tbl:other widths=60,22,22,22,22,22}
| Design and measure | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Tree with frontier, $w$ = 0 (s) | {{time.designs.scsn-hs2011.w0.tree-frontier}} | {{time.designs.scsn-gc2025.w0.tree-frontier}} | {{time.designs.scedc-qtm.w0.tree-frontier}} | {{time.designs.comcat-global.w0.tree-frontier}} | {{time.designs.geonet-nz.w0.tree-frontier}} |
| Tree with maxima, $w$ = 0 (s) | {{time.designs.scsn-hs2011.w0.tree-maxima}} | {{time.designs.scsn-gc2025.w0.tree-maxima}} | {{time.designs.scedc-qtm.w0.tree-maxima}} | {{time.designs.comcat-global.w0.tree-maxima}} | {{time.designs.geonet-nz.w0.tree-maxima}} |
| Strips, our version, $w$ = 0 (s) | {{time.designs.scsn-hs2011.w0.strips-as-published}} | {{time.designs.scsn-gc2025.w0.strips-as-published}} | {{time.designs.scedc-qtm.w0.strips-as-published}} | {{time.designs.comcat-global.w0.strips-as-published}} | {{time.designs.geonet-nz.w0.strips-as-published}} |
| Strips, improved, $w$ = 0 (s) | {{time.designs.scsn-hs2011.w0.strips-improved}} | {{time.designs.scsn-gc2025.w0.strips-improved}} | {{time.designs.scedc-qtm.w0.strips-improved}} | {{time.designs.comcat-global.w0.strips-improved}} | {{time.designs.geonet-nz.w0.strips-improved}} |
| Tree with frontier, 12 threads, $w$ = 0 (s) | {{time.designs.scsn-hs2011.w0.tree-frontier-12}} | {{time.designs.scsn-gc2025.w0.tree-frontier-12}} | {{time.designs.scedc-qtm.w0.tree-frontier-12}} | {{time.designs.comcat-global.w0.tree-frontier-12}} | {{time.designs.geonet-nz.w0.tree-frontier-12}} |
| Strips, our version, 12 threads, $w$ = 0 (s) | {{time.designs.scsn-hs2011.w0.strips-as-published-12}} | {{time.designs.scsn-gc2025.w0.strips-as-published-12}} | {{time.designs.scedc-qtm.w0.strips-as-published-12}} | {{time.designs.comcat-global.w0.strips-as-published-12}} | {{time.designs.geonet-nz.w0.strips-as-published-12}} |
| Exhaustive, graphics card, $w$ = 0 (s) | {{time.card.scsn-hs2011.w0}} | {{time.card.scsn-gc2025.w0}} | {{time.card.scedc-qtm.w0}} | {{time.card.comcat-global.w0}} | {{time.card.geonet-nz.w0}} |
| Tree with frontier, $w$ = $b$ (s) | {{time.designs.scsn-hs2011.wb.tree-frontier}} | {{time.designs.scsn-gc2025.wb.tree-frontier}} | {{time.designs.scedc-qtm.wb.tree-frontier}} | {{time.designs.comcat-global.wb.tree-frontier}} | {{time.designs.geonet-nz.wb.tree-frontier}} |
| Tree with maxima, $w$ = $b$ (s) | {{time.designs.scsn-hs2011.wb.tree-maxima}} | {{time.designs.scsn-gc2025.wb.tree-maxima}} | {{time.designs.scedc-qtm.wb.tree-maxima}} | {{time.designs.comcat-global.wb.tree-maxima}} | {{time.designs.geonet-nz.wb.tree-maxima}} |
| Strips, our version, $w$ = $b$ (s) | {{time.designs.scsn-hs2011.wb.strips-as-published}} | {{time.designs.scsn-gc2025.wb.strips-as-published}} | {{time.designs.scedc-qtm.wb.strips-as-published}} | {{time.designs.comcat-global.wb.strips-as-published}} | {{time.designs.geonet-nz.wb.strips-as-published}} |
| Pairs per event, tree with frontier, $w$ = 1 | {{pairs.designs.scsn-hs2011.w1.tree-frontier}} | {{pairs.designs.scsn-gc2025.w1.tree-frontier}} | {{pairs.designs.scedc-qtm.w1.tree-frontier}} | {{pairs.designs.comcat-global.w1.tree-frontier}} | {{pairs.designs.geonet-nz.w1.tree-frontier}} |
| Pairs per event, strips, $w$ = 1 | {{pairs.designs.scsn-hs2011.w1.strips-as-published}} | {{pairs.designs.scsn-gc2025.w1.strips-as-published}} | {{pairs.designs.scedc-qtm.w1.strips-as-published}} | {{pairs.designs.comcat-global.w1.strips-as-published}} | {{pairs.designs.geonet-nz.w1.strips-as-published}} |
| Memory, tree with frontier (MB) | {{memory.scsn-hs2011.tree-frontier-1}} | {{memory.scsn-gc2025.tree-frontier-1}} | {{memory.scedc-qtm.tree-frontier-1}} | {{memory.comcat-global.tree-frontier-1}} | {{memory.geonet-nz.tree-frontier-1}} |
| Memory, strips (MB) | {{memory.scsn-hs2011.strips-as-published-1}} | {{memory.scsn-gc2025.strips-as-published-1}} | {{memory.scedc-qtm.strips-as-published-1}} | {{memory.comcat-global.strips-as-published-1}} | {{memory.geonet-nz.strips-as-published-1}} |

# Adverse cases, poorer bounds and threads

The protocol promises the times of ten cases that work against the bounds, whatever they are. @tbl:adverse gives them. <!-- holds: adverse.different = 0; ratio.smallest.adverse.strips > 2 --> In all of them every design gave the parents of the scan. In the {{adverse.timed}} cases where the strips were timed too, they took at least {{ratio.smallest.adverse.strips}} times as long as the tree with frontier. Without a floor and with all the events at one epicentre every proximity is zero, and the strips, which do not stop at a tie, read all the pairs.

Table: Adverse cases: total time of the search in seconds, with one thread except for the scan. Single runs, $w$ = 1, $d$ = 1.6 and a floor of 10 m unless stated {#tbl:adverse widths=54,20,20,20,20,18,18}
| Case | Events | Tree with frontier | Tree with maxima | Forest with frontier | Strips, our version | Scan, 12 threads |
|---|---:|---:|---:|---:|---:|---:|
| Synthetic, magnitudes that decrease with time | 200,000 | {{time.adverse.decreasing-magnitudes.tree-frontier}} | {{time.adverse.decreasing-magnitudes.tree-maxima}} | {{time.adverse.decreasing-magnitudes.forest}} | {{time.adverse.decreasing-magnitudes.strips}} | {{time.adverse.decreasing-magnitudes.scan}} |
| Synthetic, random^a^ | 200,000 | {{time.adverse.random-catalogue-w1.tree-frontier}} | {{time.adverse.random-catalogue-w1.tree-maxima}} | {{time.adverse.random-catalogue-w1.forest}} | {{time.adverse.random-catalogue-w1.strips}} | {{time.adverse.random-catalogue-w1.scan}} |
| The same, $w$ = 0^b^ | 200,000 | {{time.adverse.random-catalogue-w0.tree-frontier}} | {{time.adverse.random-catalogue-w0.tree-maxima}} | {{time.adverse.random-catalogue-w0.forest}} | {{time.adverse.random-catalogue-w0.strips}} | {{time.adverse.random-catalogue-w0.scan}} |
| Synthetic, all events at one epicentre | 200,000 | {{time.adverse.one-epicentre.tree-frontier}} | {{time.adverse.one-epicentre.tree-maxima}} | {{time.adverse.one-epicentre.forest}} | {{time.adverse.one-epicentre.strips}} | {{time.adverse.one-epicentre.scan}} |
| The same without a floor | 200,000 | {{time.adverse.one-epicentre-no-floor.tree-frontier}} | {{time.adverse.one-epicentre-no-floor.tree-maxima}} | {{time.adverse.one-epicentre-no-floor.forest}} | {{time.adverse.one-epicentre-no-floor.strips}} | {{time.adverse.one-epicentre-no-floor.scan}} |
| HS2011, $w$ = 2 | {{events.scsn-hs2011}} | {{time.adverse.heavy-weight.tree-frontier}} | {{time.adverse.heavy-weight.tree-maxima}} | {{time.adverse.heavy-weight.forest}} | {{time.adverse.heavy-weight.strips}} | {{time.adverse.heavy-weight.scan}} |
| HS2011, $d$ = 1 | {{events.scsn-hs2011}} | {{time.adverse.small-d.tree-frontier}} | {{time.adverse.small-d.tree-maxima}} | {{time.adverse.small-d.forest}} | {{time.adverse.small-d.strips}} | {{time.adverse.small-d.scan}} |
| HS2011, $d$ = 3 | {{events.scsn-hs2011}} | {{time.adverse.large-d.tree-frontier}} | {{time.adverse.large-d.tree-maxima}} | {{time.adverse.large-d.forest}} | {{time.adverse.large-d.strips}} | {{time.adverse.large-d.scan}} |
| HS2011, straight line with depth, $d$ = 2.6 | {{events.scsn-hs2011}} | {{time.adverse.hypocentral.tree-frontier}} | {{time.adverse.hypocentral.tree-maxima}} | – | – | {{time.adverse.hypocentral.scan}} |
| QTM without a floor | {{events.scedc-qtm}} | {{time.adverse.qtm-no-floor.tree-frontier}} | {{time.adverse.qtm-no-floor.tree-maxima}} | {{time.adverse.qtm-no-floor.forest}} | {{time.adverse.qtm-no-floor.strips}} | {{time.adverse.qtm-no-floor.scan}} |
Note: ^a^ The same events at uniform random times, with the epicentres and the magnitudes in a random order. ^b^ The forest has maxima here, because with equal weights the frontier adds nothing. A dash: our strips and forest search only epicentres.

The tree bounds place, time and magnitude of a group together. @tbl:poorer shows what remains when the bound of a group leaves out one of them and takes instead the most recent time or the smallest weight of the whole catalogue. Without the magnitude, without the time or without both, the search takes many times as long.

Table: Total time of the tree with poorer bounds, one thread, in seconds {#tbl:poorer widths=60,22,22,22,22,22}
| What the bound of a group uses | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Place, time and magnitude (main design) | {{time.ablation.scsn-hs2011.cap4}} | {{time.ablation.scsn-gc2025.cap4}} | {{time.ablation.scedc-qtm.cap4}} | {{time.ablation.comcat-global.cap4}} | {{time.ablation.geonet-nz.cap4}} |
| Place and time^a^ | {{time.ablation.scsn-hs2011.space-time}} | {{time.ablation.scsn-gc2025.space-time}} | {{time.ablation.scedc-qtm.space-time}} | {{time.ablation.comcat-global.space-time}} | {{time.ablation.geonet-nz.space-time}} |
| Place and magnitude^a^ | {{time.ablation.scsn-hs2011.space-magnitude}} | {{time.ablation.scsn-gc2025.space-magnitude}} | {{time.ablation.scedc-qtm.space-magnitude}} | {{time.ablation.comcat-global.space-magnitude}} | {{time.ablation.geonet-nz.space-magnitude}} |
| Place^a^ | {{time.ablation.scsn-hs2011.space}} | {{time.ablation.scsn-gc2025.space}} | {{time.ablation.scedc-qtm.space}} | {{time.ablation.comcat-global.space}} | {{time.ablation.geonet-nz.space}} |
Note: ^a^ Estimates from single runs: search time of {{sample.queries}} random events, scaled to all the events.

@tbl:threads gives the time of the tree with 1 to 12 threads, on a processor with six cores that run two threads each. One thread builds every index, and only the search is shared. This is a handicap for the forest, whose blocks could be built at the same time. On the development catalogues and with 12 threads, a forest built in that way was as fast as the tree or somewhat faster: the tree took 0.95 to 1.35 times as long (Online Resource 2, section 5). The script of that test is not in the repository, and that variant was not measured on the five catalogues.

Table: Total time of the tree with frontier by number of threads, in seconds, medians of three runs {#tbl:threads widths=30,22,22,22,22,22,22}
| Catalogue | 1 | 2 | 3 | 4 | 6 | 12 |
|---|---:|---:|---:|---:|---:|---:|
| GC2025 | {{time.scaling.scsn-gc2025.threads1.tree}} | {{time.scaling.scsn-gc2025.threads2.tree}} | {{time.scaling.scsn-gc2025.threads3.tree}} | {{time.scaling.scsn-gc2025.threads4.tree}} | {{time.scaling.scsn-gc2025.threads6.tree}} | {{time.scaling.scsn-gc2025.threads12.tree}} |
| QTM | {{time.scaling.scedc-qtm.threads1.tree}} | {{time.scaling.scedc-qtm.threads2.tree}} | {{time.scaling.scedc-qtm.threads3.tree}} | {{time.scaling.scedc-qtm.threads4.tree}} | {{time.scaling.scedc-qtm.threads6.tree}} | {{time.scaling.scedc-qtm.threads12.tree}} |

# Capacity of the lists

@fig:capacity shows what the capacity of the lists changes in the same tree.

![Effect of the capacity of the lists. (a) Total time. (b) Events examined. Both relative to a list of one pair, that is, to the latest time and the least stored weight](capacity.png){#fig:capacity width=170}

# Repeated searches

@tbl:repeated gives the times of two analyses that repeat the search. The first is the grid of 20 values of $w$ and 20 of $d$ with which @zaliapin2013a tested the stability of the clusters, there on a synthetic catalogue of 29,671 events. The second is the search part of the declustering of @zaliapin2020, with $w$ = 0 and {{repeated.randomised.random}} random catalogues of {{repeated.randomised.background}} events. Each search includes the construction of its own index. <!-- holds: repeated.grid-strips-all-threads.ratio < 1.11; repeated.grid-strips-1-thread.ratio > 2 --> In the grid the strips took {{repeated.grid-strips-1-thread.ratio}} times as long as the tree with one thread ({{repeated.grid-strips-1-thread}} s), and as long as the tree with 12 threads: a difference below a factor of 1.1 is not interpreted. The advantage of the tree grows with the number of events and shrinks with the number of threads.

Table: Analyses that repeat the search, catalogue HS2011. Sum of the times of all the searches, in seconds {#tbl:repeated widths=48,18,16,22,22,22,22}
| Analysis | Events | Searches | Tree, 1 thread | Tree, 12 threads | Strips, 12 threads | Scan, 12 threads |
|---|---:|---:|---:|---:|---:|---:|
| Grid of $w$ and $d$, $M$ ≥ 2 | {{repeated.grid.events}} | {{repeated.grid-index-1-thread.searches}} | {{repeated.grid-index-1-thread}} | {{repeated.grid-index-all-threads}} | {{repeated.grid-strips-all-threads}} | {{repeated.grid-scan-all-threads}} |
| Random catalogues, $w$ = 0 | {{repeated.randomised.events}} | {{repeated.randomised-index-1-thread.searches}} | {{repeated.randomised-index-1-thread}} | {{repeated.randomised-index-all-threads}} | –^a^ | {{repeated.randomised-scan-all-threads}} |
Note: ^a^ Our implementation of the strips searches only the events of its own catalogue, and here the queries are other events.

# The search in JavaScript

@tbl:browser gives the times of the JavaScript engine, which uses one thread. In Node and in the browser, its parents and proximities are those of its own exhaustive evaluation, bit by bit, on the two catalogues where that was computed (Mexico, $M$ ≥ 3.5, and HS2011, $M$ ≥ 2). Python and JavaScript can differ in the last bits of the arcsine and the power, and then in the parent if two candidates are nearly equal; the last column counts these events.

Table: JavaScript engine, median time of five searches in seconds {#tbl:browser widths=50,24,24,24,48}
| Catalogue | Events | Node | Browser | Parents that differ from those of Python |
|---|---:|---:|---:|---:|
| Mexico, $M$ ≥ 3.5 | {{events.ssn-m35}} | {{script.node-ssn-m35-index}} | {{script.browser-ssn-m35-index}} | {{script.node-ssn-m35-index.different}} |
| HS2011, $M$ ≥ 2 | {{counts.m2.floor0.all.events}} | {{script.node-scsn-hs2011-m2-index}} | {{script.browser-scsn-hs2011-m2-index}} | {{script.node-scsn-hs2011-m2-index.different}} |
| ComCat | {{events.comcat-global}} | {{script.node-comcat-global-index}} | {{script.browser-comcat-global-index}} | {{script.node-comcat-global-index.different}} |
| HS2011 | {{events.scsn-hs2011}} | {{script.node-scsn-hs2011-index}} | {{script.browser-scsn-hs2011-index}} | {{script.node-scsn-hs2011-index.different}} |
| GC2025 | {{events.scsn-gc2025}} | {{script.node-scsn-gc2025-index}} | {{script.browser-scsn-gc2025-index}} | {{script.node-scsn-gc2025-index.different}} |

# The web observatory

The project’s web observatory (https://gabrielhuav.github.io/Seismic_Data_Geosciences/) displays compact catalogue files. For GeoNet, the browser filters magnitudes rounded to four decimal places and depths rounded to the nearest metre. Counts at a cutoff can therefore differ from counts obtained with the source values used in the experiments. We built the browser demonstration *Parents and families* for four North American catalogues (two USGS selections, NRCan and SSN), one at a time. It compares the unrestricted JavaScript index with a search limited in distance and time and shows changes in parents, strong links and families (@fig:observatory/c and @fig:observatory/d). In the {{demo.ssn-mx-historical.events}} events of $M$ ≥ 3.5 that the catalogue of Mexico has from 1900 to 2026 (Table {{table.article.data}} of the article lists only the part of 2016 to 2025), limits of 100 km and 365 days change the parent of {{demo.ssn-mx-historical.parents.share}} % of the events and break {{demo.ssn-mx-historical.families_broken.share}} % of the families, which means that their events no longer form exactly one family. The protocols use no results from this demonstration.

# Published counts

@tbl:counts compares the counts of clusters and event types of @zaliapin2013a with those obtained from the exact parents of the same catalogue, for $M$ ≥ 2, $w$ = 1, $d$ = 1.6 and a threshold of $10^{-5}$. In the whole comparison, which includes the event types by class of magnitude and the sequences that the two articles describe, {{counts.m2.floor0.equal}} of the {{counts.m2.floor0.compared}} published numbers for $M$ ≥ 2 are equal to ours. The others differ by at most {{counts.m2.floor0.apart.second}} %, except the average leaf depth of the Landers sequence ({{counts.m2.floor0.Landers.mean_leaf_depth.published}} published, {{counts.m2.floor0.Landers.mean_leaf_depth}} here): the mean number of strong links between the first event of a family and those of its events that are the parent of no other. For $M$ ≥ 3 and $M$ ≥ 4 they are {{counts.m3.floor0.equal}} of {{counts.m3.floor0.compared}} and {{counts.m4.floor0.equal}} of {{counts.m4.floor0.compared}}.

Table: Published counts and counts from the exact parents, southern California, $M$ ≥ 2 {#tbl:counts widths=56,38,38,38}
| Count | Published | Exact parents, no floor | Exact parents, floor of 10 m |
|---|---:|---:|---:|
| Events | {{counts.m2.floor0.all.events.published}} | {{counts.m2.floor0.all.events}} | {{counts.m2.floor10.all.events}} |
| Singles | {{counts.m2.floor0.all.single.published}} | {{counts.m2.floor0.all.single}} | {{counts.m2.floor10.all.single}} |
| Families | {{counts.m2.floor0.all.mainshock.published}} | {{counts.m2.floor0.all.mainshock}} | {{counts.m2.floor10.all.mainshock}} |
| Aftershocks | {{counts.m2.floor0.all.aftershock.published}} | {{counts.m2.floor0.all.aftershock}} | {{counts.m2.floor10.all.aftershock}} |
| Foreshocks | {{counts.m2.floor0.all.foreshock.published}} | {{counts.m2.floor0.all.foreshock}} | {{counts.m2.floor10.all.foreshock}} |
| Families of 10 or more events, mainshock below 7 | {{counts.m2.floor0.all.families_of_10_below_7.published}} | {{counts.m2.floor0.all.families_of_10_below_7}} | {{counts.m2.floor10.all.families_of_10_below_7}} |

![The web observatory. (a) ComCat, 1980–2025, as returned by the query for $M$ ≥ 4 (Table {{table.article.data}} of the article, note a). Cells are about 180 km wide at the centre and narrower towards the poles. Dashed lines mark plate boundaries [@bird2003] and thin lines mark coasts and borders. The projection excludes latitudes beyond 85.05° north or south. (b) GC2025: events of $M$ ≥ 1.5 around Ridgecrest, California, from 4 July to 31 December 2019, in the area inside the frame; size of the circles: magnitude; colour: depth, which neither definition of the parent uses here. (c, d) The tool *Parents and families* with the catalogue of Mexico [@ssn2026], $M$ ≥ 3.5, 1900–2026, for $w$ = 1, $d$ = 1.6, a floor of 10 m and limits of 100 km and one year. (c) Distance and time to the parent of the complete search, for the {{demo.ssn-mx-historical.with_parent}} events that have an earlier one; the frame marks the limits, the hatched area is what they leave out, and the lowest row holds the distances of at most 10 m. (d) Number of events in steps of 0.2 of the logarithm of the proximity to the parent, in the complete search and in the one with both limits; the dashed vertical line is the threshold between strong and weak links, fitted to the complete search without a floor. Screen captures of the observatory, put together with Pillow 10.0.0. Base map: Natural Earth](observatory.png){#fig:observatory width=156}

# What a study with the nearest neighbour should report

Two programs that compare all the pairs without error can still disagree, because the definition leaves points open. We suggest that a study report seven choices:

1. the formula of the distance, with the radius of the sphere;
2. the least distance, if there is one;
3. the treatment of events at the same time and of events with the same epicentre;
4. the rule for equal proximities;
5. any rule that leaves out earlier events;
6. the threshold between strong and weak links, and how it was obtained;
7. which of several equally large events of a family is the mainshock.

# Use of language models

Anthropic Claude (Claude Code, mainly the model Claude Opus 5.6) was used, on the instructions of the authors, to search the literature, to design the index and write its proof, to write and test the programs, to propose and run experiments, and to draft the protocols and the text. OpenAI Codex helped to build the earlier public version of the project. In December 2026 two assistants of other companies checked the method: Google Gemini (models Gemini 4 Neon and Gemini 4 Helium, in the application Antigravity) and OpenAI GPT (model GPT-6.3 Astra, in the application ChatGPT). Each one first wrote its own programs from the two definitions, without seeing ours; on a synthetic catalogue of 2000 events they gave the same parents and, to six decimals, the same values of the triggering model. Each one then reviewed our programs. Google Gemini also searched twice for earlier work, and what it found was checked against the sources. Both also commented on a draft of this article and its online resources, as reviewers would. The initial comments were checked with Anthropic Claude against the results, sources and journal guidelines. Eric Abraham Hurtado-Aviles reviewed the proof with OpenAI ChatGPT (GPT-6.3 Astra).

Gabriel Hurtado Avilés used OpenAI ChatGPT (GPT-6.3 Astra) to examine the revised proof and the observatory. Its independent synthetic tests used a different table and filter. OpenAI Codex (GPT-6) compared the proposed changes with the Python and JavaScript implementations, ran the numerical checks, traced GeoNet data from source files to analysis and display, and assisted with revisions and document checks. No image was made with a generative model.

# Checks after the reviews of the programs and the proof

Neither of the two initial reviews found a wrong parent under the assumptions of the proof, but they built small artificial catalogues in which the programs of the audit do not do exactly what their description says. We looked at what this changes in the {{review.audits}} runs of the audit (added; file results/added/code_review.json). The fit of the threshold adds the square of the width of a bin to every variance instead of using it as the least one; done as described, no threshold moves by more than {{review.threshold.moved}} in $\log_{10} \eta_0$, and {{review.links.word}} link of all the runs lies between the two thresholds. A distance of exactly 20 km, a lag of exactly the travel time and the last microsecond of a horizon are treated otherwise than described; done as described, every count of the audit is the same. No event lies at a pole or has a longitude beyond 180°, where equal places could have unequal coordinates.

The earlier review of the proof showed that an earlier text of it was not precise on some points, among them the filter of the scan and the points that make the boxes when depths are given. Online Resource 1 is the corrected text. The examples of that review, and many random cases near them, were run in the programs themselves (added; file results/added/proof_review.json). These checks agreed with the reference. The independent synthetic tests of the revised proof do not establish the theorem or test the project’s implementation. <!-- holds: review.same_counts = 1; review.coordinates = 0; review.links = 1 -->

# Sources of the rules and conventions

@tbl:sources names the program or article from which each rule or convention was taken; @fig:conventions shows what the conventions change. We read the source code in December 2026, at the versions given. For this table we ran none of the programs; that of @kasahara2016 was run only for @tbl:original. Only the rule was reproduced: radius, formula of the distance and precision are ours. The addresses are at https://github.com/, followed by the name of the repository.

Table: Rules that leave out candidates and conventions for the open points of the definition, with their sources {#tbl:sources widths=34,66,70}
| Name | What it does | Source: article, or file, repository and version |
|---|---|---|
| *Rules* | | |
| horizon | keeps event $j$ only if $t_i \le t_j$ + 50 s × $10^{1.4 M_j}$ | [@bountzis2026]; PolyzoisB/SBI-ETAS, 37f65db, there only for $M$ ≥ 3.5 |
| previous 5000 | keeps the 5000 events before the event | nn_compute.py, YijianZhou/Cluster-Level-Seismicity-Characterization, cbe3656 |
| 500 km | distance below 500 km | clustering.py, tgoebel/clustering-analysis, 20cf9e3 |
| 20 km | distance up to 20 km | nnd_parameters.m, rshcherb/GNND_Hawkes, f87da41, in the example of a mine |
| 20 years | lag up to 20 years of 365 days | example of dttrugman/StatSei.jl, 0df19c7, where the default is 100 years |
| parent not smaller | the parent is at least as large as the event: another definition | Cluster_Detection.m, usgs/CatStat, e474632 |
| travel time | distance below 6 km/s times the lag: another definition | [@gu2013; @moradpour2014] |
| *Conventions* | | |
| oldest | a proximity of zero is allowed; the first of equal ones is the parent | the most frequent convention of the programs that we read; the others are compared with it |
| latest | the same, but the last of equal ones | [@kasahara2016], inside a strip; PolyzoisB/SusClust, eb45d9c |
| skipped | events with the same epicentre are no candidates | usgs/CatStat; rshcherb/GNND_Hawkes; keurfonluu/bruces, d62b9fa |
| coincident at 0.1 m | events with the same epicentre are taken as 0.1 m apart | [@bayliss2019]; kirstybayliss/cluster-func, f13548e |
| coincident at 10 m | the same, 10 m apart | PolyzoisB/SBI-ETAS; PolyzoisB/SusClust |
| coincident at 10 m, 1 s added | the same, with 1 s added to every lag, so that events at the same time are candidates | PolyzoisB/SBI-ETAS |
| floor 1 m | every distance is at least 1 m | rabinder123/GTCML, 74fde3c; bp_add_1.m, dttrugman/Nearest_Neighbor_Declustering, 4b843bd |
| floor 10 m | every distance is at least 10 m | this article |
| floor 100 m | every distance is at least 100 m | [@baiesi2004], without their least lag of 180 s |
| noise 1e-5 degrees | normal noise of $10^{-5}$ degrees is added to the coordinates | dttrugman/StatSei.jl |

The protocol judges {{conventions.judged}} of the conventions: latest, skipped, coincident at 0.1 m and at 10 m, and the floor of 1 m. They changed the type of up to {{conventions.types.scedc-qtm}} % of the events in QTM, where most events share their epicentre with another one, and of up to {{conventions.types.but.scedc-qtm}} % in the other catalogues, if each convention has the threshold fitted to its own result. <!-- holds: conventions.types.scedc-qtm = conventions.types.most --> With the threshold of the reference for all of them, the largest changes are {{conventions.types.reference_threshold.scedc-qtm}} and {{conventions.types.reference_threshold.but.scedc-qtm}} %.

![Changes made by the conventions for the open points of the definition, in per cent, relative to the convention *oldest*, for $w$ = 1, $d$ = 1.6 and all the events of each catalogue. Each convention has the threshold fitted to its own result. (a) Strong links with another parent. (b) Events of another type. (c) Families of ten or more events whose average leaf depth changes by more than 0.5. Darker cells mean larger changes](conventions.png){#fig:conventions width=170}
