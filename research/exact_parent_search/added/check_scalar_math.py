"""Inspect freshly compiled CPU kernels for the actual use of SVML.

This checks the Numba kernels on the current machine, not the accuracy of
the library or the NumPy operations that prepare the input. No timing.
"""
import argparse
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE / "experiments"))
import common


def inspect():
    import llvmlite
    import numba
    from baselines import run, structures
    from exact_parent import arithmetic, find_parents, scan, tree

    data = common.synthetic.etas(3000, 1)
    for method in ("index", "definition", "scan"):
        find_parents(*data, method=method, r_min=10.0)
        find_parents(*data, method=method, r_min=10.0, threads=2, chunk=1000)
    run.find_parents("strips", *data, r_min=10.0, running=True, threads=2)
    result = dict(environment=common.environment(), code=common.code_state(),
                  llvmlite=llvmlite.__version__, USING_SVML=bool(numba.config.USING_SVML),
                  synthetic_events=len(data[0]), seed=1, kernels={})
    for dispatcher in (arithmetic.lower_table, tree.search, scan.scan_definition,
                       scan.scan_vectorised, structures.strips_search):
        name = f"{dispatcher.py_func.__module__}.{dispatcher.py_func.__name__}"
        if not dispatcher.signatures:
            raise RuntimeError(f"No compiled signature for {name}")
        rows = []
        for signature in dispatcher.signatures:
            asm = dispatcher.inspect_asm(signature)
            ir = dispatcher.inspect_llvm(signature)
            symbols = set(re.findall(r"\b__svml_\w+", asm + "\n" + ir, flags=re.I))
            scalar = set(re.findall(r"(?<!\w)_?(asin|pow)\b", asm))
            rows.append(dict(scalar_symbols=sorted(scalar), svml_symbols=sorted(symbols)))
        result["kernels"][name] = rows
    return result


def verify(record):
    expected = {"exact_parent.arithmetic.lower_table", "exact_parent.tree.search", "exact_parent.scan.scan_definition",
                "exact_parent.scan.scan_vectorised", "baselines.structures.strips_search"}
    if set(record["kernels"]) != expected or type(record["USING_SVML"]) is not bool:
        raise RuntimeError("Incomplete kernel or SVML record")
    for name, rows in record["kernels"].items():
        if not rows:
            raise RuntimeError(f"Missing signature for {name}")
        for row in rows:
            if row["svml_symbols"]:
                raise RuntimeError(f"SVML symbol in {name}: {row['svml_symbols']}")
            if row["scalar_symbols"] != ["asin", "pow"]:
                raise RuntimeError(f"Could not identify both scalar symbols in {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="write the report to a new JSON file")
    args = parser.parse_args()
    # common sets a shared cache path. Override it before importing Numba to
    # avoid loading code whose assembly is unavailable to inspect_asm.
    with TemporaryDirectory() as cache:
        os.environ["NUMBA_CACHE_DIR"] = cache
        record = inspect()
    report = json.dumps(record, indent=1) + "\n"
    print(report, end="")
    if args.out:
        with args.out.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(report)
    verify(record)
    print("Found scalar asin and pow and no SVML symbol in the five selected kernels.")


if __name__ == "__main__":
    main()
