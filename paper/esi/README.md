# Article for Earth Science Informatics

*How far away and how far back in time must we look for the parent of an earthquake? An exact index and a procedure to measure what limits in distance and time change*

The manuscript and its supplements were revised on 30 December 2026. Version 1 of the [Zenodo record](https://doi.org/10.5281/zenodo.25699670) archives the two studies' protocols, software and results. See its [one-page guide](https://zenodo.org/records/25699670/files/00_Archive_guide.pdf?download=1) for the contents and external inputs.

Online Resource 6 (`ESM_6.zip`) accompanies this version. It includes the programs, tests and results of both analyses,
the article sources and the additions of 28–30 December, including the geographical refits and block comparisons
(Tables S77–S79). It includes the fixed-rate comparison in Table 5, its background rate vectors, the score checks for Table 6 and the updated Figure 8. Its guide identifies Git revision `209f63b` for the external inputs and remaining figure assets.
A working copy containing the full set of files at the matching hashes needs no overlay. Zenodo v1 covers the earlier study materials only.
See [the reproduction instructions](../../research/triggering_limits/README.md) and [the dated record](../../research/triggering_limits/LATER_WORK.md).

## Read the sources

| Document | Source | Purpose |
|---|---|---|
| Article | [Main text](manuscript.md) · [Metadata](metadata.json) · [References](references.json) | Main results, interpretation and declarations |
| Online Resource 1 | [Proof](online_resource_1.md) | Exact nearest-neighbour search and rounding assumptions |
| Online Resource 2 | [Editorial note](online_resource_2_note.md) · [Frozen protocol](../../research/exact_parent_search/PROTOCOL.md) | Design of the exact search study |
| Online Resource 3 | [Editorial note](online_resource_3_note.md) · [Frozen protocol](../../research/triggering_limits/PROTOCOL.md) | Design of the triggering limits study |
| Online Resource 4 | [Further results](online_resource_4.md) · [Editable text](online_resource_4_text.md) | Exact search, observatory example and use of language models |
| Online Resource 5 | [Complete results](online_resource_5.md) · [Editable text](online_resource_5_text.md) | ETAS fits, simulated controls and sensitivity analyses |
| Online Resource 6 | ESM_6.zip with ESI_README.md and two checksum lists | Study software, results, document sources and replication instructions |

The build replaces `{{name}}` in the manuscript with numbers collected in [values.json](values.json). It assembles Online Resources 4 and 5 from their editable text and the result files. Edit the sources and regenerate the derived files. The [reference library](../references/README.md) preserves its earlier numbering.

Only the post-freeze notes in Online Resources 2 and 3 have been abridged. The function `publication_protocol` in `build/build_docx.py` shortens two attributions per resource in memory and keeps the frozen text and the source files intact.

In Fig. 3 of the article, the two maps link to the views used for the captures. Online Resource 4 includes the same links in the text. The file `build/observatory_links.py` places the two maps and the static charts as separate inline drawings. Word exports the map links to PDF. Keep the master image and check the panel boundaries after any change to its layout.

## Follow a citation

In Word, use **Ctrl+click** on a citation if required by your settings. In a PDF reader, click the citation. Each link jumps to the matching entry in that document's own reference list. Click the entry to open the publisher, DOI or public source. Access to the full text depends on the provider.

Grouped citations have separate destinations even if only a year or a letter is printed. Seven inline arXiv identifiers link directly to preprints that have no separate entry in the printed lists. The entry for Zhuang (2012) prints its original DOI and opens the current publisher page because the DOI redirects to an obsolete address. The links use public addresses only.

## Build from the repository root

Use a separate working copy with Python 3.10 and the [recorded dependencies](../../research/requirements-article.txt). The following commands check the 17 observatory cases and build the article and five supplements from the stored results and figures. They do not rerun the experiments.

```powershell
python -B -X utf8 tests/expected_parents.py --check
python -B -X utf8 paper/esi/build/build_all.py --only values tables word
```

On Windows with Microsoft Word installed, export the six PDFs after the Word build completes.

```powershell
python -B -X utf8 paper/esi/build/build_all.py --only pdf
python -B -X utf8 paper/esi/build/check_citation_links.py
python -B -X utf8 paper/esi/build/check_zone_table.py paper/esi/out/ESM_5.docx
```

The [link checker](build/check_citation_links.py) checks Word bookmarks, reference addresses and PDF destinations. For a Word-only build, pass `--word-only` to the checker. It does not contact external sites. The [geographical table check](build/check_zone_table.py) reads the selections, event counts, neighbour counts, minimum widths, scores and band marks for both partitions back from the generated Word table and compares them with the model definitions and archived results. If the build uses a separate output folder, pass the corresponding path to each checker.

The local output directory is `paper/esi/out/`. The manuscript uses the filename stem `manuscript` and the supplements use `ESM_1` through `ESM_5`. Check every page, equation, caption, link and figure before use. A new export can have different file hashes. Keep the approved files separately.

The [build driver](build/build_all.py) also accepts `--only figures` to regenerate artwork from recorded data. Its default run includes figure generation and Word PDF export. Timing new fits is a separate GPU experiment. See the [exact search](../../research/exact_parent_search/REPEAT.md) and [triggering model](../../research/triggering_limits/README.md) instructions before starting a new run.
