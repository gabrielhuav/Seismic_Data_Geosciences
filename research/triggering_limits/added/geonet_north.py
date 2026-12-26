"""Added after the freeze (section 9 of the protocol): since when does GeoNet hold the sea far north-east of New Zealand?

    python geonet_north.py --out ../results/added/geonet_north.json

old_checks.py finds that the exception of GeoNet, where old events seem to act as parents according to their magnitude, comes from the years since 2012 and from the sea north-east of the country.
An independent check pointed to its northern part. Here the events of the fit at the highest magnitude threshold are counted north and south of 34 degrees south, before and since 2012."""
import argparse
import json
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import model                                                                  # noqa: E402

NORTH, SINCE, LARGE = -34.0, 2012, 4.5

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    floor = max(common.EXTERNAL["geonet-nz"])
    events = common.load("geonet-nz", floor)
    latitude = np.degrees(np.arcsin(events.place[:, 2] / model.RADIUS_KM))
    with np.load(common.PREPARED / "geonet-nz.npz") as data:                    # the days of a catalogue count from its first event
        keep = np.isfinite(data["mag"])
        keep[keep] = data["mag"][keep] >= floor - 1e-9
        keep &= ~(data["depth"] > common.SHALLOW["geonet-nz"])
        start = data["t_us"][keep].min()
    year = np.floor(1970 + (start / 86_400e6 + events.day) / 365.2425)
    body = {"smallest_magnitude": floor, "border": NORTH, "since": SINCE, "large": LARGE, "first year": int(year.min()), "last year": int(year.max()), "counts": {}}
    for side, inside in (("north", latitude > NORTH), ("south", latitude <= NORTH)):
        for when, during in (("before", year < SINCE), ("since", year >= SINCE)):
            m = events.magnitude[inside & during]
            body["counts"][f"{side}, {when}"] = {"events": len(m), "large": int((m >= LARGE - 1e-9).sum())}
    options.out.write_text(json.dumps(body, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(body))
