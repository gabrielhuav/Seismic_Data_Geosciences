# Article for Earth Science Informatics

Title: *How far away and how far back in time must we look for the parent of an earthquake? An exact index and a procedure to test limits in distance and time*

| File | What it is |
|---|---|
| `manuscript.md` | the only source of the text, with the tables and captions; every measured number is written as `{{name}}` |
| `values.json` | the values of those names, collected from the result files; never edited by hand |
| `metadata.json`, `references.json` | title page and references |
| `online_resource_1.md` | the proof that the search is exact |
| `online_resource_4_text.md`, `online_resource_5_text.md` | text of the fourth online resource, and a section of the fifth; their tables come from the results |
| `figures/` | the figures; `figures/captures/` holds the four captures of the web observatory, two maps and two charts |
| `online_resource_2_note.md`, `online_resource_3_note.md` | what is printed before the text of each protocol |
| `online_resource_4.md`, `online_resource_5.md` | made by the programs of `build/` from the results; not edited by hand |
| `build/` | the programs that build everything |

Online Resources 2 and 3 are the frozen protocols: `research/exact_parent_search/PROTOCOL.md` and `research/triggering_limits/PROTOCOL.md`. Online Resource 5
is made from the results, with the section of `online_resource_5_text.md`.

## Build

```
python build/build_all.py            values, figures, tables, Word files and their PDF, in out/
python build/build_all.py --draft    the same while some results are missing; their names stay in the text
python build/place_floats.py --write moves figures and tables by whole paragraphs where that leaves less empty space; run it last
python build/time_fits.py --model ../../research/triggering_limits      times of the complete fits; needs the graphics card and an idle computer
```

Online Resource 4 uses the checked cases in `../../tests/expected_parents.json`. To repeat all 17 cases and compare the source hashes, run `python -B -X utf8 tests/expected_parents.py --check` from the repository root. The default build reads this file directly. From this directory, `python -B -X utf8 build/build_all.py --only values tables word pdf` reuses the stored figures. Use `--only values tables word` on a computer without Microsoft Word.

It needs Python with the versions of `../../research/requirements-article.txt`, and Microsoft Word on Windows for the PDF (every font inside; `sharpen_pdf.py` then restores the original pixels of the Word images without lossy compression, because Word reduces them to 200 dots per inch). No program here measures or fits anything
except `time_fits.py`; the experiments are run in the two folders of `research/`, whose README files give the commands. A build stops if a value, a
citation, a figure, a table or an equation of the text does not exist.
