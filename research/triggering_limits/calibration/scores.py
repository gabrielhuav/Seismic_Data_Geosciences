"""G, S and F by block, their spread for 20, 10 and 5 consecutive blocks, and what the blocks of a series have in common. No fits here.

With D_b the sum of the logarithms of the rate ratios, n_b the events, L_b and C_b the numbers expected by the limited and the complete law in block
b, and N, L, C their totals:
    G_b = D_b - (L_b - C_b)              the laws as they were fitted
    S_b = D_b - n_b log(L / C)           both laws scaled to the total N, no integral by block
    F_b = S_b - N (L_b / L - C_b / C)    both laws scaled to the total N, with the integrals by block
S and F use the number of events observed in the whole later period; their totals are equal."""
from math import sqrt

import numpy as np
from scipy.stats import beta

PARTITIONS = (20, 10, 5)
BELOW, WITHIN, ABOVE = "below the band", "within the band", "above the band"


def series(D, n, L, C):
    D, n, L, C = (np.asarray(x, float) for x in (D, n, L, C))
    G = D - (L - C)
    S = D - n * np.log(L.sum() / C.sum())
    F = S - n.sum() * (L / L.sum() - C / C.sum())
    return {"G": G, "S": S, "F": F}


def grouped(values, blocks):
    values = np.asarray(values, float)
    if len(values) % blocks:
        raise ValueError("the blocks cannot be joined")
    return values.reshape(blocks, -1).sum(axis=1)


def spread(values):
    return float(np.std(values, ddof=1) * sqrt(len(values)))


def place(values, blocks):
    """Total, spread and position against the descriptive band of two spreads."""
    g = grouped(values, blocks)
    total, s = float(g.sum()), spread(g)
    return total, s, BELOW if total < -2 * s else ABOVE if total > 2 * s else WITHIN


def autocorrelation(values, lag=1):
    x = np.asarray(values, float) - np.mean(values)
    return float((x[lag:] * x[:-lag]).sum() / (x * x).sum())


def exact(k, n, confidence=0.95):
    """Clopper-Pearson interval of a proportion."""
    a = (1 - confidence) / 2
    return (0.0 if k == 0 else float(beta.ppf(a, k, n - k + 1)), 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k)))


def separation(low, high):
    """Probability that a value of ``low`` is under one of ``high`` (area under the curve; ties count one half)."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    return float(((low[:, None] < high).sum() + 0.5 * (low[:, None] == high).sum()) / (len(low) * len(high)))
