"""Added after the freeze (section 9 of the protocol): the limits in two other forms of the model.

    python other_models.py --out ../results/added

alpha fixed         The number of aftershocks grows with the magnitude as fast as the number of events falls: alpha = ln 10. The fits of the study give a smaller
                    exponent, as is known for round laws that start at the epicentre.
local background    The background may change in time, and differently from place to place: every Gaussian in space is multiplied by one in time around its event,
                    2, 5 or 10 years wide, with a mass of one inside the catalogue. A source that is active for some years is then background. This is the main
                    rival of a memory of many years.

Each form has its own complete fit, and the limits are compared with it. The sum of the background runs with a kernel that adds the term in time; with a very wide
Gaussian in time the program checks that it gives back the complete fit of the study."""
import argparse
import json
import pathlib
import sys

import numpy as np
from scipy.special import ndtr

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
import card                                                                   # noqa: E402
import model                                                                  # noqa: E402

LIMITS = ("100 km, matched", "300 days, matched", "1000 days, matched", "300 days, whole")
OLD = b"s += j == skip ? 0.0f : y.w * exp2f(-(dx * dx + dy * dy + dz * dz) * narrow[j]);"
NEW = b"float dt = x.w - place[j].w; s += j == skip ? 0.0f : y.w * exp2f(-(dx * dx + dy * dy + dz * dz) * narrow[j] - dt * dt);"
assert card.SOURCE.count(OLD) == 1
card.SOURCE = card.SOURCE.replace(OLD, NEW)                                      # before the first catalogue goes to the card


class Local(card.Card):
    """A card whose background also has a Gaussian in time, ``years`` wide, around every event; with None it is constant in time."""

    def __init__(self, events, years):
        super().__init__(events.day, events.place, events.m, events.width, events.area)
        if years is None:
            self.clock, self.scale = np.zeros(self.n), np.ones(self.n)
        else:
            wide = 365.25 * years
            inside = ndtr((events.span - events.day) / wide) - ndtr(-events.day / wide)
            self.clock = events.day / wide * np.sqrt(0.5 / np.log(2))
            self.scale = events.span / (np.sqrt(2 * np.pi) * wide * inside)

    def smooth(self, weight, own=False):
        self.place[:, 3] = 0                                                    # the kernel reads the time here; sums() writes its own values again
        self.place[:self.n, 3] = self.clock
        return super().smooth(weight * self.scale, own)


def compare(events, years, start):
    """The complete fit and four limits, each one against it."""
    engine, table = Local(events, years), common.limits(events)
    whole = common.fit(engine, events, start=start)
    body = {"complete": run.parts(whole), "limits": {}}
    for label in LIMITS:
        result, row = run.cut(engine, events, table[label], whole)
        body["limits"][label] = row
    engine.close()
    return whole, body


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows = PACKAGE / "results", {}
    for name, floors in common.EXTERNAL.items():
        floor = common.main_of(floors)
        events, reference = common.smoothed(common.load(name, floor), common.chosen(name, results)), run.kept(name, floor, results)
        for years in (None, 1e5):                                               # the changed kernel gives the fit of the study
            engine = Local(events, years)
            again = common.fit(engine, events, start=reference)
            engine.close()
            if abs(again["share"].mean() - reference["share"].mean()) > 2e-5:
                raise SystemExit(f"{name}: {again['share'].mean()}, not {reference['share'].mean()}")
        body = {}
        for label, years in (("alpha fixed at ln 10", None), *((f"local background, {years} years", float(years)) for years in (2, 5, 10))):
            usual = model.BOX[1]
            if years is None:
                model.BOX[1] = (np.log(10),) * 2
            whole, body[label] = compare(events, years, reference)
            model.BOX[1] = usual
            body[label].update(gain_against_the_complete_fit=whole["log_likelihood"] - reference["log_likelihood"],
                               share_change_percent=100 * (whole["share"].mean() / reference["share"].mean() - 1),
                               same_origin_as_the_complete_fit=float((whole["origin"] == reference["origin"]).mean()))
            run.say(name, floor, label, "gain", round(body[label]["gain_against_the_complete_fit"]), "share", round(body[label]["complete"]["background_share"], 4),
                    {key: round(value, 3) for key, value in body[label]["complete"]["law"].items()}, "edge", body[label]["complete"]["at_the_edge_of_the_box"],
                    {limit: (round(row["change_percent"], 1), round(100 * row["same_origin"], 1), row["log_likelihood_gain"] if "log_likelihood_gain" in row else None)
                     for limit, row in body[label]["limits"].items()}, [body[label]["complete"]["converged"], *(row["converged"] for row in body[label]["limits"].values())])
        rows[name] = {"smallest_magnitude": floor, "models": body}
    common.write_json(options.out / "other_models.json", {"catalogues": rows, **common.stamp()})


if __name__ == "__main__":
    main()
