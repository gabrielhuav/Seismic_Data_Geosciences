"""A space-time triggering (ETAS) model fitted with all the pairs of a catalogue, or with those that a limit keeps.

    rate at event i = background(place_i) + sum over the earlier events j of
                      k0 exp(a m_j) (1 + lag / c)^-p  q / (pi s_j^2) (1 + r^2 / s_j^2)^-(1 + q),        s_j = D exp(g m_j)

Units are days, kilometres and natural logarithms; ``m`` is the magnitude above the smallest one of the catalogue. ``r`` is the chord between
epicentres: the area of the sphere within a chord r is exactly pi r^2, so the integral of the spatial kernel has a closed form at any distance.
The background is a sum of Gaussians centred at the events, each one weighted by the probability that its event is a background event
(Zhuang et al., 2002); law and background are updated in turns until both stop moving. All the events of the catalogue are sources and targets.
"""
from collections import namedtuple
import time

import numpy as np
from numba import njit, prange
from scipy.optimize import brentq, minimize
from scipy.spatial import cKDTree

RADIUS_KM = 6367.3
WHOLE = 4 * RADIUS_KM ** 2                                                      # squared chord between antipodes
NAMES = ("k0", "alpha", "c", "p", "D", "gamma", "q")
START = np.array([3.0, 1.5, 0.02, 1.2, 0.3, 0.5, 0.8])
BOX = [(-12, 9), (-2, 6), (-14, 4), (0.3, 3), (-9, 8), (-2, 3), (-4, 3)]          # of the vector: ln k0, alpha, ln c, p, ln D, gamma, ln q

# width: standard deviation (km) of the Gaussian of each event in the background, or None for a background that is the same everywhere in ``area`` (km2)
Catalogue = namedtuple("Catalogue", "day place m magnitude span latitude longitude width area", defaults=(None, None))
# reach2: largest squared chord of each source or of all; longest: largest lag; match: the integral of the law covers the same region as the pairs
Limit = namedtuple("Limit", "reach2 longest match", defaults=(np.inf, np.inf, True))
NONE = Limit()


# ------------------------------------------------------------------------------------------------------------------------ catalogue
def on_sphere(latitude, longitude):
    phi, lam = np.radians(latitude), np.radians(longitude)
    return RADIUS_KM * np.column_stack((np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)))


def widths(place, neighbour, least_km):
    """Distance from every event to its ``neighbour``-th neighbour, at least ``least_km``."""
    return np.maximum(cKDTree(place).query(place, neighbour + 1, workers=-1)[0][:, -1], least_km)


def catalogue(microseconds, latitude, longitude, magnitude):
    """Events in order of time; the background has to be added (``widths`` or an area)."""
    order = np.argsort(microseconds, kind="stable")
    t = np.asarray(microseconds, np.int64)[order]
    latitude, longitude, magnitude = (np.asarray(x, float)[order] for x in (latitude, longitude, magnitude))
    place = on_sphere(latitude, longitude)
    day = (t - t[0]) / 86_400e6
    return Catalogue(day, place, magnitude - magnitude.min(), magnitude, float(day[-1]), latitude, longitude)


def until(events, days):
    """The events of the first ``days`` as a catalogue that ends there; its background has to be added again."""
    n = int(np.searchsorted(events.day, days, "right"))
    return Catalogue(events.day[:n], events.place[:n], events.m[:n], events.magnitude[:n], float(days), events.latitude[:n], events.longitude[:n])


def chord2(km):
    """Squared chord of an arc of ``km`` on the surface."""
    return np.where(np.asarray(km) < np.pi * RADIUS_KM, (2 * RADIUS_KM * np.sin(np.minimum(km, np.pi * RADIUS_KM) / (2 * RADIUS_KM))) ** 2, WHOLE)


# ------------------------------------------------------------------------------------------------------------------------ the law
def omori(x, p):
    """Integral of (1 + s)^-p from 0 to x and its derivative in p, for any p > 0."""
    L = np.log1p(x)
    z = (p - 1) * L
    small = np.abs(z) < 1e-3
    y = np.where(small, 1.0, z)
    return (L * np.where(small, 1 - z / 2 + z * z / 6, -np.expm1(-y) / y),
            L * L * np.where(small, -0.5 + z / 3 - z * z / 8, (np.exp(-y) * (1 + y) - 1) / y ** 2))


def beyond(reach2, m, law):
    """Share of the direct aftershocks that the law puts beyond the squared chord ``reach2``, and its derivatives in ln D, gamma and ln q."""
    D, g, q = law[4:]
    x = np.minimum(reach2, WHOLE) / (D * np.exp(g * m)) ** 2
    L = np.log1p(x)
    out = np.exp(-q * L)
    d = 2 * q * x / (1 + x) * out
    return out, d, d * m, -q * L * out


def expected(law, m, left, limit=NONE):
    """Direct aftershocks expected from every event within its remaining time ``left`` (days) and within the limit."""
    k0, a, c, p = law[:4]
    return k0 * c * np.exp(a * m) * omori(np.minimum(left, limit.longest) / c, p)[0] * (1 - beyond(limit.reach2, m, law)[0])


def lost(law, m, left, limit):
    """Share of the direct aftershocks expected on the whole sphere that the limit leaves out."""
    everything = expected(law, m, left)
    return 1 - expected(law, m, left, limit).sum() / everything.sum()


def to_law(v):
    return np.array([np.exp(v[0]), v[1], np.exp(v[2]), v[3], np.exp(v[4]), v[5], np.exp(v[6])])


def to_vector(law):
    return np.array([np.log(law[0]), law[1], np.log(law[2]), law[3], np.log(law[4]), law[5], np.log(law[6])])


def evaluate(v, engine, events, limit, background, opening=0.0):
    """Minus the log-likelihood per event, without the constant integral of the background, its gradient and the sums over the pairs. The background
    is held. The events before the day ``opening`` are only sources."""
    law = to_law(v)
    k0, a, c, p, D, g, q = law
    m, target, sums = events.m, events.day >= opening, engine.sums(law)
    n, o = target.sum(), sums[target]
    rate = background[target] + o[:, 0]
    s, sm, sl, si, sk, sw, swm = (o[:, :7] / rate[:, None]).sum(axis=0)
    integral = limit if limit.match else NONE
    out, out_D, out_g, out_q = beyond(integral.reach2, m, law)
    x, x0 = (np.minimum(age, integral.longest) / c for age in (events.span - events.day, np.maximum(opening - events.day, 0)))
    (H, H_p), (H0, H0_p), e = omori(x, p), omori(x0, p), k0 * c * np.exp(a * m)
    direct = e * (H - H0)
    E = direct * (1 - out)
    gradient = np.array([
        s - E.sum(),
        sm - (E * m).sum(),
        p * s - p * c * si - (E - e * (1 - out) * (x * np.exp(-p * np.log1p(x)) - x0 * np.exp(-p * np.log1p(x0)))).sum(),
        s * np.log(c) - sl * np.log(2) - (e * (H_p - H0_p) * (1 - out)).sum(),
        2 * q * s - 2 * (1 + q) * sw + (direct * out_D).sum(),
        2 * q * sm - 2 * (1 + q) * swm + (direct * out_g).sum(),
        s + 2 * q * (np.log(D) * s + g * sm) - q * sk * np.log(2) + (direct * out_q).sum()])
    return -(np.log(rate).sum() - E.sum()) / n, -gradient / n, sums


def climb(v, curve, *arguments):
    """Law of largest likelihood for a given background, by Newton steps on the gradient alone: in single precision the gradient is good to 1e-6 per
    event, but the likelihood is not good enough for a line search near its maximum. ``curve``, the second derivatives, is kept from one turn to the
    next. Returns also the largest component of the gradient and the sums at the law."""
    low, high = np.array(BOX).T
    _, slope, sums = evaluate(v, *arguments)
    for _ in range(12):
        free = ~((v <= low) & (slope > 0) | (v >= high) & (slope < 0))
        steepest = np.abs(slope[free]).max(initial=0)
        if steepest < 2e-6:
            break
        if curve is None:
            curve = np.array([evaluate(v + step, *arguments)[1] - slope for step in 1e-3 * np.eye(7)]) / 1e-3
            size, axes = np.linalg.eigh((curve + curve.T) / 2)
            curve = (axes * np.maximum(np.abs(size), 1e-4)) @ axes.T
        move = np.zeros(7)
        move[free] = -np.linalg.solve(curve[np.ix_(free, free)], slope[free])
        v = np.clip(v + move * min(1, 0.3 / np.abs(move).max()), low, high)
        _, slope, sums = evaluate(v, *arguments)
        if np.abs(slope[free]).max() > 0.3 * steepest:
            curve = None
    return v, curve, steepest, sums


LEAST = 1e-30                                                                   # background per km2 where all the Gaussians vanish


def rhythm(day, weight, begin, end, years):
    """Background in time divided by its mean between two days: Gaussians of ``years`` at the events, each one with a mass of one in between."""
    edges = np.linspace(begin, end, 2001)
    middle = (edges[1:] + edges[:-1]) / 2
    K = np.exp(-0.5 * ((middle[:, None] - middle) / (365.25 * years)) ** 2)
    w = (K / K.sum(axis=0)) @ np.histogram(day, edges, weights=weight)[0]
    return np.interp(day, middle, w / w.mean())


def fit(engine, events, limit=NONE, start=None, opening=0.0, years=None, own=False, most=1500, moves=(1e-3, 1e-6, 2e-5)):
    """Law and background by turns. ``engine`` gives the sums over the pairs kept and the smoothed background; ``start`` is an earlier result. The
    events before the day ``opening`` are only sources. With ``years`` the background also changes in time, smoothed with Gaussians of that width. An
    event is no evidence for its own background: its Gaussian does not count at its own place, unless ``own``.
    Stops when no component of the law moved more than ``moves[0]``, the background probabilities changed less than ``moves[1]`` on average and no
    component of the gradient per event is above ``moves[2]``, or after ``most`` passes over the pairs."""
    begin, passes, m, target = time.perf_counter(), engine.passes, events.m, events.day >= opening
    v, share = (to_vector(START), np.full(len(m), 0.5)) if start is None else (to_vector(start["law"]), start["share"])

    def ground(share):
        weight = np.where(target, share, 0.0)
        rate = np.maximum(engine.smooth(weight, own), LEAST) / (events.span - opening)
        return (rate if years is None else rate * rhythm(events.day, weight, opening, events.span, years)), weight.sum()

    (background, mass), curve, turn = ground(share), None, 0
    while True:
        rest = engine, events, limit, background, opening
        if turn:
            new, curve, slope, o = climb(v, curve, *rest)
        else:                                                                   # far from the maximum a line search is safer
            new = minimize(lambda v: evaluate(v, *rest)[:2], v, jac=True, method="L-BFGS-B", bounds=BOX,
                           options=dict(maxiter=6 if start else 40, maxls=8, maxcor=12, ftol=1e-7, gtol=1e-6)).x
            slope, o = np.inf, engine.sums(to_law(new))
        rate = background + o[:, 0]
        updated = background / rate
        last = float(np.abs(new - v).max()), float(np.abs(updated - share)[target].mean()), float(slope)
        v, share, used = new, updated, mass
        converged, turn = all(x < bound for x, bound in zip(last, moves)), turn + 1
        if converged or engine.passes - passes >= most:
            break
        background, mass = ground(share)
    law, cover = to_law(v), limit if limit.match else NONE
    E = expected(law, m, events.span - events.day, cover) - expected(law, m, np.maximum(opening - events.day, 0), cover)
    return dict(law=law, share=share, background=background, rate=rate, origin=np.where(o[:, 7] > background, o[:, 8].astype(np.int64), -1),
                pairs=float(o[:, 9].sum()), log_likelihood=float(np.log(rate[target]).sum() - E.sum() - used), expected=float(E.sum()),
                turns=turn, passes=engine.passes - passes, seconds=time.perf_counter() - begin, converged=converged, last=last)


def amplitudes(background, triggered, whole_background, whole_triggered):
    """Background probabilities of the fit in which only two factors are free, one on all the background and one on all the triggering.
    ``background`` and ``triggered`` are the rates at the events, ``whole_...`` the numbers of events that they expect. The maximum of the
    likelihood is the root of one equation in the ratio w of the two factors, so that it needs no further pass over the pairs."""
    def excess(log_w):
        share = background / (background + np.exp(-log_w) * triggered)
        return np.log(share.sum() / whole_background) - np.log(np.maximum((1 - share).sum(), 1e-300) / whole_triggered) - log_w

    if excess(30) >= 0:                                                         # the likelihood falls with any triggering at all
        return np.ones(len(background))
    log_w = brentq(excess, -30, 30, xtol=1e-10)
    return background / (background + np.exp(-log_w) * triggered)


# ------------------------------------------------------------------------------------------------------------------------ the region
def box(events):
    """Smallest box of latitude and longitude with all the events: south, north, west, width in degrees (it may cross the antimeridian)."""
    longitude = np.sort(np.mod(events.longitude, 360))
    gap = np.diff(longitude, append=longitude[0] + 360)
    k = int(np.argmax(gap))
    return events.latitude.min(), events.latitude.max(), longitude[(k + 1) % len(longitude)], 360 - gap[k]


def area(events):
    """Area of the box on the sphere (km2)."""
    south, north, _, width = box(events)
    return RADIUS_KM ** 2 * np.radians(width) * (np.sin(np.radians(north)) - np.sin(np.radians(south)))


def outside(events, law, draws=20, seed=0):
    """Share of the direct aftershocks expected by ``law`` that fall outside the box of the epicentres, from random draws of their places."""
    rng, (south, north, west, width) = np.random.default_rng(seed), box(events)
    count = expected(law, events.m, events.span - events.day)
    s2, total = (law[4] * np.exp(law[5] * events.m)) ** 2, 0.0
    for _ in range(draws):
        inside = -np.expm1(-law[6] * np.log1p(WHOLE / s2))
        r = np.sqrt(np.minimum(s2 * np.expm1(-np.log1p(-rng.random(len(s2)) * inside) / law[6]), WHOLE))
        place = _moved(events.place, 2 * RADIUS_KM * np.arcsin(r / (2 * RADIUS_KM)), 2 * np.pi * rng.random(len(s2)))
        latitude, longitude = np.degrees(np.arcsin(np.clip(place[:, 2] / RADIUS_KM, -1, 1))), np.degrees(np.arctan2(place[:, 1], place[:, 0]))
        total += count[(latitude < south) | (latitude > north) | (np.mod(longitude - west, 360) > width)].sum()
    return total / draws / count.sum()


# ------------------------------------------------------------------------------------------------------------------------ sums on the processor
@njit(parallel=True, cache=True)
def _list_sums(day, place, s2, height, m, start, source, p, e, c):
    n = len(day)
    out = np.zeros((n, 10))
    out[:, 8] = -1
    for i in prange(n):
        for o in range(start[i], start[i + 1]):
            j = source[o]
            lag = day[i] - day[j]
            if lag <= 0:
                continue
            z = (place[i, 0] - place[j, 0]) ** 2 + (place[i, 1] - place[j, 1]) ** 2 + (place[i, 2] - place[j, 2]) ** 2 + s2[j]
            l = np.log2(lag + c)
            k = np.log2(z)
            v = 2.0 ** (height[j] - p * l - e * k)
            w = v / z * s2[j]
            out[i, 0] += v
            out[i, 1] += v * m[j]
            out[i, 2] += v * l
            out[i, 3] += v / (lag + c)
            out[i, 4] += v * k
            out[i, 5] += w
            out[i, 6] += w * m[j]
            out[i, 9] += 1
            if v > out[i, 7]:
                out[i, 7], out[i, 8] = v, j
    return out


class Lists:
    """The same sums over a list of sources for every event, in double precision. ``card`` smooths the background."""

    def __init__(self, events, start, source, card):
        self.events, self.start, self.source, self.card, self.passes = events, start, source, card, 0

    def sums(self, law):
        k0, a, c, p, D, g, q = law
        s2 = (D * np.exp(g * self.events.m)) ** 2
        height = np.log2(k0 * c ** p * q / np.pi) + a * self.events.m / np.log(2) + q * np.log2(s2)
        self.passes += 1
        return _list_sums(self.events.day, self.events.place, s2, height, self.events.m, self.start, self.source, p, 1 + q, c)

    def smooth(self, weight, own=False):
        return self.card.smooth(weight, own)


@njit(parallel=True, cache=True)
def nearest_earlier(day, place, count):
    """The ``count`` nearest earlier events of every event, whatever their age: start of each list and sources."""
    n = len(day)
    start = np.zeros(n + 1, np.int64)
    for i in range(n):
        start[i + 1] = start[i] + min(i, count)
    source = np.empty(start[n], np.int64)
    for i in prange(n):
        k = start[i + 1] - start[i]
        best, who = np.full(k + 1, np.inf), np.empty(k + 1, np.int64)
        for j in range(i - 1, -1, -1):                                          # the latest one first: it wins a tie
            r2 = (place[i, 0] - place[j, 0]) ** 2 + (place[i, 1] - place[j, 1]) ** 2 + (place[i, 2] - place[j, 2]) ** 2
            if r2 < best[k - 1]:
                e = k - 1
                while e > 0 and best[e - 1] > r2:
                    best[e], who[e] = best[e - 1], who[e - 1]
                    e -= 1
                best[e], who[e] = r2, j
        source[start[i]:start[i + 1]] = who[:k]
    return start, source


# ------------------------------------------------------------------------------------------------------------------------ synthetic catalogues
def simulate(events, result, seed, reach2=WHOLE, longest=np.inf, most=4):
    """A catalogue drawn from a fitted model: background events at the places of ``events`` with their probabilities and Gaussians, uniform in time;
    magnitudes drawn from those of ``events``; aftershocks within the same time span and, if the law ends, within ``reach2`` and ``longest``.
    Returns time (microseconds), latitude, longitude, magnitude and the true parent of every event (-1: background)."""
    rng = np.random.default_rng(seed)
    law, share, least = result["law"], result["share"], events.magnitude.min()
    k0, a, c, p, D, g, q = law
    count = rng.poisson(share.sum())
    centre = rng.choice(len(share), count, p=share / share.sum())
    offset = rng.standard_normal((count, 2)) * events.width[centre, None]
    place = _moved(events.place[centre], np.hypot(*offset.T), np.arctan2(offset[:, 1], offset[:, 0]))
    day, magnitude = rng.random(count) * events.span, rng.choice(events.magnitude, count)
    parts, base, at = [(day, place, magnitude, np.full(count, -1))], 0, count
    while len(day):
        left = events.span - day
        children = rng.poisson(expected(law, magnitude - least, left, Limit(reach2, longest)))
        who = np.repeat(np.arange(len(day)), children)
        x = np.minimum(left[who], longest) / c
        u = rng.random(len(who))
        lag = c * (np.expm1(u * np.log1p(x)) if abs(p - 1) < 1e-6 else np.expm1(np.log1p(u * np.expm1((1 - p) * np.log1p(x))) / (1 - p)))
        s2 = (D * np.exp(g * (magnitude[who] - least))) ** 2
        inside = -np.expm1(-q * np.log1p(reach2 / s2))                       # share of the aftershocks within the reach
        r = np.sqrt(np.minimum(s2 * np.expm1(-np.log1p(-rng.random(len(who)) * inside) / q), reach2))
        place = _moved(place[who], 2 * RADIUS_KM * np.arcsin(r / (2 * RADIUS_KM)), 2 * np.pi * rng.random(len(who)))
        day, magnitude = day[who] + lag, rng.choice(events.magnitude, len(who))
        parts.append((day, place, magnitude, who + base))
        base, at = at, at + len(who)
        if at > most * len(share):
            raise RuntimeError(f"more than {most} times the events of the original catalogue")
    day, place, magnitude, parent = (np.concatenate(x) for x in zip(*parts))
    order = np.argsort(day, kind="stable")
    rank = np.empty(len(order), np.int64)
    rank[order] = np.arange(len(order))
    parent = np.where(parent >= 0, rank[parent], -1)[order]
    latitude, longitude = np.degrees(np.arcsin(place[:, 2] / RADIUS_KM)), np.degrees(np.arctan2(place[:, 1], place[:, 0]))
    return np.rint(day[order] * 86_400e6).astype(np.int64), latitude[order], longitude[order], magnitude[order], parent


def _moved(place, km, azimuth):
    """Places at an arc of ``km`` from the given ones, in the direction ``azimuth`` of the tangent plane."""
    up = place / RADIUS_KM
    axis = np.where(np.abs(up[:, 2:3]) < 0.9, [[0.0, 0.0, 1.0]], [[1.0, 0.0, 0.0]])
    east = np.cross(axis, up)
    east /= np.linalg.norm(east, axis=1, keepdims=True)
    along = np.cos(azimuth)[:, None] * east + np.sin(azimuth)[:, None] * np.cross(up, east)
    angle = (km / RADIUS_KM)[:, None]
    return RADIUS_KM * (np.cos(angle) * up + np.sin(angle) * along)
