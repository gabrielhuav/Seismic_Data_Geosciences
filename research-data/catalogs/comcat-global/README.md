# ANSS Comprehensive Earthquake Catalog, magnitude 4 and above, 1980 to 2025

488,813 records of the worldwide catalogue ComCat, U.S. Geological Survey, requested from its [public service](https://earthquake.usgs.gov/fdsnws/event/1/) by origin time in 47 windows (event type `earthquake`, reported magnitude 4 or more).
The catalogue is open: a new request may return different records.

Each file is the provider's file, byte for byte, compressed without loss (xz). `manifest.json` gives the address and UTC time
of every download and the size and SHA-256 of the original and of the compressed file. To check or restore the originals:

```text
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py verify --source comcat-global
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py restore --source comcat-global
```

## Terms

Data produced by the USGS are in the public domain in the United States ([copyrights and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)); credit is requested. ComCat also carries
solutions contributed by other networks, which every record names in `locationSource` and `magSource`. The project's MIT licence
does not apply to these data and no endorsement by the USGS is implied.

## Citation

- U.S. Geological Survey (2017) Advanced National Seismic System (ANSS) Comprehensive Catalog of Earthquake Events and Products.
  https://doi.org/10.5066/F7MS3QZH
