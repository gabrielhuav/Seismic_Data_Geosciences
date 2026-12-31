# Relocated catalogue of southern California, 1981 to June 2011

502,962 events of the waveform relocated catalogue of Hauksson, Yang and Shearer, distributed by the Southern California
Earthquake Data Center. A magnitude of 0.0 means that none was assigned ([format note](https://service.scedc.caltech.edu/ftp/catalogs/hauksson/Socal_DD/hs_1981_2011_catalog_v01.format)). The code `re` marks regional events, outside
the reporting area of the network: 4,666 of the 39,741 events of M ≥ 2.5 (see `research/triggering_limits/added/regional_events.py`).

Each file is the provider's file, byte for byte, compressed without loss (xz). `manifest.json` gives the address and UTC time
of every download and the size and SHA-256 of the original and of the compressed file. To check or restore the originals:

```text
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py verify --source scsn-hs2011
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py restore --source scsn-hs2011
```

## Terms

The catalogue belongs to its authors and to the Southern California Earthquake Data Center (SCEDC, Caltech). The project's MIT
licence does not apply to it. The [SCEDC citation page](https://scedc.caltech.edu/about/citation.html) and the [catalogue page](https://scedc.caltech.edu/data/alt-2011-dd-hauksson-yang-shearer.html) state no
licence for this file. In the [Registry of Open Data on AWS](https://registry.opendata.aws/southern-california-earthquakes/) SCEDC
grants a "non-exclusive, royalty free, non-transferable, worldwide right and license to use, reproduce and publicly display in all
media public data from the Southern California Seismic Network", with a request to cite SCEDC and SCSN; that entry does not name
this file. The unmodified copy is kept here, with its source and citation, so that the analysis can be repeated. Take the current
version from SCEDC for any other purpose. No endorsement by SCEDC, Caltech or USGS is implied.

## Citation

- Hauksson E, Yang W, Shearer PM (2012) Waveform relocated earthquake catalog for southern California (1981 to June 2011).
  Bull Seismol Soc Am 102(5):2239-2244. https://doi.org/10.1785/0120120010
- SCEDC (2013) Southern California Earthquake Data Center. Caltech. Dataset. https://doi.org/10.7909/C3WD3xH1
- California Institute of Technology and United States Geological Survey Pasadena (1926) Southern California Seismic Network.
  International Federation of Digital Seismograph Networks. https://doi.org/10.7914/SN/CI
