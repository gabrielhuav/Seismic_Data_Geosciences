"""Names of the countries and first-level subdivisions in the languages of the site that have a file of their own. Standard library only.

English and Spanish are in the indexes of the catalogues. For French, Natural Earth has a name for every country and for all the subdivisions but seven.
Some of its names are only the end of a phrase («de Homs», «d'Anvers») or belong to another place: they are corrected here.

    python scripts/build_place_names.py            writes system/dist/lang/fr-places.json
    python scripts/build_place_names.py --review   also lists the names that were changed
    python scripts/build_place_names.py --check    only compares the file with the source
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts")]
import build_admin1_index as admin1
import large_catalogue_regions as regions

OUTPUT = ROOT / "system/dist/lang/fr-places.json"
# The usual short names instead of the formal ones, and names that the source cuts or gives to another place.
CORRECTED = {"CHN": "Chine", "NE_indian-ocean-territories": "Territoires extérieurs australiens de l’océan Indien",
             "ARE-344": "Fujaïrah", "ARE-347": "Sayh Mudayrah", "BIH-2224": "Livno", "BRA-599": "District fédéral", "EGY-1533": "Le Caire",
             "ETH-3129": "Nations, nationalités et peuples du Sud", "HKG-5155": "Siu Ma Shan", "LAO-3283": "Préfecture de Vientiane",
             "MLT-5946": "Żebbuġ (Gozo)", "MLT-5982": "Victoria", "PNG-1256": "Oro", "RUS-2613": "Oblast autonome juif", "SAU-888": "La Mecque",
             "SYR-5261": "Al-Samadania occidentale", "TJK-368": "Districts de subordination républicaine"}
# The subdivisions that have no name in the source, as the indexes say in English and Spanish.
UNNAMED = {"Unnamed subdivision (Natural Earth)": "Subdivision sans nom (Natural Earth)", "Unnamed minor islands (Natural Earth)": "Petites îles sans nom (Natural Earth)"}
REST_OF_A_PHRASE = re.compile(r"^(?:londonien )?(?:du |de la |des |de |d’|la |l’)")


def written(name, subdivision=False):
    """The name with the French apostrophe, without the article or preposition that a subdivision may begin with, and with a capital."""
    name = name.strip().replace("'", "’")
    if subdivision:
        name = REST_OF_A_PHRASE.sub("", name)
    return name[0].upper() + name[1:]


def names():
    countries = [(regions.country.region_identity(f["properties"])["id"], f["properties"]) for f in regions.world()]
    units = [f["properties"] for f in admin1.source_data()["features"]]
    owners = {p["ADM0_A3"] for _, p in countries}
    given = {key: p["NAME_FR"] for key, p in countries}
    result = {key: written(name) for key, name in given.items()}
    for p in units:
        if p["adm0_a3"] in owners:
            unit = admin1.region_properties(p)
            key, name = unit["admin1_id"], p.get("name_fr")
            given[key] = name
            result[key] = written(name, True) if name else UNNAMED[unit["label_en"]]
    if set(CORRECTED) - set(result):
        sys.exit(f"Corrected names of places that the source does not have: {sorted(set(CORRECTED) - set(result))}")
    return dict(sorted({**result, **CORRECTED}.items())), given


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--check", action="store_true")
    options, (result, given) = parser.parse_args(), names()
    data = (json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
    if options.check:
        if OUTPUT.read_bytes() != data:
            sys.exit("The names differ from those of the source")
    else:
        OUTPUT.parent.mkdir(exist_ok=True)
        OUTPUT.write_bytes(data)
    print(f"{len(result)} names, {len(data)} bytes")
    if options.review:
        for key, name in result.items():
            if name != (given.get(key) or "").replace("'", "’"):
                print(key, given.get(key), "->", name)


if __name__ == "__main__":
    main()
