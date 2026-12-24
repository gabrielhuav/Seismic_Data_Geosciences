"""Refresh or check the cache keys of the workspaces and languages that load their files on demand.

The graph is acyclic: component bytes -> ASSETS of the loader -> loader bytes ->
application HTML. The loader of the large catalogues also names the manifest of its
data, and that of a language its names of places. Scientific input manifests and
source observations are untouched.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "system/dist"
# Each area of the page in a folder of its own has its loader there.
LOADERS = "sequence-workbench.js", "sql-explorer.js", "lang/fr.js", *sorted(path.relative_to(DIST).as_posix() for path in DIST.glob("*/workbench.js"))


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:12]


def text(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def component(name: str) -> bytes:
    path = (DIST / name).resolve()
    if not path.is_relative_to(DIST.resolve()) or path.suffix not in {".js", ".css", ".json"}:
        raise ValueError("Invalid local component: " + name)
    return path.read_bytes()


def loader(name: str) -> bytes:
    """A loader with the current key of every file named in its ASSETS."""
    source = text(DIST / name)
    match = re.search(r"const ASSETS=(\{.*?\});", source, re.S)
    if match is None:
        raise ValueError("The dependencies are missing in " + name)
    assets = re.sub(r'"([A-Za-z0-9_./-]+\.(?:js|css|json))(?:\?v=[a-f0-9]+)?"',
                    lambda file: f'"{file[1]}?v={digest(component(file[1]))}"', match[1])
    json.loads(assets)
    return (source[:match.start(1)] + assets + source[match.end(1):]).encode("utf-8")


def expected_files() -> dict[Path, bytes]:
    planned = {DIST / name: loader(name) for name in LOADERS}

    compatibility = DIST / "sequences/index.html"
    source = text(compatibility)

    def legacy_key(match: re.Match) -> str:
        return match[1] + "?v=" + digest((compatibility.parent / match[1]).read_bytes())

    source, count = re.subn(r"([A-Za-z0-9_.-]+\.js)\?v=[a-f0-9]+", legacy_key, source)
    if count != 2:
        raise ValueError("Expected two historical-entry component references")
    planned[compatibility] = source.encode("utf-8")

    application = DIST / "index.html"
    source = text(application)
    references = []

    def application_key(match: re.Match) -> str:
        prefix, name = match[1], match[2]
        if name.startswith("vendor/"):
            return match[0]  # Third-party provenance and pins are maintained separately.
        references.append(name)
        return prefix + name + "?v=" + digest(planned.get(DIST / name) or component(name))

    source = re.sub(r"((?:src|href)=[\"'])([A-Za-z0-9_./-]+\.(?:js|css))(?:\?v=[a-f0-9]+)?(?=[\"'])",
                    application_key, source)
    if any(references.count(name) != 1 for name in LOADERS):
        raise ValueError("Expected one reference to each loader in the application")
    planned[application] = source.encode("utf-8")
    return planned


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify current bytes without editing files")
    args = parser.parse_args()
    planned = expected_files()
    stale = [path for path, data in planned.items() if path.read_bytes() != data]
    if args.check:
        if stale:
            print("Stale cache keys: " + ", ".join(path.relative_to(ROOT).as_posix() for path in stale))
            return 1
        print("PASS: dependencies of the loaders, compatibility entry and all application-owned JS/CSS cache keys; vendor references unchanged")
        return 0
    for path in stale:
        path.write_bytes(planned[path])
    print("Updated cache references in " + str(len(stale)) + " file(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
