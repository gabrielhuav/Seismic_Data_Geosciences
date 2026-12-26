"""Added after the freeze (section 9 of the protocol): does an old event still act like a parent, so that more events follow a larger one?

    python old_parents.py --out ../results/added [--draws 5] [--only scsn-hs2011 ...] [--part observed|main|synthetic]

The test with later events shows that a law with an end loses information, but an old event can help to predict later ones for two reasons: because it still triggers, or because
it marks a place that stays active. In the first case its magnitude has to count as it does for recent events; in the second one it need not. In the law of the article the
magnitude counts in the same way at every lag, exp(alpha m), so that it cannot tell. Here two wider forms are fitted, together with the background and with all the pairs:

own law     The pairs with a lag above a boundary (1, 10, 100, 300 or 1000 days) have their own number of aftershocks, alpha, p, D, gamma and q; only c is common.
growing p   p = p0 + kappa m, with m above the smallest magnitude: with kappa > 0 the aftershocks of larger events die out faster, and alpha falls with the logarithm of the lag.

Both contain the law of the article. The errors come from the second derivatives of the likelihood with the background held. Each form is also fitted on the first 70 % of the time
and compared with the law of the article on the later events, as in later_ends.py. The same steps are repeated on synthetic catalogues of four kinds:

no end      the law of the article without an end and its background;
places      a law that ends at 300 days and small sources of the background that are active for years (control_patches.py);
growing p   the second form as it was fitted;
ruptures    the law of the article without an end, but every aftershock starts from a random point of a straight rupture of its parent with the length of Wells and
            Coppersmith (1994), while the fits take the parent for a point.

The largest smallest magnitude of each catalogue is used. The main one, and the synthetic catalogues, were calculated for HS2011 and GC2025 only, for want of time.
Every catalogue has its own file, so the program can be stopped and started again. The kernel of the card is changed to take a decay that depends on the magnitude; its sums for the parent of each event are left out."""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile
import time

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import card                                                                   # noqa: E402
import control_local                                                          # noqa: E402
import control_patches                                                        # noqa: E402
import model                                                                  # noqa: E402
import run                                                                    # noqa: E402
from later_blocks import BLOCKS, error                                        # noqa: E402

BOUNDARIES, WORLDS = (1, 10, 100, 300, 1000), ("no end", "places", "growing p", "ruptures")
TESTED = ("scsn-hs2011", "scsn-gc2025")                                         # with the main magnitude too, and with synthetic catalogues
OWN = ("alpha", "p", "D", "gamma", "q")
MOVES, MOST = (2e-3, 2e-6, 2e-5), 1500                                          # as in model.fit, with a law that has more numbers

for old, new in ((b"float c, float longest) {", b"float c, float longest, float kappa) {"), (b"double g[8] = {0, 0, 0, 0, 0, 0, 0, 0};", b"double g[9] = {0, 0, 0, 0, 0, 0, 0, 0, 0};"),
                 (b"s6 = 0; int kept = 0, stop", b"s6 = 0, s7 = 0, s8 = 0; int stop"), (b"exp2f(u.a - p * a - e * k)", b"exp2f(u.a - (p + kappa * u.m) * a - e * k)"),
                 (b"s6 += w * u.m; kept += keep;", b"s6 += w * u.m; s7 += v * u.m * a; s8 += v * u.m / l;"), (b"      if (v > top) { top = v; who = j; }\n", b""),
                 (b"g[7] += kept;", b"g[7] += s7; g[8] += s8;"), (b"  if (top > o[7]) { o[7] = top; o[8] = who; }\n  o[9] += g[7];\n", b"  o[7] += g[7]; o[8] += g[8];\n")):
    assert card.SOURCE.count(old) == 1, old
    card.SOURCE = card.SOURCE.replace(old, new)                                  # before the first catalogue goes to the card


def sums(self, law):
    """Card.sums for a law of seven or eight numbers. Columns 7 and 8: rate * m * log2(lag + c) and rate * m / (lag + c)."""
    k0, a, c, p, D, g, q, kappa = np.append(law, 0.0)[:8]
    n, s2, driver, C = self.n, (D * np.exp(g * self.m)) ** 2, card._driver, card.C
    self.place[:n, 3] = s2
    self.event["a"][:n] = np.log2(k0 * q / np.pi) + (p + kappa * self.m) * np.log2(c) + a * self.m / np.log(2) + q * np.log2(s2)
    for name, array in (("place", self.place), ("event", self.event), ("out", self.blank)):
        driver.put(self.at[name], array)
    for i0 in range(0, self.size, card.BLOCK):
        i1 = min(i0 + card.BLOCK, self.size)
        for j0 in range(0, i1, card.STEP):
            driver.run("rates", i1 - i0, *(self.at[k] for k in ("place", "event", "reach", "out")), C.c_int(i0), C.c_int(j0), C.c_int(min(i1, j0 + card.STEP)),
                       C.c_float(p), C.c_float(1 + q), C.c_float(c), C.c_float(self.longest), C.c_float(kappa))
    driver.get(self.host, self.at["out"])
    self.passes += 1
    return self.host[:n].copy()


card.Card.sums = sums


# ------------------------------------------------------------------------------------------------------------------------ the two forms
def expected(law, m, age, since=0.0):
    """Direct aftershocks of every event from the lag ``since`` to ``age``, on the whole sphere."""
    k0, a, c, p, D, g, q, kappa = np.append(law, 0.0)[:8]
    pj, age = p + kappa * m, np.maximum(age, since)
    return k0 * c * np.exp(a * m) * (model.omori(age / c, pj)[0] - model.omori(since / c, pj)[0]) * (1 - model.beyond(np.inf, m, (0, 0, 0, 0, D, g, q))[0])


def slopes(o, rate, m, law, x, x0):
    """Expected events and derivatives of the log-likelihood in ln k0, alpha, ln c, p, ln D, gamma, ln q and kappa, for the pairs with lags from c x0 to c x."""
    k0, a, c, p, D, g, q, kappa = law
    s, sm, sl, si, sk, sw, swm, sml, smi = (o[:, :9] / rate[:, None]).sum(axis=0)
    out, out_D, out_g, out_q = model.beyond(np.inf, m, law[:7])
    pj = p + kappa * m
    (H, H_p), (H0, H0_p), e = model.omori(x, pj), model.omori(x0, pj), k0 * c * np.exp(a * m)
    direct = e * (H - H0)
    E, turned = direct * (1 - out), e * (H_p - H0_p) * (1 - out)
    return E.sum(), np.array([
        s - E.sum(), sm - (E * m).sum(),
        p * s + kappa * sm - c * (p * si + kappa * smi) - (E - e * (1 - out) * (x * np.exp(-pj * np.log1p(x)) - x0 * np.exp(-pj * np.log1p(x0)))).sum(),
        s * np.log(c) - sl * np.log(2) - turned.sum(),
        2 * q * s - 2 * (1 + q) * sw + (direct * out_D).sum(), 2 * q * sm - 2 * (1 + q) * swm + (direct * out_g).sum(),
        s + 2 * q * (np.log(D) * s + g * sm) - q * sk * np.log(2) + (direct * out_q).sum(),
        sm * np.log(c) - sml * np.log(2) - (turned * m).sum()])


class Growing:
    """p = p0 + kappa m. The vector is that of the study and kappa."""
    low, high = np.append(np.array(model.BOX)[:, 0], -1.0), np.append(np.array(model.BOX)[:, 1], 1.0)

    def __init__(self, engine, events):
        self.engine, self.events = engine, events

    def start(self, law):
        return np.append(model.to_vector(law), 0.0)

    def laws(self, v):
        return (np.append(model.to_law(v[:7]), v[7]),)

    def rates(self, engine, v):
        return engine.sums(self.laws(v)[0])[:, 0]

    def expected(self, v, m, age):
        return expected(self.laws(v)[0], m, age)

    def evaluate(self, v, background):
        law, events = self.laws(v)[0], self.events
        o = self.engine.sums(law)
        rate = background + o[:, 0]
        E, slope = slopes(o, rate, events.m, law, (events.span - events.day) / law[2], np.zeros(len(events.m)))
        return np.log(rate).sum() - E, slope, rate, (E,)


class Own:
    """A law for the lags up to the boundary and another one for the longer ones. The vector is that of the study and, for the second law, ln A, alpha, p, ln D, gamma and ln q,
    where A is the rate of the smallest event at three times the boundary: at a lag of zero the second law means nothing."""
    low = np.concatenate((np.array(model.BOX)[:, 0], [-60, -5, 0.02, -9, -2, -4]))
    high = np.concatenate((np.array(model.BOX)[:, 1], [20, 6, 4, 8, 3, 3]))

    def __init__(self, engine, events, boundary):
        self.engine, self.events, self.boundary, self.at = engine, events, float(boundary), 3.0 * boundary

    def start(self, law):
        v = model.to_vector(law)
        return np.concatenate((v, [v[0] - v[3] * np.log1p(self.at / law[2]), v[1], v[3], v[4], v[5], v[6]]))

    def laws(self, w):
        recent = np.append(model.to_law(w[:7]), 0.0)
        c = recent[2]
        return recent, np.array([np.exp(w[7] + w[9] * np.log1p(self.at / c)), w[8], c, w[9], np.exp(w[10]), w[11], np.exp(w[12]), 0.0])

    def parts(self, engine, w):
        recent, old = self.laws(w)
        engine.keep(np.inf, self.boundary)
        near, less = engine.sums(recent), engine.sums(old)
        engine.keep()
        far = engine.sums(old) - less
        far[:, 0] = np.maximum(far[:, 0], 0)
        return near, far

    def rates(self, engine, w):
        near, far = self.parts(engine, w)
        return near[:, 0] + far[:, 0]

    def expected(self, w, m, age):
        recent, old = self.laws(w)
        return expected(recent, m, np.minimum(age, self.boundary)) + expected(old, m, age, self.boundary)

    def evaluate(self, w, background):
        (recent, old), (near, far), events = self.laws(w), self.parts(self.engine, w), self.events
        rate, c, left = background + near[:, 0] + far[:, 0], recent[2], events.span - events.day
        x0 = np.minimum(left, self.boundary) / c
        E1, g1 = slopes(near, rate, events.m, recent, x0, np.zeros(len(left)))
        E2, g2 = slopes(far, rate, events.m, old, left / c, x0)
        late = np.log1p(self.at / c)
        slope = np.concatenate((g1[:7], [g2[0], g2[1], g2[3] + g2[0] * late, g2[4], g2[5], g2[6]]))
        slope[2] += g2[2] - g2[0] * w[9] * (self.at / c) / (1 + self.at / c)      # c enters the second law too, also through A
        return np.log(rate).sum() - E1 - E2, slope, rate, (E1, E2)


def fit(form, whole):
    """Law and background by turns, as in model.fit, from the complete fit ``whole``: Newton steps on the exact gradient for a given background."""
    engine, events, begin, passes = form.engine, form.events, time.perf_counter(), form.engine.passes
    n, v, share, curve, turn = len(events.m), form.start(whole["law"]), whole["share"], None, 0

    def second(v, background, slope):
        steps = 1e-3 * np.eye(len(v))
        value = np.array([slope - form.evaluate(v + step, background)[1] for step in steps]) / 1e-3
        return (value + value.T) / 2

    while True:
        background, mass, before = np.maximum(engine.smooth(share), model.LEAST) / events.span, share.sum(), v.copy()
        value, slope, rate, E = form.evaluate(v, background)
        for _ in range(12):
            free = ~((v <= form.low) & (slope < 0) | (v >= form.high) & (slope > 0))
            steep = np.abs(slope[free]).max(initial=0) / n
            if steep < 2e-6:
                break
            if curve is None:
                size, axes = np.linalg.eigh(second(v, background, slope) / n)
                curve = (axes * np.maximum(np.abs(size), 1e-6)) @ axes.T
            move = np.zeros(len(v))
            move[free] = np.linalg.solve(curve[np.ix_(free, free)], slope[free] / n)
            v = np.clip(v + move * min(1, 0.3 / np.abs(move).max()), form.low, form.high)
            value, slope, rate, E = form.evaluate(v, background)
            if np.abs(slope[free]).max(initial=0) / n > 0.3 * steep:
                curve = None
        updated = background / rate
        last = float(np.abs(v - before).max()), float(np.abs(updated - share).mean()), float(np.abs(slope[free]).max(initial=0) / n)
        share, turn = updated, turn + 1
        if all(x < y for x, y in zip(last, MOVES)) or engine.passes - passes > MOST:
            break
    inner, spread = second(v, background, slope)[np.ix_(free, free)], np.full(len(v), np.nan)
    inverse = np.linalg.inv(inner)
    spread[free] = np.sqrt(np.where(np.diag(inverse) > 0, np.diag(inverse), np.nan))
    return {"vector": v, "share": share, "error": spread, "log_likelihood": float(value - mass), "expected": [float(x) for x in E], "at_the_edge": bool((~free).any()),
            "converged": all(x < y for x, y in zip(last, MOVES)), "turns": turn, "seconds": round(time.perf_counter() - begin, 1)}


def row(form, found, whole):
    """What is kept of a fit."""
    v, e = found["vector"], found["error"]
    body = {"background_share": float(found["share"].mean()), "gain_on_the_fitted_events": found["log_likelihood"] - whole["log_likelihood"], "expected": found["expected"],
            **{key: found[key] for key in ("at_the_edge", "converged", "turns", "seconds")}}
    laws = form.laws(v)
    body["law"] = dict(zip((*model.NAMES, "kappa"), map(float, laws[0])))
    if isinstance(form, Growing):
        return {**body, "kappa": float(v[7]), "error of kappa": float(e[7])}
    return {**body, "law of the old pairs": dict(zip(model.NAMES, map(float, laws[1][:7]))), "alpha": float(v[1]), "error of alpha": float(e[1]), "alpha of the old pairs": float(v[8]),
            "error of alpha of the old pairs": float(e[8]), "gamma of the old pairs": float(v[11]), "error of gamma of the old pairs": float(e[11]),
            "p of the old pairs": float(v[9]), "error of p of the old pairs": float(e[9])}


def forms(engine, events):
    return {"growing p": Growing(engine, events), **{f"own law after {days} days": Own(engine, events, days) for days in BOUNDARIES if days < 0.5 * events.span}}


def measured(plain, smoothing, own=True):
    """The complete fit and the two forms on a whole catalogue."""
    events = common.smoothed(plain, smoothing)
    engine = common.on_card(events)
    whole = common.fit(engine, events)
    body = {"events": len(events.m), "complete": {"law": dict(zip(model.NAMES, map(float, whole["law"]))), "background_share": float(whole["share"].mean()), "sound": run.sound(run.parts(whole))},
            "forms": {}}
    for label, form in forms(engine, events).items():
        if label == "growing p" or own:
            found = fit(form, whole)
            body["forms"][label] = row(form, found, whole)
            if label == "growing p":
                body["fit"] = found, form
    # the second form with two equal laws is the law of the article, and so is the first one with kappa = 0
    background = whole["background"]
    usual = background + engine.sums(whole["law"])[:, 0]
    body["largest_difference_with_equal_laws"] = max(float(np.abs((background + form.rates(engine, form.start(whole["law"]))) / usual - 1).max()) for form in forms(engine, events).values())
    engine.close()
    return whole, body


def later(plain, smoothing, wanted=("growing p", "own law after 10 days", "own law after 300 days")):
    """Gains of the forms on the events of the last 30 % of the time against the law of the article, all of them fitted on the first 70 % (later_ends.py)."""
    early = common.smoothed(run.until(plain, 0.7 * plain.span), smoothing)
    n, day = len(early.m), plain.day[len(early.m):]
    blocks = np.array_split(np.arange(len(day)), BLOCKS)
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [plain.span])
    engine, both = common.on_card(early), run.with_later(plain, early)
    whole = common.fit(engine, early)

    def score(share, rates, count):
        weight = np.zeros(len(plain.m))
        weight[:n] = share
        rate = both.smooth(weight) / early.span + rates(both)
        return np.log(rate[n:]), np.diff([count(np.maximum(end - plain.day, 0)).sum() + weight.sum() / early.span * end for end in edges])

    usual, usual_count = score(whole["share"], lambda e: e.sums(whole["law"])[:, 0], lambda age: expected(whole["law"], plain.m, age))
    stored, stored_count = run.score(both, plain, early, whole, run.NONE, edges)
    body = {"later_events": len(day), "expected_by_the_law_of_the_article": float(usual_count.sum()), "sound": run.sound(run.parts(whole)),
            "difference_from_the_program_of_the_study": float(abs((usual - stored).sum() - (usual_count - stored_count).sum())), "forms": {}}
    for label, form in forms(engine, early).items():
        if label not in wanted:
            continue
        found = fit(form, whole)
        v = found["vector"]
        log, count = score(found["share"], lambda e: form.rates(e, v), lambda age: form.expected(v, plain.m, age))
        gains = np.array([(log - usual)[block].sum() for block in blocks]) - (count - usual_count)
        placed = np.array([(log - usual - np.log(count.sum() / usual_count.sum()))[block].sum() for block in blocks])
        body["forms"][label] = {**row(form, found, whole), "gain": float(gains.sum()), "error": error(gains), "gain_by_place_and_time": float(placed.sum()),
                                "error_of_the_gain_by_place_and_time": error(placed), "expected_later_events": float(count.sum())}
    engine.close(), both.close()
    return body


# ------------------------------------------------------------------------------------------------------------------------ synthetic catalogues
def simulate(events, law, share, seed, ruptures=False, most=4):
    """As control_local.simulate with a constant background and a law without an end, but p can grow with the magnitude, and with ``ruptures`` an aftershock starts from a random
    point of a straight line of random direction through its parent."""
    rng, least = np.random.default_rng(seed), events.magnitude.min()
    k0, a, c, p, D, g, q, kappa = np.append(law, 0.0)[:8]
    count = rng.poisson(share.sum())
    centre = rng.choice(len(share), count, p=share / share.sum())
    offset = rng.standard_normal((count, 2)) * events.width[centre, None]
    place = model._moved(events.place[centre], np.hypot(*offset.T), np.arctan2(offset[:, 1], offset[:, 0]))
    day, magnitude = rng.random(count) * events.span, rng.choice(events.magnitude, count)
    parts, at = [(day, place, magnitude)], count
    while len(day):
        left, m = events.span - day, magnitude - least
        who = np.repeat(np.arange(len(day)), rng.poisson(expected((k0, a, c, p, D, g, q, kappa), m, left)))
        x, u, z = left[who] / c, rng.random(len(who)), 1 - p - kappa * m[who]
        z = np.where(np.abs(z) < 1e-6, 1e-6, z)
        lag = c * np.expm1(np.log1p(u * np.expm1(z * np.log1p(x))) / z)
        s2 = (D * np.exp(g * m[who])) ** 2
        r = np.sqrt(np.minimum(s2 * np.expm1(-np.log1p(-rng.random(len(who)) * -np.expm1(-q * np.log1p(model.WHOLE / s2))) / q), model.WHOLE))
        origin = place[who]
        if ruptures:
            strike, along = 2 * np.pi * rng.random(len(day)), (rng.random(len(who)) - 0.5) * 10 ** (0.59 * magnitude[who] - 2.44)
            origin = model._moved(origin, np.abs(along), strike[who] + np.where(along >= 0, 0, np.pi))
        place = model._moved(origin, 2 * model.RADIUS_KM * np.arcsin(r / (2 * model.RADIUS_KM)), 2 * np.pi * rng.random(len(who)))
        day, magnitude = day[who] + lag, rng.choice(events.magnitude, len(who))
        parts.append((day, place, magnitude))
        at += len(who)
        if at > most * len(share):
            raise RuntimeError(f"more than {most} times the events of the original catalogue")
    day, place, magnitude = (np.concatenate(x) for x in zip(*parts))
    latitude, longitude = np.degrees(np.arcsin(place[:, 2] / model.RADIUS_KM)), np.degrees(np.arctan2(place[:, 1], place[:, 0]))
    return common.catalogue(np.rint(day * 86_400e6).astype(np.int64), latitude, longitude, magnitude)


def places_of(name, floor, path):
    """The model of control_local.py, whose law ends at 300 days and whose background changes in time, for this smallest magnitude. Runs in a process of its own, because
    other_models.py changes the kernel of the background."""
    from other_models import Local
    events = common.smoothed(common.load(name, floor), common.chosen(name, PACKAGE / "results"))
    limit, best = common.limits(events)[control_local.END], None
    for years in control_local.YEARS:
        engine = Local(events, float(years))
        engine.keep(limit.reach2, limit.longest)
        found = common.fit(engine, events, limit)
        engine.close()
        if run.sound(run.parts(found)) and (best is None or found["log_likelihood"] > best[1]["log_likelihood"]):
            best = years, found
    np.savez(path, years=best[0], law=best[1]["law"], share=best[1]["share"])


def drawn(world, events, whole, growing, moving, name, draw):
    seed = [2026, 12, 25, 20, WORLDS.index(world), list(common.EXTERNAL).index(name), draw]
    if world == "places":
        limit = common.limits(events)[control_local.END]
        fine = events._replace(width=control_patches.FINER.get(name, control_patches.USUAL) * events.width)
        return common.catalogue(*control_local.simulate(fine, moving["law"], moving["share"], float(moving["years"]), seed, limit)[:4])
    if world == "growing p":
        return simulate(events, growing[1].laws(growing[0]["vector"])[0], growing[0]["share"], seed)
    return simulate(events, whole["law"], whole["share"], seed, ruptures=world == "ruptures")


def said(body):
    return {label: (round(r["kappa"], 3), round(r["error of kappa"], 3)) if "kappa" in r else (round(r["alpha of the old pairs"], 2), round(r["error of alpha of the old pairs"], 2))
            for label, r in body["forms"].items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--draws", type=int, default=5)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--part", choices=("observed", "main", "synthetic"))
    parser.add_argument("--source", nargs=3, help=argparse.SUPPRESS)
    options = parser.parse_args()
    if options.source:
        return places_of(options.source[0], float(options.source[1]), options.source[2])
    names, results = [name for name in common.EXTERNAL if not options.only or name in options.only], PACKAGE / "results"
    where = lambda name, what: options.out / "old_parents" / f"{name}, {what}.json"                       # noqa: E731
    wanted = (options.part,) if options.part else ("observed", "main", "synthetic")
    for name in names:
        best, floors = common.chosen(name, results), common.EXTERNAL[name]
        for part, floor in (("observed", floors[0]), ("main", common.main_of(floors))):
            path = where(name, part)
            if part in wanted and (part == "observed" or name in TESTED) and not path.exists():
                plain = common.load(name, floor)
                _, body = measured(plain, best)
                body.pop("fit")
                common.write_json(path, {"catalogue": name, "smallest_magnitude": floor, **body, "later": later(plain, best), **common.stamp()})
                body = json.loads(path.read_text(encoding="utf-8"))
                run.say(name, part, floor, body["events"], said(body), "later", {k: (round(r["gain"]), round(r["error"]), round(r["gain_by_place_and_time"]),
                        round(r["error_of_the_gain_by_place_and_time"])) for k, r in body["later"]["forms"].items()}, "converged", all(r["converged"] for r in body["forms"].values()))
    if "synthetic" in wanted:
        for name in (name for name in names if name in TESTED):
            missing = [(world, draw) for draw in range(1, options.draws + 1) for world in WORLDS if not where(name, f"{world}, {draw}").exists()]
            if not missing:
                continue
            best, floor = common.chosen(name, results), common.EXTERNAL[name][0]
            events = common.smoothed(common.load(name, floor), best)
            whole, body = measured(events, best, own=False)
            with tempfile.TemporaryDirectory() as folder:
                path = pathlib.Path(folder) / f"{name}.npz"
                subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, "--source", name, str(floor), str(path)], check=True)
                with np.load(path) as kept:
                    moving = {key: kept[key] for key in kept.files}
            for world, draw in missing:
                begin, truth = time.perf_counter(), {"no end": whole["law"], "ruptures": whole["law"], "places": moving["law"], "growing p": body["fit"][1].laws(body["fit"][0]["vector"])[0]}[world]
                stamp = {"catalogue": name, "world": world, "draw": draw, "smallest_magnitude": floor, "true law": [float(x) for x in truth]}
                try:
                    plain = drawn(world, events, whole, body["fit"], moving, name, draw)
                except RuntimeError as reason:                                  # as in chance.py: the sequence did not die out
                    common.write_json(where(name, f"{world}, {draw}"), {**stamp, "failed": str(reason), **common.stamp()})
                    continue
                _, found = measured(plain, best)
                found.pop("fit")
                common.write_json(where(name, f"{world}, {draw}"), {**stamp, **found, **({"later": later(plain, best)} if world == "no end" else {}), **common.stamp()})
                run.say(name, world, draw, len(plain.m), said(found), "converged", all(r["converged"] for r in found["forms"].values()), round(time.perf_counter() - begin), "s")
    if options.only or options.part:
        return
    summary = {}
    for name in names:
        read = lambda what: json.loads(where(name, what).read_text(encoding="utf-8"))                     # noqa: E731
        worlds = {world: [body for body in (read(f"{world}, {draw}") for draw in range(1, options.draws + 1)) if "failed" not in body] for world in WORLDS if name in TESTED}
        summary[name] = {**{part: {key: value for key, value in read(part).items() if key not in ("utc", "environment", "sources")} for part in ("observed", "main")[:2 if name in TESTED else 1]},
                         "worlds": {world: {"catalogues": len(bodies), "true law": bodies[0]["true law"] if bodies else None,
                                            "forms": {label: {key: [body["forms"][label][key] for body in bodies] for key in bodies[0]["forms"][label] if key not in ("law", "law of the old pairs", "turns", "seconds")}
                                                      for label in (bodies[0]["forms"] if bodies else ())},
                                            "later": {label: {key: [body["later"]["forms"][label][key] for body in bodies] for key in ("gain", "error", "gain_by_place_and_time", "error_of_the_gain_by_place_and_time")}
                                                      for label in (bodies[0]["later"]["forms"] if bodies and "later" in bodies[0] else ())}} for world, bodies in worlds.items()}}
    common.write_json(options.out / "old_parents.json", {"draws": options.draws, "boundaries": BOUNDARIES, "catalogues": summary, **common.stamp()})


if __name__ == "__main__":
    main()
