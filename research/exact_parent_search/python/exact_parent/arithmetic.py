"""Numerical contract shared by every search in this package.

For a query i and an event j that occurred strictly earlier

    g   = (t_i - t_j) * f_j              f_j = 10**(-w * m_j)
    c2  = |p_j - p_i|**2                 p   = position, in units of the radius R
    eta = g * S(c2)                      S(c2) = max(r(c2), r_min)**d

Epicentral distance: p is on the unit sphere and r = 2 R asin(sqrt(c2) / 2), the great-circle
arc. Hypocentral distance: p is scaled by 1 - depth / R and r = R sqrt(c2), a straight line.
The parent of i is the event with the smallest eta; equal values go to the smallest index.

Every operation is IEEE 754 double precision in exactly that order, so "the smallest eta"
means the smallest *computed* value. Times are integer ticks (microseconds) stored in
doubles: differences are exact below 2**53 ticks.

``lower_table`` replaces S by a step function T that never exceeds it. A cell is the
binary exponent of c2 plus the leading ``SUB`` bits of its mantissa, so T is read with
one shift and one load: discarding a node or a candidate needs no square root, arcsine or
power. T is non-decreasing and deflated by 2**-40, far more than the error of the library
functions. Rounded sums, differences and products are monotone; therefore the computed
g_min * T[cell(c2_box)] never exceeds the computed eta of any event covered by g_min and
the box (proof in EXACTNESS.md).
"""
import math

import numpy as np
from numba import njit

RADIUS_M = 6_367_300.0
SUB = 6                                   # mantissa bits that define a cell
EMIN, EMAX = -80, 2                       # binary exponents of c2 covered; c2 is at most about 4
_SHIFT = 52 - SUB
_OFFSET = (EMIN + 1023) << SUB
CELLS = ((EMAX - EMIN + 1) << SUB) + 1    # cell 0 holds everything below 2**EMIN
DEFLATE = 1.0 - 2.0 ** -40


@njit(inline="always")
def cell(c2):
    k = (np.float64(c2).view(np.int64) >> _SHIFT) - _OFFSET + 1
    return k if k > 0 else 0


@njit(inline="always")
def spatial_factor(c2, d, r_min, arc):
    r = math.sqrt(c2)
    if arc:
        r = 2.0 * math.asin(min(1.0, 0.5 * r))
    r *= RADIUS_M
    if r < r_min:
        r = r_min
    return r ** d


@njit(cache=True)
def lower_table(d, r_min, arc):
    """T[k] <= S(c2) for every c2 in cell k; non-decreasing in k."""
    table = np.empty(CELLS)
    table[0] = r_min ** d * DEFLATE if r_min > 0 else 0.0
    for k in range(1, CELLS):
        edge = np.int64((k - 1 + _OFFSET) << _SHIFT).view(np.float64)
        value = spatial_factor(edge, d, r_min, arc) * DEFLATE
        table[k] = value if value > table[k - 1] else table[k - 1]
    return table


def positions(lat_deg, lon_deg, depth_km=None):
    """(n, 3) positions in units of R; longitudes -180 and 180 are the same meridian."""
    lat = np.radians(np.asarray(lat_deg, dtype=np.float64))
    lon = np.asarray(lon_deg, dtype=np.float64)
    lon = np.radians(np.where(lon == -180.0, 180.0, lon))
    p = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=1)
    if depth_km is not None:
        p *= (1.0 - np.asarray(depth_km, dtype=np.float64) * 1000.0 / RADIUS_M)[:, None]
    return np.ascontiguousarray(p)


def magnitude_weight(magnitude, w):
    return 10.0 ** (-float(w) * np.asarray(magnitude, dtype=np.float64))
