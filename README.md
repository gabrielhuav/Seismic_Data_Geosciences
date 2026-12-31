# Seismic Data Geosciences

**How far away and how far back in time must we look for the parent of an earthquake?**
*An exact index and a procedure to measure what limits in distance and time change*

José Manuel Villa Vargas, Eric Abraham Hurtado Avilés and Gabriel Hurtado Avilés (corresponding author)

[Manuscript and supplementary materials](paper/esi/README.md) · [Research archive on Zenodo](https://doi.org/10.5281/zenodo.25699670) · [Web observatory](https://gabrielhuav.github.io/Seismic_Data_Geosciences/) · [Retomar el proyecto en otra PC](README_FOR_IAS.md)

**Status on 31 December 2026.** This repository contains the sources for revision 16b, including the 200 simulations and the subsequent sensitivity analyses. The authors approved an earlier version on 27 December. This revision awaits their confirmation before submission to *Earth Science Informatics* as a Methodology article. [Zenodo v1](https://doi.org/10.5281/zenodo.25699670) covers the earlier research materials. The manuscript has no journal DOI.

## What changes when we limit the search?

An earthquake catalogue can contain millions of events. A program that looks for an earlier event to call the *parent* can save time by ignoring distant or older candidates. We tested what that choice changes in five catalogues. A parent is a statistical assignment. The link alone cannot establish physical causation or predict an earthquake.

| Question | Result | Evidence |
|---|---|---|
| Can we find the nearest neighbour without a cutoff? | Under the stated rounding assumptions, the index returns the same parent as exhaustive search. One CPU thread processed 1.8 million events in 4.87 s in the reported benchmark. | [Proof](paper/esi/online_resource_1.md) · [Code and tests](research/exact_parent_search/README.md) · [Results](paper/esi/online_resource_4.md) |
| How do limits affect the estimated share of background events in the ETAS model? | At the main magnitude thresholds and with the best of eight smoothed backgrounds, a 100 km limit changed the share by at most 1.2% relative to the complete fit. A 300-day limit raised it by 8.2% to 31.1%. | [Method and checks](research/triggering_limits/README.md) · [Complete results](paper/esi/online_resource_5.md) |

The 300-day model scored worse on later events in all five catalogues. Simulations with known parents showed that persistent local activity could produce a similar loss even when triggering ended at 300 days. Test a proposed limit against both a complete calculation and simulations before interpreting it.

## Explore Figure 3

Select a map to open the same catalogue and filters used for the figure. The two links also work in the Word and PDF versions of the article.

| [Worldwide · ComCat, 1980–2025](<https://gabrielhuav.github.io/Seismic_Data_Geosciences/index.html?workspace=large&lang=en&theme=blue&mode=light>) | [Ridgecrest · GC2025, 4 July–31 December 2019, M ≥ 1.5](<https://gabrielhuav.github.io/Seismic_Data_Geosciences/index.html?workspace=large&catalogue=scsn-gc2025&from=2019-07-04&to=2019-12-31&mmin=1.5&unknown=0&area=35.3,-118.1,36.3,-117.1&lang=en&theme=blue&mode=light>) |
|---|---|
| [![Worldwide distribution of ComCat earthquakes](paper/esi/figures/captures/observatory_world.png)](<https://gabrielhuav.github.io/Seismic_Data_Geosciences/index.html?workspace=large&lang=en&theme=blue&mode=light>) | [![Ridgecrest sequence in southern California](paper/esi/figures/captures/observatory_ridgecrest.png)](<https://gabrielhuav.github.io/Seismic_Data_Geosciences/index.html?workspace=large&catalogue=scsn-gc2025&from=2019-07-04&to=2019-12-31&mmin=1.5&unknown=0&area=35.3,-118.1,36.3,-117.1&lang=en&theme=blue&mode=light>) |

The observatory filters rounded GeoNet magnitudes and depths. Both analyses use the original catalogue values, so records near a filter boundary can differ. The [17 reference cases](tests/expected_parents.json) for the parents and families example in Supplement 4 can be [checked locally](tests/expected_parents.py) independently of the live site.

## Reproduce the study

- **Read the archived results.** Open the [one-page guide](https://zenodo.org/records/25699670/files/00_Archive_guide.pdf?download=1) or [download the v1 ZIP](https://zenodo.org/records/25699670/files/earthquake_parent_search_25699670.zip?download=1) (19.7 MB). Extract it locally to browse all 2,510 files. The root README lists the external inputs and the checksums needed to restore them.
- **Check the calculations.** Start with the [catalogue inputs](research-data/README.md), [software versions](research/requirements-article.txt) and [reproduction instructions](research/exact_parent_search/REPEAT.md). Keep both frozen protocols intact. The [ETAS guide](research/triggering_limits/README.md) distinguishes observed catalogues from simulated controls and explains the GPU requirements.
- **Build the article.** The [editable sources and build instructions](paper/esi/README.md) use the recorded results. In Word and PDF, [follow a citation](paper/esi/README.md#follow-a-citation) to its bibliography entry and then to the public source. The generated files stay in the local build directory.

The archive ZIP has SHA-256 `b71b5d3d9c689ac9380ff2974bca52179e66e1912677b5f68025e4965f0ff5ab`. The study software uses the [MIT licence](LICENSE). The archive identifies the authors’ original protocols, figures and results under CC BY 4.0. Catalogue providers retain their own terms.

## Earlier observatory work

The observatory lets readers filter and map catalogues, inspect records and compare earthquake sequences. The [earlier manuscript](paper/manuscript/README.md) and its [R4 Word](paper/manuscript/out/Seismic_CG_manuscript_R4.docx) and [PDF](paper/manuscript/out/Seismic_CG_manuscript_R4.pdf) are historical material. The [earlier archive, DOI 10.5281/zenodo.24361244](https://doi.org/10.5281/zenodo.24361244), covers that study's data and scripts. The original [Word](outputs/paper/Seismic_CG_manuscript.docx) and [PDF](outputs/paper/Seismic_CG_manuscript.pdf) are preserved.

The Pages workflow is manual. Pushing a commit leaves the deployed site unchanged. Deployment, archival deposits and editorial submissions require separate decisions.

## Explorer and reproducibility

The [sequence-science reproduction package](research/sequences/README.md) contains
readable numerical sources, component licences, hash-locked dependencies, frozen
inputs and expected arrays. Its [source index](research/sequences/SOURCE_INDEX.md)
and [table producer map](research/sequences/TABLE_SOURCE_MAP.json) make the
implementation inspectable without unpacking the data archives. The isolated
replay recalculates six scientific stages; historical performance observations,
browser transport results and GEM evidence are separately labelled. It does not
claim to rerun every historical benchmark by default. See the
[recorded verification scope](research/sequences/QA_SUMMARY.json) and
[reproduction guide](docs/REPRODUCIBILITY.md#sequence-science-package-202611171).
Labels such as "local review candidate" in the sealed audit metadata describe
its prepublication verification; they do not establish public availability or
human author approval. Access to the package is established by the actual public
repository commit. This package is outside the Pages artifact.

The [browser-local explorer](system/README.md) provides a geographic map, English
by default with Spanish and French in the menu of its header,
text search, catalogue and provider selectors, filters, source records, CSV export,
shareable views and downloadable local-query specifications with input hashes
and result IDs. Unversioned entry opens the four catalogues of North America on Home; the
USGS North America catalogue covers 2020–2025. Versioned links retain their selection;
the original Mexico snapshot, a separately licensed NRCan historical Canadian
catalogue and the direct SSN 1900–2026 download remain individually selectable.
The four can also be explored together with their source records and overlap
flags retained. Country/territory filtering uses generalized land polygons,
independently of the data distributor; outside/boundary categories stay explicit.
The separate retained-revision pilot remains available in its own view. The local
revision has fifteen workspaces: Home, Catalogue, Large catalogues, Sources,
Analysis, Revisions, Evidence/methods, SQL, country comparison, Simple view,
historical Top 10, historical proximity, Sequences, Article figures and Help.
The four sequence views share this application; their fixed pilot cohort is
distinct from the editable historical catalogue selection. Country clicks require
confirmation; 743 generalized Natural Earth first-order units support
state/province selection within the existing 47 country/territory land classes.
Administrative queries use v5 links with geometry/index evidence; earlier links
remain supported. Neither country nor subdivision labels assign offshore records
to their nearest region.

Five larger public catalogues, with 488,813 to 1,811,362 events each, are in the same
menus: ComCat worldwide, two relocated catalogues of southern California, the QTM
catalogue and GeoNet for New Zealand. Each one is downloaded when it is chosen, alone or in
the joint view of all nine catalogues, which has 4,613,668 records. The map, the filters,
the statistics, the exports and the SQL explorer work with any of these selections; the
Top 10, the historical proximity and Simple view, with each of the nine; the comparison
of countries, with two of them. Everything is computed in the browser. The workspace **Large catalogues**
studies one of them at a time, with drawn areas and known sequences. See
[what the page contains and its terms](docs/CATALOGS.md#large-catalogues).

Home provides a functional counterpart of the architecture: nine preserved
inputs, the shared interactive map and real exports of the active selection.
An optional heatmap retains equal weights for visible source rows; 8-pixel cells,
a 32-pixel Gaussian radius and 12-pixel sigma use log1p colours relative to the
viewport maximum. It is neither physical density nor earthquake hazard. Point
symbols remain available. Mexican subdivision context preserves the offshore
selection. Source profiles expose each package's analytical purpose and adapter.
Guided SQL, practical retained-version examples and common-bin country comparison
make descriptive results inspectable before export. This refinement is local.

The Sources view presents the stored catalogue inventory, coverage, field/unit
semantics, packages and hashes. Analysis uses the active filtered selection to
show magnitude summaries by catalogue and exact reported type, documented-km
depth summaries, annual source-row counts and qualified descriptive Pearson
associations. It exports filtered records CSV, query JSON, summary CSV, analysis
and evidence JSON, and a printable HTML report. The visual-feedback revision
includes a selectable ZIP with a payload-hash manifest, an inline report preview,
native retained-version diagnostics and a separately scoped full-download SSN
coverage module. These results support further
analysis and research; no earthquake probability model is implemented.

Static gzip companions preserve original JSON bytes and hashes. Transfer progress,
bounded network/server retries and verified uncompressed fallback support loading;
integrity failures stop the load. An optional read-only SQL workspace uses
locally bundled sql.js 1.13.0 (SQLite/WebAssembly) in a Web Worker. It constructs
temporary in-memory tables from the current verified selection; no SQL server,
legacy SQL import, Docker or persistent database is required. Up to 300,000 rows are
prepared by themselves; more, up to 2,000,000 (500,000 on a phone), when asked. Returned rows are
capped at 5,000 with explicit truncation; CSV contains values and JSON additionally
retains the statement and input evidence.

Country comparison applies common UTC years, reported-magnitude threshold and
exact type to one catalogue: USGS North America 2020–2025, with which it opens, or
world ComCat 1980–2025. The default 2020–2025, M ≥ 4.5,
`mww` comparison contains 15 Canadian and 53 Mexican land-class records. Counts,
summaries and annual bins retain selected IDs and hashes; they are not national
hazard or completeness-adjusted occurrence rates. Optional PB2002 plates provide
static geological context, not event mechanisms or active-fault monitoring.

The default Natural Earth background is local. OpenStreetMap, humanitarian OSM,
USGS Topo and NASA Blue Marble's static August 2004 composite are optional
remote backgrounds, loaded after selection; background changes preserve
the active catalogue. The app serves packaged data without a database server, API key
or paid map account. See [catalogues, attribution and coverage](docs/CATALOGS.md).

The original catalogue checks also restore the 58 CSV files from their pinned upstream Git revision, checking byte counts, SHA-256 and Git blob IDs. This downloads preserved input bytes, not a live catalogue, and keeps them in ignored `data/raw/`.

Core auditing and validation require Python 3.10+ and its standard library.
The browser suites and browser-equivalence oracle also require Node.js:

```text
python scripts/prepare_public_evidence.py restore
python scripts/restore_catalog_sources.py --download
python scripts/audit_revisions.py
python -m scripts.validate_evidence
python -m unittest discover -s tests
python scripts/build_catalogs.py --verify-only
python scripts/build_tectonic_assets.py --verify-only
python scripts/build_transport_assets.py --verify-only
python scripts/build_large_catalogues.py --verify-only
node tests/test_analytics.cjs
node tests/test_research_charts.cjs
node tests/test_catalog_frontend.cjs
node tests/test_system_labels.cjs
node tests/test_asset_loader.cjs
node tests/test_sql_explorer.cjs
node tests/test_sql_tables.cjs
node tests/test_country_comparison.cjs
node tests/test_history_explorer.cjs
node tests/test_large_catalogues.cjs
node --expose-internals tests/test_languages.cjs
python -m http.server 8787 --bind 127.0.0.1 --directory system/dist
```

Open http://127.0.0.1:8787/ for the local explorer. The packaged application is
ready to serve; rebuilding all four catalogues and the local cartography is described in the
[reproduction guide](docs/REPRODUCIBILITY.md). Original pilot responses, the
acquisition manifest and their checksums are in the
[bounded evidence package](research-data/README.md). Figures and editable Word
generation use the separately listed authoring dependencies.

New project software and documentation use the [MIT licence](LICENSE).
[Source-specific rights and credits](docs/LICENSING.md) remain applicable to
observations, third-party software, cartography and the journal template.
Bundled sql.js retains MIT/SQLite notices; Natural Earth is public domain.
The pinned PB2002 GeoJSON conversion retains ODC-BY 1.0 attribution to Peter
Bird's model and Hugo Ahlenius/Nordpil and contributors' conversion. Preserved
inputs, local dependencies and standard exports support migration to another
static host; future browser compatibility and continued hosting are not guaranteed.
See the [deliberate deployment workflow](docs/DEPLOYMENT.md) for GitHub Pages.

Project continuity is documented in AGENTS.md and the three selected Markdown files
under contexto/. The manuscript files are available in the repository; the website
serves only `system/dist`. Context, manuscripts, private authoring inputs and historical
SSN-derived observations are excluded from the website. Historical repositories
remain independent and unchanged.
