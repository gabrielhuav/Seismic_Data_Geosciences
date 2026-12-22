# GeoNet Aotearoa New Zealand Earthquake Catalogue, 1987 to 2025

714,078 records of the catalogue of GeoNet, requested from [QuakeSearch](https://quakesearch.geonet.org.nz/) with its default search
box in 65 windows of origin time. It includes records that are not labelled as earthquakes (quarry blasts and others) and records
without a usable magnitude (values -9.0 and 0.0).

Each file is the provider's file, byte for byte, compressed without loss (xz). `manifest.json` gives the address and UTC time
of every download and the size and SHA-256 of the original and of the compressed file. To check or restore the originals:

```text
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py verify --source geonet-nz
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py restore --source geonet-nz
```

## Terms

Licensed by GeoNet under [Creative Commons Attribution 3.0 New Zealand](https://creativecommons.org/licenses/by/3.0/nz/)
([data policy](https://www.geonet.org.nz/policy)). The files are unchanged apart from the lossless compression. The project's MIT
licence does not apply to them and no endorsement is implied.

We acknowledge the New Zealand GeoNet programme and its sponsors NHC, Earth Sciences NZ, LINZ, NEMA and MBIE for providing
data/images used in this study.

## Citation

- GNS Science (1970) New Zealand Earthquake Catalogue [Data set]. GNS Science, GeoNet. https://doi.org/10.21420/0S8P-TZ38
