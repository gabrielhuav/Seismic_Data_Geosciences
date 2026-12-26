"""Added after the freeze (section 9 of the protocol): the limits again in the stricter version of the catalogue of template matching.

    python strict_detections.py --out ../results/added

The study uses the complete version of QTM, whose detections pass 9.5 times the median absolute deviation (MAD) of the stacked correlation. Its data
centre also gives a version with the detections of highest confidence, those that pass 12 times the MAD, and Moutote et al. (2021) use that one because
they saw bursts of false detections in the complete one. The file gives the correlation and the MAD of every detection, so the stricter version is a
selection of its rows. Everything else is as in ``run.py limits``, with the background chosen for the complete version."""
import argparse
import json
import lzma
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402

SOURCE = common.REPO / "research-data" / "catalogs" / "scedc-qtm" / "qtm_final_9.5dev.hypo.xz"
NAME, FLOOR, THRESHOLD = "scedc-qtm", 1.5, 12.0


def read(path):
    """Time (µs), latitude, longitude, magnitude and correlation over MAD of every row, in order of time."""
    with lzma.open(path, "rt", encoding="ascii") as handle:
        header = handle.readline().split()
        assert header[7:9] == ["LATITUDE", "LONGITUDE"] and header[10] == "MAGNITUDE" and header[14:16] == ["STACKCC", "MAD"]
        year, month, day, hour, minute, second, *rest = np.loadtxt(handle, usecols=(0, 1, 2, 3, 4, 5, 7, 8, 10, 14, 15), unpack=True)
    days = ((year - 1970) * 12 + month - 1).astype("datetime64[M]").astype("datetime64[D]").astype(np.int64) + day.astype(np.int64) - 1
    t = (days * 86400 + hour.astype(np.int64) * 3600 + minute.astype(np.int64) * 60) * 10 ** 6 + np.rint(second * 1e6).astype(np.int64)
    latitude, longitude, magnitude, correlation, deviation = rest
    order = np.argsort(t, kind="stable")
    return tuple(x[order] for x in (t, latitude, longitude, magnitude, correlation / deviation))


def select(t, latitude, longitude, magnitude, ratio, threshold):
    """As ``common.load``: events from the smallest magnitude on, and of those with one epicentre the largest one."""
    keep = (magnitude >= FLOOR - 1e-9) & (ratio >= threshold)
    t, latitude, longitude, magnitude = (x[keep] for x in (t, latitude, longitude, magnitude))
    single = ~common.repeats(latitude, longitude, magnitude)
    return common.catalogue(*(x[single] for x in (t, latitude, longitude, magnitude)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results = PACKAGE / "results"
    rows, usual = read(SOURCE), common.load(NAME, FLOOR)
    same = select(*rows, 0.0)
    assert len(same.m) == len(usual.m) and np.array_equal(same.day, usual.day) and np.array_equal(same.place, usual.place)      # the same reading as the study
    smoothing = common.chosen(NAME, results)
    events = common.smoothed(select(*rows, THRESHOLD), smoothing)
    card = common.on_card(events)
    reference = common.fit(card, events)
    body = {"catalogue": NAME, "smallest_magnitude": FLOOR, "threshold_in_MAD": THRESHOLD, "background": smoothing, "events": len(events.m),
            "events_of_the_complete_version": len(usual.m), "rows_that_pass": int((rows[4] >= THRESHOLD).sum()), "complete": run.parts(reference), "limits": {}}
    for label in common.LATER:
        body["limits"][label] = run.cut(card, events, common.limits(events)[label], reference)[1]
        known = json.loads((results / "limits" / f"{NAME}-{FLOOR}" / f"{label}.json").read_text(encoding="utf-8"))
        run.say(label, round(body["limits"][label]["change_percent"], 2), "complete version:", round(known["change_percent"], 2))
    card.close()
    common.write_json(options.out / "strict_detections.json", {**body, **common.stamp()})
    run.say(len(events.m), "of", len(usual.m), "events; background share", round(100 * reference["share"].mean(), 2), "%")


if __name__ == "__main__":
    main()
