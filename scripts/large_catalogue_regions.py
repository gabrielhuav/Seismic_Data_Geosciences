"""Countries and first-level subdivisions of the whole world for the large catalogues. Standard library only.

The rule is that of data/country-index.json and data/admin1-index.json: a point belongs to the polygon that contains it, an edge
or an overlap is a boundary, and a subdivision only counts inside the country of the point. The countries come from Natural Earth
1:50 million and the subdivisions from Natural Earth 1:10 million, generalised as in data/admin1.geojson.
"""
from __future__ import annotations
import json
import math
from operator import itemgetter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts")]
import build_admin1_index as admin1
import build_country_index as country
from fetch_map_assets import NE_COMMIT, obtain

CELLS, HALF_TURN = 32, 180 * 32   # cells per degree and in half a turn
# Names of the source that would not be understood, or that two territories share.
SPANISH = {"TWN": "Taiwán", "MAF": "San Martín (parte francesa)", "SXM": "San Martín (parte neerlandesa)"}
ENGLISH = {"MAF": "Saint Martin (French part)", "SXM": "Sint Maarten (Dutch part)"}


# ---------------------------------------------------------------- the maps
def world():
    """The map of countries of the site, whose bytes are checked."""
    return json.loads(obtain(
        f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{NE_COMMIT}/geojson/ne_50m_admin_0_countries.geojson",
        ROOT / "data/raw/cartography/ne_50m_admin_0_countries.geojson"))["features"]


def polygons(geometry):
    return geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]


def named_polygons(features):
    for feature in features:
        for polygon in polygons(feature["geometry"]):
            yield country.region_identity(feature["properties"])["id"], polygon


def countries(features):
    """Identifier, names, position and smallest zoom of the label, limits, and place in the file of outlines."""
    result = []
    for number, feature in enumerate(features):
        source, region = feature["properties"], country.region_identity(feature["properties"])
        key, names = region["id"], region["label"]
        result.append({"id": key, "en": ENGLISH.get(key, names["en"]),
                       "es": SPANISH.get(key) or (names["es"] if key in country.TRANSLATIONS else source["NAME_ES"]),
                       "label": [source["LABEL_X"], source["LABEL_Y"]], "zoom": source["MIN_LABEL"],
                       "bounds": admin1.geometry_bounds(feature["geometry"]), "outline": number})
    return sorted(result, key=itemgetter("id"))


def subdivisions(features):
    """The subdivisions of every country of the map, by country: the properties and the generalisation of data/admin1.geojson."""
    owner = {feature["properties"]["ADM0_A3"]: country.region_identity(feature["properties"])["id"] for feature in features}
    result = {}
    for feature in admin1.source_data()["features"]:
        key = owner.get(feature["properties"]["adm0_a3"])
        if key:                                                    # nine small codes are not countries of the 1:50 million map
            shape = admin1.simplify_geometry(feature["geometry"])
            result.setdefault(key, []).append({
                "type": "Feature", "geometry": shape,
                "properties": {**admin1.region_properties(feature["properties"]), "country_id": key, "bounds": admin1.geometry_bounds(shape)}})
    for units in result.values():
        units.sort(key=lambda feature: feature["properties"]["admin1_id"])
    return dict(sorted(result.items()))


# ---------------------------------------------------------------- the region of a point
class Index(country.LandIndex):
    """The index of the other catalogues. Antarctica goes around the pole: its polygon is taken as it is drawn, from 180 W to 180 E."""

    def _add_polygon(self, region_id, source):
        west, east = min(x for x, _ in source[0]), max(x for x, _ in source[0])
        if east - west < 360:
            super()._add_polygon(region_id, source)
            return
        south, north, bands = min(y for _, y in source[0]), max(y for _, y in source[0]), {}
        for ring in source:
            for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
                if (x1, y1) != (x2, y2):
                    for band in self._range(y1, y2):
                        bands.setdefault(band, []).append((x1, y1, x2, y2))
        for band in self._range(south, north):
            self.bands.setdefault(band, []).append(len(self.polygons))
        self.polygons.append((region_id, west, south, east, north, 0, bands))

    @staticmethod
    def _range(a, b, step=1):
        """Bands, or rows of cells, between two values."""
        return range(math.floor((min(a, b) - country.EPSILON) * step), math.floor((max(a, b) + country.EPSILON) * step) + 1)


class Regions:
    """The region of a point. In a cell that no edge touches, every point has the answer of the centre: it is found once."""

    def __init__(self, named_polygons):
        self.index, self.edges, self.known = Index({"type": "FeatureCollection", "features": []}), set(), {}
        for name, polygon in named_polygons:
            self.index._add_polygon(name, polygon)
        for *_, bands in self.index.polygons:
            for x1, y1, x2, y2 in {edge for edges in bands.values() for edge in edges}:
                for row in Index._range(y1, y2, CELLS):
                    ends = [x1, x2]
                    if y1 != y2:                                     # the part of the edge inside this row of cells
                        ends = [x1 + (x2 - x1) * min(1, max(0, (y - y1) / (y2 - y1)))
                                for y in (row / CELLS - country.EPSILON, (row + 1) / CELLS + country.EPSILON)]
                    self.edges.update((row, (column + HALF_TURN) % (2 * HALF_TURN) - HALF_TURN) for column in Index._range(*ends, CELLS))

    def __call__(self, longitude, latitude):
        row, column = min(math.floor(latitude * CELLS), 90 * CELLS - 1), math.floor(longitude * CELLS)
        cell = row, -HALF_TURN if column == HALF_TURN else column
        if cell in self.edges:
            return self.index.classify(longitude, latitude)
        if cell not in self.known:
            self.known[cell] = self.index.classify((cell[1] + 0.5) / CELLS, (row + 0.5) / CELLS)
        return self.known[cell]
