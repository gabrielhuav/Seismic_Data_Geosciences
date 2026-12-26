"""Added after the freeze (section 9 of the protocol): do the two findings on old events agree?

    python split_count.py --out ../results/added/split_count.json [--draws 20] [--only scsn-hs2011 ...]

old_parents.py finds that in HS2011 and GC2025 the number of direct aftershocks at lags above 300 days does not grow with the magnitude of the parent. strict_count.py finds more events 300 to 1000 days
after the largest events than before them. Both can hold in the model, because an old sequence goes on through the aftershocks of its aftershocks. To see how much of the count this gives, catalogues are
drawn from the law with two parts of old_parents.py (own constants for the pairs above 300 days), fitted again here at the main magnitude threshold from the stored constants, and the count of
strict_count.py is made in each of them. As a check of the sampler, the same is done with two equal parts, the complete law, whose count has to agree with the catalogues without an end of strict_count.py.

The numbers of direct aftershocks above 300 days that were drawn are kept beside the expected ones."""
import argparse
import json
import pathlib
import sys
import time

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import model                                                                  # noqa: E402
import old_parents                                                            # noqa: E402
import strict_count                                                           # noqa: E402

BOUNDARY = 300
LABEL = f"own law after {BOUNDARY} days"


def simulate(events, laws, share, seed, most=4):
    """A catalogue of a law with two parts, laws[0] up to the boundary and laws[1] above it, with a constant background; and how many direct aftershocks it has above the boundary, those outside the region included."""
    rng, least = np.random.default_rng(seed), events.magnitude.min()
    count = rng.poisson(share.sum())
    centre = rng.choice(len(share), count, p=share / share.sum())
    offset = rng.standard_normal((count, 2)) * events.width[centre, None]
    place = model._moved(events.place[centre], np.hypot(*offset.T), np.arctan2(offset[:, 1], offset[:, 0]))
    day, magnitude = rng.random(count) * events.span, rng.choice(events.magnitude, count)
    parts, at, old = [(day, place, magnitude)], count, 0
    while len(day):
        left, m, born = events.span - day, magnitude - least, []
        for law, since, until in ((laws[0], 0.0, float(BOUNDARY)), (laws[1], float(BOUNDARY), np.inf)):
            _, _, c, p, D, g, q = law[:7]
            age = np.maximum(np.minimum(left, until), since)
            who = np.repeat(np.arange(len(day)), rng.poisson(old_parents.expected(law, m, age, since)))
            z = 1 - p if abs(1 - p) > 1e-6 else 1e-6
            grown = np.expm1(z * (np.log1p(age[who] / c) - np.log1p(since / c)))
            lag = (since + c) * np.exp(np.log1p(rng.random(len(who)) * grown) / z) - c
            s2 = (D * np.exp(g * m[who])) ** 2
            r = np.sqrt(np.minimum(s2 * np.expm1(-np.log1p(-rng.random(len(who)) * -np.expm1(-q * np.log1p(model.WHOLE / s2))) / q), model.WHOLE))
            born.append((day[who] + lag, model._moved(place[who], 2 * model.RADIUS_KM * np.arcsin(r / (2 * model.RADIUS_KM)), 2 * np.pi * rng.random(len(who)))))
        old += len(born[1][0])
        day, place = (np.concatenate(x) for x in zip(*born))
        magnitude = rng.choice(events.magnitude, len(day))
        parts.append((day, place, magnitude))
        at += len(day)
        if at > most * len(share):
            raise RuntimeError(f"more than {most} times the events of the original catalogue")
    day, place, magnitude = (np.concatenate(x) for x in zip(*parts))
    latitude, longitude = np.degrees(np.arcsin(place[:, 2] / model.RADIUS_KM)), np.degrees(np.arctan2(place[:, 1], place[:, 0]))
    return common.catalogue(np.rint(day * 86_400e6).astype(np.int64), latitude, longitude, magnitude), old


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draws", type=int, default=20)
    parser.add_argument("--only", nargs="*", default=old_parents.TESTED)
    options = parser.parse_args()
    stored, body = json.loads((PACKAGE / "results" / "added" / "old_parents.json").read_text(encoding="utf-8")), {}
    for name in options.only:
        begin, floor = time.perf_counter(), common.main_of(common.EXTERNAL[name])
        events = common.smoothed(common.load(name, floor), common.chosen(name, PACKAGE / "results"))
        engine = common.on_card(events)
        whole, known = common.fit(engine, events), stored["catalogues"][name]["main"]["forms"][LABEL]
        form, second = old_parents.Own(engine, events, BOUNDARY), np.array([known["law of the old pairs"][key] for key in model.NAMES])
        vector = np.concatenate((model.to_vector(np.array([known["law"][key] for key in model.NAMES])),
                                 [np.log(second[0]) - second[3] * np.log1p(form.at / second[2]), second[1], second[3], np.log(second[4]), second[5], np.log(second[6])]))
        form.start = lambda law: vector.copy()
        found = old_parents.fit(form, whole)
        two = form.laws(found["vector"])
        engine.close()
        row = {"smallest_magnitude": floor, "events": len(events.m), "converged": found["converged"], "alpha of the old pairs": float(found["vector"][8]), "stored alpha": known["alpha of the old pairs"],
               "expected above the boundary": found["expected"][1], "observed": strict_count.measured(name, events, floor), "worlds": {}}
        print(time.strftime("%H:%M:%S"), name, "fitted", round(row["alpha of the old pairs"], 3), round(row["stored alpha"], 3), "old", round(found["expected"][1]), f"{time.perf_counter() - begin:.0f} s", flush=True)
        for number, (world, laws, share) in enumerate((("two parts", two, found["share"]), ("equal parts", (np.append(whole["law"], 0.0),) * 2, whole["share"]))):
            counts, sizes, olds = {label: {lags: [] for lags in strict_count.LABELS} for label in ("1.5", "3", "1.5 to 3")}, [], []
            for draw in range(options.draws):
                drawn, old = simulate(events, laws, share, [2026, 12, 25, 60, number, list(common.EXTERNAL).index(name), draw])
                for label, one in strict_count.measured(name, drawn, floor).items():
                    for lags in strict_count.LABELS if label in counts else ():
                        counts[label][lags].append(one["by lag"][lags][0])
                sizes.append(len(drawn.m))
                olds.append(old)
            row["worlds"][world] = {"events": sizes, "direct aftershocks above the boundary": olds, "expected above the boundary": float(old_parents.expected(laws[1], events.m, events.span - events.day, float(BOUNDARY)).sum()),
                                    "asymmetry": counts}
            used = {label: np.array([x for x in counts[label]["300 to 1000 days"] if x is not None]) for label in counts}
            print(time.strftime("%H:%M:%S"), name, world, "events", round(np.mean(sizes)), "old", round(np.mean(olds)), "expected", round(row["worlds"][world]["expected above the boundary"]),
                  {label: (round(x.mean(), 3), round(x.min(), 3), round(x.max(), 3)) for label, x in used.items()}, f"{time.perf_counter() - begin:.0f} s", flush=True)
        body[name] = row
    options.out.write_text(json.dumps({"draws": options.draws, "boundary": BOUNDARY, "catalogues": body}, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
