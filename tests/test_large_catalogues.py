"""The data of the large catalogues: the rules of each format on synthetic rows and on a small map, then the published files."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import gzip
import importlib.util
import io
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_large_catalogues", ROOT / "scripts/build_large_catalogues.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

HS2011 = """\
1970 01 01 04 13 16.002   3301565 33.25524 -115.96763   5.664  2.26  45  17   0.21   1   4   260   460      76   0.300   0.800   0.003   0.003  le ct Poly5
1970 01 01 01 -1 59.630     42595 36.29400 -120.35500   7.050  0.00   7   4   0.20   1   3     0     0       0   0.800   0.200  99.000  99.000  re 3d
1970 01 01 00 60 60.000       900 36.00000 -117.00000  -1.250 -0.60   7   4   0.20   1   3     0     0       0  99.000   0.000  99.000  99.000  le xx
"""
GC2025 = """\
1970 01 01 00 00 01.000   3301565  33.25271 -115.96758   7.848  2.26   21942       7    1598   130  1824  1564  0.40  0.39   0.109   0.571   0.015    33.25320 -115.96768   6.192 le h gc 48
1970 01 01 00 00 02.000   3301566  33.25271 -115.96758   7.848  0.00       7     310  70.200   2.300   5.100   0.220 le 1d
1970 01 01 00 00 03.000   3301567  33.25271 -115.96758   7.848  1.10       7     310  70.200   2.300   5.100   0.220 ex 3d
"""
QTM = """\
YEAR MONTH DAY HOUR MINUTE SECOND EVENTID LATITUDE LONGITUDE DEPTH MAGNITUDE MAGP5 MAGP95 TEMPLATEID STACKCC MAD RELOCATED?
1970 01 01 00 04 12.531           10 33.26719 -116.28997 11.567  0.78  0.59  0.90     37614600  0.348  0.026 1
1970 01 01 00 04 12.531            9 33.45944 -116.58639 10.438 -1.37 -1.27 -1.48     10310729  0.515  0.018 0
1970 01 01 00 00 01.000     14607652 32.27350 -115.29400 13.990  0.00 -9.00 -9.00     14607652  1.000  0.018 1
"""
COMCAT = """\
time,latitude,longitude,depth,mag,magType,nst,gap,dmin,rms,net,id,updated,place,type,horizontalError,depthError,magError,magNst,status,locationSource,magSource
1970-01-01T00:00:02.000Z,12.353,95.192,20,5.1,mb,,,,,us,usb,2026-01-07T19:23:29.090Z,"276 km ENE of Port Blair, India",earthquake,,,,,reviewed,us,us
1970-01-01T00:00:01.200Z,-17.123456789,-179.9997,33.0004,4.349999904632568,Md,,,,,us,usa,2026-01-07T19:23:29.090Z,Fiji region,earthquake,,,,,automatic,us,us
1970-01-01T00:00:03.000Z,0,180,0,4,mb_lg,,,,,us,usc,2026-01-07T19:23:29.090Z,,earthquake,,,,,reviewed,us,us
"""
GEONET_FIELDS = ("publicid,eventtype,origintime,modificationtime,longitude,latitude,magnitude,depth,magnitudetype,depthtype,evaluationmethod,"
                 "evaluationstatus,evaluationmode,earthmodel,usedphasecount,usedstationcount,magnitudestationcount,minimumdistance,"
                 "azimuthalgap,originerror,magnitudeuncertainty\n")


def geonet(identifier, second, kind, longitude, magnitude, mode):
    return f"{identifier},{kind},1970-01-01T00:00:{second:02}.500Z,,{longitude},-41.5,{magnitude},27.9076,ML,,GROPE,reviewed,{mode},nz1dr,1,1,1,1,1,1,1\n"


def square(west, south, east, north):
    return [[west, south], [east, south], [east, north], [west, north], [west, south]]


def feature(shape, **properties):
    return {"type": "Feature", "properties": properties, "geometry": {"type": "Polygon", "coordinates": shape}}


# A map of three countries: one with two states and a part outside them, one that touches it and has no states, and one far away.
WORLD = [feature([square(170, -45, 180, -35)], ISO_A3="NZL", ADM0_A3="NZL", ADMIN="New Zealand", NAME_EN="New Zealand", NAME_ES="Nueva Zelanda",
                 LABEL_X=172.7, LABEL_Y=-39.7, MIN_LABEL=2),
         feature([square(160, -45, 170, -35)], ISO_A3="-99", ADM0_A3="WST", ADMIN="West Land", NAME_EN="West Land", NAME_ES="Tierra del Oeste",
                 LABEL_X=165, LABEL_Y=-40, MIN_LABEL=4),
         feature([square(-125, 30, -110, 40)], ISO_A3="USA", ADM0_A3="USA", ADMIN="United States of America", NAME_EN="United States of America",
                 NAME_ES="Estados Unidos", LABEL_X=-97, LABEL_Y=39, MIN_LABEL=1.7)]
STATES = {"NZL": [feature([square(170, -45, 176, -40)], admin1_id="NZL-1", country_id="NZL", label_en="South", label_es="Sur", source_iso_3166_2="NZ-S",
                          source_type="Region", bounds=[[-45, 170], [-40, 176]]),
                  feature([square(176, -45, 179, -40)], admin1_id="NZL-2", country_id="NZL", label_en="East", label_es="Este", source_iso_3166_2="NZ-E",
                          source_type="Region", bounds=[[-45, 176], [-40, 179]])]}


def small_map(folder):
    """Writes the files of regions of that map in a folder, which becomes the one of the script."""
    Path(folder, "states").mkdir()
    with mock.patch.object(builder, "OUT", Path(folder)), mock.patch.object(builder.regions, "world", lambda: WORLD):
        states = {key: (builder.write(f"states/{key}.json.gz", builder.states_file(features)), features) for key, features in STATES.items()}
        return builder.write("regions.json.gz", builder.world_regions(states))


def others(key, *texts):
    """The columns beside the first ones, by name, with the texts and numbers that they stand for."""
    with (tempfile.TemporaryDirectory() as out, tempfile.TemporaryDirectory() as sources, mock.patch.object(builder, "OUT", Path(out)),
          mock.patch.object(builder, "PACKED", Path(sources)), mock.patch.object(builder.regions, "world", lambda: WORLD)):
        small_map(out)
        (Path(sources) / key).mkdir()
        (Path(sources) / key / "manifest.json").write_text(json.dumps({"files": [{"file": f"file {k}"} for k in range(len(texts))]}))
        rows = builder.ordered(key, texts)
        columns, data, places = builder.more(key, rows, builder.encode(key, rows)[1])
        lists = json.loads(gzip.decompress((Path(out) / "regions.json.gz").read_bytes()))
    n, at, result = len(rows), 0, {}
    codes = {"country": [land["id"] for land in lists["countries"]] + ["boundary", "outside"],
             "state": [state["id"] for state in lists["states"]] + ["boundary", "outside", "unavailable"]}
    for column in columns:
        name, size = column["name"], 4 if "scale" in column else 2 if column["name"] == "state" else 1
        values = [int.from_bytes(bytes(data[at + k * n + row] for k in range(size)), "little", signed=size == 4) for row in range(n)]
        at += size * n
        if size == 4:
            result[name] = [None if value == builder.NOT_GIVEN else value / column["scale"] for value in values]
            assert column["given"] == n - result[name].count(None)
        else:
            names = codes.get(name) or [value if name == "file" else value[0] for value in column["values"]]
            result[name] = [names[value] for value in values]
            if name not in codes and name != "file":
                assert [[value, result[name].count(value)] for value in names] == column["values"]
    assert at == len(data)
    return result, places


def events(key, *texts):
    """What a reader of the published layout sees: the columns are decoded here without the script."""
    first, data, ids = builder.encode(key, builder.ordered(key, texts))
    ids = ids.decode("ascii").split("\n")
    n = len(ids) - 1
    values = [[value["code"] for value in entry["values"]] for entry in builder.CATALOGUES[key]["fields"]]
    result = []
    for row in range(n):
        numbers = [int.from_bytes(bytes(data[(4 * column + byte) * n + row] for byte in range(4)), "little", signed=column > 0)
                   for column in range(5)]
        first += numbers[0]
        result.append((ids[row], first, *numbers[1:], *(values[k][data[(20 + k) * n + row]] for k in range(2))))
    return result


class FormatTests(unittest.TestCase):
    def test_relocated_files_with_unusual_minutes_and_unassigned_magnitudes(self):
        self.assertEqual(events("scsn-hs2011", HS2011), [
            ("42595", 3_599_630, 3_629_400, -12_035_500, 7050, builder.NO_MAGNITUDE, "3d", "re"),
            ("900", 3_660_000, 3_600_000, -11_700_000, -1250, -60, "xx", "le"),
            ("3301565", 15_196_002, 3_325_524, -11_596_763, 5664, 226, "ct", "le")])
        self.assertEqual([event[4:] for event in events("scsn-gc2025", GC2025)], [
            (7848, 226, "gc", "le"), (7848, builder.NO_MAGNITUDE, "1d", "le"), (7848, 110, "3d", "ex")])

    def test_template_matching_orders_by_number_and_separates_network_events(self):
        self.assertEqual(events("scedc-qtm", QTM), [
            ("14607652", 1000, 3_227_350, -11_529_400, 13_990, 0, "1", "network"),
            ("9", 252_531, 3_345_944, -11_658_639, 10_438, -137, "0", "template"),
            ("10", 252_531, 3_326_719, -11_628_997, 11_567, 78, "1", "template")])

    def test_comcat_rounds_and_groups_magnitude_types(self):
        self.assertEqual(events("comcat-global", COMCAT), [
            ("usa", 1200, -171_234_568, -1_799_997_000, 33_000, 43_500, "md", "automatic"),
            ("usb", 2000, 123_530_000, 951_920_000, 20_000, 51_000, "mb", "reviewed"),
            ("usc", 3000, 0, 1_800_000_000, 0, 40_000, "other", "reviewed")])

    def test_geonet_keeps_every_type_once_and_moves_longitudes(self):
        one = GEONET_FIELDS + geonet("b", 2, "quarry blast", 182.5, -9.0, "") + geonet("a", 2, "", 175.56, 0.0, "manual")
        two = GEONET_FIELDS + geonet("a", 2, "", 175.56, 0.0, "manual") + geonet("c", 1, "landslide", 180, 1.89104, "automatic")
        self.assertEqual([(event[0], event[1], *event[3:]) for event in events("geonet-nz", one, two)], [
            ("c", 1500, 1_800_000_000, 27_908, 18_910, "other", "automatic"),
            ("a", 2500, 1_755_600_000, 27_908, builder.NO_MAGNITUDE, "", "manual"),
            ("b", 2500, -1_775_000_000, 27_908, builder.NO_MAGNITUDE, "quarry blast", "")])
        kinds = builder.CATALOGUES["geonet-nz"]["fields"][0]["values"]
        self.assertEqual([kind["code"] for kind in kinds if "off" not in kind], ["earthquake", ""])

    def test_errors_and_types_that_the_relocated_files_do_not_give(self):
        columns, places = others("scsn-hs2011", HS2011)
        self.assertEqual(columns, {"country": ["USA"] * 3, "state": ["unavailable"] * 3, "file": ["file 0"] * 3,
                                   "horizontal_error": [0.8, None, 0.3], "depth_error": [0.2, None, 0.8]})
        self.assertIsNone(places)
        columns, _ = others("scsn-gc2025", GC2025.replace("5.100   0.220 ex", "-1.000   0.220 ex"))
        self.assertEqual([columns[name] for name in ("magnitude_type", "horizontal_error", "depth_error")],
                         [["h", "", ""], [0.109, 2.3, 2.3], [0.571, 5.1, None]])
        self.assertEqual(list(others("scedc-qtm", QTM)[0]), ["country", "state", "file"])

    def test_comcat_keeps_literal_types_sources_errors_and_places(self):
        text = COMCAT.replace("earthquake,,,,,reviewed,us,us", "earthquake,7.61,-1,0.0345,,reviewed,us,gcmt", 1)
        columns, (description, places) = others("comcat-global", text)
        self.assertEqual({name: values for name, values in columns.items() if name not in ("country", "state", "file")}, {
            "magnitude_type": ["Md", "mb", "mb_lg"], "network": ["us"] * 3, "location_source": ["us"] * 3, "magnitude_source": ["us", "gcmt", "us"],
            "horizontal_error": [None, 7.61, None], "depth_error": [None, None, None], "magnitude_error": [None, 0.034, None]})
        self.assertEqual(columns["country"], ["outside"] * 3)
        names, rest = places[:description["names_bytes"]].decode().split("\n"), places[description["names_bytes"]:]
        read = [(names[rest[row] + 256 * rest[3 + row]], rest[6 + row] + 256 * rest[9 + row], description["directions"][rest[12 + row]]) for row in range(3)]
        self.assertEqual((read, description["references"]), ([("Fiji region", 0, ""), ("Port Blair, India", 276, "ENE"), ("", 0, "")], 3))
        for value in ("03 km S of Here", "12345 km S of Here", "3 km S of ", "3 kilometres S of Here", "3 km s of Here", "Here, 3 km S of There"):
            description, places = builder.places_file([value])
            self.assertEqual((places[:description["names_bytes"]].decode(), description["directions"]), (value + "\n", [""]), "kept as it is")
        with self.assertRaisesRegex(ValueError, "line break"):
            builder.places_file(["one\ntwo"])

    def test_country_and_state_of_an_event(self):
        """In each state, on their border, in the country outside them, on the border of two countries, in one without states, and at sea."""
        points = [173, 177.5, 176, 179.5, 170, 165, -170]
        text = GEONET_FIELDS + "".join(geonet(f"e{k}", k, "earthquake", longitude, 2.5, "manual") for k, longitude in enumerate(points))
        columns, _ = others("geonet-nz", text)
        self.assertEqual(list(zip(columns["country"], columns["state"])), [
            ("NZL", "NZL-1"), ("NZL", "NZL-2"), ("NZL", "boundary"), ("NZL", "outside"), ("boundary", "boundary"), ("NE_west-land", "unavailable"),
            ("outside", "outside")])
        self.assertEqual((columns["magnitude_error"], columns["evaluation_method"]), ([1.0] * 7, ["GROPE"] * 7))


def packed(folder, rows):
    """The two documents that the script reads beside the packed files of a catalogue."""
    source = Path(folder) / "geonet-nz"
    source.mkdir()
    (source / "README.md").write_text(f"# Title\n\n{rows} records of a test.\n\n## Citation\n\n- Author (2026)\n  Title.\n- Other\n")
    (source / "manifest.json").write_text('{"provider": "Provider", "files": [{"file": "one.csv"}]}')
    return mock.patch.object(builder, "PACKED", Path(folder))


class DescriptionTests(unittest.TestCase):
    def describe(self, rows, magnitudes, example):
        text = GEONET_FIELDS + "".join(geonet(f"e{i}", i, "earthquake" if m < 8 else "explosion", 179 + i / 2, m, "manual")
                                       for i, m in enumerate(magnitudes))
        with tempfile.TemporaryDirectory() as folder:
            with packed(folder, rows), mock.patch.dict(builder.CATALOGUES["geonet-nz"], examples=[example]):
                return builder.describe("geonet-nz", *builder.encode("geonet-nz", builder.ordered("geonet-nz", [text])))

    def test_ranges_counts_and_example(self):
        entry = self.describe("4", [9, 2.5, 6.1, 1.9], ("Name", "Nombre", "e2", "1970-01-01", "1970-01-01", [-42, 178, -41, 180], 2))
        self.assertEqual((entry["events"], entry["first_ms"], entry["last_ms"], entry["magnitude"]), (4, 500, 3500, [1.9, 9]))
        self.assertEqual(entry["box"], [-41.5, 179, -41.5, 180.5])
        self.assertEqual([value["events"] for value in entry["fields"][0]["values"]], [3, 0, 0, 0, 0, 0, 1, 0])
        self.assertEqual((entry["examples"][0]["events"], entry["examples"][0]["largest"]), (2, 6.1))
        self.assertEqual((entry["provider"], entry["citation"]), ("Provider", ["Author (2026) Title.", "Other"]))

    def test_an_example_must_name_the_only_largest_event_and_the_rows_must_be_complete(self):
        example = ("Name", "Nombre", "e1", "1970-01-01", "1970-01-01", [-42, 178, -41, 180], 2)
        with self.assertRaisesRegex(ValueError, "not the largest"):
            self.describe("2", [6.2, 6.1], example)
        with self.assertRaisesRegex(ValueError, "not the largest"):
            self.describe("2", [6.1, 6.1], ("Name", "Nombre", "e0", *example[3:]))   # e0 comes first, but it is not alone
        with self.assertRaisesRegex(ValueError, "rows differ"):
            self.describe("3", [2.5, 6.1], example)


class FilesTests(unittest.TestCase):
    def test_verification_rejects_every_difference(self):
        """One catalogue of two events; the workflow verifies the five published ones with --verify-only."""
        def source(depth):
            text = GEONET_FIELDS + geonet("a", 1, "earthquake", 175, 2.5, "manual") + geonet("b", 2, "earthquake", 176, 6.1, "manual")
            return mock.patch.object(builder, "packed_texts", lambda key: [text.replace("27.9076", depth)])

        def rejected(message):
            with self.assertRaisesRegex(ValueError, message):
                builder.verify()

        spec = {**builder.CATALOGUES["geonet-nz"], "examples": []}
        with (tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as out, packed(folder, "2"), source("12"),
              mock.patch.object(builder, "OUT", Path(out)), mock.patch.dict(builder.CATALOGUES, {"geonet-nz": spec}, clear=True),
              mock.patch.object(builder.regions, "world", lambda: WORLD), mock.patch.object(builder.regions.admin1, "SOURCE", Path(folder) / "none"),
              mock.patch.object(builder.concurrent.futures, "ProcessPoolExecutor", ThreadPoolExecutor)):
            manifest, lists = Path(out) / "manifest.json", small_map(out)
            with redirect_stdout(io.StringIO()):
                right = json.dumps({"world": builder.write("world.json.gz", builder.land()), "regions": lists, "catalogues": [builder.build("geonet-nz")]})
            manifest.write_text(right)
            self.assertEqual({name: value for name, value in builder.verify().items() if name != "outlines_of_states"},
                             {"catalogues": 1, "events": 2, "countries_with_states": 1})
            self.assertEqual((Path(out) / "world.json.gz").read_bytes()[4:8], bytes(4), "the date of the build is not in the file")
            with source("13"):
                rejected("derived from the packed source")
            manifest.write_text(right.replace("GeoNet earthquake catalogue", "Other name"))
            rejected("manifest differs from the contents")
            manifest.write_text(right.replace('"given": 2', '"given": 1'))
            rejected("other columns differ")
            manifest.write_text(right)
            with mock.patch.object(builder.regions, "world", lambda: WORLD[:2]):
                rejected("land outlines differ")
            Path(out, "states").rename(Path(folder) / "before")
            with mock.patch.dict(STATES["NZL"][0]["properties"], label_en="Another"):
                other = small_map(out)
            rejected("regions.json.gz differs from the manifest")
            manifest.write_text(json.dumps({**json.loads(right), "regions": other}))
            self.assertEqual(builder.verify()["events"], 2, "the names of the states are those of their outlines")
            builder.write("world.json.gz", b"[]")
            rejected("world.json.gz differs from the manifest")
            builder.write("other.gz", b"")
            rejected("do not name the same files")

    def test_land_outlines_are_those_of_the_other_map(self):
        world = json.loads(gzip.decompress((builder.OUT / "world.json.gz").read_bytes()))["countries"]
        outlines = {country["name"]: country["rings"] for country in world}
        self.assertEqual((len(world), len(outlines)), (242, 242))
        for feature in json.loads((ROOT / "system/dist/data/basemap.geojson").read_text(encoding="utf-8"))["features"]:
            shape = feature["geometry"]
            polygons = shape["coordinates"] if shape["type"] == "MultiPolygon" else [shape["coordinates"]]
            self.assertEqual(outlines[feature["properties"]["NAME_EN"]],
                             [[[round(x, 3), round(y, 3)] for x, y in ring] for polygon in polygons for ring in polygon])

    def test_terms_are_those_of_each_readme_in_both_languages(self):
        about_the_copy = {"The unmodified copy is kept here, with its source and citation, so that the analysis can be repeated.",
                          "The files are unchanged apart from the lossless compression."}
        address = re.compile(r"https://[^\s();]+[^\s();.]")
        for entry in json.loads((builder.OUT / "manifest.json").read_text(encoding="utf-8"))["catalogues"]:
            key = entry["key"]
            text = (ROOT / f"research-data/catalogs/{key}/README.md").read_text(encoding="utf-8")
            text = " ".join(text.split("## Terms")[1].split("## Citation")[0].replace("`", "").split())
            text = re.sub(r"\(\[(.*?)\]\((.*?)\)\)", r"(\1: \2)", text)
            text = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1 (\2)", text)
            for sentence in set(re.split(r"(?<=\.) (?=[A-Z])", text)) - about_the_copy:
                self.assertIn(sentence, entry["terms"]["en"], key)
            self.assertEqual(address.findall(text), address.findall(entry["terms"]["es"]), key)
        self.assertTrue(entry["terms"]["es"].endswith(text[text.index("We acknowledge"):]))   # GeoNet, the last one


if __name__ == "__main__":
    unittest.main()
