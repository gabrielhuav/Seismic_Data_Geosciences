# Seismic Data Observatory

Buildless, browser-local explorer with nine catalogues from five providers: four of
North America, which load at the start, and five [large ones](#large-catalogues), which are
downloaded when they are chosen. The first four are USGS North America (2020–2025), the
frozen USGS Mexico paper snapshot, NRCan Canada and surroundings (1985–2019), and the
native SSN download (1900–6 November 2026, partial year; M≥3.5). Text
search, provider/catalogue selectors and scientific filters operate on the
selected catalogue or an explicit combined view. The verified public baseline
recorded for the manuscript is `729c86ae535b93f649a07c74f3bb736bdfe78bac`
(14 November 2026).
That baseline includes compressed transport, guided browser queries,
administrative selection, tectonic context, count heatmaps, a functional Home
workspace and descriptive country comparison, together with Simple view,
Historical Top 10, Historical proximity and Help/about.
Records retain their source and are not counted as
independent physical earthquakes. Retained origin-product revisions remain a
separate 36-event pilot. This is a research audit interface, not a forecasting
or operational alert service.

## Large catalogues

The five are ComCat worldwide (M ≥ 4, 1980–2025), two relocated catalogues of southern
California, the QTM catalogue and GeoNet for New Zealand, with 488,813 to 1,811,362 events.
They stay in columns of numbers, not in objects: `dist/large-catalogues/` has

- `store.js`, which decodes, filters and counts without the page;
- `rows.js`, which gives a catalogue the shape of the other four, with a row made only when
  it is read, and `selection.js`, with its filters, statistics, exports and proofs, for one
  catalogue or several together;
- `files.js`, which downloads, checks the SHA-256, decompresses and keeps the files;
- `globe.js` and `world-map.js`, which draw millions of records on the map of the page;
- `workbench.js` and `view.js`, the workspace `dist/index.html?workspace=large`, which studies
  one of them with drawn areas and known sequences. Its address keeps the catalogue, the
  filters, the display and the position of the map.

`python scripts/build_large_catalogues.py` writes `dist/large-catalogues/data/` from the
packed copies in `research-data/catalogs/`, with the standard library. `--verify-only`
checks every file and derives the five catalogues again. See the
[data and their terms](../docs/CATALOGS.md#large-catalogues) and the
[functions of the page](../docs/UI_FEATURES.md#large-catalogues).

## Sequence comparison and scientific figures

The sequence workspace is mounted inside the same `dist/index.html` application
as the catalogue, SQL, source records and article gallery. It shares the persistent
navigation, theme, language, error handling and browser history; it is not an iframe
or a separate application. The older `dist/sequences/index.html` and
`article-figures.html` addresses are compatibility bridges into this same host. Pages deployment remains manual: a commit or push alone
does not update the hosted site.
Serve `dist/` over HTTP and open `/index.html?workspace=sequences&view=cases&case=2017&lang=en`
(or `lang=es`). Parameters `panel=full`, `local`, `timeline` and `inspector` focus the
actual component. The validated `full_lat/full_lon/full_zoom` and
`local_lat/local_lon/local_zoom` triples restore the two map cameras;
`expanded_map` and `point_size` retain their presentation settings. The atomic
`inspect_source`/`inspect_record` pair restores an original record only when its
ID belongs to the active source cohort. Panning and zooming update the URL
without recalculating families. Native SVG map and timeline exports preserve
the active records and carry the source URL and presentation metadata; map
exports use the current Leaflet projection and are vector exports, not screenshots.
Regenerate
owned-script cache keys with `python scripts/refresh_sequence_assets.py`; verify
them with `--check`. Vendor pins and scientific input bytes are preserved.
The browser verifies the scientific input manifest, then Workers calculate
magnitude-weighted spherical nearest parents and deterministic families under
Zaliapin–Ben-Zion (2013), or the Gardner–Knopoff fixed-window baseline. The
method explanation distinguishes operational groups from physical triggering
and duplicates. Source records remain separately exportable.

The principal selection is reported M>=4.5, with 4.1/3.5 exploratory views.
SSN/ComCat Mexico are contemporaneous in 2016–2025; the retained Alaska rectangle
is a single-source transfer case, not all Alaska or a second agency comparison.
Development thresholds are frozen: Mexico2016–2020; Alaska2020–2022. A numerical
EM cutoff without supported bimodality is explicitly warned, rather than called
statistical family validation. Common candidate membership preserves original
source measurements and the native-development thresholds.

Paired maps, magnitude timelines and T–R diagrams are calculated from the active
records. Case display windows intersect the original query rectangle; the
2017 strip south of14N is marked unqueried. Cropping a display does not recluster
its records. Dense views draw every record using raster rendering; sparse views
retain selectable SVG points. CSV/JSON include IDs, classifications and parameters;
the same computation JSON can be inspected before download. Changing an analytic
selection invalidates old results and disables exports until recalculation.
Canonical binary64 trigonometric preprocessing and its hash are explicit inputs,
not precalculated classifications. Cross-runtime numerical checks and independent
Python/author-code comparisons are separate evidence; the exact thresholds,
primitives, operation order and finite-input scope must remain documented.

Three native research workspaces expose manuscript Figures 2–4 as explorable
analyses. **Compared families** uses the same browser worker and retained inputs
to calculate the 2017/2022 anchor families under fixed and apparent-b magnitude
weights. Two Leaflet maps show the complete family and a local window; a timeline,
source-record inspector and JSON export retain IDs and original observations.
Radius and before/after controls crop the display without changing clustering.
**Magnitudes and T–R** recalculates frequency–magnitude curves, apparent b/GFT
summaries, T–R coordinates and candidate-pair magnitude differences from verified
inputs. Points and bins lead to source records, with complete dense plots and
paginated tables. **Search performance** draws SVG curves and tables from the
retained timing measurements and recalculates their summaries in the browser;
it does not claim to rerun the original Python/Numba benchmark in JavaScript.
The article gallery maps all thirteen current figures to twenty-six working
targets, including six separate links with the published map cameras and timelines
and an inspector link that restores the identified witness record. Historical route IDs remain
valid. Each workspace stores its permitted analytic settings in its URL and supports
ES/EN labels. Direct manuscript links restore the published selections. Data
and calibration assets are byte-size/SHA-256 checked before use; original
catalogue rows, magnitude types and frozen calibration remain unchanged.

The earlier static figure PNGs remain archived reference assets; these native
workspaces do not use them as results or derive classifications from images.
A star retains the reference ComCat anchor and the local map shows the selected
radius without relocating either source's observations. Historical `?figure=`
routes keep their original IDs and numbering.

Unversioned entry opens Home with all four catalogues and their 287,936 source
rows on the map, with English as the default and Spanish and French available.
The eight
baseline workspaces connect Home, Catalogue, Sources, Analysis, Revisions,
Evidence/methods, SQL and country comparison. Home is a working source-to-output
pipeline: four input buttons and an explicit combined choice control the live
catalogue map, while adjacent actions open results, export the selected CSV/query
JSON/ZIP, preview the printable report, or enter guided SQL and comparison.
These controls reuse the existing selection and export functions; the Home map
is the same interactive map used by Catalogue. Versioned links retain their
explicit selection. Sources provides
the stored catalogue inventory, selection/coverage, units, identifiers, package
links and SHA-256 values. Analysis derives results from the active selection:
reported magnitude summaries by catalogue and exact type, documented-km depth
summaries, annual source-row counts and conditional descriptive Pearson
associations. Unknown types and undocumented units remain explicit; no magnitude
conversion or cross-provider event reconciliation is inferred.

Four local access tools extend the eight baseline workspaces; Sequences, Article
figures and Large catalogues complete the fifteen-area application. **Simple
view** offers three large task buttons: historical map, descriptive statistics
and personal report. A short form takes one of the nine catalogues, its whole area or
one of the countries with records, and a recorded state/province; years,
minimum reported M and exact type are adjustable. A large catalogue is downloaded
when it is chosen, with its progress and a way to stop. The form reuses the ordinary
loader/filter engine, shared map, descriptive summaries and existing record CSV,
analysis/query-evidence JSON, ZIP and HTML report actions. PDF comes from the
browser print/save dialogue. The full workspace retains the applied selection.
Unknown types remain separate, and SSN's 2026 coverage is visibly partial.

**Historical Top 10** ranks at most ten available source records. It opens with the
four catalogues of North America together, and any one of the nine can be chosen, with
its magnitude types, a UTC-year interval and a region. `NA` means the union
of Mexico/Canada/USA land classes; country, recorded first-order unit and complete
catalogue footprint are distinct choices. The footprint may include offshore and
other land classes. There is no joint list of the nine, which would repeat the same
earthquake with several magnitudes; the ten largest of the nine are those of world ComCat. Sorting uses reported M descending, UTC time ascending and
source key ascending, with no expansion for ties at the tenth value. Numbered
Leaflet markers, ranking, table and CSV/JSON evidence preserve the same records.
This is a ranking within the selected archive, not the strongest earthquakes ever:
USGS North America covers only 2020–2025, NRCan 1985–2019, the frozen Mexico snapshot
has its nominal 1900–2026 window, and direct SSN ends on 6 November 2026. The five
large ones begin between 1980 and 2008. In them, the records without magnitude and those
of other types, such as quarry blasts, are left out, and the page says how many.

**Historical proximity** displays direct pairs of reported M >= 7 epicentres
within a chosen 25/50/100/200 km radius (default 100 km), from one catalogue and
literal type. Inclusive haversine distance uses spherical radius 6,371.0088 km.
The default SSN-footprint view expressly retains its unknown magnitude type. The
large catalogues are consulted one at a time, and the page says so when their records of
M >= 7 are too few to say anything.
Links do not form transitive clusters or verified repeating earthquakes. Optional
country/state context includes unassigned/offshore rows within 100 km of finite
great-circle boundary segments in generalized Natural Earth geometry. It retains
original geographic classes, never annexes land already assigned to another
country/subdivision, and is separate from ordinary land containment. Downloads
retain selected keys, every direct pair, distances, methods, criteria and hashes.
No recurrence rate, hazard, risk, earthquake probability or forecast is estimated;
zero pairs do not establish safety. Maps preserve source coordinates and unwrap
only display copies at the antimeridian. **Fit records** restores their extent.

**Help and about** supplies interface version `2026.12.24.1`, fifteen searchable
questions in each language, human authors, academic correspondence at `gabrielhurtadoaviles@gmail.com`,
repository/issue links and licence information. The repository code is MIT;
SSN/UNAM, NRCan, USGS and third-party data/component terms remain distinct.
These additions use local `quick-start.js` and `history-explorer.js`, without
Docker, an SQL backend or a new source package. They do not change any original
catalogue bytes or add observations to the separate revision pilot.

Source cards explain each package's scientific purpose, adaptation contract,
coverage and interpretation limits before its evidence details. The technical
inventory and source-specific normalization rules remain available below them.
Package selection, data distributor, geographic class and background are
different choices; a source-card title does not assign event nationality.

Five actions produce filtered-record CSV, local-query JSON, statistical-summary
CSV, analysis and evidence JSON, and a printable HTML report. The report preserves
tables, filters and input hashes; it can be opened and printed in a browser.
A selectable stored ZIP bundles outputs and a payload-hash manifest. The inline
HTML preview can be printed. The revision pilot draws native endpoint and lineage
SVGs from retained US origin products. Historical SSN coverage renders a verified
offline summary of the complete 402,082-row CSV with independent year controls.
These modules do not use map filters or imply earthquake probabilities.

Serve the buildless artifact locally. From the repository root run:

```text
python scripts/build_catalogs.py --verify-only
python scripts/build_country_index.py --verify-only
python scripts/build_diagnostic_coverage.py --verify-only
python scripts/build_tectonic_assets.py --verify-only
python scripts/build_transport_assets.py --verify-only
python scripts/build_large_catalogues.py --verify-only
node tests/test_analytics.cjs
node tests/test_catalog_frontend.cjs
node tests/test_asset_loader.cjs
node tests/test_sql_explorer.cjs
node tests/test_sql_guided.cjs
node tests/test_sql_tables.cjs
node tests/test_country_comparison.cjs
node tests/test_revision_story.cjs
node tests/test_source_workbench.cjs
node tests/test_quick_start.cjs
node tests/test_history_explorer.cjs
node tests/test_large_catalogues.cjs
node --expose-internals tests/test_languages.cjs
python -m http.server 8787 --bind 127.0.0.1 --directory system/dist
```

Open http://127.0.0.1:8787. No Python, Docker or database server is needed on the
deployed host. The app reads packaged JSON, with verified gzip transport where
supported, and performs filters and exports locally. The optional SQL workspace
uses a temporary SQLite database only in browser memory. Public build assets
exclude context, manuscript drafts and the historical SSN warehouse. The Help
panel intentionally exposes the corresponding author's academic contact.

`asset-loader.js` verifies compressed length/SHA-256 before decompression and
original length/SHA-256 before parsing. Progress reports transfer, verification,
decompression and parsing. At most two retries address network or HTTP 5xx
failures. If gzip is unsupported or the companion returns 404/415, the original
JSON is verified and used; integrity failures stop loading. Cached packages live
in session memory, not a service-worker cache or persistent offline database.

Each catalogue has its own manifest and SHA-256 values in
`dist/data/catalogs.json`. Unknown measurements remain unknown; the Canadian
source's undocumented depth unit is not interpreted as kilometres. Version-1
shared URLs retain the original Mexico snapshot. New shared views and local
query specifications identify the selected catalogue and input hashes.

Country/territory selection uses a hash-bound sidecar over the 47 local Natural
Earth land features, independently of distributor or background. Outside
(including sea/unrepresented land), boundary/ambiguous and invalid-coordinate
categories stay explicit. This generalized terrestrial overlay does not assign
nationality, territorial waters or EEZs, and never assigns offshore records to
the nearest country. Its source coordinates and original catalogue bytes remain
unchanged.

The combined view retains all 287,936 source rows from the four catalogues.
The two USGS packages share 2,163 exact ComCat IDs; the corresponding 4,326 rows
are flagged and retained. No fuzzy deduplication or cross-provider event identity
is inferred. Each composite key (`catalogue-id~packaged-key`) resolves to its
own original manifest and source links. CSV exposes per-row catalogue,
distributor, snapshot, packaged key, identifier semantics, depth unit,
`country_id` and exact-USGS overlap flags; absent fields remain unknown.
`source_event_id` is a packaged key, not a recovered official SSN/NRCan event ID.
Single-source CSV adds `country_id` and, when the subdivision layer has loaded,
`admin1_id`; the original package fields and bytes remain unchanged.
Country-filtered and combined views use v4 URLs and
`seismic-local-query/4`, including all source event/manifest hashes and the
registry/geometry/index hashes. Unfiltered single-catalogue v3 views and legacy
v1/v2 links remain supported.

Country clicks open a confirmation before applying the selection. A separate
Natural Earth 1:10 million index supplies 743 retained first-order units across
the same 47 country classes; these units are not all states. Its manifest fixes
the source version, generalization and hashes. Assignment is conditional on the
unchanged country label, without place-text or nearest-subdivision matching.
Outside, boundary/overlap, invalid and unavailable cases remain explicit.
Subdivision-filtered views use v5 URLs and `seismic-local-query/5`, binding both
country and subdivision geometry/index evidence. Generalized de facto geometry
does not establish authoritative current jurisdiction or location uncertainty.
For native SSN and the Mexico-region snapshot, the map can draw Mexico's 33
source units as context: 32 named entities plus the source minor-island unit.
Drawing these outlines alone does not apply a Mexico land filter. Offshore and
unassigned observations remain in the selection unless an explicit geographic
filter excludes them.

SQL creates `records` and `catalogs` from the current verified map selection in
an isolated Web Worker using bundled sql.js 1.13.0. It preserves source row keys,
exact magnitude types, nullable documented-kilometre depths, geographic classes
and available raw fields. With a large catalogue it also has the type of the event and
the way it was detected, where the provider gives them, and no text of the place where it
gives none. Selections of up to 300,000 rows are prepared by themselves; larger ones,
up to 2,000,000 rows (500,000 on a phone), when the reader asks for it.
One read-only SELECT/WITH statement is allowed;
query-only mode, cancellation and a worker timeout add execution controls.
Results have an explicit 5,000-row cap and 50-row display pages. CSV exports
returned values; JSON also preserves SQL, filters, hashes, selection keys and
truncation. Editing filters invalidates stale SQL results. SQL never changes
the map query or imports the historical SSN SQL warehouse.

The SQL workspace starts with questions rather than a code editor: summarize
the selection, count by UTC year, group by country/subdivision, or inspect source
rows. Each guided answer retains one exact catalogue and literal magnitude type;
the chosen group and generated SQL accompany its evidence. Summary cards display
source-row count, mean and observed range of reported magnitude, and mean depth
with its valid-kilometre count and explicit NULL count. The range marker is the
mean, not a fitted distribution or uncertainty interval. Internal annual zero
bins describe selected rows between the group's first and last represented
years, not an absence of physical events. The exact result table, advanced SQL
editor and complete schema remain expandable. Guided and advanced execution use
the same Worker, result cap, cancellation, timeout and downloads.

Country comparison reads one catalogue without changing the map query: the fixed USGS
North America 2020–2025 package, with which it opens, or world ComCat 1980–2025, with all
its countries. The two selections share UTC years, threshold and
one exact magnitude type. The default 2020–2025, M ≥ 4.5, `mww` selection gives
15 Canadian and 53 Mexican land-class rows. Two country panels expose counts,
observed ranges, medians and descriptive statistics with valid measurement
counts. A bilateral magnitude distribution uses common width-0.25 bins,
left-inclusive/right-exclusive, with raw counts rather than normalized rates.
An annual line-and-point display retains every common calendar year and explicit
zero-selected-row values. Exact tables and evidence are expandable; CSV/JSON
retain hashes and ordered IDs, and JSON records the common bin edges/counts.
Offshore/unassigned
records are excluded. Unevaluated completeness and unequal land areas prevent
interpreting these selected-row counts as relative hazard or physical rates.

The revision pilot also offers a practical retained-evidence view: inspect one
event's earliest/latest retained primary origins, compare their reported values,
switch the retained endpoint used by an exact-type threshold query, and read
discrete product-update cards. Card spacing is ordinal, not elapsed time; later
retained values are not ranked as more accurate. Native diagnostic plots remain
available alongside these scoped explanations. No past public catalogue or
preferred-origin history is reconstructed.

For a complete data rebuild follow the ordered commands in the
[reproduction guide](../docs/REPRODUCIBILITY.md). The existing
`scripts/build_system.py` packages Mexico and the separate revision pilot;
`build_canada_catalog.py` packages the preserved Canadian CSV;
`build_ssn_catalog.py` packages the preserved official SSN CSV;
`build_catalogs.py` packages North America and assembles the four-catalogue
registry. These data builders preserve the frontend and other catalogue files.
`build_large_catalogues.py` writes the files of the five large catalogues.
`build_country_index.py` rebuilds the geographic sidecar from the four fixed
packages and local map geometry. `build_admin1_index.py --download` verifies the
pinned Natural Earth subdivision input and builds its separate sidecar;
`build_tectonic_assets.py --download` preserves pinned PB2002 source geometry.
Run `build_transport_assets.py` last after intentional JSON/GeoJSON changes.
Run `node tests/test_catalog_composition.cjs`
and `python -m unittest discover -s tests -p test_country_index.py` alongside
the existing frontend and view-state tests.

The geographic map supports pan, zoom, fitting filtered records and selecting an epicenter to inspect its source record. The table provides the same record inspection through keyboard-accessible buttons. Filters apply to both the map and the table; panning only changes the visible map area, not the filtered count or CSV export.

The optional **Group exact copies** control (`copies=1` in a shared URL) uses
hash-bound, full-original-cell evidence. It retains every member and leaves
different revisions and cross-provider candidates separate. The four packages
contain 287,936 source rows and 285,768 exact-copy groups. Map, SQLite and exports
share the active counting unit; SQL exposes both selected groups and represented
source rows. Existing article links keep their original source-row view.
See [the evidence rules and reproduction commands](../docs/exact_record_groups.md).
The [SSN–USGS pilot protocol](../docs/pilot_ssn_usgs_protocol.md) describes a
separate local association experiment; it does not merge the public catalogues
or update the manuscript.

The optional count heatmap gives every selected source row whose epicentre centre
is inside the viewport weight 1. It bins screen positions on an 8-CSS-pixel grid,
smooths with a Gaussian kernel of radius 32 CSS pixels and sigma 12 CSS pixels,
then maps `log1p` values relative to that viewport's maximum. Raw grid counts
retain all visible rows before smoothing; clipped edge kernels and viewport
normalization make the colours depend on pan, zoom and screen size. Magnitude is
not a weight. This is a visual count display, not a density per square kilometre,
catalogue-completeness estimate, hazard or probability. Query/analysis JSON records
the cartographic display evidence separately from the scientific selection.

Cartography is packaged locally: Leaflet 1.9.4 (BSD-2-Clause, notice in
`dist/vendor/leaflet/LICENSE`) and Natural Earth 1:50 million country polygons
(public domain), covering the extended North American map. The default requires
no tile service or map account. Generalized boundaries provide geographic
context; they do not classify earthquake nationality. Run
`python scripts/fetch_map_assets.py` to reproduce these pinned local assets.
Exact source URLs, transformations and hashes are in `dist/data/map_assets.json`.

The optional PB2002 layer shows static plate polygons and boundaries from Peter
Bird's 2003 model (DOI 10.1029/2001GC000252), through the pinned
fraxen/tectonicplates GeoJSON conversion. ODC-BY 1.0 requires attribution;
`dist/data/tectonic-plates-LICENSE.txt` and its manifest retain model and
conversion credits. Unknown boundary types stay unknown; literal source types
are preserved. Pacific and adjacent plate labels provide geological context,
not event-to-plate assignment, mechanisms, active-fault status or a forecast.

OpenStreetMap, humanitarian OSM, USGS Topo and NASA Blue Marble (static
August 2004 composite) are optional remote backgrounds with visible
attribution. They load after selection and can fail independently of the data;
the local background remains available. USGS Topo's detailed coverage concerns
the United States. See [coverage and service terms](../docs/CATALOGS.md).
