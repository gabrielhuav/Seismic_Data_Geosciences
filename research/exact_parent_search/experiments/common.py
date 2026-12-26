"""Shared by the experiment scripts: paths, catalogue subsets, clock and load, environment record and result files."""
import ctypes
import hashlib
import json
import os
import pathlib
import platform
import sys
import time

import numpy as np
import psutil

HERE = pathlib.Path(__file__).resolve().parent
PACKAGE = HERE.parent
REPO = PACKAGE.parents[1]
PREPARED = REPO / "outputs" / "exact_parent_search" / "prepared"
sys.path[:0] = [str(PACKAGE / "python"), str(HERE)]
# Numba renews a stored function only when its own file changes, not when a function that it calls does: one folder per state of the code.
CODE = hashlib.sha256(b"".join(p.read_bytes() for p in sorted((PACKAGE / "python").rglob("*.py")))).hexdigest()
os.environ["NUMBA_CACHE_DIR"] = str(REPO / "outputs" / "exact_parent_search" / "compiled" / CODE[:16])

import synthetic                                                                      # noqa: E402

DEVELOPMENT = ("ssn-m35", "ssn-full", "nrcan-full", "etas-b1.0-500000", "etas-b0.75-1000000")
EXTERNAL = ("scsn-hs2011", "scsn-gc2025", "comcat-global", "geonet-nz", "scedc-qtm")
REGION = {"scsn-hs2011": "southern California", "scsn-gc2025": "southern California", "scedc-qtm": "southern California",
          "comcat-global": "the world", "geonet-nz": "New Zealand"}
# m >= 2 in the two SCSN catalogues, as Zaliapin and Ben-Zion (2013); maximum curvature plus 0.2 (data/CATALOGS.json) in the others
COMPLETE = {"scsn-hs2011": 2.0, "scsn-gc2025": 2.0, "comcat-global": 4.6, "geonet-nz": 2.4, "scedc-qtm": 0.2}


def load(name, depth=False):
    """(t_us, latitude, longitude, magnitude[, depth_km]) of the events that have a magnitude; nothing is imputed.

    ``etas-b<b>-<n>`` is generated on the fly (synthetic, seed 20261221).
    """
    if name.startswith("etas-b"):
        _, b, n = name.split("-")
        return synthetic.etas(int(n), 20261221, b=float(b[1:]))
    with np.load(PREPARED / f"{name}.npz") as data:
        keep = np.isfinite(data["mag"])
        if depth:
            keep &= np.isfinite(data["depth"])
        return tuple(data[k][keep] for k in ("t_us", "lat", "lon", "mag") + (("depth",) if depth else ()))


def take(catalogue, keep):
    return tuple(column[keep] for column in catalogue)


def thinned(catalogue, n, seed):
    """Uniform random subset of ``n`` events, in time order."""
    keep = np.sort(np.random.default_rng(seed).choice(len(catalogue[0]), n, replace=False))
    return take(catalogue, keep)


class Watch:
    """Seconds since it was made, how many of them the computer spent suspended (the counter of Windows goes on meanwhile), and
    the share of the computer that other programs used."""

    def __init__(self):
        self.process = psutil.Process()
        self.busy, self.awake, self.begin = self._busy(), self._awake(), time.perf_counter()

    @staticmethod
    def _awake():
        if sys.platform != "win32":
            return time.perf_counter()
        value = ctypes.c_ulonglong()
        ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(value))
        return value.value * 1e-7

    def _busy(self):
        """Processor seconds used so far by the whole computer and by this process."""
        total, own = psutil.cpu_times(), self.process.cpu_times()
        twice = getattr(total, "interrupt", 0) + getattr(total, "dpc", 0)                  # Windows counts them in "system" too
        return sum(total) - total.idle - twice, own.user + own.system

    def read(self, child_threads=0):
        """``child_threads``: how many threads a child process, whose own use is not known, kept busy all the time."""
        elapsed = time.perf_counter() - self.begin
        total, own = (b - a for a, b in zip(self.busy, self._busy()))
        others = max(0.0, total - own - child_threads * elapsed)
        asleep = elapsed - (self._awake() - self.awake)                      # without a suspension the two clocks differ by up to 0.02 s
        return {"elapsed_s": elapsed, "suspended_s": round(asleep, 2) if asleep > 0.1 else 0.0,
                "others_percent": round(100 * others / (elapsed * psutil.cpu_count()), 2)}


def keep_awake():
    """Ask Windows not to suspend the computer for lack of input while this process lives. No setting is changed."""
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)


def wait_until_idle(limit=5.0, patience_s=3600.0):
    """Wait for the load of the whole computer to stay under ``limit`` per cent; returns the last load and the seconds waited."""
    start = time.monotonic()
    while True:
        load = psutil.cpu_percent(1.0)
        if load < limit:
            return load, time.monotonic() - start
        if time.monotonic() - start > patience_s:
            raise SystemExit(f"the computer was busy for {patience_s} s (load {load} %); run it again later")
        time.sleep(4.0)


def disturbed(seen):
    """Whether a measurement has to be made again: the computer was suspended, or others used on average over 5 per cent in a run of a second or more."""
    return seen["suspended_s"] > 1 or (seen["elapsed_s"] >= 1 and seen["others_percent"] > 5)


def label(name):
    if name.startswith("etas"):
        return "synthetic"
    return "observed, external" if name in EXTERNAL else "observed, repository"


def source_hashes():
    files = sorted(p for folder in ("python", "js", "experiments") for p in (PACKAGE / folder).rglob("*")
                   if p.suffix in (".py", ".js", ".cjs", ".html"))
    return {p.relative_to(PACKAGE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def code_state():
    """One hash for the files that take part in the measurement of a cell; FREEZE.json holds the one of the frozen protocol."""
    files = {k: v for k, v in source_hashes().items() if k.startswith("python/") or k.split("/")[-1] in ("cell.py", "common.py", "synthetic.py")}
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def processor_name():
    if sys.platform != "win32":
        return platform.processor()
    import winreg
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
        return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()


def environment():
    import llvmlite
    import numba
    return {"python": platform.python_version(), "numpy": np.__version__, "numba": numba.__version__,
            "llvm": ".".join(map(str, llvmlite.binding.llvm_version_info)), "system": platform.platform() + (f", build {sys.getwindowsversion().build}" if sys.platform == "win32" else ""),
            "processor": processor_name(), "cores": psutil.cpu_count(logical=False), "threads": psutil.cpu_count(),
            "memory_gib": round(psutil.virtual_memory().total / 2 ** 30, 1)}


def write_json(path, body):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".part")
    temporary.write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    os.replace(temporary, path)
