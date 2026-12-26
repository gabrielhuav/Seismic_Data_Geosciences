"""Candidate rules and conventions of public programs, applied with the metric and the arithmetic of this package.

Only the rule is reproduced. Radius, distance formula and precision are ours, so that every difference from the exact parents
is due to the rule and to nothing else. The programs and papers are cited in the article; ``source`` is a short reminder.

RESTRICTIONS leave out earlier events; those marked ``definition`` are not shortcuts but another definition of the parent.
CONVENTIONS answer what the definition leaves open: coincident epicentres (eta = 0), simultaneous events and equal values. A
"floor" is the least distance of every pair. A distance for "coincident" events is given only to pairs with the same epicentre,
so that a pair one metre apart is nearer than a coincident one. Those marked ``resolved`` also change pairs whose epicentres and
times are distinct in the catalogue, so they answer more than what the definition leaves open.
"""
import time as clock

import numpy as np
from numba import njit

from exact_parent import scan
from exact_parent.api import prepare, scan_search, self_queries
from exact_parent.arithmetic import RADIUS_M, spatial_factor

DAY_S = 86_400.0
NOISE_SEED = 20261222

RESTRICTIONS = {
    "horizon": {"horizon": (50.0, 1.4), "source": "t_i <= t_j + 50 s 10^(1.4 m_j): Bountzis et al. (2026), SBI-ETAS"},
    "previous 5000": {"previous": 5000, "source": "the 5000 rows before the event: nn_compute.py, Zhou"},
    "500 km": {"km": 500.0, "source": "distance below 500 km: clustering.py, Goebel"},
    "20 km": {"km": 20.0, "source": "distance up to 20 km: nnd.m and nnd_parameters.m of GNND_Hawkes, whose example is a mine"},
    "20 years": {"days": 20 * 365.0, "source": "lag up to 20 years of 365 days: example of StatSei.jl, Trugman"},
    "parent not smaller": {"not_smaller": True, "definition": True,
                           "source": "magnitude at least that of the event: Cluster_Detection.m, CatStat"},
    "travel time": {"km_per_s": 6.0, "definition": True, "source": "distance below 6 km/s times the lag: Gu et al. (2013), Moradpour et al. (2014)"},
}
CONVENTIONS = {
    "oldest": {"floor_m": 0.0, "source": "eta = 0 admitted, first of equals: the most frequent convention of the programs read"},
    "latest": {"floor_m": 0.0, "latest": True, "source": "eta = 0 admitted, last of equals: Kasahara (2016) inside a strip"},
    "skipped": {"floor_m": 0.0, "skip_coincident": True, "source": "coincident events are not candidates: CatStat, bruces, GNND_Hawkes"},
    "coincident at 0.1 m": {"floor_m": 0.0, "coincident_m": 0.1, "source": "equal coordinates only: cluster-func, Bayliss et al. (2019)"},
    "coincident at 10 m": {"floor_m": 0.0, "coincident_m": 10.0, "source": "zero distance only: SBI-ETAS; SusClust, which also raises a zero lag to 1 s"},
    "coincident at 10 m, 1 s added": {"floor_m": 0.0, "coincident_m": 10.0, "added_s": 1.0, "resolved": True,
                                      "source": "the same, 1 s added to every lag and simultaneous events admitted: SBI-ETAS"},
    "floor 1 m": {"floor_m": 1.0, "source": "GTCML; bp_add_1.m"},
    "floor 10 m": {"floor_m": 10.0, "resolved": True, "source": "our choice, of the order of the best relative locations"},
    "floor 100 m": {"floor_m": 100.0, "resolved": True, "source": "Baiesi and Paczuski (2004), without their time cutoff of 180 s"},
    "noise 1e-5 degrees": {"floor_m": 0.0, "noise_deg": 1e-5, "resolved": True, "source": "normal noise added to the coordinates: StatSei.jl"},
}
ALL = {**RESTRICTIONS, **CONVENTIONS}


def previous_coincident(xyz):
    """Row of the previous event with the same position, or -1."""
    _, place = np.unique(xyz + 0.0, axis=0, return_inverse=True)
    order = np.argsort(place, kind="stable")
    same = np.full(len(xyz), -1, np.int64)
    again = place[order][1:] == place[order][:-1]
    same[order[1:][again]] = order[:-1][again]
    return same


@njit(cache=True, nogil=True)
def admit_coincident(t, f, query, earlier, same, factor, eta, parent):
    """Let the coincident events compete, all with the same spatial factor, against the result of the others."""
    for i in range(len(t)):
        j = same[i]
        while j >= 0:
            if j < earlier[i]:
                value = (query[i] - t[j]) * f[j] * factor
                if value < eta[i] or (value == eta[i] and j < parent[i]):
                    eta[i], parent[i] = value, j
            j = same[j]


def apply(name, time, latitude, longitude, magnitude, *, d=1.6, w=1.0, r_min=0.0, tick_s=1e-6, threads=1):
    """(parent, eta, info) under one rule. ``r_min`` is the floor used with the restrictions; a convention brings its own."""
    begin = clock.perf_counter()
    rule, n = ALL[name], len(time)
    r_min = float(rule.get("floor_m", r_min))
    if "noise_deg" in rule:
        noise = np.random.default_rng(NOISE_SEED).normal(0.0, rule["noise_deg"], (2, n))
        latitude, longitude = np.clip(latitude + noise[0], -90.0, 90.0), longitude + noise[1]
    events, _ = prepare(time, latitude, longitude, magnitude, w)
    q = self_queries(events)
    eta, parent, counts = np.full(n, np.inf), np.full(n, -1, np.int64), np.zeros(2, np.int64)
    if "horizon" in rule:
        c0, c1 = rule["horizon"]
        expiry = events.t + c0 / tick_s * 10.0 ** (c1 * np.asarray(magnitude, dtype=np.float64))
        x, y, z = (np.ascontiguousarray(events.xyz[:, k]) for k in range(3))
        scan.scan_expiring(events.t, x, y, z, events.f, expiry, q.earlier, float(d), r_min, True, eta, parent, counts)
    else:
        limits = scan.no_rule(n)
        if "previous" in rule:
            limits = limits._replace(oldest=np.maximum(np.arange(n, dtype=np.int64) - rule["previous"], 0))
        if "days" in rule:
            limits = limits._replace(oldest=np.searchsorted(events.t, events.t - rule["days"] * DAY_S / tick_s, "left").astype(np.int64))
        if "km" in rule:
            limits = limits._replace(c2_max=float(np.nextafter((2 * np.sin(rule["km"] * 1000 / RADIUS_M / 2)) ** 2, 0)))
        if "km_per_s" in rule:
            limits = limits._replace(speed=rule["km_per_s"] * 1000.0 * tick_s)
        if "not_smaller" in rule:
            if not w > 0:
                raise ValueError("this rule needs w > 0")
            limits = limits._replace(heaviest=events.f)
        if "skip_coincident" in rule or "coincident_m" in rule:
            limits = limits._replace(c2_min=0.0)
        if "latest" in rule:
            limits = limits._replace(latest=True)
        if "added_s" in rule:                              # every previous row is a candidate and every lag grows by this much
            q = q._replace(t=events.t + rule["added_s"] / tick_s, earlier=np.arange(n, dtype=np.int64))
        counts = scan_search(events, q, float(d), r_min, True, threads, None, eta, parent, limits)
        if "coincident_m" in rule:
            factor = spatial_factor(0.0, float(d), rule["coincident_m"], True)
            admit_coincident(events.t, events.f, q.t, q.earlier, previous_coincident(events.xyz), factor, eta, parent)
    end = clock.perf_counter()
    return parent, eta * tick_s, {"total_s": end - begin, "pairs": int(counts[0]), "exact_evaluations": int(counts[1])}
