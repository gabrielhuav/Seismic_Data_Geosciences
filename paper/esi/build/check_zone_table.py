"""Independently read back the geographical refits in Online Resource 5.

Run with the path to ESM_5.docx after build_all.py. Read smoothing widths and
neighbour counts from the numerical model, never from a shortened label.
"""
import argparse
import json
from pathlib import Path
import sys

from docx import Document


MODEL = Path(__file__).resolve().parents[3] / "research" / "triggering_limits"


def score(result):
    value, error = result["total"], result["dispersion"]
    mark = "*" if value < -2 * error else ""
    if value > 2 * error or (result["position"] == "below") != bool(mark):
        raise ValueError("Unexpected band position")
    return f"{value:+.0f}±{error:.0f}{mark}".replace("-", "−")


def selections(a):
    f = a["refits"]
    yield "HS, all", a["catalogues"]["scsn-hs2011"]
    yield "HS, local", a["regional_control"]
    yield "HS, 30 km", f["hector_30"]
    for radius in (20, 30, 40):
        yield f"Local, {radius} km", f[f"local_hector_{radius}"]
    yield "HS, north", a["hs_north"]
    yield "Local, north", f["local_north"]
    yield "HS, N, 30 km", f["hector_30_north"]
    for radius in (20, 30, 40):
        yield f"Local, N, {radius} km", f[f"local_hector_{radius}_north"]
    yield "GC, north", f["gc_north"]
    yield "NZ, Darfield", f["darfield"]
    yield "NZ, rounded", a["darfield_rounded"]
    for k, label in {"scsn-hs2011": "HS", "scsn-gc2025": "GC", "scedc-qtm": "QTM",
                     "comcat-global": "ComCat", "geonet-nz": "NZ"}.items():
        yield label + ", five", a["whole_sample_refits"][k]


def rows(archive):
    for label, row in selections(archive):
        yield label, row
        if "original_smoothing" in row:
            yield label + ", fixed", {**row, **row["original_smoothing"]}
    for n, draw in enumerate(archive["random_controls"], 1):
        if draw["draw"] != n:
            raise ValueError("Random draws out of order")
        yield f"Local, draw {n}", draw


def check(document):
    sys.path.insert(0, str(MODEL / "experiments"))
    from common import SMOOTHINGS

    source = MODEL / "results" / "added" / "zone_sensitivity.json"
    original = list(rows(json.loads(source.read_text(encoding="utf-8"))))
    header = ["Selection", "Total", "Later", "k/h", "G (n)", "S (n)", "F (n)", "G (t)", "S (t)", "F (t)"]
    rendered, = (table for table in Document(document).tables if
                 [cell.text for cell in table.rows[0].cells] == header)
    if len(rendered.rows) != 1 + len(original) or len(original) < 32:
        raise ValueError("Unexpected number of geographic comparisons")
    for row, (name, record) in zip(rendered.rows[1:], original):
        label, *cells = [c.text for c in row.cells]
        actual = ["".join(t.split()).replace(",", "") for t in cells]
        neighbours, width = SMOOTHINGS[record["smoothing"]]
        expected = [str(record["events"]), str(record["later_events"]), f"{neighbours}/{width:g}",
                    *(score(record[metric]) for metric in "GSF"),
                    *(score(record["equal_duration"][metric]) for metric in "GSF")]
        if name != " ".join(label.split()) or actual != expected:
            raise ValueError(f"{label}: found {actual}, expected {name} with {expected}")
    print(f"Verified {len(original)} selections and smoothing parameters and {6*len(original)} scores, dispersions and positions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path)
    check(parser.parse_args().document)
