"""Added after the freeze (section 9 of the protocol): the integrals inside the region of a catalogue and not over the whole sphere.

    python region.py --check                       the share inside the region against random draws
    python region.py --out ../results/added

A regional catalogue has no events outside its region. The study integrates the law over the sphere, so that a law that reaches far expects aftershocks that the
catalogue cannot show. Here the integral of every aftershock sequence ends at the border of the box of the epicentres, and every Gaussian of the background is
divided by its part inside the box. The four regional catalogues are fitted again, without a limit and with a few limits, and the laws that end at one distance or
at one lag are compared again by the later events, as in experiment E3 and in ends.py."""
import argparse
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import model                                                                  # noqa: E402
import run                                                                    # noqa: E402

ANGLES, FAR = 48, 8000.0                                                        # directions, and an arc in km that leaves the box of every regional catalogue
LIMITS = ("100 km, matched", "300 days, matched", "1000 days, matched", "300 days, whole", "100 km, whole")
LATER = {**{f"{km} km": (float(km), np.inf) for km in (25, 50, 70, 100, 150, 200, 300, 400, 700, 1000)}, **{f"{days} days": (np.inf, float(days)) for days in (300, 1000)}}
on_the_sphere = model.beyond


def borders(events):
    """Squared chord from every event to the border of the box of the epicentres in ``ANGLES`` directions."""
    south, north, west, width = model.box(events)
    out = np.empty((len(events.m), ANGLES))
    for k in range(ANGLES):
        azimuth, low, high = np.full(len(out), 2 * np.pi * (k + 0.5) / ANGLES), np.zeros(len(out)), np.full(len(out), FAR)
        for _ in range(30):                                                     # to 0.01 m
            middle = (low + high) / 2
            place = model._moved(events.place, middle, azimuth)
            latitude, longitude = np.degrees(np.arcsin(np.clip(place[:, 2] / model.RADIUS_KM, -1, 1))), np.degrees(np.arctan2(place[:, 1], place[:, 0]))
            inside = (latitude >= south) & (latitude <= north) & (np.mod(longitude - west, 360) <= width)
            low, high = np.where(inside, middle, low), np.where(inside, high, middle)
        out[:, k] = common.chord2(low)
    return out


class Region:
    """The box of a catalogue: what the law and the Gaussians have inside it."""

    def __init__(self, events):
        self.reach2 = borders(events)
        self.mass = -np.expm1(-self.reach2 / (2 * events.width[:, None] ** 2)).mean(axis=1)

    def beyond(self, reach2, m, law):
        """``model.beyond`` with the border of the region as one more limit, the mean over the directions. The events are always the first ones of the catalogue."""
        nearest = np.minimum(self.reach2[:len(m)], np.broadcast_to(reach2, len(m))[:, None])
        return tuple(part.mean(axis=1) for part in on_the_sphere(nearest, m[:, None], law))


class Card(common.Card):
    """The card, with every Gaussian divided by its part inside the region."""

    def __init__(self, events, mass):
        super().__init__(events.day, events.place, events.m, events.width, events.area)
        self.mass = mass

    def smooth(self, weight, own=False):
        return super().smooth(weight / self.mass[:len(weight)], own)


def later(events, smoothing, region):
    """Laws that end, against the one that does not, by the later events."""
    early = common.smoothed(run.until(events, 0.7 * events.span), smoothing)
    day, rows = events.day[len(early.m):], {}
    blocks = np.array_split(np.arange(len(day)), 20)
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [events.span])
    mass = -np.expm1(-region.reach2[:len(early.m)] / (2 * early.width[:, None] ** 2)).mean(axis=1)
    everywhere = np.concatenate((mass, np.ones(len(day))))                      # the later events have no weight in the background
    card, both = Card(early, mass), Card(events._replace(width=np.concatenate((early.width, np.full(len(day), 1e3)))), everywhere)
    whole = common.fit(card, early)
    usual, usual_count = run.score(both, events, early, whole, run.NONE, edges)
    for label, (km, longest) in LATER.items():
        limit = common.Limit(float(common.chord2(km)) if np.isfinite(km) else np.inf, longest, True)
        card.keep(limit.reach2, limit.longest)
        result = common.fit(card, early, limit, whole)
        log, count = run.score(both, events, early, result, limit, edges)
        gains = np.array([(log - usual)[block].sum() for block in blocks]) - (count - usual_count)
        rows[label] = {"later_gain": float(gains.sum()), "later_error": float(np.std(gains, ddof=1) * np.sqrt(len(gains))), "sound": run.sound(run.parts(result))}
    card.close(), both.close()
    return {"later_events": len(day), "expected_by_the_complete_law": float(usual_count.sum()), "ends": rows}


def check():
    """The share inside the region of a small catalogue, by the mean over the directions and by random places."""
    rng = np.random.default_rng(6)
    events = common.catalogue(np.arange(400) * 10 ** 10, -40 + 8 * rng.random(400), 174 + 12 * rng.random(400), 3 + rng.exponential(0.45, 400))
    events = events._replace(width=common.widths(events.place, 5, 5.0))
    region, law = Region(events), np.array([0.4, 1.1, 0.02, 1.13, 2.0, 0.4, 0.6])
    outside = region.beyond(np.inf, events.m, law)[0]
    s2, (south, north, west, width) = (law[4] * np.exp(law[5] * events.m)) ** 2, model.box(events)
    seen = np.zeros(400)
    for _ in range(4000):
        whole = -np.expm1(-law[6] * np.log1p(model.WHOLE / s2))
        r = np.sqrt(np.minimum(s2 * np.expm1(-np.log1p(-rng.random(400) * whole) / law[6]), model.WHOLE))
        place = model._moved(events.place, 2 * model.RADIUS_KM * np.arcsin(r / (2 * model.RADIUS_KM)), 2 * np.pi * rng.random(400))
        latitude, longitude = np.degrees(np.arcsin(np.clip(place[:, 2] / model.RADIUS_KM, -1, 1))), np.degrees(np.arctan2(place[:, 1], place[:, 0]))
        seen += (latitude < south) | (latitude > north) | (np.mod(longitude - west, 360) > width)
    whole = -np.expm1(-law[6] * np.log1p(model.WHOLE / s2))
    difference = (1 - whole) + whole * seen / 4000 - outside
    print("outside the box:", round(outside.mean(), 4), "largest difference with the draws", round(np.abs(difference).max(), 4), "mean", f"{difference.mean():.1e}")
    assert np.abs(difference).max() < 0.05 and abs(difference.mean()) < 2e-3
    v = model.to_vector(law)
    share = lambda v: region.beyond(np.inf, events.m, model.to_law(v))[0]                                                                     # noqa: E731
    for k, slope in zip((4, 5, 6), region.beyond(np.inf, events.m, law)[1:]):
        step = 1e-5 * np.eye(7)[k]
        assert np.abs((share(v + step) - share(v - step)) / 2e-5 - slope).max() < 1e-6
    print("derivatives right; smallest part of a Gaussian inside the box:", round(region.mass.min(), 3))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    if options.check:
        return check()
    results, rows = PACKAGE / "results", {}
    for name, floors in common.EXTERNAL.items():
        if name == "comcat-global":
            continue
        floor, best = common.main_of(floors), common.chosen(name, results)
        events, reference = common.smoothed(common.load(name, floor), best), run.kept(name, floor, results)
        region = Region(events)
        model.beyond = region.beyond                                            # model.evaluate and model.expected use it from here on
        card, table, body = Card(events, region.mass), common.limits(events), {}
        whole = common.fit(card, events, start=reference)
        for label in LIMITS:
            limit = table[label]
            card.keep(limit.reach2, limit.longest)
            result = common.fit(card, events, limit, whole)
            body[label] = {**run.parts(result), "change_percent": 100 * (result["share"].mean() / whole["share"].mean() - 1),
                           "same_origin": float((result["origin"] == whole["origin"]).mean())}
        card.close()
        rows[name] = {"smallest_magnitude": floor, "background": best,
                      "complete": {**run.parts(whole), "change_percent": 100 * (whole["share"].mean() / reference["share"].mean() - 1),
                                   "same_origin": float((whole["origin"] == reference["origin"]).mean())},
                      "limits": body, "later": later(events, best, region)}
        model.beyond = on_the_sphere
        run.say(name, floor, "share", round(whole["share"].mean(), 4), "change", round(rows[name]["complete"]["change_percent"], 2),
                {label: (round(row["change_percent"], 1), run.sound(row)) for label, row in body.items()},
                {label: (round(row["later_gain"]), round(row["later_error"])) for label, row in rows[name]["later"]["ends"].items()})
    common.write_json(options.out / "region.json", {"angles": ANGLES, "catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
