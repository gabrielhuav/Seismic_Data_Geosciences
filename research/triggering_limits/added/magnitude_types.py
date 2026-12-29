"""Types of magnitude in ComCat and GeoNet, for the events from the main magnitude threshold on and down to 70 km (added on 28 December 2026, every result known).

    python magnitude_types.py [--out FILE]

It reads the catalogue files as the services gave them, before the rule for repeated epicentres. No fit uses the types."""
import argparse
import collections
import csv
import io
import json
import lzma
import pathlib
import time

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
COLUMNS = {"comcat-global": (5.0, "time", "mag", "magType"), "geonet-nz": (3.0, "origintime", "magnitude", "magnitudetype")}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, default=PACKAGE / "results" / "added" / "magnitude_types.json")
    out, body = parser.parse_args().out, {}
    for name, (floor, when, size, kind) in COLUMNS.items():
        years = collections.defaultdict(collections.Counter)
        for path in sorted((PACKAGE.parent.parent / "research-data" / "catalogs" / name).glob("*.csv.xz")):
            with lzma.open(path) as raw:
                for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8")):
                    row = {key.strip(): value for key, value in row.items()}
                    try:
                        used = float(row[size]) >= floor - 1e-9 and float(row["depth"]) <= 70
                    except ValueError:
                        continue
                    if used:
                        years[row[when][:4]][row[kind]] += 1
        every = sum(years.values(), collections.Counter())
        body[name] = {"smallest_magnitude": floor, "events": sum(every.values()), "types": dict(every.most_common()), "by_year": {year: dict(c.most_common()) for year, c in sorted(years.items())}}
    out.write_text(json.dumps({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "catalogues": body}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print({name: (one["events"], list(one["types"].items())[:6]) for name, one in body.items()})


if __name__ == "__main__":
    main()
