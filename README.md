# Seismic Data Geosciences

José Manuel Villa Vargas, Eric Abraham Hurtado-Aviles and Gabriel Hurtado Avilés (corresponding author) study how software choices affect the analysis of earthquake catalogues.

**Starting on another computer?** See the [setup and handover guide for AI assistants and collaborators](README_FOR_IAS.md) in Spanish.

## Exact search and tests of distance and time limits

**How far away and how far back in time must we look for the parent of an earthquake? An exact index and a procedure to test limits in distance and time**

Manuscript in preparation for *Earth Science Informatics* (Methodology). The authors are reviewing the text and results. The study compares unrestricted calculations with distance and time limits in five catalogues. It considers both a nearest neighbour and a probabilistic triggering model. A candidate parent is a model assignment. It does not establish physical causation or forecast an earthquake.

- [Exact parent search](research/exact_parent_search/README.md) contains the Python and JavaScript implementations, tests, protocol and recorded results. The [current proof](paper/esi/online_resource_1.md) clarifies the assumptions and analysis of rounding in the frozen text.
- [Triggering limits](research/triggering_limits/README.md) compares complete and restricted space–time triggering models. The package includes results, tests and a procedure for evaluating limits on another catalogue.
- [Reproduction instructions](research/exact_parent_search/REPEAT.md) explain how to restore the [catalogues](research-data/README.md), check the frozen inputs and separate new runs from the recorded results.
- [Manuscript and supplements](paper/esi/README.md) provides the editable source, figures and build scripts. The [browser example](tests/expected_parents.py) can be checked against its [recorded results](tests/expected_parents.json) independently of a website deployment.

## Earlier observatory work

The [web observatory](https://gabrielhuav.github.io/Seismic_Data_Geosciences/) lets readers filter and map catalogues, inspect records and compare earthquake families. For GeoNet, the browser filters compact data with rounded magnitudes and depths. The two studies above use the original catalogue values. The observatory does not estimate the probability of an earthquake or the damage it might cause.

The [earlier manuscript](paper/manuscript/README.md) and its [R4 Word](paper/manuscript/out/Seismic_CG_manuscript_R4.docx) and [PDF](paper/manuscript/out/Seismic_CG_manuscript_R4.pdf) are historical material. The [archive of that earlier work](https://doi.org/10.5281/zenodo.24361244) covers its data and scripts. The original [Word](outputs/paper/Seismic_CG_manuscript.docx) and [PDF](outputs/paper/Seismic_CG_manuscript.pdf) are preserved.

The Pages workflow is manual. Pushing a commit leaves the deployed site unchanged. Deployment, archival deposits and editorial submissions require separate decisions. The MIT licence covers project software and documentation. Manuscripts, maps and catalogue data retain their respective terms.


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
