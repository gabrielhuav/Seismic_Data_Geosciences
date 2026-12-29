# QTM catalogue of southern California, 2008 to 2017

1,811,362 events found by template matching, with the detection threshold of 9.5 times the median absolute deviation, distributed
by the Southern California Earthquake Data Center. The authors estimate about 5 % of false detections at this threshold. Events
that were not relocated stay at the position of their template, so many events share one position.

Each file is the provider's file, byte for byte, compressed without loss (xz). `manifest.json` gives the address and UTC time
of every download and the size and SHA-256 of the original and of the compressed file. To check or restore the originals:

```text
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py verify --source scedc-qtm
python -I -X utf8 research/exact_parent_search/data/package_catalogs.py restore --source scedc-qtm
```

## Terms

The catalogue belongs to its authors and to the Southern California Earthquake Data Center (SCEDC, Caltech). The project's MIT
licence does not apply to it. The [SCEDC citation page](https://scedc.caltech.edu/about/citation.html) and the [catalogue page](https://scedc.caltech.edu/data/qtm-catalog.html) state no
licence for this file. In the [Registry of Open Data on AWS](https://registry.opendata.aws/southern-california-earthquakes/) SCEDC
grants a "non-exclusive, royalty free, non-transferable, worldwide right and license to use, reproduce and publicly display in all
media public data from the Southern California Seismic Network", with a request to cite SCEDC and SCSN; that entry does not name
this file. The unmodified copy is kept here, with its source and citation, so that the analysis can be repeated. Take the current
version from SCEDC for any other purpose. No endorsement by SCEDC, Caltech or USGS is implied.

## Citation

- Ross ZE, Trugman DT, Hauksson E, Shearer PM (2019) Searching for hidden earthquakes in Southern California. Science
  364(6442):767-771. https://doi.org/10.1126/science.aaw6888
- SCEDC (2013) Southern California Earthquake Data Center. Caltech. Dataset. https://doi.org/10.7909/C3WD3xH1
- California Institute of Technology and United States Geological Survey Pasadena (1926) Southern California Seismic Network.
  International Federation of Digital Seismograph Networks. https://doi.org/10.7914/SN/CI
