"""Added after the freeze (section 9 of the protocol): what the remarks of a review of the code change in the real catalogues.

    python code_review.py --out ../results/added

Another language model read the programs and built invented catalogues in which they do not do exactly what the protocol says. first_of_repeats.py answers its main
remark. This program looks for the others in the five catalogues, at the main smallest magnitude:

pairs       the card decides in single precision whether a pair is within a limit. Every pair is decided again in double precision with whole microseconds; for the
            pairs on the wrong side the program adds the part of the rate of their event that they carry or would carry in the complete fit;
simultaneous  the row with the ten nearest earlier events takes the ten nearest rows and leaves out the simultaneous ones afterwards;
gradient    the gradient that a fit reports is the one before its last step, and the limit on the passes is looked at once per turn. The gradient of the
            complete fits is computed again at the law that was kept, and the passes of every stored fit are read;
sound       a verdict asks whether its fits converged inside the box, but some of them do not ask it of the complete fit from which a change is measured."""
import argparse
import json
import math
import os
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
os.environ.setdefault("NUMBA_CACHE_DIR", str(PACKAGE.parents[1] / "outputs" / "triggering_limits" / "compiled"))
sys.path.insert(0, str(PACKAGE / "experiments"))
import common                                                                 # noqa: E402
import run                                                                    # noqa: E402
import model                                                                  # noqa: E402
import numba                                                                  # noqa: E402

TIMES = (30, 100, 300, 1000, 3000)
DISTANCES = ("25 km, matched", "50 km, matched", "100 km, matched", "200 km, matched", "400 km, matched", "100 lengths, matched", "50 lengths, whole", "1000 lengths, whole")


@numba.njit(parallel=True, cache=True)
def decide(clock, day32, tick, x, y, z, xs, ys, zs, lags, reach, reach32, law, s2, amount, rate):
    """For every limit: pairs that the card keeps and should not, pairs that it leaves out and should not, and sum of rate_ij / rate_i over both. The last row
    is the limit "lag > 0"."""
    n, L, R = len(clock), len(lags), len(reach)
    wrong, weight = np.zeros((n, L + R + 1, 2), np.int64), np.zeros((n, L + R + 1))
    unit, c, p, q = np.float32(9.31322575e-10), law[2], law[3], law[6]
    for i in numba.prange(n):
        for j in range(i):
            gap = clock[i] - clock[j]
            lag32 = np.float32(day32[i] - day32[j]) + np.float32(tick[i] - tick[j]) * unit
            dx, dy, dz = xs[i] - xs[j], ys[i] - ys[j], zs[i] - zs[j]
            r32 = dx * dx + dy * dy + dz * dz
            ex, ey, ez = x[i] - x[j], y[i] - y[j], z[i] - z[j]
            r2 = ex * ex + ey * ey + ez * ez
            after, after32, value = gap > 0, lag32 > 0, -1.0
            for k in range(L + R + 1):
                if k < L:
                    keep, keep32 = after and gap <= lags[k] * 86400000000, after32 and lag32 <= np.float32(lags[k])
                elif k < L + R:
                    keep, keep32 = after and r2 <= reach[k - L, j], after32 and r32 <= reach32[k - L, j]
                else:
                    keep, keep32 = after, after32
                if keep != keep32:
                    if value < 0:
                        value = amount[j] * (1 + max(gap, 0) / 86400e6 / c) ** -p * q / (math.pi * s2[j]) * (1 + r2 / s2[j]) ** (-1 - q) / rate[i]
                    wrong[i, k, 0 if keep32 else 1] += 1
                    weight[i, k] += value
    return wrong.sum(axis=0), weight.sum(axis=0)


def pairs(events, reference):
    """The comparison of ``decide`` for all the limits, in the units of the study."""
    table, law = common.limits(events), reference["law"]
    clock, whole = np.rint(events.day * 86_400e6).astype(np.int64), np.floor(events.day)
    near = (events.place - events.place.mean(axis=0)).astype(np.float32)
    reach = np.array([np.broadcast_to(table[label].reach2, len(events.m)) for label in DISTANCES], float)
    s2 = (law[4] * np.exp(law[5] * events.m)) ** 2
    wrong, weight = decide(clock, whole.astype(np.int32), np.rint((events.day - whole) * 2 ** 30).astype(np.int32), *(np.ascontiguousarray(events.place[:, k]) for k in range(3)),
                           *(np.ascontiguousarray(near[:, k]) for k in range(3)), np.array(TIMES, np.int64), reach, reach.astype(np.float32), np.asarray(law, float), s2,
                           law[0] * np.exp(law[1] * events.m), reference["rate"])
    names = [f"{days} days" for days in TIMES] + list(DISTANCES) + ["no limit"]
    return {name: {"kept_by_error": int(w[0]), "left_out_by_error": int(w[1]), "events_that_they_carry": float(x)} for name, w, x in zip(names, wrong, weight)}


def simultaneous(events):
    """Events with a simultaneous one among the ten nearest rows before them."""
    count, same = 0, np.flatnonzero(np.diff(events.day) == 0) + 1
    for i in same:
        d = ((events.place[:i] - events.place[i]) ** 2).sum(axis=1)
        nearest = np.argpartition(d, 10)[:10] if i > 10 else np.arange(i)
        count += bool((events.day[nearest] == events.day[i]).any())
    return {"events_with_a_simultaneous_one_before": len(same), "among_the_ten_nearest": count}


def gradient(events, reference):
    """Largest component of the gradient per event at the law of a complete fit, without those that push against the edge of the box, with the background of the fit
    and with the one that follows from its probabilities."""
    card, v, out = common.on_card(events), model.to_vector(reference["law"]), {}
    low, high = np.array(model.BOX).T
    renewed = np.maximum(card.smooth(reference["share"]), model.LEAST) / events.span
    for name, background in (("background of the fit", reference["background"]), ("background of its probabilities", renewed)):
        slope = model.evaluate(v, card, events, run.NONE, background, 0.0)[1]
        free = ~((v <= low) & (slope > 0) | (v >= high) & (slope < 0))
        out[name] = float(np.abs(slope[free]).max(initial=0))
    card.close()
    return out


def fits(body, path=""):
    """Every fit inside a result file, with the way to it."""
    if isinstance(body, dict):
        if "converged" in body and "at_the_edge_of_the_box" in body:
            yield path, body
        for key, value in body.items():
            yield from fits(value, f"{path}/{key}")
    elif isinstance(body, list):
        for k, value in enumerate(body):
            yield from fits(value, f"{path}/{k}")


def stored(results):
    """Fits of the frozen experiments that did not converge, ended at the edge of the box, passed 1500 passes or hold a number that is not finite."""
    count, unsound, long, strange, most = 0, [], [], [], 0
    for folder in ("choice", "limits", "smoothings", "later", "others", "synthetic", "largest"):
        for file in sorted((results / folder).rglob("*.json")):
            text = file.read_text(encoding="utf-8")
            if "NaN" in text or "Infinity" in text:
                strange.append(file.relative_to(results).as_posix())
            for path, fit in fits(json.loads(text)):
                count, most, where = count + 1, max(most, fit["passes"]), file.relative_to(results).as_posix() + path
                if not run.sound(fit):
                    unsound.append([where, fit["converged"], fit["at_the_edge_of_the_box"]])
                if fit["passes"] >= 1500:
                    long.append([where, fit["passes"], fit["converged"]])
    return {"fits": count, "most_passes": most, "not_sound": unsound, "at_least_1500_passes": long, "files_with_a_number_that_is_not_finite": strange}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    results, rows, held = PACKAGE / "results", {}, stored(PACKAGE / "results")
    run.say("fits", held["fits"], "most passes", held["most_passes"], "not sound", len(held["not_sound"]), "long", len(held["at_least_1500_passes"]), "strange", held["files_with_a_number_that_is_not_finite"])
    for name, floors in common.EXTERNAL.items():
        floor = common.main_of(floors)
        events, reference = common.smoothed(common.load(name, floor), common.chosen(name, results)), run.kept(name, floor, results)
        rows[name] = {"smallest_magnitude": floor, "events": len(events.m), "pairs": pairs(events, reference), "simultaneous": simultaneous(events), "gradient": gradient(events, reference)}
        run.say(name, rows[name]["simultaneous"], rows[name]["gradient"], {key: tuple(row.values()) for key, row in rows[name]["pairs"].items()})
    common.write_json(options.out / "code_review.json", {"catalogues": rows, "stored_fits": held, **common.stamp()})


if __name__ == "__main__":
    main()
