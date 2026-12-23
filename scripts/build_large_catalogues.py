"""Write the data of the workspace "Large catalogues" from the packed copies in research-data/catalogs.

Standard library only. Every catalogue becomes one file of columns and one file of identifiers; manifest.json describes them
and gives their sizes and hashes. Rows are ordered by origin time, then identifier.

    python -X utf8 scripts/build_large_catalogues.py                 build the five catalogues and the land outlines
    python -X utf8 scripts/build_large_catalogues.py --verify-only   check every file and derive the five catalogues again
"""
from __future__ import annotations
import argparse
from array import array
from bisect import bisect_left
import concurrent.futures
import csv
from datetime import datetime, timedelta
import gzip
import io
from itertools import accumulate
import json
from operator import itemgetter
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "research/exact_parent_search/data")]
from fetch_map_assets import NE_COMMIT, obtain
from package_catalogs import PACKED, open_packed, sha256

OUT = ROOT / "system/dist/large-catalogues/data"
EPOCH, MILLISECOND, DAY = datetime(1970, 1, 1), timedelta(milliseconds=1), 86_400_000
NO_MAGNITUDE = -2147483648


# ---------------------------------------------------------------- the rows of each provider's file
# Time (ms), identifier that orders, identifier, latitude, longitude, depth (km), magnitude or None, code of each field.
def milliseconds(text):
    return (datetime.fromisoformat(text) - EPOCH) // MILLISECOND


def civil(year, month, day, hour, minute, second):
    """Some rows of the files of SCEDC have 60 seconds, 60 minutes or minute -1."""
    return milliseconds(f"{year}-{month}-{day}") + (int(hour) * 60 + int(minute)) * 60_000 + round(float(second) * 1000)


def relocated(text, codes):
    for line in text.splitlines():
        r = line.split()
        yield civil(*r[:6]), r[6], r[6], float(r[7]), float(r[8]), float(r[9]), float(r[10]) or None, *codes(r)


def hs2011(text):
    return relocated(text, lambda r: (r[24], r[23]))


def gc2025(text):
    return relocated(text, lambda r: (r[-2], r[-4]) if r[-2] == "gc" else (r[-1], r[-2]))


def qtm(text):
    for line in text.splitlines()[1:]:
        r = line.split()
        yield (civil(*r[:6]), r[6].zfill(8), r[6], float(r[7]), float(r[8]), float(r[9]), float(r[10]),
               r[16], "network" if r[6] == r[13] else "template")


def comcat(text):
    for r in csv.DictReader(io.StringIO(text, newline="")):
        yield (milliseconds(r["time"][:-1]), r["id"], r["id"], float(r["latitude"]), float(r["longitude"]), float(r["depth"]),
               float(r["mag"]), r["magType"].lower(), r["status"])


def geonet(text):
    for r in csv.DictReader(io.StringIO(text, newline="")):
        magnitude = float(r["magnitude"])
        yield (milliseconds(r["origintime"][:-1]), r["publicid"], r["publicid"], float(r["latitude"]), float(r["longitude"]),
               float(r["depth"]), None if magnitude in (-9, 0) else magnitude, r["eventtype"], r["evaluationmode"])


# ---------------------------------------------------------------- what the page says about each catalogue
def words(en, es):
    return {"en": en, "es": es}


def field(name, label, *values):
    return {"name": name, "label": label, "values": [dict(zip(("code", "label", "off"), value)) for value in values]}


def scedc_terms(page):
    return words(
        "The catalogue belongs to its authors and to the Southern California Earthquake Data Center (SCEDC, Caltech). The "
        "project's MIT licence does not apply to it. The SCEDC citation page (https://scedc.caltech.edu/about/citation.html) and "
        f"the catalogue page ({page}) state no licence for this file. In the Registry of Open Data on AWS "
        "(https://registry.opendata.aws/southern-california-earthquakes/) SCEDC grants a \"non-exclusive, royalty free, "
        "non-transferable, worldwide right and license to use, reproduce and publicly display in all media public data from the "
        "Southern California Seismic Network\", with a request to cite SCEDC and SCSN; that entry does not name this file. This page "
        "uses some columns of the file. The CSV gives them without rounding; the table and the card of an event show fewer decimals. "
        "Take the current version from SCEDC for any other purpose. No endorsement by SCEDC, Caltech or USGS is implied.",
        "El catálogo pertenece a sus autores y al Southern California Earthquake Data Center (SCEDC, Caltech). La licencia MIT del "
        "proyecto no se le aplica. La página de citas del SCEDC (https://scedc.caltech.edu/about/citation.html) y la página del "
        f"catálogo ({page}) no indican ninguna licencia para este archivo. En el Registry of Open Data on AWS "
        "(https://registry.opendata.aws/southern-california-earthquakes/) el SCEDC concede un derecho y una licencia mundiales, no "
        "exclusivos, gratuitos e intransferibles para usar, reproducir y mostrar públicamente en todos los medios los datos públicos "
        "de la Southern California Seismic Network, y pide que se cite al SCEDC y a la SCSN; esa entrada no nombra este archivo. "
        "Esta página usa algunas columnas del archivo. El CSV las da sin redondeo; la tabla y la ficha de un evento muestran menos "
        "decimales. Para cualquier otro fin conviene tomar del SCEDC la versión vigente. No se da a entender ningún respaldo del "
        "SCEDC, de Caltech ni del USGS.")


ROUNDED = words(
    "This page uses some columns of the original records. The CSV gives positions rounded to seven decimals, depths to the metre "
    "and magnitudes to four decimals; the table and the card of an event show fewer.",
    "Esta página usa algunas columnas de los registros originales. El CSV da las posiciones redondeadas a siete decimales, las "
    "profundidades al metro y las magnitudes a cuatro decimales; la tabla y la ficha de un evento muestran menos.")
LOCAL, REGIONAL = ("le", words("local", "local")), ("re", words("regional", "regional"))
MODEL_3D = ("3d", words("three-dimensional velocity model", "modelo de velocidades tridimensional"))
MODEL_1D = ("1d", words("one-dimensional velocity model", "modelo de velocidades unidimensional"))
NO_MAGNITUDE_NOTE = words(
    "The file gives magnitude 0.0 to the events without an assigned magnitude; here they appear without magnitude.",
    "El archivo da magnitud «0.0» a los eventos sin magnitud asignada; aquí aparecen sin magnitud.")
RELOCATED_PAGE = "https://scedc.caltech.edu/data/alt-2011-dd-hauksson-yang-shearer.html"
QTM_PAGE = "https://scedc.caltech.edu/data/qtm-catalog.html"
SOUTHERN_CALIFORNIA = {
    "region": words("Southern California", "Sur de California"),
    "wrap": -360, "position_scale": 100_000, "magnitude_scale": 100, "magnitude_decimals": 2, "event_page": None,
    "places": [("Los Angeles", 34.052, -118.244), ("San Diego", 32.716, -117.161), ("Santa Barbara", 34.421, -119.698),
               ("Bakersfield", 35.373, -119.019), ("Ridgecrest", 35.622, -117.671), ("Barstow", 34.896, -117.017),
               ("San Bernardino", 34.108, -117.290), ("Palm Springs", 33.830, -116.545), ("El Centro", 32.792, -115.563),
               ("Mexicali", 32.624, -115.452), ("Ensenada", 31.867, -116.596), ("Las Vegas", 36.170, -115.140)]}

# Examples: name in English and in Spanish, identifier of the largest event, first and last day, box, minimum magnitude.
LANDERS = ("Landers 1992", "Landers 1992", "3031111", "1992-06-28", "1992-12-31", [33.8, -117.2, 35.2, -116], 2)
NORTHRIDGE = ("Northridge 1994", "Northridge 1994", "3144585", "1994-01-17", "1994-12-31", [34, -119, 34.55, -118.2], 1.5)
HECTOR_MINE = ("Hector Mine 1999", "Hector Mine 1999", "9108652", "1999-10-16", "2000-06-30", [34.1, -116.7, 35.1, -115.9], 1.5)
EL_MAYOR = ("El Mayor-Cucapah 2010", "El Mayor-Cucapah 2010", "14607652", "2010-04-04", "2010-12-31", [31.6, -116.4, 33, -114.6], 1.5)

CATALOGUES = {
    "comcat-global": {
        "read": comcat, "name": words("ComCat, magnitude 4 and above", "ComCat, magnitud 4 o más"), "region": words("World", "Mundo"),
        "wrap": -52, "position_scale": 10_000_000, "magnitude_scale": 10_000, "magnitude_decimals": 1,
        "fields": [
            field("magnitude_type", words("Magnitude type", "Tipo de magnitud"),
                  *((code, words(code, code)) for code in ("mb", "mwc", "mww", "md", "mw", "ml", "mwr", "mwb", "ms", "m")),
                  ("other", words("other types", "otros tipos"))),
            field("review_status", words("Review status", "Estado de revisión"),
                  ("reviewed", words("reviewed", "revisado")), ("automatic", words("automatic", "automático")))],
        "places": [],
        "examples": [
            ("Michoacán 1985", "Michoacán 1985", "usp0002jwe", "1985-09-19", "1986-04-30", [16.5, -104.5, 19.5, -99], 4),
            ("Sumatra 2004", "Sumatra 2004", "official20041226005853450_30", "2004-12-26", "2005-03-27", [1, 90, 15, 98], 4),
            ("Maule 2010", "Maule 2010", "official20100227063411530_30", "2010-02-27", "2010-12-31", [-39, -76, -33, -69], 4),
            ("Tohoku 2011", "Tohoku 2011", "official20110311054624120_30", "2011-03-09", "2011-12-31", [34, 139, 42, 146], 4),
            ("Kaikōura 2016", "Kaikōura 2016", "us1000778i", "2016-11-13", "2017-06-30", [-44, 172, -40.5, 176], 4),
            ("Tehuantepec 2017", "Tehuantepec 2017", "us2000ahv0", "2017-09-08", "2018-03-31", [13.5, -96.5, 17.5, -92], 4),
            ("Türkiye 2023", "Turquía 2023", "us6000jllz", "2023-02-06", "2023-12-31", [35.5, 35, 39, 40], 4),
            ("Kamchatka 2025", "Kamchatka 2025", "us6000qw60", "2025-07-20", "2025-12-31", [48, 154, 55, 165], 4)],
        "note": words(
            "The provider was asked for magnitudes of 4 or more; one record came with a smaller one. The catalogue is open: a new "
            "request may return different records.",
            "Se pidieron al proveedor magnitudes de 4 o más; un registro llegó con una menor. El catálogo está abierto: una nueva "
            "consulta puede devolver registros distintos."),
        "terms": words(
            "Data produced by the USGS are in the public domain in the United States (copyrights and credits: "
            "https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits); credit is requested. ComCat also "
            "carries solutions contributed by other networks, which every record names in locationSource and magSource. "
            f"{ROUNDED['en']} The project's MIT licence does not apply to these data and no endorsement by the USGS is implied.",
            "Los datos producidos por el USGS son de dominio público en los Estados Unidos (derechos y créditos: "
            "https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits); se pide que se le dé crédito. ComCat "
            "incluye también soluciones aportadas por otras redes, que cada registro nombra en locationSource y magSource. "
            f"{ROUNDED['es']} La licencia MIT del proyecto no se aplica a estos datos y no se da a entender ningún respaldo del USGS."),
        "source_page": "https://earthquake.usgs.gov/data/comcat/",
        "event_page": "https://earthquake.usgs.gov/earthquakes/eventpage/{id}"},
    "scsn-hs2011": {
        **SOUTHERN_CALIFORNIA, "read": hs2011,
        "name": words("Relocated catalogue, 1981 to June 2011", "Catálogo relocalizado, 1981 a junio de 2011"),
        "fields": [
            field("location_method", words("Location method", "Método de localización"),
                  ("ct", words("waveform cross-correlation", "correlación cruzada de formas de onda")), MODEL_3D, MODEL_1D,
                  ("xx", words("not relocated (network location)", "sin relocalizar (localización de la red)"))),
            field("event_type", words("Event type", "Tipo de evento"), LOCAL, REGIONAL)],
        "examples": [
            ("Superstition Hills 1987", "Superstition Hills 1987", "628016", "1987-11-24", "1987-12-31", [32.8, -116.1, 33.4, -115.5], 1.5),
            LANDERS, NORTHRIDGE, HECTOR_MINE, EL_MAYOR],
        "note": NO_MAGNITUDE_NOTE, "terms": scedc_terms(RELOCATED_PAGE), "source_page": RELOCATED_PAGE},
    "scsn-gc2025": {
        **SOUTHERN_CALIFORNIA, "read": gc2025,
        "name": words("Relocated catalogue, 1981 to 2025", "Catálogo relocalizado, 1981 a 2025"),
        "fields": [
            field("location_method", words("Location method", "Método de localización"),
                  ("gc", words("GrowClust (waveform cross-correlation)", "GrowClust (correlación cruzada de formas de onda)")),
                  MODEL_3D, MODEL_1D),
            field("event_type", words("Event type", "Tipo de evento"), LOCAL, REGIONAL,
                  ("e", words("code e, not explained by the provider", "código e, sin explicación del proveedor")),
                  ("ex", words("explosion", "explosión")), ("ts", words("teleseismic", "telesísmico")))],
        "examples": [
            LANDERS, NORTHRIDGE, HECTOR_MINE, EL_MAYOR,
            ("Ridgecrest 2019", "Ridgecrest 2019", "38457511", "2019-07-04", "2019-12-31", [35.3, -118.1, 36.3, -117.1], 1.5)],
        "note": words(
            NO_MAGNITUDE_NOTE["en"] + " Some pairs of events have the same time and position; the notes of the provider describe them.",
            NO_MAGNITUDE_NOTE["es"] + " Algunos pares de eventos tienen la misma hora y posición; las notas del proveedor los describen."),
        "terms": scedc_terms(RELOCATED_PAGE), "source_page": RELOCATED_PAGE},
    "scedc-qtm": {
        **SOUTHERN_CALIFORNIA, "read": qtm,
        "name": words("QTM, template matching", "QTM, comparación con plantillas"),
        "fields": [
            field("relocated", words("Relocation", "Relocalización"),
                  ("1", words("relocated", "relocalizado")), ("0", words("not relocated", "sin relocalizar"))),
            field("detection", words("Detection", "Detección"),
                  ("template", words("found by template matching", "hallado por comparación con plantillas")),
                  ("network", words("catalogued by the network", "catalogado por la red")))],
        "examples": [
            ("Chino Hills 2008", "Chino Hills 2008", "14383980", "2008-07-29", "2008-08-31", [33.85, -117.9, 34.05, -117.65], 0),
            (*EL_MAYOR[:-1], 2),
            ("Brawley 2012", "Brawley 2012", "15200401", "2012-08-26", "2012-09-30", [32.9, -115.7, 33.15, -115.4], 0),
            ("La Habra 2014", "La Habra 2014", "15481673", "2014-03-29", "2014-06-30", [33.85, -118.05, 34, -117.85], 0),
            ("Borrego Springs 2016", "Borrego Springs 2016", "37374687", "2016-06-10", "2016-12-31", [33.3, -116.65, 33.6, -116.25], 0)],
        "note": words(
            "The authors estimate about 5 % of false detections at the threshold of this file. Detections that were not relocated stay "
            "at the initial position of their template, so many events share one position.",
            "Los autores estiman cerca de un 5 % de detecciones falsas con el umbral de este archivo. Las detecciones sin relocalizar "
            "quedan en la posición inicial de su plantilla, así que muchos eventos comparten una misma posición."),
        "terms": scedc_terms(QTM_PAGE), "source_page": QTM_PAGE},
    "geonet-nz": {
        "read": geonet, "name": words("GeoNet earthquake catalogue", "Catálogo de sismos de GeoNet"),
        "region": words("New Zealand", "Nueva Zelanda"),
        "wrap": 0, "position_scale": 10_000_000, "magnitude_scale": 10_000, "magnitude_decimals": 1,
        "fields": [
            field("event_type", words("Event type", "Tipo de evento"),
                  ("earthquake", words("earthquake", "sismo")),
                  ("", words("not labelled (very probably an earthquake)", "sin etiqueta (muy probablemente un sismo)")),
                  ("quarry blast", words("quarry blast", "voladura de cantera"), True),
                  ("outside of network interest", words("outside of network interest", "fuera del interés de la red"), True),
                  ("not locatable", words("not locatable", "no localizable"), True),
                  ("volcano-tectonic", words("volcano-tectonic", "volcanotectónico"), True),
                  ("explosion", words("explosion", "explosión"), True),
                  ("other", words("other types", "otros tipos"), True)),
            field("evaluation_mode", words("Evaluation mode", "Modo de evaluación"),
                  ("manual", words("manual", "manual")), ("automatic", words("automatic", "automático")),
                  ("", words("not stated", "sin indicar")))],
        "places": [("Auckland", -36.849, 174.763), ("Tauranga", -37.688, 176.165), ("Gisborne", -38.662, 178.018),
                   ("Taupō", -38.686, 176.070), ("New Plymouth", -39.056, 174.075), ("Napier", -39.493, 176.912),
                   ("Wellington", -41.287, 174.776), ("Nelson", -41.271, 173.284), ("Kaikōura", -42.401, 173.681),
                   ("Christchurch", -43.532, 172.636), ("Queenstown", -45.031, 168.663), ("Dunedin", -45.879, 170.503),
                   ("Invercargill", -46.413, 168.354)],
        "examples": [
            ("Edgecumbe 1987", "Edgecumbe 1987", "04228", "1987-02-21", "1987-06-30", [-38.4, 176.4, -37.5, 177.4], 2),
            ("Dusky Sound 2009", "Dusky Sound 2009", "3124785", "2009-07-15", "2010-06-30", [-47, 165.3, -45, 168], 2),
            ("Darfield and Christchurch 2010–2011", "Darfield y Christchurch 2010–2011", "3366146", "2010-09-03", "2011-12-31",
             [-44, 171.5, -43.2, 173.2], 2),
            ("Cook Strait 2013", "Estrecho de Cook 2013", "2013p543824", "2013-07-18", "2013-12-31", [-42.1, 173.5, -41.2, 175], 2),
            ("Kaikōura 2016", "Kaikōura 2016", "2016p858000", "2016-11-13", "2017-06-30", [-43.5, 172, -40.8, 175], 2)],
        "note": words(
            "The file includes records of other types, such as quarry blasts and distant earthquakes outside the interest of the "
            "network; these types start unchecked. Records with magnitude -9.0 or 0.0 have no usable magnitude and appear without it. "
            "The magnitudes are of several types, mostly ML, M and MLv; this page does not show the type of each one. The change of "
            "processing system in 2012 caused steps in the magnitudes.",
            "El archivo incluye registros de otros tipos, como voladuras de cantera y sismos lejanos fuera del interés de la red; esos "
            "tipos empiezan sin marcar. Los registros con magnitud «-9.0» o «0.0» no tienen una magnitud utilizable y aparecen sin "
            "ella. Las magnitudes son de varios tipos, sobre todo ML, M y MLv; esta página no muestra el de cada una. El cambio de "
            "sistema de procesamiento en 2012 causó escalones en las magnitudes."),
        "terms": words(
            "Licensed by GeoNet under Creative Commons Attribution 3.0 New Zealand (https://creativecommons.org/licenses/by/3.0/nz/) "
            f"(data policy: https://www.geonet.org.nz/policy). {ROUNDED['en']} The project's MIT licence does not apply to them and no "
            "endorsement is implied. We acknowledge the New Zealand GeoNet programme and its sponsors NHC, Earth Sciences NZ, LINZ, "
            "NEMA and MBIE for providing data/images used in this study.",
            "GeoNet los publica con la licencia Creative Commons Attribution 3.0 New Zealand "
            "(https://creativecommons.org/licenses/by/3.0/nz/) (política de datos: https://www.geonet.org.nz/policy). "
            f"{ROUNDED['es']} La licencia MIT del proyecto no se les aplica y no se da a entender ningún respaldo. We acknowledge the "
            "New Zealand GeoNet programme and its sponsors NHC, Earth Sciences NZ, LINZ, NEMA and MBIE for providing data/images used "
            "in this study."),
        "source_page": "https://quakesearch.geonet.org.nz/",
        "event_page": "https://www.geonet.org.nz/earthquake/{id}"},
}


# ---------------------------------------------------------------- columns
def planes(column):
    """The lowest byte of every value, then the second, and so on; it compresses much better."""
    data = column.tobytes()
    return b"".join(data[k::4] for k in range(4))


def encode(key, texts):
    """Time of the first row, columns and identifiers of a catalogue, from the texts of its files."""
    spec, rows, seen = CATALOGUES[key], [], set()
    position, scale = spec["position_scale"], spec["magnitude_scale"]
    for row in sorted((row for text in texts for row in spec["read"](text)), key=itemgetter(0, 1)):
        if row[1] not in seen:
            seen.add(row[1])
            rows.append(row)
    columns = [
        planes(array("I", [0, *(b[0] - a[0] for a, b in zip(rows, rows[1:]))])),
        planes(array("i", [round(row[3] * position) for row in rows])),
        planes(array("i", [round((row[4] - 360 if row[4] > 180 else row[4]) * position) for row in rows])),
        planes(array("i", [round(row[5] * 1000) for row in rows])),
        planes(array("i", [NO_MAGNITUDE if row[6] is None else round(row[6] * scale) for row in rows]))]
    for k, entry in enumerate(spec["fields"], start=7):
        index = {value["code"]: i for i, value in enumerate(entry["values"])}
        columns.append(bytes(index[row[k]] if row[k] in index else index["other"] for row in rows))
    return rows[0][0], b"".join(columns), "".join(row[2] + "\n" for row in rows).encode("ascii")


def decode(data, n):
    """The columns of a file of n rows."""
    columns = []
    for k in range(5):
        values = bytearray(4 * n)
        for b in range(4):
            values[b::4] = data[(4 * k + b) * n:(4 * k + b + 1) * n]
        columns.append(array("i" if k else "I", bytes(values)))
    return columns + [data[k * n:(k + 1) * n] for k in range(20, len(data) // n)]


def describe(key, first_ms, data, ids):
    """The entry of a catalogue in the manifest, computed from the contents of its two files."""
    spec, ids = CATALOGUES[key], ids.decode("ascii").splitlines()
    readme = (PACKED / key / "README.md").read_text(encoding="utf-8")
    if len(ids) != int(re.search(r"^([\d,]+) (?:events|records)", readme, re.M)[1].replace(",", "")):
        raise ValueError(f"{key}: {len(ids)} rows differ from the number in its README")
    position, scale = spec["position_scale"], spec["magnitude_scale"]
    delay, latitude, longitude, depth, magnitude, *codes = decode(data, len(ids))
    time = list(accumulate(delay, initial=first_ms))[1:]
    drawn = [x + 360 * position if x < spec["wrap"] * position else x for x in longitude]
    known = [m for m in magnitude if m != NO_MAGNITUDE]
    off = [{i for i, value in enumerate(entry["values"]) if "off" in value} for entry in spec["fields"]]
    examples = []
    for en, es, event, start, end, box, minimum in spec["examples"]:
        south, west, north, east = (round(degrees * position) for degrees in box)
        chosen = [i for i in range(bisect_left(time, milliseconds(start)), bisect_left(time, milliseconds(end) + DAY))
                  if south <= latitude[i] <= north and west <= longitude[i] <= east and magnitude[i] >= minimum * scale
                  and all(column[i] not in hidden for column, hidden in zip(codes, off))]
        first, second = sorted(chosen, key=lambda i: -magnitude[i])[:2]
        if ids[first] != event or magnitude[first] == magnitude[second]:
            raise ValueError(f"{key}: {event} is not the largest event of the example {en}")
        examples.append({"name": words(en, es), "id": event, "largest": magnitude[first] / scale, "from": start, "to": end,
                         "box": box, "magnitude": minimum, "events": len(chosen)})
    return {
        "key": key, "name": spec["name"], "region": spec["region"],
        "provider": json.loads((PACKED / key / "manifest.json").read_text(encoding="utf-8"))["provider"],
        "events": len(ids), "first_ms": first_ms, "last_ms": time[-1],
        "magnitude": [min(known) / scale, max(known) / scale], "without_magnitude": len(ids) - len(known),
        "depth_km": [min(depth) / 1000, max(depth) / 1000],
        "box": [min(latitude) / position, min(drawn) / position, max(latitude) / position, max(drawn) / position],
        "wrap": spec["wrap"], "position_scale": position, "magnitude_scale": scale, "magnitude_decimals": spec["magnitude_decimals"],
        "columns": ["time", "latitude", "longitude", "depth", "magnitude"],
        "fields": [{**entry, "values": [{**value, "events": column.count(i)} for i, value in enumerate(entry["values"])]}
                   for entry, column in zip(spec["fields"], codes)],
        "places": [dict(zip(("name", "latitude", "longitude"), place)) for place in spec["places"]],
        "examples": examples, "note": spec["note"],
        "citation": [" ".join(item.split()) for item in readme.split("## Citation")[1].split("\n- ")[1:]],
        "terms": spec["terms"], "source_page": spec["source_page"], "event_page": spec["event_page"]}


# ---------------------------------------------------------------- files
def packed_texts(key):
    manifest = json.loads((PACKED / key / "manifest.json").read_text(encoding="utf-8"))
    return [open_packed(key, record).decode("utf-8") for record in manifest["files"]]


def land():
    """Outlines of the countries of Natural Earth, 1:50 million, with three decimals."""
    source = json.loads(obtain(
        f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{NE_COMMIT}/geojson/ne_50m_admin_0_countries.geojson",
        ROOT / "data/raw/cartography/ne_50m_admin_0_countries.geojson"))
    countries = []
    for feature in source["features"]:
        shape = feature["geometry"]
        polygons = shape["coordinates"] if shape["type"] == "MultiPolygon" else [shape["coordinates"]]
        countries.append({"name": feature["properties"]["NAME_EN"],
                          "rings": [[[round(x, 3), round(y, 3)] for x, y in ring] for polygon in polygons for ring in polygon]})
    return json.dumps({"countries": countries}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def receipt(name, packed, data):
    return {"path": name, "bytes": len(packed), "sha256": sha256(packed), "decoded_bytes": len(data), "decoded_sha256": sha256(data)}


def write(name, data):
    packed = gzip.compress(data, 9, mtime=0)
    (OUT / name).write_bytes(packed)
    return receipt(name, packed, data)


def read(record):
    packed = (OUT / record["path"]).read_bytes()
    data = gzip.decompress(packed)
    if receipt(record["path"], packed, data) != record:
        raise ValueError(f"{record['path']} differs from the manifest")
    return data


def build(key):
    first_ms, data, ids = encode(key, packed_texts(key))
    entry = describe(key, first_ms, data, ids)
    entry["files"] = {"columns": write(f"{key}.bin.gz", data), "ids": write(f"{key}.ids.gz", ids)}
    print(f"{key}: {entry['events']} events, {entry['files']['columns']['bytes']} + {entry['files']['ids']['bytes']} bytes", flush=True)
    return entry


def verify():
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    entries = manifest["catalogues"]
    records = [manifest["world"], *(record for entry in entries for record in entry["files"].values())]
    if {path.name for path in OUT.iterdir()} != {"manifest.json", *(record["path"] for record in records)}:
        raise ValueError("The folder and the manifest do not name the same files")
    read(manifest["world"])
    for key, entry in zip(CATALOGUES, entries, strict=True):
        data, ids = read(entry["files"]["columns"]), read(entry["files"]["ids"])
        if entry != {**describe(key, entry["first_ms"], data, ids), "files": entry["files"]}:
            raise ValueError(f"{key}: the manifest differs from the contents of the files")
        if (entry["first_ms"], data, ids) != encode(key, packed_texts(key)):
            raise ValueError(f"{key}: the files differ from those derived from the packed source")
    return {"catalogues": len(entries), "events": sum(entry["events"] for entry in entries)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--verify-only", action="store_true")
    if parser.parse_args().verify_only:
        print(json.dumps(verify()))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        entries = list(pool.map(build, CATALOGUES))
    manifest = {"schema": "large-catalogues/1", "world": write("world.json.gz", land()), "catalogues": entries}
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
