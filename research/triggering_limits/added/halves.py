"""Added after the freeze (section 9 of the protocol): the same limits in two parts of every catalogue.

    python halves.py --out ../results/added

The network, the detection and the magnitudes of a catalogue change with the years. GeoNet changed its processing system and its magnitudes at the start of 2012;
its catalogue is divided there, and the others at half of their time. Each part is fitted as a catalogue of its own, with the background chosen for the whole
one, and the laws are also judged by the last 30 % of the time of the part."""
import argparse
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
from later_ends import split                                                  # noqa: E402

LIMITS = ("100 km, matched", "300 days, matched", "1000 days, matched", "300 days, whole")
CHANGE = {"geonet-nz": "2012-01-01"}


def first_instant(name, floor):
    """Time of the first event of common.load."""
    with np.load(common.PREPARED / f"{name}.npz") as data:
        keep = np.isfinite(data["mag"]) & (data["mag"] >= floor - 1e-9)
        if name in common.SHALLOW:
            keep &= ~(data["depth"] > common.SHALLOW[name])
        return np.datetime64(int(data["t_us"][keep].min()), "us")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for name, floors in common.EXTERNAL.items():
        floor, best = common.main_of(floors), common.chosen(name, results)
        whole, start = common.load(name, floor), first_instant(name, floor)
        cut = (np.datetime64(CHANGE[name], "us") - start) / np.timedelta64(86_400_000_000, "us") if name in CHANGE else whole.span / 2
        microseconds, body = np.rint(whole.day * 86_400e6).astype(np.int64), {}
        for part, inside in (("first", whole.day < cut), ("second", whole.day >= cut)):
            events = common.smoothed(common.catalogue(microseconds[inside], whole.latitude[inside], whole.longitude[inside], whole.magnitude[inside]), best)
            card, table = common.on_card(events), common.limits(events)
            complete = common.fit(card, events)
            row = {"events": len(events.m), "days": events.span, "complete": run.parts(complete), "limits": {label: run.cut(card, events, table[label], complete)[1] for label in LIMITS}}
            card.close()
            row["later"] = split(events, best, {label: table[label] for label in LIMITS if table[label].match})
            body[part] = row
            run.say(name, part, len(events.m), round(events.span), "share", round(100 * row["complete"]["background_share"], 1), "p", round(row["complete"]["law"]["p"], 3),
                    {label: (round(r["change_percent"], 1), round(100 * r["same_origin"], 1), run.sound(r)) for label, r in row["limits"].items()},
                    "later", row["later"]["later_events"], round(row["later"]["expected_without_an_end"]),
                    {label: (round(r["gain"]), round(r["error"]), round(r["gain_by_place_and_time"])) for label, r in row["later"]["laws"].items()})
        rows[name] = {"smallest_magnitude": floor, "background": best, "day_of_the_cut": float(cut), "date_of_the_cut": str(start + np.timedelta64(int(cut * 86_400e6), "us"))[:10], **body}
    common.write_json(options.out / "halves.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
