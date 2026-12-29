"""Hashes of the plan and the programs of this folder, taken before the first draw from an external catalogue.

    python seal.py            writes SEAL.json, never over another one
    python seal.py --check    compares

It is a local seal: its date is that of the clock of this computer and proves no order to a third party."""
import hashlib
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
PACKAGE = HERE.parent
FILES = [HERE / "PLAN.md", HERE / "two_laws.py", HERE / "scores.py", HERE / "summary.py", HERE / "seal.py", HERE / "test_two_laws.py",
         *(PACKAGE / "added" / f"{name}.py" for name in ("control_local", "control_patches", "other_models")),
         *sorted((PACKAGE / "python").glob("*.py")), PACKAGE / "experiments" / "common.py", PACKAGE / "experiments" / "run.py"]


def state():
    return {path.relative_to(PACKAGE).as_posix(): hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for path in FILES}


def check():
    path = HERE / "SEAL.json"
    if not path.exists():
        raise SystemExit("the plan is not sealed: external catalogues stay closed")
    kept, now = json.loads(path.read_text(encoding="utf-8")), state()
    changed = [name for name in now if now[name] != kept["sha256"].get(name)]
    if changed:
        raise SystemExit(f"not the sealed files: {changed}")
    return kept


if __name__ == "__main__":
    if "--check" in sys.argv:
        print("sealed", check()["utc"], "- unchanged")
    elif (HERE / "SEAL.json").exists():
        sys.exit("SEAL.json exists already")
    else:
        (HERE / "SEAL.json").write_text(json.dumps({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sha256": state()}, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("sealed", len(FILES), "files")
