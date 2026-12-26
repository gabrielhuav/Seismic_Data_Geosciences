"""Synthetic catalogues. Every array produced here must be labelled "synthetic" wherever it is used.

``etas`` simulates a branching (ETAS) process generation by generation: Poisson background on random line sources, magnitude-
dependent productivity, Omori-Utsu delays, power-law distances and Gutenberg-Richter magnitudes. It is a load with the
clustering of a real catalogue and an adjustable size, not a model fitted to any region.
"""
import numpy as np

YEAR_US = 31_557_600_000_000
KM_PER_DEGREE = 111.19


def gutenberg_richter(rng, n, b=1.0, m_min=2.0, m_max=8.0, step=0.01):
    u = rng.random(n)
    m = m_min - np.log10(1.0 - u * (1.0 - 10.0 ** (-b * (m_max - m_min)))) / b
    return np.round(m_min + np.floor((m - m_min) / step) * step, 6) if step else m


def etas(n, seed, b=1.0, step=0.01, years=40.0, branching=0.75, alpha=0.8, c_days=0.01, p=1.15, m_min=2.0, m_max=8.0):
    """(t_us, latitude, longitude, magnitude) of exactly ``n`` events, sorted by time."""
    rng = np.random.default_rng(seed)
    span = years * 365.25
    background = 64 + int(round(n * (1.0 - branching) * 1.6))            # surplus: some descendants leave the time window
    generations, total = [], 0
    while total < n:                                                     # usually one pass; another one adds an independent process
        generations += _branching_process(rng, background, span, b, step, branching, alpha, c_days, p, m_min, m_max, 6 * n)
        total = sum(len(g[0]) for g in generations)
    t, lat, lon, m = (np.concatenate(column) for column in zip(*generations))
    keep = np.sort(rng.choice(len(t), n, replace=False))                 # uniform thinning to the requested size
    order = keep[np.argsort(t[keep], kind="stable")]
    t_us = np.rint(t[order] * 86_400e6).astype(np.int64)
    return t_us, np.round(lat[order], 5), (np.round(lon[order], 5) + 180.0) % 360.0 - 180.0, m[order]


def _branching_process(rng, background, span, b, step, branching, alpha, c_days, p, m_min, m_max, most):
    sources = 60
    start = np.stack([rng.uniform(31.0, 39.0, sources), rng.uniform(-123.0, -113.0, sources)], axis=1)
    end = start + rng.normal(0.0, 1.0, (sources, 2))
    which, along = rng.choice(sources, background, p=rng.dirichlet(np.full(sources, 0.6))), rng.random(background)
    t = rng.uniform(0.0, span, background)
    lat = start[which, 0] + along * (end - start)[which, 0] + rng.normal(0.0, 0.03, background)
    lon = start[which, 1] + along * (end - start)[which, 1] + rng.normal(0.0, 0.03, background)
    m = gutenberg_richter(rng, background, b, m_min, m_max, step)
    grid = gutenberg_richter(np.random.default_rng(1), 1_000_000, b, m_min, m_max, step)
    k = branching / np.mean(10.0 ** (alpha * (grid - m_min)))            # mean number of direct descendants = branching
    generations, total = [(t, lat, lon, m)], background
    while len(t) and total < most:
        children = rng.poisson(k * 10.0 ** (alpha * (m - m_min)))
        origin = np.repeat(np.arange(len(t)), children)
        delay = c_days * ((1.0 - rng.random(len(origin))) ** (-1.0 / (p - 1.0)) - 1.0)
        inside = t[origin] + delay < span
        origin, delay = origin[inside], delay[inside]
        size_km = 0.02 * 10.0 ** (0.45 * m[origin])
        r = size_km * np.sqrt((1.0 - rng.random(len(origin))) ** (-1.0 / 0.6) - 1.0)
        angle = rng.uniform(0.0, 2.0 * np.pi, len(origin))
        r = np.minimum(r, 500.0)
        new_lat = np.clip(lat[origin] + r * np.sin(angle) / KM_PER_DEGREE, -85.0, 85.0)
        new_lon = lon[origin] + r * np.cos(angle) / (KM_PER_DEGREE * np.cos(np.radians(lat[origin])))
        t, lat, lon, m = t[origin] + delay, new_lat, new_lon, gutenberg_richter(rng, len(origin), b, m_min, m_max, step)
        generations.append((t, lat, lon, m))
        total += len(t)
    return generations


def randomised(t_us, lat, lon, mag, seed):
    """Uniform random times and permuted magnitudes at the observed epicentres (reshuffling of Zaliapin and Ben-Zion, 2020)."""
    rng = np.random.default_rng(seed)
    t = np.sort(rng.integers(int(t_us[0]), int(t_us[-1]) + 1, len(t_us)))
    place = rng.permutation(len(t_us))
    return t, lat[place], lon[place], rng.permutation(mag)
