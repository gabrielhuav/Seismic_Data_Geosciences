"""Exhaustive search on the graphics card of this computer: a rival of the index that tests every pair and gives the same bits.

    python card.py development --out <folder>     development and synthetic catalogues against the scan, with the index timed beside
    python card.py run         --out <folder>     external catalogues, w = 1 and w = 0, against the references of the plan ``designs``

Five runs of each, every one compared with the reference; the first difference stops the script (question Q1 of the protocol).
Nothing is installed for it: the compiler library that came with PyTorch translates the kernel, and the driver of the card runs it.

For every pair the card computes ``low``, a lower bound of log2 eta in single precision, from the bits of the numbers like the filter
of the scan. It leaves out the pairs whose bound exceeds the smallest eta found so far by more than a margin, and evaluates the
others, a few per event, in double precision. The pairs within 1e-9 of the smallest value are listed, and the processor evaluates them
with the arithmetic of the package: the smallest value wins and, among equal ones, the first event. An event with more than KEEP
listed pairs goes to the scan.

Why the parent is always listed. Let u = 2^-24, the largest relative error of a rounding to single precision, and c the chord.
- Distance. A coordinate is at most 1 and its rounding moves it by at most u / 2, so the squared chord that the card sees is at most
  (c + sqrt(3) u)^2 <= (1 + 2^-7) c^2 + 387 u^2. The card subtracts 512 u^2, the square of 8.6 m, and (1 + 2^-7) c^2 remains at most,
  apart from a few u of its own roundings. The distance is at least the chord, and r_min is a floor for both.
- Lag. Times count from the first event of the block of sources: T for the event, T_j < T for the source. The card computes
  T (1 - 4u) f_j - T_j f_j. Rounding T, f_j and T_j f_j adds less than 3.1 u T f_j, so the result exceeds the true one at most by the
  factor 1 + u of its own rounding.
- Logarithm. A positive float with bits B satisfies B / 2^23 - 127 <= log2. This fails below 2^-126, but there the left side is below
  -126, and in the units of the card no true weighted lag is under 2^-126, nor any c^2 that leaves something after the subtraction. So
  ``low`` is too high by at most (d / 2) log2(1 + 2^-7) and some units of 2^-23, which for d <= 3 is below the margin, 2^-5. A lag that
  comes out negative gives a negative ``low``, which is never left out.
- Double precision. The weighted lag and c^2 have the bits of the package. The arc sine and the power of the card are right to some
  units of 2^-52, so its eta is much nearer than 1e-9 to that of the package, and no pair as good as the parent is missing. Only
  different epicentres less than 1e-90 m apart, whose power can underflow, are outside this argument.
With r_min = 0 an event at the epicentre of an earlier one has eta = 0. The card evaluates every pair nearer than some 8 m and reads
the sources from the most recent to the oldest, so the last zero is the first event of the catalogue.
"""
import argparse
import ctypes
import functools
import hashlib
import importlib.util
import os
import pathlib
import subprocess
import time as clock

import numpy as np
from numba import njit

from common import (DEVELOPMENT, EXTERNAL, Watch, disturbed, environment, keep_awake, label, load, source_hashes, synthetic,
                    wait_until_idle, write_json)
from cell import reference_path
from exact_parent import find_parents as on_the_processor
from exact_parent.api import Parents, prepare, scan_search, self_queries
from exact_parent.arithmetic import RADIUS_M, spatial_factor

FLOOR_M, RUNS, ATTEMPTS = 10.0, 5, 3
KEEP = 4                                    # pairs listed per event
BLOCK = 1 << 16                             # a launch tests up to BLOCK x BLOCK pairs: some 30 ms, for the card also draws the screen
KERNEL = """
#define FOUR for (int k = 0; k < 4; k++)    // a thread takes four events, to read every source once for all of them

// a pair whose ``low`` is not below this one is worse than ``value``
__device__ int reach(double value, double shift) {
  return (int)fmin(2147483647.0, fmax(1.0, 8388608.0 * (log2(value) + shift)));
}

// the events from ``first`` on, at most BLOCK of them, against the sources j0 to j1 - 1
extern "C" __global__ void search(const float4* __restrict__ single, const float* __restrict__ weight, const double* __restrict__ t,
                                  const double* __restrict__ p, const double* __restrict__ f, const int* __restrict__ earlier,
                                  double* __restrict__ smallest, int* __restrict__ count, int* __restrict__ listed,
                                  int first, int n, int j0, int j1, float floor2, unsigned half, double shift, double d,
                                  double r_min) {
  int i0 = first + 4 * (blockIdx.x * blockDim.x + threadIdx.x), limit[4], low[4];
  if (i0 >= n) return;
  float4 a[4];
  FOUR {
    int i = min(i0 + k, n - 1);
    a[k] = single[i];
    a[k].w = (t[i] - t[j0]) * (1.0 - 4.0 / 16777216.0);
    limit[k] = i0 + k < n ? reach(smallest[i], shift) : -2147483648;
  }
#pragma unroll 2
  for (int j = min(j1, earlier[min(i0 + 3, n - 1)]) - 1; j >= j0; j--) {
    float4 b = single[j];
    float fj = weight[j];
    bool any = false;
#pragma unroll
    FOUR {
      float x = a[k].x - b.x, y = a[k].y - b.y, z = a[k].z - b.z;
      float c2 = fmaxf(fmaf(z, z, fmaf(y, y, fmaf(x, x, -SLACK))), floor2);
      low[k] = NEAR && c2 == 0 ? 0 : __float_as_int(fmaf(a[k].w, fj, -b.w)) + (int)__umulhi(__float_as_uint(c2) << 2, half);
      any |= low[k] < limit[k];
    }
    if (any) FOUR if (low[k] < limit[k] && j < earlier[i0 + k]) {
      int i = i0 + k;
      double x = p[3 * j] - p[3 * i], y = p[3 * j + 1] - p[3 * i + 1], z = p[3 * j + 2] - p[3 * i + 2];
      double r = 2.0 * asin(fmin(1.0, 0.5 * sqrt(x * x + y * y + z * z))) * RADIUS, best = smallest[i];
      double value = (t[i] - t[j]) * f[j] * pow(fmax(r, r_min), d);
      if (value > best * (1.0 + 1e-9)) continue;
      int m = value == 0 || value < best * (1.0 - 1e-9) ? 0 : count[i];
      if (m < KEEP) listed[KEEP * i + m] = j;
      count[i] = m + 1;
      if (value < best) {
        smallest[i] = value;
        limit[k] = reach(value, shift);
      }
    }
  }
}
"""


def done(code):
    if code:
        raise RuntimeError(f"error {code} of the driver of the card or of its compiler")


@functools.lru_cache(None)
def libraries():
    """The compiler, and the driver with a context on the first card."""
    folder = pathlib.Path(importlib.util.find_spec("torch").origin).parent / "lib"
    device, context, place, size = ctypes.c_int(), ctypes.c_void_p(), ctypes.c_uint64, ctypes.c_size_t
    os.add_dll_directory(str(folder))
    compiler, driver = ctypes.CDLL(str(next(folder.glob("nvrtc64_*.dll")))), ctypes.CDLL("nvcuda.dll")
    driver.cuMemAlloc_v2.argtypes, driver.cuMemFree_v2.argtypes = [ctypes.c_void_p, size], [place]
    driver.cuMemcpyHtoD_v2.argtypes, driver.cuMemcpyDtoH_v2.argtypes = [place, ctypes.c_void_p, size], [ctypes.c_void_p, place, size]
    done(driver.cuInit(0))
    done(driver.cuDeviceGet(ctypes.byref(device), 0))
    done(driver.cuCtxCreate_v2(ctypes.byref(context), 4, device))                       # 4: the processor sleeps while the card works
    return compiler, driver


@functools.lru_cache(None)
def kernel(near):
    """The kernel, which with ``near`` evaluates every pair nearer than some 8 m, and the seconds that its compilation took."""
    (compiler, driver), begin, program, size = libraries(), clock.perf_counter(), ctypes.c_void_p(), ctypes.c_size_t()
    options = [b"--gpu-architecture=compute_75", b"-fmad=false", b"-DKEEP=%d" % KEEP, b"-DNEAR=%d" % near, b"-DRADIUS=%r" % RADIUS_M,
               b"-DSLACK=%rf" % 2.0 ** -79]                                             # 512 u^2 in the units of ``find_parents``
    done(compiler.nvrtcCreateProgram(ctypes.byref(program), KERNEL.encode(), b"card.cu", 0, None, None))
    failed = compiler.nvrtcCompileProgram(program, len(options), (ctypes.c_char_p * len(options))(*options))
    done((compiler.nvrtcGetProgramLogSize if failed else compiler.nvrtcGetPTXSize)(program, ctypes.byref(size)))
    text = ctypes.create_string_buffer(size.value)
    done((compiler.nvrtcGetProgramLog if failed else compiler.nvrtcGetPTX)(program, text))
    if failed:
        raise RuntimeError(text.value.decode())
    module, function = ctypes.c_void_p(), ctypes.c_void_p()
    done(driver.cuModuleLoadData(ctypes.byref(module), text))
    done(driver.cuModuleGetFunction(ctypes.byref(function), module, b"search"))
    return function, clock.perf_counter() - begin


@njit(cache=True, nogil=True)
def settle(t, xyz, f, d, r_min, count, listed, eta, parent):
    """The best of the listed pairs of every event, with the arithmetic of the package."""
    for i in range(len(t)):
        for k in range(min(count[i], KEEP)):
            j = listed[i, k]
            dx, dy, dz = xyz[j, 0] - xyz[i, 0], xyz[j, 1] - xyz[i, 1], xyz[j, 2] - xyz[i, 2]
            value = (t[i] - t[j]) * f[j] * spatial_factor(dx * dx + dy * dy + dz * dz, d, r_min, True)
            if value < eta[i] or (value == eta[i] and j < parent[i]):
                eta[i], parent[i] = value, j


def find_parents(time, latitude, longitude, magnitude, *, d=1.6, w=1.0, r_min=0.0, tick_s=1e-6):
    """Same input and output as the designs of ``baselines.run``, for integer times. ``total_s`` goes from these arrays to the result in
    memory, with the copies to and from the card. What is done once, opening the card and compiling the kernel, is not in it."""
    if not 0 < d <= 3 or not r_min >= 0 or np.asarray(time).dtype.kind not in "iu":
        raise ValueError("require 0 < d <= 3, r_min >= 0 and integer times")
    (_, driver), (function, compile_s) = libraries(), kernel(r_min < 1.0)
    begin = clock.perf_counter()
    events, _ = prepare(time, latitude, longitude, magnitude, w)
    t, xyz, f = events
    q, n, d, r_min, h = self_queries(events), len(t), float(d), float(r_min), 0.5 * d
    eta, parent = np.full(n, np.inf), np.full(n, -1, np.int64)
    count, listed = np.zeros(n, np.int32), np.zeros((n, KEEP), np.int32)
    # units: 2^20 radii for the coordinates, so that the bits of c^2 are below 89.1 * 2^23, and for the weights the largest power of two
    # that keeps ``low`` below 2^31
    unit = 2.0 ** (126 - np.ceil(np.log2(max(t[-1], 1.0) * f.max()) + 89.1 * h)) if n else 1.0
    if n and f.min() * unit < 2.0 ** -126:
        raise ValueError("the weights of the magnitudes span too many orders for single precision")
    single, weight = np.empty((n, 4), np.float32), (f * unit).astype(np.float32)
    single[:, :3], single[:, 3] = xyz * 2.0 ** -20, (t - np.repeat(t[::BLOCK], BLOCK)[:n]) * f * unit
    shift = np.log2(unit) - 40.0 * h - d * np.log2(RADIUS_M) + 127.0 * (1.0 + h) + 2.0 ** -5
    floor2 = (min(r_min / RADIUS_M, 2.0) * 2.0 ** -20) ** 2 if r_min >= 1.0 else 0.0
    metric = ctypes.c_float(floor2), ctypes.c_uint(int(h * 2 ** 30)), *map(ctypes.c_double, (shift, d, r_min))
    prepared, places = clock.perf_counter(), []
    try:
        for array in (single, weight, t, xyz, f, q.earlier.astype(np.int32), eta, count, listed):
            places.append(ctypes.c_uint64())
            done(driver.cuMemAlloc_v2(ctypes.byref(places[-1]), max(1, array.nbytes)))
            done(driver.cuMemcpyHtoD_v2(places[-1], array.ctypes.data, array.nbytes))
        for j0 in range((n - 1) // BLOCK * BLOCK, -1, -BLOCK):                             # the most recent sources first
            for first in range(j0, n, BLOCK):
                values = *places, *map(ctypes.c_int, (first, n, j0, min(j0 + BLOCK, n))), *metric
                pointers = (ctypes.c_void_p * len(values))(*map(ctypes.addressof, values))
                done(driver.cuLaunchKernel(function, -(-min(BLOCK, n - first) // 1024), 1, 1, 256, 1, 1, 0, None, pointers, None))
                done(driver.cuCtxSynchronize())
        for array, place in zip((count, listed), places[-2:]):
            done(driver.cuMemcpyDtoH_v2(array.ctypes.data, place, array.nbytes))
    finally:
        for place in places:
            driver.cuMemFree_v2(place)
    searched = clock.perf_counter()
    settle(t, xyz, f, d, r_min, count, listed, eta, parent)
    again = np.flatnonzero(count > KEEP)
    if len(again):
        scan_search(events, q._replace(targets=again), d, r_min, True, 1, None, eta, parent)
    end = clock.perf_counter()
    return Parents(parent, eta * tick_s, None, None, {
        "method": "card", "prepare_s": prepared - begin, "card_s": searched - prepared, "settle_s": end - searched,
        "total_s": end - begin, "compile_s": compile_s, "pairs": int(q.earlier.sum()),
        "listed_pairs": int(np.minimum(count, KEEP).sum()), "events_searched_again": len(again)})


def ask_the_card(*fields):
    command = ["nvidia-smi", "--query-gpu=" + ",".join(fields), "--format=csv,noheader,nounits"]
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.splitlines()[0].split(", ")


def verified(got, reference, what):
    parents, values = (int((a != b).sum()) for a, b in zip((got.parent, got.eta), reference))
    if parents or values:
        raise SystemExit(f"{what}: {parents} parents and {values} values of eta differ from the reference. Stop: question Q1")
    return got.info


def measure(catalogue, options, reference, idle, what):
    """Five runs, each the least disturbed of up to three as in ``execute.py`` and after a call on 100 000 synthetic events, which wakes
    the card. ``Watch`` sees the processor only: the load that others put on the card is asked just before."""
    small, runs = synthetic.etas(100_000, 1), []
    for _ in range(RUNS):
        tried = []
        for _ in range(ATTEMPTS):
            before = {"load_before_percent": wait_until_idle(idle)[0],
                      "card_load_before_percent": float(ask_the_card("utilization.gpu")[0])}
            find_parents(*small, **options)
            watch = Watch()
            got = find_parents(*catalogue, **options)
            tried.append({**got.info, **watch.read(), **before})
            verified(got, reference, what)
            if not disturbed(tried[-1]) and before["card_load_before_percent"] <= 5:
                break
        best = min(tried, key=lambda run: (run["suspended_s"], max(run["others_percent"], run["card_load_before_percent"])))
        runs.append({**best, "attempts": len(tried)})
    return runs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("development", "run"))
    parser.add_argument("--idle", type=float, default=5.0)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    o = parser.parse_args()
    keep_awake()
    for method in ("scan", "index"):
        on_the_processor(*synthetic.etas(3000, 1), method=method, threads=12)                       # compiled before any clock starts
    major, minor = ctypes.c_int(), ctypes.c_int()
    done(libraries()[0].nvrtcVersion(ctypes.byref(major), ctypes.byref(minor)))
    for name in EXTERNAL if o.action == "run" else (*DEVELOPMENT, "etas-b1.0-300000", "etas-b1.0-1000000"):
        for w in (1.0, 0.0):
            what, options, beside = f"{name}-w{w:g}", {"w": w, "r_min": FLOOR_M}, {}
            path = o.out / f"card-{what}.json"
            if path.exists():
                continue
            if o.action == "run":
                with np.load(reference_path({"catalogue": name, "options": options})[0]) as file:          # of the plan ``designs``
                    reference = file["parent"], file["eta"]
                catalogue = load(name)
            else:
                catalogue = load(name)
                scan = on_the_processor(*catalogue, **options, method="scan", threads=12)
                reference, beside["scan_12_threads_s"] = (scan.parent, scan.eta), scan.info["total_s"]
                for threads in (1, 6, 12):
                    three = [verified(on_the_processor(*catalogue, **options, threads=threads), reference, what) for _ in range(3)]
                    beside[f"index_{threads}_threads_s"] = [info["total_s"] for info in three]
            runs = measure(catalogue, options, reference, o.idle, what)
            seconds, (card, version) = [run["total_s"] for run in runs], ask_the_card("name", "driver_version")
            write_json(path, {
                "catalogue": name, "label": label(name), "events": len(catalogue[0]), "d": 1.6, **options,
                "median_s": float(np.median(seconds)), "range_s": [min(seconds), max(seconds)], "runs": runs, **beside,
                "parent_sha256": hashlib.sha256(reference[0].tobytes()).hexdigest(),
                "eta_sha256": hashlib.sha256(reference[1].tobytes()).hexdigest(),
                "environment": {**environment(), "card": card, "driver": version, "compiler_of_the_kernel": f"nvrtc {major.value}.{minor.value}"},
                "sources": source_hashes()})
            print(what, len(catalogue[0]), "events, card", *(round(v, 3) for v in seconds), "s", flush=True)
            for key, value in beside.items():
                print("   ", key, np.round(value, 3), flush=True)


if __name__ == "__main__":
    main()
