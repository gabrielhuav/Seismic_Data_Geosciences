"""Added after the freeze (section 9 of the protocol): the fits without the days after large events, when catalogues miss many aftershocks.

    python windows.py --check                      derivatives against differences and the integral over the windows against a numerical one
    python windows.py --out ../results/added

A window opens at every event at least 3.5 units above the smallest magnitude and lasts 3 days, or 30 days if the event is at least 4.5 units above. The events
inside a window still trigger later ones, but the model does not have to explain them: they are no targets, and the integral of the rate leaves the windows out.
Everything else is as in the study."""
import argparse
from collections import namedtuple
import pathlib
import sys
import time

import numpy as np
from numba import njit, prange
from scipy.integrate import quad
from scipy.optimize import minimize

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import model                                                                  # noqa: E402
import run                                                                    # noqa: E402

RULE = ((3.5, 3.0), (4.5, 30.0))                                                # units above the smallest magnitude, days
LIMITS = ("100 lengths, whole", "100 km, matched", "300 days, matched", "1000 days, matched", "300 days, whole")
Gaps = namedtuple("Gaps", "window target")                                      # disjoint windows (days) and the events outside them


def gaps(events, rule=RULE):
    found = sorted((day, min(day + days, events.span)) for above, days in rule for day in events.day[events.m >= above - 1e-9])
    merged = []
    for begin, end in found:
        if merged and begin <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([begin, end])
    window, target = np.array(merged, float).reshape(-1, 2), np.ones(len(events.m), bool)
    for begin, end in window:                                                   # the event that opens the window stays a target
        target &= ~((events.day > begin) & (events.day <= end))
    return Gaps(window, target)


@njit(parallel=True, cache=True)
def _hidden(day, window, longest, c, p):
    """For every source, over the windows: integral of (1 + s)^-p, its derivative in p, and sum of x (1 + x)^-p at the ends minus the same at the beginnings."""
    out = np.zeros((len(day), 3))
    for j in prange(len(day)):
        for k in range(len(window)):
            for side in range(2):
                x, sign = min(max(window[k, side] - day[j], 0.0), longest) / c, 1.0 if side else -1.0
                if x > 0:
                    L = np.log1p(x)
                    z = (p - 1) * L
                    if abs(z) < 1e-3:
                        out[j, 0] += sign * L * (1 - z / 2 + z * z / 6)
                        out[j, 1] += sign * L * L * (-0.5 + z / 3 - z * z / 8)
                    else:
                        out[j, 0] -= sign * L * np.expm1(-z) / z
                        out[j, 1] += sign * L * L * (np.exp(-z) * (1 + z) - 1) / z ** 2
                    out[j, 2] += sign * x * np.exp(-p * L)
    return out


def evaluate(v, engine, events, limit, background, holes):
    """``model.evaluate`` without the targets and the time of the windows."""
    law = model.to_law(v)
    k0, a, c, p, D, g, q = law
    m, sums = events.m, engine.sums(law)
    n, o = holes.target.sum(), sums[holes.target]
    rate = background[holes.target] + o[:, 0]
    s, sm, sl, si, sk, sw, swm = (o[:, :7] / rate[:, None]).sum(axis=0)
    integral = limit if limit.match else model.NONE
    out, out_D, out_g, out_q = model.beyond(integral.reach2, m, law)
    x = np.minimum(events.span - events.day, integral.longest) / c
    (H, H_p), hidden, e = model.omori(x, p), _hidden(events.day, holes.window, min(float(integral.longest), 1e9), c, p), k0 * c * np.exp(a * m)
    direct = e * (H - hidden[:, 0])
    E = direct * (1 - out)
    gradient = np.array([
        s - E.sum(),
        sm - (E * m).sum(),
        p * s - p * c * si - (E - e * (1 - out) * (x * np.exp(-p * np.log1p(x)) - hidden[:, 2])).sum(),
        s * np.log(c) - sl * np.log(2) - (e * (H_p - hidden[:, 1]) * (1 - out)).sum(),
        2 * q * s - 2 * (1 + q) * sw + (direct * out_D).sum(),
        2 * q * sm - 2 * (1 + q) * swm + (direct * out_g).sum(),
        s + 2 * q * (np.log(D) * s + g * sm) - q * sk * np.log(2) + (direct * out_q).sum()])
    return -(np.log(rate).sum() - E.sum()) / n, -gradient / n, sums


def fit(engine, events, holes, limit=model.NONE, start=None, most=1500, moves=(1e-3, 1e-6, 2e-5)):
    """``model.fit`` with windows: law and background by turns, with the same rule to stop."""
    begin, passes, target, clear = time.perf_counter(), engine.passes, holes.target, events.span - np.diff(holes.window).sum()
    v, share = (model.to_vector(model.START), np.full(len(target), 0.5)) if start is None else (model.to_vector(start["law"]), start["share"])

    def ground(share):
        weight = np.where(target, share, 0.0)
        return np.maximum(engine.smooth(weight), model.LEAST) / clear, weight.sum()

    (background, mass), curve, turn = ground(share), None, 0
    while True:
        rest = engine, events, limit, background, holes
        if turn:
            new, curve, slope, o = model.climb(v, curve, *rest)
        else:
            new = minimize(lambda v: evaluate(v, *rest)[:2], v, jac=True, method="L-BFGS-B", bounds=model.BOX,
                           options=dict(maxiter=6 if start else 40, maxls=8, maxcor=12, ftol=1e-7, gtol=1e-6)).x
            slope, o = np.inf, engine.sums(model.to_law(new))
        rate = background + o[:, 0]
        updated = background / rate
        last = float(np.abs(new - v).max()), float(np.abs(updated - share)[target].mean()), float(slope)
        v, share, used = new, updated, mass
        converged, turn = all(x < bound for x, bound in zip(last, moves)), turn + 1
        if converged or engine.passes - passes >= most:
            break
        background, mass = ground(share)
    value = evaluate(v, engine, events, limit, background, holes)[0]
    return dict(law=model.to_law(v), share=share, background=background, rate=rate, origin=np.where(o[:, 7] > background, o[:, 8].astype(np.int64), -1),
                pairs=float(o[:, 9].sum()), log_likelihood=float(-value * target.sum() - used), expected=float(np.log(rate[target]).sum() + value * target.sum()),
                turns=turn, passes=engine.passes - passes, seconds=time.perf_counter() - begin, converged=converged, last=last)


model.evaluate = evaluate                                                       # model.climb takes its Newton steps on this one


def check():
    """A small synthetic catalogue with three windows."""
    rng = np.random.default_rng(5)
    n = 2000
    t = np.sort(rng.integers(0, 900 * 86_400_000_000, n))
    events = common.catalogue(t, 33 + 3 * rng.random(n), -118 + 3 * rng.random(n), 2 + rng.exponential(0.45, n))
    events = events._replace(width=common.widths(events.place, 5, 1.0))
    holes = gaps(events, ((2.5, 3.0), (3.2, 30.0)))
    print(len(holes.window), "windows,", round(np.diff(holes.window).sum(), 1), "days,", int((~holes.target).sum()), "events inside")
    law, card = np.array([0.4, 1.1, 0.02, 1.13, 0.8, 0.4, 0.7]), common.on_card(events)
    for longest in (np.inf, 100.0):
        hidden, worst = _hidden(events.day, holes.window, min(longest, 1e9), law[2], law[3]), 0.0
        for j in range(0, n, 97):
            total = 0.0
            for begin, end in holes.window:
                low, high = (min(max(edge - events.day[j], 0.0), longest) / law[2] for edge in (begin, end))
                total += quad(lambda y: np.exp(y - law[3] * np.log1p(np.expm1(y))), np.log1p(low), np.log1p(high), epsabs=1e-12, epsrel=1e-12)[0]
            worst = max(worst, abs(total - hidden[j, 0]))
        assert worst < 1e-8, worst
    background = card.smooth(np.full(n, 0.4)) / (events.span - np.diff(holes.window).sum()) + 1e-9
    for limit in (model.NONE, model.Limit(float(common.chord2(60)), 200.0, True), model.Limit(float(common.chord2(60)), 200.0, False)):
        card.keep(limit.reach2, limit.longest)
        v = model.to_vector(law)
        slope = evaluate(v, card, events, limit, background, holes)[1]
        other = [(evaluate(v + step, card, events, limit, background, holes)[0] - evaluate(v - step, card, events, limit, background, holes)[0]) / 0.02 for step in 0.01 * np.eye(7)]
        print("largest difference between the derivatives and the differences:", f"{np.abs(slope - other).max():.1e}", "of", f"{np.abs(slope).max():.1e}")
        assert np.abs(slope - other).max() < 2e-3 * max(1, np.abs(slope).max())
    whole, none = fit(card, events, holes), Gaps(np.zeros((0, 2)), np.ones(n, bool))
    print("with windows: share", round(whole["share"][holes.target].mean(), 4), "converged", whole["converged"], "expected + background - targets",
          round(whole["expected"] + whole["share"][holes.target].sum() - holes.target.sum(), 3))
    card.keep()
    plain = fit(card, events, none)
    print("without windows: share", round(plain["share"].mean(), 6), "log-likelihood", round(plain["log_likelihood"], 3))
    card.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    if options.check:
        return check()
    results, rows = PACKAGE / "results", {}
    for name, floors in common.EXTERNAL.items():
        floor, best = common.main_of(floors), common.chosen(name, results)
        events, reference = common.smoothed(common.load(name, floor), best), run.kept(name, floor, results)
        holes, card, table, body = gaps(events), common.on_card(events), common.limits(events), {}
        target = holes.target
        whole = fit(card, events, holes, start=reference)
        for label in LIMITS:
            limit = table[label]
            card.keep(limit.reach2, limit.longest)
            result = fit(card, events, holes, limit, whole)
            body[label] = {**run.parts(result), "background_share": float(result["share"][target].mean()),
                           "change_percent": 100 * (result["share"][target].mean() / whole["share"][target].mean() - 1),
                           "same_origin": float((result["origin"] == whole["origin"])[target].mean())}
        card.close()
        rows[name] = {"smallest_magnitude": floor, "background": best, "windows": len(holes.window), "days_left_out": float(np.diff(holes.window).sum()),
                      "events_left_out_percent": 100 * float((~target).mean()),
                      "complete": {**run.parts(whole), "background_share": float(whole["share"][target].mean()),
                                   "change_percent": 100 * (whole["share"][target].mean() / reference["share"][target].mean() - 1)}, "limits": body}
        run.say(name, floor, len(holes.window), "windows", round(rows[name]["days_left_out"]), "days", round(rows[name]["events_left_out_percent"], 1), "% of the events; share",
                round(rows[name]["complete"]["background_share"], 4), {label: (round(row["change_percent"], 1), run.sound(row)) for label, row in body.items()})
    common.write_json(options.out / "windows.json", {"rule": [list(row) for row in RULE], "catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
