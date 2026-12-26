"""Added after the freeze (section 9 of the protocol): the model and its fit step by step, for a reader who wants to program them again.

    python worked_example.py --out ../results/added

A reviewer asked for a complete specification of the fit with a small numerical example. Part 1 takes eight invented events and the constants with which every fit starts, and
writes every number of the likelihood: the widths, the background, the rates, the numbers of aftershocks, the gradient and the next background. They are computed with plain
loops written from the equations of the article, and compared with the program of the study. Part 2 fits the development catalogue of Mexico (SSN, M >= 4.5) and writes the
constants, the background share and the log-likelihood after every turn; its last line has to be that of the program of the study."""
import argparse
import math
import pathlib
import sys

import numpy as np
from scipy.optimize import minimize

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import model                                                                  # noqa: E402
import run                                                                    # noqa: E402

# day, latitude, longitude, magnitude: invented
EVENTS = ((0.0, 19.00, -99.00, 4.0), (10.0, 19.50, -99.50, 3.2), (10.05, 19.51, -99.50, 3.0), (100.0, 19.00, -99.02, 3.1), (400.0, 19.01, -99.00, 3.4), (401.0, 19.015, -99.00, 3.0),
          (700.0, 19.80, -98.90, 3.6), (1000.0, 19.50, -99.51, 3.0))
NEIGHBOUR, LEAST_KM, LIMIT = 3, 5.0, (300.0, 100.0)
KEYS = ("ln k0", "alpha", "ln c", "p", "ln D", "gamma", "ln q")


# ------------------------------------------------------------------------------------------------------------------------ part 1: plain loops
def plain(vector, share, days=math.inf, km=math.inf, matched=True):
    """Log-likelihood of the eight events with everything that enters it. ``share``: background probabilities from which the background is made."""
    k0, alpha, c, p, D, gamma, q = math.exp(vector[0]), vector[1], math.exp(vector[2]), vector[3], math.exp(vector[4]), vector[5], math.exp(vector[6])
    R = 6367.3
    place = [(R * math.cos(math.radians(b)) * math.cos(math.radians(l)), R * math.cos(math.radians(b)) * math.sin(math.radians(l)), R * math.sin(math.radians(b))) for _, b, l, _ in EVENTS]
    day, m, n = [e[0] for e in EVENTS], [e[3] - min(e[3] for e in EVENTS) for e in EVENTS], len(EVENTS)
    chord = lambda a, b: math.dist(place[a], place[b])                                                                                                         # noqa: E731
    furthest = 2 * R if km > math.pi * R else 2 * R * math.sin(km / (2 * R))                # an arc on the surface, as a chord
    width = [max(sorted(chord(a, b) for b in range(n) if b != a)[NEIGHBOUR - 1], LEAST_KM) for a in range(n)]
    background = [sum(share[j] / (2 * math.pi * width[j] ** 2) * math.exp(-chord(i, j) ** 2 / (2 * width[j] ** 2)) for j in range(n) if j != i) / day[-1] for i in range(n)]
    reach = [D * math.exp(gamma * x) for x in m]

    def term(i, j):
        return k0 * math.exp(alpha * m[j]) * (1 + (day[i] - day[j]) / c) ** -p * q / (math.pi * reach[j] ** 2) * (1 + chord(i, j) ** 2 / reach[j] ** 2) ** -(1 + q)

    def number(j, days, furthest):
        x = min(day[-1] - day[j], days) / c
        return k0 * math.exp(alpha * m[j]) * c * (1 - (1 + x) ** (1 - p)) / (p - 1) * (1 - (1 + furthest ** 2 / reach[j] ** 2) ** -q)

    rate = [background[i] + sum(term(i, j) for j in range(n) if day[j] < day[i] and day[i] - day[j] <= days and chord(i, j) <= furthest) for i in range(n)]
    aftershocks = [number(j, days, furthest) if matched else number(j, math.inf, 2 * R) for j in range(n)]
    return {"width_km": width, "background": background, "rate": rate, "aftershocks": aftershocks, "expected_background": sum(share),
            "log_likelihood": sum(map(math.log, rate)) - sum(aftershocks) - sum(share), "background_probability": [a / b for a, b in zip(background, rate)]}


def small_example():
    vector, share = model.to_vector(model.START), [0.5] * len(EVENTS)
    first = plain(vector, share)
    slope = []
    for k in range(7):
        ends = [plain(vector + sign * 1e-5 * np.eye(7)[k], share)["log_likelihood"] for sign in (1, -1)]
        slope.append((ends[0] - ends[1]) / 2e-5)
    second = plain(vector, first["background_probability"])
    limited = {("matched" if matched else "whole integral"): plain(vector, share, *LIMIT, matched) for matched in (True, False)}
    # the program of the study
    day, latitude, longitude, magnitude = map(np.array, zip(*EVENTS))
    events = common.catalogue(np.rint(day * 86_400e6).astype(np.int64), latitude, longitude, magnitude)
    events = events._replace(width=common.widths(events.place, NEIGHBOUR, LEAST_KM))
    card, n = common.on_card(events), len(day)
    lists = model.Lists(events, np.array([i * (i - 1) // 2 for i in range(n + 1)]), np.array([j for i in range(n) for j in range(i)]), card)
    background = np.maximum(card.smooth(np.array(share)), model.LEAST) / events.span
    value, gradient, sums = model.evaluate(vector, lists, events, model.NONE, background)
    aftershocks = common.expected(model.START, events.m, events.span - events.day)
    apart = {"width": np.abs(events.width / first["width_km"] - 1).max(), "background": np.abs(background / first["background"] - 1).max(),
             "rate": np.abs((background + sums[:, 0]) / first["rate"] - 1).max(), "aftershocks": np.abs(aftershocks - first["aftershocks"]).max(),
             "log_likelihood": abs(-value * n - sum(share) - first["log_likelihood"]), "gradient": np.abs(-gradient * n - slope).max()}
    limit = common.Limit(float(common.chord2(LIMIT[1])), LIMIT[0], True)
    whole = common.expected(model.START, events.m, events.span - events.day)
    kept = common.expected(model.START, events.m, events.span - events.day, limit)
    apart["aftershocks_within_the_limit"] = np.abs(kept - limited["matched"]["aftershocks"]).max()
    card.close()
    assert all(x < 1e-5 for x in apart.values()), apart
    return {"events": [dict(zip(("day", "latitude", "longitude", "magnitude"), e)) for e in EVENTS], "neighbour": NEIGHBOUR, "least_width_km": LEAST_KM, "limit_days": LIMIT[0], "limit_km": LIMIT[1],
            "constants": dict(zip(model.NAMES, map(float, model.START))), "background_probabilities_at_the_start": share[0], "complete": first, "gradient": dict(zip(KEYS, slope)),
            "next_background": second["background"], "limited": limited, "share_lost": float(1 - kept.sum() / whole.sum()), "largest_difference_from_the_program": {key: float(x) for key, x in apart.items()}}


# ------------------------------------------------------------------------------------------------------------------------ part 2: a fit by turns
def by_turns(name="ssn-m45"):
    """The loop of model.fit, written again so that every turn is kept."""
    floor, results = common.main_of(common.DEVELOPMENT[name]), PACKAGE / "results"
    best = common.chosen(name, results / "development")
    events = common.smoothed(common.load(name, floor), best)
    card, rows = common.on_card(events), []
    vector, share, curve, turn = model.to_vector(model.START), np.full(len(events.m), 0.5), None, 0
    while True:
        background = np.maximum(card.smooth(share), model.LEAST) / events.span
        rest = card, events, model.NONE, background, 0.0
        if turn:
            new, curve, slope, sums = model.climb(vector, curve, *rest)
        else:
            new = minimize(lambda v: model.evaluate(v, *rest)[:2], vector, jac=True, method="L-BFGS-B", bounds=model.BOX, options=dict(maxiter=40, maxls=8, maxcor=12, ftol=1e-7, gtol=1e-6)).x
            slope, sums = np.inf, card.sums(model.to_law(new))
        rate, law = background + sums[:, 0], model.to_law(new)
        updated, turn = background / rate, turn + 1
        moved, changed = float(np.abs(new - vector).max()), float(np.abs(updated - share).mean())
        rows.append({"turn": turn, "law": dict(zip(model.NAMES, map(float, law))), "background_share": float(updated.mean()), "expected_background": float(share.sum()),
                     "log_likelihood": float(np.log(rate).sum() - model.expected(law, events.m, events.span - events.day).sum() - share.sum()), "law_moved": moved, "probabilities_changed": changed})
        vector, share = new, updated
        if moved < 1e-3 and changed < 1e-6 and slope < 2e-5:
            break
    usual = common.fit(card, events)
    card.close()
    assert usual["turns"] == turn and abs(usual["share"].mean() - rows[-1]["background_share"]) < 1e-9 and abs(usual["log_likelihood"] - rows[-1]["log_likelihood"]) < 1e-3, (usual["turns"], turn)
    widest = float(events.width.max())
    return {"catalogue": name, "smallest_magnitude": floor, "background": best, "events": len(events.m), "span_days": events.span, "turns": rows, "passes": usual["passes"], "widest_gaussian_km": widest}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    small, turns = small_example(), by_turns()
    widest = {}
    for name, floors in common.EXTERNAL.items():                                # how much of a Gaussian written with the chord lies beyond the antipode
        events = common.smoothed(common.load(name, common.main_of(floors)), common.chosen(name, PACKAGE / "results"))
        widest[name] = {"widest_gaussian_km": float(events.width.max()), "part_missing": float(np.exp(-common.model_whole / (2 * events.width.max() ** 2)))}
    common.write_json(options.out / "worked_example.json", {"small_example": small, "fit_by_turns": turns, "widest_gaussians": widest, **common.stamp()})
    run.say("largest difference", max(small["largest_difference_from_the_program"].values()), "turns", len(turns["turns"]), "share", turns["turns"][-1]["background_share"], widest)


if __name__ == "__main__":
    common.model_whole = model.WHOLE
    main()
