"""From parents to clusters: threshold, families and event types, as defined by Zaliapin and Ben-Zion (2013, 2016).

A link is strong when its proximity is below the threshold; strong links form trees, the families. The mainshock of a
family is its first event of largest magnitude; events of the family before it are foreshocks and after it aftershocks.
A family of one event is a single.
"""
import numpy as np

SINGLE, FORESHOCK, MAINSHOCK, AFTERSHOCK = range(4)
TYPES = ("single", "foreshock", "mainshock", "aftershock")
BIN = 2.0 ** -10                                                           # of log10 eta, for the fit
STARTS = ((0.25, 0.75), (0.1, 0.6), (0.4, 0.9))                            # quantiles that start the fit


def families(parent, strong):
    """Index of the first event of the family of every event; a parent always precedes its child in the catalogue."""
    root = np.where(strong & (parent >= 0), parent, np.arange(len(parent)))
    while True:
        above = root[root]
        if (above == root).all():
            return root
        root = above


def event_types(root, magnitude, last=False):
    """(type, index of the mainshock) of every event; a single is its own mainshock. ``last`` takes the last of several
    events of the largest magnitude, as SBI-ETAS does, instead of the first."""
    n = len(root)
    order = np.lexsort((-np.arange(n) if last else np.arange(n), -np.asarray(magnitude), root))    # in a family: largest first
    first = np.ones(n, dtype=bool)
    first[1:] = root[order][1:] != root[order][:-1]
    main_of_root = np.full(n, -1, np.int64)
    main_of_root[root[order][first]] = order[first]
    main, size = main_of_root[root], np.bincount(root, minlength=n)[root]
    index = np.arange(n)
    kind = np.where(size == 1, SINGLE, np.where(index < main, FORESHOCK, np.where(index == main, MAINSHOCK, AFTERSHOCK)))
    return kind, main


def summary(parent, log_eta, magnitude, threshold):
    strong = (parent >= 0) & (log_eta < threshold)
    root = families(parent, strong)
    kind, main = event_types(root, magnitude)
    counts = np.bincount(kind, minlength=4)
    size = np.bincount(root, minlength=len(root))
    return {"threshold_log10": float(threshold), "events": len(root), "strong_links": int(strong.sum()),
            "singles": int(counts[SINGLE]), "families": int(counts[MAINSHOCK]), "foreshocks": int(counts[FORESHOCK]),
            "aftershocks": int(counts[AFTERSHOCK]), "largest_family": int(size.max(initial=0))}, strong, root, kind, main


def depths(parent, strong):
    """Number of strong links from every event to the first event of its family."""
    up, depth = np.where(strong, parent, np.arange(len(parent))), strong.astype(np.int64)
    while True:
        more = depth[up]
        if not more.any():
            return depth
        depth, up = depth + more, up[up]


def leaf_depth(parent, strong, root):
    """Average number of links from the events without children to the first event of their family (2013, part II), stored
    at the index of that first event."""
    n = len(root)
    leaf, depth = np.bincount(parent[strong], minlength=n) == 0, depths(parent, strong)
    return np.bincount(root[leaf], weights=depth[leaf], minlength=n) / np.maximum(np.bincount(root[leaf], minlength=n), 1)


def _fit(x, count, start, tolerance, most):
    """Expectation-maximisation from two quantiles of the values: (mean log-likelihood, mean, sigma, weight, steps)."""
    n = count.sum()
    mean = x[np.minimum(np.searchsorted(np.cumsum(count), np.multiply(start, n)), len(x) - 1)]
    centre = (count * x).sum() / n
    sigma, weight = np.full(2, np.sqrt((count * (x - centre) ** 2).sum() / n) / 2), np.array([0.5, 0.5])
    last = -np.inf
    for step in range(1, most + 1):
        density = weight * np.exp(-0.5 * ((x[:, None] - mean) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))
        total = np.maximum(density.sum(axis=1), 1e-300)
        value = (count * np.log(total)).sum() / n
        if value - last < tolerance:
            break
        last = value
        share = density * (count / total)[:, None]
        mass = share.sum(axis=0)
        mean = (share * x[:, None]).sum(axis=0) / mass
        sigma = np.sqrt((share * (x[:, None] - mean) ** 2).sum(axis=0) / mass + BIN ** 2)                    # never narrower than a bin
        weight = mass / n
    return value, mean, sigma, weight, step


def two_normals(x, tolerance=1e-12, most=10_000):
    """Maximum-likelihood mixture of two normal densities and the point between the means where the two densities, without
    their weights, are equal: equation 7 of Zaliapin and Ben-Zion (2016). Non-finite values (eta = 0) are left out, the
    others are counted in narrow bins, and the best of three starting points is kept."""
    x = np.asarray(x, dtype=np.float64)
    place, count = np.unique(np.floor(x[np.isfinite(x)] / BIN), return_counts=True)
    if len(place) < 3:
        return {"mean": None, "sigma": None, "weight": None, "steps": 0, "crossing": None}
    _, mean, sigma, weight, steps = max((_fit((place + 0.5) * BIN, count, start, tolerance, most) for start in STARTS), key=lambda f: f[0])
    k = np.argsort(mean)
    mean, sigma, weight = mean[k], sigma[k], weight[k]
    body = {"mean": mean.tolist(), "sigma": sigma.tolist(), "weight": weight.tolist(), "steps": steps, "crossing": None}

    def log_ratio(v):
        return float(np.log(sigma[1] / sigma[0]) - 0.5 * ((v - mean[0]) / sigma[0]) ** 2 + 0.5 * ((v - mean[1]) / sigma[1]) ** 2)

    lo, hi = mean
    if log_ratio(lo) > 0 > log_ratio(hi):
        while hi - lo > 1e-10:
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if log_ratio(mid) > 0 else (lo, mid)
        body["crossing"] = 0.5 * (lo + hi)
    return body
