"""Catalogues, backgrounds, limits, seal and result files of the experiments of PROTOCOL.md."""
import functools
import hashlib
import importlib.metadata
import json
import os
import pathlib
import platform
import subprocess
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
PACKAGE, REPO = HERE.parent, HERE.parents[2]
sys.path.insert(0, str(PACKAGE / "python"))
from card import Card                                                          # noqa: E402
from model import Limit, NONE, amplitudes, area, beyond, catalogue, chord2, expected, fit, lost, until, widths  # noqa: E402,F401

SEAL = PACKAGE / "FREEZE.json"
PREPARED = REPO / "outputs" / "exact_parent_search" / "prepared"               # made by research/exact_parent_search/data/prepare_catalogs.py
ARRAYS = REPO / "outputs" / "triggering_limits"                                # complete fits, too large for the repository
# smallest magnitudes, from the largest to the smallest one; the second one is the main one
DEVELOPMENT = {"usgs-m35": (3.5,), "ssn-m45": (4.5,), "ssn-m35": (4.0,), "nrcan-full": (3.0, 2.5, 2.0)}
EXTERNAL = {"scsn-hs2011": (3.0, 2.5, 2.0), "scsn-gc2025": (3.0, 2.5, 2.0), "scedc-qtm": (2.0, 1.5, 1.0), "comcat-global": (5.5, 5.0, 4.6),
            "geonet-nz": (3.5, 3.0, 2.5)}
SHALLOW = {"comcat-global": 70.0, "geonet-nz": 70.0}                             # deepest event that enters (km); the other catalogues have no deeper ones
REGIONS = {"southern California": ("scsn-hs2011", "scsn-gc2025", "scedc-qtm"), "world": ("comcat-global",), "New Zealand": ("geonet-nz",),
           "Mexico": ("usgs-m35", "ssn-m45", "ssn-m35"), "Canada": ("nrcan-full",)}


# ------------------------------------------------------------------------------------------------------------------------ seal
def programs(*folders):
    return [path for folder in folders for path in sorted((PACKAGE / folder).glob("*.py"))]


def hashes(files):
    """SHA-256 of files; of the protocol, only what is above its section 9, which grows after the freeze. Git may change the ends of the lines of a text."""
    def content(path):
        data = path.read_bytes()
        if path.suffix != ".npz":
            data = data.replace(b"\r\n", b"\n")
        return data.split(b"\n## 9. ")[0] if path.name == "PROTOCOL.md" else data

    return {path.name if path.parent == PREPARED else path.relative_to(PACKAGE).as_posix(): hashlib.sha256(content(path)).hexdigest() for path in files}


def state():
    """What the seal covers: protocol, programs, tests and external catalogues."""
    return hashes([PACKAGE / "PROTOCOL.md", *programs("python", "experiments", "tests"), *(PREPARED / f"{name}.npz" for name in EXTERNAL)])


@functools.lru_cache(None)
def sealed():
    """The last entry of the seal. Stops if there is none or if something that it covers is different now."""
    if not SEAL.exists():
        raise SystemExit("the protocol is not frozen: external catalogues stay closed")
    seal, now = json.loads(SEAL.read_text(encoding="utf-8"))["seals"][-1], state()
    changed = [name for name in sorted(set(now) | set(seal["sha256"])) if now.get(name) != seal["sha256"].get(name)]
    if changed:
        raise SystemExit(f"not the sealed files: {changed}. Write the reason in section 9 of the protocol and run freeze.py --again")
    return seal


# ------------------------------------------------------------------------------------------------------------------------ catalogues
def main_of(floors):
    return floors[min(1, len(floors) - 1)]


def repeats(latitude, longitude, magnitude):
    """Which events have exactly the epicentre of a larger one of the list, or of an earlier one of the same magnitude."""
    group = np.unique(np.column_stack((latitude, longitude)), axis=0, return_inverse=True)[1].ravel()
    order = np.lexsort((np.arange(len(group)), -magnitude, group))
    again = np.zeros(len(group), bool)
    again[order[1:]] = group[order[1:]] == group[order[:-1]]
    return again


def load(name, floor, repeated=False, deep=False):
    """Events of a prepared catalogue, in order of time, with a magnitude of at least ``floor`` and not deeper than ``SHALLOW``, unless ``deep``. Of the
    events with exactly the same epicentre only the largest one enters; ``repeated`` keeps the others and moves them at random by 0.5 km in each
    direction."""
    if name in EXTERNAL:
        sealed()
    with np.load(PREPARED / f"{name}.npz") as data:
        t, latitude, longitude, magnitude, depth = (data[key] for key in ("t_us", "lat", "lon", "mag", "depth"))
    keep = np.isfinite(magnitude)
    keep[keep] = magnitude[keep] >= floor - 1e-9
    if name in SHALLOW and not deep:
        keep &= ~(depth > SHALLOW[name])                                        # an event without a depth stays
    order = np.argsort(t[keep], kind="stable")
    t, latitude, longitude, magnitude = (x[keep][order] for x in (t, latitude, longitude, magnitude))
    again = repeats(latitude, longitude, magnitude)
    if repeated:
        north, east = np.random.default_rng(20261223).standard_normal((2, len(t))) * again * 0.5 / 111.2
        return catalogue(t, latitude + north, longitude + east / np.cos(np.radians(latitude)), magnitude)
    return catalogue(*(x[~again] for x in (t, latitude, longitude, magnitude)))


# ------------------------------------------------------------------------------------------------------------------------ backgrounds
# neighbour whose distance is the width of the Gaussian of each event, and the smallest width (km); None: the same rate everywhere
SMOOTHINGS = {"5 neighbours, at least 0.25 km": (5, 0.25), "5 neighbours, at least 1 km": (5, 1.0), "5 neighbours, at least 2 km": (5, 2.0), "3 neighbours": (3, 5.0),
              "5 neighbours": (5, 5.0), "10 neighbours": (10, 5.0), "20 neighbours": (20, 5.0), "40 neighbours": (40, 5.0), "even": None}


def smoothed(events, name, region=None):
    """``events`` with one of the backgrounds of the list; the even one covers the box of ``region``, by default that of ``events``."""
    if SMOOTHINGS[name] is None:
        return events._replace(width=None, area=area(events if region is None else region))
    return events._replace(width=widths(events.place, *SMOOTHINGS[name]), area=None)


def chosen(name, folder):
    """The background that ``run.py choose`` selected for a catalogue."""
    return json.loads((folder / "choice" / f"{name}.json").read_text(encoding="utf-8"))["chosen"]


def on_card(events):
    return Card(events.day, events.place, events.m, events.width, events.area)


# ------------------------------------------------------------------------------------------------------------------------ limits
def lengths(events, count):
    """Squared chord of ``count`` times the subsurface rupture length of Wells and Coppersmith (1994), log10 L = 0.59 M - 2.44, of every event."""
    return chord2(count * 10 ** (0.59 * events.magnitude - 2.44))


ENDS = "300 days and 100 km, matched"                                          # where one of the two laws of the synthetic catalogues ends
# the limits used where the complete list would take too long
FEW = ("100 lengths, whole", "100 km, matched", "300 days, matched", "300 days, whole")                        # other magnitudes, backgrounds and controls
LATER = FEW + ("100 lengths, matched", "1000 days, matched", "1000 days, whole")                             # later events


def limits(events):
    """The limits compared, by name. "whole": the pairs are cut and the integral is not, as in the programs that only want to save memory.
    "matched": the integral covers the region of the pairs kept."""
    kilometres, inf = (lambda km: float(chord2(km))), np.inf
    table = {"100 lengths, whole": (lengths(events, 100), inf, False), "100 lengths, matched": (lengths(events, 100), inf, True),
             "50 lengths, whole": (lengths(events, 50), inf, False), "1000 lengths, whole": (lengths(events, 1000), inf, False),
             "2.5 lengths, matched": (np.maximum(lengths(events, 2.5), kilometres(1)), inf, True),
             "34 to 200 km, twice, whole": (chord2(2 * (1.67 * 10 ** (0.5 * events.magnitude - 2) + 33.3)), inf, False)}
    for km in (25, 50, 100, 200, 400):
        table[f"{km} km, matched"] = (kilometres(km), inf, True)
    table["100 km, whole"] = (kilometres(100), inf, False)
    for days in (30, 100, 300, 1000, 3000):
        table[f"{days} days, matched"] = (inf, float(days), True)
        if days >= 300:
            table[f"{days} days, whole"] = (inf, float(days), False)
    table["300 days and 50 km, matched"] = (kilometres(50), 300.0, True)
    table[ENDS] = (kilometres(100), 300.0, True)
    table["500 days and 120 km, whole"] = (kilometres(120), 500.0, False)
    table["3650 days and 400 km, matched"] = (kilometres(400), 3650.0, True)
    return {name: Limit(*values) for name, values in table.items()}


def fits_in(limit, events):
    """Whether a limit leaves out something in a catalogue of this length."""
    return limit.longest < events.span or np.isinf(limit.longest)


# ------------------------------------------------------------------------------------------------------------------------ result files
def digest(*arrays):
    value = hashlib.sha256()
    for array in arrays:
        value.update(np.ascontiguousarray(array).tobytes())
    return value.hexdigest()


@functools.lru_cache(None)
def sources():
    """SHA-256 of every program that can change a result."""
    return hashes(programs("python", "experiments"))


@functools.lru_cache(None)
def environment():
    """What is not in the folder and can change the last digits of a result."""
    card = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    return {"python": platform.python_version(), **{name: importlib.metadata.version(name) for name in ("numpy", "scipy", "numba", "torch")}, "card": card}


def stamp():
    return {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "environment": environment(), "sources": sources()}


sources()                                                                       # read when the programs are loaded, not when a result is written


def write_json(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")
    part.write_text(json.dumps(body, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n")
    os.replace(part, path)
