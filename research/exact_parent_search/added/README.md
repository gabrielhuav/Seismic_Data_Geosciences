# Programs added after the freeze

Section 10 of `../PROTOCOL.md` says when and why each one was added, except `domain_checks.py`, added after that record (see `../../triggering_limits/LATER_WORK.md`). None of them changes a frozen file or a rule; their results are in `../results/added`.

| Program | What it does |
|---|---|
| `prepare_original.py` | makes the timed version of the public program of Kasahara (2016) from its source |
| `original_program.py` | runs that version beside the index, on the five catalogues and on the 500,000 events that its author timed |
| `original_unchanged.py` | runs the program without any change, with the 500,000 events and their depths, as its author did |
| `original_differences.py` | says which events get another parent, and what the ellipsoid and the depths change |
| `code_review.py` | what the remarks of two outside reviews of the programs change in the audit |
| `strips_without_floor.py` | times our version of the strips without a least distance, as the program of Kasahara (2016) was timed, beside the index |
| `domain_checks.py` | (28 December 2026) compares index and definition in both programs with ties, equal times, one-leaf trees and arguments outside the hypotheses of the proof |
| `proof_review.py` | runs inside the programs the examples of a review of the proof, and measures the errors that the corrected proof allows for |

`original_differences.py` reads what the two programs before it leave in the folder `--work`, so the order of the table is the order of the runs.

## What is not distributed here

- **The program of Kasahara (2016)**, https://github.com/kshramt/trial_kshramt, folder `ZaliapinBen-Zion2013`, commit a885880. Licence GPL-3.0. SHA-256 of
  `zaliapin_ben_zion_2013.cpp` with LF line ends: `9fb68bd36cb84fb6ada4fecc1b456942e98de178eb0a82607ff2c19281c11e34`. What `prepare_original.py` makes from it keeps that licence.
- **GeographicLib 2.8**, https://geographiclib.sourceforge.io, licence MIT, only for the unchanged program.
- **The catalogue that its author timed**, `hs_1981_2016_comb_K4_A.cat_so_SCSN_v2q` (92,062,620 bytes), a later version of the catalogue of Hauksson et al. (2012), from the Southern
  California Earthquake Data Center: https://service.scedc.caltech.edu/ftp/catalogs/hauksson/Socal_DD/hs_1981_2016_comb_K4_A.cat_so_SCSN_v2q. SHA-256
  `a16fc457b7da15d723f357a50422493df72f57cc681fd3594cf000ed8966ba9c`. The programs look for it in `../../../data/raw/catalogs/scsn-hs2016/`.

## Commands

They are run from the folder above this one; `WORK` is a new folder outside the repository. The compiler was GNU C++ 13.1.0.

```
python added/prepare_original.py --source WORK/zaliapin_ben_zion_2013.cpp --out WORK
g++ -O3 -march=native -std=c++14 -include algorithm -include cmath -include numeric -I. search_only.cpp -o search_only.exe                                   (in WORK)
python added/original_program.py --program WORK/search_only.exe --work WORK --out results/added
python added/original_unchanged.py --program WORK/unchanged.exe --work WORK --out results/added
python added/original_differences.py --work WORK --out results/added
python added/code_review.py --out results/added
python added/strips_without_floor.py --out results/added
python added/proof_review.py --out results/added
python added/domain_checks.py
```

`unchanged.exe` is the source as it is, compiled with the same options and `-ffp-contract=off`, and linked with the files of `src/` of GeographicLib (these with `-std=c++17`).
Without that option the compiler fuses products, and two events at the same epicentre stand 1e-10 m apart.
