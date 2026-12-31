Resource: 5 Complete results of the limits in the triggering model

# How to read the tables

*Share* is the background share in per cent. *Change* is the relative change of the background share against the complete fit of the same catalogue, in per cent. A limit is *matched* if the integral of the law covers the region of the pairs that are kept, and *whole* if the integral covers everything. *Same*: events that keep their most probable origin (background or a given parent), in per cent. *Lost*: share of the expected direct aftershocks that lie beyond the limit, in per cent, according to the complete law. *Own*: the same according to the limited law. *Predicted*: change that Eq. 5 of the article gives. *Shapes*: change when only one factor on the background and one on the triggering are fitted again. *Restored* gives the percentage change from the complete background share to the residual $1-\sum_j N_j(\infty,\infty)/n$ for the fitted parameters of the limited law, extended without refitting. This count balance can be negative if the expected offspring exceed the observed events. It is not a fitted probability. *Gain*: log-likelihood minus that of the complete fit; a dash where the fit does not maximize the likelihood of a law. *Pairs*: pairs kept, in per cent of all. Lengths are subsurface rupture lengths, log10 L = 0.59 M − 2.44. The protocol (Online Resource 3) defines every quantity. An asterisk marks a fit that did not converge or that touched the edge of the range allowed for a constant. The ranges are −12 to 9 for $\ln k_0$ ($k_0$ per day), −2 to 6 for $\alpha$, −14 to 4 for $\ln c$ ($c$ in days), 0.3 to 3 for $p$, −9 to 8 for $\ln D$ ($D$ in km), −2 to 3 for $\gamma$ and −4 to 3 for $\ln q$. The distance limit for HIST-PPM is 2 × (1.67 × $10^{0.5M - 2}$ + 33.3) km.

For later events, *gain* without scaling (G) uses fitted conditional intensities and their integrals along the observed history. Each new event can trigger others during the scoring period. The number after ± on a gain is its *dispersion*, the sample standard deviation of the 20 block gains times the square root of 20. The protocol and the programs call it error. A gain is *below the band* if it is less than minus twice its dispersion, *above the band* if it is more than twice the dispersion, and *within the band* otherwise. The band describes the scores. It has no calibrated error rate, and a position is no decision on whether triggering ends at the limit. The protocol, its programs and the archived files say reject, prefer and undecided for the three positions. Throughout these tables, *scaled*, *by place and time* and the second number in a pair of counts below the band refer to the retrospective sum of normalized event log ratios (S), unless F is specified. F also subtracts the difference of the rescaled integrals in each block. Only G uses the originally fitted rates without normalizing to the observed total. All three scores are defined below.

On an observed catalogue a change is not an error: nobody knows the true share, and the complete fit is only the reference. The names of some rules in the first table speak of harm; they are the names that the frozen program gives them.

@tbl:verdicts gives the rules of the protocol, @tbl:choices the choice of the background, @tbl:complete the complete fits and @tbl:constants the constants of the main fits with a limit. Tables S5 to S19 give the limits, first at the main magnitude threshold of every catalogue and then at the other two. @tbl:sizes gives the shares lost by magnitude of the source, @tbl:backgrounds the other backgrounds, @tbl:later the later events and @tbl:others the other changes. @tbl:synthetic is on the synthetic catalogues, and @tbl:errors on the errors of the share in them. The calculations that were added after the results were known follow. @tbl:chosen gives the choice of the background in the synthetic catalogues, and @tbl:compared the same limit in them and in the observed ones. Laws that end at each lag or distance are in @tbl:ends-later for the later events, in @tbl:ends-place by place and time only, in @tbl:ends for the whole catalogues, and in @tbl:ends-known-endless and @tbl:ends-known-ends for synthetic ones. @tbl:parts, @tbl:terms, @tbl:blocks and @tbl:worst give the later events in more detail, @tbl:finer finer backgrounds, @tbl:forms other forms of the model and @tbl:chance the effect of chance. @tbl:control says how often a true end falls below the band of the later-event score, and @tbl:control-endless how often a false one does; the former is repeated in @tbl:control-more for ComCat with 100 catalogues, in @tbl:control-local for backgrounds that change in time and in @tbl:control-patches for backgrounds that are finer than those of the fits, whose width is judged in @tbl:closeness. @tbl:scales gives the fits a second, finer scale, @tbl:learned lets the background learn from the later events, @tbl:learned-synthetic does the same in synthetic catalogues, and @tbl:fitted compares the same laws on the events of the fit. @tbl:before counts the events after large ones and before them by lag, @tbl:before-largest does so for the largest ones, @tbl:before-distance by distance and @tbl:before-choices with other choices. @tbl:old asks whether the magnitude of an old event counts as much as that of a recent one, @tbl:old-synthetic asks the same of synthetic catalogues, @tbl:old-parts repeats it in parts of the observed ones and with other backgrounds, and @tbl:growing lets $p$ grow with the magnitude. @tbl:windows leaves out the days after large events, @tbl:region cuts the integrals at the borders of the regions, @tbl:halves divides every catalogue into two parts, and @tbl:first and @tbl:first-ends keep the first event of every epicentre. @tbl:strict is on the stricter version of QTM, @tbl:both gives the nearest neighbour the same limits, and @tbl:checks looks at the arithmetic again. @tbl:programs lists the programs that we read. @tbl:score-grid and @tbl:score-changes compare the dispersions of scaled gains, and @tbl:dependence gives the cost of the count and four ways to treat the dependence between blocks. @tbl:calibration-scores, @tbl:calibration-bias and @tbl:calibration-sources are on the synthetic catalogues of 28 December 2026, drawn under two laws, and @tbl:regional-events repeats the main results of HS2011 without the events that its authors code as regional. The next sections describe the later events, the simulations and the fitting procedure, with an example in @tbl:example and the turns of a fit in @tbl:turns. @tbl:geonet-sensitivity tests the sensitivity of the GeoNet fits to geographical coverage and event type. @tbl:zones locates the losses, @tbl:zone-refits repeats the fits after geographical exclusions and @tbl:duration compares the spans of blocks and gives scores with equal durations.

# Tables

Table: Rules of the protocol: whether each one is supported and holds in each catalogue. A question mark: a fit that did not converge or touched the edge of a range, so that the rule cannot be evaluated {#tbl:verdicts widths=78,21,15,15,15,15,15}
| Rule | Supported | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|---:|
| R1 time matters more than distance | yes | yes | yes | yes | yes | yes |
| R2 100 km hardly matter | yes | yes | yes | no | yes | yes |
| R3 an integral that ignores the limit does more harm and hides a part of it | yes | yes | yes | no | yes | yes |
| R4a the change by 300 days can be told from the complete fit | yes | yes | yes | no | yes | yes |
| R4b bounded change in background share at 100 km | yes | yes | yes | no | yes | yes |
| R5a later events reject 300 days | yes | yes | yes | yes | yes | yes |
| R5b later events do not reject 100 km | no | yes | yes | yes | no | yes |
| R6a where the law has no end, 300 days go farther from the truth | yes | yes | yes | yes | yes | yes |
| R6b the change by 300 days is larger where the law has no end | yes | yes | yes | yes | yes | yes |
| R6c a background that is too smooth makes a harmless limit look harmful | no | yes | yes | yes | yes | no |
| R6d where the law ends, the complete fit is nearly as good as the one that ends there | no | no | no | yes | no | no |
| R7 the harm of 100 lengths grows with more small events | yes | yes | yes | yes | yes | yes |
| R8 with an even background 100 lengths matter | yes | yes | yes | yes | yes | yes |
| R9 the smoother the background, the more 300 days matter | yes | yes | yes | yes | yes | yes |
| R10 the most probable parents hardly notice | no | yes | yes | no | no | yes |
Note: In QTM, R2 fails with 20 neighbours (−3.0 %, where 2 % are allowed); R3 with 1000 days and the whole integral, where the share lost according to the limited fit is 0.83 of that according to the complete fit, and the rule asks for less than 0.75; R4a with 6 of the eight backgrounds, because there the change is 0.44 to 0.46 times the predicted one instead of 0.5 to 1.5; and R4b, because 100 km change the share by −1.2 %, more than half of the 1.7 % predicted.
Note: In ComCat, R5b fails because the later events give the law that ends at 100 km −193 ± 85 units. In GeoNet, R6c fails because 300 days raise the share by 10.5 % with the right background and by 11.9 % with one that is too smooth. R6d compares the error of the complete fit with that of the fit with both limits where the law ends: the difference with the fine and with the smooth background is HS2011 +3.1 and +5.6; GC2025 +5.1 and +5.6; QTM −0.6 and −0.3; ComCat +0.7 and +3.6; GeoNet +8.1 and +9.1 % of the share, where 3 % are allowed.
Note: R10 allows the part of right origins to fall by three percentage points with 300 days; with the smooth background it falls by 4.1 in ComCat and by 3.01 in QTM. In GeoNet, R8 holds only in form: with the uniform background the share is so small that a small change is a large percentage.
Note: R4b asks whether the absolute relative change at 100 km is at most the larger of 0.5 % and half the absolute relative change predicted by Eq. 5 of the article. The protocol and result file give this rule a mechanistic label. It checks a bound on the net change in the background share. It does not count reassignments to other parents.

Table: Choice of the background. Log-likelihood of the events between 50 and 70 % of the time, minus that of the version chosen, for fits to the first half of the time. A version is named by the neighbour that gives the width of the Gaussians and by their least width {#tbl:choices widths=50,24,24,24,24,24}
| Background | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| 5th neighbour, 0.25 km | −32 | −73 | 0 | −195 | −233 |
| 5th neighbour, 1 km | −9 | −14 | −38 | −193 | −197 |
| 5th neighbour, 2 km | 0 | 0 | −173 | −189 | −114 |
| 3rd neighbour, 5 km | −126 | −88 | −423 | 0 | −23 |
| 5th neighbour, 5 km | −133 | −93 | −429 | −180 | 0 |
| 10th neighbour, 5 km | −148 | −107 | −458 | −732 | −3 |
| 20th neighbour, 5 km | −202 | −142 | −512 | −1229 | −41 |
| 40th neighbour, 5 km | −294 | −209 | −588 | −1487 | −147 |
| same everywhere | −938 | −708 | −1274 | −2263 | −1620 |

Table: Complete fits. The last two columns give the direct aftershocks expected per event within 300 and 3650 days. The last row is the largest fit {#tbl:complete widths=31,15,11,12,14,10,13.5,11.5,13,9.5,9.5,10.5,12}
| Catalogue | Events | Left out | Share | $k_0$ (1/day) | $\alpha$ | $c$ (days) | $p$ | $D$ (km) | $\gamma$ | $q$ | 300 d | 3650 d |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HS2011, $M$ ≥ 3 | 12,104 | 1 | 26.3 | 7.245 | 1.20 | 0.0062 | 1.084 | 0.315 | 0.59 | 0.45 | 0.66 | 0.74 |
| HS2011, $M$ ≥ 2.5 | 39,730 | 11 | 22.8 | 6.905 | 1.10 | 0.0071 | 1.074 | 0.149 | 0.67 | 0.37 | 0.68 | 0.77 |
| HS2011, $M$ ≥ 2 | 111,942 | 39 | 20.0 | 6.831 | 1.03 | 0.0067 | 1.054 | 0.0646 | 0.83 | 0.34 | 0.69 | 0.80 |
| GC2025, $M$ ≥ 3 | 13,467 | 10 | 24.8 | 11.01 | 1.28 | 0.0040 | 1.093 | 0.190 | 0.79 | 0.49 | 0.66 | 0.74 |
| GC2025, $M$ ≥ 2.5 | 44,660 | 56 | 20.9 | 9.321 | 1.15 | 0.0052 | 1.080 | 0.0992 | 0.79 | 0.41 | 0.68 | 0.77 |
| GC2025, $M$ ≥ 2 | 129,876 | 280 | 18.4 | 8.251 | 1.10 | 0.0055 | 1.063 | 0.0544 | 0.82 | 0.39 | 0.69 | 0.79 |
| QTM, $M$ ≥ 2 | 24,882 | 3307 | 25.4 | 16.96 | 1.15 | 0.0019 | 1.037 | 0.0844 | 0.70 | 0.37 | 0.66 | 0.77 |
| QTM, $M$ ≥ 1.5 | 58,459 | 11,540 | 27.6 | 24.30 | 0.98 | 0.0013 | 1.033 | 0.0480 | 0.74 | 0.37 | 0.65 | 0.75 |
| QTM, $M$ ≥ 1 | 137,263 | 38,076 | 28.6 | 38.90 | 0.74 | 0.0009 | 1.027 | 0.0331 | 0.70 | 0.40 | 0.64 | 0.74 |
| ComCat, $M$ ≥ 5.5 | 17,578 | 3 | 64.7 | 1.622 | 1.65 | 0.0118 | 1.116 | 10.9 | 0.72 | 1.35 | 0.31 | 0.35 |
| ComCat, $M$ ≥ 5 | 61,556 | 25 | 54.7 | 2.680 | 1.44 | 0.0117 | 1.122 | 9.79 | 0.48 | 1.07 | 0.40 | 0.45 |
| ComCat, $M$ ≥ 4.6 | 165,897 | 57 | 45.6 | 3.392 | 1.31 | 0.0107 | 1.095 | 10.2 | 0.31 | 0.94 | 0.48 | 0.54 |
| GeoNet, $M$ ≥ 3.5 | 28,117 | 159 | 29.6 | 6.152 | 1.23 | 0.0072 | 1.107 | 2.45 | 0.37 | 0.64 | 0.63 | 0.70 |
| GeoNet, $M$ ≥ 3 | 72,463 | 588 | 31.4 | 5.292 | 1.11 | 0.0072 | 1.076 | 1.84 | 0.37 | 0.64 | 0.59 | 0.67 |
| GeoNet, $M$ ≥ 2.5 | 180,429 | 1970 | 29.3 | 5.724 | 0.86 | 0.0059 | 1.025 | 1.44 | 0.39 | 0.66 | 0.58 | 0.69 |
| QTM, $M$ ≥ 0.5 | 299,560 | – | 26.9 | 50.84 | 0.54 | 0.0008 | 1.023 | 0.0268 | 0.61 | 0.45 | – | – |

Table: Triggering laws at each catalogue’s main threshold. The last two columns, added after the fits, give expected direct aftershocks per event within 300 and 3650 days, inside the limit for matched integrals and everywhere for whole integrals {#tbl:constants widths=36,18,14,18,15,17,14,14,14,14}
| Fit | $k_0$ (1/day) | $\alpha$ | $c$ (days) | $p$ | $D$ (km) | $\gamma$ | $q$ | 300 d | 3650 d |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| *HS2011, M ≥ 2.5* |  |  |  |  |  |  |  |  |  |
| Complete | 6.905 | 1.10 | 0.0071 | 1.074 | 0.149 | 0.67 | 0.37 | 0.68 | 0.77 |
| 100 km, matched | 7.160 | 1.10 | 0.0070 | 1.073 | 0.129 | 0.68 | 0.31 | 0.68 | 0.77 |
| 100 km, whole | 6.847 | 1.10 | 0.0071 | 1.074 | 0.157 | 0.67 | 0.40 | 0.67 | 0.77 |
| 300 days, matched | 9.729 | 1.10 | 0.0035 | 1.002 | 0.150 | 0.66 | 0.37 | 0.72 | 0.72 |
| 300 days, whole | 4.183 | 1.12 | 0.0182 | 1.186 | 0.147 | 0.67 | 0.37 | 0.65 | 0.69 |
| 1000 days, matched | 8.482 | 1.10 | 0.0047 | 1.033 | 0.149 | 0.67 | 0.37 | 0.69 | 0.75 |
| 1000 days, whole | 5.174 | 1.11 | 0.0122 | 1.133 | 0.147 | 0.67 | 0.37 | 0.66 | 0.73 |
| 100 lengths, matched | 7.904 | 1.05 | 0.0069 | 1.073 | 0.119 | 0.65 | 0.26 | 0.68 | 0.77 |
| 100 lengths, whole | 6.213 | 1.16 | 0.0074 | 1.075 | 0.160 | 0.73 | 0.44 | 0.66 | 0.76 |
| *GC2025, M ≥ 2.5* |  |  |  |  |  |  |  |  |  |
| Complete | 9.321 | 1.15 | 0.0052 | 1.080 | 0.0992 | 0.79 | 0.41 | 0.68 | 0.77 |
| 100 km, matched | 9.555 | 1.14 | 0.0052 | 1.080 | 0.0920 | 0.79 | 0.37 | 0.68 | 0.77 |
| 100 km, whole | 9.281 | 1.15 | 0.0052 | 1.080 | 0.102 | 0.79 | 0.43 | 0.68 | 0.77 |
| 300 days, matched | 12.99 | 1.16 | 0.0026 | 1.008 | 0.0993 | 0.78 | 0.40 | 0.73 | 0.73 |
| 300 days, whole | 5.607 | 1.17 | 0.0131 | 1.187 | 0.0988 | 0.78 | 0.41 | 0.65 | 0.70 |
| 1000 days, matched | 11.39 | 1.16 | 0.0034 | 1.039 | 0.0992 | 0.79 | 0.41 | 0.70 | 0.76 |
| 1000 days, whole | 6.801 | 1.17 | 0.0092 | 1.141 | 0.0987 | 0.79 | 0.42 | 0.67 | 0.73 |
| 100 lengths, matched | 9.825 | 1.13 | 0.0052 | 1.080 | 0.0893 | 0.78 | 0.35 | 0.68 | 0.77 |
| 100 lengths, whole | 8.601 | 1.19 | 0.0054 | 1.081 | 0.104 | 0.83 | 0.47 | 0.67 | 0.76 |
| *QTM, M ≥ 1.5* |  |  |  |  |  |  |  |  |  |
| Complete | 24.30 | 0.98 | 0.0013 | 1.033 | 0.0480 | 0.74 | 0.37 | 0.65 | 0.75 |
| 100 km, matched | 25.72 | 0.98 | 0.0013 | 1.032 | 0.0446 | 0.74 | 0.33 | 0.65 | 0.75 |
| 100 km, whole | 23.50 | 0.98 | 0.0014 | 1.034 | 0.0492 | 0.74 | 0.38 | 0.64 | 0.75 |
| 300 days, matched | 39.51 | 1.01 | 0.0005 | 0.972 | 0.0479 | 0.74 | 0.36 | 0.69 | 0.69 |
| 300 days, whole | 14.54 | 1.00 | 0.0032 | 1.109 | 0.0480 | 0.74 | 0.37 | 0.61 | 0.67 |
| 1000 days, matched | 29.75 | 0.99 | 0.0009 | 1.007 | 0.0481 | 0.74 | 0.37 | 0.66 | 0.72 |
| 1000 days, whole | 19.55 | 0.99 | 0.0019 | 1.062 | 0.0481 | 0.74 | 0.37 | 0.63 | 0.72 |
| 100 lengths, matched | 19.95 | 0.97 | 0.0018 | 1.040 | 0.0416 | 0.73 | 0.29 | 0.64 | 0.74 |
| 100 lengths, whole | 15.40 | 1.08 | 0.0019 | 1.040 | 0.0527 | 0.84 | 0.49 | 0.63 | 0.73 |
| *ComCat, M ≥ 5* |  |  |  |  |  |  |  |  |  |
| Complete | 2.680 | 1.44 | 0.0117 | 1.122 | 9.79 | 0.48 | 1.07 | 0.40 | 0.45 |
| 100 km, matched | 2.958 | 1.36 | 0.0115 | 1.121 | 9.56 | 0.41 | 0.91 | 0.40 | 0.44 |
| 100 km, whole | 2.968 | 1.31 | 0.0116 | 1.125 | 13.2 | 0.35 | 1.45 | 0.40 | 0.44 |
| 300 days, matched | 2.756 | 1.45 | 0.0106 | 1.106 | 9.78 | 0.47 | 1.07 | 0.41 | 0.41 |
| 300 days, whole | 1.849 | 1.46 | 0.0260 | 1.272 | 9.81 | 0.48 | 1.11 | 0.37 | 0.39 |
| 1000 days, matched | 2.721 | 1.44 | 0.0111 | 1.114 | 9.77 | 0.47 | 1.06 | 0.41 | 0.43 |
| 1000 days, whole | 2.068 | 1.46 | 0.0204 | 1.219 | 9.80 | 0.48 | 1.10 | 0.38 | 0.40 |
| 100 lengths, matched | 2.676 | 1.44 | 0.0117 | 1.122 | 9.81 | 0.48 | 1.07 | 0.40 | 0.45 |
| 100 lengths, whole | 2.670 | 1.44 | 0.0117 | 1.122 | 9.89 | 0.48 | 1.09 | 0.40 | 0.45 |
| *GeoNet, M ≥ 3* |  |  |  |  |  |  |  |  |  |
| Complete | 5.292 | 1.11 | 0.0072 | 1.076 | 1.84 | 0.37 | 0.64 | 0.59 | 0.67 |
| 100 km, matched | 5.330 | 1.11 | 0.0073 | 1.076 | 1.62 | 0.37 | 0.55 | 0.59 | 0.67 |
| 100 km, whole | 5.262 | 1.11 | 0.0072 | 1.076 | 2.04 | 0.38 | 0.75 | 0.58 | 0.67 |
| 300 days, matched | 5.968 | 1.10 | 0.0055 | 1.040 | 1.87 | 0.35 | 0.63 | 0.62 | 0.62 |
| 300 days, whole | 2.861 | 1.15 | 0.0239 | 1.252 | 1.82 | 0.35 | 0.63 | 0.54 | 0.57 |
| 1000 days, matched | 5.824 | 1.10 | 0.0060 | 1.053 | 1.85 | 0.36 | 0.64 | 0.60 | 0.65 |
| 1000 days, whole | 3.514 | 1.14 | 0.0156 | 1.179 | 1.81 | 0.36 | 0.64 | 0.56 | 0.60 |
| 100 lengths, matched | 5.554 | 1.09 | 0.0072 | 1.075 | 1.64 | 0.34 | 0.52 | 0.59 | 0.67 |
| 100 lengths, whole | 4.984 | 1.15 | 0.0072 | 1.076 | 2.04 | 0.44 | 0.83 | 0.58 | 0.66 |

Table: Limits, HS2011, $M$ ≥ 2.5. Background share of the complete fit: 22.80 % {#tbl:limits-scsn-hs2011-2-5 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 km, matched | +1.3 | 96.2 | 3.6 | 9.9 | +12.2 | +5.9 | −35.6 | +370 | 3.02 |
| 50 km, matched | −0.2 | 97.6 | 2.1 | 4.5 | +7.2 | +3.3 | −16.3 | +308 | 7.40 |
| 100 km, matched | −1.2 | 98.3 | 1.3 | 2.3 | +4.3 | +1.6 | −9.1 | +244 | 17.34 |
| 100 km, whole | +2.8 | 99.4 | 1.3 | 1.0 | +4.3 | +2.0 | +2.8 | – | 17.34 |
| 200 km, matched | −1.7 | 98.8 | 0.7 | 1.2 | +2.5 | +0.5 | −5.9 | +206 | 38.49 |
| 400 km, matched | −1.7 | 99.1 | 0.4 | 0.6 | +1.4 | 0.0 | −3.8 | +150 | 78.94 |
| 30 days, matched | +51.2 | 83.6 | 26.0 | 50.9 | +88.0 | +50.9 | −246.9 | −4858 | 2.00 |
| 100 days, matched | +36.5 | 89.4 | 18.6 | 31.6 | +63.1 | +36.4 | −103.3 | −1972 | 4.08 |
| 300 days, matched | +24.1 | 93.6 | 12.5 | 18.3 | +42.4 | +24.4 | −46.4 | −569 | 7.87 |
| 300 days, whole | +35.3 | 91.7 | 12.5 | 6.7 | +42.4 | +27.0 | +35.3 | – | 7.87 |
| 1000 days, matched | +12.0 | 97.0 | 6.9 | 8.8 | +23.5 | +12.9 | −19.7 | +132 | 19.13 |
| 1000 days, whole | +20.7 | 95.4 | 6.9 | 4.8 | +23.5 | +14.6 | +20.7 | – | 19.13 |
| 3000 days, matched | +3.7 | 99.0 | 2.7 | 3.1 | +9.3 | +4.6 | −6.9 | +185 | 48.38 |
| 3000 days, whole | +8.5 | 98.3 | 2.7 | 2.4 | +9.3 | +5.4 | +8.5 | – | 48.38 |
| 300 days and 50 km, matched | +23.7 | 92.8 | 14.4 | 22.4 | +48.7 | +27.3 | −67.2 | −258 | 2.08 |
| 300 days and 100 km, matched | +22.9 | 93.2 | 13.6 | 20.4 | +46.1 | +25.8 | −58.1 | −319 | 3.45 |
| 500 days and 120 km, whole | +30.8 | 93.3 | 10.9 | 6.9 | +37.0 | +22.7 | +30.8 | – | 4.52 |
| 3650 days and 400 km, matched | +1.0 | 98.7 | 2.5 | 2.9 | +8.4 | +3.4 | −9.1 | +317 | 45.85 |
| 2.5 lengths, matched | +40.3* | 81.9 | 28.4 | 76.6 | +96.0 | +43.6 | −935.6 | −8967 | 0.06 |
| 50 lengths, whole | +10.9 | 95.1 | 4.8 | 2.2 | +16.3 | +9.1 | +10.9 | – | 1.48 |
| 100 lengths, matched | +0.1 | 96.5 | 2.9 | 7.2 | +9.7 | +4.5 | −26.3 | +341 | 3.17 |
| 100 lengths, whole | +7.0 | 97.3 | 2.9 | 1.7 | +9.7 | +5.3 | +7.0 | – | 3.17 |
| 1000 lengths, whole | +0.9 | 99.7 | 0.5 | 0.4 | +1.6 | +0.5 | +0.9 | – | 37.19 |
| HIST-PPM, whole | +3.8 | 99.1 | 1.6 | 1.2 | +5.4 | +2.7 | +3.8 | – | 10.94 |
| 10 nearest, whole | +32.1 | 83.7 | – | – | – | – | – | – | 0.05 |

Table: Limits, GC2025, $M$ ≥ 2.5. Background share of the complete fit: 20.91 % {#tbl:limits-scsn-gc2025-2-5 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 km, matched | +0.9 | 97.8 | 2.2 | 4.2 | +8.3 | +3.9 | −15.5 | +82 | 3.66 |
| 50 km, matched | −0.3 | 98.6 | 1.2 | 2.0 | +4.6 | +2.0 | −8.1 | +165 | 8.77 |
| 100 km, matched | −0.9 | 99.0 | 0.7 | 1.0 | +2.6 | +0.9 | −4.8 | +135 | 20.55 |
| 100 km, whole | +1.6 | 99.6 | 0.7 | 0.6 | +2.6 | +1.1 | +1.6 | – | 20.55 |
| 200 km, matched | −1.2 | 99.2 | 0.4 | 0.5 | +1.4 | +0.2 | −3.2 | +120 | 46.23 |
| 400 km, matched | −1.0 | 99.5 | 0.2 | 0.3 | +0.8 | 0.0 | −2.0 | +84 | 88.07 |
| 30 days, matched | +61.2 | 82.2 | 26.1 | 50.6 | +98.8 | +59.1 | −263.7 | −8035 | 1.92 |
| 100 days, matched | +44.8 | 88.1 | 19.3 | 32.9 | +73.1 | +43.2 | −118.8 | −3718 | 3.56 |
| 300 days, matched | +31.1 | 92.3 | 13.7 | 20.4 | +51.9 | +30.1 | −57.8 | −1516 | 6.27 |
| 300 days, whole | +40.7 | 90.8 | 13.7 | 7.4 | +51.9 | +32.3 | +40.7 | – | 6.27 |
| 1000 days, matched | +17.4 | 95.9 | 8.2 | 10.5 | +30.9 | +17.3 | −25.0 | −219 | 14.64 |
| 1000 days, whole | +25.4 | 94.7 | 8.2 | 5.5 | +30.9 | +18.8 | +25.4 | – | 14.64 |
| 3000 days, matched | +7.3 | 98.4 | 3.8 | 4.3 | +14.3 | +7.6 | −9.4 | +101 | 36.66 |
| 3000 days, whole | +12.4 | 97.5 | 3.8 | 3.1 | +14.3 | +8.4 | +12.4 | – | 36.66 |
| 300 days and 50 km, matched | +30.7 | 92.1 | 14.8 | 22.3 | +55.9 | +31.9 | −68.9 | −1338 | 2.12 |
| 300 days and 100 km, matched | +30.2 | 92.2 | 14.3 | 21.4 | +54.1 | +30.9 | −64.4 | −1372 | 3.34 |
| 500 days and 120 km, whole | +35.0 | 92.5 | 11.8 | 7.2 | +44.6 | +27.0 | +35.0 | – | 4.32 |
| 3650 days and 400 km, matched | +4.9 | 98.5 | 3.3 | 3.8 | +12.6 | +6.2 | −9.7 | +187 | 38.98 |
| 2.5 lengths, matched | +23.2 | 88.4 | 19.3 | 57.9 | +72.8 | +26.6 | −465.8 | −5009 | 0.07 |
| 50 lengths, whole | +7.3 | 96.6 | 2.6 | 1.3 | +10.0 | +5.3 | +7.3 | – | 1.73 |
| 100 lengths, matched | +0.3 | 98.3 | 1.5 | 2.6 | +5.6 | +2.6 | −9.9 | +131 | 3.76 |
| 100 lengths, whole | +4.5 | 98.1 | 1.5 | 0.9 | +5.6 | +3.0 | +4.5 | – | 3.76 |
| 1000 lengths, whole | +0.4 | 99.9 | 0.2 | 0.2 | +0.8 | +0.2 | +0.4 | – | 42.72 |
| HIST-PPM, whole | +2.2 | 99.4 | 0.9 | 0.7 | +3.2 | +1.4 | +2.2 | – | 12.88 |
| 10 nearest, whole | +26.3 | 85.0 | – | – | – | – | – | – | 0.04 |

Table: Limits, QTM, $M$ ≥ 1.5. Background share of the complete fit: 27.59 % {#tbl:limits-scedc-qtm-1-5 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 km, matched | +1.1 | 98.0 | 1.9 | 3.2 | +4.9 | +2.7 | −7.5 | +81 | 9.05 |
| 50 km, matched | −0.3 | 98.5 | 1.1 | 1.8 | +2.9 | +1.4 | −5.1 | +185 | 18.49 |
| 100 km, matched | −1.2 | 98.8 | 0.7 | 1.0 | +1.7 | +0.5 | −4.0 | +219 | 37.37 |
| 100 km, whole | +1.1 | 99.6 | 0.7 | 0.6 | +1.7 | +0.7 | +1.1 | – | 37.37 |
| 200 km, matched | −1.2 | 99.1 | 0.4 | 0.6 | +1.0 | +0.1 | −2.7 | +167 | 56.32 |
| 400 km, matched | −0.9 | 99.4 | 0.2 | 0.3 | +0.6 | 0.0 | −1.7 | +110 | 83.55 |
| 30 days, matched | +34.7 | 86.8 | 24.7 | 45.2 | +64.8 | +33.6 | −153.2 | −2156 | 6.01 |
| 100 days, matched | +22.2 | 91.5 | 17.2 | 28.2 | +45.3 | +22.4 | −72.0 | −27 | 13.22 |
| 300 days, matched | +12.6 | 95.0 | 10.8 | 15.2 | +28.4 | +13.6 | −32.0 | +519 | 25.62 |
| 300 days, whole | +24.4 | 92.8 | 10.8 | 6.9 | +28.4 | +15.9 | +24.4 | – | 25.62 |
| 1000 days, matched | +4.0 | 97.9 | 4.4 | 5.2 | +11.6 | +5.0 | −10.1 | +467 | 58.78 |
| 1000 days, whole | +10.4 | 96.9 | 4.4 | 3.7 | +11.6 | +6.1 | +10.4 | – | 58.78 |
| 3000 days, matched | +0.1 | 100.0 | 0.1 | 0.1 | +0.2 | +0.1 | −0.1 | +8 | 98.55 |
| 3000 days, whole | +0.2 | 99.9 | 0.1 | 0.1 | +0.2 | +0.1 | +0.2 | – | 98.55 |
| 300 days and 50 km, matched | +12.4 | 94.7 | 11.8 | 16.8 | +31.0 | +15.1 | −37.9 | +665 | 8.32 |
| 300 days and 100 km, matched | +11.2 | 94.7 | 11.4 | 16.2 | +29.9 | +14.1 | −37.4 | +744 | 14.55 |
| 500 days and 120 km, whole | +19.1 | 94.6 | 8.5 | 6.2 | +22.4 | +11.9 | +19.1 | – | 19.43 |
| 3650 days and 400 km, matched | −0.9 | 99.4 | 0.2 | 0.3 | +0.6 | 0.0 | −1.7 | +110 | 83.55 |
| 2.5 lengths, matched | +16.6 | 88.8 | 17.3 | 38.3 | +45.5 | +17.8 | −136.1 | −5184 | 0.18 |
| 50 lengths, whole | +11.1 | 92.9 | 5.8 | 1.6 | +15.1 | +8.8 | +11.1 | – | 1.40 |
| 100 lengths, matched | +3.3 | 97.0 | 3.4 | 6.6 | +9.0 | +5.0 | −15.0 | −233 | 3.03 |
| 100 lengths, whole | +8.1 | 95.2 | 3.4 | 1.4 | +9.0 | +5.8 | +8.1 | – | 3.03 |
| 1000 lengths, whole | +1.2 | 99.4 | 0.6 | 0.5 | +1.6 | +0.7 | +1.2 | – | 25.18 |
| HIST-PPM, whole | +1.9 | 99.2 | 0.9 | 0.7 | +2.3 | +1.2 | +1.9 | – | 26.49 |
| 10 nearest, whole | +31.7 | 81.8 | – | – | – | – | – | – | 0.03 |

Table: Limits, ComCat, $M$ ≥ 5. Background share of the complete fit: 54.70 % {#tbl:limits-comcat-global-5-0 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 km, matched | +13.0 | 90.1 | 26.2 | 60.2 | +21.7 | +13.0 | −92.8 | −13,990 | 0.04 |
| 50 km, matched | +3.8 | 95.5 | 9.3 | 13.5 | +7.7 | +4.3 | −8.6 | −3918 | 0.10 |
| 100 km, matched | +0.9 | 98.1 | 2.6 | 3.1 | +2.2 | +1.4 | −1.7 | −1055 | 0.26 |
| 100 km, whole | +1.9 | 97.2 | 2.6 | 0.9 | +2.2 | +1.8 | +1.9 | – | 0.26 |
| 200 km, matched | +0.2 | 99.4 | 0.6 | 0.7 | +0.5 | +0.4 | −0.4 | −212 | 0.63 |
| 400 km, matched | +0.1 | 99.9 | 0.1 | 0.2 | +0.1 | +0.1 | −0.1 | −49 | 1.37 |
| 30 days, matched | +16.8 | 95.5 | 22.7 | 28.7 | +18.8 | +16.9 | −9.9 | −2556 | 0.40 |
| 100 days, matched | +12.0 | 97.8 | 16.1 | 18.7 | +13.3 | +12.1 | −4.3 | −1024 | 1.26 |
| 300 days, matched | +8.2 | 98.9 | 11.0 | 12.0 | +9.1 | +8.3 | −1.9 | −449 | 3.68 |
| 300 days, whole | +12.1 | 96.7 | 11.0 | 4.4 | +9.1 | +9.2 | +12.1 | – | 3.68 |
| 1000 days, matched | +4.6 | 99.5 | 6.2 | 6.5 | +5.1 | +4.7 | −0.8 | −150 | 11.92 |
| 1000 days, whole | +8.5 | 97.7 | 6.2 | 3.2 | +5.1 | +5.4 | +8.5 | – | 11.92 |
| 3000 days, matched | +2.0 | 99.8 | 2.7 | 2.7 | +2.2 | +2.1 | −0.3 | −44 | 33.18 |
| 3000 days, whole | +4.9 | 98.7 | 2.7 | 1.8 | +2.2 | +2.4 | +4.9 | – | 33.18 |
| 300 days and 50 km, matched | +11.5 | 94.9 | 19.2 | 24.1 | +15.9 | +12.2 | −11.1 | −4261 | 0.02 |
| 300 days and 100 km, matched | +9.0 | 97.4 | 13.3 | 14.8 | +11.0 | +9.5 | −3.8 | −1469 | 0.03 |
| 500 days and 120 km, whole | +11.5 | 95.9 | 10.5 | 4.6 | +8.7 | +8.5 | +11.5 | – | 0.05 |
| 3650 days and 400 km, matched | +1.6 | 99.8 | 2.3 | 2.3 | +1.9 | +1.8 | −0.3 | −78 | 0.58 |
| 2.5 lengths, matched | +13.3 | 89.4 | 29.6 | 17.8 | +24.5 | +13.1 | −1.8 | −11,782 | 0.03 |
| 50 lengths, whole | +0.3 | 99.8 | 0.1 | 0.1 | +0.1 | +0.1 | +0.3 | – | 1.20 |
| 100 lengths, matched | 0.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | −5 | 2.57 |
| 100 lengths, whole | +0.1 | 99.9 | 0.0 | 0.0 | 0.0 | 0.0 | +0.1 | – | 2.57 |
| 1000 lengths, whole | 0.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | – | 31.29 |
| HIST-PPM, whole | +1.8 | 98.7 | 1.5 | 0.6 | +1.3 | +1.1 | +1.8 | – | 0.21 |
| 10 nearest, whole | +14.0 | 89.4 | – | – | – | – | – | – | 0.03 |

Table: Limits, GeoNet, $M$ ≥ 3. Background share of the complete fit: 31.36 % {#tbl:limits-geonet-nz-3-0 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 25 km, matched | +4.5 | 94.6 | 5.8 | 17.0 | +12.6 | +7.1 | −39.3 | −1205 | 1.38 |
| 50 km, matched | +1.3 | 97.1 | 2.4 | 5.1 | +5.2 | +3.2 | −10.5 | −95 | 3.38 |
| 100 km, matched | −0.1 | 98.3 | 1.0 | 1.7 | +2.1 | +1.3 | −3.9 | +95 | 8.08 |
| 100 km, whole | +2.8 | 98.4 | 1.0 | 0.6 | +2.1 | +1.7 | +2.8 | – | 8.08 |
| 200 km, matched | −0.6 | 98.9 | 0.4 | 0.6 | +0.9 | +0.4 | −1.9 | +95 | 19.20 |
| 400 km, matched | −0.6 | 99.3 | 0.2 | 0.2 | +0.4 | +0.1 | −1.1 | +61 | 39.35 |
| 30 days, matched | +42.7 | 91.3 | 27.0 | 39.7 | +59.1 | +43.3 | −73.0 | −5199 | 1.01 |
| 100 days, matched | +32.0 | 94.9 | 19.8 | 26.0 | +43.3 | +32.5 | −33.6 | −2743 | 2.28 |
| 300 days, matched | +22.1 | 97.0 | 13.8 | 16.9 | +30.2 | +22.7 | −17.7 | −1239 | 5.35 |
| 300 days, whole | +36.5 | 90.7 | 13.8 | 5.0 | +30.2 | +26.3 | +36.5 | – | 5.35 |
| 1000 days, matched | +11.7 | 98.2 | 7.9 | 9.1 | +17.3 | +12.6 | −9.0 | −179 | 15.38 |
| 1000 days, whole | +25.0 | 93.8 | 7.9 | 4.1 | +17.3 | +15.2 | +25.0 | – | 15.38 |
| 3000 days, matched | +3.7 | 99.0 | 3.3 | 3.6 | +7.3 | +4.8 | −4.4 | +148 | 41.03 |
| 3000 days, whole | +12.7 | 96.7 | 3.3 | 2.4 | +7.3 | +6.0 | +12.7 | – | 41.03 |
| 300 days and 50 km, matched | +23.5 | 95.1 | 15.9 | 21.8 | +34.7 | +25.7 | −31.0 | −1330 | 0.85 |
| 300 days and 100 km, matched | +22.0 | 96.1 | 14.6 | 18.5 | +32.0 | +23.9 | −22.7 | −1138 | 1.21 |
| 500 days and 120 km, whole | +33.6 | 91.8 | 11.9 | 5.2 | +26.0 | +22.6 | +33.6 | – | 1.62 |
| 3650 days and 400 km, matched | +1.8 | 98.9 | 2.8 | 3.1 | +6.1 | +3.7 | −5.1 | +251 | 19.54 |
| 2.5 lengths, matched | +54.8 | 63.6 | 70.7 | 66.4 | +154.7 | +55.0 | −269.9 | −32,508 | 0.03 |
| 50 lengths, whole | +8.6 | 93.8 | 4.5 | 1.2 | +9.7 | +7.3 | +8.6 | – | 1.78 |
| 100 lengths, matched | +0.7 | 97.8 | 1.8 | 3.3 | +4.0 | +2.5 | −6.7 | +105 | 4.04 |
| 100 lengths, whole | +4.9 | 96.8 | 1.8 | 0.8 | +4.0 | +3.3 | +4.9 | – | 4.04 |
| 1000 lengths, whole | +0.3 | 99.8 | 0.1 | 0.1 | +0.2 | +0.1 | +0.3 | – | 42.48 |
| HIST-PPM, whole | +3.9 | 97.6 | 1.4 | 0.7 | +3.1 | +2.6 | +3.9 | – | 5.04 |
| 10 nearest, whole | +48.5 | 66.8 | – | – | – | – | – | – | 0.03 |

Table: Limits, HS2011, $M$ ≥ 3. Background share of the complete fit: 26.30 % {#tbl:limits-scsn-hs2011-3-0 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | +0.2 | 98.8 | 1.1 | 1.7 | +3.0 | +1.6 | −4.6 | +21 | 16.72 |
| 300 days, matched | +22.0 | 94.6 | 11.2 | 14.6 | +31.4 | +21.1 | −22.0 | −262 | 7.93 |
| 300 days, whole | +29.6 | 92.3 | 11.2 | 6.1 | +31.4 | +22.7 | +29.6 | – | 7.93 |
| 100 lengths, whole | +3.6 | 98.3 | 1.4 | 1.0 | +4.0 | +2.5 | +3.6 | – | 6.85 |

Table: Limits, HS2011, $M$ ≥ 2. Background share of the complete fit: 19.98 % {#tbl:limits-scsn-hs2011-2-0 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | −2.5 | 98.1 | 1.2 | 2.2 | +4.9 | +1.6 | −11.6 | +828 | 20.24 |
| 300 days, matched | +30.4 | 92.0 | 14.4 | 22.1 | +57.7 | +30.7 | −74.5 | −1829 | 7.83 |
| 300 days, whole | +45.2 | 89.7 | 14.4 | 7.4 | +57.7 | +34.8 | +45.2 | – | 7.83 |
| 100 lengths, whole | +11.0 | 96.1 | 3.9 | 2.0 | +15.5 | +8.7 | +11.0 | – | 1.62 |

Table: Limits, GC2025, $M$ ≥ 3. Background share of the complete fit: 24.82 % {#tbl:limits-scsn-gc2025-3-0 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | −0.2 | 99.3 | 0.7 | 1.0 | +2.1 | +0.9 | −3.2 | +15 | 21.08 |
| 300 days, matched | +27.2 | 93.5 | 11.9 | 15.1 | +36.1 | +24.9 | −21.9 | −565 | 6.44 |
| 300 days, whole | +33.3 | 91.8 | 11.9 | 6.3 | +36.1 | +26.2 | +33.3 | – | 6.44 |
| 100 lengths, whole | +1.6 | 99.2 | 0.7 | 0.5 | +2.0 | +1.0 | +1.6 | – | 8.75 |

Table: Limits, GC2025, $M$ ≥ 2. Background share of the complete fit: 18.44 % {#tbl:limits-scsn-gc2025-2-0 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | −1.5 | 99.0 | 0.6 | 0.9 | +2.6 | +0.8 | −5.4 | +436 | 22.08 |
| 300 days, matched | +38.4 | 90.6 | 15.7 | 24.6 | +69.2 | +37.6 | −93.6 | −4684 | 6.10 |
| 300 days, whole | +51.8 | 89.0 | 15.7 | 8.1 | +69.2 | +41.1 | +51.8 | – | 6.10 |
| 100 lengths, whole | +7.8 | 97.0 | 2.1 | 1.1 | +9.1 | +5.2 | +7.8 | – | 1.79 |

Table: Limits, QTM, $M$ ≥ 2. Background share of the complete fit: 25.38 % {#tbl:limits-scedc-qtm-2-0 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | −1.2 | 98.2 | 1.0 | 1.7 | +2.9 | +0.9 | −6.4 | +144 | 39.36 |
| 300 days, matched | +14.2 | 94.2 | 11.1 | 15.9 | +32.6 | +15.0 | −38.5 | +218 | 29.44 |
| 300 days, whole | +27.8 | 91.7 | 11.1 | 7.0 | +32.6 | +17.5 | +27.8 | – | 29.44 |
| 100 lengths, whole | +7.1 | 95.9 | 3.1 | 1.5 | +9.2 | +5.1 | +7.1 | – | 6.35 |

Table: Limits, QTM, $M$ ≥ 1. Background share of the complete fit: 28.65 % {#tbl:limits-scedc-qtm-1-0 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | −0.8 | 99.3 | 0.3 | 0.4 | +0.8 | +0.2 | −1.8 | +218 | 36.30 |
| 300 days, matched | +13.2 | 95.7 | 10.6 | 14.0 | +26.3 | +14.1 | −25.1 | +655 | 21.80 |
| 300 days, whole | +24.6 | 93.2 | 10.6 | 6.7 | +26.3 | +16.5 | +24.6 | – | 21.80 |
| 100 lengths, whole | +8.8 | 95.3 | 3.4 | 1.2 | +8.6 | +6.3 | +8.8 | – | 1.39 |

Table: Limits, ComCat, $M$ ≥ 5.5. Background share of the complete fit: 64.73 % {#tbl:limits-comcat-global-5-5 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | +0.7 | 96.7 | 5.3 | 6.2 | +2.9 | +1.6 | −2.9 | −704 | 0.27 |
| 300 days, matched | +5.6 | 99.0 | 11.5 | 12.8 | +6.2 | +5.6 | −1.6 | −80 | 3.62 |
| 300 days, whole | +7.9 | 97.4 | 11.5 | 4.8 | +6.2 | +6.2 | +7.9 | – | 3.62 |
| 100 lengths, whole | 0.0 | 100.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | – | 5.38 |

Table: Limits, ComCat, $M$ ≥ 4.6. Background share of the complete fit: 45.57 % {#tbl:limits-comcat-global-4-6 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | +1.7 | 98.7 | 2.4 | 2.9 | +2.9 | +2.1 | −1.8 | −1809 | 0.25 |
| 300 days, matched | +14.1 | 98.4 | 12.7 | 13.5 | +15.2 | +13.8 | −2.3 | −1932 | 3.81 |
| 300 days, whole | +21.2 | 94.9 | 12.7 | 4.4 | +15.2 | +15.6 | +21.2 | – | 3.81 |
| 100 lengths, whole | +0.6 | 99.6 | 0.2 | 0.1 | +0.2 | +0.2 | +0.6 | – | 1.45 |

Table: Limits, GeoNet, $M$ ≥ 3.5. Background share of the complete fit: 29.64 % {#tbl:limits-geonet-nz-3-5 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | +0.4 | 97.4 | 1.4 | 2.8 | +3.3 | +1.9 | −6.5 | +41 | 8.45 |
| 300 days, matched | +20.5 | 97.0 | 11.0 | 12.8 | +26.1 | +20.1 | −11.3 | −572 | 5.83 |
| 300 days, whole | +31.2 | 91.9 | 11.0 | 4.5 | +26.1 | +22.3 | +31.2 | – | 5.83 |
| 100 lengths, whole | +3.1 | 98.1 | 1.1 | 0.7 | +2.7 | +1.8 | +3.1 | – | 7.93 |

Table: Limits, GeoNet, $M$ ≥ 2.5. Background share of the complete fit: 29.27 % {#tbl:limits-geonet-nz-2-5 widths=50,16,13,12,12,19,16,18,17,13}
| Limit | Change | Same | Lost | Own | Predicted | Shapes | Restored | Gain | Pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 km, matched | −0.4 | 98.7 | 0.6 | 1.0 | +1.6 | +1.1 | −3.0 | +158 | 8.16 |
| 300 days, matched | +29.0 | 96.1 | 18.7 | 24.6 | +45.1 | +31.9 | −40.4 | −2610 | 5.05 |
| 300 days, whole | +54.9 | 87.7 | 18.7 | 5.8 | +45.1 | +40.2 | +54.9 | – | 5.05 |
| 100 lengths, whole | +8.7 | 94.9 | 3.2 | 0.8 | +7.7 | +7.3 | +8.7 | – | 1.95 |

Table: Share of the expected direct aftershocks beyond the limit by magnitude of the source, according to the complete law, in per cent {#tbl:sizes widths=70,25,25,25,25}
| Catalogue and limit | below 5 | 5 to 6 | 6 to 7 | 7 or more |
|---|---:|---:|---:|---:|
| HS2011, 100 km, matched | 1.1 | 3.3 | 5.2 | 8.1 |
| HS2011, 300 days, matched | 12.5 | 12.8 | 14.4 | 10.5 |
| HS2011, 100 lengths, whole | 3.0 | 0.8 | 0.4 | 0.2 |
| GC2025, 100 km, matched | 0.5 | 2.2 | 4.1 | 6.9 |
| GC2025, 300 days, matched | 13.7 | 14.0 | 14.8 | 13.4 |
| GC2025, 100 lengths, whole | 1.5 | 0.5 | 0.3 | 0.1 |
| QTM, 100 km, matched | 0.6 | 2.9 | – | 7.9 |
| QTM, 300 days, matched | 10.8 | 12.0 | – | 12.4 |
| QTM, 100 lengths, whole | 3.5 | 0.8 | – | 0.2 |
| ComCat, 100 km, matched | – | 1.0 | 2.8 | 10.3 |
| ComCat, 300 days, matched | – | 10.9 | 11.2 | 10.9 |
| ComCat, 100 lengths, whole | – | 0.0 | 0.0 | 0.0 |
| GeoNet, 100 km, matched | 0.8 | 1.8 | 2.9 | 4.6 |
| GeoNet, 300 days, matched | 13.9 | 12.4 | 12.8 | 13.1 |
| GeoNet, 100 lengths, whole | 2.0 | 0.2 | 0.1 | 0.0 |

Table: The same limits with every background: share and exponent $p$ of the complete fit, change by each limit, and, for 300 days, matched, the change predicted and the events that keep their most probable origin. These fits were made again, so that a last digit can differ by one from the tables of the limits {#tbl:backgrounds widths=52,14,12,17,17,17,17,18,12}
| Catalogue and background | Share | $p$ | 100 km, matched | 300 days, matched | 300 days, whole | 100 lengths, whole | Predicted | Same |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HS2011, 5th neighbour, 0.25 km | 24.5 | 1.089 | −1.2 | +18.0 | +29.4 | +6.8 | +35.5 | 94.5 |
| HS2011, 5th neighbour, 1 km | 23.7 | 1.082 | −1.2 | +21.0 | +32.2 | +6.9 | +38.5 | 94.2 |
| HS2011, 5th neighbour, 2 km | 22.8 | 1.074 | −1.2 | +24.1 | +35.3 | +7.0 | +42.4 | 93.6 |
| HS2011, 3rd neighbour, 5 km | 20.4 | 1.056 | −1.5 | +31.8 | +44.4 | +7.8 | +53.6 | 92.3 |
| HS2011, 5th neighbour, 5 km | 20.4 | 1.056 | −1.5 | +31.9 | +44.5 | +7.8 | +53.6 | 92.3 |
| HS2011, 10th neighbour, 5 km | 20.4 | 1.056 | −1.5 | +32.1 | +44.8 | +8.0 | +53.9 | 92.3 |
| HS2011, 20th neighbour, 5 km | 20.2 | 1.055 | −1.5 | +32.9 | +45.8 | +8.3 | +54.9 | 92.3 |
| HS2011, 40th neighbour, 5 km | 19.8 | 1.053 | −1.7 | +34.4 | +47.9 | +8.9 | +56.9 | 92.1 |
| HS2011, same everywhere | 3.1 | 0.988 | −7.6 | +146.3 | +307.3 | +133.0 | +612.1 | 81.3 |
| GC2025, 5th neighbour, 0.25 km | 23.1 | 1.098 | −0.9 | +22.0 | +31.8 | +4.3 | +41.2 | 93.7 |
| GC2025, 5th neighbour, 1 km | 22.0 | 1.089 | −0.9 | +26.7 | +36.1 | +4.4 | +46.1 | 93.0 |
| GC2025, 5th neighbour, 2 km | 20.9 | 1.080 | −0.9 | +31.2 | +40.7 | +4.5 | +51.9 | 92.3 |
| GC2025, 3rd neighbour, 5 km | 18.8 | 1.066 | −1.2 | +39.4 | +50.3 | +5.1 | +64.1 | 90.9 |
| GC2025, 5th neighbour, 5 km | 18.8 | 1.066 | −1.2 | +39.4 | +50.3 | +5.2 | +64.1 | 90.9 |
| GC2025, 10th neighbour, 5 km | 18.8 | 1.066 | −1.2 | +39.4 | +50.3 | +5.2 | +64.2 | 90.8 |
| GC2025, 20th neighbour, 5 km | 18.7 | 1.066 | −1.2 | +39.8 | +50.9 | +5.4 | +64.7 | 90.8 |
| GC2025, 40th neighbour, 5 km | 18.5 | 1.064 | −1.3 | +40.9 | +52.2 | +5.6 | +65.9 | 90.7 |
| GC2025, same everywhere | 4.7 | 1.010 | −14.5 | +151.5 | +255.0 | +67.8 | +412.2 | 81.9 |
| QTM, 5th neighbour, 0.25 km | 27.6 | 1.033 | −1.2 | +12.6 | +24.4 | +8.1 | +28.4 | 95.0 |
| QTM, 5th neighbour, 1 km | 23.7 | 1.009 | −1.4 | +21.2 | +34.8 | +10.3 | +39.8 | 93.5 |
| QTM, 5th neighbour, 2 km | 21.0 | 0.994 | −1.8 | +26.9 | +43.1 | +12.6 | +50.4 | 92.0 |
| QTM, 3rd neighbour, 5 km | 17.0 | 0.977 | −2.8 | +33.1 | +54.8 | +17.9 | +71.3 | 90.3 |
| QTM, 5th neighbour, 5 km | 17.0 | 0.977 | −2.9 | +33.1 | +54.8 | +17.9 | +71.3 | 90.3 |
| QTM, 10th neighbour, 5 km | 17.0 | 0.977 | −2.9 | +33.1 | +54.9 | +18.0 | +71.4 | 90.3 |
| QTM, 20th neighbour, 5 km | 16.9 | 0.977 | −3.0 | +33.5 | +55.5 | +18.5 | +72.2 | 90.2 |
| QTM, 40th neighbour, 5 km | 16.6 | 0.976 | −3.2 | +34.4 | +57.2 | +19.4 | +74.1 | 90.2 |
| QTM, same everywhere | 3.4 | 0.943 | −13.9 | +31.4 | +121.1 | +153.0 | +501.6 | 85.4 |
| ComCat, 5th neighbour, 0.25 km | 54.0 | 1.110 | +0.7 | +9.7 | +13.5 | +0.1 | +10.0 | 98.5 |
| ComCat, 5th neighbour, 1 km | 54.0 | 1.110 | +0.7 | +9.7 | +13.5 | +0.1 | +10.0 | 98.5 |
| ComCat, 5th neighbour, 2 km | 54.0 | 1.110 | +0.7 | +9.7 | +13.5 | +0.1 | +10.0 | 98.5 |
| ComCat, 3rd neighbour, 5 km | 54.7 | 1.122 | +0.9 | +8.2 | +12.1 | +0.1 | +9.1 | 98.9 |
| ComCat, 5th neighbour, 5 km | 54.0 | 1.110 | +0.7 | +9.7 | +13.5 | +0.1 | +10.0 | 98.6 |
| ComCat, 10th neighbour, 5 km | 51.0 | 1.074 | +0.5 | +15.1 | +19.2 | +0.1 | +13.9 | 97.2 |
| ComCat, 20th neighbour, 5 km | 44.4 | 1.014 | +0.3 | +30.1 | +35.3 | +0.1 | +25.0 | 93.3 |
| ComCat, 40th neighbour, 5 km | 35.1 | 0.956 | +0.4 | +60.9 | +68.4 | +0.2 | +49.0 | 85.5 |
| ComCat, same everywhere | 2.4 | 0.865 | +153.9 | +109.0 | +542.7 | +49.5 | +1577.9 | 59.2 |
| GeoNet, 5th neighbour, 0.25 km | 32.5 | 1.087 | −0.1 | +18.3 | +32.5 | +5.2 | +27.0 | 96.8 |
| GeoNet, 5th neighbour, 1 km | 32.4 | 1.086 | −0.1 | +18.8 | +33.0 | +5.2 | +27.2 | 96.8 |
| GeoNet, 5th neighbour, 2 km | 32.3 | 1.085 | −0.1 | +19.5 | +33.4 | +5.2 | +27.5 | 96.9 |
| GeoNet, 3rd neighbour, 5 km | 31.3 | 1.076 | 0.0 | +22.2 | +36.7 | +5.1 | +30.4 | 96.9 |
| GeoNet, 5th neighbour, 5 km | 31.4 | 1.076 | −0.1 | +22.1 | +36.5 | +4.9 | +30.2 | 97.0 |
| GeoNet, 10th neighbour, 5 km | 31.4 | 1.076 | −0.1 | +22.1 | +36.3 | +4.8 | +30.1 | 96.9 |
| GeoNet, 20th neighbour, 5 km | 31.4 | 1.075 | −0.2 | +22.3 | +36.5 | +4.8 | +30.3 | 97.0 |
| GeoNet, 40th neighbour, 5 km | 31.0 | 1.073 | −0.2 | +23.3 | +37.8 | +4.9 | +31.3 | 96.9 |
| GeoNet, same everywhere | 0.1 | 0.961 | +941.6 | −27.4 | +2743.6 | +2629.2 | +35,367.6 | 74.6 |

Table: Later events: log-likelihood of the last 30 % of the time minus that of the complete law, with its dispersion, for laws and backgrounds fitted on the first 70 %. The last rows repeat the comparison of 300 days with other backgrounds, always against the complete law with the same background {#tbl:later widths=60,22,22,22,22,22}
| Law; how it is used | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Later events | 9578 | 8804 | 9249 | 19,701 | 17,368 |
| complete, every event counts for itself; without a limit | −46.6 ± 5.6 | −2.3 ± 5.7 | −138 ± 11 | −292 ± 28 | −137 ± 24 |
| 100 lengths, whole; without a limit | −55 ± 13 | +11 ± 13 | −148 ± 19 | +1.4 ± 1.3 | −213 ± 51 |
| 100 km, matched; without a limit | −83 ± 14 | −93.6 ± 6.1 | −34.4 ± 6.9 | −6 ± 19 | −32 ± 25 |
| 100 km, matched; with its limit | +62 ± 13 | +1.8 ± 5.7 | +16.2 ± 7.1 | −193 ± 85 | +38 ± 14 |
| 300 days, matched; without a limit | −742 ± 157 | −1327 ± 184 | −714 ± 43 | +20 ± 18 | −936 ± 144 |
| 300 days, matched; with its limit | −341 ± 87 | −876 ± 119 | −221 ± 58 | −882 ± 59 | −976 ± 204 |
| 300 days, whole; without a limit | −568 ± 89 | −454 ± 81 | −534 ± 37 | −689 ± 46 | −1236 ± 207 |
| 100 lengths, matched; without a limit | −300 ± 34 | −227 ± 13 | −422 ± 23 | 0.0 ± 0.5 | −52 ± 27 |
| 100 lengths, matched; with its limit | +102 ± 21 | −20 ± 12 | −171 ± 18 | +0.1 ± 0.6 | +55 ± 22 |
| 1000 days, matched; without a limit | −251 ± 59 | −488 ± 69 | −111.9 ± 8.8 | +24.8 ± 9.3 | −432 ± 63 |
| 1000 days, matched; with its limit | −49 ± 36 | −333 ± 56 | +132 ± 31 | −435 ± 37 | −215 ± 67 |
| 1000 days, whole; without a limit | −220 ± 39 | −175 ± 40 | −110 ± 10 | −382 ± 29 | −665 ± 120 |
| 300 days, matched; 5th neighbour, 0.25 km | −293 | −877 | chosen | −948 | −977 |
| 300 days, matched; 5th neighbour, 1 km | −291 | −828 | −413 | −948 | −963 |
| 300 days, matched; 5th neighbour, 2 km | chosen | chosen | −680 | −948 | −961 |
| 300 days, matched; 3rd neighbour, 5 km | −509 | −1098 | −1223 | chosen | −983 |
| 300 days, matched; 5th neighbour, 5 km | −516 | −1103 | −1228 | −946 | chosen |
| 300 days, matched; 10th neighbour, 5 km | −534 | −1113 | −1238 | −1442 | −977 |
| 300 days, matched; 20th neighbour, 5 km | −564 | −1134 | −1270 | −2577 | −990 |
| 300 days, matched; 40th neighbour, 5 km | −615 | −1179 | −1327 | −4454 | −1021 |

Table: Sensitivity of the background share (%). *Complete* gives the relative change from the main fit for the same targets, or the share itself where marked. For *second half alone*, the reference is a separate fit to the same targets with first-half events retained as potential parents. Both fits use full-catalogue bandwidths. With the first 35 % of the time used only for sources, the main fit is evaluated on the remaining targets. Each limit is compared with the complete fit in its own group {#tbl:others widths=80,18,18,18,18,18}
| Change | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| epicentres moved by 2 km: complete | −1.6 | +1.4 | −3.4 | – | −0.6 |
| magnitudes moved by 0.1: complete | −0.1 | −0.1 | 0.0 | −0.2 | −0.1 |
| second half alone: complete | +18.6 | +20.5 | +11.3 | +8.4 | +20.0 |
| first 35 % of the time only as sources: complete | −2.0 | −0.3 | +11.8 | −3.5 | −6.4 |
| first 35 % of the time only as sources: 100 lengths, whole | +6.5 | +2.9 | +4.7 | +0.1 | +5.6 |
| first 35 % of the time only as sources: 100 km, matched | −0.5 | −0.7 | −0.2 | +1.0 | −0.1 |
| first 35 % of the time only as sources: 300 days, matched | +37.4 | +46.0 | +13.8 | +13.5 | +34.8 |
| first 35 % of the time only as sources: 300 days, whole | +48.5 | +55.8 | +26.7 | +18.3 | +53.1 |
| background that changes in time, 4 years: complete | +1.0 | +0.4 | +0.8 | +0.4 | +1.7 |
| background that changes in time, 4 years: 100 lengths, whole | +6.7 | +4.0 | +8.1 | +0.1 | +4.4 |
| background that changes in time, 4 years: 100 km, matched | −1.1 | −0.8 | −1.2 | +0.9 | 0.0 |
| background that changes in time, 4 years: 300 days, matched | +24.5 | +32.4 | +12.6 | +7.9 | +22.1 |
| background that changes in time, 4 years: 300 days, whole | +35.8 | +42.0 | +24.5 | +11.7 | +35.1 |
| background in which every event counts for itself: complete | +5.2 | +3.9 | +8.9 | +7.6 | +4.9 |
| background in which every event counts for itself: 100 lengths, whole | +5.3 | +3.5 | +5.6 | 0.0 | +3.7 |
| background in which every event counts for itself: 100 km, matched | −1.0 | −0.7 | −0.8 | +0.5 | −0.2 |
| background in which every event counts for itself: 300 days, matched | +20.8 | +28.2 | +9.2 | +2.8 | +18.9 |
| background in which every event counts for itself: 300 days, whole | +30.8 | +37.0 | +18.9 | +5.8 | +31.7 |
| events without a place of their own kept, moved by 0.5 km: complete | – | – | share 25.8 | – | – |
| events without a place of their own kept, moved by 0.5 km: 100 lengths, whole | – | – | +14.2 | – | – |
| events without a place of their own kept, moved by 0.5 km: 100 km, matched | – | – | −2.1 | – | – |
| events without a place of their own kept, moved by 0.5 km: 300 days, matched | – | – | +14.3 | – | – |
| events without a place of their own kept, moved by 0.5 km: 300 days, whole | – | – | +29.9 | – | – |
| epicentres moved by 10 km: complete | – | – | – | −2.7 | – |
| events of all depths: complete | – | – | – | share 61.2 | share 36.1 |
| events of all depths: 100 lengths, whole | – | – | – | +0.1 | +7.7 |
| events of all depths: 100 km, matched | – | – | – | +0.8 | −2.1 |
| events of all depths: 300 days, matched | – | – | – | +6.9 | +22.0 |
| events of all depths: 300 days, whole | – | – | – | +10.7 | +59.1 |

Table: Synthetic catalogues with known parents, means over the $n$ catalogues of one model, in per cent. Model: fine or smooth background; law without end or that ends at 300 days and 100 km; fitted with the right background or with the other one. E: error of the background share, for the complete fit, 100 km (R), 300 days (T) and both, matched. C: change of the share by the limit. O: events whose most probable origin is the true one {#tbl:synthetic widths=52,8,14,14,14,16,14,14,14,14}
| Model | $n$ | E | E, R | E, T | E, both | C, R | C, T | O | O, T |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HS2011, fine, no end, right | 3 | +8.6 | +11.2 | +33.4 | +35.9 | +2.4 | +22.8 | 76.6 | 75.0 |
| HS2011, fine, no end, other | 3 | −4.0 | −1.6 | +30.0 | +32.3 | +2.5 | +35.4 | 76.8 | 75.2 |
| HS2011, fine, ends, right | 3 | −4.5 | −5.1 | +1.7 | +1.4 | −0.6 | +6.5 | 80.8 | 81.3 |
| HS2011, fine, ends, other | 3 | −10.6 | −11.3 | +0.7 | +0.2 | −0.7 | +12.6 | 80.3 | 81.2 |
| HS2011, smooth, no end, other | 3 | +12.0 | +15.4 | +43.1 | +46.3 | +3.1 | +27.8 | 75.2 | 73.0 |
| HS2011, smooth, no end, right | 3 | +3.6 | +6.6 | +40.6 | +43.3 | +2.9 | +35.8 | 76.0 | 73.3 |
| HS2011, smooth, ends, other | 3 | −5.9 | −6.3 | +0.2 | +0.2 | −0.5 | +6.5 | 80.3 | 81.0 |
| HS2011, smooth, ends, right | 3 | −6.4 | −7.0 | +1.1 | +0.8 | −0.6 | +8.1 | 80.4 | 81.2 |
| GC2025, fine, no end, right | 3 | +7.3 | +9.4 | +33.5 | +35.6 | +2.0 | +24.4 | 78.4 | 76.6 |
| GC2025, fine, no end, other | 3 | −3.9 | −1.9 | +31.1 | +33.0 | +2.1 | +36.4 | 78.5 | 76.7 |
| GC2025, fine, ends, right | 3 | −5.5 | −6.1 | +0.4 | +0.1 | −0.6 | +6.3 | 83.2 | 83.8 |
| GC2025, fine, ends, other | 3 | −11.6 | −12.3 | −0.5 | −1.0 | −0.8 | +12.6 | 82.6 | 83.7 |
| GC2025, smooth, no end, other | 3 | +8.1 | +10.3 | +40.3 | +42.4 | +2.1 | +29.8 | 77.3 | 74.9 |
| GC2025, smooth, no end, right | 3 | +2.0 | +4.0 | +38.6 | +40.5 | +1.9 | +35.9 | 78.0 | 75.1 |
| GC2025, smooth, ends, other | 3 | −5.8 | −6.2 | +0.1 | 0.0 | −0.4 | +6.3 | 82.3 | 83.0 |
| GC2025, smooth, ends, right | 3 | −6.1 | −6.5 | +0.7 | +0.4 | −0.4 | +7.2 | 82.4 | 83.1 |
| QTM, fine, no end, right | 3 | +9.6 | +11.6 | +30.5 | +32.7 | +1.9 | +19.1 | 76.4 | 74.8 |
| QTM, fine, no end, other | 3 | −9.3 | −7.3 | +19.6 | +21.7 | +2.2 | +31.8 | 76.1 | 74.7 |
| QTM, fine, ends, right | 3 | −1.1 | −3.7 | +4.0 | +1.6 | −2.7 | +5.2 | 77.8 | 78.4 |
| QTM, fine, ends, other | 3 | −15.5 | −18.5 | −3.2 | −5.9 | −3.6 | +14.5 | 76.3 | 77.9 |
| QTM, smooth, no end, other | 3 | +14.2 | +17.0 | +48.7 | +52.2 | +2.5 | +30.3 | 74.3 | 71.6 |
| QTM, smooth, no end, right | 3 | +4.9 | +8.1 | +41.2 | +44.5 | +3.0 | +34.5 | 75.2 | 72.2 |
| QTM, smooth, ends, other | 3 | +0.2 | −4.5 | +4.3 | 0.0 | −4.8 | +4.1 | 76.2 | 76.8 |
| QTM, smooth, ends, right | 3 | −1.2 | −5.1 | +5.1 | +1.5 | −3.9 | +6.4 | 76.3 | 77.1 |
| ComCat, fine, no end, right | 3 | +2.4 | +4.2 | +8.9 | +10.4 | +1.7 | +6.4 | 89.6 | 89.0 |
| ComCat, fine, no end, other | 3 | −9.5 | −8.1 | +7.0 | +8.4 | +1.5 | +18.3 | 88.2 | 88.8 |
| ComCat, fine, ends, right | 3 | −1.4 | −1.4 | +0.7 | +0.7 | 0.0 | +2.2 | 93.6 | 93.8 |
| ComCat, fine, ends, other | 3 | −10.4 | −10.4 | −1.1 | −1.1 | 0.0 | +10.4 | 92.2 | 93.6 |
| ComCat, smooth, no end, other | 3 | +11.3 | +14.9 | +36.9 | +39.4 | +3.2 | +23.0 | 79.1 | 75.8 |
| ComCat, smooth, no end, right | 3 | −0.4 | +2.6 | +34.2 | +36.5 | +2.9 | +34.7 | 80.1 | 76.1 |
| ComCat, smooth, ends, other | 3 | −1.5 | −1.4 | +0.4 | +0.5 | +0.1 | +1.9 | 93.4 | 93.6 |
| ComCat, smooth, ends, right | 3 | −4.0 | −3.9 | −0.5 | −0.4 | 0.0 | +3.7 | 93.3 | 93.6 |
| GeoNet, fine, no end, right | 3 | +6.2 | +9.4 | +24.3 | +27.5 | +3.0 | +17.1 | 73.7 | 73.5 |
| GeoNet, fine, no end, other | 3 | +4.2 | +6.9 | +25.0 | +27.4 | +2.5 | +19.9 | 73.9 | 73.6 |
| GeoNet, fine, ends, right | 3 | −8.8 | −9.1 | +0.8 | +0.8 | −0.3 | +10.5 | 79.1 | 79.3 |
| GeoNet, fine, ends, other | 3 | −9.2 | −9.6 | +1.5 | +1.2 | −0.5 | +11.9 | 79.3 | 79.4 |
| GeoNet, smooth, no end, other | 3 | +4.6 | +8.1 | +25.5 | +28.8 | +3.4 | +20.0 | 73.2 | 72.9 |
| GeoNet, smooth, no end, right | 3 | +4.5 | +7.3 | +26.4 | +29.0 | +2.7 | +21.0 | 73.5 | 73.1 |
| GeoNet, smooth, ends, other | 3 | −11.8 | −11.8 | −0.8 | −0.6 | −0.1 | +12.4 | 78.5 | 78.9 |
| GeoNet, smooth, ends, right | 3 | −9.7 | −10.0 | +0.7 | +0.6 | −0.4 | +11.5 | 79.0 | 79.2 |

Table: Errors and changes of the background share over all the synthetic catalogues of one kind; errors in per cent of the true share, changes in per cent of the share of the complete fit, limits matched. The article quotes the mean absolute errors. Kinds and fits as in @tbl:synthetic {#tbl:errors widths=32,8,33,33,34,33}
| Model | $n$ | Complete | 100 km | 300 days | 300 days and 100 km |
|---|---:|---:|---:|---:|---:|
| *Error of the share: mean; mean of the absolute errors (smallest to largest error)* |  |  |  |  |  |
| fine, no end, right | 15 | +6.8; 6.8 (+2.2 to +10.0) | +9.2; 9.2 (+3.7 to +12.1) | +26.1; 26.1 (+8.7 to +36.3) | +28.4; 28.4 (+10.3 to +38.7) |
| fine, no end, other | 15 | −4.5; 6.2 (−10.5 to +5.6) | −2.4; 5.2 (−9.2 to +8.0) | +22.5; 22.5 (+6.9 to +33.8) | +24.6; 24.6 (+8.3 to +36.0) |
| fine, ends, right | 15 | −4.3; 4.3 (−9.3 to −0.7) | −5.1; 5.1 (−9.5 to −1.4) | +1.5; 1.5 (0.0 to +4.2) | +0.9; 1.0 (−0.3 to +2.0) |
| fine, ends, other | 15 | −11.5; 11.5 (−17.1 to −8.5) | −12.4; 12.4 (−20.3 to −8.8) | −0.5; 1.4 (−4.6 to +2.2) | −1.3; 1.9 (−7.6 to +2.0) |
| smooth, no end, right | 15 | +2.9; 3.1 (−0.8 to +5.1) | +5.7; 5.7 (+2.4 to +8.4) | +36.2; 36.2 (+25.9 to +44.3) | +38.8; 38.8 (+28.3 to +47.4) |
| smooth, no end, other | 15 | +10.0; 10.0 (+4.0 to +14.4) | +13.1; 13.1 (+7.4 to +17.3) | +38.9; 38.9 (+25.0 to +49.7) | +41.8; 41.8 (+28.1 to +53.1) |
| smooth, ends, right | 15 | −5.5; 5.5 (−10.5 to −0.4) | −6.5; 6.5 (−10.9 to −3.6) | +1.4; 1.6 (−0.6 to +5.7) | +0.6; 0.8 (−0.6 to +2.4) |
| smooth, ends, other | 15 | −5.0; 5.3 (−12.8 to +1.3) | −6.1; 6.1 (−13.1 to −1.2) | +0.8; 1.3 (−1.5 to +5.2) | 0.0; 0.7 (−2.1 to +1.3) |
| *Change of the share by the limit: mean (smallest to largest change)* |  |  |  |  |  |
| fine, no end, right | 15 | – | +2.2 (+1.4 to +3.5) | +18.0 (+6.1 to +28.3) | +20.1 (+7.6 to +30.4) |
| fine, no end, other | 15 | – | +2.2 (+1.3 to +3.2) | +28.4 (+17.4 to +40.7) | +30.5 (+19.1 to +43.0) |
| fine, ends, right | 15 | – | −0.8 (−2.8 to +0.1) | +6.1 (+2.1 to +10.6) | +5.5 (+2.1 to +10.6) |
| fine, ends, other | 15 | – | −1.1 (−3.9 to 0.0) | +12.4 (+10.0 to +15.0) | +11.4 (+9.9 to +12.8) |
| smooth, no end, right | 15 | – | +2.7 (+1.2 to +3.3) | +32.4 (+20.6 to +41.4) | +34.9 (+22.9 to +43.7) |
| smooth, no end, other | 15 | – | +2.8 (+1.3 to +3.8) | +26.2 (+19.7 to +34.6) | +28.8 (+22.5 to +37.0) |
| smooth, ends, right | 15 | – | −1.0 (−4.3 to +0.1) | +7.4 (+3.3 to +11.9) | +6.5 (+2.4 to +11.7) |
| smooth, ends, other | 15 | – | −1.1 (−5.3 to +0.2) | +6.3 (+1.7 to +13.0) | +5.4 (−0.4 to +13.1) |

Table: The background chosen in the synthetic catalogues, by the events between 50 and 70 % of the time as in the observed ones: number of catalogues, of 15 in each row, that chose each version; in bold, the version from which they were drawn. The last two columns give the distance, in per cent, between the background share fitted with the chosen version and that fitted with the right one, both on the first half of the time. This count was added after the results were known {#tbl:chosen widths=38,14,14,14,14,14,14,14,14,12,14}
| Background and law | 5th, 0.25 km | 5th, 1 km | 5th, 2 km | 3rd, 5 km | 5th, 5 km | 10th, 5 km | 20th, 5 km | 40th, 5 km | Mean | Largest |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fine, law without end | 0 | **0** | 5 | 3 | 3 | 4 | 0 | 0 | 4.3 | 9.8 |
| fine, law that ends | 0 | **0** | 8 | 3 | 0 | 4 | 0 | 0 | 1.9 | 6.0 |
| smooth, law without end | 0 | 0 | 0 | 0 | 1 | 6 | **7** | 1 | 1.8 | 7.6 |
| smooth, law that ends | 0 | 0 | 0 | 0 | 2 | 7 | **6** | 0 | 0.8 | 4.6 |

Table: The same end in the observed catalogue and in the synthetic ones made from it: a law that ends at 300 days and 100 km, matched, against the law without an end, both fitted with the same background, fine (5th neighbour, at least 1 km) or smooth (20th neighbour, at least 5 km). Change of the background share in per cent, and difference of the log-likelihood of the whole catalogue (positive if the law that ends fits better). Three synthetic catalogues of each model. This comparison was added after the results were known {#tbl:compared widths=37,17,25,29,16,26,26}
| Catalogue and background | Change, observed | Change, synthetic: law ends | Change, synthetic: no end | Log-lik., observed | Log-lik., synthetic: law ends | Log-lik., synthetic: no end |
|---|---:|---:|---:|---:|---:|---:|
| HS2011, $M$ ≥ 3, fine | +19.5 | +6.4, +6.1, +6.0 | +27.1, +23.0, +25.2 | −169 | +526, +449, +492 | −563, −423, −478 |
| HS2011, $M$ ≥ 3, smooth | +30.3 | +8.2, +7.8, +7.1 | +39.7, +33.6, +41.9 | −545 | +510, +558, +611 | −1055, −943, −1198 |
| GC2025, $M$ ≥ 3, fine | +23.6 | +5.6, +5.6, +6.6 | +24.8, +23.7, +30.4 | −404 | +506, +524, +528 | −672, −517, −815 |
| GC2025, $M$ ≥ 3, smooth | +34.5 | +6.6, +8.2, +6.0 | +38.3, +31.1, +43.7 | −960 | +576, +635, +589 | −1423, −1159, −1552 |
| QTM, $M$ ≥ 2, fine | +20.1 | +2.3, +3.2, +2.7 | +20.9, +20.1, +22.3 | +185 | +1130, +1032, +1062 | −677, −626, −727 |
| QTM, $M$ ≥ 2, smooth | +30.6 | +3.2, +2.8, +2.4 | +37.8, +36.6, +38.9 | −828 | +1389, +1306, +1453 | −2191, −2252, −2280 |
| ComCat, $M$ ≥ 5.5, fine | +9.5 | +2.2, +2.3, +2.1 | +7.6, +7.9, +7.8 | −916 | +262, +246, +256 | −1012, −1095, −790 |
| ComCat, $M$ ≥ 5.5, smooth | +47.0 | +3.8, +4.1, +3.4 | +36.1, +36.7, +38.1 | −2437 | +351, +368, +391 | −2768, −2509, −2930 |
| GeoNet, $M$ ≥ 3.5, fine | +19.3 | +10.6, +10.5, +10.4 | +19.4, +20.3, +20.4 | −585 | +394, +392, +380 | −400, −442, −380 |
| GeoNet, $M$ ≥ 3.5, smooth | +22.0 | +11.6, +10.9, +11.7 | +22.9, +22.9, +24.7 | −586 | +476, +414, +513 | −406, −464, −551 |

Table: Laws that end at one lag or at one distance, matched, against the law without an end: difference of the log-likelihood of the later events with its dispersion, for laws and backgrounds fitted on the first 70 % of the time. Positive if the law that ends predicts better. These fits were added after the results were known {#tbl:ends-later widths=25,29,29,29,29,29}
| End | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| 100 days | −829 ± 193 | −1576 ± 217 | −771 ± 88 | −1346 ± 85 | −1845 ± 367 |
| 200 days | −475 ± 116 | −1147 ± 157 | −428 ± 65 | −1037 ± 71 | −1273 ± 260 |
| 300 days | −341 ± 87 | −876 ± 119 | −221 ± 58 | −882 ± 59 | −976 ± 204 |
| 500 days | −201 ± 58 | −627 ± 90 | −6 ± 31 | −690 ± 46 | −624 ± 138 |
| 700 days | −122 ± 45 | −460 ± 71 | +66 ± 29 | −555 ± 43 | −428 ± 109 |
| 1000 days | −49 ± 36 | −333 ± 56 | +132 ± 31 | −435 ± 37 | −215 ± 67 |
| 1500 days | +40 ± 38 | −172 ± 38 | +156 ± 29 | −302 ± 29 | −58 ± 40 |
| 2000 days | +66 ± 33 | −117 ± 32 | +128 ± 20 | −237 ± 26 | +61 ± 31 |
| 3000 days | +84 ± 30 | −57 ± 31 | +1 ± 8 | −146 ± 16 | +144 ± 32 |
| 4000 days | +106 ± 25 | −17 ± 31 | – | −95 ± 12 | +183 ± 30 |
| 5000 days | +98 ± 18 | +12 ± 24 | – | −54 ± 8 | +189 ± 30 |
| 7000 days | +46 ± 8 | +23 ± 24 | – | −33 ± 4 | +143 ± 22 |
| 10,000 days | +2.01 ± 0.98 | +40 ± 10 | – | −19 ± 3 | +43 ± 13 |
| 25 km | +105 ± 24 | −21 ± 14 | −89 ± 11 | −4580 ± 575 | −525 ± 199 |
| 50 km | +76 ± 17 | +1 ± 9 | −22 ± 7 | −1132 ± 236 | −65 ± 46 |
| 70 km | +70 ± 14 | +1 ± 7 | +2 ± 7 | −522 ± 130 | −8 ± 24 |
| 100 km | +62 ± 13 | +2 ± 6 | +16 ± 7 | −193 ± 85 | +38 ± 14 |
| 150 km | +57 ± 10 | −2 ± 5 | +21 ± 6 | −74 ± 39 | +51 ± 15 |
| 200 km | +53 ± 8 | −2 ± 5 | +21 ± 5 | −34 ± 23 | +43 ± 13 |
| 300 km | +42 ± 7 | −2 ± 4 | +19 ± 4 | −17 ± 12 | +38 ± 12 |
| 400 km | +34 ± 6 | −3 ± 4 | +16 ± 3 | −10 ± 7 | +30 ± 10 |
| 700 km | +22 ± 4 | −2 ± 2 | +10 ± 2 | +2 ± 2 | +16 ± 6 |
| 1000 km | +15 ± 3 | −2 ± 2 | +8 ± 2 | 0 ± 1 | +11 ± 5 |
| 2000 km | +7 ± 2 | −1 ± 1 | +4 ± 1 | +0.1 ± 0.1 | +5 ± 2 |

Table: Retrospective event scores S with their dispersion. Each law was scaled to the total number of later events observed. For changes with the rescaled block integral see @tbl:score-changes. The first row gives the integrated intensity of the complete law before scaling and the observed count. The gains of @tbl:ends-later add the reduction in the cost of matching that count {#tbl:ends-place widths=36,27,27,27,27,27}
| End | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| None: integral and count | 11,528 and 9578 | 11,608 and 8804 | 12,390 and 9249 | 18,531 and 19,701 | 24,014 and 17,368 |
| 100 days | −845 ± 330 | −1654 ± 342 | −850 ± 77 | −1314 ± 101 | −2047 ± 616 |
| 200 days | −498 ± 230 | −1245 ± 318 | −556 ± 57 | −1004 ± 85 | −1477 ± 441 |
| 300 days | −368 ± 187 | −986 ± 270 | −372 ± 54 | −850 ± 71 | −1179 ± 377 |
| 500 days | −238 ± 151 | −749 ± 236 | −179 ± 42 | −659 ± 53 | −824 ± 281 |
| 700 days | −171 ± 135 | −589 ± 212 | −116 ± 42 | −526 ± 47 | −626 ± 237 |
| 1000 days | −107 ± 114 | −456 ± 176 | −55 ± 39 | −408 ± 44 | −409 ± 175 |
| 1500 days | −21 ± 86 | −282 ± 125 | −22 ± 38 | −278 ± 35 | −237 ± 118 |
| 2000 days | +3 ± 72 | −216 ± 96 | +2 ± 43 | −215 ± 33 | −104 ± 92 |
| 3000 days | +22 ± 58 | −150 ± 69 | −9 ± 12 | −128 ± 26 | 0 ± 63 |
| 4000 days | +53 ± 45 | −107 ± 74 | – | −80 ± 22 | +52 ± 53 |
| 5000 days | +56 ± 30 | −73 ± 63 | – | −42 ± 15 | +75 ± 37 |
| 7000 days | +28 ± 12 | −52 ± 52 | – | −24 ± 8 | +56 ± 28 |
| 10,000 days | +1 ± 1 | +1 ± 24 | – | −15 ± 7 | +16 ± 14 |
| 25 km | +105 ± 28 | −19 ± 16 | −80 ± 12 | −4584 ± 660 | −570 ± 222 |
| 50 km | +74 ± 18 | 0 ± 9 | −22 ± 7 | −1135 ± 289 | −76 ± 54 |
| 70 km | +68 ± 14 | −1 ± 7 | −1 ± 7 | −526 ± 168 | −15 ± 29 |
| 100 km | +59 ± 13 | −1 ± 7 | +11 ± 7 | −195 ± 112 | +34 ± 14 |
| 150 km | +55 ± 10 | −6 ± 6 | +14 ± 6 | −76 ± 55 | +48 ± 13 |
| 200 km | +51 ± 9 | −6 ± 5 | +15 ± 5 | −35 ± 31 | +41 ± 11 |
| 300 km | +40 ± 8 | −6 ± 5 | +12 ± 4 | −17 ± 15 | +36 ± 10 |
| 400 km | +32 ± 7 | −6 ± 4 | +10 ± 3 | −10 ± 9 | +29 ± 8 |
| 700 km | +20 ± 5 | −4 ± 3 | +7 ± 2 | +2 ± 2 | +15 ± 6 |
| 1000 km | +14 ± 3 | −4 ± 2 | +5 ± 2 | 0 ± 1 | +10 ± 4 |
| 2000 km | +7 ± 2 | −2.2 ± 1.0 | +3 ± 1 | +0.1 ± 0.1 | +5 ± 2 |

Table: The same laws fitted to the whole catalogue: difference of the log-likelihood and, in brackets, change of the background share in per cent, both against the law without an end {#tbl:ends widths=25,29,29,29,29,29}
| End | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| 100 days | −1972 (+36.5) | −3718 (+44.8) | −27 (+22.2) | −1024 (+12.0) | −2743 (+32.0) |
| 200 days | −927 (+28.5) | −2169 (+36.3) | +394 (+16.0) | −613 (+9.6) | −1742 (+25.7) |
| 300 days | −569 (+24.1) | −1516 (+31.1) | +519 (+12.6) | −449 (+8.2) | −1239 (+22.1) |
| 500 days | −159 (+18.7) | −780 (+25.0) | +590 (+8.5) | −290 (+6.7) | −700 (+17.6) |
| 700 days | +16 (+15.4) | −436 (+21.2) | +474 (+6.4) | −202 (+5.6) | −428 (+14.8) |
| 1000 days | +132 (+12.0) | −219 (+17.4) | +467 (+4.0) | −150 (+4.6) | −179 (+11.7) |
| 1500 days | +229 (+8.4) | +25 (+13.2) | +295 (+2.0) | −103 (+3.5) | −9 (+8.6) |
| 2000 days | +211 (+6.2) | +64 (+10.6) | +175 (+0.9) | −77 (+2.8) | +75 (+6.5) |
| 3000 days | +185 (+3.7) | +101 (+7.3) | +8 (+0.1) | −44 (+2.0) | +148 (+3.7) |
| 4000 days | +161 (+2.2) | +107 (+5.2) | – | −29 (+1.4) | +191 (+2.0) |
| 5000 days | +119 (+1.3) | +111 (+3.8) | – | −10 (+1.0) | +210 (+0.9) |
| 7000 days | +41 (+0.5) | +49 (+2.3) | – | −6 (+0.5) | +144 (0.0) |
| 10,000 days | +2 (0.0) | +33 (+0.7) | – | −2 (+0.2) | +39 (0.0) |
| 25 km | +370 (+1.3) | +82 (+0.9) | +81 (+1.1) | −13,990 (+13.0) | −1205 (+4.5) |
| 50 km | +308 (−0.2) | +165 (−0.3) | +185 (−0.3) | −3918 (+3.8) | −95 (+1.3) |
| 70 km | +277 (−0.8) | +154 (−0.7) | +215 (−0.8) | −2090 (+2.0) | +43 (+0.5) |
| 100 km | +244 (−1.2) | +135 (−0.9) | +219 (−1.2) | −1055 (+0.9) | +95 (−0.1) |
| 150 km | +225 (−1.6) | +131 (−1.1) | +188 (−1.2) | −430 (+0.4) | +110 (−0.5) |
| 200 km | +206 (−1.7) | +120 (−1.2) | +167 (−1.2) | −212 (+0.2) | +95 (−0.6) |
| 300 km | +176 (−1.8) | +102 (−1.1) | +134 (−1.0) | −64 (+0.1) | +78 (−0.6) |
| 400 km | +150 (−1.7) | +84 (−1.0) | +110 (−0.9) | −49 (+0.1) | +61 (−0.6) |
| 700 km | +99 (−1.2) | +51 (−0.6) | +71 (−0.6) | −16 (+0.1) | +36 (−0.4) |
| 1000 km | +71 (−0.9) | +36 (−0.5) | +52 (−0.5) | −5 (0.0) | +26 (−0.3) |
| 2000 km | +36 (−0.5) | +18 (−0.2) | +27 (−0.2) | 0 (0.0) | +11 (−0.1) |
Note: The change becomes smaller than 1 %, before rounding, from these time limits on: HS2011 7000 days (0.46 %); GC2025 10,000 days (0.72 %); QTM 2000 days (0.89 %); ComCat 5000 days (0.98 %); GeoNet 5000 days (0.90 %).

Table: The same laws fitted to 15 synthetic catalogues with the fine background whose law has no end, three made from each catalogue: smallest and largest difference of the log-likelihood of the whole synthetic catalogue {#tbl:ends-known-endless widths=25,29,29,29,29,29}
| End | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| 100 days | −999 to −912 | −1406 to −1142 | −1673 to −1512 | −508 to −406 | −687 to −585 |
| 200 days | −616 to −532 | −857 to −667 | −930 to −803 | −302 to −203 | −380 to −323 |
| 300 days | −447 to −352 | −644 to −436 | −654 to −558 | −247 to −139 | −251 to −213 |
| 500 days | −247 to −211 | −469 to −262 | −357 to −299 | −144 to −84 | −152 to −143 |
| 700 days | −167 to −144 | −334 to −219 | −245 to −186 | −98 to −48 | −100 to −94 |
| 1000 days | −103 to −98 | −224 to −166 | −144 to −79 | −57 to −26 | −69 to −55 |
| 1500 days | −68 to −44 | −152 to −108 | −64 to −39 | −43 to −10 | −44 to −22 |
| 2000 days | −24 to −17 | −91 to −87 | −20 to −15 | −30 to −8 | −25 to −15 |
| 3000 days | −8 to −2 | −55 to −18 | −3 to +3 | −13 to +1 | −8 to 0 |
| 4000 days | −1 to +4 | −30 to −8 | – | −11 to −5 | 0 to +1 |
| 5000 days | −2 to +7 | −22 to −2 | – | −9 to +2 | −3 to +2 |
| 7000 days | +1 to +4 | −19 to +3 | – | −5 to +1 | −2 to +4 |
| 10,000 days | 0 to +1 | −9 to +3 | – | −1 to +1 | 0 to +2 |
| 25 km | −605 to −446 | −755 to −478 | −365 to −257 | −8293 to −6471 | −2205 to −1766 |
| 50 km | −259 to −160 | −306 to −207 | −183 to −132 | −3202 to −2328 | −645 to −530 |
| 70 km | −170 to −94 | −237 to −139 | −139 to −88 | −1776 to −1270 | −377 to −279 |
| 100 km | −125 to −72 | −181 to −85 | −90 to −68 | −936 to −557 | −194 to −178 |
| 150 km | −82 to −53 | −143 to −66 | −59 to −55 | −446 to −184 | −110 to −88 |
| 200 km | −68 to −43 | −123 to −41 | −47 to −31 | −239 to −101 | −73 to −49 |
| 300 km | −49 to −27 | −101 to −36 | −38 to −24 | −97 to −37 | −55 to −22 |
| 400 km | −36 to −22 | −89 to −28 | −34 to −15 | −30 to −6 | −39 to −18 |
| 700 km | −19 to −17 | −51 to −17 | −26 to −15 | −11 to −4 | −22 to −7 |
| 1000 km | −20 to −8 | −36 to −8 | −20 to −13 | −12 to 0 | −13 to −4 |
| 2000 km | −11 to −4 | −24 to −1 | −18 to −5 | −1 to 0 | −12 to −4 |

Table: The same laws fitted to 15 synthetic catalogues with the fine background whose law ends at 300 days and 100 km, three made from each catalogue: smallest and largest difference of the log-likelihood of the whole synthetic catalogue {#tbl:ends-known-ends widths=25,29,29,29,29,29}
| End | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| 100 days | −349 to −317 | −519 to −420 | −905 to −785 | −145 to −129 | −252 to −224 |
| 200 days | +229 to +235 | +138 to +205 | +374 to +496 | +22 to +60 | +121 to +143 |
| 300 days | +396 to +452 | +455 to +461 | +894 to +966 | +126 to +139 | +252 to +256 |
| 500 days | +272 to +307 | +313 to +337 | +579 to +635 | +84 to +97 | +166 to +175 |
| 700 days | +204 to +236 | +242 to +253 | +405 to +440 | +61 to +72 | +126 to +127 |
| 1000 days | +154 to +177 | +173 to +190 | +259 to +275 | +43 to +53 | +80 to +89 |
| 1500 days | +101 to +110 | +114 to +125 | +123 to +130 | +28 to +40 | +41 to +62 |
| 2000 days | +68 to +80 | +84 to +93 | +52 to +64 | +18 to +35 | +31 to +43 |
| 3000 days | +43 to +50 | +44 to +57 | +5 to +6 | +10 to +22 | +18 to +21 |
| 4000 days | +26 to +32 | +28 to +35 | – | +7 to +15 | +11 to +19 |
| 5000 days | +16 to +18 | +19 to +28 | – | +2 to +9 | +7 to +17 |
| 7000 days | +4 to +8 | +8 to +16 | – | +3 to +6 | +1 to +8 |
| 10,000 days | 0 to 0 | −2 to +6 | – | +1 to +3 | 0 to +3 |
| 25 km | −464 to −394 | −514 to −365 | −301 to −143 | −7158 to −6780 | −2462 to −2141 |
| 50 km | −106 to −63 | −125 to −24 | +22 to +63 | −2074 to −1852 | −488 to −434 |
| 70 km | −3 to +12 | −21 to +22 | +80 to +127 | −759 to −520 | −131 to −71 |
| 100 km | +55 to +78 | +47 to +76 | +137 to +164 | +111 to +127 | +128 to +144 |
| 150 km | +44 to +56 | +34 to +58 | +124 to +146 | +37 to +44 | +71 to +89 |
| 200 km | +43 to +52 | +32 to +49 | +116 to +133 | +15 to +17 | +55 to +71 |
| 300 km | +36 to +43 | +25 to +40 | +96 to +112 | +3 to +6 | +46 to +53 |
| 400 km | +32 to +36 | +20 to +32 | +83 to +96 | 0 to +3 | +41 to +45 |
| 700 km | +22 to +24 | +12 to +19 | +56 to +64 | 0 to +1 | +27 to +30 |
| 1000 km | +16 to +17 | +8 to +13 | +41 to +46 | 0 to 0 | +21 to +21 |
| 2000 km | +8 to +8 | +4 to +6 | +21 to +24 | 0 to 0 | +9 to +12 |

Table: For each law, the integral of its conditional intensity over the later period as events occurred, the gain G against the complete law, its dispersion in 20 and 10 consecutive blocks and the correlation of adjacent gains in the 20 blocks. *By count* gives the reduction in the cost of matching the observed count. *By place and time* gives the remaining gain S after scaling both integrals to that count. The 10-block dispersions, correlations and decomposition were added after the results were known {#tbl:parts widths=54,17,16,15,15,19,17,23}
| Catalogue and law | Integral | Gain | Spread, 20 | Spread, 10 | Correlation | By count | By place and time |
|---|---:|---:|---:|---:|---:|---:|---:|
| HS2011, complete | 11,528 | – | – | – | – | – | – |
| HS2011, complete, own Gaussian included | 11,544 | −47 | 6 | 7 | +0.30 | −3 | −44 ± 18 |
| HS2011, 100 lengths, whole | 11,607 | −55 | 13 | 16 | +0.39 | −14 | −41 ± 26 |
| HS2011, 100 km, matched | 11,515 | +62 | 13 | 15 | +0.20 | +2 | +59 ± 13 |
| HS2011, 300 days, matched | 11,360 | −341 | 87 | 117 | +0.63 | +27 | −368 ± 187 |
| HS2011, 300 days, whole | 11,536 | −568 | 89 | 118 | +0.67 | −1 | −566 ± 163 |
| HS2011, 100 lengths, matched | 11,514 | +102 | 21 | 25 | +0.01 | +2 | +100 ± 22 |
| HS2011, 1000 days, matched | 11,156 | −49 | 36 | 44 | +0.29 | +58 | −107 ± 114 |
| HS2011, 1000 days, whole | 11,523 | −220 | 39 | 51 | +0.64 | +1 | −221 ± 78 |
| GC2025, complete | 11,608 | – | – | – | – | – | – |
| GC2025, complete, own Gaussian included | 11,629 | −2 | 6 | 8 | +0.53 | −5 | +3 ± 9 |
| GC2025, 100 lengths, whole | 11,685 | +11 | 13 | 17 | +0.45 | −19 | +30 ± 18 |
| GC2025, 100 km, matched | 11,595 | +2 | 6 | 7 | +0.32 | +3 | −1 ± 7 |
| GC2025, 300 days, matched | 11,120 | −876 | 119 | 168 | +0.66 | +110 | −986 ± 270 |
| GC2025, 300 days, whole | 11,598 | −454 | 81 | 114 | +0.64 | +2 | −456 ± 132 |
| GC2025, 100 lengths, matched | 11,607 | −20 | 12 | 14 | +0.39 | 0 | −20 ± 14 |
| GC2025, 1000 days, matched | 11,054 | −333 | 56 | 78 | +0.45 | +124 | −456 ± 176 |
| GC2025, 1000 days, whole | 11,592 | −175 | 40 | 55 | +0.58 | +4 | −179 ± 70 |
| QTM, complete | 12,390 | – | – | – | – | – | – |
| QTM, complete, own Gaussian included | 12,563 | −138 | 11 | 13 | +0.11 | −45 | −93 ± 9 |
| QTM, 100 lengths, whole | 12,513 | −148 | 19 | 22 | +0.19 | −32 | −117 ± 28 |
| QTM, 100 km, matched | 12,367 | +16 | 7 | 7 | +0.02 | +6 | +11 ± 7 |
| QTM, 300 days, matched | 11,743 | −221 | 58 | 80 | +0.34 | +151 | −372 ± 54 |
| QTM, 300 days, whole | 12,713 | −534 | 37 | 40 | +0.20 | −85 | −449 ± 27 |
| QTM, 100 lengths, matched | 12,442 | −171 | 18 | 19 | −0.06 | −13 | −158 ± 21 |
| QTM, 1000 days, matched | 11,566 | +132 | 31 | 33 | +0.02 | +187 | −55 ± 39 |
| QTM, 1000 days, whole | 12,475 | −110 | 10 | 12 | +0.22 | −22 | −88 ± 8 |
| ComCat, complete | 18,531 | – | – | – | – | – | – |
| ComCat, complete, own Gaussian included | 18,325 | −292 | 28 | 33 | +0.42 | −14 | −278 ± 29 |
| ComCat, 100 lengths, whole | 18,527 | +1 | 1 | 2 | +0.21 | 0 | +2 ± 1 |
| ComCat, 100 km, matched | 18,573 | −193 | 85 | 83 | −0.03 | +3 | −195 ± 112 |
| ComCat, 300 days, matched | 18,105 | −882 | 59 | 61 | +0.23 | −32 | −850 ± 71 |
| ComCat, 300 days, whole | 18,218 | −689 | 46 | 48 | +0.26 | −23 | −666 ± 47 |
| ComCat, 100 lengths, matched | 18,529 | 0 | 1 | 1 | +0.37 | 0 | 0 ± 1 |
| ComCat, 1000 days, matched | 18,162 | −435 | 37 | 37 | +0.23 | −27 | −408 ± 44 |
| ComCat, 1000 days, whole | 18,305 | −382 | 29 | 31 | +0.25 | −16 | −367 ± 30 |
| GeoNet, complete | 24,014 | – | – | – | – | – | – |
| GeoNet, complete, own Gaussian included | 24,027 | −137 | 24 | 33 | +0.48 | −4 | −134 ± 34 |
| GeoNet, 100 lengths, whole | 24,208 | −213 | 51 | 70 | +0.59 | −54 | −159 ± 36 |
| GeoNet, 100 km, matched | 23,997 | +38 | 14 | 19 | +0.61 | +5 | +34 ± 14 |
| GeoNet, 300 days, matched | 23,247 | −976 | 204 | 261 | +0.63 | +203 | −1179 ± 377 |
| GeoNet, 300 days, whole | 23,669 | −1236 | 207 | 282 | +0.52 | +94 | −1330 ± 368 |
| GeoNet, 100 lengths, matched | 24,026 | +55 | 22 | 30 | +0.50 | −3 | +59 ± 28 |
| GeoNet, 1000 days, matched | 23,282 | −215 | 67 | 90 | +0.60 | +194 | −409 ± 175 |
| GeoNet, 1000 days, whole | 23,778 | −665 | 120 | 163 | +0.50 | +64 | −729 ± 225 |
Note: Later events observed: HS2011 9578; GC2025 8804; QTM 9249; ComCat 19,701; GeoNet 17,368. Laws that end (matched) are used with their limit.

Table: Gain on later events as the sum of two terms. *Log rates* gives the change in the sum of log rates at the events. *Integral* gives the integrated intensity of the complete law minus that of the limited law over the later period. *Worst* denotes the one per cent of later events with the largest losses in log rate. We give their number, the change in their log rates, the change for the other events and their share of the total change in log rates. The integral is not allocated to individual events. This table was added after the results were known {#tbl:terms widths=40,18,20,22,17,20,22,15}
| Catalogue and law | Gain | Log rates | Integral | Worst: number | Worst: log rates | Others: log rates | Worst, % |
|---|---:|---:|---:|---:|---:|---:|---:|
| HS2011, 100 km | +61.5 | +48.6 | +12.9 | 96 | −24.0 | +72.6 | – |
| HS2011, 300 days | −341.1 | −508.6 | +167.5 | 96 | −322.8 | −185.8 | 63.5 |
| HS2011, 1000 days | −49.1 | −421.1 | +372.0 | 96 | −252.5 | −168.6 | 60.0 |
| GC2025, 100 km | +1.8 | −11.3 | +13.1 | 89 | −7.4 | −3.9 | 65.7 |
| GC2025, 300 days | −876.3 | −1364.7 | +488.5 | 89 | −359.8 | −1004.9 | 26.4 |
| GC2025, 1000 days | −332.8 | −887.4 | +554.6 | 89 | −285.8 | −601.6 | 32.2 |
| QTM, 100 km | +16.2 | −6.4 | +22.6 | 93 | −8.8 | +2.4 | 138.2 |
| QTM, 300 days | −220.8 | −867.8 | +647.0 | 93 | −335.8 | −532.0 | 38.7 |
| QTM, 1000 days | +132.0 | −691.9 | +823.8 | 93 | −242.3 | −449.5 | 35.0 |
| ComCat, 100 km | −192.8 | −151.1 | −41.7 | 198 | −339.2 | +188.1 | 224.5 |
| ComCat, 300 days | −882.1 | −1308.1 | +426.0 | 198 | −500.6 | −807.5 | 38.3 |
| ComCat, 1000 days | −435.1 | −803.6 | +368.6 | 198 | −302.9 | −500.7 | 37.7 |
| GeoNet, 100 km | +38.4 | +21.6 | +16.7 | 174 | −61.6 | +83.2 | – |
| GeoNet, 300 days | −976.0 | −1742.2 | +766.3 | 174 | −417.4 | −1324.8 | 24.0 |
| GeoNet, 1000 days | −214.6 | −946.4 | +731.8 | 174 | −301.9 | −644.5 | 31.9 |
Note: Matched limits. A dash: the log rates do not fall.

Table: Length in days of the 20 blocks of later events, and gain in each one of the law that ends at 300 days, matched, against the complete law {#tbl:blocks widths=12,17,15,17,15,17,15,17,15,17,15}
| Block | HS2011, days | gain | GC2025, days | gain | QTM, days | gain | ComCat, days | gain | GeoNet, days | gain |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 311.2 | −18.8 | 264.4 | −65.3 | 53.4 | −2.6 | 275.8 | −43.5 | 311.6 | −8.8 |
| 2 | 321.7 | −7.8 | 366.0 | −75.6 | 56.0 | −6.3 | 262.1 | −48.6 | 365.7 | −40.0 |
| 3 | 347.3 | −36.0 | 431.9 | −72.5 | 51.2 | −1.4 | 251.8 | −41.0 | 192.0 | −28.3 |
| 4 | 282.2 | −41.7 | 486.3 | −61.0 | 48.5 | −13.0 | 265.6 | −30.9 | 69.2 | +7.1 |
| 5 | 309.0 | −29.0 | 430.3 | −49.0 | 75.9 | +6.0 | 266.4 | −29.2 | 1.7 | −4.3 |
| 6 | 309.7 | −15.9 | 437.6 | −53.5 | 72.2 | +3.5 | 297.5 | −26.0 | 10.5 | +4.5 |
| 7 | 233.1 | −38.1 | 144.5 | −14.1 | 55.7 | −25.5 | 233.1 | −29.7 | 87.7 | −5.1 |
| 8 | 264.7 | −38.2 | 0.3 | −0.4 | 57.9 | −23.9 | 284.1 | −53.4 | 252.1 | −39.6 |
| 9 | 211.8 | −33.3 | 0.2 | −22.5 | 55.4 | +1.6 | 258.1 | −56.9 | 352.7 | −106.7 |
| 10 | 202.9 | −35.6 | 0.9 | −11.1 | 38.4 | −12.6 | 248.2 | −33.8 | 263.4 | −57.7 |
| 11 | 95.3 | −12.5 | 4.6 | +3.9 | 58.1 | +9.2 | 251.5 | −49.3 | 275.1 | −58.1 |
| 12 | 0.8 | −17.8 | 23.1 | −2.2 | 26.0 | −7.1 | 315.9 | −53.6 | 190.4 | −52.4 |
| 13 | 1.7 | −4.6 | 169.7 | −59.4 | 53.4 | −16.8 | 161.5 | −33.9 | 139.6 | −31.5 |
| 14 | 4.3 | +8.9 | 212.9 | −44.6 | 29.7 | −18.2 | 211.1 | −52.3 | 5.4 | −2.0 |
| 15 | 13.2 | +13.5 | 176.4 | −62.1 | 69.8 | −42.0 | 247.4 | −57.9 | 62.2 | −8.8 |
| 16 | 24.2 | +21.1 | 294.4 | −53.3 | 55.1 | −32.7 | 255.8 | −63.9 | 283.0 | −102.7 |
| 17 | 32.7 | +0.3 | 468.6 | −76.4 | 65.0 | −13.6 | 248.7 | −48.3 | 363.8 | −81.6 |
| 18 | 83.7 | −6.7 | 388.7 | −66.3 | 60.2 | −13.4 | 305.7 | −57.5 | 348.7 | −114.1 |
| 19 | 119.2 | −6.0 | 232.5 | −38.9 | 55.9 | −6.4 | 239.5 | −56.8 | 339.0 | −143.0 |
| 20 | 172.0 | −42.8 | 396.4 | −52.1 | 58.0 | −5.8 | 160.5 | −15.9 | 359.1 | −102.9 |
| All | 3341 | −341.1 | 4930 | −876.3 | 1096 | −220.8 | 5040 | −882.1 | 4273 | −976.0 |
Note: Consecutive blocks of nearly equal size (HS2011 478 or 479; GC2025 440 or 441; QTM 462 or 463; ComCat 985 or 986; GeoNet 868 or 869 events). A border lies halfway between the last event of one block and the first of the next. Each gain sums the changes in log rates at the events and adds the complete law’s integrated intensity minus the limited law’s in that block. The gains of the other laws are in later_blocks.json and later_ends.json.

Table: The one per cent of the later events whose rate falls most under the law that ends at 300 days, matched, and their most probable origin under the complete law. This test was added after the results were known (Online Resource 3, section 9) {#tbl:worst widths=75,19,19,19,19,19}
| Quantity | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Later events | 9578 | 8804 | 9249 | 19,701 | 17,368 |
| Worst one per cent of them | 96 | 89 | 93 | 198 | 174 |
| Change of their log rates | −323 | −360 | −336 | −501 | −417 |
| Most probable origin older than 300 days, worst events (%) | 100.0 | 100.0 | 100.0 | 93.4 | 78.7 |
| Most probable origin older than 300 days, all later events (%) | 4.4 | 8.7 | 4.6 | 1.8 | 2.9 |
| Older origins of the worst events: different ones | 96 | 88 | 93 | 165 | 112 |
| Their magnitude, median | 3.0 | 2.9 | 2.0 | 5.6 | 5.2 |
| Their distance, median (km) | 0.15 | 0.10 | 0.06 | 8.28 | 2.47 |
| Their lag, median (days) | 888 | 955 | 694 | 657 | 788 |

Table: Backgrounds finer than those of the list, for the two catalogues that chose the finest one. *Score*: log-likelihood of the events between 50 and 70 % of the time, minus that of the version chosen. The other columns are for fits to the whole catalogue. These fits were added after the results were known {#tbl:finer widths=62,14,14,21,21,21,21}
| Catalogue and background | Score | Share | 100 km, matched | 300 days, matched | 1000 days, matched | 300 days, whole |
|---|---:|---:|---:|---:|---:|---:|
| QTM, 5th neighbour, 0.25 km (chosen) | 0 | 27.6 | −1.2 | +12.6 | +4.0 | +24.4 |
| QTM, 5th neighbour, 0.1 km | −71 | 28.6 | −1.1 | +10.4 | +2.9 | +22.0 |
| QTM, 3rd neighbour, 0.25 km | +8 | 28.1 | −1.2 | +11.1 | +3.2 | +22.7 |
| QTM, 3rd neighbour, 0.1 km | −122 | 29.5 | −1.1 | +8.0 | +1.8 | +19.4 |
| QTM, 10th neighbour, 0.1 km | −141 | 26.9 | −1.2 | +14.7 | +4.8 | +27.0 |
| ComCat, 3rd neighbour, 5 km (chosen) | 0 | 54.7 | +0.9 | +8.2 | +4.6 | +12.1 |
| ComCat, 2nd neighbour, 5 km | −88 | 54.4 | +1.2 | +8.4 | +4.6 | +12.5 |
| ComCat, 1st neighbour, 5 km | −629 | 51.5 | +2.7 | +12.0 | +6.8 | +17.4 |
| ComCat, 3rd neighbour, 2 km | −36 | 54.6 | +0.9 | +8.5 | +4.7 | +12.3 |

Table: Limits in two other forms of the model. $\alpha$ = ln 10: the productivity factor increases tenfold per magnitude unit, matching the inverse Gutenberg–Richter frequency scaling for $b$ = 1. *Background in time*: every Gaussian in space is multiplied by one in time around its event, with a standard deviation of 2, 5 or 10 years, so that the background changes in time in a different way at every place. *Gain*: log-likelihood minus that of the complete fit of the article. The changes are against the complete fit of the same form. *Same*: events that keep their most probable origin with 300 days, matched. These fits were added after the results were known {#tbl:forms widths=59,16,12,11,15.5,15.5,15.5,15.5,11}
| Catalogue and form | Gain | Share | $p$ | 100 km, matched | 300 days, matched | 1000 days, matched | 300 days, whole | Same |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HS2011, $\alpha$ = ln 10 | −15,105 | 30.7 | 1.097 | −26.0 | +13.5 | +5.8 | +19.7 | 95.1 |
| HS2011, background in time, 2 years | +1116 | 26.0 | 1.082 | −1.1 | +22.7 | +11.9 | +35.6 | 94.3 |
| HS2011, background in time, 5 years | +741 | 24.7 | 1.081 | −1.1 | +22.6 | +11.2 | +34.2 | 94.3 |
| HS2011, background in time, 10 years | +344 | 23.7 | 1.078 | −1.1 | +23.2 | +11.4 | +34.6 | 93.9 |
| GC2025, $\alpha$ = ln 10 | −17,637 | 26.6 | 1.101 | −3.4 | +20.5 | +10.3 | +26.9 | 93.8 |
| GC2025, background in time, 2 years | +587 | 22.3 | 1.079 | −0.9 | +35.4 | +20.2 | +47.9 | 92.1 |
| GC2025, background in time, 5 years | +808 | 22.1 | 1.082 | −0.8 | +32.9 | +18.7 | +43.6 | 92.3 |
| GC2025, background in time, 10 years | +602 | 21.8 | 1.082 | −0.8 | +31.3 | +17.6 | +41.3 | 92.4 |
| QTM, $\alpha$ = ln 10 | −25,367 | 37.9 | 1.067 | −14.5 | +5.0 | +1.0 | +11.3 | 95.9 |
| QTM, background in time, 2 years | +644 | 29.7 | 1.041 | −1.1 | +10.9 | +3.1 | +24.1 | 95.4 |
| QTM, background in time, 5 years | +274 | 28.3 | 1.036 | −1.1 | +11.8 | +3.7 | +23.7 | 95.2 |
| QTM, background in time, 10 years | +95 | 27.8 | 1.034 | −1.2 | +12.3 | +3.9 | +24.1 | 95.1 |
| ComCat, $\alpha$ = ln 10 | −5157 | 58.5 | 1.160 | −3.7 | +5.1 | +2.8 | +7.7 | 98.8 |
| ComCat, background in time, 2 years | −9972 | 37.9 | 0.976 | +8.5 | +38.8 | +29.0 | +53.9 | 89.0 |
| ComCat, background in time, 5 years | −4474 | 52.4 | 1.088 | +2.7 | +13.2 | +9.8 | +18.3 | 97.8 |
| ComCat, background in time, 10 years | −1463 | 55.2 | 1.127 | +1.2 | +7.9 | +4.9 | +11.9 | 99.0 |
| GeoNet, $\alpha$ = ln 10 | −14,949 | 40.9 | 1.120 | −17.6 | +11.6 | +6.1 | +17.1 | 96.9 |
| GeoNet, background in time, 2 years | +2168 | 35.1 | 1.097 | +0.1 | +20.7 | +12.1 | +32.3 | 96.6 |
| GeoNet, background in time, 5 years | +2230 | 34.9 | 1.098 | +0.1 | +19.0 | +10.7 | +30.1 | 97.1 |
| GeoNet, background in time, 10 years | +1674 | 34.0 | 1.092 | 0.0 | +19.2 | +10.2 | +31.0 | 97.1 |

Table: What chance does to the changes. For every catalogue, 20 synthetic catalogues were drawn from the complete fit and 20 from the law that ends at 300 days, at the main magnitude threshold. Each synthetic fit used one starting point and the smoothing chosen for the observed catalogue. Change of the background share by each limit in per cent: observed, and mean ± standard deviation of the synthetic catalogues, with the smallest and the largest one in brackets. The last two rows give the error of the share in their complete fits, in per cent of the true share. These fits were added after the results were known {#tbl:chance widths=40,26,26,26,26,26}
| Limit | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| 100 km, matched: observed | −1.2 | −0.9 | −1.2 | +0.9 | −0.1 |
| drawn, law without end | +3.0 ± 0.4 (+2.4 to +3.7) | +1.9 ± 0.3 (+1.1 to +2.4) | +1.0 ± 0.1 (+0.8 to +1.3) | +1.8 ± 0.1 (+1.5 to +2.0) | +1.7 ± 0.1 (+1.3 to +1.9) |
| drawn, law ends at 300 days | +3.0 ± 0.5 (+2.0 to +3.6) | +1.8 ± 0.2 (+1.3 to +2.1) | +1.1 ± 0.2 (+0.9 to +1.5) | +1.7 ± 0.1 (+1.4 to +1.8) | +1.8 ± 0.2 (+1.3 to +2.2) |
| 300 days, matched: observed | +24.1 | +31.1 | +12.6 | +8.2 | +22.1 |
| drawn, law without end | +33.5 ± 1.7 (+30.1 to +37.0) | +40.0 ± 2.1 (+36.2 to +43.8) | +13.1 ± 0.4 (+12.5 to +13.7) | +6.5 ± 0.2 (+6.0 to +6.9) | +23.7 ± 0.5 (+22.7 to +24.4) |
| drawn, law ends at 300 days | +9.8 ± 0.5 (+8.9 to +10.9) | +10.0 ± 0.5 (+9.2 to +11.1) | +4.2 ± 0.2 (+3.9 to +4.5) | +3.5 ± 0.1 (+3.2 to +3.8) | +15.9 ± 0.6 (+15.1 to +17.2) |
| 1000 days, matched: observed | +12.0 | +17.4 | +4.0 | +4.6 | +11.7 |
| drawn, law without end | +17.3 ± 0.9 (+15.3 to +19.0) | +22.9 ± 1.4 (+20.6 to +25.0) | +3.9 ± 0.1 (+3.6 to +4.1) | +3.4 ± 0.1 (+3.1 to +3.6) | +12.9 ± 0.3 (+12.4 to +13.4) |
| drawn, law ends at 300 days | +6.4 ± 0.3 (+6.0 to +7.0) | +7.2 ± 0.4 (+6.7 to +8.1) | +1.6 ± 0.1 (+1.4 to +1.9) | +2.2 ± 0.1 (+2.0 to +2.3) | +9.5 ± 0.4 (+9.0 to +10.3) |
| 300 days, whole: observed | +35.3 | +40.7 | +24.4 | +12.1 | +36.5 |
| drawn, law without end | +43.3 ± 2.2 (+39.4 to +47.7) | +47.6 ± 2.5 (+43.0 to +52.5) | +21.3 ± 0.5 (+20.2 to +22.1) | +10.0 ± 0.3 (+9.3 to +10.5) | +39.9 ± 0.8 (+38.5 to +41.3) |
| drawn, law ends at 300 days | +21.7 ± 0.9 (+20.1 to +23.1) | +18.7 ± 0.6 (+17.6 to +19.7) | +16.1 ± 0.4 (+15.4 to +16.8) | +7.1 ± 0.2 (+6.6 to +7.4) | +34.6 ± 1.2 (+33.1 to +37.5) |
| error of the share, law without end | +6.6 ± 1.1 | +3.8 ± 0.9 | +11.5 ± 0.9 | +3.2 ± 0.2 | +4.0 ± 0.7 |
| error of the share, law ends at 300 days | −8.1 ± 0.8 | −8.7 ± 0.6 | −0.4 ± 0.6 | −2.8 ± 0.3 | −13.2 ± 0.8 |

Table: The test with later events in synthetic catalogues whose law ends at 300 days: the 20 of @tbl:chance for each observed catalogue, taken through all the steps of the observed ones. For each law that ends (matched limits): number of catalogues in which its gain is below the band, that is, it loses more than twice the dispersion, as the laws stand and, after the comma, with retrospective event scores S; in brackets, range of its gain as the laws stand. The background is the one that the events of each synthetic catalogue between 50 and 70 % of the time chose; one with the neighbour and least width of the background from which the catalogue was drawn; or the generating centres, weights and widths held fixed with the chord approximation described under Background. Calculated after the results were known {#tbl:control widths=22,39,39,39,25}
| Catalogue | Background chosen by the events | Background smoothed like the true one | Generating parameters held fixed | Observed: gain |
|---|---:|---:|---:|---:|
| *Law that ends at 300 days (true)* |  |  |  |  |
| HS2011 | 0, 0 (+492 to +662) | 0, 0 (+521 to +720) | 0, 0 (+567 to +778) | −341 |
| GC2025 | 0, 0 (+685 to +866) | 0, 0 (+685 to +866) | 0, 0 (+727 to +923) | −876 |
| QTM | 0, 0 (+482 to +602) | 0, 0 (+586 to +698) | 0, 0 (+674 to +778) | −221 |
| ComCat | 3, 2 (−94 to +8) | 2, 2 (−90 to +8) | 0, 0 (+135 to +177) | −882 |
| GeoNet | 0, 0 (+157 to +251) | 0, 0 (+156 to +237) | 0, 0 (+230 to +354) | −976 |
| *Law that ends at 1000 days* |  |  |  |  |
| HS2011 | 0, 0 (+173 to +284) | 0, 0 (+220 to +311) | 0, 0 (+242 to +345) | −49 |
| GC2025 | 0, 0 (+298 to +406) | 0, 0 (+298 to +406) | 0, 0 (+337 to +447) | −333 |
| QTM | 0, 0 (+148 to +227) | 0, 0 (+213 to +272) | 0, 0 (+233 to +303) | +132 |
| ComCat | 18, 15 (−86 to −20) | 18, 15 (−75 to −20) | 0, 0 (+46 to +77) | −435 |
| GeoNet | 0, 0 (+60 to +99) | 0, 0 (+53 to +93) | 0, 0 (+112 to +160) | −215 |
| *Law that ends at 3000 days* |  |  |  |  |
| HS2011 | 0, 0 (+57 to +109) | 0, 0 (+61 to +120) | 0, 0 (+72 to +128) | +84 |
| GC2025 | 0, 0 (+110 to +167) | 0, 0 (+110 to +167) | 0, 0 (+123 to +173) | −57 |
| QTM | 0, 0 (+2 to +11) | 0, 0 (+4 to +14) | 0, 0 (+6 to +16) | +1 |
| ComCat | 13, 11 (−41 to −5) | 13, 11 (−35 to −5) | 0, 0 (+13 to +37) | −146 |
| GeoNet | 0, 0 (+29 to +56) | 0, 0 (+27 to +54) | 0, 0 (+53 to +84) | +144 |
| *Law that ends at 10,000 days* |  |  |  |  |
| HS2011 | 0, 0 (−1 to +2) | 0, 0 (−1 to +3) | 0, 0 (−1 to +3) | +2 |
| GC2025 | 0, 0 (+18 to +29) | 0, 0 (+18 to +29) | 0, 0 (+22 to +33) | +40 |
| ComCat | 12, 1 (−9 to −1) | 12, 1 (−8 to −1) | 0, 0 (+2 to +8) | −19 |
| GeoNet | 0, 0 (+4 to +10) | 0, 0 (+4 to +10) | 0, 0 (+7 to +12) | +43 |
| *Law that ends at 100 km* |  |  |  |  |
| HS2011 | 20, 18 (−163 to −33) | 20, 18 (−151 to −33) | 20, 20 (−1658 to −672) | +62 |
| GC2025 | 18, 16 (−135 to −11) | 18, 16 (−135 to −11) | 20, 20 (−1437 to −351) | +2 |
| QTM | 19, 18 (−84 to −17) | 19, 17 (−85 to −15) | 20, 20 (−1659 to −787) | +16 |
| ComCat | 20, 20 (−696 to −251) | 20, 20 (−696 to −251) | 20, 20 (−690 to −263) | −193 |
| GeoNet | 19, 18 (−99 to −26) | 20, 20 (−110 to −36) | 19, 19 (−257 to −103) | +38 |
Note: The events chose the neighbour and least width of the true background in 54 of the 100 catalogues. With the chosen background, the complete law’s integrated intensity differed from the observed later count by −0.7 to +6.9 % in the simulations and −5.9 to +38.3 % in the observed catalogues. A law that ends at 10,000 days does not fit into QTM. With fixed generating parameters the losses at 100 km are large because the background is almost zero far from its centres, where some aftershocks fall that have no earlier event within 100 km.

Table: The same as @tbl:control for the 20 synthetic catalogues made from each observed one whose law has no end, so that every law that ends is false. Calculated after the results were known {#tbl:control-endless widths=26,42,42,28}
| Catalogue | Background chosen by the events | Background smoothed like the true one | Observed: gain |
|---|---:|---:|---:|
| *Law that ends at 300 days* |  |  |  |
| HS2011 | 20, 20 (−1657 to −1122) | 20, 20 (−1535 to −1122) | −341 |
| GC2025 | 20, 20 (−2438 to −1586) | 20, 20 (−2292 to −1586) | −876 |
| QTM | 20, 20 (−1305 to −1041) | 20, 20 (−1107 to −891) | −221 |
| ComCat | 20, 20 (−600 to −473) | 20, 20 (−616 to −465) | −882 |
| GeoNet | 20, 20 (−468 to −316) | 20, 20 (−484 to −331) | −976 |
| *Law that ends at 1000 days* |  |  |  |
| HS2011 | 20, 20 (−686 to −424) | 20, 20 (−618 to −424) | −49 |
| GC2025 | 20, 20 (−1231 to −674) | 20, 20 (−1085 to −674) | −333 |
| QTM | 20, 20 (−399 to −243) | 20, 20 (−280 to −136) | +132 |
| ComCat | 20, 20 (−259 to −187) | 20, 20 (−251 to −176) | −435 |
| GeoNet | 20, 20 (−193 to −97) | 20, 20 (−192 to −108) | −215 |
| *Law that ends at 3000 days* |  |  |  |
| HS2011 | 20, 20 (−237 to −87) | 20, 20 (−168 to −87) | +84 |
| GC2025 | 20, 20 (−526 to −213) | 20, 20 (−386 to −213) | −57 |
| QTM | 5, 0 (−36 to −2) | 4, 0 (−29 to +1) | +1 |
| ComCat | 20, 20 (−95 to −38) | 20, 20 (−82 to −38) | −146 |
| GeoNet | 18, 3 (−60 to −10) | 17, 2 (−51 to −10) | +144 |
| *Law that ends at 10,000 days* |  |  |  |
| HS2011 | 0, 0 (−10 to +2) | 0, 0 (−9 to +2) | +2 |
| GC2025 | 17, 10 (−72 to −11) | 15, 3 (−50 to −7) | +40 |
| ComCat | 19, 3 (−16 to −4) | 16, 1 (−13 to −4) | −19 |
| GeoNet | 2, 0 (−8 to +3) | 1, 0 (−7 to +4) | +43 |
| *Law that ends at 100 km* |  |  |  |
| HS2011 | 20, 19 (−152 to −51) | 20, 20 (−138 to −51) | +62 |
| GC2025 | 20, 18 (−152 to −35) | 20, 18 (−152 to −36) | +2 |
| QTM | 20, 19 (−109 to −20) | 20, 19 (−111 to −18) | +16 |
| ComCat | 20, 20 (−595 to −302) | 20, 20 (−595 to −302) | −193 |
| GeoNet | 17, 18 (−68 to −21) | 20, 20 (−85 to −37) | +38 |
Note: The events chose the neighbour and least width of the true background in 33 of the 100 catalogues. With the chosen background, the complete law’s integrated intensity differed from the observed later count by −2.3 to +1.9 % in the simulations and −5.9 to +38.3 % in the observed catalogues. A law that ends at 10,000 days does not fit into QTM.

Table: Later-event scores in {{more.of}} synthetic ComCat catalogues generated with a 300-day limit. Counts below the band for G and for the retrospective score S (scaled), nominal 95 % binomial intervals assuming a fixed sample size, range of G and G in the observed catalogue. We chose to extend the experiment after seeing the first {{control.draws}} results (@tbl:control) and fixed the number of further draws before making them {#tbl:control-more widths=58,17,21,15,21,23,18}
| Background of the fit | Below | Interval, % | Scaled | Interval, % | Gain | Observed |
|---|---:|---:|---:|---:|---:|---:|
| *Law that ends at 300 days (true)* |  |  |  |  |  |  |
| Background chosen by the events | 21 | 13.5 to 30.3 | 11 | 5.6 to 18.8 | −94 to +32 | −882 |
| Background smoothed like the true one | 14 | 7.9 to 22.4 | 9 | 4.2 to 16.4 | −90 to +32 | −882 |
| Generating parameters held fixed | 0 | 0 to 3.6 | 0 | 0 to 3.6 | +124 to +194 | −882 |
| *Law that ends at 1000 days* |  |  |  |  |  |  |
| Background chosen by the events | 82 | 73.1 to 89.0 | 71 | 61.1 to 79.6 | −86 to −14 | −435 |
| Background smoothed like the true one | 79 | 69.7 to 86.5 | 67 | 56.9 to 76.1 | −75 to −6 | −435 |
| Generating parameters held fixed | 0 | 0 to 3.6 | 0 | 0 to 3.6 | +37 to +83 | −435 |
| *Law that ends at 3000 days* |  |  |  |  |  |  |
| Background chosen by the events | 68 | 57.9 to 77.0 | 55 | 44.7 to 65.0 | −41 to 0 | −146 |
| Background smoothed like the true one | 64 | 53.8 to 73.4 | 48 | 37.9 to 58.2 | −35 to 0 | −146 |
| Generating parameters held fixed | 0 | 0 to 3.6 | 0 | 0 to 3.6 | +11 to +37 | −146 |
| *Law that ends at 10,000 days* |  |  |  |  |  |  |
| Background chosen by the events | 59 | 48.7 to 68.7 | 4 | 1.1 to 9.9 | −10 to +1 | −19 |
| Background smoothed like the true one | 58 | 47.7 to 67.8 | 3 | 0.6 to 8.5 | −10 to +1 | −19 |
| Generating parameters held fixed | 0 | 0 to 3.6 | 0 | 0 to 3.6 | −2 to +8 | −19 |
Note: Only the first row of each group applies to observed data. In the first group and row, G fell below the band in {{comcat.stage1.k}} of {{control.draws}} initial draws and {{comcat.stage2.k}} of {{more.draws}} further draws (95 % interval for the latter, {{comcat.stage2.low}} to {{comcat.stage2.high}} %). The pooled intervals ignore the decision to extend the experiment. Limits longer than 300 days leave out no true pair but differ from the generating law.

Table: The test with later events in synthetic catalogues whose law ends at 300 days and whose background changes in time: 5 made from each observed catalogue. Every Gaussian of the background is multiplied by one in time around its event, of 2, 5 or 10 years, the width that fits the observed catalogue best. The catalogues went through the test as if they had been observed, that is, with a background constant in time. For *error* and *rise*, full-period fits used one starting point and the smoothing chosen for the observed catalogue. For *below the band* and *gain*, we chose the smoothing anew for each simulation. *Error*: of the share in the complete fit, in per cent of the true one; *rise*: by a matched limit of 300 days, in per cent; ranges over the catalogues. *Below the band*: number of catalogues in which the law that ends there is below the band, as the laws stand and, after the comma, with event scores S after scaling to the number of events that occurred; *gain*: its range as the laws stand. Calculated after the results were known {#tbl:control-local widths=30,28,28,28,28,28}
| Law that ends at | 300 days (true) | 1000 days | 3000 days | 10,000 days | 100 km |
|---|---:|---:|---:|---:|---:|
| *HS2011, width in time 2 years: error −18.9 to −17.5, rise +9.9 to +11.2; gain observed with 300 days −341* |  |  |  |  |  |
| Below the band | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 5, 4 |
| Gain | +218 to +346 | +179 to +243 | +134 to +178 | +1 to +3 | −91 to −47 |
| *GC2025, width in time 5 years: error −14.8 to −13.0, rise +10.6 to +11.9; gain observed with 300 days −876* |  |  |  |  |  |
| Below the band | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 5, 4 |
| Gain | +360 to +518 | +199 to +292 | +151 to +204 | +54 to +65 | −74 to −19 |
| *QTM, width in time 5 years: error −1.7 to +0.1, rise +3.8 to +4.4; gain observed with 300 days −221* |  |  |  |  |  |
| Below the band | 0, 0 | 0, 0 | 0, 0 | – | 5, 4 |
| Gain | +593 to +707 | +259 to +300 | +12 to +17 | – | −42 to −22 |
| *ComCat, width in time 10 years: error −5.1 to −4.5, rise +4.5 to +4.9; gain observed with 300 days −882* |  |  |  |  |  |
| Below the band | 5, 5 | 5, 5 | 5, 5 | 0, 0 | 5, 5 |
| Gain | −267 to −224 | −168 to −136 | −50 to −29 | −1 to +9 | −615 to −423 |
| *GeoNet, width in time 5 years: error −23.0 to −21.4, rise +19.0 to +20.7; gain observed with 300 days −976* |  |  |  |  |  |
| Below the band | 5, 5 | 0, 0 | 0, 0 | 0, 0 | 5, 4 |
| Gain | −144 to −104 | +57 to +83 | +200 to +219 | +33 to +40 | −70 to −37 |
Note: The width is the best of three; in ComCat a background constant in time fits better than any of them. A law that ends at 10,000 days does not fit into QTM.

Table: The test with later events in synthetic catalogues whose law ends at 300 days and whose background is finer than those of the fits: 3 of each kind made from each observed catalogue. Every Gaussian in space is a tenth as wide as in the background chosen, or a quarter in ComCat; the background is constant in time or changes as in @tbl:control-local. The test was given the same eight backgrounds as for an observed catalogue and no finer one. For *error* and *rise*, full-period fits used one starting point and the smoothing chosen for the observed catalogue. For *below the band* and *gain*, we chose the smoothing anew for each simulation. *Error*: of the share in the complete fit, in per cent of the true one; *rise*: by a matched limit of 300 days, in per cent; ranges over the catalogues. *Below the band*: number of catalogues in which the law that ends there is below the band, as the laws stand and, after the comma, with event scores S after scaling to the number of events that occurred; *gain*: its range as the laws stand. Calculated after the results were known {#tbl:control-patches widths=30,28,28,28,28,28}
| Law that ends at | 300 days (true) | 1000 days | 3000 days | 10,000 days | 100 km |
|---|---:|---:|---:|---:|---:|
| *HS2011, constant in time: error −22.5 to −21.0, rise +28.6 to +30.1; gain observed with 300 days −341* |  |  |  |  |  |
| Below the band | 0, 0 | 3, 3 | 3, 3 | 1, 0 | 3, 3 |
| Gain | −67 to −25 | −195 to −172 | −158 to −142 | −7 to −1 | −118 to −91 |
| *HS2011, width in time 2 years: error −43.5 to −42.0, rise +44.3 to +46.3; gain observed with 300 days −341* |  |  |  |  |  |
| Below the band | 3, 3 | 0, 0 | 0, 0 | 0, 0 | 3, 3 |
| Gain | −769 to −703 | +68 to +107 | +288 to +305 | +4 to +6 | −84 to −39 |
| *GC2025, constant in time: error −25.5 to −24.0, rise +31.5 to +34.0; gain observed with 300 days −876* |  |  |  |  |  |
| Below the band | 0, 0 | 2, 2 | 3, 3 | 3, 3 | 3, 3 |
| Gain | +56 to +275 | −183 to −25 | −134 to −91 | −38 to −26 | −196 to −57 |
| *GC2025, width in time 5 years: error −37.2 to −36.0, rise +45.3 to +48.7; gain observed with 300 days −876* |  |  |  |  |  |
| Below the band | 3, 3 | 3, 3 | 0, 0 | 0, 0 | 3, 3 |
| Gain | −1071 to −779 | −655 to −374 | +46 to +165 | +101 to +107 | −62 to −33 |
| *QTM, constant in time: error −9.7 to −9.6, rise +13.8 to +14.4; gain observed with 300 days −221* |  |  |  |  |  |
| Below the band | 3, 3 | 3, 3 | 2, 0 | – | 3, 3 |
| Gain | −318 to −226 | −217 to −204 | −11 to −7 | – | −82 to −19 |
| *QTM, width in time 5 years: error −11.5 to −10.1, rise +14.0 to +14.7; gain observed with 300 days −221* |  |  |  |  |  |
| Below the band | 2, 3 | 3, 3 | 0, 0 | – | 2, 1 |
| Gain | −681 to −80 | −342 to −82 | −8 to +1 | – | −56 to −25 |
| *ComCat, constant in time: error −3.2 to −2.8, rise +3.9 to +4.3; gain observed with 300 days −882* |  |  |  |  |  |
| Below the band | 3, 3 | 3, 3 | 3, 3 | 3, 3 | 3, 3 |
| Gain | −312 to −279 | −217 to −211 | −107 to −102 | −31 to −25 | −478 to −366 |
| *ComCat, width in time 10 years: error −6.1 to −6.0, rise +6.0 to +6.2; gain observed with 300 days −882* |  |  |  |  |  |
| Below the band | 3, 3 | 3, 3 | 3, 3 | 0, 0 | 3, 3 |
| Gain | −1069 to −763 | −705 to −443 | −230 to −120 | +2 to +8 | −438 to −327 |
| *GeoNet, constant in time: error −18.8 to −17.6, rise +22.7 to +23.5; gain observed with 300 days −976* |  |  |  |  |  |
| Below the band | 0, 0 | 3, 2 | 3, 2 | 0, 0 | 3, 2 |
| Gain | −30 to −9 | −85 to −27 | −39 to −16 | −3 to 0 | −71 to −39 |
| *GeoNet, width in time 5 years: error −37.1 to −34.9, rise +40.0 to +43.9; gain observed with 300 days −976* |  |  |  |  |  |
| Below the band | 3, 3 | 3, 3 | 0, 0 | 0, 0 | 3, 2 |
| Gain | −1015 to −869 | −285 to −213 | +273 to +310 | +58 to +68 | −75 to −43 |
Note: The widths were chosen after trials, by the closeness of the later events to old ones (@tbl:closeness). A law that ends at 10,000 days does not fit into QTM.

Table: Closeness of later events to old ones: percentage of the events of the last 30 % of the time that have an event older than 300 days within each distance, in the observed catalogues and in one synthetic catalogue of each kind whose law ends at 300 days. These numbers served to choose the width of the sources in @tbl:control-patches. In QTM later events are closer to old ones than with any width tried, down to one thirtieth. Calculated after the results were known {#tbl:closeness widths=64,17,17,17,17,17,17}
| Catalogue | 0.1 km | 0.3 km | 1 km | 3 km | 10 km | 30 km |
|---|---:|---:|---:|---:|---:|---:|
| *HS2011* |  |  |  |  |  |  |
| Observed | 3.9 | 16.7 | 51.8 | 85.2 | 99.0 | 99.9 |
| Synthetic, sources as wide as in the fits | 1.9 | 12.5 | 49.5 | 81.8 | 96.5 | 98.7 |
| Synthetic, a tenth as wide | 3.9 | 20.7 | 57.3 | 85.6 | 97.0 | 98.8 |
| Synthetic, a tenth as wide, changing in time | 3.3 | 18.5 | 53.9 | 83.3 | 96.2 | 98.6 |
| *GC2025* |  |  |  |  |  |  |
| Observed | 8.7 | 28.5 | 68.7 | 95.6 | 99.7 | 100.0 |
| Synthetic, sources as wide as in the fits | 2.8 | 16.0 | 57.3 | 88.7 | 98.3 | 99.3 |
| Synthetic, a tenth as wide | 6.1 | 26.1 | 63.2 | 89.5 | 98.8 | 99.3 |
| Synthetic, a tenth as wide, changing in time | 5.3 | 26.0 | 65.3 | 88.8 | 98.6 | 99.3 |
| *QTM* |  |  |  |  |  |  |
| Observed | 27.3 | 54.8 | 81.3 | 95.0 | 99.6 | 100.0 |
| Synthetic, sources as wide as in the fits | 10.8 | 34.3 | 68.8 | 89.7 | 98.4 | 99.3 |
| Synthetic, a tenth as wide | 18.3 | 42.9 | 74.2 | 91.9 | 98.6 | 99.3 |
| Synthetic, a tenth as wide, changing in time | 18.8 | 44.1 | 74.0 | 91.6 | 98.4 | 99.4 |
| *ComCat* |  |  |  |  |  |  |
| Observed | 0.0 | 0.3 | 3.1 | 20.4 | 62.5 | 89.9 |
| Synthetic, sources as wide as in the fits | 0.0 | 0.3 | 2.4 | 16.5 | 56.0 | 85.6 |
| Synthetic, a quarter as wide | 0.1 | 0.5 | 4.9 | 24.2 | 64.0 | 88.8 |
| Synthetic, a quarter as wide, changing in time | 0.0 | 0.4 | 4.4 | 23.0 | 62.0 | 87.4 |
| *GeoNet* |  |  |  |  |  |  |
| Observed | 1.5 | 10.1 | 45.0 | 83.4 | 97.0 | 99.8 |
| Synthetic, sources as wide as in the fits | 0.8 | 6.4 | 43.5 | 85.9 | 97.7 | 99.6 |
| Synthetic, a tenth as wide | 1.1 | 9.2 | 50.6 | 87.5 | 98.0 | 99.7 |
| Synthetic, a tenth as wide, changing in time | 1.1 | 8.0 | 44.6 | 80.9 | 95.6 | 99.2 |

Table: The limits when the background of the fits may have a second, finer scale: every Gaussian is a mixture of the one chosen and of another one with the same centre, a third or a tenth as wide, whose weight has the largest likelihood. Weight of the second scale (%), background share of the complete fit (%), its change by two matched limits (%), and gain of the laws with these limits on the later events, each one against the complete law with the same background. The version called *chosen* is the one with which the complete law predicts best the events between 50 and 70 % of the time; the law with a limit makes its own choice in the same way, used in the last line. Calculated after the results were known {#tbl:scales widths=54,14,14,18,18,28,28}
| Catalogue | Weight | Share | 300 days | 100 km | Later, 300 days | Later, 100 km |
|---|---:|---:|---:|---:|---:|---:|
| *HS2011* |  |  |  |  |  |  |
| Second scale: none | – | 22.8 | +24.1 | −1.2 | −341 ± 87 | +62 ± 13 |
| Second scale: a third as wide (chosen) | 27.9 | 23.2 | +22.3 | −1.2 | −272 ± 80 | +62 ± 13 |
| Second scale: a tenth as wide | 7.6 | 23.1 | +22.8 | −1.1 | −274 ± 82 | +62 ± 13 |
| Every law with the version that it chooses | – | – | – | – | −272 ± 80 | +62 ± 13 |
| *GC2025* |  |  |  |  |  |  |
| Second scale: none | – | 20.9 | +31.1 | −0.9 | −876 ± 119 | +2 ± 6 |
| Second scale: a third as wide (chosen) | 45.4 | 21.8 | +27.2 | −0.9 | −761 ± 105 | +1 ± 6 |
| Second scale: a tenth as wide | 19.0 | 21.9 | +26.5 | −0.8 | −713 ± 98 | 0 ± 6 |
| Every law with the version that it chooses | – | – | – | – | −761 ± 105 | +1 ± 6 |
| *QTM* |  |  |  |  |  |  |
| Second scale: none | – | 27.6 | +12.6 | −1.2 | −221 ± 58 | +16 ± 7 |
| Second scale: a third as wide (chosen) | 35.0 | 28.5 | +10.2 | −1.1 | −107 ± 55 | +15 ± 8 |
| Second scale: a tenth as wide | 15.4 | 28.8 | +9.6 | −1.1 | +31 ± 58 | +15 ± 7 |
| Every law with the version that it chooses | – | – | – | – | +9 ± 62 | +15 ± 8 |
| *ComCat* |  |  |  |  |  |  |
| Second scale: none | – | 54.7 | +8.2 | +0.9 | −882 ± 59 | −193 ± 85 |
| Second scale: a third as wide | 0.0 | 54.7 | +8.2 | +0.9 | −882 ± 59 | −193 ± 85 |
| Second scale: a tenth as wide (chosen) | 0.1 | 54.7 | +8.2 | +0.9 | −828 ± 58 | −195 ± 85 |
| Every law with the version that it chooses | – | – | – | – | −828 ± 58 | −195 ± 85 |
| *GeoNet* |  |  |  |  |  |  |
| Second scale: none (chosen) | – | 31.4 | +22.1 | −0.1 | −976 ± 204 | +38 ± 14 |
| Second scale: a third as wide | 11.4 | 31.5 | +21.7 | −0.1 | −978 ± 205 | +39 ± 14 |
| Second scale: a tenth as wide | 1.3 | 31.4 | +22.1 | −0.1 | −983 ± 205 | +39 ± 14 |
| Every law with the version that it chooses | – | – | – | – | −992 ± 205 | +38 ± 14 |

Table: The later events with a background that is kept after the fit, as in the article, and with one that goes on learning from them. Gain of each law against the complete one, both with the same kind of background: as fitted, and with event scores S after scaling to the number of events that occurred. Last column: what the learning adds to the log-likelihood of the law itself. Calculated after the results were known {#tbl:learned widths=40,26,26,28,28,26}
| Law | Kept | Learning | Kept, scaled | Learning, scaled | Added by learning |
|---|---:|---:|---:|---:|---:|
| *HS2011* |  |  |  |  |  |
| Complete law | – | – | – | – | +149 ± 28 |
| Ends at 300 days | −341 ± 87 | −228 ± 70 | −368 ± 187 | −254 ± 178 | +263 ± 51 |
| Ends at 1000 days | −49 ± 36 | −19 ± 31 | −107 ± 114 | −69 ± 113 | +180 ± 35 |
| Ends at 100 km | +62 ± 13 | +56 ± 12 | +59 ± 13 | +55 ± 13 | +144 ± 27 |
| *GC2025* |  |  |  |  |  |
| Complete law | – | – | – | – | +140 ± 30 |
| Ends at 300 days | −876 ± 119 | −733 ± 104 | −986 ± 270 | −834 ± 253 | +283 ± 60 |
| Ends at 1000 days | −333 ± 56 | −281 ± 47 | −456 ± 176 | −392 ± 166 | +191 ± 43 |
| Ends at 100 km | +2 ± 6 | −2 ± 6 | −1 ± 7 | −4 ± 7 | +136 ± 29 |
| *QTM* |  |  |  |  |  |
| Complete law | – | – | – | – | +222 ± 32 |
| Ends at 300 days | −221 ± 58 | −173 ± 53 | −372 ± 54 | −307 ± 53 | +270 ± 44 |
| Ends at 1000 days | +132 ± 31 | +114 ± 31 | −55 ± 39 | −49 ± 40 | +204 ± 31 |
| Ends at 100 km | +16 ± 7 | +12 ± 7 | +11 ± 7 | +7 ± 7 | +218 ± 32 |
| *ComCat* |  |  |  |  |  |
| Complete law | – | – | – | – | +467 ± 74 |
| Ends at 300 days | −882 ± 59 | −532 ± 47 | −850 ± 71 | −508 ± 69 | +817 ± 113 |
| Ends at 1000 days | −435 ± 37 | −276 ± 22 | −408 ± 44 | −254 ± 32 | +626 ± 99 |
| Ends at 100 km | −193 ± 85 | −197 ± 84 | −195 ± 112 | −200 ± 110 | +463 ± 71 |
| *GeoNet* |  |  |  |  |  |
| Complete law | – | – | – | – | +436 ± 96 |
| Ends at 300 days | −976 ± 204 | −730 ± 154 | −1179 ± 377 | −920 ± 332 | +682 ± 153 |
| Ends at 1000 days | −215 ± 67 | −133 ± 49 | −409 ± 175 | −312 ± 154 | +518 ± 117 |
| Ends at 100 km | +38 ± 14 | +41 ± 14 | +34 ± 14 | +37 ± 14 | +439 ± 97 |

Table: The same comparison in synthetic catalogues, for the law that ends at 300 days: number of catalogues, range of its gain against the complete law, and number of catalogues in which it is below the band. In the first group this limit is false, in the others it is the true one. The background has the neighbour and least width that the events of each catalogue chose. Calculated after the results were known {#tbl:learned-synthetic widths=32,18,36,26,36,26}
| Made from | Number | Gain, kept | Below, kept | Gain, learning | Below, learning |
|---|---:|---:|---:|---:|---:|
| *Law without an end* |  |  |  |  |  |
| HS2011 | 3 | −1440 to −1303 | 3 | −1348 to −1119 | 3 |
| GC2025 | 3 | −2044 to −1741 | 3 | −1820 to −1542 | 3 |
| QTM | 3 | −1195 to −1106 | 3 | −1124 to −1036 | 3 |
| ComCat | 3 | −599 to −481 | 3 | −424 to −303 | 3 |
| GeoNet | 3 | −424 to −337 | 3 | −336 to −286 | 3 |
| *Law that ends at 300 days, background wide and constant* |  |  |  |  |  |
| HS2011 | 3 | +507 to +662 | 0 | +508 to +667 | 0 |
| GC2025 | 3 | +706 to +763 | 0 | +722 to +775 | 0 |
| QTM | 3 | +528 to +596 | 0 | +526 to +595 | 0 |
| ComCat | 3 | −94 to −9 | 1 | −20 to +84 | 0 |
| GeoNet | 3 | +174 to +221 | 0 | +188 to +231 | 0 |
| *Law that ends at 300 days, background wide and changing in time* |  |  |  |  |  |
| HS2011 | 3 | +218 to +346 | 0 | +279 to +391 | 0 |
| GC2025 | 3 | +360 to +518 | 0 | +404 to +571 | 0 |
| QTM | 3 | +593 to +648 | 0 | +585 to +630 | 0 |
| ComCat | 3 | −245 to −224 | 3 | −83 to −30 | 2 |
| GeoNet | 3 | −134 to −104 | 3 | +59 to +77 | 0 |
| *Law that ends at 300 days, background narrow and constant* |  |  |  |  |  |
| HS2011 | 3 | −67 to −25 | 0 | −34 to −3 | 0 |
| GC2025 | 3 | +56 to +275 | 0 | +144 to +324 | 0 |
| QTM | 3 | −318 to −226 | 3 | −291 to −184 | 3 |
| ComCat | 3 | −312 to −279 | 3 | −131 to −104 | 3 |
| GeoNet | 3 | −30 to −9 | 0 | −2 to +52 | 0 |
| *Law that ends at 300 days, background narrow and changing in time* |  |  |  |  |  |
| HS2011 | 3 | −769 to −703 | 3 | −676 to −594 | 3 |
| GC2025 | 3 | −1071 to −779 | 3 | −985 to −570 | 3 |
| QTM | 3 | −681 to −80 | 2 | −718 to −64 | 2 |
| ComCat | 3 | −1069 to −763 | 3 | −685 to −307 | 3 |
| GeoNet | 3 | −1015 to −869 | 3 | −697 to −529 | 3 |

Table: Gain of the law that ends at 300 days, matched, over the complete law on the events to which both were fitted: difference of the log-likelihood, with ranges over the backgrounds or over the synthetic catalogues. Both laws have seven constants. Calculated after the results were known {#tbl:fitted widths=60,25,25,25,25,25}
| Catalogues | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Observed, background chosen | −569 | −1516 | +519 | −449 | −1239 |
| Observed, eight Gaussian backgrounds | −1605 to −121 | −2933 to −556 | −3048 to +519 | −6371 to −449 | −1446 to −1109 |
| *Synthetic, fitted with the smoothing of the background chosen for the observed catalogue* |  |  |  |  |  |
| Law without an end (20 each) | −2197 to −1666 | −3675 to −2998 | −943 to −743 | −416 to −252 | −533 to −399 |
| Law that ends at 300 days (20 each) | +1611 to +2066 | +2239 to +2577 | +1655 to +1816 | +335 to +443 | +678 to +809 |
| The same, background that changes in time (5 each) | +1366 to +1439 | +2009 to +2229 | +1597 to +1760 | +198 to +259 | +234 to +326 |
| The same, background finer than that of the fit (3 each) | +610 to +671 | +655 to +905 | +693 to +768 | +239 to +283 | +277 to +353 |
| The same, finer background that changes in time (3 each) | −597 to −385 | −672 to −463 | +653 to +667 | +17 to +35 | −878 to −722 |

Table: Asymmetry by lag. Group totals count candidates selected by magnitude. *Events* counts those with full coverage on both sides, no competing event and at least one neighbour in the lag interval. A neighbour lies within one rupture length or the stated minimum radius, whichever is larger. A competitor is at least as large as the candidate, within the larger of their radii and closer in time than the upper lag bound. *Observed* gives the mean of (*A* − *B*)/(*A* + *B*) over contributors with errors grouped by year. *A* and *B* count neighbours after and before each event. *Shuffled* gives the central 95 % of 500 counts with magnitudes shuffled. Synthetic means use 20 catalogues per case, without an end or with an end at 300 days and four backgrounds (original, changing in time, narrower or both, @tbl:control-local and @tbl:control-patches). *As large* counts how many of the 20 without an end and the 80 with an end reach the observed value. Calculated after the results were known {#tbl:before widths=19,22,14,25,13,13,18,15,13,14,14}
| Lag (days) | Observed | Events | Shuffled | No end | Ends | Changing | Narrow | Both | As large, no end | As large, ends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| *HS2011, 1146 candidate main events ($M$ ≥ 4.0), at least 1 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.47 ± 0.06 | 232 | 0.00 to +0.20 | +0.57 | +0.58 | +0.61 | +0.56 | +0.60 | 20 | 79 |
| 3–10 | +0.39 ± 0.07 | 232 | +0.04 to +0.24 | +0.58 | +0.55 | +0.58 | +0.57 | +0.57 | 20 | 80 |
| 10–30 | +0.44 ± 0.11 | 192 | +0.09 to +0.30 | +0.54 | +0.53 | +0.54 | +0.54 | +0.53 | 20 | 79 |
| 30–100 | +0.39 ± 0.07 | 174 | +0.09 to +0.29 | +0.50 | +0.50 | +0.50 | +0.51 | +0.46 | 20 | 80 |
| 100–300 | +0.30 ± 0.08 | 152 | +0.11 to +0.34 | +0.43 | +0.49 | +0.44 | +0.47 | +0.36 | 20 | 80 |
| 300–1000 | +0.10 ± 0.10 | 138 | 0.00 to +0.24 | +0.34 | +0.07 | +0.03 | +0.09 | +0.02 | 20 | 17 |
| 1000–3000 | −0.10 ± 0.13 | 62 | −0.21 to +0.15 | +0.26 | −0.01 | −0.14 | +0.02 | −0.16 | 20 | 47 |
| *GC2025, 1257 candidate main events ($M$ ≥ 4.0), at least 1 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.47 ± 0.06 | 269 | +0.01 to +0.20 | +0.59 | +0.60 | +0.61 | +0.60 | +0.61 | 20 | 80 |
| 3–10 | +0.41 ± 0.08 | 257 | +0.04 to +0.23 | +0.59 | +0.58 | +0.59 | +0.59 | +0.58 | 20 | 80 |
| 10–30 | +0.39 ± 0.09 | 212 | +0.11 to +0.30 | +0.58 | +0.56 | +0.56 | +0.57 | +0.55 | 20 | 80 |
| 30–100 | +0.34 ± 0.07 | 193 | +0.09 to +0.29 | +0.55 | +0.55 | +0.54 | +0.53 | +0.50 | 20 | 80 |
| 100–300 | +0.19 ± 0.08 | 177 | +0.08 to +0.31 | +0.49 | +0.53 | +0.50 | +0.49 | +0.46 | 20 | 80 |
| 300–1000 | +0.19 ± 0.08 | 187 | +0.03 to +0.24 | +0.37 | +0.16 | +0.08 | +0.11 | +0.06 | 20 | 7 |
| 1000–3000 | −0.04 ± 0.07 | 113 | −0.11 to +0.14 | +0.31 | −0.02 | −0.09 | +0.02 | −0.08 | 20 | 37 |
| *QTM, 3234 candidate main events ($M$ ≥ 3.0), at least 1 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.16 ± 0.09 | 651 | −0.01 to +0.10 | +0.50 | +0.49 | +0.49 | +0.49 | +0.51 | 20 | 80 |
| 3–10 | +0.18 ± 0.10 | 629 | 0.00 to +0.12 | +0.46 | +0.46 | +0.46 | +0.46 | +0.44 | 20 | 80 |
| 10–30 | +0.15 ± 0.08 | 556 | −0.02 to +0.12 | +0.39 | +0.39 | +0.40 | +0.41 | +0.38 | 20 | 80 |
| 30–100 | +0.13 ± 0.04 | 524 | −0.02 to +0.12 | +0.31 | +0.32 | +0.33 | +0.31 | +0.30 | 20 | 80 |
| 100–300 | −0.01 ± 0.05 | 461 | −0.04 to +0.11 | +0.23 | +0.27 | +0.27 | +0.25 | +0.24 | 20 | 80 |
| 300–1000 | −0.08 ± 0.08 | 240 | −0.19 to −0.02 | +0.21 | +0.04 | +0.03 | +0.02 | +0.03 | 20 | 80 |
| *ComCat, 1590 candidate main events ($M$ ≥ 6.5), at least 20 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.75 ± 0.03 | 478 | +0.08 to +0.28 | +0.73 | +0.73 | +0.73 | +0.73 | +0.72 | 6 | 21 |
| 3–10 | +0.76 ± 0.03 | 454 | +0.11 to +0.32 | +0.70 | +0.70 | +0.70 | +0.71 | +0.70 | 1 | 2 |
| 10–30 | +0.70 ± 0.03 | 426 | +0.12 to +0.30 | +0.60 | +0.62 | +0.61 | +0.62 | +0.61 | 0 | 0 |
| 30–100 | +0.54 ± 0.04 | 479 | +0.07 to +0.23 | +0.45 | +0.46 | +0.44 | +0.46 | +0.45 | 0 | 0 |
| 100–300 | +0.30 ± 0.03 | 510 | +0.02 to +0.15 | +0.27 | +0.27 | +0.26 | +0.27 | +0.25 | 1 | 8 |
| 300–1000 | +0.08 ± 0.03 | 593 | 0.00 to +0.10 | +0.14 | 0.00 | +0.02 | +0.01 | +0.01 | 20 | 4 |
| 1000–3000 | +0.03 ± 0.03 | 409 | −0.04 to +0.09 | +0.07 | +0.01 | +0.03 | 0.00 | +0.01 | 16 | 20 |
| *GeoNet, 3362 candidate main events ($M$ ≥ 4.5), at least 5 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.27 ± 0.05 | 472 | +0.01 to +0.14 | +0.52 | +0.51 | +0.54 | +0.53 | +0.55 | 20 | 80 |
| 3–10 | +0.39 ± 0.05 | 418 | +0.07 to +0.20 | +0.50 | +0.51 | +0.51 | +0.50 | +0.50 | 20 | 80 |
| 10–30 | +0.42 ± 0.05 | 375 | +0.09 to +0.22 | +0.44 | +0.44 | +0.45 | +0.42 | +0.42 | 16 | 48 |
| 30–100 | +0.22 ± 0.07 | 431 | +0.06 to +0.20 | +0.31 | +0.33 | +0.30 | +0.31 | +0.29 | 20 | 80 |
| 100–300 | +0.13 ± 0.05 | 511 | +0.02 to +0.13 | +0.19 | +0.21 | +0.17 | +0.19 | +0.16 | 20 | 77 |
| 300–1000 | +0.14 ± 0.04 | 618 | +0.01 to +0.11 | +0.11 | +0.01 | 0.00 | +0.01 | 0.00 | 0 | 0 |
| 1000–3000 | +0.09 ± 0.09 | 372 | −0.14 to −0.02 | +0.08 | 0.00 | −0.07 | 0.00 | −0.07 | 8 | 0 |

Table: The count of @tbl:before for candidates at least 3 units above the magnitude threshold. Group totals precede the filters for each lag. *Events* counts contributors after all filters. Calculated after the results were known {#tbl:before-largest widths=19,22,14,25,13,13,18,15,13,14,14}
| Lag (days) | Observed | Events | Shuffled | No end | Ends | Changing | Narrow | Both | As large, no end | As large, ends |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| *HS2011, 37 candidate main events ($M$ ≥ 5.5), at least 1 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.84 ± 0.08 | 22 | −0.22 to +0.42 | +0.85 | +0.81 | +0.85 | +0.84 | +0.86 | 13 | 45 |
| 3–10 | +0.83 ± 0.08 | 24 | −0.18 to +0.45 | +0.77 | +0.79 | +0.82 | +0.76 | +0.78 | 4 | 25 |
| 10–30 | +0.82 ± 0.08 | 22 | −0.08 to +0.52 | +0.74 | +0.73 | +0.72 | +0.70 | +0.70 | 4 | 7 |
| 30–100 | +0.56 ± 0.15 | 23 | −0.06 to +0.45 | +0.60 | +0.63 | +0.60 | +0.63 | +0.60 | 16 | 63 |
| 100–300 | +0.71 ± 0.07 | 21 | −0.04 to +0.47 | +0.47 | +0.52 | +0.45 | +0.55 | +0.47 | 0 | 0 |
| 300–1000 | +0.42 ± 0.13 | 17 | −0.12 to +0.43 | +0.36 | +0.09 | +0.05 | +0.11 | +0.09 | 6 | 0 |
| 1000–3000 | +0.32 ± 0.20 | 8 | −0.40 to +0.31 | +0.25 | −0.01 | −0.15 | −0.04 | −0.16 | 5 | 0 |
| *GC2025, 33 candidate main events ($M$ ≥ 5.5), at least 1 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.81 ± 0.10 | 19 | −0.26 to +0.44 | +0.88 | +0.86 | +0.86 | +0.85 | +0.86 | 19 | 60 |
| 3–10 | +0.85 ± 0.08 | 20 | −0.19 to +0.47 | +0.80 | +0.83 | +0.82 | +0.83 | +0.83 | 5 | 24 |
| 10–30 | +0.78 ± 0.09 | 19 | −0.05 to +0.56 | +0.76 | +0.76 | +0.76 | +0.74 | +0.74 | 9 | 33 |
| 30–100 | +0.44 ± 0.16 | 18 | −0.10 to +0.46 | +0.62 | +0.68 | +0.64 | +0.65 | +0.63 | 19 | 80 |
| 100–300 | +0.69 ± 0.09 | 17 | −0.05 to +0.50 | +0.43 | +0.56 | +0.53 | +0.56 | +0.51 | 0 | 4 |
| 300–1000 | +0.44 ± 0.13 | 17 | −0.04 to +0.46 | +0.33 | +0.16 | +0.07 | +0.14 | +0.11 | 2 | 0 |
| 1000–3000 | +0.23 ± 0.19 | 10 | −0.32 to +0.28 | +0.25 | 0.00 | −0.09 | +0.02 | −0.12 | 14 | 2 |
| *QTM, 82 candidate main events ($M$ ≥ 4.5), at least 1 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.44 ± 0.14 | 44 | −0.15 to +0.29 | +0.74 | +0.77 | +0.76 | +0.73 | +0.73 | 20 | 80 |
| 3–10 | +0.45 ± 0.26 | 40 | −0.10 to +0.36 | +0.68 | +0.68 | +0.70 | +0.67 | +0.66 | 20 | 80 |
| 10–30 | +0.40 ± 0.26 | 34 | −0.13 to +0.33 | +0.55 | +0.60 | +0.57 | +0.57 | +0.57 | 19 | 78 |
| 30–100 | +0.24 ± 0.18 | 28 | −0.11 to +0.28 | +0.48 | +0.48 | +0.48 | +0.47 | +0.49 | 20 | 80 |
| 100–300 | +0.08 ± 0.15 | 23 | −0.13 to +0.29 | +0.37 | +0.38 | +0.41 | +0.38 | +0.35 | 20 | 80 |
| 300–1000 | +0.10 ± 0.29 | 8 | −0.44 to +0.14 | +0.28 | +0.08 | +0.04 | +0.08 | +0.07 | 20 | 31 |
| *ComCat, 34 candidate main events ($M$ ≥ 8.0), at least 20 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.98 ± 0.01 | 30 | −0.39 to +0.73 | +0.92 | +0.91 | +0.92 | +0.88 | +0.91 | 1 | 7 |
| 3–10 | +0.78 ± 0.06 | 31 | −0.31 to +0.59 | +0.85 | +0.85 | +0.85 | +0.88 | +0.85 | 18 | 70 |
| 10–30 | +0.81 ± 0.06 | 31 | −0.22 to +0.49 | +0.72 | +0.77 | +0.74 | +0.77 | +0.74 | 5 | 22 |
| 30–100 | +0.67 ± 0.07 | 29 | −0.21 to +0.33 | +0.54 | +0.58 | +0.57 | +0.54 | +0.53 | 2 | 9 |
| 100–300 | +0.59 ± 0.06 | 30 | −0.17 to +0.26 | +0.31 | +0.35 | +0.34 | +0.35 | +0.32 | 0 | 0 |
| 300–1000 | +0.29 ± 0.08 | 30 | −0.12 to +0.20 | +0.16 | +0.02 | +0.03 | +0.03 | +0.02 | 2 | 0 |
| 1000–3000 | +0.12 ± 0.08 | 20 | −0.16 to +0.18 | +0.08 | −0.01 | +0.01 | +0.01 | +0.03 | 7 | 9 |
| *GeoNet, 62 candidate main events ($M$ ≥ 6.0), at least 5 km* |  |  |  |  |  |  |  |  |  |  |
| 1–3 | +0.79 ± 0.08 | 39 | −0.17 to +0.37 | +0.81 | +0.79 | +0.82 | +0.83 | +0.84 | 13 | 54 |
| 3–10 | +0.92 ± 0.04 | 37 | −0.07 to +0.45 | +0.76 | +0.74 | +0.74 | +0.72 | +0.72 | 0 | 0 |
| 10–30 | +0.75 ± 0.08 | 37 | −0.02 to +0.41 | +0.63 | +0.63 | +0.62 | +0.57 | +0.61 | 0 | 3 |
| 30–100 | +0.44 ± 0.15 | 38 | −0.04 to +0.36 | +0.42 | +0.45 | +0.42 | +0.43 | +0.41 | 9 | 35 |
| 100–300 | +0.38 ± 0.09 | 38 | −0.04 to +0.32 | +0.25 | +0.29 | +0.27 | +0.27 | +0.23 | 0 | 4 |
| 300–1000 | +0.28 ± 0.10 | 31 | −0.03 to +0.27 | +0.16 | +0.02 | +0.02 | +0.03 | +0.01 | 0 | 0 |
| 1000–3000 | −0.05 ± 0.25 | 7 | −0.21 to +0.15 | +0.12 | +0.02 | −0.07 | −0.01 | −0.06 | 20 | 55 |

Table: Asymmetry of @tbl:before by distance and lag. Throughout the window on either side, no other event at least as large may lie within the outer edge of the ring or include the main event within its own radius. Main events thus vary by ring. Observed values include errors grouped by year. Synthetic means and sample standard deviations use the available estimates from 20 catalogues per case. Calculated after the results were known {#tbl:before-distance widths=27,25,25,27,23,25,25}
| Distance (km) | Observed, 0 to 10 d | Observed, 10 to 100 d | Observed, 100 to 1000 d | No end, 0 to 10 d | Ends at 100 km, 0 to 10 d | No end, 100 to 1000 d |
|---|---:|---:|---:|---:|---:|---:|
| *HS2011* |  |  |  |  |  |  |
| 0 to 1 km | +0.52 ± 0.05 | +0.44 ± 0.05 | +0.19 ± 0.10 | +0.46 ± 0.03 | +0.47 ± 0.02 | +0.39 ± 0.04 |
| 1 to 3 km | +0.44 ± 0.06 | +0.35 ± 0.06 | +0.10 ± 0.07 | +0.66 ± 0.02 | +0.65 ± 0.03 | +0.28 ± 0.03 |
| 3 to 10 km | +0.33 ± 0.08 | +0.17 ± 0.04 | +0.03 ± 0.06 | +0.57 ± 0.02 | +0.57 ± 0.02 | +0.11 ± 0.04 |
| 10 to 30 km | +0.09 ± 0.05 | +0.07 ± 0.04 | +0.04 ± 0.05 | +0.26 ± 0.03 | +0.26 ± 0.03 | +0.04 ± 0.02 |
| 30 to 100 km | +0.04 ± 0.03 | +0.01 ± 0.02 | +0.01 ± 0.08 | +0.03 ± 0.03 | +0.05 ± 0.02 | +0.03 ± 0.03 |
| 100 to 300 km | +0.01 ± 0.01 | +0.02 ± 0.02 | +0.07 ± 0.17 | 0.00 ± 0.01 | 0.00 ± 0.01 | +0.05 ± 0.10 |
| *GC2025* |  |  |  |  |  |  |
| 0 to 1 km | +0.51 ± 0.05 | +0.35 ± 0.07 | +0.23 ± 0.08 | +0.50 ± 0.02 | +0.51 ± 0.02 | +0.45 ± 0.04 |
| 1 to 3 km | +0.43 ± 0.06 | +0.26 ± 0.07 | +0.15 ± 0.06 | +0.68 ± 0.03 | +0.68 ± 0.03 | +0.28 ± 0.04 |
| 3 to 10 km | +0.29 ± 0.07 | +0.13 ± 0.04 | +0.03 ± 0.05 | +0.58 ± 0.03 | +0.58 ± 0.04 | +0.10 ± 0.03 |
| 10 to 30 km | +0.14 ± 0.06 | +0.03 ± 0.03 | 0.00 ± 0.03 | +0.24 ± 0.04 | +0.25 ± 0.03 | +0.02 ± 0.02 |
| 30 to 100 km | 0.00 ± 0.03 | 0.00 ± 0.02 | −0.04 ± 0.04 | +0.01 ± 0.02 | +0.03 ± 0.02 | +0.02 ± 0.03 |
| 100 to 300 km | +0.03 ± 0.02 | +0.01 ± 0.02 | −0.02 ± 0.08 | 0.00 ± 0.01 | −0.01 ± 0.01 | +0.03 ± 0.07 |
| *QTM* |  |  |  |  |  |  |
| 0 to 1 km | +0.33 ± 0.09 | +0.13 ± 0.04 | −0.01 ± 0.04 | +0.45 ± 0.01 | +0.45 ± 0.02 | +0.25 ± 0.03 |
| 1 to 3 km | +0.16 ± 0.07 | +0.07 ± 0.03 | −0.09 ± 0.03 | +0.46 ± 0.02 | +0.45 ± 0.02 | +0.14 ± 0.02 |
| 3 to 10 km | +0.02 ± 0.04 | −0.02 ± 0.02 | −0.04 ± 0.03 | +0.18 ± 0.02 | +0.18 ± 0.02 | +0.07 ± 0.05 |
| 10 to 30 km | +0.03 ± 0.03 | −0.03 ± 0.02 | −0.05 ± 0.05 | +0.03 ± 0.01 | +0.04 ± 0.01 | +0.05 ± 0.05 |
| 30 to 100 km | +0.02 ± 0.01 | 0.00 ± 0.03 | −0.12 ± 0.10 | 0.00 ± 0.01 | 0.00 ± 0.02 | +0.06 ± 0.19 |
| 100 to 300 km | −0.01 ± 0.01 | −0.03 ± 0.02 | – | 0.00 ± 0.01 | 0.00 ± 0.01 | +0.02 ± 0.39 |
| *ComCat* |  |  |  |  |  |  |
| 0 to 10 km | +0.68 ± 0.03 | +0.56 ± 0.07 | +0.15 ± 0.07 | +0.51 ± 0.03 | +0.54 ± 0.04 | +0.21 ± 0.06 |
| 10 to 30 km | +0.76 ± 0.02 | +0.60 ± 0.03 | +0.20 ± 0.03 | +0.74 ± 0.02 | +0.72 ± 0.02 | +0.21 ± 0.03 |
| 30 to 100 km | +0.73 ± 0.03 | +0.33 ± 0.03 | +0.09 ± 0.03 | +0.76 ± 0.02 | +0.74 ± 0.02 | +0.09 ± 0.02 |
| 100 to 300 km | +0.32 ± 0.04 | +0.08 ± 0.03 | +0.05 ± 0.02 | +0.32 ± 0.04 | +0.04 ± 0.03 | +0.01 ± 0.02 |
| 300 to 1000 km | +0.01 ± 0.03 | 0.00 ± 0.02 | 0.00 ± 0.02 | +0.03 ± 0.02 | +0.01 ± 0.02 | 0.00 ± 0.01 |
| 1000 to 3000 km | +0.02 ± 0.02 | 0.00 ± 0.01 | +0.02 ± 0.03 | −0.01 ± 0.01 | −0.01 ± 0.02 | 0.00 ± 0.01 |
| *GeoNet* |  |  |  |  |  |  |
| 0 to 1 km | +0.43 ± 0.07 | +0.44 ± 0.08 | +0.15 ± 0.12 | +0.31 ± 0.04 | +0.31 ± 0.05 | +0.13 ± 0.07 |
| 1 to 3 km | +0.37 ± 0.06 | +0.37 ± 0.07 | +0.15 ± 0.04 | +0.46 ± 0.02 | +0.46 ± 0.02 | +0.14 ± 0.02 |
| 3 to 10 km | +0.36 ± 0.04 | +0.17 ± 0.05 | +0.08 ± 0.04 | +0.57 ± 0.02 | +0.57 ± 0.01 | +0.11 ± 0.02 |
| 10 to 30 km | +0.18 ± 0.03 | +0.03 ± 0.03 | +0.01 ± 0.03 | +0.37 ± 0.02 | +0.37 ± 0.02 | +0.04 ± 0.02 |
| 30 to 100 km | +0.06 ± 0.02 | +0.05 ± 0.02 | +0.05 ± 0.04 | +0.05 ± 0.01 | +0.06 ± 0.02 | +0.02 ± 0.02 |
| 100 to 300 km | −0.02 ± 0.01 | −0.01 ± 0.01 | −0.02 ± 0.04 | −0.01 ± 0.01 | −0.01 ± 0.01 | +0.02 ± 0.04 |
Note: For QTM at 100–300 km and lags of 100–1000 days, 15 of the 20 synthetic catalogues without an end yielded an estimate. Estimates require contributions from at least two annual blocks. Only one main event contributed in the observed catalogue, so no estimate is shown.

Table: The asymmetry of @tbl:before with other choices: smallest magnitude of the neighbours, magnitude and number of candidates before the filters for each lag, and asymmetry with annual block errors for four lag windows (days). A single magnitude is a lower bound. Intervals include only the lower endpoint. For GC2025, also the events of the years that QTM covers. *At 100 to 300 km*, or 300 to 1000 km in ComCat: annular counts for the broader class (at least 1.5 units above the threshold), restricted to main events with neighbours there. Local and annular counts can overlap. *First count*: main events only had no larger event within their own radius, so that they could lie in the zone of a larger one; in brackets, the share of those counted between 300 and 1000 days that did. Calculated after the results were known {#tbl:before-choices widths=44,23,16,23,23,23,23}
| Neighbours | Candidate M | Number | 30 to 100 | 100 to 300 | 300 to 1000 | 1000 to 3000 |
|---|---:|---:|---:|---:|---:|---:|
| *HS2011* |  |  |  |  |  |  |
| 2.5 | 3.5 | 3684 | +0.18 ± 0.06 | +0.22 ± 0.06 | +0.09 ± 0.08 | −0.03 ± 0.09 |
| 2.5 | 4.0 | 1146 | +0.39 ± 0.07 | +0.30 ± 0.08 | +0.10 ± 0.10 | −0.10 ± 0.13 |
| 2.5 | 4.5 | 371 | +0.40 ± 0.09 | +0.32 ± 0.09 | +0.19 ± 0.11 | +0.06 ± 0.16 |
| 2.5 | 5.0 | 111 | +0.45 ± 0.12 | +0.44 ± 0.11 | +0.18 ± 0.14 | +0.05 ± 0.13 |
| 2.5 | 5.5 | 37 | +0.56 ± 0.15 | +0.71 ± 0.07 | +0.42 ± 0.13 | +0.32 ± 0.20 |
| 2.5 | [4.0, 5.5) | 1109 | +0.36 ± 0.07 | +0.24 ± 0.08 | +0.06 ± 0.11 | −0.17 ± 0.14 |
| 3 | 4.5 | 371 | +0.37 ± 0.10 | +0.37 ± 0.11 | +0.23 ± 0.11 | +0.06 ± 0.21 |
| 2.5, at 100 to 300 km | 4.0 | 1146 | −0.03 ± 0.03 | +0.01 ± 0.03 | +0.01 ± 0.06 | −0.24 ± 0.05 |
| 2.5, first count (52 %) | 4.0 | 1146 | +0.51 ± 0.06 | +0.56 ± 0.08 | +0.33 ± 0.13 | +0.18 ± 0.11 |
| *GC2025* |  |  |  |  |  |  |
| 2.5 | 3.5 | 4167 | +0.22 ± 0.06 | +0.17 ± 0.06 | +0.08 ± 0.07 | −0.06 ± 0.06 |
| 2.5 | 4.0 | 1257 | +0.34 ± 0.07 | +0.19 ± 0.08 | +0.19 ± 0.08 | −0.04 ± 0.07 |
| 2.5 | 4.5 | 389 | +0.34 ± 0.09 | +0.25 ± 0.09 | +0.24 ± 0.10 | +0.05 ± 0.12 |
| 2.5 | 5.0 | 107 | +0.34 ± 0.14 | +0.29 ± 0.13 | +0.25 ± 0.11 | +0.10 ± 0.10 |
| 2.5 | 5.5 | 33 | +0.44 ± 0.16 | +0.69 ± 0.09 | +0.44 ± 0.13 | +0.23 ± 0.19 |
| 2.5 | [4.0, 5.5) | 1224 | +0.33 ± 0.07 | +0.14 ± 0.08 | +0.16 ± 0.09 | −0.06 ± 0.07 |
| 3 | 4.5 | 389 | +0.30 ± 0.12 | +0.27 ± 0.12 | +0.11 ± 0.12 | +0.13 ± 0.13 |
| 2.5, years of QTM | 4.0 | 296 | +0.07 ± 0.16 | −0.04 ± 0.21 | −0.01 ± 0.25 | – |
| 2.5, at 100 to 300 km | 4.0 | 1257 | −0.01 ± 0.02 | −0.01 ± 0.03 | +0.01 ± 0.06 | −0.17 ± 0.04 |
| 2.5, first count (53 %) | 4.0 | 1257 | +0.51 ± 0.07 | +0.46 ± 0.09 | +0.36 ± 0.10 | +0.10 ± 0.07 |
| *QTM* |  |  |  |  |  |  |
| 1.5 | 2.5 | 9502 | +0.02 ± 0.05 | −0.03 ± 0.05 | −0.09 ± 0.06 | – |
| 1.5 | 3.0 | 3234 | +0.13 ± 0.04 | −0.01 ± 0.05 | −0.08 ± 0.08 | – |
| 1.5 | 3.5 | 1038 | +0.26 ± 0.06 | +0.05 ± 0.05 | −0.05 ± 0.09 | – |
| 1.5 | 4.0 | 301 | +0.32 ± 0.11 | +0.11 ± 0.10 | +0.07 ± 0.09 | – |
| 1.5 | 4.5 | 82 | +0.24 ± 0.18 | +0.08 ± 0.15 | +0.10 ± 0.29 | – |
| 1.5 | [3.0, 4.5) | 3152 | +0.12 ± 0.04 | −0.02 ± 0.05 | −0.08 ± 0.09 | – |
| 2 | 3.5 | 1038 | +0.23 ± 0.08 | −0.01 ± 0.07 | −0.03 ± 0.09 | – |
| 1.5, at 100 to 300 km | 3.0 | 3234 | −0.01 ± 0.01 | −0.01 ± 0.04 | −0.19 ± 0.03 | – |
| 1.5, first count (21 %) | 3.0 | 3234 | +0.28 ± 0.06 | +0.22 ± 0.16 | −0.11 ± 0.09 | – |
| *ComCat* |  |  |  |  |  |  |
| 5 | 6.0 | 5240 | +0.40 ± 0.03 | +0.23 ± 0.02 | +0.04 ± 0.03 | +0.03 ± 0.04 |
| 5 | 6.5 | 1590 | +0.54 ± 0.04 | +0.30 ± 0.03 | +0.08 ± 0.03 | +0.03 ± 0.03 |
| 5 | 7.0 | 486 | +0.62 ± 0.04 | +0.41 ± 0.05 | +0.12 ± 0.04 | +0.07 ± 0.04 |
| 5 | 7.5 | 158 | +0.63 ± 0.05 | +0.43 ± 0.06 | +0.16 ± 0.05 | +0.08 ± 0.06 |
| 5 | 8.0 | 34 | +0.67 ± 0.07 | +0.59 ± 0.06 | +0.29 ± 0.08 | +0.12 ± 0.08 |
| 5 | [6.5, 8.0) | 1556 | +0.53 ± 0.04 | +0.28 ± 0.03 | +0.07 ± 0.03 | +0.03 ± 0.03 |
| 5.5 | 7.0 | 486 | +0.58 ± 0.06 | +0.39 ± 0.06 | +0.03 ± 0.05 | +0.06 ± 0.05 |
| 5, at 300 to 1000 km | 6.5 | 1590 | −0.01 ± 0.02 | −0.01 ± 0.02 | +0.01 ± 0.01 | +0.02 ± 0.02 |
| 5, first count (22 %) | 6.5 | 1590 | +0.55 ± 0.03 | +0.31 ± 0.03 | +0.09 ± 0.03 | +0.03 ± 0.03 |
| *GeoNet* |  |  |  |  |  |  |
| 3 | 4.0 | 10,139 | +0.13 ± 0.05 | +0.06 ± 0.04 | +0.07 ± 0.03 | +0.01 ± 0.06 |
| 3 | 4.5 | 3362 | +0.22 ± 0.07 | +0.13 ± 0.05 | +0.14 ± 0.04 | +0.09 ± 0.09 |
| 3 | 5.0 | 977 | +0.35 ± 0.09 | +0.23 ± 0.07 | +0.21 ± 0.05 | +0.09 ± 0.09 |
| 3 | 5.5 | 257 | +0.35 ± 0.10 | +0.23 ± 0.07 | +0.32 ± 0.08 | +0.20 ± 0.16 |
| 3 | 6.0 | 62 | +0.44 ± 0.15 | +0.38 ± 0.09 | +0.28 ± 0.10 | −0.05 ± 0.25 |
| 3 | [4.5, 6.0) | 3300 | +0.20 ± 0.07 | +0.11 ± 0.05 | +0.14 ± 0.04 | +0.09 ± 0.09 |
| 3.5 | 5.0 | 977 | +0.45 ± 0.12 | +0.12 ± 0.09 | +0.31 ± 0.07 | +0.04 ± 0.10 |
| 3, at 100 to 300 km | 4.5 | 3362 | 0.00 ± 0.02 | −0.02 ± 0.05 | +0.02 ± 0.06 | −0.13 ± 0.06 |
| 3, first count (39 %) | 4.5 | 3362 | +0.38 ± 0.06 | +0.27 ± 0.07 | +0.25 ± 0.04 | +0.07 ± 0.07 |

Table: Does the magnitude of an old event count? The pairs with a lag above a boundary have a law of their own. At the largest magnitude threshold of each catalogue: $\alpha$ of the pairs below the boundary; $\alpha$ and $\gamma$, with their errors, and $p$ of those above it; and the number of direct aftershocks expected from them. Last, $\alpha$ of the pairs above the boundary at the main threshold, calculated for two catalogues. Calculated after the results were known {#tbl:old widths=24,19,28,28,18,22,31}
| Pairs above | $\alpha$ below | $\alpha$ above | $\gamma$ above | $p$ above | Number above | $\alpha$ above, main threshold |
|---|---:|---:|---:|---:|---:|---:|
| *HS2011: $M$ ≥ 3, 12,104 events; complete law, $\alpha$ = 1.20 and $\gamma$ = 0.59* |  |  |  |  |  |  |
| 1 day | 1.43 | 0.54 ± 0.06 | 0.43 ± 0.06 | 1.16 | 4539 | 0.47 ± 0.03 |
| 10 days | 1.35 | 0.24 ± 0.09 | 0.38 ± 0.11 | 1.23 | 2718 | 0.04 ± 0.05 |
| 100 days | 1.26 | −0.15 ± 0.20 | −0.02 ± 0.23 | 1.34 | 1240 | −0.39 ± 0.11 |
| 300 days | 1.23 | −0.11 ± 0.26 | 0.00 ± 0.22 | 1.56 | 709 | −0.34 ± 0.18 |
| 1000 days | 1.21 | 0.83 ± 0.22 | 0.97 ± 0.16 | 2.01 | 255 | 0.35 ± 0.26 |
| *GC2025: $M$ ≥ 3, 13,467 events; complete law, $\alpha$ = 1.28 and $\gamma$ = 0.79* |  |  |  |  |  |  |
| 1 day | 1.50 | 0.41 ± 0.06 | 0.62 ± 0.06 | 1.16 | 4804 | 0.24 ± 0.03 |
| 10 days | 1.43 | 0.07 ± 0.10 | 0.57 ± 0.10 | 1.19 | 2947 | −0.29 ± 0.06 |
| 100 days | 1.35 | −0.19 ± 0.17 | 0.31 ± 0.19 | 1.23 | 1490 | −0.51 ± 0.09 |
| 300 days | 1.32 | −0.48 ± 0.26 | 0.09 ± 0.29 | 1.38 | 979 | −0.43 ± 0.13 |
| 1000 days | 1.29 | 0.35 ± 0.27 | 0.80 ± 0.24 | 1.44 | 436 | −0.11 ± 0.18 |
| *QTM: $M$ ≥ 2, 24,882 events; complete law, $\alpha$ = 1.15 and $\gamma$ = 0.70* |  |  |  |  |  |  |
| 1 day | 1.28 | 0.79 ± 0.04 | 0.59 ± 0.04 | 1.20 | 9302 | – |
| 10 days | 1.24 | 0.55 ± 0.06 | 0.58 ± 0.07 | 1.35 | 5181 | – |
| 100 days | 1.19 | 0.33 ± 0.12 | 0.56 ± 0.16 | 1.58 | 1651 | – |
| 300 days | 1.18 | −0.12 ± 0.21 | −0.29 ± 0.21 | 1.82 | 661 | – |
| 1000 days | 1.16 | −1.25 ± 0.55 | −1.21 ± 0.38 | 2.47 | 110 | – |
| *ComCat: $M$ ≥ 5.5, 17,578 events; complete law, $\alpha$ = 1.65 and $\gamma$ = 0.72* |  |  |  |  |  |  |
| 1 day | 1.70 | 1.54 ± 0.04 | 0.63 ± 0.03 | 1.18 | 3038 | – |
| 10 days | 1.67 | 1.51 ± 0.06 | 0.66 ± 0.05 | 1.20 | 1793 | – |
| 100 days | 1.67 | 0.81 ± 0.20 | 0.59 ± 0.15 | 1.03 | 1093 | – |
| 300 days | 1.67 | −0.67 ± 0.43 | 0.19 ± 0.33 | 0.75 | 883 | – |
| 1000 days | 1.66 | −1.21 ± 0.82* | 1.40 ± 0.54* | 0.51 | 525 | – |
| *GeoNet: $M$ ≥ 3.5, 28,117 events; complete law, $\alpha$ = 1.23 and $\gamma$ = 0.37* |  |  |  |  |  |  |
| 1 day | 1.37 | 0.85 ± 0.03 | 0.62 ± 0.05 | 1.13 | 9526 | – |
| 10 days | 1.31 | 0.80 ± 0.05 | 0.83 ± 0.07 | 1.14 | 6106 | – |
| 100 days | 1.25 | 1.02 ± 0.06 | 0.93 ± 0.08 | 1.29 | 3251 | – |
| 300 days | 1.24 | 1.10 ± 0.08 | 0.99 ± 0.10 | 1.49 | 2058 | – |
| 1000 days | 1.23 | 1.20 ± 0.12* | 1.02 ± 0.10* | 2.20 | 915 | – |
Note: The errors come from the second derivatives of the likelihood, with the background held, and are somewhat too small: among the synthetic catalogues of one kind (@tbl:old-synthetic) $\alpha$ above 300 days scattered 1.3 times as much, and above 1000 days 1.4 times. An asterisk marks a fit that had not settled or that touched the edge of its range.

Table: The laws of @tbl:old and @tbl:growing in synthetic catalogues: range of $\alpha$ of the pairs above each boundary, of $\gamma$ of those above 300 days, and of the growth $\kappa$ of $p$ per unit of magnitude, which is zero in every kind but one. *No end*: the law of the article without an end. *Ruptures*: the same, with aftershocks that start along a straight rupture. *No past*: the same law, drawn over twice the time, of which only the second half is kept. *Growing $p$*: a decay that is faster after larger events, as fitted to the observed catalogue. *Places*: a law that ends at 300 days, and the finer background that changes in time of @tbl:control-patches. Calculated after the results were known {#tbl:old-synthetic widths=45,25,25,25,25,25}
| Quantity | No end | Ruptures | No past | Growing $p$ | Places |
|---|---:|---:|---:|---:|---:|
| *HS2011: 5 catalogues of each kind; true $\alpha$ = 1.20, with growing $p$ 1.47, in the last column 1.25* |  |  |  |  |  |
| $\alpha$, pairs above 1 day | 1.19 to 1.27 | 1.15 to 1.23 | 1.17 to 1.23 | 0.89 to 0.95 | 1.08 to 1.14 |
| $\alpha$, pairs above 10 days | 1.15 to 1.27 | 1.14 to 1.26 | 1.21 to 1.25 | 0.75 to 0.83 | 0.89 to 1.03 |
| $\alpha$, pairs above 100 days | 1.19 to 1.31 | 1.22 to 1.33 | 1.25 to 1.33 | 0.53 to 0.88 | 0.18 to 0.45 |
| $\alpha$, pairs above 300 days | 1.07 to 1.31 | 1.31 to 1.49 | 1.21 to 1.44 | 0.16 to 0.89 | −0.93 to −0.26 |
| $\alpha$, pairs above 1000 days | 0.94 to 1.48 | 1.13 to 1.69 | 1.03 to 1.55 | −0.20 to 0.79 | −0.99 to 0.04 |
| $\gamma$, pairs above 300 days | 0.49 to 0.81 | 0.70 to 0.99 | 0.59 to 0.80 | 0.32 to 0.76 | −0.40 to −0.12 |
| $\kappa$ (@tbl:growing) | −0.007 to 0.001 | −0.009 to 0.005 | −0.005 to 0.002 | 0.072 to 0.080 | 0.027 to 0.043 |
| *GC2025: 5 catalogues of each kind; true $\alpha$ = 1.28, with growing $p$ 1.56, in the last column 1.34* |  |  |  |  |  |
| $\alpha$, pairs above 1 day | 1.27 to 1.30 | 1.24 to 1.36 | 1.26 to 1.31 | 0.86 to 0.93 | 1.10 to 1.19 |
| $\alpha$, pairs above 10 days | 1.28 to 1.33 | 1.22 to 1.38 | 1.26 to 1.34 | 0.67 to 0.82 | 0.80 to 1.07 |
| $\alpha$, pairs above 100 days | 1.23 to 1.39 | 1.21 to 1.45 | 1.24 to 1.41 | 0.45 to 0.73 | 0.08 to 0.33 |
| $\alpha$, pairs above 300 days | 1.29 to 1.46 | 1.22 to 1.43 | 1.15 to 1.44 | 0.19 to 0.76 | −0.71 to −0.37 |
| $\alpha$, pairs above 1000 days | 0.99 to 1.59 | 1.33 to 1.57 | 1.27 to 1.50 | −0.08 to 0.77 | −0.55 to −0.25 |
| $\gamma$, pairs above 300 days | 0.85 to 0.99 | 0.93 to 1.13 | 0.70 to 1.01 | 0.40 to 0.95 | −0.36 to −0.13 |
| $\kappa$ (@tbl:growing) | −0.006 to 0.003 | −0.011 to 0.005 | −0.004 to 0.003 | 0.078 to 0.095 | 0.029 to 0.043 |

Table: The comparison of @tbl:old in parts of each catalogue, every one fitted as a catalogue of its own: events, b-value, $\alpha$ of the complete law, $\alpha$ of the pairs above 10, 100 and 300 days, and of those below 300 days. The parts are those of @tbl:halves. *North-east*: the events of GeoNet north of 36.5° S or east of 180°; *rest*: the others. In two catalogues, the last row gives the range over the eight Gaussian backgrounds of the study and two with a second scale (@tbl:scales). Calculated after the results were known; the border of the north-east was chosen after the result of the parts {#tbl:old-parts widths=38,16,11,19,22,24,24,16}
| Events used | Number | b | $\alpha$ | Above 10 | Above 100 | Above 300 | Below 300 |
|---|---:|---:|---:|---:|---:|---:|---:|
| *HS2011, $M$ ≥ 3* |  |  |  |  |  |  |  |
| First half of the time | 6667 | 1.06 | 1.18 | 0.10 ± 0.14 | −0.03 ± 0.28 | −0.39 ± 0.54 | 1.20 |
| Second half of the time | 5437 | 1.00 | 1.28 | 0.43 ± 0.12 | 0.00 ± 0.28 | −0.01 ± 0.38 | 1.30 |
| All, 10 backgrounds | 12,104 | – | 1.16–1.22 | 0.02–0.26 | −0.58 to −0.15 | −0.54 to −0.09 | 1.22–1.24 |
| *GC2025, $M$ ≥ 3* |  |  |  |  |  |  |  |
| First half of the time | 7334 | 1.07 | 1.26 | 0.15 ± 0.12 | −0.01 ± 0.25 | −0.20 ± 0.32 | 1.29 |
| Second half of the time | 6133 | 0.98 | 1.36 | 0.01 ± 0.16 | −0.41 ± 0.29 | −1.11 ± 0.54 | 1.40 |
| All, 10 backgrounds | 13,467 | – | 1.24–1.29 | −0.07 to 0.11 | −0.40 to −0.15 | −0.72 to −0.48 | 1.32–1.33 |
| *QTM, $M$ ≥ 2* |  |  |  |  |  |  |  |
| First half of the time | 19,067 | 0.86 | 1.13 | 0.59 ± 0.07 | 0.41 ± 0.15 | 0.16 ± 0.29 | 1.15 |
| Second half of the time | 5815 | 0.91 | 1.11 | 0.44 ± 0.14 | 0.08 ± 0.27 | −0.17 ± 0.40 | 1.12 |
| *ComCat, $M$ ≥ 5.5* |  |  |  |  |  |  |  |
| First half of the time | 8220 | 1.16 | 1.61 | 1.36 ± 0.10 | −0.38 ± 0.42 | −0.90 ± 0.43 | 1.64 |
| Second half of the time | 9358 | 1.18 | 1.63 | 1.36 ± 0.08 | 0.50 ± 0.28 | −0.76 ± 0.46 | 1.65 |
| *GeoNet, $M$ ≥ 3.5* |  |  |  |  |  |  |  |
| Until 2012 | 19,591 | 1.01 | 1.45 | 0.44 ± 0.11 | −0.08 ± 0.24 | −1.49 ± 0.86 | 1.46 |
| Since 2012 | 8526 | 0.76 | 0.99 | 0.87 ± 0.07 | 1.25 ± 0.08 | 1.33 ± 0.10 | 0.98 |
| All the years, rest | 23,199 | 1.00 | 1.40 | 0.32 ± 0.10 | −0.28 ± 0.23 | −1.23 ± 0.44 | 1.42 |
| All the years, north-east | 4918 | 0.67 | 0.69 | 0.92 ± 0.07 | 1.23 ± 0.10 | 1.42 ± 0.11 | 0.61 |
| Until 2012, rest | 16,955 | 1.05 | 1.52 | 0.64 ± 0.12 | 0.18 ± 0.24 | −1.13 ± 0.71 | 1.53 |
| Until 2012, north-east | 2636 | 0.81 | 0.94 | 0.15 ± 0.28* | −5.00* | −5.00* | 0.96 |
| Since 2012, rest | 6244 | 0.88 | 1.29 | 0.41 ± 0.18 | 0.17 ± 0.27 | 0.57 ± 0.39 | 1.30 |
| Since 2012, north-east | 2282 | 0.56 | 0.57 | 0.93 ± 0.11 | 1.17 ± 0.14* | 1.48 ± 0.16 | 0.52 |
Note: An asterisk marks a fit that had not settled or that touched the edge of its range.

Table: A decay that depends on the magnitude of the parent, $p_j$ = $p_0$ + $\kappa m_j$: growth $\kappa$ per unit of magnitude with its error, and gain of the log-likelihood of the fitted events over the complete law of the article. Then the gain on the later events, with its dispersion, of this law and of two laws in which the pairs above 10 or 300 days have a law of their own, all of them fitted on the first 70 % of the time, against the law of the article; in brackets, with event scores S after scaling to the number of events that occurred. Calculated after the results were known {#tbl:growing widths=32,26,16,34,34,34}
| Catalogue | $\kappa$ | Fitted | Later, growing $p$ | Later, above 10 days | Later, above 300 days |
|---|---:|---:|---:|---:|---:|
| HS2011, $M$ ≥ 3 | 0.079 ± 0.007 | +99 | +28 ± 11 (+27 ± 14) | +98 ± 27 (+95 ± 40) | +31 ± 13 (+28 ± 28) |
| GC2025, $M$ ≥ 3 | 0.084 ± 0.006 | +154 | +39 ± 15 (+40 ± 17) | +52 ± 33 (+41 ± 46) | +24 ± 18 (+12 ± 26) |
| QTM, $M$ ≥ 2 | 0.040 ± 0.004 | +56 | +15 ± 5 (+18 ± 5) | +67 ± 22 (−6 ± 18) | +109 ± 16 (+9 ± 13) |
| ComCat, $M$ ≥ 5.5 | 0.018 ± 0.007 | +1 | +15 ± 2 (+15 ± 2) | +7 ± 6 (+6 ± 7) | +130 ± 14 (+146 ± 20) |
| GeoNet, $M$ ≥ 3.5 | 0.069 ± 0.005 | +93 | −59 ± 43 (−136 ± 68) | −99 ± 42 (−174 ± 96) | −142 ± 59 (−199 ± 102) |
| HS2011, $M$ ≥ 2.5 | 0.076 ± 0.004 | +264 | +3 ± 21 (−16 ± 35) | +271 ± 70 (+218 ± 121) | +142 ± 44 (+96 ± 105) |
| GC2025, $M$ ≥ 2.5 | 0.091 ± 0.003 | +501 | +165 ± 28 (+129 ± 71) | +262 ± 80 (+134 ± 149) | +107 ± 59 (−11 ± 114) |

Table: Fits that do not have to explain the days after large events, when catalogues miss many aftershocks. A window lasts 3 days after every event at least 3.5 units above the magnitude threshold and 30 days if it is at least 4.5 units above. The events in a window still trigger later ones. In brackets, the change in the fits of the article. These fits were added after the results were known {#tbl:windows widths=54,24,24,24,24,24}
| Quantity | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Windows | 11 | 9 | 15 | 6 | 20 |
| Days in them | 114 | 137 | 76 | 18 | 114 |
| Events in them, % | 22.5 | 26.3 | 25.5 | 1.9 | 15.9 |
| Share of the other events, % | 29.5 | 28.9 | 37.1 | 55.7 | 35.7 |
| 100 lengths, whole: change, % | +7.0 (+7.0) | +4.0 (+4.5) | +7.6 (+8.1) | +0.1 (+0.1) | +6.0 (+4.9) |
| 100 km, matched: change, % | −1.6 (−1.2) | −0.8 (−0.9) | −0.9 (−1.2) | +0.9 (+0.9) | −0.4 (−0.1) |
| 300 days, matched: change, % | +23.5 (+24.1) | +29.6 (+31.1) | +12.4 (+12.6) | +8.3 (+8.2) | +24.0 (+22.1) |
| 1000 days, matched: change, % | +11.6 (+12.0) | +16.7 (+17.4) | +4.0 (+4.0) | +4.6 (+4.6) | +12.5 (+11.7) |
| 300 days, whole: change, % | +36.3 (+35.3) | +40.3 (+40.7) | +24.7 (+24.4) | +12.2 (+12.1) | +41.6 (+36.5) |

Table: The four regional catalogues with the integral of the law and every Gaussian of the background cut at the border of the box of the epicentres, and not over the whole sphere. In brackets, the change in the fits of the article. Last rows: laws that end at one distance or one lag, difference of the log-likelihood of the later events against the law without an end. These fits were added after the results were known {#tbl:region widths=66,27,27,27,27}
| Quantity | HS2011 | GC2025 | QTM | GeoNet |
|---|---:|---:|---:|---:|
| Share, % | 22.3 | 20.6 | 27.1 | 31.2 |
| Against the integral over the sphere, % | −2.1 | −1.5 | −1.7 | −0.7 |
| Events with the same origin, % | 98.9 | 99.2 | 98.9 | 99.3 |
| 100 km, matched: change, % | +0.9 (−1.2) | +0.5 (−0.9) | +0.4 (−1.2) | +0.6 (−0.1) |
| 300 days, matched: change, % | +24.5 (+24.1) | +31.5 (+31.1) | +12.5 (+12.6) | +22.2 (+22.1) |
| 1000 days, matched: change, % | +12.2 (+12.0) | +17.7 (+17.4) | +4.0 (+4.0) | +11.7 (+11.7) |
| 300 days, whole: change, % | +36.6 (+35.3) | +41.7 (+40.7) | +25.1 (+24.4) | +36.9 (+36.5) |
| 100 km, whole: change, % | +3.8 (+2.8) | +2.1 (+1.6) | +1.6 (+1.1) | +3.4 (+2.8) |
| Law that ends at 25 km: later events | +63 ± 22 | −19 ± 15 | −112 ± 9 | −563 ± 209 |
| Law that ends at 50 km: later events | +33 ± 14 | +4 ± 11 | −46 ± 4 | −105 ± 54 |
| Law that ends at 70 km: later events | +28 ± 10 | +4 ± 8 | −21 ± 3 | −47 ± 30 |
| Law that ends at 100 km: later events | +20 ± 9 | +4 ± 5 | −7 ± 2 | +3 ± 15 |
| Law that ends at 150 km: later events | +17 ± 5 | 0 ± 2 | −1 ± 1 | +18 ± 8 |
| Law that ends at 200 km: later events | +14 ± 3 | +1 ± 1 | +1 ± 1 | +14 ± 5 |
| Law that ends at 300 km: later events | +7 ± 2 | +0.2 ± 0.4 | +0.5 ± 0.3 | +13 ± 4 |
| Law that ends at 400 km: later events | +3 ± 1 | 0.0 ± 0.1 | +0.1 ± 0.2 | +9 ± 3 |
| Law that ends at 700 km: later events | +0.15 ± 0.03 | −0.001 ± 0.003 | +0.013 ± 0.006 | 0 ± 2 |
| Law that ends at 1000 km: later events | +0.009 ± 0.001 | +0.0021 ± 0.0006 | +0.014 ± 0.003 | −1 ± 1 |
| Law that ends at 300 days: later events | −335 ± 84 | −871 ± 117 | −215 ± 58 | −965 ± 202 |
| Law that ends at 1000 days: later events | −45 ± 35 | −329 ± 56 | +132 ± 31 | −211 ± 66 |

Table: We fitted each part separately at the main magnitude threshold with background smoothing chosen using both parts. Dates mark the UTC day of the cut, midway between the first and last retained event times except in GeoNet, where we cut at 00:00 UTC on 1 January 2012. Events before the cut form the first part and all others the second. Each limit gives the percentage change in background share. *Same* gives the percentage of events retaining their most probable origin at 300 days, matched. *Later* gives the log-likelihood gain of the 300-day law over the law without an end in the last 30 % of each part by time. Added after the results were known {#tbl:halves widths=48,15,13,17,17,17,17,13,21}
| Part | Events | Share | 100 km, matched | 300 days, matched | 1000 days, matched | 300 days, whole | Same | Later |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HS2011, first part | 23,600 | 24.2 | −1.5 | +17.7 | +6.2 | +29.4 | 94.6 | −287 ± 136 |
| HS2011, second part (1996-04-01) | 16,130 | 26.6 | −0.8 | +15.3 | +6.4 | +21.4 | 96.1 | −134 ± 70 |
| GC2025, first part | 27,430 | 22.1 | −1.1 | +22.6 | +9.8 | +32.0 | 93.4 | −322 ± 46 |
| GC2025, second part (2003-07-02) | 17,230 | 24.3 | −0.5 | +24.0 | +11.8 | +30.4 | 93.8 | −407 ± 94 |
| QTM, first part | 42,379 | 22.4 | −1.2 | +9.8 | +0.8 | +20.9 | 96.1 | −60 ± 48 |
| QTM, second part (2012-12-31) | 16,080 | 53.5 | 0.0 | +3.9 | +0.5 | +7.5 | 98.5 | −147 ± 26 |
| ComCat, first part | 26,306 | 61.7 | +1.1 | +4.5 | +2.1 | +7.5 | 99.2 | −208 ± 28 |
| ComCat, second part (2002-12-31) | 35,250 | 52.4 | +0.8 | +7.3 | +3.6 | +10.9 | 98.9 | −419 ± 42 |
| GeoNet, first part | 52,255 | 36.1 | 0.0 | +16.4 | +9.0 | +26.0 | 97.7 | −404 ± 43 |
| GeoNet, second part (2012-01-01) | 20,208 | 32.1 | −0.2 | +19.1 | +8.0 | +29.7 | 96.4 | −229 ± 27 |

Table: The first event of every epicentre instead of the largest one. The article keeps the largest event of each epicentre, which is known only at the end of a catalogue: an event of the first part can be missing because of a later one. Here the choice depends only on the past. In brackets, the numbers of the article. Last rows: log-likelihood of the later events minus that under the law without an end. These fits were added after the results were known {#tbl:first widths=52,25,25,25,25,25}
| Quantity | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Events | 39,730 (39,730) | 44,660 (44,660) | 58,459 (58,459) | 61,556 (61,556) | 72,463 (72,463) |
| Left out before 50 % of the time because of a later event, of the events before it | 2 of 23,608 | 1 of 27,467 | 305 of 50,466 | 0 of 26,320 | 0 of 39,066 |
| Left out before 70 % of the time because of a later event, of the events before it | 0 of 30,161 | 0 of 35,907 | 224 of 58,723 | 0 of 41,877 | 8 of 55,639 |
| The same background is chosen | yes | yes | yes | yes | yes |
| Share, % | 22.80 (22.80) | 20.91 (20.91) | 27.99 (27.59) | 54.69 (54.70) | 31.38 (31.36) |
| 100 km, matched: change, % | −1.19 (−1.19) | −0.88 (−0.88) | −1.08 (−1.20) | +0.90 (+0.90) | −0.07 (−0.07) |
| 300 days, matched: change, % | +24.14 (+24.14) | +31.15 (+31.15) | +11.75 (+12.60) | +8.24 (+8.24) | +22.11 (+22.14) |
| 1000 days, matched: change, % | +12.01 (+12.01) | +17.45 (+17.44) | +3.47 (+3.99) | +4.60 (+4.60) | +11.67 (+11.68) |
| 300 days, whole: change, % | +35.32 (+35.33) | +40.75 (+40.75) | +23.08 (+24.37) | +12.09 (+12.09) | +36.42 (+36.46) |
| 100 km, matched: later events | +61 ± 13 | +2 ± 6 | +13.4 ± 6.5 | −193 ± 85 | +38 ± 14 |
| 300 days, matched: later events | −341 ± 87 | −877 ± 119 | −154 ± 59 | −882 ± 59 | −975 ± 205 |
| 1000 days, matched: later events | −49 ± 36 | −333 ± 56 | +176 ± 32 | −435 ± 37 | −214 ± 68 |

Table: The laws of @tbl:ends-later fitted and tested with the first event of every epicentre instead of the largest one, a choice that depends only on the past: difference of the log-likelihood of the later events with its dispersion, against the law without an end. These fits were added after the results were known {#tbl:first-ends widths=25,29,29,29,29,29}
| End | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| 100 days | −830 ± 193 | −1576 ± 217 | −696 ± 87 | −1346 ± 85 | −1842 ± 367 |
| 200 days | −476 ± 116 | −1147 ± 157 | −350 ± 65 | −1037 ± 71 | −1271 ± 261 |
| 300 days | −341 ± 87 | −877 ± 119 | −154 ± 59 | −882 ± 59 | −975 ± 205 |
| 500 days | −201 ± 58 | −627 ± 90 | +46 ± 32 | −690 ± 46 | −623 ± 139 |
| 700 days | −122 ± 45 | −460 ± 71 | +118 ± 31 | −555 ± 43 | −427 ± 110 |
| 1000 days | −49 ± 36 | −333 ± 56 | +176 ± 32 | −435 ± 37 | −214 ± 68 |
| 1500 days | +40 ± 38 | −173 ± 38 | +167 ± 30 | −302 ± 29 | −58 ± 40 |
| 2000 days | +66 ± 33 | −117 ± 32 | +128 ± 22 | −237 ± 26 | +60 ± 31 |
| 3000 days | +85 ± 30 | −57 ± 31 | +1 ± 8 | −146 ± 16 | +144 ± 32 |
| 4000 days | +106 ± 25 | −17 ± 31 | – | −95 ± 12 | +183 ± 30 |
| 5000 days | +98 ± 18 | +12 ± 24 | – | −54 ± 8 | +189 ± 30 |
| 7000 days | +46 ± 8 | +23 ± 24 | – | −33 ± 4 | +142 ± 22 |
| 10,000 days | +2.01 ± 0.98 | +40 ± 10 | – | −19 ± 3 | +43 ± 13 |
| 25 km | +105 ± 24 | −21 ± 14 | −73 ± 10 | −4580 ± 576 | −525 ± 199 |
| 50 km | +76 ± 17 | +1 ± 9 | −14.5 ± 7.4 | −1132 ± 236 | −64 ± 46 |
| 70 km | +70 ± 14 | +1 ± 7 | +2 ± 7 | −523 ± 130 | −8 ± 24 |
| 100 km | +61 ± 13 | +2 ± 6 | +13.4 ± 6.5 | −193 ± 85 | +38 ± 14 |
| 150 km | +57 ± 10 | −2 ± 5 | +17 ± 6 | −74 ± 39 | +51 ± 15 |
| 200 km | +53 ± 8 | −2 ± 5 | +18 ± 5 | −34 ± 23 | +43 ± 13 |
| 300 km | +42 ± 7 | −2 ± 4 | +16 ± 4 | −17 ± 12 | +38 ± 12 |
| 400 km | +34 ± 6 | −3 ± 4 | +14 ± 3 | −10 ± 7 | +30 ± 10 |
| 700 km | +22 ± 4 | −2 ± 2 | +9 ± 2 | +2 ± 2 | +16 ± 6 |
| 1000 km | +15 ± 3 | −2 ± 2 | +7 ± 2 | 0 ± 1 | +11 ± 5 |
| 2000 km | +7 ± 2 | −1 ± 1 | +4 ± 1 | +0.1 ± 0.1 | +5 ± 2 |
Note: Shortest time limit, in days, from which on none is below the band: HS2011 1000; GC2025 3000; QTM 500; ComCat none; GeoNet 1500. The same with retrospective event scores S: HS2011 300; GC2025 4000; QTM 700; ComCat none; GeoNet 2000.

Table: QTM and its stricter version, whose detections pass 12 instead of 9.5 times the median absolute deviation of the correlation, in per cent; in brackets, the events that keep their most probable origin. This test was added after the results were known (Online Resource 3, section 9) {#tbl:strict widths=70,50,50}
| Quantity | Complete version | Stricter version |
|---|---:|---:|
| Events | 58,459 | 53,244 |
| Background share | 27.6 | 27.5 |
| Change by 100 km, matched | −1.2 (98.8) | −0.6 (99.2) |
| Change by 300 days, matched | +12.6 (95.0) | +10.0 (95.6) |
| Change by 300 days, whole | +24.4 (92.8) | +18.9 (94.3) |
| Change by 1000 days, matched | +4.0 (97.9) | +2.9 (98.2) |
| Change by 1000 days, whole | +10.4 (96.9) | +7.7 (97.8) |
| Change by 100 lengths, matched | +3.3 (97.0) | +0.8 (97.3) |
| Change by 100 lengths, whole | +8.1 (95.2) | +4.7 (96.6) |

Table: The same limits for both definitions of the parent, on the same events (main magnitude threshold), in per cent. Nearest neighbour, with $w$ = 1, $d$ = 1.6 and a 10 m distance floor, with the threshold fitted to the unrestricted search without a floor: parents, strong links and event types that change, change of the number of events without a strong link, and events with the same strong link or without one in both searches. Triggering model, matched limits and the chosen background: change of the background share, and events with the same most probable origin. The numbers for the nearest neighbour were added after the results were known {#tbl:both widths=44,18,16,16,21,16,18,16}
| Catalogue and limit | Parents | Links | Types | No parent | Same | Share | Same |
|---|---:|---:|---:|---:|---:|---:|---:|
| HS2011, 25 km | 22.7 | 8.6 | 7.9 | +5.1 | 94.4 | +1.3 | 96.2 |
| HS2011, 50 km | 15.6 | 3.1 | 1.7 | +2.9 | 97.9 | −0.2 | 97.6 |
| HS2011, 100 km | 10.4 | 1.3 | 1.0 | +1.7 | 99.2 | −1.2 | 98.3 |
| HS2011, 200 km | 5.7 | 0.5 | 0.3 | +0.7 | 99.7 | −1.7 | 98.8 |
| HS2011, 400 km | 1.3 | 0.1 | 0.0 | +0.1 | 100.0 | −1.7 | 99.1 |
| HS2011, 30 days | 30.5 | 14.5 | 7.9 | +16.6 | 90.5 | +51.2 | 83.6 |
| HS2011, 100 days | 21.6 | 7.4 | 4.3 | +9.7 | 95.2 | +36.5 | 89.4 |
| HS2011, 300 days | 13.7 | 3.0 | 2.0 | +4.7 | 98.0 | +24.1 | 93.6 |
| HS2011, 1000 days | 6.8 | 0.8 | 0.7 | +1.5 | 99.5 | +12.0 | 97.0 |
| HS2011, 3000 days | 2.1 | 0.1 | 0.2 | +0.2 | 99.9 | +3.7 | 99.0 |
| GC2025, 25 km | 21.1 | 7.6 | 6.7 | +4.6 | 94.8 | +0.9 | 97.8 |
| GC2025, 50 km | 14.1 | 2.6 | 1.0 | +2.4 | 98.2 | −0.3 | 98.6 |
| GC2025, 100 km | 8.6 | 0.9 | 0.6 | +1.2 | 99.4 | −0.9 | 99.0 |
| GC2025, 200 km | 4.1 | 0.3 | 0.2 | +0.5 | 99.8 | −1.2 | 99.2 |
| GC2025, 400 km | 0.5 | 0.0 | 0.0 | 0.0 | 100.0 | −1.0 | 99.5 |
| GC2025, 30 days | 31.0 | 14.8 | 9.2 | +21.0 | 89.9 | +61.2 | 82.2 |
| GC2025, 100 days | 22.8 | 7.9 | 5.3 | +12.9 | 94.6 | +44.8 | 88.1 |
| GC2025, 300 days | 15.7 | 3.8 | 2.6 | +6.8 | 97.4 | +31.1 | 92.3 |
| GC2025, 1000 days | 8.7 | 1.2 | 0.9 | +2.4 | 99.2 | +17.4 | 95.9 |
| GC2025, 3000 days | 3.5 | 0.3 | 0.2 | +0.6 | 99.8 | +7.3 | 98.4 |
| QTM, 25 km | 21.9 | 11.2 | 20.2 | +11.0 | 92.2 | +1.1 | 98.0 |
| QTM, 50 km | 15.9 | 6.3 | 3.1 | +6.9 | 95.6 | −0.3 | 98.5 |
| QTM, 100 km | 9.9 | 2.0 | 1.3 | +3.1 | 98.6 | −1.2 | 98.8 |
| QTM, 200 km | 5.5 | 0.6 | 0.5 | +1.1 | 99.6 | −1.2 | 99.1 |
| QTM, 400 km | 1.6 | 0.1 | 0.1 | +0.2 | 99.9 | −0.9 | 99.4 |
| QTM, 30 days | 27.5 | 16.1 | 8.8 | +17.8 | 88.7 | +34.7 | 86.8 |
| QTM, 100 days | 18.8 | 8.9 | 5.2 | +11.6 | 93.8 | +22.2 | 91.5 |
| QTM, 300 days | 11.6 | 4.0 | 2.9 | +6.5 | 97.2 | +12.6 | 95.0 |
| QTM, 1000 days | 4.7 | 1.2 | 1.1 | +2.3 | 99.2 | +4.0 | 97.9 |
| QTM, 3000 days | 0.1 | 0.0 | 0.0 | 0.0 | 100.0 | +0.1 | 100.0 |
| ComCat, 25 km | 58.5 | 37.9 | 13.2 | +14.7 | 84.3 | +13.0 | 90.1 |
| ComCat, 50 km | 45.7 | 21.9 | 6.5 | +7.2 | 90.9 | +3.8 | 95.5 |
| ComCat, 100 km | 35.6 | 11.9 | 3.5 | +3.7 | 95.1 | +0.9 | 98.1 |
| ComCat, 200 km | 27.3 | 5.4 | 1.7 | +2.0 | 97.8 | +0.2 | 99.4 |
| ComCat, 400 km | 21.2 | 2.6 | 1.0 | +1.2 | 98.9 | +0.1 | 99.9 |
| ComCat, 30 days | 40.0 | 13.0 | 6.0 | +8.0 | 94.6 | +16.8 | 95.5 |
| ComCat, 100 days | 30.3 | 7.2 | 3.3 | +4.6 | 97.0 | +12.0 | 97.8 |
| ComCat, 300 days | 21.4 | 3.7 | 1.8 | +2.4 | 98.5 | +8.2 | 98.9 |
| ComCat, 1000 days | 12.6 | 1.6 | 0.8 | +1.1 | 99.3 | +4.6 | 99.5 |
| ComCat, 3000 days | 5.6 | 0.6 | 0.3 | +0.4 | 99.8 | +2.0 | 99.8 |
| GeoNet, 25 km | 37.2 | 16.1 | 6.1 | +7.0 | 91.4 | +4.5 | 94.6 |
| GeoNet, 50 km | 26.9 | 7.5 | 2.9 | +3.9 | 96.0 | +1.3 | 97.1 |
| GeoNet, 100 km | 17.8 | 2.6 | 1.3 | +2.0 | 98.6 | −0.1 | 98.3 |
| GeoNet, 200 km | 10.3 | 1.0 | 0.6 | +1.0 | 99.5 | −0.6 | 98.9 |
| GeoNet, 400 km | 4.6 | 0.4 | 0.3 | +0.4 | 99.8 | −0.6 | 99.3 |
| GeoNet, 30 days | 30.3 | 13.2 | 5.9 | +9.9 | 93.0 | +42.7 | 91.3 |
| GeoNet, 100 days | 21.7 | 7.4 | 3.6 | +6.6 | 96.1 | +32.0 | 94.9 |
| GeoNet, 300 days | 14.5 | 3.6 | 1.9 | +3.5 | 98.1 | +22.1 | 97.0 |
| GeoNet, 1000 days | 7.3 | 1.1 | 0.6 | +1.1 | 99.4 | +11.7 | 98.2 |
| GeoNet, 3000 days | 2.3 | 0.2 | 0.1 | +0.2 | 99.9 | +3.7 | 99.0 |
Note: Events without a strong link and background share without a limit: HS2011 34.6 and 22.8; GC2025 31.5 and 20.9; QTM 30.0 and 27.6; ComCat 58.5 and 54.7; GeoNet 46.9 and 31.4.

Table: Arithmetic checks added after the results were known. For five time limits, eight distance rules and a control without limits, we compared single-precision pair selection on the CPU with double-precision distances and integer microsecond lags. Gradients at the returned parameters use the mixed-precision GPU sums of the fit. For complete fits we took the maximum over free components in absolute value and over two backgrounds, the fitted one and its update from final probabilities. The update gave the larger value in every catalogue. For limited fits we used the fitted background {#tbl:checks widths=66,21,21,21,21,21}
| Quantity | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Pairs on the wrong side of a limit, largest number | 18 | 24 | 30 | 23 | 38 |
| Aftershocks that such pairs carry, largest number | 1.2 × $10^{-5}$ | 2.4 × $10^{-6}$ | 4.0 × $10^{-4}$ | 3.0 × $10^{-4}$ | 9.3 × $10^{-4}$ |
| Events with an earlier one in the same instant | 4 | 1 | 0 | 0 | 0 |
| Largest gradient per event at the complete fit | 4.0 × $10^{-6}$ | 3.8 × $10^{-6}$ | 7.0 × $10^{-6}$ | 1.2 × $10^{-6}$ | 2.8 × $10^{-6}$ |
| Largest gradient per event at six fits with a limit | 6.1 × $10^{-7}$ | 6.3 × $10^{-7}$ | 5.6 × $10^{-7}$ | 9.6 × $10^{-7}$ | 5.6 × $10^{-7}$ |
| Shortest time between events not simultaneous (s) | 0.01 | 0.025 | 0.017 | 0.03 | 0.019 |
Note: Of the 1826 stored fits, none has a number that is not finite, the longest took 321 passes over the pairs, and 1 cannot carry a verdict, because $q$ reached the edge of its range. The six fits with a limit were repeated: matched limits of 100 km and of 300, 1000 and 3000 days, and limits of 100 km and 300 days with the whole integral; the 30 changes of the background share are those stored before. The card keeps times in steps of 80 microseconds, far below the shortest time of the last row.

Table: Programs for the triggering model in space and time whose source code or manual we read on 23 December 2026: which pairs they leave out and where the integral of the law ends. We ran none of them, and the list is not complete {#tbl:programs widths=52,74,48}
| Program and version | Limit on the pairs | Integral of the law |
|---|---|---|
| etas, 4.1.0, commit a644aae | distance: a multiple of the rupture length, 100 in every example; none in time | whole plane, whole period |
| EarthquakeNPP, commit 26d1804, reference fits with etas 3.0.0 | the same, 100 in its ten configurations | whole plane, whole period |
| petai, commit 056f91f | the same, 50 in its example | whole plane, whole period |
| HIST-PPM, V3 of 2021 | distance: 2 × (1.67 × $10^{0.5M - 2}$ + 33.3) km in the files that come with it; the manual advises 4 or 8 instead of 2 for a more accurate estimate | study region, whole period |
| etas_toolkit, commit dd14fe1 | 120 km and 500 days by default | whole plane, whole period |
| ETASanisotropic, commit 01ee9f9 | distance and time, given by the user; the manual advises 1 to 5 rupture lengths and 100 to 365 days | ends at the limit |
| ETAS for R, 0.7.2, commit 53b8fe0 | none | study region, whole period |
| etasFLP, 2.4.0, commit f5c060b | none | study region, whole period |
| bayesianETAS, 2.0.1, commit b0193f4 | none | whole plane, whole period |
| SPDE-ETAS, commit 6858e6f | none | whole plane, whole period |
| TorchSTPP, commit 31b8919 | none | study region, or the whole plane as an option |
Note: The commits are those of these repositories of https://github.com: lmizrahi/etas, ss15859/EarthquakeNPP, lmizrahi/petai, nisarg3176/etas_toolkit, ChrGrimm/ETASanisotropic, jalilian/ETAS, cran/etasFLP, cran/bayesianETAS, sofiane-T-rahmani/SPDE-ETAS and LingfeiGe-UCAS/TorchSTPP. HIST-PPM comes with its manual [@ogata2021].

Table: First tested time limit from which no longer tested limit is below the band, including the limit itself (days). Changes count positions that differ between S and F over the full grid of time and distance limits. Added after the protocol {#tbl:score-grid widths=29,19,20,20,20,30,34}
| Catalogue | Blocks | G | S | F | Changed, time | Changed, distance |
|---|---:|---:|---:|---:|---:|---:|
| HS2011 | 20 | 1000 | 300 | 1500 | 6 | 0 |
| GC2025 | 20 | 3000 | 4000 | 5000 | 1 | 3 |
| QTM | 20 | 500 | 1000 | 1000 | 0 | 0 |
| ComCat | 20 | none | none | none | 0 | 1 |
| GeoNet | 20 | 1500 | 2000 | 2000 | 2 | 0 |
| HS2011 | 10 | 700 | 100 | 700 | 7 | 0 |
| GC2025 | 10 | 4000 | 700 | 4000 | 5 | 4 |
| QTM | 10 | 500 | 1000 | 1500 | 1 | 0 |
| ComCat | 10 | none | 10000 | none | 1 | 1 |
| GeoNet | 10 | 1500 | 1000 | 2000 | 5 | 2 |
Note: The 10 blocks join consecutive pairs of the original 20. Both partitions use the same events. None means that even the longest available lag is below the band. The grid stops at 3000 days for QTM and 10,000 days elsewhere.

Table: All changes of position between S and F with 20 blocks at the main magnitude threshold and fixed chosen background. The two scores have the same total. Positions use unrounded values. Added after the protocol {#tbl:score-changes widths=25,25,21,22,22,28,28}
| Catalogue | Limit | Gain | Dispersion S | Dispersion F | Position S | Position F |
|---|---:|---:|---:|---:|---:|---:|
| HS2011 | 300 days | −368.37 | 187.29 | 105.42 | within the band | below the band |
| HS2011 | 500 days | −237.63 | 151.33 | 76.70 | within the band | below the band |
| HS2011 | 700 days | −170.52 | 134.99 | 65.47 | within the band | below the band |
| HS2011 | 1000 days | −106.88 | 114.32 | 52.52 | within the band | below the band |
| HS2011 | 4000 days | +52.70 | 44.51 | 18.14 | within the band | above the band |
| HS2011 | 5000 days | +55.99 | 30.03 | 10.96 | within the band | above the band |
| GC2025 | 4000 days | −107.32 | 73.90 | 46.18 | within the band | below the band |
| GC2025 | 400 km | −5.79 | 3.91 | 2.80 | within the band | below the band |
| GC2025 | 700 km | −4.44 | 2.54 | 1.84 | within the band | below the band |
| GC2025 | 1000 km | −3.59 | 1.88 | 1.38 | within the band | below the band |
| ComCat | 100 km | −195.38 | 111.68 | 83.61 | within the band | below the band |
| GeoNet | 7000 days | +55.92 | 28.40 | 12.43 | within the band | above the band |
| GeoNet | 10000 days | +16.49 | 14.36 | 5.07 | within the band | above the band |
Note: S and F rescale both laws retrospectively to the observed count of later events. Only G compares the original fitted rates. Above or below the band, the limited law scores higher or lower than the complete law, respectively, by more than twice the dispersion for that allocation across blocks.

Table: The law that ends at 300 days, matched, against the complete law on the later events, with four ways to treat the dependence between blocks. The *cost of the count* is $X-N-N\ln(X/N)$ for integrated conditional intensity $X$ along the observed history and $N$ observed events. The gain G is that of S or F plus the first cost minus the second. Calculated after the results were known {#tbl:dependence widths=54,24,24,24,24,24}
| Quantity | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Later events | 9578 | 8804 | 9249 | 19,701 | 17,368 |
| Intensity integral, complete law | 11,528 | 11,608 | 12,390 | 18,531 | 24,014 |
| Intensity integral, law that ends | 11,360 | 11,120 | 11,743 | 18,105 | 23,247 |
| Cost of the count, complete law | 175.0 | 369.8 | 436.8 | 36.2 | 1018.6 |
| Cost of the count, law that ends | 147.7 | 259.9 | 285.8 | 68.4 | 815.5 |
| *G, fitted rates* |  |  |  |  |  |
| Gain | −341.1 | −876.3 | −220.8 | −882.1 | −976.0 |
| Over the dispersion, 20 blocks | −3.94 | −7.39 | −3.79 | −14.86 | −4.77 |
| Over the dispersion, 10 blocks | −2.92 | −5.20 | −2.77 | −14.56 | −3.74 |
| Over the dispersion, 5 blocks | −2.36 | −3.96 | −2.55 | −14.64 | −2.66 |
| Over the dispersion, 20 blocks, correlated | −1.88 | −3.33 | −2.65 | −11.81 | −2.28 |
| Autocorrelation, one block and two | +0.63; +0.44 | +0.66; +0.43 | +0.34; +0.05 | +0.23; 0.00 | +0.63; +0.31 |
| *All 116 comparisons, below, within and above the band: 20 blocks 42, 32, 42; 10 41, 38, 37; 5 40, 45, 31; correlated 34, 52, 30* |  |  |  |  |  |
| *S, event scores after scaling* |  |  |  |  |  |
| Gain | −368.4 | −986.2 | −371.8 | −850.0 | −1179.0 |
| Over the dispersion, 20 blocks | −1.97 | −3.65 | −6.87 | −11.92 | −3.13 |
| Over the dispersion, 10 blocks | −1.56 | −2.69 | −4.84 | −11.80 | −2.42 |
| Over the dispersion, 5 blocks | −1.19 | −2.27 | −4.16 | −18.59 | −1.74 |
| Over the dispersion, 20 blocks, correlated | −0.96 | −1.37 | −4.33 | −10.98 | −1.48 |
| Autocorrelation, one block and two | +0.62; +0.48 | +0.75; +0.40 | +0.43; +0.11 | +0.08; −0.21 | +0.63; +0.21 |
| *All 116 comparisons, below, within and above the band: 20 blocks 43, 45, 28; 10 31, 62, 23; 5 26, 66, 24; correlated 21, 75, 20* |  |  |  |  |  |
| *F, block likelihood after scaling* |  |  |  |  |  |
| Gain | −368.4 | −986.2 | −371.8 | −850.0 | −1179.0 |
| Over the dispersion, 20 blocks | −3.49 | −5.98 | −6.22 | −13.76 | −4.19 |
| Over the dispersion, 10 blocks | −2.61 | −4.19 | −4.45 | −14.01 | −3.25 |
| Over the dispersion, 5 blocks | −2.03 | −3.24 | −4.06 | −16.37 | −2.31 |
| Over the dispersion, 20 blocks, correlated | −1.56 | −2.24 | −4.37 | −12.05 | −1.88 |
| Autocorrelation, one block and two | +0.67; +0.53 | +0.75; +0.49 | +0.34; +0.07 | +0.13; −0.09 | +0.67; +0.28 |
| *All 116 comparisons, below, within and above the band: 20 blocks 52, 32, 32; 10 50, 38, 28; 5 49, 42, 25; correlated 37, 56, 23* |  |  |  |  |  |
Note: *Correlated*: the dispersion of 20 blocks multiplied by $\sqrt{(1+r)/(1-r)}$, the factor for a long first-order autoregressive series, with the autocorrelation $r$ observed at one block, if positive. The autocorrelation is divided by the sum of squares of the 20 blocks around their common mean; @tbl:parts gives the same coefficient. It mixes a trend of the expected gain with dependence, so that the enlarged dispersion is a sensitivity calculation. The 116 comparisons are the 13 time limits (nine in QTM) and 11 distances of @tbl:ends-later. They share events, reference and catalogue, and no correction was made for their number.

Table: The later-event score under two laws, with a background of narrow sources that change in time. For each catalogue and score, number of synthetic catalogues in which the law that ends falls below the band, with the exact 95 % interval of the proportion in per cent. Under the first law the limit of 300 days is true, and under the second one it is false. Planned on 28 December 2026, after the main results were known {#tbl:calibration-scores widths=50,25,25,25,25,25}
| Quantity | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| *Law that ends at 300 days* |  |  |  |  |  |
| Catalogues: drawn, failed, excluded | 20, 0, 0 | 20, 0, 0 | 20, 0, 0 | 20, 0, 0 | 20, 0, 0 |
| 300 days, G, 20 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, G, 10 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, G, 5 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 19 (75.1 to 99.9) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, S, 20 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, S, 10 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 19 (75.1 to 99.9) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, S, 5 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 18 (68.3 to 98.8) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, F, 20 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, F, 10 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, F, 5 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 1000 days, G, 20 blocks | 0 of 20 | 20 of 20 | 18 of 20 | 20 of 20 | 20 of 20 |
| 100 km, G, 20 blocks | 20 of 20 | 16 of 20 | 17 of 20 | 20 of 20 | 19 of 20 |
| Gain G at 300 days, range | −856 to −648 | −1133 to −843 | −729 to −97 | −1075 to −704 | −1043 to −868 |
| Scatter of G over its mean dispersion, 20; 10; 5 blocks | 0.8; 0.7; 0.5 | 0.9; 0.7; 0.6 | 4.7; 4.5; 4.9 | 1.9; 1.4; 1.0 | 0.4; 0.3; 0.2 |
| Autocorrelation of G, one block, mean | +0.30 | +0.26 | −0.01 | +0.61 | +0.70 |
| *Law without an end* |  |  |  |  |  |
| Catalogues: drawn, failed, excluded | 20, 0, 0 | 20, 0, 0 | 20, 0, 0 | 20, 0, 0 | 20, 0, 0 |
| 300 days, G, 20 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, G, 10 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, G, 5 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, S, 20 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, S, 10 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, S, 5 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, F, 20 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, F, 10 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 300 days, F, 5 blocks | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) | 20 (83.2 to 100) |
| 1000 days, G, 20 blocks | 20 of 20 | 20 of 20 | 20 of 20 | 20 of 20 | 20 of 20 |
| 100 km, G, 20 blocks | 18 of 20 | 20 of 20 | 17 of 20 | 20 of 20 | 17 of 20 |
| Gain G at 300 days, range | −2082 to −1705 | −2725 to −2324 | −2102 to −1782 | −1636 to −1110 | −1184 to −915 |
| Scatter of G over its mean dispersion, 20; 10; 5 blocks | 0.9; 0.8; 0.7 | 0.8; 0.7; 0.6 | 0.8; 0.7; 0.5 | 1.5; 1.1; 0.8 | 0.8; 0.6; 0.4 |
| Autocorrelation of G, one block, mean | +0.19 | +0.25 | +0.33 | +0.58 | +0.62 |
| *The two laws compared* |  |  |  |  |  |
| Separation, G | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 0.82 (0.68 to 0.93) |
| Separation, S | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 0.78 (0.62 to 0.91) |
| Separation, F | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | 0.78 (0.62 to 0.91) |
| Observed gain G | −341 | −876 | −221 | −882 | −976 |
| G at or below the observed one, law that ends at 300 days | 20 of 20 | 19 of 20 | 9 of 20 | 8 of 20 | 4 of 20 |
| The same, law without an end | 20 of 20 | 20 of 20 | 20 of 20 | 20 of 20 | 14 of 20 |
Note: *Separation*: probability that a draw with a true limit scores higher than one without a limit (ties count half), with a bootstrap interval. At 0.5 neither law tends to rank higher. *Scatter*: standard deviation of the gain between catalogues over the mean dispersion from blocks; it would be near one if the blocks measured the uncertainty of the gain. The laws, constants and background come from the observed catalogue, so that the last two rows are no $p$-values. A limit of 1000 days leaves out no true pair under the first law, although it is not the generating law, and is false under the second one; one of 100 km is false under both, because neither law ends in space. Their positions for S and F are in the file calibration/results/summary.json. The interval that holds for the ten cells of G with 20 blocks at once is 74.1 to 100 % in each of them.

Table: The background share in the synthetic catalogues of @tbl:calibration-scores against the known truth, in per cent of the true share: mean and range over the catalogues with valid fits to the whole period. *Change* is that of the limited fit against the complete one, the only quantity that an observed catalogue gives. *Right origins*: events, in per cent, whose most probable origin is the true one {#tbl:calibration-bias widths=44,26,26,26,26,26}
| Quantity | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| Observed catalogue: change by 300 days | +24.1 | +31.1 | +12.6 | +8.2 | +22.1 |
| *Law that ends at 300 days* |  |  |  |  |  |
| The events chose the smoothing of the source | 0 of 20 | 0 of 20 | 11 of 20 | 13 of 20 | 0 of 20 |
| Error, complete fit, smoothing chosen | −54.7 (−56.6 to −53.2) | −49.1 (−50.8 to −48.1) | −19.8 (−31.9 to −10.2) | −6.9 (−9.0 to −5.4) | −38.3 (−39.9 to −37.0) |
| Error, 300 days, smoothing chosen | −22.3 (−23.6 to −21.2) | −11.2 (−12.1 to −10.0) | −2.3 (−8.4 to +2.2) | −0.3 (−0.6 to +0.2) | −9.4 (−10.6 to −8.7) |
| Change by 300 days, smoothing chosen | +71.7 (+66.2 to +76.0) | +74.4 (+70.8 to +79.7) | +23.1 (+13.9 to +34.7) | +7.1 (+5.7 to +9.4) | +46.9 (+44.6 to +49.2) |
| Error, complete fit, smoothing of the source | −42.8 (−44.4 to −41.3) | −37.0 (−38.3 to −35.8) | −10.9 (−11.9 to −10.1) | −5.8 (−6.6 to −5.4) | −37.3 (−38.5 to −36.1) |
| Error, 300 days, smoothing of the source | −17.0 (−18.0 to −16.1) | −7.3 (−8.0 to −6.1) | +1.8 (+0.6 to +2.7) | −0.2 (−0.6 to +0.2) | −9.5 (−10.5 to −8.7) |
| Change by 300 days, smoothing of the source | +45.3 (+42.7 to +47.6) | +47.2 (+44.8 to +50.0) | +14.2 (+13.4 to +14.7) | +6.0 (+5.7 to +6.6) | +44.4 (+42.5 to +46.0) |
| Right origins, complete fit, smoothing chosen | 67.8 (67.2 to 68.6) | 71.1 (70.5 to 71.6) | 74.5 (71.7 to 76.8) | 89.3 (88.8 to 89.7) | 75.2 (74.7 to 75.6) |
| Right origins, 300 days, smoothing chosen | 75.8 (75.1 to 76.3) | 79.5 (78.7 to 80.2) | 77.3 (76.5 to 78.2) | 89.8 (89.5 to 90.1) | 77.7 (77.3 to 78.0) |
| *Law without an end* |  |  |  |  |  |
| The events chose the smoothing of the source | 0 of 20 | 1 of 20 | 0 of 20 | 7 of 20 | 0 of 20 |
| Error, complete fit, smoothing chosen | −41.9 (−44.7 to −40.3) | −33.0 (−35.4 to −17.6) | −27.3 (−29.6 to −26.2) | −2.5 (−4.4 to 0.0) | −21.7 (−23.2 to −19.6) |
| Error, 300 days, smoothing chosen | +14.0 (+10.3 to +17.1) | +35.6 (+32.3 to +41.1) | +6.5 (+4.1 to +8.2) | +8.6 (+8.0 to +9.0) | +14.8 (+13.9 to +15.7) |
| Change by 300 days, smoothing chosen | +96.2 (+91.0 to +102.5) | +102.8 (+71.3 to +108.5) | +46.6 (+44.7 to +48.6) | +11.4 (+8.9 to +13.5) | +46.7 (+43.4 to +48.6) |
| Error, complete fit, smoothing of the source | −27.2 (−29.7 to −25.7) | −19.5 (−21.1 to −15.6) | −4.5 (−6.5 to −3.3) | −0.4 (−1.0 to +0.2) | −20.1 (−21.5 to −18.9) |
| Error, 300 days, smoothing of the source | +20.5 (+16.2 to +24.1) | +40.5 (+37.4 to +43.1) | +17.4 (+15.2 to +19.0) | +8.7 (+8.3 to +9.2) | +14.9 (+14.1 to +15.8) |
| Change by 300 days, smoothing of the source | +65.5 (+61.8 to +68.5) | +74.5 (+69.5 to +78.0) | +22.9 (+21.9 to +23.8) | +9.2 (+8.8 to +9.8) | +43.8 (+42.3 to +45.4) |
| Right origins, complete fit, smoothing chosen | 67.9 (67.4 to 68.6) | 71.1 (70.5 to 73.0) | 70.7 (70.2 to 71.2) | 85.1 (84.5 to 85.8) | 70.6 (70.1 to 71.0) |
| Right origins, 300 days, smoothing chosen | 70.5 (69.8 to 71.7) | 72.4 (71.7 to 72.9) | 73.0 (72.5 to 73.5) | 85.2 (84.8 to 85.7) | 71.7 (71.4 to 72.2) |
Note: *Smoothing of the source*: the neighbour and least width of the background from which the sources were made, before they were narrowed. No background of the list is as narrow as the sources, so that an error remains even with that smoothing.

Table: The ten models from which the catalogues of @tbl:calibration-scores were drawn, each fitted to the whole observed catalogue. The symbols are those of Eq. 2 of the article. The Gaussians in space were multiplied by the factor of the last row after the fit {#tbl:calibration-sources widths=54,24,24,24,24,24}
| Quantity | HS2011 | GC2025 | QTM | ComCat | GeoNet |
|---|---:|---:|---:|---:|---:|
| *Law that ends at 300 days* |  |  |  |  |  |
| Factor $k_0$ (1/day) | 8.29 | 11.84 | 38.13 | 2.70 | 5.22 |
| Growth of the number, $\alpha$ | 1.17 | 1.20 | 1.01 | 1.45 | 1.14 |
| Constant $c$ (days) | 0.0044 | 0.0029 | 0.0006 | 0.0112 | 0.0069 |
| Exponent $p$ in time | 1.029 | 1.022 | 0.975 | 1.116 | 1.073 |
| Reach $D$ (km) | 0.132 | 0.097 | 0.048 | 9.524 | 1.802 |
| Growth of the reach, $\gamma$ | 0.71 | 0.80 | 0.75 | 0.47 | 0.36 |
| Exponent $q$ with distance | 0.36 | 0.42 | 0.36 | 1.01 | 0.64 |
| Background share of the fit (%) | 31.9 | 29.4 | 31.7 | 59.6 | 41.6 |
| True share of the draws, mean (%) | 31.8 | 29.3 | 32.1 | 59.6 | 41.7 |
| Width in time chosen (years) | 2 | 5 | 5 | 10 | 5 |
| Log-likelihood, 2 years, less the best | 0 | −644 | −24 | −15,945 | −309 |
| Log-likelihood, 5 years, less the best | −112 | 0 | 0 | −3981 | 0 |
| Log-likelihood, 10 years, less the best | −565 | −325 | −157 | 0 | −732 |
| Factor of the widths in space | 0.1 | 0.1 | 0.1 | 0.25 | 0.1 |
| *Law without an end* |  |  |  |  |  |
| Factor $k_0$ (1/day) | 6.58 | 9.10 | 23.25 | 2.65 | 4.81 |
| Growth of the number, $\alpha$ | 1.15 | 1.17 | 1.00 | 1.44 | 1.14 |
| Constant $c$ (days) | 0.0072 | 0.0052 | 0.0014 | 0.0119 | 0.0082 |
| Exponent $p$ in time | 1.082 | 1.082 | 1.041 | 1.127 | 1.098 |
| Reach $D$ (km) | 0.135 | 0.097 | 0.047 | 9.555 | 1.782 |
| Growth of the reach, $\gamma$ | 0.71 | 0.81 | 0.75 | 0.47 | 0.38 |
| Exponent $q$ with distance | 0.37 | 0.42 | 0.37 | 1.01 | 0.65 |
| Background share of the fit (%) | 26.0 | 22.1 | 29.7 | 55.2 | 34.9 |
| True share of the draws, mean (%) | 25.6 | 22.2 | 30.8 | 55.0 | 34.9 |
| Width in time chosen (years) | 2 | 5 | 2 | 10 | 5 |
| Log-likelihood, 2 years, less the best | 0 | −220 | 0 | −8510 | −62 |
| Log-likelihood, 5 years, less the best | −375 | 0 | −370 | −3012 | 0 |
| Log-likelihood, 10 years, less the best | −772 | −206 | −549 | 0 | −556 |
| Factor of the widths in space | 0.1 | 0.1 | 0.1 | 0.25 | 0.1 |
Note: The width in time is the best of three. In ComCat a background constant in time fits better than any of them (@tbl:control-local). The files are in calibration/results/sources of research/triggering_limits, with the background probability of each event.

Table: HS2011 at $M$ ≥ 2.5 with every event, as in the main analysis, and without the events coded as regional. Calculated on 29 December 2026, after the main results were known {#tbl:regional-events widths=80,47,47}
| Quantity | Every event | Without regional events |
|---|---:|---:|
| *Triggering model, whole catalogue* |  |  |
| Events of the fit | 39,730 | 35,069 |
| Smoothing chosen | 5 neighbours, at least 2 km | 5 neighbours, at least 2 km |
| Background share of the complete fit (%) | 22.8 | 21.4 |
| Change by 100 km, matched (%) | −1.2 | −1.1 |
| Change by 300 days, matched (%) | +24.1 | +23.7 |
| Change by 1000 days, matched (%) | +12.0 | +11.6 |
| Change by 300 days, whole (%) | +35.3 | +34.0 |
| *Later events, 20 blocks: gain, dispersion and position* |  |  |
| Later events | 9578 | 8377 |
| Intensity integral of the complete law over their number | 1.20 | 1.22 |
| 100 km, G | +61.5 ± 12.6, above | +54.3 ± 10.6, above |
| 100 km, S | +59.4 ± 12.8, above | +52.6 ± 11.9, above |
| 100 km, F | +59.4 ± 12.5, above | +52.6 ± 11.0, above |
| 300 days, G | −341.1 ± 86.6, below | −222.9 ± 81.7, below |
| 300 days, S | −368.4 ± 187.3, within | −249.4 ± 190.1, within |
| 300 days, F | −368.4 ± 105.4, below | −249.4 ± 101.7, below |
| 1000 days, G | −49.1 ± 35.6, within | −21.6 ± 28.4, within |
| 1000 days, S | −106.9 ± 114.3, within | −78.8 ± 124.7, within |
| 1000 days, F | −106.9 ± 52.5, below | −78.8 ± 50.6, within |
| *Nearest neighbour* |  |  |
| Events without a strong link (%) | 34.6 | 32.7 |
| Change of their number by 100 km (%) | +1.7 | +1.6 |
| Strong links changed by 100 km (%) | 1.3 | 1.2 |
| Change of their number by 300 days (%) | +4.7 | +4.7 |
| Strong links changed by 300 days (%) | 3.0 | 2.8 |
| *Count before and after, 300 to 1000 days: asymmetry and main events* |  |  |
| Main events of all sizes | +0.10 ± 0.10 (138) | +0.19 ± 0.09 (108) |
| The largest ones | +0.42 ± 0.13 (17) | +0.46 ± 0.17 (12) |
Note: The programs and the choice of the smoothing are those of the other tables, and the first column gives their results again. The position is that against the band of two dispersions. The threshold of the strong links was fitted again. The 200 synthetic catalogues of @tbl:calibration-scores were drawn from the fits with every event and were not repeated.

# More about the limits, the later events and the synthetic catalogues

This section holds details that the article sums up, in the order of the article. The gains of the later events are in @tbl:later and @tbl:terms, those of the worst events in @tbl:worst.

*How the gains are allocated* (added, @tbl:score-grid and @tbl:score-changes). In block $b$, let $D_b$ sum the log ratios of the intensities at its $n_b$ events. Use limited over complete throughout. Write $L_b$ and $C_b$ for the conditional intensities integrated along the observed history, and $N$, $L$, $C$ for the sums of $n_b$, $L_b$, $C_b$ over the later period. Each arrival updates the history. The integrals therefore depend on events unknown at the end of the fit. The original gain is $G_b=D_b-(L_b-C_b)$. We kept the event contributions $S_b=D_b-n_b\ln(L/C)$ to quantify how much the spatial and temporal distribution of the event scores varies across blocks after removing the contribution of the total count. They use a common normalization for the entire later period. They omit the integrated term of an individual rescaled block. Including it gives $F_b=S_b-N(L_b/L-C_b/C)$. Both retrospective totals equal the total of G plus $L-C-N\ln(L/C)$. Knowing the observed total is essential for this interpretation. Neither normalization is a forecast.

For each allocation, we compare the total with twice the sample standard deviation of the block contributions times the square root of the block count. The original blocks follow @tbl:blocks. At the chosen fixed background and main threshold, we integrated the complete law in every block and the limited laws directly in {{audit.direct}} comparisons (100 km, 300 and 1000 days in each catalogue). For the other limits we recovered $L_b=C_b+S_b+n_b\ln(L/C)-G_b$ from the saved contributions. We checked this reconstruction against all the direct integrations. In {{audit.20.cases}} comparisons, changing from S to F changed the position of {{audit.20.changed_days}} time and {{audit.20.changed_km}} distance limits with 20 blocks. Joining adjacent blocks in pairs gave {{audit.10.changed}} changes on the same data. The added program score_sensitivity.py supplies the contributions and both partitions. It also checked the total-score identity in {{audit.control}} stored control records, including repeated fits and variants. The earlier control simulations and updating-background runs lack separate block integrals, so we give only S for their scaled comparisons. The later simulations under two laws retain both block integrals. The decisions of the protocol were not changed.

*The number of events and the dependence between blocks* (added, @tbl:dependence). A law with integrated intensity $X$ along the observed history loses $X-N-N\ln(X/N)$ units against itself scaled to the observed count $N$. The gain G is the total of S or F plus this cost for the complete law minus the cost for the limited one. In the four regional catalogues both integrals exceed the observed count, the complete law’s by more. In ComCat both fall short, the limited law’s by more. These differences measure accumulated discrepancies along the observed history. They do not measure error in a forecast of the total made at the end of the fit. The gains of consecutive blocks are correlated around their common mean. This mixes a trend of the expected gain with dependence between blocks, and one catalogue cannot separate them. One source of such a trend is the length of the blocks, which hold equal numbers of events but last from {{cal.blocks.days.least}} to {{cal.blocks.days.most}} days (@tbl:blocks). The correlation of the gain with that length is {{cal.blocks.length.least}} to {{cal.blocks.length.most}} in HS2011, GC2025 and GeoNet, {{cal.blocks.length.comcat}} in ComCat and {{cal.blocks.length.qtm}} in QTM. Joining the blocks into 10 or 5 blocks, or enlarging the dispersion for a first-order autoregression, changes the position of some limits. Each of these ways has its own weakness: few blocks give an uncertain dispersion, and an autocorrelation estimated from 20 terms is itself uncertain and biased towards zero. We therefore report them side by side and choose none.

*Two laws and a difficult kind of background* (added, @tbl:calibration-scores, @tbl:calibration-bias and @tbl:calibration-sources). The plan asked for 20 more draws where one to three of the first 20 catalogues with a true limit fell below the band. No setting met that rule, because all 20 fell below it in each of the five, and no fit failed. By a rule of the plan, the band is not a 5 % test if the interval that holds for the ten cells at once lies above 5 % in some catalogue whose law ends. This interval is {{cal.scsn-hs2011.ends.G.20.all.low}} to {{cal.scsn-hs2011.ends.G.20.all.high}} % in all five. The plan names the frequency under the law that ends a frequency of false alarms, and that name is right for the limit of 300 days only. A limit of 1000 days lies beyond the end of that law: it leaves out no true pair, but it is not the generating law. Under the other law it is false. A limit of 100 km is false under both, because neither law ends in space. <!-- holds: cal.scsn-hs2011.ends.1000.below = 0; cal.scsn-gc2025.ends.1000.below = 20; cal.scedc-qtm.ends.1000.below = 18; cal.comcat-global.ends.1000.below = 20; cal.geonet-nz.ends.1000.below = 20 --> Under the first law the limit of 1000 days fell below the band in {{cal.scedc-qtm.ends.1000.below}} of the {{cal.scedc-qtm.ends.1000.of}} catalogues made from QTM, in none of those made from HS2011 and in all those made from the other three. Under the second law it fell below the band in every catalogue. In HS2011 the position of this longer limit thus differed between the two scenarios.

Several features restrict what these numbers mean. The two settings of a catalogue differ in more than the end of the law. Constants, background and duration of the sources were fitted for each law (@tbl:calibration-sources), so that the true background shares differ and the sources of QTM last {{cal.scedc-qtm.ends.width}} years with one law and {{cal.scedc-qtm.endless.width}} with the other. The separation compares two whole scenarios. All draws of one setting share one fitted source, so that they do not contain the uncertainty of that source. The width in time of the source was chosen among 2, 5 and 10 years and lies at an edge of that list in HS2011, in ComCat and, for the law without an end, in QTM. The width in space was fixed after earlier trials with the law that ends, in which 14 of 15 catalogues fell below the band, so that a high frequency was expected. The three catalogues from southern California overlap. The scenario also exaggerates the rise of the background share in the four regional catalogues (first row of @tbl:calibration-bias). A separation of 1.00 with an interval of 1.00 to 1.00 means that the 20 gains of one law do not overlap the 20 of the other, and does not mean certainty.

The losses are mainly an offset and not scatter. With the law that ends, the mean loss is {{cal.offset.least}} to {{cal.offset.most}} times the standard deviation between draws in four settings and {{cal.offset.qtm}} times in QTM, where two smoothings were chosen. Taking away the mean gain of each block over the 20 draws leaves a correlation between consecutive blocks of at most {{cal.residual.most}} in {{cal.residual.small}} of the ten settings, against {{cal.raw.least}} to {{cal.raw.most}} around the mean of each draw. The exceptions are QTM with the law that ends ({{cal.residual.qtm}}) and ComCat ({{cal.residual.comcat.ends}} and {{cal.residual.comcat.endless}}). There the draws differ in level, partly with the smoothing chosen: if the mean of each draw is removed too, the three correlations are at most {{cal.level.size}} in size. The enlarged dispersion of @tbl:dependence therefore need not be nearer to the true uncertainty (added; calibration/offsets.py).

The observed gains are compared with the simulated ones in the last rows of @tbl:calibration-scores. In four catalogues the observed loss is smaller than that of every catalogue drawn without an end. This does not support an end at 300 days: the sources are narrower than the fitted ones by a factor that we chose, and the loss depends on that choice (with the wide and constant sources of @tbl:control the true limit was not below the band in any regional catalogue). In HS2011 the observed loss is also smaller than in every catalogue whose law ends, so that this scenario does not reproduce that catalogue. The summary program sealed with the plan overwrote the errors of the background share for the smoothing chosen in each catalogue. The program calibration/bias.py, written after the draws, calculates them from the same files with the same formulas and checks that every other error is unchanged.

*Further checks at 300 days* (added, score_diagnostics.py). For @tbl:later we also maximised the score of each law separately over the eight smoothings on the later events themselves. Even with this retrospective choice the limited law lost {{diag.loss}} log-likelihood units. Both maxima use the same scoring data.

With a smooth, constant background (@tbl:control and @tbl:control-endless), the standard deviation of G over the 20 draws of a setting was {{diag.scatter}} times the mean dispersion within a draw. In the 80 further draws for ComCat with a true limit, G divided by its dispersion had mean {{diag.mean}} and standard deviation {{diag.sd}}, with {{diag.below}} values below −2. For ComCat with narrow, time-varying sources (@tbl:calibration-scores), the standard deviation of G across draws divided by the mean within-draw dispersion was {{diag.comcat.ends}} with a true limit at 300 days and {{diag.comcat.endless}} without one. Mean G with the third and fifth neighbours was {{diag.ends.3}} and {{diag.ends.5}} when the law ended, and {{diag.endless.3}} and {{diag.endless.5}} when it did not. The grouping is descriptive.

With a smooth, constant background, the integral of the complete fit divided by the later count ranged from {{diag.endless}} in the 100 draws without a true limit and from {{diag.ends}} in the 100 with one. With narrow, changing sources in the four regional catalogues it ranged from {{diag.varying}}. These ranges refer to individual draws with the smoothing chosen anew. With smoothing fixed as in @tbl:chance, the standard deviation over 20 draws of the relative rise in background share was {{diag.rise}} percentage points.

*Reproducing the six steps (added).* The ten original fixed-limit examples in results/added/judge_limit stop before simulation. The revised program handles source-dependent radii and requires a time limit shorter than the first 70 % of the catalogue. The separate grid scripts ends.py and later_ends.py use limits below 95 % of the full span. Thus 10,000 days in HS2011 and GeoNet and 3000 days in QTM can affect the later-event score even though they exclude no pairs during the early fit. For example, judge_limit.py with scedc-qtm, magnitude threshold 3, 2.5 rupture lengths (minimum 1 km), one draw per law and seed 1 used {{demo.sample.events}} observed events. It generated {{demo.complete.events}} events from the complete fit and {{demo.limited.events}} from the matched fit. In each of the three catalogues it chose among eight smoothings and ran {{demo.fits}} valid full-period fits (complete, matched and whole integral for each smoothing). It recomputed each synthetic source radius from its magnitude. The revised tool stores both integrated intensities by block and reports G, S and F for the observed data and each simulation. <!-- holds: demo.complete.position = below the band; demo.limited.position = above the band --> With the chosen smoothing and G, the limited law was below the band in the first simulation and above it in the second. These two runs demonstrate execution only. Estimating frequencies requires repeated draws. The archived report was written by the program of 27 December, which said *reject the limit* and *prefer the limit*. The present program applies the same rule and says *below the band*, *within the band* and *above the band*, and adds the cost of the count. The input settings, fits, exclusions and generated-sample hashes are in results/added/judge_demo.json. Here the source is fitted again. Thread counts can alter its last digits and hence the hashes even for the same seed. With the recorded software and GPU, two threads for each library reproduced both hashes in a check. One thread changed both hashes but preserved counts and band positions (see the model README). The 200 draws of @tbl:calibration-scores use saved sources.

*Further work on limits.* For two sets of real data on crime, limits in distance and time were compared with each other, without a fit that has none (Liu et al. 2026, preprint arXiv:2603.28556). Two studies compared neural models with ETAS using different lengths of earthquake history. For temporal ETAS, the mean log-likelihood levelled off after about 100 past events [@zhan2026a]. In space and time, the neural kernel model ST-NKF used the most recent 1,142 to 14,933 events, depending on the catalogue. Its conditional spatial log-likelihood was slightly lower than that of full-history ETAS and comparable to that of ETAS with the same limited history. The authors attributed the difference mainly to the shorter history [@zhan2026b]. Sornette and Petrillo (2026, preprint arXiv:2609.37213) asked how many past earthquakes carry a given share of the triggering still to come; their answer follows from the law in time and the productivity of each event, and does not compare fits with and without a limit.

*Sources of the limits.* The programs etas (100 rupture lengths in its examples) [@mizrahi2026], HIST-PPM [@ogata2021] and etas_toolkit (https://github.com/nisarg3176/etas_toolkit; 500 days and 120 km by default) cut the pairs and not the integral; @tbl:programs gives their versions. HIST-PPM integrates over the study region and we over the sphere. 2.5 rupture lengths were used by @grimm2022a, 300 days and 50 km by Sornette and Petrillo in another preprint (2026, arXiv:2611.41350, version 1, p. 6), 3650 days and 400 km by Mansilla Sánchez and Mansilla (2026, preprint arXiv:2611.12890, version 1, p. 5) and 1000 days by @asayesh2023. The spatial list is a variant of @oates2015, who took the nearest in time and place together. We take up to ten preceding rows in order of distance, breaking ties in favour of the later row. We then omit simultaneous candidates without refilling the list. At the main thresholds this affects {{diag.ties.hs}} target events in HS2011, {{diag.ties.gc}} in GC2025 and none in the other catalogues (code_review.py). The other limits are ours; 300 days lie inside the 100 to 365 days of the manual of ETASanisotropic. In QTM, 3650 days leave out next to nothing, so that the change by 3650 days and 400 km is that of 400 km alone.

*First event of an epicentre* (@tbl:first and @tbl:first-ends). The largest event of an epicentre is known only at the end of a catalogue, so that later events have a say in which earlier ones are used. Of the events in the first 70 % of the time, {{first.scedc-qtm.removed}} of {{first.scedc-qtm.before}} are missing in QTM because of a larger one in the last 30 %, {{first.geonet-nz.removed}} of {{first.geonet-nz.before}} in GeoNet and none in the other three catalogues (these numbers count the events before the rule is applied). <!-- holds: first.scsn-hs2011.removed = 0; first.scsn-gc2025.removed = 0; first.comcat-global.removed = 0; first.same_background = 5; first.rejected = 5 --> With the first event of each epicentre instead, the changes by four limits moved by at most {{first.moved}} percentage points in QTM and by less than {{first.moved.but.scedc-qtm}} in the other catalogues, and the law that ends at 300 days was below the band again. <!-- holds: first_ends.scsn-hs2011.days = kept.scsn-hs2011.days; first_ends.scsn-gc2025.days = kept.scsn-gc2025.days; first_ends.scedc-qtm.days = kept.scedc-qtm.days; first_ends.comcat-global.days = none; first_ends.geonet-nz.days = kept.geonet-nz.days; first_ends.scsn-hs2011.place.days = kept_by_place.scsn-hs2011.days; first_ends.scsn-gc2025.place.days = kept_by_place.scsn-gc2025.days; first_ends.comcat-global.place.days = none; first_ends.geonet-nz.place.days = kept_by_place.geonet-nz.days --> The shortest limits from which none is below the band are unchanged for G. For S only the value for QTM changes, to {{first_ends.scedc-qtm.place.days}} days.

*Distance and time for selected pairs of limits.* The relative rise in background share depends on the pair compared. In QTM, 100 days and 2.5 rupture lengths with a 1 km minimum exclude nearly equal fractions of expected direct aftershocks ({{model.scedc-qtm.main.100 days, matched.lost}} and {{model.scedc-qtm.main.2.5 lengths, matched.lost}} %) but raise the share by {{model.scedc-qtm.main.100 days, matched.size}} and {{model.scedc-qtm.main.2.5 lengths, matched.size}} %, respectively (Table {{table.5.limits-scedc-qtm-1-5}}). In GC2025, 25 km and 3000 days leave out {{model.scsn-gc2025.main.25 km, matched.lost}} and {{model.scsn-gc2025.main.3000 days, matched.lost}} % of the expected direct aftershocks and raise the share by {{model.scsn-gc2025.main.25 km, matched.size}} and {{model.scsn-gc2025.main.3000 days, matched.size}} %; in GeoNet, 25 km and 1000 days leave out {{model.geonet-nz.main.25 km, matched.lost}} and {{model.geonet-nz.main.1000 days, matched.lost}} % and raise it by {{model.geonet-nz.main.25 km, matched.size}} and {{model.geonet-nz.main.1000 days, matched.size}} %. A different pair in QTM gives similar increases. Limits of 100 rupture lengths and 1000 days leave out {{model.scedc-qtm.main.100 lengths, matched.lost}} and {{model.scedc-qtm.main.1000 days, matched.lost}} % and raise it by {{model.scedc-qtm.main.100 lengths, matched.size}} and {{model.scedc-qtm.main.1000 days, matched.size}} %. With the shapes of the law held fixed, 100 km give {{span.model.main.100 km, matched.shapes_over_predicted.smallest}} to {{span.model.main.100 km, matched.shapes_over_predicted.largest}} % of the change that Eq. 5 predicts, and 300 days {{span.model.main.300 days, matched.shapes_over_predicted.smallest}} to {{span.model.main.300 days, matched.shapes_over_predicted.largest}} %.

*Extrapolating beyond the limit.* In HS2011, extending the fitted 30-day law without refitting makes the expected number of direct aftershocks exceed the number of observed events. The resulting relative change (Restored in Table {{table.5.limits-scsn-hs2011-2-5}}) is {{model.scsn-hs2011.main.30 days, matched.restored}} %. It describes the failure of that extrapolation. The fitted background share itself remains positive.

*Why 100 km change so little.* With a matched limit of 100 km the exponent $q$ falls by {{law.100 km, matched.q.size.least}} to {{law.100 km, matched.q.size.most}} % in the observed catalogues (@tbl:constants). In the regional catalogues the limit alone does not do this: in the synthetic catalogues of the protocol made from them with a law without an end, $q$ moved by at most {{moved_q.synthetic.most}} %. In those made from ComCat it fell by {{moved_q.world.least}} to {{moved_q.world.most}} %, so that there the limit alone can explain the fall. <!-- holds: model.scsn-hs2011.main.100 km, matched.change < chance.scsn-hs2011.endless.100 km, matched.bottom; model.scsn-gc2025.main.100 km, matched.change < chance.scsn-gc2025.endless.100 km, matched.bottom; model.scedc-qtm.main.100 km, matched.change < chance.scedc-qtm.endless.100 km, matched.bottom; model.comcat-global.main.100 km, matched.change < chance.comcat-global.endless.100 km, matched.bottom; model.geonet-nz.main.100 km, matched.change < chance.geonet-nz.endless.100 km, matched.bottom --> In the {{chance.draws}} drawn from the complete fit of each catalogue (@tbl:chance) 100 km raised the share by {{span.chance.endless.100 km, matched.bottom.size.smallest}} to {{span.chance.endless.100 km, matched.top.size.largest}} %, always more than in the observed one. The small change in the observed catalogues may therefore also mean that they do not follow the complete law in distance, or that the borders of the regions matter: with integrals over the region of each catalogue $q$ falls by only {{moved_q.region.least}} to {{moved_q.region.most}} %. The count before and after large events differs from the complete law at 1 to 10 km in the regional catalogues, but says nothing there about 100 km (@tbl:before-distance).

*Other backgrounds* (@tbl:finer and @tbl:scales). Of seven backgrounds finer than those of our list, four in QTM and three in ComCat, only one predicted slightly better, by {{finer.scedc-qtm.3 neighbours, at least 0.25 km.gain.size}} units of log-likelihood in QTM. The background used in the test with later events had been chosen with the complete law, which could favour it. With each of the other seven Gaussian backgrounds the law that ends at 300 days loses too, by {{later.others.300 days, matched.least}} to {{later.others.300 days, matched.most}} units. We also let every Gaussian be a mixture of the one chosen and of a second one with the same centre, a third or a tenth as wide, with the weight of largest likelihood. The law that ends at 300 days then still loses {{scales.scsn-hs2011.300 days, matched.size}} ± {{scales.scsn-hs2011.300 days, matched.error}} units in HS2011, {{scales.scsn-gc2025.300 days, matched.size}} ± {{scales.scsn-gc2025.300 days, matched.error}} in GC2025, {{scales.comcat-global.300 days, matched.size}} ± {{scales.comcat-global.300 days, matched.error}} in ComCat and {{scales.geonet-nz.300 days, matched.size}} ± {{scales.geonet-nz.300 days, matched.error}} in GeoNet. In QTM the gain is within the band ({{scales.scedc-qtm.300 days, matched.gain}} ± {{scales.scedc-qtm.300 days, matched.error}}); the retrospective event score S gives a loss there too ({{scales.scedc-qtm.300 days, matched.place}} ± {{scales.scedc-qtm.300 days, matched.place_error}}).

*Whole integral.* <!-- holds: later.scsn-gc2025.300 days, whole.better = yes; later.comcat-global.300 days, whole.better = yes; later.scsn-gc2025.1000 days, whole.better = yes; later.comcat-global.1000 days, whole.better = yes; later.scsn-hs2011.300 days, whole.better = no; later.scedc-qtm.300 days, whole.better = no; later.geonet-nz.300 days, whole.better = no; later.scsn-hs2011.1000 days, whole.better = no; later.scedc-qtm.1000 days, whole.better = no; later.geonet-nz.1000 days, whole.better = no --> Fitted with the whole integral and then used without a limit, the laws of 300 and 1000 days have a higher log-likelihood than the matched ones in GC2025 and ComCat, and a lower one in the other three catalogues.

*Limit of 100 km and the later events.* <!-- holds: later.comcat-global.100 km, matched.rest > 0 --> In ComCat this limit predicts worse because of few events: the one per cent of the later events with the largest losses in rate lose {{later.comcat-global.100 km, matched.worst.size}} units, and the others gain {{later.comcat-global.100 km, matched.rest.size}}.

*A background that learns* (@tbl:learned and @tbl:learned-synthetic). In the test of the article the background is kept after the fit, whereas every later event becomes a source of triggering. Here the background goes on learning. When a later event has occurred, its background probability under the law of the test is computed, and from then on the event has a Gaussian of its own with that weight. Its width is the distance to the $k$-th nearest of the epicentres before it, or the least width, with the $k$ and the least width of the chosen background. The background rate at a time is the sum of the weighted Gaussians of all the events up to then, divided by the time since the start of the catalogue. After catalogue selection and preprocessing, each update uses only events already seen. The scaled score S uses the total from the full later period. This adds {{learned.complete.better.least}} to {{learned.complete.better.most}} units to the log-likelihood of the complete law, and more to that of the law that ends at 300 days, whose loss falls to {{learned.300 days, matched.part.least}} to {{learned.300 days, matched.part.most}} % of what it was. <!-- holds: learned.300 days, matched.rejected = 5; learned.300 days, matched.place_rejected = 4; learned.scsn-hs2011.300 days, matched.place_rejected = no --> This law is still below the band in the five catalogues, and in all but HS2011 with S. We repeated the comparison in synthetic catalogues, three of each kind for every observed one. Where the law has no end, the limit of 300 days was below the band in all {{learned.worlds.no end.300 days, matched.of}}. <!-- holds: learned.worlds.no end.300 days, matched.rejected = learned.worlds.no end.300 days, matched.of --> Where it ends at 300 days, the cases of a true limit below the band fall from {{learned.worlds.ends at 300 days.300 days, matched.kept_rejected}} to {{learned.worlds.ends at 300 days.300 days, matched.rejected}} of 15 with a wide background that is constant in time, and from {{learned.worlds.changing.300 days, matched.kept_rejected}} to {{learned.worlds.changing.300 days, matched.rejected}} of 15 with a wide one that changes. With narrow sources they stay at {{learned.worlds.narrow.300 days, matched.rejected}} of 15 if these are constant in time and at {{learned.worlds.narrow and changing.300 days, matched.rejected}} of 15 if they change. <!-- holds: learned.worlds.narrow.300 days, matched.rejected = learned.worlds.narrow.300 days, matched.kept_rejected; learned.worlds.narrow and changing.300 days, matched.rejected = learned.worlds.narrow and changing.300 days, matched.kept_rejected; learned.worlds.narrow.300 days, matched.of = 15 --> Learning thus removes most of the losses that come from an estimate of a smooth background, but not those that come from small places that stay active.

*Fitted events* (@tbl:fitted). On the events to which they were fitted, the law that ends at 300 days is worse than the complete one in four catalogues, by {{others.but.scedc-qtm.gain.least}} to {{others.but.scedc-qtm.gain.most}} units, and better in QTM, by {{model.scedc-qtm.main.300 days, matched.gain.size}}. The law that ends at 100 km is better in the four regional catalogues, by {{regional.model.main.100 km, matched.gain.size.smallest}} to {{regional.model.main.100 km, matched.gain.size.largest}}, and worse in ComCat, by {{model.comcat-global.main.100 km, matched.gain.size}}.

*Best limits* (@tbl:ends-later, @tbl:ends-place and @tbl:ends). On the fitted events the best time limit was {{best.scsn-hs2011.days.fitted}} days in HS2011, {{best.scsn-gc2025.days.fitted}} in GC2025, {{best.scedc-qtm.days.fitted}} in QTM and {{best.geonet-nz.days.fitted}} in GeoNet. These laws fitted better than the law without an end by {{best.regional.days.fitted.gain.least}} to {{best.regional.days.fitted.gain.most}} units, and their background share is {{best.regional.days.fitted.change.least}} to {{best.regional.days.fitted.change.most}} % higher than in the complete fit. <!-- holds: best.scsn-gc2025.days.later = 10,000 --> For the later events the best one was longer or equal: {{best.scsn-hs2011.days.later}}, {{best.scsn-gc2025.days.later}} (the longest that we tried), {{best.scedc-qtm.days.later}} and {{best.geonet-nz.days.later}} days in the same order. These laws gained {{best.regional.days.gain.least}} to {{best.regional.days.gain.most}} units, {{best.regional.days.times.least}} to {{best.regional.days.times.most}} times the dispersion, and their share is {{best.regional.days.change.least}} to {{best.regional.days.change.most}} % higher. At least half the gain comes from a smaller cost of matching the observed count. The event scores S are {{best.scsn-hs2011.days.later.place}} ± {{best.scsn-hs2011.days.later.place_error}}, {{best.scsn-gc2025.days.later.place}} ± {{best.scsn-gc2025.days.later.place_error}}, {{best.scedc-qtm.days.later.place}} ± {{best.scedc-qtm.days.later.place_error}} and {{best.geonet-nz.days.later.place}} ± {{best.geonet-nz.days.later.place_error}} units. In ComCat no time limit did better than none.

<!-- holds: best.scsn-hs2011.km.later = 25; region.scsn-hs2011.best = 25; region.scedc-qtm.best = 200; best.scedc-qtm.km.later = 200; region.geonet-nz.best = 150; best.geonet-nz.km.later = 150 --> In distance, the best limits on the fitted events were {{best.scsn-hs2011.km.fitted}} to {{best.geonet-nz.km.fitted}} km in the four regional catalogues. For the later events they were {{best.scsn-hs2011.km.later}} km in HS2011, the shortest that we tried, {{best.scedc-qtm.km.later}} km in QTM and {{best.geonet-nz.km.later}} km in GeoNet; with integrals over the region of each catalogue (@tbl:region) their gains shrink from {{best.scsn-hs2011.km.later.gain}}, {{best.scedc-qtm.km.later.gain}} and {{best.geonet-nz.km.later.gain}} units to {{region.scsn-hs2011.best.gain}} ± {{region.scsn-hs2011.best.error}}, {{region.scedc-qtm.best.gain}} ± {{region.scedc-qtm.best.error}} and {{region.geonet-nz.best.gain}} ± {{region.geonet-nz.best.error}}. With integrals over the sphere (@tbl:ends-later), no distance limit in GC2025 or ComCat improved the score by more than two dispersions. With regional integrals (@tbl:region), a limit of 1000 km cleared that threshold in GC2025 by a tiny margin. Such small gains have no clear physical interpretation.

*Does the comparison find a limit where there is one* (@tbl:ends-known-ends and @tbl:ends-known-endless)*?* On the fitted events it does: in the {{found.ends.days.catalogues}} synthetic catalogues with a fine background whose law ends, the right limit was the best one every time, in time and in distance, and in the {{found.endless.days.catalogues}} whose law has no end, the best limit gained less than {{found.endless.gain_below}} units, far less than in the observed regional catalogues. With a background that is too smooth it can fail: fitted with the 20th neighbour, the three made from ComCat whose law ends were fitted better without a limit than with the true one of 300 days, by {{known.other_background.comcat-global.fine.loss.least}} to {{known.other_background.comcat-global.fine.loss.most}} units; the 12 made from the regional catalogues did not.

*Synthetic catalogues of the protocol.* Chance alone can move the share more than a limit of 100 km did in the observed catalogues: the errors of three catalogues of one model differ by up to {{known.spread.complete}} points in the complete fit (@tbl:errors). Where the law ends at 300 days and 100 km, the mean absolute error of the fit that ends at the right place is {{known.fine.ends.right.300 days and 100 km, matched.miss}} % with the fine background and {{known.smooth.ends.right.300 days and 100 km, matched.miss}} % with the smooth one. With the right or the wrong background in the fit, looking too far gave a mean absolute error of {{known.all.ends.complete.least}} to {{known.all.ends.complete.most}} %, and looking too near one of {{known.all.endless.300 days, matched.least}} to {{known.all.endless.300 days, matched.most}} %; this holds only for a background that is constant in time and as smooth as those of the fits. With joint limits of 300 days and 100 km, the increase in background share over the complete fit exceeded that in each of the three synthetic catalogues drawn from the same catalogue and background under the truncated law (@tbl:compared). Three draws per model give little information about frequencies. The separate experiment in @tbl:chance used the main magnitude threshold and the smoothing chosen for each observed catalogue. We drew {{chance.draws}} catalogues from each of two laws, one without a limit and one with a 300-day limit alone.

*Choice of the background in the synthetic catalogues* (@tbl:chosen). The events used for the choice, which took no part in the fit, pointed to the right background in only {{chosen.smooth.right}} of the 60, and in none of the {{chosen.fine.all}} drawn with the fine one. The share with the version chosen was at most {{chosen.fine.apart_most}} % apart from that with the right one, {{chosen.fine.apart}} and {{chosen.smooth.apart}} % on average for the fine and the smooth background.

*Count before and after large events, by lag* (@tbl:before to @tbl:before-choices; @fig:before). We chose the initial magnitude threshold for main events, their radius and the windows after counting HS2011 and its synthetic catalogues and before counting the other four. In the first count a main event had no larger event within its own radius. A later check showed that {{before.scsn-hs2011.inside.300 to 1000 days}} % of these main events in HS2011, {{before.scsn-gc2025.inside.300 to 1000 days}} % in GC2025, {{before.geonet-nz.inside.300 to 1000 days}} % in GeoNet and {{before.comcat-global.inside.300 to 1000 days}} % in ComCat fail the stricter exclusion for events at least as large. The stricter rule removes these main events. It does not filter neighbours by ancestry. Events in the same sequence can still contribute to the count. Between 300 and 1000 days the first count had given {{loose.scsn-hs2011.300 to 1000 days.value}} ± {{loose.scsn-hs2011.300 to 1000 days.error}}, {{loose.scsn-gc2025.300 to 1000 days.value}} ± {{loose.scsn-gc2025.300 to 1000 days.error}}, {{loose.geonet-nz.300 to 1000 days.value}} ± {{loose.geonet-nz.300 to 1000 days.error}} and {{loose.comcat-global.300 to 1000 days.value}} ± {{loose.comcat-global.300 to 1000 days.error}} in the same order for main events of all sizes, against {{before.scsn-hs2011.300 to 1000 days.value}} ± {{before.scsn-hs2011.300 to 1000 days.error}}, {{before.scsn-gc2025.300 to 1000 days.value}} ± {{before.scsn-gc2025.300 to 1000 days.error}}, {{before.geonet-nz.300 to 1000 days.value}} ± {{before.geonet-nz.300 to 1000 days.error}} and {{before.comcat-global.300 to 1000 days.value}} ± {{before.comcat-global.300 to 1000 days.error}} now.

For the largest main events (@tbl:before-largest), the asymmetry is {{before.long.largest.300 to 1000 days.times.least}} to {{before.long.largest.300 to 1000 days.times.most}} times its error in the four long catalogues. This class, 3 units above the magnitude threshold, was added when the results of all the catalogues were known. <!-- holds: before.scsn-hs2011.largest.300 to 1000 days.value < before.scsn-hs2011.largest.300 to 1000 days.shuffled.most; before.scsn-gc2025.largest.300 to 1000 days.value < before.scsn-gc2025.largest.300 to 1000 days.shuffled.most; before.comcat-global.largest.300 to 1000 days.value > before.comcat-global.largest.300 to 1000 days.shuffled.most; before.geonet-nz.largest.300 to 1000 days.value > before.geonet-nz.largest.300 to 1000 days.shuffled.most --> In HS2011 and GC2025 its value lies just inside the range of 95 % of the counts with shuffled magnitudes, in ComCat and GeoNet outside. <!-- holds: before.geonet-nz.largest.300 to 1000 days.endless.reach = 0; before.scsn-hs2011.300 to 1000 days.endless.reach = 20; before.scsn-gc2025.300 to 1000 days.endless.reach = 20 --> The law without an end does not give these numbers either: around the main events of all sizes in southern California its catalogues have more asymmetry than the observed ones, every time, and around the largest ones in GeoNet they have less, every time. At lags of 1 to 300 days the regional catalogues have less asymmetry around the main events of all sizes than most of the synthetic ones, whether their law ends or not (@tbl:before), so that this class cannot tell the laws apart. <!-- holds: before.long.1000 to 3000 days.times.most < 2; before.long.largest.1000 to 3000 days.times.most < 2 --> Between 1000 and 3000 days the asymmetry is within twice its error of zero in the four catalogues, for the largest main events too. Of the {{before.scedc-qtm.largest.events}} QTM candidates in the highest magnitude class, {{before.scedc-qtm.largest.300 to 1000 days.events}} have full coverage, pass the exclusion rule and have a neighbour at a lag of 300 to 1000 days. GC2025 in the same years gives {{before.years.300 to 1000 days.value}} ± {{before.years.300 to 1000 days.error}} for main events of all sizes. For main events of all sizes in the four long catalogues, the annual block errors at 300 to 1000 days were {{before.wider.least}} to {{before.wider.most}} times the errors obtained by treating events as independent. @shearer2012 could resolve an excess in mean seismicity rates only up to about a day after events below magnitude 4.5 in California. Around main events with $4.0 \le M < 5.5$ there the asymmetry is still {{before.scsn-hs2011.smaller.30 to 100 days.value}} ± {{before.scsn-hs2011.smaller.30 to 100 days.error}} in HS2011 and {{before.scsn-gc2025.smaller.30 to 100 days.value}} ± {{before.scsn-gc2025.smaller.30 to 100 days.error}} in GC2025 between 30 and 100 days, and small only beyond 300 days.

*Overlap and time coverage (exploratory).* We rechecked the 300 to 1000 day window in @tbl:before-largest with integer times and great-circle distances (added/count_geometry.py). Of the {{before.scsn-hs2011.largest.300 to 1000 days.events}} events contributing to the mean in each of HS2011 and GC2025, {{geometry.identifiers}} have the same identifier across the two versions. The other {{re.largest.only}} of HS2011 are coded as regional, outside the reporting area of the network (@tbl:regional-events). Comparing every event in one set with every event in the other gave {{geometry.close}} matches within both 2 s and 10 km, all with shared identifiers. The counts therefore draw on many of the same sequences.

In GeoNet we split the catalogue at the start of 2012 after retaining one record per epicentre. We then repeated the selection of main events of magnitude {{before.geonet-nz.largest.magnitude}} or more, requiring 1000 days on both sides within each part. With neighbours of magnitude 3 or more, mean asymmetry was {{geometry.before.mean}} ± {{geometry.before.error}} before 2012 ({{geometry.before.events}} main events in {{geometry.before.years}} annual blocks) and {{geometry.since.mean}} ± {{geometry.since.error}} from 2012 ({{geometry.since.events}} in {{geometry.since.years}} blocks). Each event contributes its own ratio, irrespective of its number of neighbours. The split changes which events qualify, and coverage and magnitude reporting differ across the two periods. The later estimate is imprecise. This comparison cannot isolate a change in triggering or an effect of processing.

![Events after large events against events before them, by lag: asymmetry around (a) the main events of all sizes and (b) the largest ones. We average (after − before)/(after + before) over main events with at least one neighbour in the lag interval. Each has equal weight and contributes zero for equal counts and one if all neighbours follow it. Marks: observed catalogues, with twice the error. Short lines: mean of {{before.shuffles}} counts with the magnitudes shuffled among the events. Bars: range of the synthetic catalogues, plain for the {{before.draws}} whose law has no end, hatched for the {{before.scsn-hs2011.300 to 1000 days.ends.of}} whose law ends at 300 days (dashed line), with four kinds of background](before.png){#fig:before width=174}

*Count before and after large events, by distance* (@tbl:before-distance). The asymmetry of the first ten days exceeds twice its error, from the epicentre on, up to {{before.ring.scsn-hs2011.reach}} km in HS2011, {{before.ring.scsn-gc2025.reach}} km in GC2025, {{before.ring.scedc-qtm.reach}} km in QTM, {{before.ring.geonet-nz.reach}} km in GeoNet and {{before.ring.comcat-global.reach}} km in ComCat. Between 100 and 300 km it is {{before.ring.comcat-global.100 to 300 km.value}} ± {{before.ring.comcat-global.100 to 300 km.error}} in ComCat, as in the catalogues drawn from the law without an end ({{before.ring.comcat-global.100 to 300 km.endless}} on average) and unlike those whose law ends at 100 km ({{before.ring.comcat-global.100 to 300 km.near}}); in the four regional catalogues it is at most {{before.ring.scsn-gc2025.100 to 300 km.value}}. With integrals over the sphere (@tbl:ends-later), 100 km were below the band only in ComCat. In QTM, switching to regional integrals (@tbl:region) moved 100 km from above the band to below it. <!-- holds: before.ring.scsn-hs2011.3 to 10 km.value < before.ring.scsn-hs2011.3 to 10 km.endless.least; before.ring.scsn-gc2025.3 to 10 km.value < before.ring.scsn-gc2025.3 to 10 km.endless.least; before.ring.scedc-qtm.3 to 10 km.value < before.ring.scedc-qtm.3 to 10 km.endless.least; before.ring.geonet-nz.3 to 10 km.value < before.ring.geonet-nz.3 to 10 km.endless.least --> Between 3 and 10 km the regional catalogues have less asymmetry than every catalogue drawn from the complete law, for example {{before.ring.scsn-hs2011.3 to 10 km.value}} ± {{before.ring.scsn-hs2011.3 to 10 km.error}} against {{before.ring.scsn-hs2011.3 to 10 km.endless}} on average in HS2011, as if that law spread the aftershocks of large events too widely.

*Distant rings* (@tbl:before-choices). The main events for this check are at least {{before.above}} magnitude units above the threshold, compared with 3 for @tbl:before-largest. Only main events with neighbours in the ring contribute to its mean. <!-- holds: before.long.far.300 to 1000 days.times.most < 2 --> At 100 to 300 km (300 to 1000 km in ComCat), the asymmetry between 300 and 1000 days lies within twice its error of zero in the four long catalogues. The local radius reaches the ring for {{geometry.comcat-global.radii}} of the {{before.comcat-global.largest.300 to 1000 days.events}} largest main events contributing to the local count in ComCat and {{geometry.geonet-nz.radii}} of {{before.geonet-nz.largest.300 to 1000 days.events}} in GeoNet. In that class, {{geometry.comcat-global.pairs}} and {{geometry.geonet-nz.pairs}} main event–neighbour pairs, respectively, enter both zones. These are pair counts, so a neighbour may occur more than once. The overlap and differing samples limit this check. Network changes could still affect the local counts. Between 1000 and 3000 days fewer events come after the main events than before them in this ring in the regional ones ({{before.scsn-hs2011.far.1000 to 3000 days.value}} ± {{before.scsn-hs2011.far.1000 to 3000 days.error}} in HS2011, {{before.scsn-gc2025.far.1000 to 3000 days.value}} ± {{before.scsn-gc2025.far.1000 to 3000 days.error}} in GC2025 and {{before.geonet-nz.far.1000 to 3000 days.value}} ± {{before.geonet-nz.far.1000 to 3000 days.error}} in GeoNet), so that the count says little at such lags. In QTM the ring estimate is already {{before.scedc-qtm.far.300 to 1000 days.value}} ± {{before.scedc-qtm.far.300 to 1000 days.error}} between 300 and 1000 days.

*Old pairs* (@tbl:old to @tbl:growing). In the synthetic catalogues whose law has no end, some of them with long ruptures or without their past, $\alpha$ of the pairs above 300 days came out at most {{old.two.known.300.away.least.size}} below and {{old.two.known.300.away.most.size}} above the true value. In those in which $p$ grows with the magnitude as fitted to HS2011 and GC2025 it was {{old.two.growing.300.least}} to {{old.two.growing.300.most}}. These synthetic catalogues were made only from HS2011 and GC2025, five of each kind, and at the highest magnitude threshold. <!-- holds: old.comcat-global.observed.10.alpha > 1.4; old.comcat-global.observed.100.alpha < 1; old.geonet-nz.observed.1000.alpha > old.geonet-nz.observed.10.alpha --> In southern California the fall of $\alpha$ is gradual, from lags of one day on. In ComCat it begins beyond 10 days, and in GeoNet, taken whole, $\alpha$ grows again with the lag. A lag of 300 days does not stand out in any of them. Above 1000 days $\alpha$ is {{old.scsn-hs2011.observed.1000.alpha}} ± {{old.scsn-hs2011.observed.1000.error}} in HS2011, where few old pairs are left. Most old pairs belong to the many small events, and the greatest ones were not tested apart.

In the GeoNet fit at magnitude 3.5 and above, the sample north of 34° S includes {{north.before}} events before 2012 and {{north.since}} from 2012, of which {{north.since.large.share}} % in the latter period are of magnitude 4.5 or more. This contrast may reflect changes in coverage or magnitude reporting. For the sensitivity fit we excluded a wider north-eastern area (north of 36.5° S or east of the antimeridian) chosen after seeing the split by period (@tbl:old-parts). The estimate of $\alpha$ above 300 days falls from {{old.geonet-nz.observed.300.alpha}} ± {{old.geonet-nz.observed.300.error}} to {{split.geonet-nz.near.all.300.alpha}} ± {{split.geonet-nz.near.all.300.error}} for all the years, and in the years since 2012 to {{split.geonet-nz.near.second.300.alpha}} ± {{split.geonet-nz.near.second.300.error}}. The reported errors condition on the fitted background and omit uncertainty in the choice of area. These estimates concern direct productivity under the fitted law. At the main magnitude threshold the two-part simulations retained the fitted late productivity exponents $\alpha$ of {{old.scsn-hs2011.main.300.alpha}} for HS2011 and {{old.scsn-gc2025.main.300.alpha}} for GC2025. A local excess can arise through successive generations even with these negative exponents. In {{two.scsn-hs2011.largest.300 to 1000 days.of}} simulations per catalogue, the asymmetry around the largest events between 300 and 1000 days is {{two.scsn-hs2011.largest.300 to 1000 days.mean}} and {{two.scsn-gc2025.largest.300 to 1000 days.mean}} on average, against {{before.scsn-hs2011.largest.300 to 1000 days.value}} and {{before.scsn-gc2025.largest.300 to 1000 days.value}} in the observed catalogues. These simulations show that a positive asymmetry can coexist with a negative late exponent.

*Rules that are not supported* (@tbl:verdicts). (1) In ComCat the later events reject, in the words of the protocol, the limit of 100 km: its loss exceeds two dispersions. (2) Where the law ends, the error of the complete fit exceeds that of the fit with both limits by more than the three points allowed, with at least one of the two backgrounds, in every catalogue except QTM. (3) In the catalogues made from GeoNet whose law ends, 300 days raise the share almost as much with the right background ({{rule.R6c.geonet-nz.1}} %) as with one that is too smooth ({{rule.R6c.geonet-nz.2}} %). (4) With a smooth background, 300 days lower the part of right origins by {{rule.R10.comcat-global.2}} percentage points in the catalogues made from ComCat and by {{rule.R10.scedc-qtm.2.fine}} in those made from QTM, where the rule allowed three. The four supported rules that fail in QTM are the two on the small effect of 100 km, the one on the size of the change by 300 days, and the one on the loss that a fit with the whole integral hides.

*Other changes* (@tbl:others, @tbl:strict and @tbl:forms). The rise by 300 days remains if the events of the first 35 % of the time are used only as possible parents ({{span.others.first 35 % of the time only as sources.300 days, matched.size.smallest}} to {{span.others.first 35 % of the time only as sources.300 days, matched.size.largest}} %), with the events of all depths ({{others.comcat-global.events of all depths.300 days, matched.size}} % in ComCat and {{others.geonet-nz.events of all depths.300 days, matched.size}} % in GeoNet), with the repeated epicentres of QTM kept but moved by 0.5 km ({{others.scedc-qtm.events without a place of their own kept, moved by 0.5 km.300 days, matched.size}} %), and in the stricter version of QTM [@ross2019] ({{strict.300 days, matched.size}} %). If the background changes in time by one factor for the whole region, 300 days raise the share by {{span.others.background that changes in time, 4 years.300 days, matched.size.smallest}} to {{span.others.background that changes in time, 4 years.300 days, matched.size.largest}} %. If it changes from place to place, every Gaussian in space is multiplied by one in time, 2, 5 or 10 years wide; this fits the four regional catalogues better than the constant background, and ComCat worse. With $\alpha$ fixed at ln 10 and the other shapes of the law held, a limit of 100 km raises the share, by {{span.other.alpha.100 km, matched.shapes.size.smallest}} to {{span.other.alpha.100 km, matched.shapes.size.largest}} %; it lowers it only when the law is fitted again.

*Second program.* The second program, written independently in double precision, repeated the fits of two development catalogues. It gave the same background shares, and the same changes by {{apart.ssn-m45.limits}} limits in the first and by {{apart.usgs-m35.limits}} in the second, to {{apart.inside}} percentage points, or to {{apart.edge}} where $q$ reached the edge of its range; two more limits of that kind were not compared, because the second program was too slow there.

*Location of later rate losses* (@tbl:zones). In HS2011 the boxes around Coso and the Salton Sea–Brawley area contain {{zones.geo.p}} % of the events and {{zones.geo.d}} % of the loss. We also assigned each later event to the nearest of the five largest earthquakes of the fitting period, measuring distance in rupture lengths and stopping at two lengths. Around El Mayor–Cucapah in QTM the shares of events and loss were similar. Around Darfield in GeoNet and Tohoku in ComCat the share of the loss was larger.

The fitting period excludes later large earthquakes. We therefore chose the five largest earthquakes of the whole sample and assigned each later event only to a centre strictly earlier than itself, with the same distance rule. The zones of Kaikōura (2016), Kermadec (2020) and East Cape (2021) contain {{zones.kaik.events}}, {{zones.kerm.events}} and {{zones.cape.events}} % of the later events in GeoNet and account for {{zones.kaik.rate}}, {{zones.kerm.rate}} and {{zones.cape.rate}} % of the loss in the rate term. In GC2025 the Ridgecrest zone (2019) contains {{zones.ridge.events}} % of the events and accounts for {{zones.ridge.rate}} % of the loss. In HS2011 the rate term around El Mayor–Cucapah favours the 300-day law. The centres were chosen retrospectively. The table also shows the shares without the time condition. Neither assignment identifies physical parents.

*Sensitivity to geographical exclusions* (@tbl:zone-refits and @tbl:duration). We chose zones after inspecting the losses at 300 days. In the main refits we removed both sources and targets throughout the catalogue, recomputed the time split and selected the smoothing again, retaining the full spatial integral. This assesses sample sensitivity. The exclusions impose no physical boundary. Losses below are in nats, with one dispersion after the ± sign. Unless specified, we used 20 blocks of nearly equal counts.

In HS2011, excluding only the 30-km disc around Hector Mine gave a loss in G of {{zones.hs.loss}}. Excluding regional events as well gave losses of {{zones.20.loss}}, {{zones.30.loss}} and {{zones.40.loss}} at radii of 20, 30 and 40 km. G, S and F lay within the band at each radius. With 20 blocks of equal duration the totals stayed fixed, but G fell below the band at 20 and 30 km (losses {{zones.20.time}} and {{zones.30.time}}) and F at 20 km.

Removing the area south of 32.6° N as well as regional events and the 30-km disc left {{zones.triple.n}} events, {{zones.triple.later}} in the later period. All three scores again fell below the band even with nearly equal counts (G {{zones.triple.G}}, S {{zones.triple.S}}, F {{zones.triple.F}}). In ten trials we excluded regional events and random cells containing {{zones.rows.lo}} to {{zones.rows.hi}} local records before removing repeated locations. G remained {{zones.ratio.lo}} to {{zones.ratio.hi}} dispersions below zero. These dispersed exclusions removed more events than the disc and provide no significance test.

The area south of 32.6° N contains {{zones.south.n}} later HS2011 events ({{zones.south.p}} %). Excluding it alone moved S below the band (loss {{zones.north.s}}). In GC2025 the same exclusion left G below the band (loss {{zones.gc.loss}}, or {{zones.fixed.loss}} with the original smoothing). G also remained below the band in GeoNet after removing the 128.5-km disc around Darfield, which includes the Kaikōura epicentre (loss {{zones.nz.loss}}). In a separate check we removed the union of the discs of radius two rupture lengths around the five largest earthquakes in each whole sample. G remained below the band in all five refits.

*GeoNet selection and recording changes* (@tbl:geonet-sensitivity). Excluding the north-east raised the background share from {{geo.main.share}} to {{geo.core.share}} %. Adding the two excluded event types to the original sample instead reduced it to {{geo.extra.share}} %. The respective effects of matched limits of 100 km and 300 days were {{geo.core.100 km}} and {{geo.core.300 days}} % without the north-east, {{geo.extra.100 km}} and {{geo.extra.300 days}} % with the extra types and {{geo.main.100 km}} and {{geo.main.300 days}} % in the main fit. The corresponding productivity exponents $\alpha$ were {{geo.core.alpha}}, {{geo.extra.alpha}} and {{geo.main.alpha}}. Neither variant changed any of the nine positions of G, S and F relative to the band at 100 km, 300 days and 1000 days. Neither identifies missing events.

GeoNet switched from CUSP to SeisComP3 in 2012. In the main sample ($M$ ≥ 3.0), median annual counts were {{reg.nz.before}} in 1987–2011 ({{reg.nz.short}} in 1988–2011) and {{reg.nz.after}} in 2012–2025. Including 1987, the median fell from {{reg.nz.rest0}} to {{reg.nz.rest1}} outside the north-east but rose from {{reg.nz.ne0}} to {{reg.nz.ne1}} within it. These differences combine seismicity and recording changes. Training spanned both systems and all {{reg.nz.later}} later events followed the switch (split on {{reg.nz.split}} UTC).

*Magnitude types and separate periods* (@tbl:halves). Among ComCat events with $M$ ≥ 5 down to 70 km, {{types.comcat-global.mb}} % had a body-wave magnitude (mb), {{types.comcat-global.mw}} % a form of moment magnitude and {{types.comcat-global.other}} % another type. The mb fraction ranged from {{types.comcat-global.mb.least}} to {{types.comcat-global.mb.most}} % across decades. We did not homogenise magnitudes. We split GeoNet at the start of 2012 and the other catalogues at their temporal midpoints, fitting each part independently. <!-- holds: parts.lose = ten --> Across the {{parts.all}} parts a matched 300-day limit raised the share by {{parts.300 days, matched.least}} to {{parts.300 days, matched.most}} % and a 100-km limit changed it by at most {{parts.100 km, matched.largest}} %. The 300-day law predicted later events worse in every part, by more than two dispersions in {{parts.rejected}}.


# Specification of the fit, with a small example

This section, added after the results were known, gives what is needed to program the fits again. The symbols and the numbers of the equations are those of the article.

**Data.** Times are in days, from the first event of the fit to the last one. Epicentres are points on a sphere of radius $R_E$ = 6367.3 km, and $r_{ij}$ is the chord between two of them. A surface limit $\ell$ below $\pi R_E$ km is converted to a chord $2 R_E \sin(\ell / 2 R_E)$. Longer limits and equality cover the entire sphere. A pair is kept if its lag and its chord do not exceed the limits. The magnitudes $m_j$ count from the smallest one among the events of the fit.

**Constants.** The program works with ln $k_0$, $\alpha$, ln $c$, $p$, ln $D$, $\gamma$ and ln $q$, with $k_0$ in events per day, $c$ in days and $D$ in km. They may move within −12 to 9, −2 to 6, −14 to 4, 0.3 to 3, −9 to 8, −2 to 3 and −4 to 3. A complete fit starts from $k_0$ = 3, $\alpha$ = 1.5, $c$ = 0.02, $p$ = 1.2, $D$ = 0.3, $\gamma$ = 0.5 and $q$ = 0.8, with background probabilities of 0.5. The second start is $k_0$ = 0.5, $\alpha$ = 1, $c$ = 0.1, $p$ = 1, $D$ = 2, $\gamma$ = 0.2 and $q$ = 1.5, with probabilities of 0.2. A fit with a limit starts from the complete fit of the same events.

**Background.** The width $h_j$ of a Gaussian is the chord from event $j$ to its $k$-th nearest event, or the least width if that is larger. At the epicentre of event $i$ the background is the sum of Eq. 6 over the other events, divided by the length of the catalogue; the sum is never taken below $10^{-30}$ per km². $B$ is the sum of the probabilities. We take the integral over the sphere as 1. With chords it is $1 - \exp(-2 R_E^2 / h_j^2)$. Among the five full-catalogue fits at their main magnitude thresholds with the selected smoothing, the widest Gaussian (1934 km in ComCat) has a shortfall of about 4 × $10^{−10}$.

The mass difference above concerns normalization only. To simulate background events, the program draws a planar Gaussian offset and uses its length as a great-circle arc. Equation 6 evaluates the kernel at the chord. Even when the generating centres, weights and widths are supplied in the controls, this kernel only approximates the generating density. We have not measured the effect of the distinction on the scores. For triggered offspring the simulated chord is converted to an arc before displacement.

**One turn.** (1) The background follows from the latest probabilities. (2) The law is fitted with that background held. In the first turn this is done by L-BFGS-B, with at most 40 iterations, or 6 if the fit starts from another one. In the next turns it is done by at most 12 Newton steps. The second derivatives are differences of the analytic gradient, with steps of $10^{-3}$ in each constant, made symmetric; an eigenvalue is replaced by its absolute value, or by $10^{-4}$ if that is larger. They are kept from one turn to the next and computed again after a step that leaves more than 0.3 of the largest slope. A step is shortened so that no constant moves by more than 0.3, and cut at the edges of the ranges. A constant at an edge whose slope points outwards is held. Before each step we stop if the largest absolute free slope per event is below 2 × $10^{-6}$. (3) The rates are computed again, and the probabilities are $\varphi_i = \mu_i / \lambda_i$.

**End.** The fit has converged when, in one turn, no constant moved by $10^{-3}$ or more, the probabilities changed by less than $10^{-6}$ on average, and the largest absolute free slope per event at the last check was below 2 × $10^{-5}$. If all 12 steps are taken this check precedes the last step. An unconverged fit stops at the end of a turn once it has reached 1500 passes over the pairs.

**Later events.** For the test with later events the law and the background are fitted to the events of the first 70 % of the time, as a catalogue that ends there. The widths $h_j$ are computed among those events only, and the magnitudes still count from the smallest one of the whole catalogue. The fit is held fixed. The background at a later event is the sum of the Gaussians of the fitted part, weighted by its final probabilities and divided by its length. All earlier events can contribute aftershocks, including those observed during scoring. The integral of the conditional intensity in a block is $B$ times its duration divided by that of the fitted part, plus the increase in $\sum_j N_j$ between its two borders. The first block begins at the end of the fitted part and the last one ends with the catalogue. For the choice of the background, the fitted part is the first half of the time and the events between 50 and 70 % are the later ones.

**Two wider laws.** In @tbl:old a pair with a lag above the boundary $L$ has the rate of Eq. 2 with constants of its own, $k_0'$, $\alpha'$, $p'$, $D'$, $\gamma'$ and $q'$; $c$ is common. The expected number of aftershocks of event $j$ below the boundary is that of Eq. 3 with $W = L$. Above it, if $\tau_j > L$, it is $k_0' \mathrm{e}^{\alpha' m_j} c\, [H'(\tau_j / c) - H'(L / c)]\, [1 - (1 + 4 R_E^2 / s_j'^2)^{-q'}]$, where $H'$ is $H$ with the exponent $p'$ and $s_j' = D' \mathrm{e}^{\gamma' m_j}$. The second law means nothing at a lag of zero. The program therefore works with ln $A$, where $A = k_0' (1 + 3L / c)^{-p'}$, instead of ln $k_0'$; ln $A$, $\alpha'$, $p'$, ln $D'$, $\gamma'$ and ln $q'$ may move within −60 to 20, −5 to 6, 0.02 to 4, −9 to 8, −2 to 3 and −4 to 3. In @tbl:growing the exponent is $p_j = p_0 + \kappa m_j$, in the rate and in the integral, and $\kappa$ may move within −1 to 1. Both fits start from the complete fit, with two equal laws or with $\kappa$ = 0, which give the rates of Eq. 2 (largest relative difference 2 × $10^{−16}$). They go on by the turns above, except that Newton steps are used from the first turn on, that the least eigenvalue is $10^{-6}$, and that the limits for the end of the fit are 2 × $10^{-3}$ for the constants and 2 × $10^{-6}$ for the probabilities. The errors in the tables are the square roots of the diagonal of the inverse of the second derivatives with the background held; they do not contain the uncertainty of the background. A boundary longer than half of the catalogue is not used. For the test with later events the wider laws are fitted to the first 70 % of the time, like the others.

**Example.** @tbl:example gives every number of the likelihood for eight invented events and the first starting point, with Gaussians as wide as the 3rd neighbour and at least 5 km. They were computed with plain loops written from the equations. The program of the study gives the same with differences below 2 × $10^{-7}$, because the graphics card sums the background in single precision. @tbl:turns shows the turns of a whole fit, that of the SSN catalogue from magnitude 4.5 on, whose events are in the repository.

Table: Eight invented events with the constants of the first starting point and background probabilities of 0.5: width of the Gaussian, background and rate at the epicentre (per day and km²), expected number of direct aftershocks, and new background probability {#tbl:example widths=11,14,15,17,9,16,26,26,17,23}
| Event | Day | Latitude | Longitude | $M$ | $h$ (km) | Background $\mu$ | Rate $\lambda$ | $N$ | $\varphi$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 19 | −99 | 4.0 | 5.000 | 9.0638 × $10^{−6}$ | 9.0638 × $10^{−6}$ | 1.19006 | 1.00000 |
| 2 | 10 | 19.5 | −99.5 | 3.2 | 71.096 | 4.0736 × $10^{−8}$ | 4.0843 × $10^{−8}$ | 0.35835 | 0.99740 |
| 3 | 10.05 | 19.51 | −99.5 | 3.0 | 70.580 | 4.0570 × $10^{−8}$ | 2.2998 × $10^{−2}$ | 0.26547 | 1.76 × $10^{−6}$ |
| 4 | 100 | 19 | −99.02 | 3.1 | 5.000 | 8.5473 × $10^{−6}$ | 1.1078 × $10^{−5}$ | 0.30766 | 0.77157 |
| 5 | 400 | 19.01 | −99 | 3.4 | 5.000 | 9.1457 × $10^{−6}$ | 1.2987 × $10^{−5}$ | 0.47709 | 0.70423 |
| 6 | 401 | 19.015 | −99 | 3.0 | 5.000 | 8.9651 × $10^{−6}$ | 1.0809 × $10^{−2}$ | 0.26182 | 0.00083 |
| 7 | 700 | 19.8 | −98.9 | 3.6 | 72.022 | 2.8543 × $10^{−8}$ | 2.8544 × $10^{−8}$ | 0.63005 | 0.99996 |
| 8 | 1000 | 19.5 | −99.51 | 3.0 | 72.022 | 4.1017 × $10^{−8}$ | 3.8569 × $10^{−7}$ | 0.00000 | 0.10635 |
Note: Sum of the expected aftershocks 3.49049, $B$ = 4, log-likelihood −99.21721. Its derivatives: ln $k_0$ −0.07084; $\alpha$ −0.58744; ln $c$ 0.34503; $p$ −7.41329; ln $D$ 3.60389; $\gamma$ 1.27718; ln $q$ −2.34305. Background of the next turn: 8.909 × $10^{−6}$, 2.211 × $10^{−8}$, 5.365 × $10^{−8}$, 9.871 × $10^{−6}$, 1.064 × $10^{−5}$, 1.477 × $10^{−5}$, 2.103 × $10^{−8}$, 5.001 × $10^{−8}$. With limits of 300 days and 100 km the share lost ($\Lambda$) is 2.592 %, and the log-likelihood is −101.71213 with the integral matched (3.40001 aftershocks expected) and −101.80261 with the whole integral.

Table: Turns of the complete fit of the SSN catalogue from magnitude 4.5 on (1780 events in 3641.30 days, 3rd neighbour, at least 5 km; 99 passes over the pairs): constants, background share, log-likelihood less that of the last turn (−24,084.965), largest change of a constant and mean change of the probabilities {#tbl:turns widths=11.5,13,13,16.3,13,13,13,13,13,14.6,18.3,18.3}
| Turn | $k_0$ | $\alpha$ | $c$ (days) | $p$ | $D$ (km) | $\gamma$ | $q$ | Share | Log-lik. | Moved | Changed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1.4795 | 1.1982 | 0.01818 | 1.0404 | 7.0321 | 0.4514 | 0.7538 | 59.394 | −63.610 | 3.2 | 3.5 × $10^{−1}$ |
| 2 | 1.3124 | 1.2101 | 0.02405 | 1.0873 | 7.1811 | 0.4563 | 0.8411 | 62.567 | −8.879 | 2.8 × $10^{−1}$ | 4.8 × $10^{−2}$ |
| 3 | 1.2754 | 1.2102 | 0.02579 | 1.0996 | 7.2301 | 0.4569 | 0.8621 | 63.264 | −0.366 | 7.0 × $10^{−2}$ | 9.6 × $10^{−3}$ |
| 4 | 1.2676 | 1.2099 | 0.02620 | 1.1024 | 7.2392 | 0.4571 | 0.8661 | 63.420 | −0.053 | 1.6 × $10^{−2}$ | 2.3 × $10^{−3}$ |
| 5 | 1.2657 | 1.2097 | 0.02630 | 1.1031 | 7.2416 | 0.4571 | 0.8670 | 63.458 | −0.003 | 4.0 × $10^{−3}$ | 6.3 × $10^{−4}$ |
| 6 | 1.2652 | 1.2096 | 0.02633 | 1.1033 | 7.2422 | 0.4571 | 0.8672 | 63.466 | −0.003 | 1.0 × $10^{−3}$ | 1.8 × $10^{−4}$ |
| 7 | 1.2652 | 1.2096 | 0.02633 | 1.1033 | 7.2424 | 0.4571 | 0.8672 | 63.468 | −0.002 | 2.1 × $10^{−4}$ | 5.2 × $10^{−5}$ |
| 8 | 1.2652 | 1.2096 | 0.02634 | 1.1033 | 7.2425 | 0.4571 | 0.8672 | 63.467 | −0.001 | 3.2 × $10^{−5}$ | 1.4 × $10^{−5}$ |
| 9 | 1.2652 | 1.2096 | 0.02633 | 1.1033 | 7.2425 | 0.4571 | 0.8672 | 63.467 | 0.000 | 1.7 × $10^{−5}$ | 5.5 × $10^{−6}$ |
| 10 | 1.2652 | 1.2096 | 0.02633 | 1.1033 | 7.2425 | 0.4571 | 0.8672 | 63.467 | 0.000 | 2.0 × $10^{−5}$ | 3.3 × $10^{−6}$ |
| 11 | 1.2652 | 1.2096 | 0.02633 | 1.1033 | 7.2425 | 0.4571 | 0.8672 | 63.466 | 0.000 | 1.7 × $10^{−5}$ | 2.1 × $10^{−6}$ |
| 12 | 1.2652 | 1.2096 | 0.02633 | 1.1033 | 7.2425 | 0.4571 | 0.8672 | 63.466 | 0.000 | 1.1 × $10^{−5}$ | 1.3 × $10^{−6}$ |
| 13 | 1.2652 | 1.2096 | 0.02633 | 1.1033 | 7.2425 | 0.4571 | 0.8672 | 63.466 | 0.000 | 7.1 × $10^{−6}$ | 7.9 × $10^{−7}$ |

# Sensitivity to event selection in GeoNet

Table: GeoNet triggering model at $M$ ≥ 3.0, depth up to 70 km. Exploratory fits on 29 December 2026 (local date), after the main results were known. Each change is relative to the complete fit of the same selection {#tbl:geonet-sensitivity widths=51,41,41,41}
| Quantity | Main selection | Without north-east | Two types added |
|---|---:|---:|---:|
| Events of the fit | 72,463 | 65,582 | 74,073 |
| Smoothing chosen | 5 neighbours | 5 neighbours | 5 neighbours |
| Complete fit, $\alpha$, $q$, $\gamma$ | 1.11, 0.64, 0.37 | 1.31, 0.74, 0.30 | 0.94, 0.64, 0.43 |
| Complete background share (%) | 31.4 | 33.4 | 30.6 |
| Change by 100 km, matched (%) | −0.1 | −0.3 | −0.2 |
| Change by 300 days, matched (%) | +22.1 | +20.3 | +24.8 |
| Change by 1000 days, matched (%) | +11.7 | +10.7 | +12.8 |
| Change by 300 days, whole (%) | +36.5 | +32.5 | +40.6 |
| Later events | 17,368 | 14,412 | 18,156 |
| Integral per later event | 1.38 | 1.36 | 1.34 |
| 100 km, G | +38.4 ± 14.1, above | +19.5 ± 7.3, above | +47.3 ± 19.4, above |
| 100 km, S | +33.7 ± 14.2, above | +17.0 ± 6.2, above | +42.5 ± 17.7, above |
| 100 km, F | +33.7 ± 13.5, above | +17.0 ± 6.7, above | +42.5 ± 18.2, above |
| 300 days, G | −976.0 ± 204.5, below | −631.5 ± 134.4, below | −1059.5 ± 196.8, below |
| 300 days, S | −1179.0 ± 376.9, below | −787.0 ± 297.5, below | −1285.4 ± 387.6, below |
| 300 days, F | −1179.0 ± 281.1, below | −787.0 ± 198.8, below | −1285.4 ± 286.9, below |
| 1000 days, G | −214.6 ± 67.4, below | −125.4 ± 41.7, below | −267.8 ± 67.2, below |
| 1000 days, S | −408.9 ± 174.8, below | −295.2 ± 140.9, below | −481.1 ± 195.5, below |
| 1000 days, F | −408.9 ± 122.9, below | −295.2 ± 91.3, below | −481.1 ± 137.6, below |
Note: The main selection keeps records classified as earthquakes or left untyped. The second column of results removes the north-east of @tbl:old-parts (north of 36.5° S or east of 180°). The third adds 1137 records coded “outside of network interest” and 473 coded “other” to the main selection. These counts retain the largest event at each epicentre. All three selections span the same period. We selected the smoothing anew for each as in @tbl:choices.
Note: The integral is that of the complete law over the last 30 % of the time divided by the event count in that interval. The last nine rows give the matched limits, with each score ± its dispersion over 20 blocks and its position relative to the band of two dispersions. All nine positions were unchanged in both variants. The nearest-neighbour analysis and simulations were not repeated.

# Geographical concentration of losses

Table: Location of the later events and of the loss in the rate term at 300 days. Main samples and smoothing, limits matched. Zones chosen after inspection on 30 December 2026 {#tbl:zones widths=25,52,20,23,23,23}
| Catalogue | Zone | Events | Share (%) | Rate (%) | Worst |
|---|---:|---:|---:|---:|---:|
| HS2011 | Hector Mine, 30 km | 142 | 1.5 | 40.6 | 40/96 |
| HS2011 | South | 4110 | 42.9 | −11.8 | 10/96 |
| HS2011 | Coso and Salton | 465 | 4.9 | 8.7 | 3/96 |
| GC2025 | South | 1224 | 13.9 | 41.8 | 36/89 |
| GC2025 | Coso and Salton | 1747 | 19.8 | 9.0 | 3/89 |
| GeoNet | Darfield, 128.5 km | 998 | 5.7 | 17.6 | 57/174 |
| HS2011 | Fit, Hector Mine | 155 | 1.6 | 40.2 | 37/96 |
| GC2025 | Fit, El Mayor | 1341 | 15.2 | 48.4 | 40/89 |
| QTM | Fit, El Mayor | 2955 | 31.9 | 30.8 | 17/93 |
| ComCat | Fit, Tohoku | 1357 | 6.9 | 11.8 | 28/198 |
| GeoNet | Fit, Darfield | 998 | 5.7 | 17.6 | 57/174 |
| GeoNet | Fit, 5 February 1995 | 4591 | 26.4 | 19.1 | 19/174 |
| GeoNet | Prior, Kaikōura 2016 | 4492 | 25.9 | 26.6 | 32/174 |
| GeoNet | Prior, Kermadec 2020 | 781 | 4.5 | 18.8 | 49/174 |
| GeoNet | Prior, East Cape 2021 | 2831 | 16.3 | 13.0 | 19/174 |
| GeoNet | Prior, Darfield 2010 | 301 | 1.7 | 11.1 | 43/174 |
| GeoNet | Prior, Dusky Sound 2009 | 1941 | 11.2 | 5.9 | 2/174 |
| GC2025 | Prior, Landers 1992 | 1517 | 17.2 | 9.3 | 9/89 |
| GC2025 | Prior, Ridgecrest 2019 | 3150 | 35.8 | 23.3 | 23/89 |
| GC2025 | Prior, El Mayor 2010 | 2253 | 25.6 | 55.4 | 44/89 |
| HS2011 | Prior, El Mayor 2010 | 3754 | 39.2 | −23.2 | 5/96 |
| GeoNet | Prior, unassigned | 7022 | 40.4 | 24.6 | 29/174 |
| GeoNet | All, Kaikōura 2016 | 4953 | 28.5 | 30.8 | 39/174 |
| GeoNet | All, Kermadec 2020 | 969 | 5.6 | 18.9 | 49/174 |
| GeoNet | All, East Cape 2021 | 4539 | 26.1 | 19.3 | 19/174 |
| GeoNet | All, Darfield 2010 | 148 | 0.9 | 9.2 | 37/174 |
| GeoNet | All, Dusky Sound 2009 | 1941 | 11.2 | 5.9 | 2/174 |
| GC2025 | All, Landers 1992 | 1510 | 17.2 | 9.0 | 8/89 |
| GC2025 | All, Ridgecrest 2019 | 3814 | 43.3 | 27.5 | 27/89 |
| GC2025 | All, El Mayor 2010 | 2253 | 25.6 | 55.4 | 44/89 |
| HS2011 | All, El Mayor 2010 | 5320 | 55.5 | −8.0 | 14/96 |
| GeoNet | All, unassigned | 4818 | 27.7 | 16.0 | 28/174 |
Note: The rate term sums the log rate under the 300-day law minus the log rate under the complete law at later events. Rate divides the signed sum in the zone by the catalogue sum. A negative share favours the 300-day law locally. Share refers to events. Worst counts events in the zone among the one per cent with the lowest differences, rounding the group size up.
Note: The first six selections can overlap. Closed discs are centred at 34.59° N, 116.27° W and 43.52731° S, 172.16794° E. South means strictly south of 32.6° N. The Coso and Salton Sea–Brawley boxes span 35.90 to 36.20° N, 118.00 to 117.60° W and 32.85 to 33.35° N, 115.80 to 115.35° W. They include the south and west edges.
Note: The Darfield disc contains the epicentre of the 2016 Kaikōura earthquake, 115.8 km from its centre. Of the 998 later events in this disc, 796 occurred strictly after that earthquake.
Note: Fit shows selected centres among the five largest earthquakes of the fitting period. Prior and All use the same five largest earthquakes of the whole sample. For Prior, first exclude centres that did not occur strictly before the event. For each list assign each later event at most once to the nearest eligible centre in units of rupture length, up to two lengths. Length in km is 10 raised to 0.59 times magnitude minus 2.44. Break ties by larger magnitude, then catalogue order. El Mayor denotes El Mayor–Cucapah. All can include the centre itself and earlier events. These are retrospective locations, not parent assignments. Online Resource 6 gives full lists and unassigned counts in research/triggering_limits/results/added/zone_sensitivity.json.

Table: Matched 300-day limit after geographical exclusions at the main magnitude thresholds. Exploratory refits on 30 December 2026 {#tbl:zone-refits widths=30,14,13,10,17,17,17,17,17,17}
| Selection | Total | Later | k/h | G (n) | S (n) | F (n) | G (t) | S (t) | F (t) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| HS, all | 39,730 | 9578 | 5/2 | −341±87* | −368±187 | −368±105* | −341±57* | −368±190 | −368±79* |
| HS, local | 35,069 | 8377 | 5/2 | −223±82* | −249±190 | −249±102* | −223±51* | −249±196 | −249±77* |
| HS, 30 km | 37,169 | 9436 | 5/2 | −220±77* | −231±156 | −231±87* | −220±56* | −231±163 | −231±71* |
| Local, 20 km | 33,876 | 8313 | 5/2 | −131±72 | −146±164 | −146±85 | −131±48* | −146±175 | −146±67* |
| Local, 30 km | 32,508 | 8235 | 5/2 | −102±62 | −111±145 | −111±72 | −102±48* | −111±164 | −111±65 |
| Local, 40 km | 31,301 | 8203 | 5/2 | −99±63 | −105±142 | −105±72 | −99±50 | −105±161 | −105±65 |
| HS, north | 31,016 | 5468 | 5/1 | −360±62* | −405±82* | −405±67* | −360±54* | −405±52* | −405±41* |
| HS, north, fixed | 31,016 | 5468 | 5/2 | −409±64* | −456±89* | −456±72* | −409±52* | −456±54* | −456±39* |
| Local, north | 26,453 | 4296 | 5/1 | −244±62* | −291±86* | −291±68* | −244±52* | −291±58* | −291±38* |
| Local, north, fixed | 26,453 | 4296 | 5/2 | −288±65* | −337±94* | −337±73* | −288±51* | −337±62* | −337±37* |
| HS, N, 30 km | 28,455 | 5326 | 5/1 | −231±54* | −250±56* | −250±51* | −231±52* | −250±40* | −250±42* |
| HS, N, 30 km, fixed | 28,455 | 5326 | 5/2 | −287±55* | −307±61* | −307±54* | −287±52* | −307±40* | −307±42* |
| Local, N, 20 km | 25,260 | 4232 | 5/1 | −134±55* | −164±58* | −164±51* | −134±54* | −164±39* | −164±38* |
| Local, N, 20 km, fixed | 25,260 | 4232 | 5/2 | −195±60* | −226±70* | −226±60* | −195±55* | −226±45* | −226±39* |
| Local, N, 30 km | 23,892 | 4154 | 5/1 | −115±47* | −134±44* | −134±41* | −115±48* | −134±31* | −134±34* |
| Local, N, 30 km, fixed | 23,892 | 4154 | 5/2 | −166±51* | −186±52* | −186±48* | −166±49* | −186±34* | −186±35* |
| Local, N, 40 km | 22,685 | 4122 | 5/1 | −118±44* | −132±43* | −132±40* | −118±43* | −132±30* | −132±32* |
| Local, N, 40 km, fixed | 22,685 | 4122 | 5/2 | −164±48* | −178±50* | −178±45* | −164±44* | −178±32* | −178±32* |
| GC, north | 34,354 | 7580 | 5/1 | −512±98* | −543±200* | −543±114* | −512±94* | −543±156* | −543±85* |
| GC, north, fixed | 34,354 | 7580 | 5/2 | −589±102* | −622±204* | −622±118* | −589±95* | −622±158* | −622±84* |
| NZ, Darfield | 64,920 | 16,370 | 5/5 | −821±190* | −955±326* | −955±248* | −821±113* | −955±260* | −955±162* |
| NZ, rounded | 64,927 | 16,370 | 5/5 | −821±190* | −955±326* | −955±248* | −821±113* | −955±260* | −955±162* |
| HS, five | 13,105 | 2440 | 5/2 | −132±31* | −154±33* | −154±30* | −132±34* | −154±30* | −154±32* |
| GC, five | 4982 | 717 | 5/2 | −79±17* | −82±17* | −82±17* | −79±17* | −82±15* | −82±15* |
| QTM, five | 24,608 | 6204 | 5/1 | −485±57* | −541±60* | −541±57* | −485±53* | −541±55* | −541±54* |
| QTM, five, fixed | 24,608 | 6204 | 5/0.25 | −346±52* | −389±54* | −389±52* | −346±47* | −389±48* | −389±47* |
| ComCat, five | 49,092 | 16,355 | 3/5 | −608±58* | −576±64* | −576±56* | −608±63* | −576±66* | −576±60* |
| NZ, five | 26,450 | 4818 | 5/5 | −288±41* | −302±47* | −302±43* | −288±40* | −302±43* | −302±41* |
| Local, draw 1 | 26,774 | 6182 | 5/1 | −217±70* | −237±141 | −237±85* | −217±47* | −237±135 | −237±63* |
| Local, draw 2 | 26,850 | 6819 | 5/1 | −136±62* | −152±144 | −152±75* | −136±47* | −152±156 | −152±65* |
| Local, draw 3 | 26,864 | 6454 | 5/2 | −195±65* | −208±138 | −208±77* | −195±44* | −208±139 | −208±58* |
| Local, draw 4 | 26,877 | 6752 | 5/2 | −182±61* | −199±155 | −199±77* | −182±44* | −199±160 | −199±62* |
| Local, draw 5 | 26,794 | 6711 | 5/1 | −204±85* | −218±163 | −218±98* | −204±52* | −218±157 | −218±70* |
| Local, draw 6 | 26,876 | 6213 | 5/1 | −228±67* | −248±134 | −248±80* | −228±41* | −248±125 | −248±50* |
| Local, draw 7 | 26,847 | 6253 | 5/1 | −194±68* | −213±142 | −213±82* | −194±52* | −213±149 | −213±70* |
| Local, draw 8 | 26,694 | 6219 | 5/2 | −240±75* | −263±149 | −263±91* | −240±58* | −263±151 | −263±76* |
| Local, draw 9 | 26,805 | 6529 | 5/1 | −231±77* | −248±161 | −248±93* | −231±55* | −248±161 | −248±74* |
| Local, draw 10 | 26,862 | 6046 | 5/1 | −226±74* | −253±150 | −253±91* | −226±52* | −253±149 | −253±70* |
Note: HS, GC and NZ denote HS2011, GC2025 and GeoNet. Local excludes regional events in HS2011. Radii exclude a disc around Hector Mine. North or N excludes events south of 32.6° N. In GeoNet exclude a disc of 128.5 km around Darfield, also with centre rounded to 43.53° S, 172.17° E. Five excludes the union of discs of two rupture lengths around the five largest events of the whole main sample. See @tbl:zones for definitions.
Note: Remove sources and targets in both periods before reducing repeated locations. Recompute the span and its 70 % split. Integrate over the whole sphere. These are sample checks, without a spatial mask in the law. Choose smoothing again on the first 70 % of time except in the original and fixed rows, which keep the original choice. k/h gives the number of neighbours and minimum width in km. Fixed alternatives for the random draws are in Online Resource 6.
Note: Draws exclude regional events and randomly selected occupied cells of 0.05° in HS2011. Round coordinates to the nearest cell centre, ties to even. Sample cells without replacement to remove at least as many local rows as in the box from 33.90 to 34.90° N, 116.95 to 116.00° W, allowing up to 5 % extra. These dispersed removals do not match the disc in shape, event count or activity. They give no significance test.
Note: Total and Later count retained events. G, S and F give gain ± dispersion for 20 blocks with nearly equal counts (n) or equal durations (t). An asterisk means below the band before rounding. All other scores are within it. The partition changes the dispersion but leaves the fitted laws and totals unchanged. Both laws are refitted for each selection. Zones and controls were chosen after inspecting results.
Note: In Online Resource 6 the CPU check uses archived log ratios and background shares to recompute integrals and scores. The deep check also reconstructs rates and background probabilities at fixed fitted parameters. Neither repeats optimisation. For earlier exclusions with only block sums on file, we reconstructed the event log ratios at the stored parameters and checked the resulting scores against those originally saved. Both partitions use the same event vector. Across 28 such comparisons the largest absolute changes were 0.028 for a block sum of log ratios, 0.113 for a total and 0.015 for a dispersion. No position changed with the original partition.

Table: Time spans of 20 blocks in days and scores with blocks of equal duration for the matched 300-day limit. Main samples and smoothing, added on 30 December 2026 {#tbl:duration widths=24,17,17,18,31,31,31}
| Catalogue | Min | Max | Equal | G | S | F |
|---|---:|---:|---:|---:|---:|---:|
| HS2011 | 0.77 | 347.34 | 167.04 | −341 ± 57* | −368 ± 190 | −368 ± 79* |
| GC2025 | 0.20 | 486.29 | 246.48 | −876 ± 104* | −986 ± 208* | −986 ± 87* |
| QTM | 25.96 | 75.91 | 54.79 | −221 ± 52* | −372 ± 47* | −372 ± 50* |
| ComCat | 160.51 | 315.86 | 252.02 | −882 ± 56* | −850 ± 60* | −850 ± 54* |
| GeoNet | 1.73 | 365.70 | 213.66 | −976 ± 114* | −1179 ± 306* | −1179 ± 177* |
Note: Min and Max give the shortest and longest spans with nearly equal numbers of later events. Equal gives the common span for equal durations. Entries give gain ± dispersion with equal durations. An asterisk marks a gain below the band. Other gains are within it. Changing the partition leaves the totals unchanged apart from rounding. It need not preserve the dispersion.
