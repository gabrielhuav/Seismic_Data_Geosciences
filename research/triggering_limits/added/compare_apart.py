"""Added after the freeze (section 9 of the protocol): the fits of the study against those of a program written apart (apart.py).

    python compare_apart.py --out ../results/added

For two development catalogues it fits the complete law and the limits of experiment E1 from the events alone. From the study it takes only the two numbers that
define the background (neighbour and least width), and then compares the background share, the pairs and the change by every limit. Two limits are left out in the
larger catalogue: with them q runs to the edge of its range in the study, and here, where q has no such edge, the first one did not end in 45 minutes."""
import argparse
import json
import pathlib
import sys

import numpy as np

import apart

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402

CATALOGUES = {"ssn-m45": (4.5, ()), "usgs-m35": (3.5, ("50 km, matched", "300 days and 50 km, matched"))}
NEVER = np.inf


def limits(magnitude):
    """The limits of common.limits, written again from the protocol."""
    lengths = lambda count: apart.wc_length(magnitude, count)                                                        # noqa: E731
    table = {f"{days} days, matched": apart.Lim(None, float(days)) for days in (30, 100, 300, 1000, 3000)}
    table.update({f"{days} days, whole": apart.Lim(None, float(days), False) for days in (300, 1000, 3000)})
    table.update({f"{km} km, matched": apart.Lim(float(km)) for km in (25, 50, 100, 200, 400)})
    table.update({f"{count} lengths, whole": apart.Lim(lengths(count), NEVER, False) for count in (50, 100, 1000)})
    table.update({"100 km, whole": apart.Lim(100.0, NEVER, False), "100 lengths, matched": apart.Lim(lengths(100)),
                  "2.5 lengths, matched": apart.Lim(np.maximum(lengths(2.5), 1.0)),
                  "34 to 200 km, twice, whole": apart.Lim(2 * (1.67 * 10 ** (0.5 * magnitude - 2) + 33.3), NEVER, False),
                  "300 days and 50 km, matched": apart.Lim(50.0, 300.0), "300 days and 100 km, matched": apart.Lim(100.0, 300.0),
                  "500 days and 120 km, whole": apart.Lim(120.0, 500.0, False)})
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results = PACKAGE / "results" / "development"
    for name, (floor, left_out) in CATALOGUES.items():
        read = lambda label: json.loads((results / "limits" / f"{name}-{floor}" / f"{label}.json").read_text(encoding="utf-8"))   # noqa: E731
        neighbour, least = common.SMOOTHINGS[common.chosen(name, results)]
        events = apart.load(name, floor, neighbour, least)
        study, whole = read("complete"), apart.fit(events)
        share = float(whole["share"].mean())
        assert events.n == study["events"], (events.n, study["events"])
        body = {"catalogue": name, "smallest_magnitude": floor, "events": events.n, "background": [neighbour, least],
                "share": {"apart": share, "study": study["background_share"]}, "law": {"apart": list(whole["law"]), "study": list(study["law"].values())},
                "left_out": list(left_out), "limits": {}}
        for label, limit in limits(events.mag).items():
            if label in left_out:
                continue
            mine, known = apart.fit(events, limit, v=whole["v"].copy(), share=whole["share"].copy()), read(label)
            assert int(mine["pairs"]) == int(known["pairs"]) or "3000 days" in label, (label, mine["pairs"], known["pairs"])
            body["limits"][label] = {"change_percent": {"apart": 100 * (float(mine["share"].mean()) / share - 1), "study": known["change_percent"]},
                                     "pairs": {"apart": int(mine["pairs"]), "study": int(known["pairs"])}, "turns": mine["turns"],
                                     "last_mean_change_of_the_shares": float(mine["change"]), "q_at_the_edge_in_the_study": "q" in known["at_the_edge_of_the_box"]}
            row = body["limits"][label]
            print(f"{name} {label:30s} {row['change_percent']['apart']:9.4f} {row['change_percent']['study']:9.4f}", flush=True)
        apart_by = {edge: max((abs(row["change_percent"]["apart"] - row["change_percent"]["study"]) for row in body["limits"].values()
                               if row["q_at_the_edge_in_the_study"] == edge), default=0.0) for edge in (False, True)}
        body["largest_difference_of_a_change"] = {"q inside its range": apart_by[False], "q at the edge": apart_by[True]}
        common.write_json(options.out / f"apart-{name}.json", {**body, **common.stamp()})
        print(name, len(body["limits"]), "limits; largest difference", body["largest_difference_of_a_change"], flush=True)


if __name__ == "__main__":
    main()
