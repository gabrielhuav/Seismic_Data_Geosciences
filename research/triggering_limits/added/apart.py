"""The triggering model once more, written apart from the study to check it: it imports neither model.py nor card.py.

Double loops over the pairs in double precision on the processor, integrals by quadrature instead of closed forms, Newton steps with a numerical Hessian, and
Anderson steps between law and background. It is far too slow for the external catalogues. compare_apart.py uses it on two development catalogues."""
import math
import pathlib
import time

import numpy as np
from numba import njit, prange

R = 6367.3
PREPARED = pathlib.Path(__file__).resolve().parents[3] / "outputs" / "exact_parent_search" / "prepared"
OPEN = {"usgs-m35", "ssn-m45", "ssn-m35", "nrcan-full"}


class Cat:
    pass


def make(t_us, lat, lon, mag, width_nb=20, width_min=5.0, floor=None, span=None, origin=None):
    k = np.lexsort((np.arange(len(t_us)), np.asarray(t_us)))            # time, then original order
    e = Cat()
    e.t = np.asarray(t_us, np.int64)[k]; e.lat = np.asarray(lat, float)[k]; e.lon = np.asarray(lon, float)[k]; e.mag = np.asarray(mag, float)[k]
    e.order = k
    e.n = len(k)
    e.day = (e.t - (e.t[0] if origin is None else origin)) / 86400e6
    e.span = e.day[-1] if span is None else span
    e.m = e.mag - (e.mag.min() if floor is None else floor)
    a, b = np.deg2rad(e.lat), np.deg2rad(e.lon)
    e.x = np.stack([R * np.cos(a) * np.cos(b), R * np.cos(a) * np.sin(b), R * np.sin(a)], 1)
    e.w = np.maximum(knn(e.x, width_nb), width_min)
    return e


def load(name, floor, width_nb, width_min):
    """of the events with exactly the same epicentre only the largest one enters, the first one of several equally large"""
    assert name in OPEN
    z = np.load(PREPARED / (name + ".npz"))
    t, la, lo, mg = z["t_us"], z["lat"], z["lon"], z["mag"]
    ok = ~np.isnan(mg) & (np.nan_to_num(mg, nan=-9.0) > floor - 1e-9)
    t, la, lo, mg = t[ok], la[ok], lo[ok], mg[ok]
    best = {}
    for i in sorted(range(len(t)), key=lambda i: (t[i], i)):
        place = (la[i], lo[i])
        if place not in best or mg[i] > mg[best[place]]:
            best[place] = i
    keep = np.array(sorted(best.values()))
    return make(t[keep], la[keep], lo[keep], mg[keep], width_nb, width_min)


@njit(parallel=True, cache=True)
def knn(x, k):
    """distance to the k-th neighbour (itself not counted), by brute force"""
    n = len(x); out = np.empty(n)
    for i in prange(n):
        d = np.empty(n)
        for j in range(n):
            d[j] = (x[i, 0] - x[j, 0]) ** 2 + (x[i, 1] - x[j, 1]) ** 2 + (x[i, 2] - x[j, 2]) ** 2
        d[i] = -1.0
        out[i] = math.sqrt(np.partition(d, k)[k])
    return out


def arc2(km):
    """squared chord of an arc of km"""
    a = np.minimum(np.asarray(km, float), math.pi * R)
    return 2 * R * R * (1 - np.cos(a / R)) if np.ndim(a) == 0 and a > 100 else (2 * R * np.sin(a / (2 * R))) ** 2


@njit(parallel=True, cache=True)
def smooth(x, src, wsrc, share, T, own=False):
    """background per day and km2 at x, from the Gaussians at src; without that of the event itself when the places are the same list and own is false"""
    n = len(x); out = np.empty(n)
    for i in prange(n):
        s = 0.0
        for j in range(len(src)):
            if j == i and not own:
                continue
            r2 = (x[i, 0] - src[j, 0]) ** 2 + (x[i, 1] - src[j, 1]) ** 2 + (x[i, 2] - src[j, 2]) ** 2
            s += share[j] / (2 * math.pi * wsrc[j] ** 2) * math.exp(-r2 / (2 * wsrc[j] ** 2))
        out[i] = s / T
    return out


@njit(parallel=True, cache=True)
def pairs(day, x, m, law, reach2, longest, mu):
    """for every event: rate of aftershocks, sum of rate * d ln rate / d vector (7), largest term, its source, pairs.
    vector = ln k0, alpha, ln c, p, ln D, gamma, ln q"""
    k0, a, c, p, D, g, q = law
    n = len(day)
    out = np.zeros((n, 11))
    pre = np.empty(n); s2 = np.empty(n)
    for j in range(n):
        s2[j] = (D * math.exp(g * m[j])) ** 2
        pre[j] = k0 * math.exp(a * m[j]) * q / (math.pi * s2[j])
    for i in prange(n):
        tot = 0.0; g1 = 0.0; g2 = 0.0; g3 = 0.0; g4 = 0.0; g5 = 0.0; g6 = 0.0; top = 0.0; who = -1; cnt = 0
        first = np.searchsorted(day[:i], day[i] - longest - 1e-6) if longest < 1e17 else 0
        for j in range(first, i):                                               # events are in order of time
            lag = day[i] - day[j]
            if not (lag > 0.0) or lag > longest:
                continue
            r2 = (x[i, 0] - x[j, 0]) ** 2 + (x[i, 1] - x[j, 1]) ** 2 + (x[i, 2] - x[j, 2]) ** 2
            if r2 > reach2[j]:
                continue
            lt = math.log1p(lag / c); lr = math.log1p(r2 / s2[j])
            v = pre[j] * math.exp(-p * lt - (1 + q) * lr)
            tot += v; cnt += 1
            g1 += v * m[j]
            g2 += v * p * (lag / c) / (1 + lag / c)
            g3 -= v * lt
            h = -2 + 2 * (1 + q) * (r2 / s2[j]) / (1 + r2 / s2[j])
            g4 += v * h
            g5 += v * h * m[j]
            g6 += v * (1 - q * lr)
            if v > top:
                top = v; who = j
        out[i, 0] = tot; out[i, 1] = tot; out[i, 2] = g1; out[i, 3] = g2; out[i, 4] = g3; out[i, 5] = g4; out[i, 6] = g5; out[i, 7] = g6
        out[i, 8] = top; out[i, 9] = who; out[i, 10] = cnt
    return out


GX, GW = np.polynomial.legendre.leggauss(40)


def time_part(T, c, p):
    """integral over 0..T of (1+t/c)^-p dt and its derivatives in ln c and p, by quadrature in y = ln(1+t/c), four panels"""
    T = np.asarray(T, float); Y = np.log1p(T / c)[:, None]
    H = np.zeros(len(T)); Hc = np.zeros(len(T)); Hp = np.zeros(len(T))
    for b in range(4):
        y = Y * (b + 0.5 + 0.5 * GX[None]) / 4; w = Y * GW[None] / 8
        t = c * np.expm1(y); f = np.exp(-p * y); jac = c * np.exp(y)            # dt = c e^y dy
        H += (w * f * jac).sum(1)
        Hc += (w * f * jac * p * (t / c) / (1 + t / c)).sum(1)                  # d/d ln c of (1+t/c)^-p at fixed t
        Hp += (w * f * jac * -y).sum(1)
    return H, Hc, Hp


def space_part(theta, s, q):
    """integral over the spherical cap of angle theta of q/(pi s2)(1+r2/s2)^-(1+q), r chord, and derivatives in ln s and ln q; quadrature over the angle"""
    theta = np.asarray(theta, float); s = np.asarray(s, float)
    a0 = s / R                                                                  # scale of the kernel as an angle
    Y = np.log1p(theta / a0)[:, None]
    S = np.zeros(len(s)); Ss = np.zeros(len(s)); Sq = np.zeros(len(s))
    P = 24
    for b in range(P):
        y = Y * (b + 0.5 + 0.5 * GX[None]) / P; w = Y * GW[None] / (2 * P)
        th = a0[:, None] * np.expm1(y); jac = a0[:, None] * np.exp(y)
        r2 = (2 * R * np.sin(th / 2)) ** 2; z = r2 / s[:, None] ** 2
        f = q / (math.pi * s[:, None] ** 2) * (1 + z) ** (-1 - q) * 2 * math.pi * R * R * np.sin(th) * jac * w
        S += f.sum(1)
        Ss += (f * (-2 + 2 * (1 + q) * z / (1 + z))).sum(1)
        Sq += (f * (1 - q * np.log1p(z))).sum(1)
    return S, Ss, Sq


def expected(law, m, left, theta=None, longest=np.inf, whole=False):
    """expected direct aftershocks of every event and derivatives in the vector (n x 7), all by numerical integration.
    theta: angle of the reach of every event (None: whole sphere)"""
    k0, a, c, p, D, g, q = law
    n = len(m)
    if theta is None or whole:
        theta = np.full(n, math.pi)
    T = np.asarray(left) if whole else np.minimum(left, longest)
    H, Hc, Hp = time_part(T, c, p)
    key, inv = np.unique(np.stack([m, np.broadcast_to(theta, n)], 1), axis=0, return_inverse=True)
    inv = np.ravel(inv)
    S, Ss, Sq = space_part(key[:, 1], D * np.exp(g * key[:, 0]), q)
    S, Ss, Sq = S[inv], Ss[inv], Sq[inv]
    A = k0 * np.exp(a * m)
    E = A * H * S
    G = np.stack([E, E * m, A * Hc * S, A * Hp * S, A * H * Ss, A * H * Ss * m, A * H * Sq], 1)
    return E, G


class Lim:
    """arc in km of every source (or one number), largest lag, matched or whole"""
    def __init__(self, km=None, longest=np.inf, matched=True):
        self.km, self.longest, self.matched = km, longest, matched

    def angle(self, n):
        return None if self.km is None else np.minimum(np.broadcast_to(np.asarray(self.km, float), n) / R, math.pi)

    def reach2(self, n):
        return np.full(n, np.inf) if self.km is None else (2 * R * np.sin(self.angle(n) / 2)) ** 2


FREE = Lim()


def wc_length(mag, count):
    return count * np.power(10.0, 0.59 * mag - 2.44)


def law_of(v):
    return np.array([math.exp(v[0]), v[1], math.exp(v[2]), v[3], math.exp(v[4]), v[5], math.exp(v[6])])


def vec_of(l):
    return np.array([math.log(l[0]), l[1], math.log(l[2]), l[3], math.log(l[4]), l[5], math.log(l[6])])


def loglik(v, e, lim, mu, mass, want=False):
    """log-likelihood (with minus the integral of the background, `mass`) and its gradient in the vector"""
    law = law_of(v)
    o = pairs(e.day, e.x, e.m, law, lim.reach2(e.n), lim.longest, mu)
    rate = mu + o[:, 0]
    E, G = expected(law, e.m, e.span - e.day, lim.angle(e.n), lim.longest, whole=not lim.matched)
    f = math.fsum(np.log(rate)) - math.fsum(E) - mass
    g = (o[:, 1:8] / rate[:, None]).sum(0) - G.sum(0)
    return (f, g, o, rate, E) if want else (f, g)


def hessian(v, e, lim, mu, h=1e-4):
    H = np.zeros((7, 7))
    for k in range(7):
        d = np.zeros(7); d[k] = h
        H[k] = (loglik(v + d, e, lim, mu, 0.0)[1] - loglik(v - d, e, lim, mu, 0.0)[1]) / (2 * h)
    return (H + H.T) / 2


def climb(v, e, lim, mu, H=None, tol=1e-9, most=60, verbose=False):
    """Newton with a frozen Hessian that is renewed when progress is slow; returns the maximum of the likelihood for a fixed background"""
    f, g = loglik(v, e, lim, mu, 0.0)
    if H is None:
        H = hessian(v, e, lim, mu)
    renewed = 0
    for it in range(most):
        if np.abs(g).max() / e.n < tol:
            break
        w, U = np.linalg.eigh(H)
        w = -np.maximum(np.abs(w), 1e-6 * np.abs(w).max())
        step = -(U @ ((U.T @ g) / w))
        step *= min(1.0, 0.5 / np.abs(step).max())
        t, ok = 1.0, False
        for _ in range(12):
            f1, g1 = loglik(v + t * step, e, lim, mu, 0.0)
            if f1 > f - 1e-9 * abs(f) * 1e-3 and (f1 > f or np.abs(g1).max() < np.abs(g).max()):
                ok = True; break
            t /= 3
        if not ok:
            if renewed > 3:
                break
            H = hessian(v, e, lim, mu); renewed += 1; continue
        slow = np.abs(g1).max() > 0.2 * np.abs(g).max()
        v, f, g = v + t * step, f1, g1
        if slow:
            H = hessian(v, e, lim, mu); renewed += 1
    return v, f, g, H, it


def fit(e, lim=FREE, v=None, share=None, tol=1e-9, turns=400, seconds=3000, verbose=False, mu_fixed=None):
    """law and background by turns, to a much tighter end than the study: mean change of the shares below tol; Aitken/Anderson steps on logit(share)"""
    t0 = time.time()
    if v is None:
        v = vec_of([2.0, 1.0, 0.01, 1.1, 3.0, 0.4, 0.9])
    if share is None:
        share = np.full(e.n, 0.5)
    H = None; X = []; F = []; hist = []
    for turn in range(turns):
        mu = smooth(e.x, e.x, e.w, share, e.span) if mu_fixed is None else mu_fixed
        v, f, g, H, it = climb(v, e, lim, mu, H, tol=max(1e-11, min(1e-5, 1e-3 * (hist[-1][0] if hist else 1))))
        _, _, o, rate, E = loglik(v, e, lim, mu, 0.0, want=True)
        new = mu / rate
        change = np.abs(new - share).mean(); hist.append((change, new.mean() - share.mean()))
        if verbose:
            print(turn, it, "share", new.mean(), "change", change, "law", np.round(law_of(v), 5), round(time.time() - t0, 1), flush=True)
        if change < tol or mu_fixed is not None or time.time() - t0 > seconds:
            break
        # Anderson acceleration (depth 6), kept inside (0, 1)
        X.append(share.copy()); F.append(new - share)
        if len(X) > 6:
            X.pop(0); F.pop(0)
        if len(X) >= 3:
            dF = np.stack([F[k + 1] - F[k] for k in range(len(F) - 1)], 1); dX = np.stack([X[k + 1] - X[k] for k in range(len(X) - 1)], 1)
            coef = np.linalg.lstsq(dF, F[-1], rcond=1e-10)[0]
            cand = X[-1] + F[-1] - (dX + dF) @ coef
            cand = np.where((cand > 0) & (cand <= 1), cand, new)
            share = cand
        else:
            share = new
    mass = share.sum() if mu_fixed is None else np.nan
    return dict(v=v, law=law_of(v), share=new, mu=mu, rate=rate, E=E, f=f - (mass if mass == mass else 0.0), g=g, turns=turn + 1, change=change,
                origin=np.where(o[:, 8] > mu, o[:, 9].astype(int), -1), pairs=o[:, 10].sum(), hist=hist, H=H, o=o, seconds=time.time() - t0)
