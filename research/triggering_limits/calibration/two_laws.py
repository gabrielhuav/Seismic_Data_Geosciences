"""Two laws, one background: how often the descriptive score with later events goes below its band when the law ends at 300 days and when it does not.

    python two_laws.py sources --work DIR                       fit the two source models of every catalogue (one process for each)
    python two_laws.py draw --work DIR --out DIR [--to 20]      draw and analyse synthetic catalogues; what is finished is kept
    python two_laws.py draw --development ...                   the same with nrcan-full, a development catalogue, to rehearse
    [--only scsn-hs2011 ...]

PLAN.md says what is compared and what was fixed before the first draw. Every source has a background made of Gaussians narrower than those of the
fits (a tenth; a quarter in comcat-global) that also changes in time. One law ends at 300 days and the other has no end. Every synthetic catalogue
goes through the whole procedure as if it had been observed: choice of the smoothing, complete and limited fits, score of the later events."""
import argparse
import json
import pathlib
import subprocess
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
PACKAGE = HERE.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402
import control_local                                                          # noqa: E402
import control_patches                                                        # noqa: E402
import run                                                                    # noqa: E402
from model import NONE                                                        # noqa: E402

LAWS = ("ends at 300 days", "has no end")
TESTED = ("300 days, matched", "1000 days, matched", "100 km, matched")        # the first one is the primary comparison
YEARS, BLOCKS, SEED = control_local.YEARS, 20, (2026, 12, 28)
CATALOGUES = {**common.EXTERNAL, "nrcan-full": common.DEVELOPMENT["nrcan-full"]}
RESULTS = {name: PACKAGE / "results" / ("development" if name in common.DEVELOPMENT else "") for name in CATALOGUES}


def finer(name):
    return control_patches.FINER.get(name, control_patches.USUAL)


def end_of(law, events):
    return common.limits(events)[control_local.END] if law == LAWS[0] else NONE


def observed(name):
    floor = common.main_of(CATALOGUES[name])
    return common.smoothed(common.load(name, floor), common.chosen(name, RESULTS[name])), floor


# ------------------------------------------------------------------------------------------------------------------------ sources
def fit_source(name, law, path):
    """As control_local.fit_sources, for either law: Gaussians in time of 2, 5 and 10 years; the one with the largest likelihood is kept."""
    from other_models import Local                                              # changes the kernel of the card: only in a process of its own
    events, floor = observed(name)
    limit, start, found = end_of(law, events), run.kept(name, floor, RESULTS[name]), {}
    for years in YEARS:
        engine = Local(events, float(years))
        engine.keep(limit.reach2, limit.longest)
        found[years] = common.fit(engine, events, limit, start)
        engine.close()
        if not run.sound(run.parts(found[years])):
            raise SystemExit(f"{name}, {law}, {years} years: the fit is not sound")
    best = max(found, key=lambda years: found[years]["log_likelihood"])
    np.savez(path, years=best, law=found[best]["law"], share=found[best]["share"], log_likelihoods=[found[y]["log_likelihood"] for y in YEARS],
             shares=[found[y]["share"].mean() for y in YEARS], laws=[found[y]["law"] for y in YEARS])


def source_path(work, name, law):
    return work / "sources" / f"{name}, {law}.npz"


def source(work, name, law):
    with np.load(source_path(work, name, law)) as kept:
        return {key: kept[key] for key in kept.files}


# ------------------------------------------------------------------------------------------------------------------------ one catalogue
def scored(plain, smoothing, labels):
    """later_ends.split with everything that a block contributes: number of events and both expected numbers, so that G, S and F can be rebuilt."""
    early = common.smoothed(run.until(plain, 0.7 * plain.span), smoothing)
    day, everywhere = plain.day[len(early.m):], common.limits(plain)
    blocks = np.array_split(np.arange(len(day)), BLOCKS)
    edges = np.array([early.span] + [(day[a[-1]] + day[b[0]]) / 2 for a, b in zip(blocks, blocks[1:])] + [plain.span])
    card, both = common.on_card(early), run.with_later(plain, early)
    whole = common.fit(card, early)
    usual, C = run.score(both, plain, early, whole, NONE, edges)
    body = {"later_events": len(day), "events_by_block": [len(b) for b in blocks], "expected_complete_by_block": C.tolist(),
            "complete": run.parts(whole), "sound": run.sound(run.parts(whole)), "laws": {}}
    for label in labels:
        limit = everywhere[label]
        card.keep(limit.reach2, limit.longest)
        result = common.fit(card, early, limit, whole)
        log, L = run.score(both, plain, early, result, limit, edges)
        body["laws"][label] = {"log_ratio_by_block": [float((log - usual)[b].sum()) for b in blocks], "expected_limited_by_block": L.tolist(),
                               "fit": run.parts(result), "sound": run.sound(run.parts(result))}
    card.close(), both.close()
    return body


def shares(plain, smoothing, parent, labels):
    """Complete and limited fits of the whole catalogue against the known truth and against each other."""
    events, truth = common.smoothed(plain, smoothing), float((parent < 0).mean())
    card, table = common.on_card(events), common.limits(events)
    whole, rows = common.fit(card, events), {}

    def against(result):
        return {**run.parts(result), "sound": run.sound(run.parts(result)), "error_percent": 100 * (float(result["share"].mean()) / truth - 1),
                "right_origin": float((result["origin"] == parent).mean())}

    rows["complete"] = against(whole)
    for label in labels:
        card.keep(table[label].reach2, table[label].longest)
        result = common.fit(card, events, table[label], whole)
        rows[label] = {**against(result), "change_percent": 100 * (float(result["share"].mean()) / float(whole["share"].mean()) - 1),
                       "same_origin": float((result["origin"] == whole["origin"]).mean()), "log_likelihood_gain": result["log_likelihood"] - whole["log_likelihood"]}
    card.close()
    return rows


def seed_of(name, law, draw):
    return [*SEED, LAWS.index(law), list(CATALOGUES).index(name), draw]


def one(name, law, draw, events, model_, work):
    limit = end_of(law, events)
    stamp = {"catalogue": name, "law": law, "draw": draw, "seed": seed_of(name, law, draw), "width in time (years)": float(model_["years"]), "width in space": finer(name)}
    begin = time.perf_counter()
    try:
        sample = control_local.simulate(events._replace(width=finer(name) * events.width), model_["law"], model_["share"], float(model_["years"]), stamp["seed"], limit)
    except RuntimeError as reason:                                              # the sequence did not die out: kept as a failure, never replaced
        return {**stamp, "failed": str(reason)}
    *columns, parent = sample
    folder = work / "parents"
    folder.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(folder / f"{name}, {law}, {draw}.npz", parent=parent.astype(np.int32))
    lag = (columns[0][parent >= 0] - columns[0][parent[parent >= 0]]) / 86_400e6
    plain, right = common.catalogue(*columns), common.chosen(name, RESULTS[name])
    labels = [label for label in TESTED if np.isinf(common.limits(plain)[label].longest) or common.limits(plain)[label].longest < 0.7 * plain.span]
    body = {**stamp, "events": len(parent), "sample_sha256": common.digest(*sample), "true_background_share": float((parent < 0).mean()),
            "true_parents_older_than_300_days": int((lag > 300).sum()), "longest_true_lag": float(lag.max()), "right": right}
    try:
        chosen, rows = run.by_later_events(plain)
    except ValueError:
        return {**body, "failed": "no smoothing has a sound fit on the first half"}
    body.update(chosen=chosen, choice={key: row.get("later_log_likelihood") for key, row in rows.items()}, later=scored(plain, chosen, labels),
                fits={"chosen": shares(plain, chosen, parent, labels[:1])}, closeness=control_patches.closeness(plain))
    if chosen != right:
        body["fits"]["right"] = shares(plain, right, parent, labels[:1])
    return {**body, "seconds": time.perf_counter() - begin}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("sources", "draw", "source"))
    parser.add_argument("--work", type=pathlib.Path, required=True, help="sources and true parents, too large for the repository")
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--from", type=int, default=1, dest="first")
    parser.add_argument("--to", type=int, default=20, dest="last")
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--laws", nargs="*", default=LAWS, choices=LAWS)
    parser.add_argument("--development", action="store_true")
    parser.add_argument("--name"), parser.add_argument("--law")
    options = parser.parse_args()
    if options.what == "source":
        return fit_source(options.name, options.law, source_path(options.work, options.name, options.law))
    names = [name for name in CATALOGUES if (name in common.DEVELOPMENT) == options.development and (not options.only or name in options.only)]
    if not options.development:
        import seal
        seal.check()                                                            # no external catalogue without the sealed plan
    (options.work / "sources").mkdir(parents=True, exist_ok=True)
    for name in names:
        for law in options.laws:
            path = source_path(options.work, name, law)
            if not path.exists():
                subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, "source", "--work", options.work, "--name", name, "--law", law], check=True)
                s = source(options.work, name, law)
                run.say(name, law, "years", int(s["years"]), "log-likelihoods", np.round(s["log_likelihoods"], 1).tolist(), "shares", np.round(s["shares"], 4).tolist(), "law", np.round(s["law"], 4).tolist())
    if options.what == "sources":
        return
    run.SMOOTHINGS = {key: value for key, value in run.SMOOTHINGS.items() if value}                       # the even background cannot be chosen
    data = {name: observed(name)[0] for name in names}
    for draw in range(options.first, options.last + 1):                         # one of every cell first, so that a part of the work is balanced
        for name in names:
            for law in options.laws:
                path = options.out / "draws" / f"{name}, {law}, {draw}.json"
                if path.exists():
                    continue
                kept = source(options.work, name, law)
                body = one(name, law, draw, data[name], kept, options.work)
                common.write_json(path, {**body, "source_sha256": common.digest(kept["law"], kept["share"], kept["years"]), **common.stamp()})
                if "failed" in body:
                    run.say(name, law, draw, "FAILED", body["failed"])
                    continue
                run.say(name, law, draw, body["events"], "events", round(body["seconds"]), "s")         # no score is printed while the work goes on


if __name__ == "__main__":
    main()
