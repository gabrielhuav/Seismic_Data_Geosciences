"""Seal the protocol before the evaluation, or check that nothing changed since.

    python freeze.py            write FREEZE.json (refuses to overwrite it)
    python freeze.py --check    list what differs from it

It holds the date and the SHA-256 of the protocol above its section 10, the proof, every script and test, the plans, the results on the
development data, every prepared catalogue and the two engines published earlier with this project, with their inputs. Git gives no date
here, because the commit may come later; the hashes are what counts.
"""
import argparse
import hashlib
import json
import sys
import time

from common import PACKAGE, PREPARED, REPO, code_state, environment, write_json
from published_engines import DATA, PUBLISHED_JAVASCRIPT, PUBLISHED_PYTHON

SEAL = PACKAGE / "FREEZE.json"
TEXTS = ("PROTOCOL.md", "EXACTNESS.md", "README.md", "data/CATALOGS.json")
FOLDERS = {"python": (".py",), "js": (".js",), "data": (".py",), "experiments": (".py", ".js", ".cjs", ".html", ".json"), "tests": (".py", ".cjs", ".json"),
           "results/development": (".json",)}
GROUPS = ("files", "prepared_catalogues", "engines_published_earlier")


def digest(path):
    value = hashlib.sha256()
    if path.name == "PROTOCOL.md":                             # section 10 grows after the freeze; nothing above it may change
        return hashlib.sha256(path.read_bytes().split(b"\n## 10. ")[0]).hexdigest()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def state():
    files = [PACKAGE / name for name in TEXTS]
    for folder, suffixes in FOLDERS.items():
        files += sorted(p for p in (PACKAGE / folder).rglob("*") if p.suffix in suffixes)
    return {"files": {p.relative_to(PACKAGE).as_posix(): digest(p) for p in files},
            "prepared_catalogues": {p.name: digest(p) for p in sorted(PREPARED.glob("*.npz"))},
            "engines_published_earlier": {p.relative_to(REPO).as_posix(): digest(p)
                                          for p in (PUBLISHED_PYTHON, PUBLISHED_JAVASCRIPT, *sorted(DATA.glob("inputs_*.json")))}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    now = state()
    if not options.check:
        if SEAL.exists():
            sys.exit("FREEZE.json exists already; a change after freezing is recorded in section 10 of the protocol")
        if not any((PACKAGE / "experiments" / "plans").glob("*.json")):
            sys.exit("write the plans first: plans.py")
        tuned = json.loads((PACKAGE / "results" / "development" / "tuning.json").read_text(encoding="utf-8")).get("sources")
        if not tuned or any(now["files"].get(name) != value for name, value in tuned.items()):
            sys.exit("tuning.json comes from other code: run tune.py, write its choices in the code and run plans.py")
        write_json(SEAL, {"frozen_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "code": code_state(), **now, "environment": environment()})
        print("frozen:", len(now["files"]), "files and", len(now["prepared_catalogues"]), "catalogues")
        return
    sealed, clean = json.loads(SEAL.read_text(encoding="utf-8")), True
    for group in GROUPS:
        for name in sorted(set(sealed[group]) | set(now[group])):
            if sealed[group].get(name) != now[group].get(name):
                clean = False
                print("missing" if name not in now[group] else "new" if name not in sealed[group] else "changed", name)
    print("frozen", sealed["frozen_utc"], "- unchanged" if clean else "- DIFFERS")
    sys.exit(0 if clean else 1)


if __name__ == "__main__":
    main()
