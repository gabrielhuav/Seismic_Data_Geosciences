"""Apply the rules of PROTOCOL.md, section 7, to the result files: python decide.py results [--development]

Every planned file must exist and come from the sealed programs. A fit that did not converge or that touches the edge of the box cannot carry a verdict: a
rule that needs it counts as not holding in that catalogue, and the result says so."""
import json
import pathlib
import sys

import numpy as np

from common import DEVELOPMENT, ENDS, EXTERNAL, REGIONS, SMOOTHINGS, main_of, sealed, write_json
from run import SEEDS, WORLDS, sound


def read(path, sources=None):
    if not path.exists():
        raise SystemExit(f"no verdict: {path} is missing")
    body = json.loads(path.read_text(encoding="utf-8"))
    if sources and body.get("sources") != sources:
        raise SystemExit(f"no verdict: {path} was not made with the sealed programs")
    return body


def verdict(rows):
    """``rows``: catalogue -> its fits, its numbers and whether the rule holds with them. A region agrees when more than half of its catalogues do; a rule
    is supported when every region agrees."""
    by = {}
    for name, (fits, numbers, holds) in rows.items():
        good = all(fit is not None and sound(fit) for fit in fits)
        by[name] = {"holds": bool(good and holds), "sound": good, "numbers": numbers}
    regions = {region: bool(np.mean([by[name]["holds"] for name in names if name in by]) > 0.5) for region, names in REGIONS.items() if any(name in by for name in names)}
    return {"supported": all(regions.values()), "by_region": regions, "by_catalogue": by}


def rules(folder, sets, sources=None):
    floor = {name: main_of(floors) for name, floors in sets.items()}
    fitted = lambda name, label, at=None: read(folder / "limits" / f"{name}-{at or floor[name]}" / f"{label}.json", sources)               # noqa: E731
    swept = lambda name, smoothing: read(folder / "smoothings" / f"{name}-{floor[name]}" / f"{smoothing}.json", sources)                   # noqa: E731
    change = lambda *fits: [fit["change_percent"] for fit in fits]                                                                       # noqa: E731
    days, near = "300 days, matched", "100 km, matched"

    def limits(labels, holds, numbers=change):
        """A rule on the fits with these limits and the chosen background."""
        def test(name):
            fits = [fitted(name, label) for label in labels]
            values = numbers(*fits)
            return [fitted(name, "complete"), *fits], values, holds(*values)
        return test

    def told(name):
        rows = {key: swept(name, key) for key, value in SMOOTHINGS.items() if value}
        ratio = {key: row["limits"][days]["change_percent"] / row["limits"][days]["predicted_change_percent"] for key, row in rows.items()}
        return ([row["complete"] for row in rows.values()] + [row["limits"][days] for row in rows.values()], list(ratio.values()),
                all(0.5 <= x <= 1.5 for x in ratio.values()))

    def later(label, holds):
        def test(name):
            scores = read(folder / "later" / f"{name}-{floor[name]}.json", sources)["scores"]
            row = scores[f"{label}; with its limit"]
            return [row["fit"], scores["complete; without a limit"]["fit"]], [row["gain"], row["gain_error"]], holds(row["gain"], row["gain_error"])
        return test

    def near_enough(name):
        rows = [fitted(name, near), swept(name, "20 neighbours")["limits"][near]]
        return [fitted(name, "complete"), swept(name, "20 neighbours")["complete"], *rows], change(*rows), all(abs(x) <= 2 for x in change(*rows))

    def drawn(rule):
        """A rule on the synthetic catalogues. ``rule`` receives a function that gives one number of a fit (``key``; ``label``: limit) in every catalogue
        drawn from one model, by default fitted with the background of that model, and returns its numbers and whether it holds."""
        def test(name):
            used = []

            def get(kind, law, label, key, smoothing=None):
                world = f"{kind} background, law {law}"
                files = [read(folder / "synthetic" / f"{name}-{sets[name][0]}, {world}, {seed}.json", sources) for seed in range(1, SEEDS + 1)]
                fits = [file.get("fits", {}).get(smoothing or WORLDS[world][0], {}).get(label) for file in files]
                used.extend(fits)
                return np.array([np.nan if fit is None else fit[key] for fit in fits], float)
            numbers, holds = rule(get)
            return used, [None if np.isnan(x) else float(x) for x in numbers], holds
        return test

    kinds, endless, ending = ("fine", "smooth"), "without end", "that ends"

    def too_near(get):
        miss = [[np.abs(get(kind, endless, label, "error_percent")).mean() for label in (days, "complete")] for kind in kinds]
        return [x - y for x, y in miss], all(x - y >= 2 for x, y in miss)

    def apart(get):
        rise = [(get(kind, endless, days, "change_percent").min(), get(kind, ending, days, "change_percent").max()) for kind in kinds]
        return [x for pair in rise for x in pair], all(least > most for least, most in rise)

    def seems(get):
        right, wrong = (get("fine", ending, days, "change_percent", smoothing).mean() for smoothing in (None, "20 neighbours"))
        return [right, wrong], wrong >= max(3, 1.5 * right)

    def too_far(get):
        miss = [[np.abs(get(kind, ending, label, "error_percent")).mean() for label in ("complete", ENDS)] for kind in kinds]
        return [x - y for x, y in miss], all(x - y <= 3 for x, y in miss)

    def parents(get):
        fall = [100 * (get(kind, endless, "complete", "right_origin") - get(kind, endless, days, "right_origin")).mean() for kind in kinds]
        return fall, all(x <= 3 for x in fall)

    def grows(name):
        rows = [swept(name, key)["limits"][days] for key in ("5 neighbours, at least 1 km", "10 neighbours", "40 neighbours")]
        return rows, change(*rows), rows[0]["change_percent"] < rows[1]["change_percent"] < rows[2]["change_percent"]

    def even(name):
        row = swept(name, "even")
        return [row["complete"], row["limits"]["100 lengths, whole"]], change(row["limits"]["100 lengths, whole"]), row["limits"]["100 lengths, whole"]["change_percent"] > 10

    def smaller(name):
        rows = [fitted(name, "100 lengths, whole", at) for at in (sets[name][-1], sets[name][0])]
        return rows + [fitted(name, "complete", at) for at in (sets[name][-1], sets[name][0])], change(*rows), rows[0]["change_percent"] > rows[1]["change_percent"]

    seen = lambda a, b, c, d: change(a, b, c, d) + [fit["lost_percent_by_its_own_law"] / fit["lost_percent"] for fit in (a, c)]             # noqa: E731
    tests = {
        "R1 time matters more than distance": limits((days, near), lambda x, y: abs(x) >= 5 * abs(y)),
        "R2 100 km hardly matter": near_enough,
        "R3 an integral that ignores the limit does more harm and hides a part of it": limits(
            ("300 days, whole", days, "1000 days, whole", "1000 days, matched"), lambda a, b, c, d, x, y: a > b and c > d and x < 0.75 and y < 0.75, seen),
        "R4a the change by 300 days can be told from the complete fit": told,
        "R4b aftershocks lost in space find another parent": limits((near,), lambda x, y: abs(x) <= max(0.5, abs(y) / 2),
                                                                 lambda a: [a["change_percent"], a["predicted_change_percent"]]),
        "R5a later events reject 300 days": later(days, lambda gain, error: gain < -2 * error),
        "R5b later events do not reject 100 km": later(near, lambda gain, error: gain >= -2 * error),
        "R6a where the law has no end, 300 days go farther from the truth": drawn(too_near),
        "R6b the change by 300 days is larger where the law has no end": drawn(apart),
        "R6c a background that is too smooth makes a harmless limit look harmful": drawn(seems),
        "R6d where the law ends, the complete fit is nearly as good as the one that ends there": drawn(too_far),
        "R7 the harm of 100 lengths grows with more small events": smaller,
        "R8 with an even background 100 lengths matter": even,
        "R9 the smoother the background, the more 300 days matter": grows,
        "R10 the most probable parents hardly notice": drawn(parents)}
    return {rule: verdict({name: test(name) for name in sets if test is not smaller or len(sets[name]) > 1}) for rule, test in tests.items()}


def main(folder, sets, sources=None):
    table = rules(folder, sets, sources)
    write_json(folder / "decisions.json", table)
    for rule, row in table.items():
        print(f"{'supported    ' if row['supported'] else 'NOT supported'} {sum(row['by_region'].values())} of {len(row['by_region'])} regions  {rule}")
        for name, x in row["by_catalogue"].items():
            print(f"      {'yes' if x['holds'] else 'no ' if x['sound'] else '?  '} {name:16s}", json.dumps(x["numbers"], default=float)[:150])


if __name__ == "__main__":
    development = "--development" in sys.argv
    main(pathlib.Path(sys.argv[1]), DEVELOPMENT if development else EXTERNAL,
         None if development else {name: value for name, value in sealed()["sha256"].items() if name.startswith(("python/", "experiments/"))})
