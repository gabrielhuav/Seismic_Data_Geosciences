"""Compare the calibration run, or just its two summaries, with the distributed results."""
import argparse
import json
from pathlib import Path


REFERENCE = Path(__file__).resolve().parent / "results"


def read(path):
    # Clocks and machine details may change even when all fitted values agree.
    def keep_values(row):
        return {key: value for key, value in row.items() if key not in ("utc", "seconds", "environment")}

    return json.loads(path.read_text(encoding="utf-8"), object_hook=keep_values)


def compare(folder, summaries_only):
    paths = [Path("summary.json"), Path("bias.json")]
    if not summaries_only:
        expected = {file.name for file in (REFERENCE / "draws").glob("*.json")}
        actual = {file.name for file in (folder / "draws").glob("*.json")}
        if len(expected) != 200 or actual != expected:
            raise SystemExit(f"Expected 200 draws, found {len(actual)}. Missing {len(expected - actual)}, extra {len(actual - expected)}.")
        paths += [Path("draws") / name for name in sorted(expected)]
    differences = 0
    for path in paths:
        original, repeat = REFERENCE / path, folder / path
        if not repeat.is_file() or original.samefile(repeat):
            raise SystemExit(f"Need a separate output file: {repeat}")
        a, b = read(original), read(repeat)
        if a != b:
            fields = [k for k in sorted(a.keys() | b.keys()) if k not in a or k not in b or a[k] != b[k]]
            print(f"{path}: differences in {', '.join(fields)}")
            differences += 1
    if differences:
        raise SystemExit(f"{differences} files differ from the distributed values.")
    print("Both summaries agree." if summaries_only else "All 200 draw records and both summaries agree.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="folder with summary.json, bias.json and, for a full repeat, draws/")
    parser.add_argument("--summaries-only", action="store_true", help="check only the two summaries recomputed from archived draws")
    args = parser.parse_args()
    compare(args.folder, args.summaries_only)
