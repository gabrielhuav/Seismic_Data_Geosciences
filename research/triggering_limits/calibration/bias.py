"""Errors of the background share with the smoothing chosen in each catalogue.   python bias.py --draws DIR --summary FILE.json --out FILE.json

Written after the draws, outside the seal. In the sealed summary.py, bias() stores the list of smoothings under the key "chosen", where it had stored the errors with the
smoothing chosen: summary.json has only the list there. No draw, count, score or interval is touched. This program repeats that part with the same formulas and keeps both. It stops unless
everything else that it recalculates is equal to summary.json."""
import argparse
import json
import pathlib

import summary


def errors(bodies, which):
    rows = [body["fits"].get(which, body["fits"]["chosen"]) for body in bodies if "failed" not in body]
    rows = [row for row in rows if row["complete"]["sound"] and row[summary.PRIMARY]["sound"]]
    described, limited = summary.described, summary.PRIMARY
    return {"catalogues": len(rows), "error_of_the_complete_fit_percent": described([row["complete"]["error_percent"] for row in rows]),
            "error_of_the_limited_fit_percent": described([row[limited]["error_percent"] for row in rows]),
            "change_by_the_limit_percent": described([row[limited]["change_percent"] for row in rows]),
            "right_origin_complete": described([row["complete"]["right_origin"] for row in rows]), "right_origin_limited": described([row[limited]["right_origin"] for row in rows])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=pathlib.Path, required=True)
    parser.add_argument("--summary", type=pathlib.Path, help="summary.py output for these draws (default: summary.json beside the draws folder)")
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    reference = options.summary or options.draws.parent / "summary.json"
    if options.out.resolve() == reference.resolve():
        parser.error("--out would overwrite the input summary")
    expected = json.loads(reference.read_text(encoding="utf-8"))["catalogues"]
    result = {}
    for name in summary.NAMES:
        for law in summary.LAWS:
            files = sorted(options.draws.glob(f"{name}, {law}, *.json"), key=lambda path: int(path.stem.split(", ")[-1]))
            bodies = [json.loads(path.read_text(encoding="utf-8")) for path in files]
            row = {which: errors(bodies, which) for which in ("chosen", "right")}
            row["smoothings_chosen"] = [body["chosen"] for body in bodies if "failed" not in body]
            row["smoothing_of_the_source_chosen"] = sum(body["chosen"] == body["right"] for body in bodies if "failed" not in body)
            old = expected[name]["laws"][law]["bias"]
            if (old["right"], old["chosen"], old["smoothing_of_the_source_chosen"]) != (row["right"], row["smoothings_chosen"], row["smoothing_of_the_source_chosen"]):
                raise SystemExit(f"{name}, {law}: differs from {reference}")
            result.setdefault(name, {})[law] = row
    options.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
