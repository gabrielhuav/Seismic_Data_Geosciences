# Captured ComCat evidence

`comcat/` preserves the original responses and acquisition manifest for the
current-selected 2017 and 2022 pilot. It contains 36 event-detail responses and
four cohort count/query responses, acquired on 5 November 2026. The bodies are
byte-identical to the original captures; hashes identify the supplied evidence,
without authenticating capture time or claiming a complete past public catalogue.

Run from the repository root:

```text
python scripts/prepare_public_evidence.py verify
python scripts/prepare_public_evidence.py restore
python scripts/restore_catalog_sources.py --download
python scripts/audit_revisions.py
python -m scripts.validate_evidence
python -m unittest discover -s tests
```

The catalogue restore command fetches only the 58 CSVs listed at their immutable upstream Git revision. It validates size, SHA-256 and Git blob IDs before writing any input; it does not query a live earthquake catalogue. These ignored files are required by the exact-copy and pilot-cohort checks.

Restoration verifies every response and refuses to replace different existing
evidence. It copies only the explicitly listed files to ignored
`data/raw/revisions/`; it does not contact a live service. A new live response
cannot replace these captures when reproducing the reported analysis.

The separate 46-file CSV diagnostic is identified by pinned upstream URLs and
SHA-256 hashes in `data/source_manifest.json`. Its missing bytes can be acquired
and verified through `scripts/audit_sources.py --download`; see that command's
help for the independent historical-source options. Historical SSN-derived SQL,
imputed impacts, local author documents and private working files are excluded.

Data attribution remains with the U.S. Geological Survey and the contributing
networks and product authors identified in each response. The project MIT
licence applies to its new software and documentation; it does not relicense
third-party observations, product contents, journal material or cartography.
Original public operator aliases/contact metadata may occur inside product
metadata. No linked binary attachments have been downloaded into this package.
See [source-specific rights](../docs/LICENSING.md).

## External test catalogues

Five public catalogues serve as test beds of a method for finding nearest-neighbour
parents exactly. The explorer shows [some of their columns](../docs/CATALOGS.md#large-catalogues)
in its workspace Large catalogues, from files made with these copies. Every file here is
the provider's file, compressed without loss; each folder keeps the download addresses,
dates, sizes, SHA-256 hashes, terms and citation. They were
[downloaded](../research/exact_parent_search/data/fetch_external_catalogs.py) on 21 December 2026 and
[packed](../research/exact_parent_search/data/package_catalogs.py) with scripts of this repository.

| Folder | Catalogue | Provider | Records |
|---|---|---|---|
| [`scsn-hs2011`](catalogs/scsn-hs2011/README.md) | Relocated southern California, 1981 to June 2011 | SCEDC | 502,962 |
| [`scsn-gc2025`](catalogs/scsn-gc2025/README.md) | Relocated southern California, 1981 to 2025 | SCEDC | 808,517 |
| [`scedc-qtm`](catalogs/scedc-qtm/README.md) | QTM, southern California, 2008 to 2017 | SCEDC | 1,811,362 |
| [`comcat-global`](catalogs/comcat-global/README.md) | ComCat, worldwide, M >= 4, 1980 to 2025 | USGS | 488,813 |
| [`geonet-nz`](catalogs/geonet-nz/README.md) | New Zealand, 1987 to 2025 | GeoNet | 714,078 |

```text
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py verify
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py restore
```
