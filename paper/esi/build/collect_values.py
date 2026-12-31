"""Write values.json: every number of the manuscript, taken from the results of the package and formatted once.

    python collect_values.py --results <exact_parent_search/results> --registry <CATALOGS.json> --model <triggering_limits> --out values.json

The names are systematic, so that a reader can find where a number of the text comes from:
    events.<catalogue>                       b.<catalogue>
    time.<plan>.<cell>                       seconds, median
    time.card.<catalogue>.<w1 or w0>         the same for all pairs on the graphics card; ratio.card... against the index with one thread
    ratio.<plan>.<cell>                      time over the time of the main design for the same problem, with one thread
    ratio.smallest|largest.<w>.<design>      the same over the five catalogues; ...scan-12.against-12: both with 12 threads; ratio.card.smallest|largest.<w>
    memory.<cell>                            megabytes
    slope.<series>
    rule.<run>.<rule>.<threshold>.<measure>  per cent; measures in MEASURES; with _count, whole numbers
    smallest|largest.all|complete.<rule>...  the same over the five catalogues, complete or above completeness
    exact.<run>.<group>.<threshold>.<count>  clusters of the exact result
    candidates.rules|links|harmless[.word]   rules that leave out candidates: how many, how many change 1 % of the strong links somewhere, how many are harmless
                                             in every catalogue
    repeated.<kind>.<method>.<threads>       seconds
    script.<engine>.<problem>                seconds in JavaScript
    original.<catalogue>.<value>             the program of Kasahara (2016) beside the index (added): seconds, ratio, events compared, different parents
    unchanged.<events>.here|published        seconds of that program without any change;  ellipsoid.*, depths.*  parents that change with them
    original.over_strips.*, original.tree.*  that program over our version of the strips, both without a floor; the index measured beside it (s)
    original.strips_over_index.*, original.<catalogue>.strips|over_strips|strips_over_index  our version of the strips without a floor: seconds, and the ratios
    ratio.smallest|largest.adverse.strips    our version of the strips over the index in the adverse cases; adverse.cases|timed: how many cases, and how many with strips
    smallest|largest.m3.5.horizon.*          the horizon from magnitude 3.5 on, as its authors use it
    conventions.latest.types                 most events whose type changes if the parent is the last of equal candidates, in any run and with any threshold;
    conventions.types.<catalogue>            largest change of the event types by the conventions that question 5 judges (%), each with its own threshold;
                                             conventions.types.reference_threshold.*: with the threshold of the reference;  .but.<catalogue>: in the others
    conventions.qtm.coincident.refitted|fixed  type changes (%) in all QTM events for coincident epicentres set 0.1 m apart, with each threshold
    load.card|repeated|script|original.above|of     runs above the limits of the protocol after three attempts;  load.card.w1.*: those with w = 1
    disturbed.*                              cells measured while other programs used more than 5 per cent of the computer
    identity.*, counts.*                     whole numbers;  review.*: what the remarks of an outside review change in the audit
    frozen.<exact or model>.date|time        when each protocol was sealed (UTC)
    model.*, background.*, later.*, others.*, known.*, span.*, largest.*, rule.*      the triggering model: see model_values.py
"""
import argparse
import datetime
import json
import math
import pathlib
import re
import statistics
import sys

from model_values import commas

MAIN = "tree-frontier"
WORDS = ("none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
JUDGED = ("latest", "skipped", "coincident at 0.1 m", "coincident at 10 m", "floor 1 m")          # the conventions that question 5 of the protocol judges
MISSING = "–"


def whole(n):
    return f"{int(round(n)):,}"


def significant(x, digits):
    """Rounded to ``digits`` significant figures, never in scientific notation; whole part always complete."""
    if x == 0:
        return "0"
    exponent = int(f"{x:.{digits - 1}e}".split("e")[1])                        # of the rounded number: 9.97 is 10 with two figures, not 10.0
    text = f"{x:.{max(0, digits - 1 - exponent)}f}"
    return f"{float(text):,.0f}" if "." not in text else text


def seconds(x):
    return significant(x, 3)


def ratio(x):
    return significant(x, 2) if x < 10 else significant(x, 2 if x < 100 else 3)


def percent(part, total):
    """Shares below 0.01 per cent that are not zero say so."""
    if part == 0:
        return "0"
    x = 100 * part / total
    return "<0.01" if x < 0.01 else f"{x:.2f}" if round(x, 2) < 1 else significant(x, 2)


def name(text):
    return re.sub(r"[^\w.-]+", "-", text.strip()).strip("-")


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


class Values(dict):
    def __setitem__(self, key, value):
        key = name(key)
        if key in self and self[key] != value:
            raise SystemExit(f"two values for {key}: {self[key]} and {value}")
        super().__setitem__(key, value)


def catalogues(values, registry):
    for c in registry["catalogs"]:
        used = c["events"] - (c.get("magnitude_missing") or 0)
        values[f"events.{c['name']}"] = whole(used)
        values[f"b.{c['name']}"] = f"{c['gutenberg_richter']['b']:.2f}"
        values[f"mc.{c['name']}"] = f"{c['gutenberg_richter']['mc_max_curvature_plus_0.2']:.1f}"
        values[f"least.{c['name']}"] = f"{c['magnitude_quantiles_0_1_50_99_100'][0]:.2f}"
        shared = c.get("events_sharing_an_epicentre")
        if shared is not None:
            values[f"shared.{c['name']}"] = percent(shared, c["events"])


def setting(values, rows, derived):
    """Computer, programs, chosen parameters and sizes."""
    if len(derived["environments"]) != 1:
        raise SystemExit("the measurements come from more than one computer or set of programs")
    here = derived["environments"][0]
    processor = re.sub(r"\(R\)|\(TM\)| with .*| CPU.*| Processor.*|\s+\d+-Core.*", "", here["processor"])
    values.update({"computer.processor": processor, "computer.cores": whole(here["cores"]), "computer.threads": whole(here["threads"]),
                   "computer.memory": whole(here["memory_gib"]), "computer.system": here["system"]})
    for program in ("python", "numpy", "numba", "llvm"):
        values[f"program.{program}"] = here[program]
    main = [row for row in rows if row["plan"] == "designs" and row["id"].endswith(f".w1.{MAIN}")]
    values["design.leaf"], values["design.cap"] = whole(main[0]["options"]["leaf"]), whole(main[0]["options"]["cap"])
    values["design.repetitions"] = whole(min(row["repetitions"] for row in main))
    sampled = {row["queries"] for row in rows if row["plan"] == "designs" and row["queries"]}
    if len(sampled) == 1:
        values["sample.queries"] = whole(sampled.pop())
    synthetic = [row["events"] for row in rows if row["catalogue"].startswith("etas") and row["plan"] == "scaling"]
    if synthetic:
        values["events.synthetic_largest"] = whole(max(synthetic))


def timed(values, rows, derived):
    table = {(row["plan"], row["id"]): row for row in rows}
    # Q3 separates the controlled ablation from the two separately tuned designs.
    common = []
    leaves = set()
    for name in sorted({r["catalogue"] for r in rows if r["plan"] == "ablation"}):
        pairs = (table["ablation", name + ".cap1"], table["ablation", name + ".cap4"],
                 table["designs", name + ".w1.tree-maxima"], table["designs", name + ".w1." + MAIN])
        if any(r["repetitions"] != 3 or r["options"]["threads"] != 1 or r["options"]["w"] != 1 for r in pairs):
            raise ValueError(f"Non-comparable timings for Q3: {name}")
        a, b = pairs[:2]
        common.append(a["total_s"] / b["total_s"])
        leaves.add(tuple(r["options"]["leaf"] for r in pairs))
    if len(common) != 5 or leaves != {(128, 128, 512, 128)}:
        raise ValueError("Q3 leaf capacities changed")
    values["frontier.shared.least"] = ratio(min(common))
    values["frontier.shared.most"] = ratio(max(common))
    values["frontier.maxima.leaf"] = str(next(iter(leaves))[2])
    total = lambda row: row.get("scaled_total_s", row["total_s"])                                                    # noqa: E731
    main = {row["problem"]: total(row) for row in rows if row["plan"] == "designs" and row["id"].endswith("." + MAIN)}
    for (plan, cell), row in table.items():
        if ".memory." in cell:
            if "peak_increase_bytes" in row:
                values[f"memory.{cell.replace('.memory.', '.')}"] = significant(row["peak_increase_bytes"] / 2 ** 20, 2)
            continue
        values[f"time.{plan}.{cell}"] = seconds(total(row))
        if row["problem"] in main:
            values[f"ratio.{plan}.{cell}"] = ratio(total(row) / main[row["problem"]])
        if row.get("pairs"):
            values[f"pairs.{plan}.{cell}"] = significant(row["pairs"] / row["events"], 2)
    if ("definition", "hs2011-m2.numpy-rows") in table:
        values["array_rows.different"] = whole(table["definition", "hs2011-m2.numpy-rows"]["different_parents"])
    spread = [row["total_max_s"] / row["total_min_s"] for row in rows if row["total_s"] >= 1 and row["repetitions"] > 1]
    if spread:
        values["identity.largest_spread"] = significant(max(spread), 2)
    identity = derived["identity"]
    for key in ("cells", "compared", "problems"):
        values[f"identity.{key}"] = whole(identity[key])
    values["identity.planned"] = whole(len(rows))                                                                         # with the array rows
    values["identity.different"] = whole(len(identity["with_differences"]))
    counted = [row for row in rows if row["id"] != "hs2011-m2.numpy-rows"]                                            # the array rows are no search of the package
    if len(counted) != identity["cells"] or sum(bool(row["compared"]) for row in counted) != identity["compared"]:
        raise SystemExit("two counts of the measured combinations")
    plain = [json.dumps({key: x for key, x in (row["cell"] if isinstance(row["cell"], dict) else json.loads(row["cell"])).items() if key != "memory"}, sort_keys=True) for row in counted]
    values["identity.combinations"] = whole(len(set(plain)))                                                           # some stand in two plans
    memory = [text for row, text in zip(counted, plain) if '"memory": true' in json.dumps(row["cell"]).replace('\\', "")]
    timed = {text for row, text in zip(counted, plain) if '"memory": true' not in json.dumps(row["cell"]).replace('\\', "")}
    if not set(memory) <= timed:
        raise SystemExit("a run for the memory repeats no timed combination")
    values["identity.memory"] = whole(len(memory))
    values["identity.runs"], values["identity.references"] = whole(sum(row["repetitions"] for row in counted)), whole(sum(not row["compared"] for row in counted))
    load = [seen["others_percent"] for seen in derived["still_disturbed"].values() if seen["others_percent"] is not None]
    values["disturbed.cells"], values["disturbed.largest"] = whole(len(derived["still_disturbed"])), significant(max(load, default=0), 2)
    # The separate NumPy check uses different distance arithmetic and is outside the identity comparison.
    parents = sum(row["compared"] * min(row["queries"] or row["events"], row["events"]) for row in counted if row["compared"])
    values["identity.parents"] = whole(parents)
    values["identity.parents_millions"] = significant(parents / 1e6, 3)
    for series, slope in derived["slopes_from_100000_events"].items():
        if slope is not None:
            values[f"slope.{series}"] = f"{slope:.2f}"
    for series, body in derived["crossover_with_the_scan"].items():
        values[f"crossover.{series}"] = whole(body["tree_faster_from"]) if body["tree_faster_from"] else MISSING
    # smallest and largest ratio of a design over the catalogues
    groups = {}
    for (plan, cell), row in table.items():
        parts = cell.split(".")
        if plan == "designs" and len(parts) == 3 and parts[1] in ("w0", "w1", "wb") and row["problem"] in main:
            groups.setdefault(f"{parts[1]}.{parts[2]}", []).append(total(row) / main[row["problem"]])
        for other in ("scan", "strips-as-published"):                                                                # both with 12 threads
            for w in ("w1", "w0"):
                if plan == "designs" and cell.endswith(f".{w}.{other}-12"):
                    groups.setdefault(f"{w}.{other}-12.against-12", []).append(total(row) / total(table[plan, cell.replace(f"{other}-12", f"{MAIN}-12")]))
        if plan == "adverse" and cell.endswith(".strips"):
            groups.setdefault("adverse.strips", []).append(total(row) / total(table[plan, cell.replace(".strips", f".{MAIN}")]))
    for key, group in groups.items():
        values[f"ratio.smallest.{key}"], values[f"ratio.largest.{key}"] = ratio(min(group)), ratio(max(group))
    adverse = [row for (plan, _), row in table.items() if plan == "adverse"]
    values["adverse.cases"], values["adverse.timed"] = WORDS[len({row["id"].split(".")[0] for row in adverse})], WORDS[len(groups["adverse.strips"])]
    values["adverse.different"] = whole(sum(row["different_parents"] or 0 for row in adverse))


MEASURES = {"links": ("strong_links_changed", "strong_links"), "lost": ("strong_links_lost", "strong_links"), "gained": ("strong_links_gained", "strong_links"),
            "types": ("types_changed", "events"), "mainshocks": ("mainshock_changed", "clustered_events"),
            "families_broken": ("families_broken", "families"), "leaf_depth": ("leaf_depth_changed", "large_families"),
            "one_family": ("types_changed_in_one_family", "types_changed")}


def audited(values, folder):
    """A run is <catalogue>[-m<cut>]-d<d>-w<w>. The spans go over the complete catalogues with d = 1.6 (all) and over those above completeness."""
    spans = {}
    for path in sorted(folder.glob("audit-*.json")):
        audit = read(path)
        key = path.stem[len("audit-"):]
        cut, every = audit["min_magnitude"], all(len(section["rules"]) > 1 for section in audit["groups"].values())
        scope = "all" if cut is None else "complete"
        for group, section in audit["groups"].items():
            for threshold, exact in section["exact"].items():
                start = f"exact.{key}.{group}.{threshold}"
                for count in ("strong_links", "singles", "families", "foreshocks", "aftershocks", "largest_family"):
                    values[f"{start}.{count}"] = whole(exact[count])
                values[f"{start}.strong_links_percent"] = percent(exact["strong_links"], exact["events"])
                values[f"{start}.threshold"] = f"{exact['threshold_log10']:.2f}"
                last = section["equal_mainshocks"][threshold]
                values[f"last_mainshock.{key}.{group}.{threshold}.types"] = percent(last["types_changed"], exact["events"])
                values[f"last_mainshock.{key}.{group}.{threshold}.families"] = percent(last["families_with_equal_largest"], max(1, last["families"]))
            values[f"zero.{key}.{group}"] = whole(section["zero_eta"])
            for rule, result in section["rules"].items():
                start = f"rule.{key}.{rule}"
                values[f"{start}.parents"] = percent(result["changed_parents"], result["linked_events"])
                values[f"{start}.parents_count"] = whole(result["changed_parents"])
                values[f"{start}.orphans_count"] = whole(result["left_without_parent"])
                if result["own_mixture"]["crossing"] is not None:
                    values[f"{start}.threshold"] = f"{result['own_mixture']['crossing']:.2f}"
                for threshold, body in result["at_thresholds"].items():
                    totals = {**body["exact"], **{k: v for k, v in body.items() if not isinstance(v, (dict, list))}}
                    for measure, (part, of) in MEASURES.items():
                        values[f"{start}.{threshold}.{measure}"] = percent(body[part], max(1, totals[of]))
                        values[f"{start}.{threshold}.{measure}_count"] = whole(body[part])
                        if every and audit["metric"]["d"] == 1.6 and rule != "oldest":
                            spans.setdefault(f"{scope}.{rule}.{threshold}.{measure}", []).append((body[part] / max(1, totals[of]), body[part], max(1, totals[of])))
        if cut == 3.5 and audit["metric"]["d"] == 1.6:                                                                # the horizon as its authors use it
            body = audit["groups"]["restrictions"]["rules"]["horizon"]["at_thresholds"]["mixture"]
            spans.setdefault("m3.5.horizon.mixture.links", []).append((body["strong_links_changed"] / body["exact"]["strong_links"], body["strong_links_changed"], body["exact"]["strong_links"]))
    for key, shares in spans.items():
        values[f"smallest.{key}"], values[f"largest.{key}"] = percent(*min(shares)[1:]), percent(*max(shares)[1:])


def judged(values, folder, decisions):
    """How many of the rules that leave out candidates change 1 % of the strong links in some catalogue, and how many are harmless in all of them; and the
    largest change of the event types by a convention, over all of them."""
    if not decisions:
        return
    verdicts = decisions["Q4_harmless"]
    rules = list(verdicts[next(iter(verdicts))])
    linked, types, one = {rule: 0.0 for rule in rules}, {}, {}
    qtm = {}
    for path in sorted(folder.glob("audit-*.json")):
        audit = read(path)
        if audit["metric"]["d"] != 1.6 or audit["min_magnitude"] is not None:
            continue
        for rule in rules:
            body = audit["groups"]["restrictions"]["rules"].get(rule, {"at_thresholds": {}})["at_thresholds"].get("mixture")
            if body:
                linked[rule] = max(linked[rule], body["strong_links_changed"] / max(1, body["exact"]["strong_links"]))
        for rule, result in audit["groups"].get("conventions", {"rules": {}})["rules"].items():
            for threshold, found in (("refitted", types), ("mixture", one)):                                               # its own threshold, or that of the reference
                body = result["at_thresholds"].get(threshold)
                if body and rule in JUDGED:
                    share = body["types_changed"] / body["exact"]["events"]
                    found[audit["catalogue"]] = max(found.get(audit["catalogue"], 0.0), share)
                    if audit["catalogue"] == "scedc-qtm" and audit["metric"]["w"] == 1:
                        qtm[rule, threshold] = share
    # The maxima in QTM come from different conventions. Compare the same 0.1 m rule under both thresholds.
    coincident = "coincident at 0.1 m"
    if qtm[coincident, "refitted"] != types["scedc-qtm"] or qtm["skipped", "mixture"] != one["scedc-qtm"]:
        raise ValueError("Check which conventions change the most event types in QTM")
    values["conventions.qtm.coincident.refitted"] = f"{100 * qtm[coincident, 'refitted']:.2f}"
    values["conventions.qtm.coincident.fixed"] = f"{100 * qtm[coincident, 'mixture']:.2f}"
    for catalogue, body in verdicts.items():
        for rule in rules:
            values[f"harmless.{catalogue}.{rule}"] = "yes" if body[rule]["harmless"] else "no"
    values["candidates.rules"] = str(len(rules))
    values["candidates.links"] = str(sum(share >= 0.01 for share in linked.values()))
    values["candidates.links.word"] = WORDS[int(values["candidates.links"])]
    values["candidates.harmless"] = str(sum(all(body[rule]["harmless"] for body in verdicts.values()) for rule in rules))
    values["candidates.harmless.word"] = WORDS[int(values["candidates.harmless"])]
    values["conventions.judged"] = WORDS[len(JUDGED)]
    late = [body["types_changed"] for path in sorted(folder.glob("audit-*.json"))
            for body in read(path)["groups"].get("conventions", {"rules": {}})["rules"].get("latest", {"at_thresholds": {}})["at_thresholds"].values() if body]
    values["conventions.latest.types"], values["conventions.latest.runs"] = str(max(late)), str(len(late))
    for label, found in (("types", types), ("types.reference_threshold", one)):
        values[f"conventions.{label}.most"] = significant(100 * max(found.values()), 2)
        for catalogue, share in found.items():
            values[f"conventions.{label}.{catalogue}"] = significant(100 * share, 2)
            values[f"conventions.{label}.but.{catalogue}"] = significant(100 * max(other for name_, other in found.items() if name_ != catalogue), 2)


def repeated(values, folder):
    results = {path.stem[len("repeated-"):]: read(path) for path in sorted(folder.glob("repeated-*.json"))}
    for key, body in results.items():
        values[f"repeated.{key}"] = seconds(body["seconds_scaled"])
        values[f"repeated.{key}.searches"] = whole(body["searches_of_the_analysis"])
        same = results.get(f"{body['workload']}-index-{key.split('-', 2)[2]}")
        if same:
            values[f"repeated.{key}.ratio"] = ratio(body["seconds_scaled"] / same["seconds_scaled"])
    for body in results.values():
        values[f"repeated.{body['workload']}.events"] = whole(body["events"])
        if body["events_of_a_random_catalogue"]:
            values[f"repeated.{body['workload']}.background"] = whole(body["events_of_a_random_catalogue"])
            values[f"repeated.{body['workload']}.random"] = whole(body["searches_of_the_analysis"] - 1)
    for workload in {body["workload"] for body in results.values()}:
        digests = {body["digest"] for body in results.values() if body["workload"] == workload and not body["scaled"]}
        if len(digests) > 1:
            raise SystemExit(f"the repeated searches of {workload} differ between methods")


def scripts(values, folder):
    for path in sorted(folder.glob("*.json")):
        body = read(path)
        if isinstance(body, dict) and "different_from_python" in body:
            values[f"script.{path.stem}"] = seconds(statistics.median(body["seconds"]))
            values[f"script.{path.stem}.different"] = whole(body["different_from_python"])


def counts(values, folder):
    """Published numbers beside those of this work, for every cut-off and floor that was tried, and how many are equal."""
    body = read(folder / "published-counts.json")
    if not body:
        return
    shown = lambda x: whole(x) if isinstance(x, int) else f"{x:.3f}" if x < 1 else f"{x:.2f}"                        # noqa: E731
    for run in body["runs"]:
        start, tried, apart = f"counts.m{run['cutoff']}.floor{run['floor_m']:g}", [], []
        values[f"{start}.zero"] = whole(run["zero_eta"])
        for title, comparison in (("all", run.get("comparison", {})), *((name(key), s["comparison"]) for key, s in run["sequences"].items())):
            for field, c in comparison.items():
                values[f"{start}.{title}.{field}"], values[f"{start}.{title}.{field}.published"] = shown(c["computed"]), shown(c["published"])
                tried.append(c["equal"])
                if not c["equal"]:
                    apart.append((abs(c["computed"] / c["published"] - 1), f"{title} {field}"))
        values[f"{start}.compared"], values[f"{start}.equal"] = whole(len(tried)), whole(sum(tried))
        totals = [share for share, where in apart if where in ("all single", "all mainshock", "all aftershock", "all foreshock")]
        if totals:
            values[f"{start}.apart.totals"] = significant(100 * max(totals), 1)
        if apart:
            for label, (share, where) in zip(("most", "second"), sorted(apart, reverse=True)):
                values[f"{start}.apart.{label}"], values[f"{start}.apart.{label}.where"] = significant(100 * share, 2), where
        values[f"{start}.different"] = whole(len(tried) - sum(tried))


def program(values, folder):
    """Largest errors of the library functions, in units of 2^-52 rounded up, and the check of the machine code."""
    errors, code = read(folder / "library-errors.json"), read(folder / "object-code.json")
    if errors:
        for engine in ("python", "node"):
            for function in ("asin", "pow"):
                worst = max(row[function] for row in errors[engine].values())
                values[f"library.{engine}.{function}"] = f"{int(worst * 100 + 0.999) / 100:.2f}"
        values["library.largest"] = f"{int(max(row[f] for e in ('python', 'node') for row in errors[e].values() for f in ('asin', 'pow')) * 100 + 0.999) / 100:.2f}"
    faults, planned = read(folder / "faults.json"), read(folder.parents[1] / "tests" / "faults.json")
    if faults and planned and len(faults) != len(planned):
        print(f"the tests with faults are not finished: {len(faults)} of {len(planned)}")
    elif faults:
        if any(not row["noticed"] and "harmless" not in row for row in faults):
            raise SystemExit("the tests miss a fault that changes results")
        values["faults.total"], values["faults.noticed"] = whole(len(faults)), whole(sum(row["noticed"] for row in faults))
        values["faults.harmless"] = whole(sum(not row["noticed"] for row in faults))
    if code:
        values["kernels.checked"] = whole(len(code["kernels"]))
        values["kernels.fused"] = whole(sum(row["elsewhere"] for row in code["kernels"].values()))


def cohorts(values, folder):
    body = read(folder / "published-engines.json")
    if not body:
        return
    values["cohorts.number"] = whole(len(body["cohorts"]))
    for engine in ("published_python", "published_javascript"):
        values[f"cohorts.{engine}.different"] = whole(sum(c[engine]["different_parents"] for c in body["cohorts"]))


def card(values, folder, rows):
    index, groups = {row["id"]: row["total_s"] for row in rows if row["plan"] == "designs"}, {}
    for path in sorted(folder.glob("card-*.json")):
        body = read(path)
        cell = f"{body['catalogue']}.w{body['w']:g}"
        values[f"time.card.{cell}"] = seconds(body["median_s"])
        if f"{cell}.{MAIN}" in index:
            values[f"ratio.card.{cell}"] = ratio(body["median_s"] / index[f"{cell}.{MAIN}"])
            groups.setdefault(f"w{body['w']:g}", []).append(body["median_s"] / index[f"{cell}.{MAIN}"])
            groups.setdefault(f"w{body['w']:g}.against-12", []).append(body["median_s"] / index[f"{cell}.{MAIN}-12"])
    for w, group in groups.items():
        values[f"ratio.card.smallest.{w}"], values[f"ratio.card.largest.{w}"] = ratio(min(group)), ratio(max(group))


def growth(values):
    """Smallest and largest slope of the logarithm of the time against that of the number of events, over the three series of sizes."""
    for design in ("tree", "strips", "scan"):
        slopes = [float(values[key]) for key in values if key.startswith("slope.") and f"-{design}-" in key]
        values[f"growth.{design}.least"], values[f"growth.{design}.most"] = f"{min(slopes):.2f}", f"{max(slopes):.2f}"
        values[f"growth.{design}.series"] = whole(len(slopes))
        values[f"growth.{design}.met"] = whole(sum(slope <= 1.2 for slope in slopes))
        values[f"growth.{design}.met.word"] = WORDS[sum(slope <= 1.2 for slope in slopes)]
        values[f"growth.{design}.series.word"] = WORDS[len(slopes)]


def loaded(values, folder):
    """Runs outside the plans that stayed above the limits of the protocol (section 7) after three attempts."""
    above = lambda run: run["suspended_s"] > 1 or (run["elapsed_s"] >= 1 and run["others_percent"] > 5) or run.get("card_load_before_percent", 0) > 5      # noqa: E731
    for label, part in (("card", "card"), ("repeated", "repeated"), ("script", "javascript")):
        runs = [(path.stem, run) for path in sorted((folder / part).glob("*.json")) for body in [read(path)] for run in (body["runs"] if part == "card" else [body])]
        high = [(stem, run) for stem, run in runs if above(run)]
        values[f"load.{label}.of"], values[f"load.{label}.above"] = whole(len(runs)), whole(len(high))
        if part == "card":
            values["load.card.above.processor"] = whole(sum(run["elapsed_s"] >= 1 and run["others_percent"] > 5 for _, run in high))
            for label_, pattern in (("load.card", "*.json"), ("load.card.w1", "*-w1.json")):                              # largest distance of a run from the median of its catalogue
                bodies = [read(path) for path in (folder / part).glob(pattern)]
                values[f"{label_}.spread"] = significant(100 * max(max(body["range_s"][1] / body["median_s"] - 1, 1 - body["range_s"][0] / body["median_s"]) for body in bodies), 2)
            values["load.card.w1.of"], values["load.card.w1.above"] = whole(sum(stem.endswith("-w1") for stem, _ in runs)), whole(sum(stem.endswith("-w1") for stem, _ in high))
        elif high:
            shares = [run["others_percent"] for _, run in high]
            values[f"load.{label}.least"], values[f"load.{label}.most"] = significant(min(shares), 2), significant(max(shares), 2)


def original(values, folder, rows):
    """The program of Kasahara (2016) itself, beside the index (added)."""
    compared, different, repeated_rows, ratios, beside, over, slower, disturbed = 0, 0, 0, [], [], [], [], 0
    apart, strips = read(folder / "original-differences.json"), read(folder / "strips-without-floor.json")
    if not apart:
        return
    for path in sorted(folder.glob("original-scsn-hs2016*.json")) + [folder / f"original-{name_}.json" for name_ in apart["catalogues"]]:
        body, key = read(path), path.stem.replace("original-", "original.").replace("scsn-hs2016-last-500000", "author")
        median = body["median_s"]
        values.update({f"{key}.events": whole(body["events"]), f"{key}.search": seconds(median["original"]), f"{key}.with_reading": seconds(median["original_with_reading_s"]),
                       f"{key}.index-1": seconds(median["index-1"]), f"{key}.index-12": seconds(median["index-12"]), f"{key}.ratio": ratio(median["original"] / median["index-1"]),
                       f"{key}.compared": whole(body["compared"]), f"{key}.different": whole(body["different_parents"]), f"{key}.zero": whole(body["zero_proximity"][1])})
        if body["catalogue"] in apart["catalogues"]:
            found = apart["catalogues"][body["catalogue"]]
            if (found["compared"], found["different"]) != (body["compared"], body["different_parents"]):
                raise SystemExit(f"two counts of the different parents of {body['catalogue']}")
            compared, different, repeated_rows = compared + found["compared"], different + found["different"], repeated_rows + found["same_time_place_and_magnitude"]
            ratios.append(median["original"] / median["index-1"]), beside.append(median["index-1"])
            ours = strips["catalogues"][body["catalogue"]]                                      # our version of the strips, also without a floor
            if not ours["same_parents_and_bits"] or ours["original_program_s"] != median["original"]:
                raise SystemExit(f"the strips without a floor of {body['catalogue']} belong to other runs")
            over.append(median["original"] / ours["median_s"]["strips"])
            slower.append(ours["strips_over_index"])
            values[f"{key}.strips"], values[f"{key}.over_strips"] = seconds(ours["median_s"]["strips"]), ratio(over[-1])
            values[f"{key}.strips_over_index"] = ratio(slower[-1])
        disturbed += sum(run["original_disturbed"] for run in body["runs"])
    values.update({"original.over_strips.smallest": ratio(min(over)), "original.over_strips.largest": ratio(max(over)), "original.tree.smallest": seconds(min(beside)),
                   "original.strips_over_index.smallest": ratio(min(slower)), "original.strips_over_index.largest": ratio(max(slower)),
                   "original.tree.largest": seconds(max(beside)), "load.original.above": WORDS[disturbed],"original.compared": whole(compared), "original.compared.millions": significant(compared / 1e6, 2), "original.different": whole(different),
                   "original.different.word": WORDS[different], "original.different.repeated": whole(repeated_rows), "original.ratio.smallest": ratio(min(ratios)),
                   "original.ratio.largest": ratio(max(ratios))})
    whole_run = read(folder / "unchanged-scsn-hs2016.json")
    slower = []
    for events, here in whole_run["median_s"].items():
        there = whole_run["published_by_the_author_s"][events]
        values[f"unchanged.{events}.here"], values[f"unchanged.{events}.published"] = seconds(here), seconds(there)
        slower.append(here / there)
    values["unchanged.slower.least"], values["unchanged.slower.most"] = significant(min(slower), 3), significant(max(slower), 3)
    of_author = apart["author_s_events"]
    for label, part in (("ellipsoid", "program_on_the_ellipsoid_and_on_the_sphere"), ("depths", "this_package_with_and_without_depths")):
        values[f"{label}.compared"], values[f"{label}.different"] = whole(of_author[part]["compared"]), whole(of_author[part]["different"])
        values[f"{label}.share"] = percent(of_author[part]["different"], of_author[part]["compared"])


def coverage(values, folder):
    """Added catalogue diagnostics. Magnitude cutoffs are descriptive, before collapsing epicentres."""
    body = read(folder / "catalogue_coverage.json")
    if not body:
        return
    gc, nz, periods = body["gc2025"], body["geonet"], body["periods"]
    if gc["other_codes_at_lowest_threshold"] or sum(gc["codes"][k] for k in ("e", "ex", "ts")) != gc["other_codes_n"]:
        raise ValueError("Revisit the GC2025 text on codes below the lowest fitted threshold")
    raw = nz["raw_types"]
    recent = nz["since_2012"]
    outside = raw["outside of network interest"]
    counts = {"gc.total": gc["other_codes_n"], "blank.n": raw["blank"]["n"], "blank.year": raw["blank"]["first_year"],
              "outside.n": outside["n"], "outside.year": outside["first_year"], "other.n": raw["other"]["n"],
              "blank.auto": recent["2.5"]["automatic_blank"], "blank.low.n": recent["2.5"]["blank"],
              "extra.ne": nz["added"]["north_east"]}
    for code in ("e", "ex", "ts"):
        counts["gc." + code] = gc["codes"][code]
    for group, sample in (("main", nz["main"]), ("extra", nz["added"])):
        for cutoff in ("m5", "m6"):
            counts[group + "." + cutoff] = sample[cutoff]
    for key, number in counts.items():
        values["coverage." + key] = whole(number)
    values["coverage.gc.max"] = f"{gc['other_codes_max_m']:.2f}"
    for key, floor in (("low", "2.5"), ("main", "3.0")):
        values["coverage.blank." + key] = f"{recent[floor]['blank_percent']:.1f}"
    california = {periods[c]["1986"]["all"]["mc"] for c in ("scsn-hs2011", "scsn-gc2025")}
    global_periods = [periods["comcat-global"][str(t)] for t in (1980, 1985, 1990)]
    world = {row["all"]["mc"] for row in global_periods}
    south = [row["south"]["mc"] for row in global_periods]
    geo = periods["geonet-nz"]
    first = geo["1987"]["north_east"]
    if first["n"] >= 200 or "mc" in first:
        raise ValueError("Recheck eligibility of the first GeoNet period")
    values["coverage.ne.initial"] = whole(first["n"])
    ne = [geo[str(t)]["north_east"]["mc"] for t in range(1992, 2023, 5)]
    if len(california) != 1 or len(world) != 1 or min(ne) <= 3 or geo["2022"]["last_year"] != 2025:
        raise ValueError("Recheck the period and regional comparisons")
    mc = {"ca": california.pop(), "world": world.pop(), "south.low": min(south), "south.high": max(south),
          "nz.first": geo["1992"]["all"]["mc"], "nz.second": geo["1997"]["all"]["mc"],
          "ne.low": min(ne), "ne.high": max(ne)}
    for key, estimate in mc.items():
        values["coverage." + key] = f"{estimate:.1f}"
    check = read(folder / "geonet_sensitivity.json")
    if check:
        for label, count in (("every event", nz["main"]["n"]), ("without the north-east", nz["main"]["n"] - nz["main"]["north_east"]),
                             ("with the two extra types", nz["combined"]["n"])):
            if check[label]["events"] != count:
                raise ValueError(f"GeoNet catalogue totals disagree for {label}")


def triggering(values, folder):
    """The results of the triggering model; its own list of catalogues says which ones belong to the evaluation."""
    import model_values
    sys.path.insert(0, str(folder / "experiments"))
    import common
    model_values.collect(values, folder / "results", common.EXTERNAL)
    coverage(values, folder / "results" / "added")
    model_values.calibration_values.domain(values, folder.parent / "exact_parent_search")


def reviewed(values, folder):
    """What the remarks of an outside review change in the audit (added)."""
    body = read(folder / "code_review.json")
    if not body:
        return
    runs = body["audits"].values()
    moved = max(abs(run["threshold"] - run["threshold_with_a_least_variance"]) for run in runs)
    links = sum(run["links_between_the_two_thresholds"] for run in runs)
    values["review.audits"], values["review.links"], values["review.links.word"] = whole(len(runs)), whole(links), WORDS[links]
    values["review.threshold.moved"] = f"{math.ceil(moved * 1e6) / 1e6:.6f}"
    values["review.same_counts"] = whole(int(all(all(run["same_counts"].values()) for run in runs) and all(body["audit_files_with_every_rule"].values())))
    values["review.coordinates"] = whole(sum(place["at_a_pole"] + place["longitude_beyond_180"] for place in body["coordinates"].values()))


def proof_checked(values, folder):
    """The filter of the scan against its proof (added)."""
    body = read(folder / "proof_review.json")
    if not body:
        return
    if not body["all_hold"]:
        raise SystemExit("an example of the review of the proof fails in the programs")
    largest = body["filter"]["largest_excess"]
    values["proof.filter.largest"], values["proof.filter.pairs"] = str(math.ceil(largest["units"])), whole(largest["pairs"])


def frozen(values, folders):
    """Date and time of the seal of each protocol."""
    for label, folder in folders.items():
        seal = read(folder / "FREEZE.json")
        if seal:
            moment = datetime.datetime.fromisoformat((seal.get("frozen_utc") or seal["seals"][-1]["utc"]).rstrip("Z"))
            values[f"frozen.{label}.date"], values[f"frozen.{label}.time"] = f"{moment.day} {moment:%B %Y}", f"{moment:%H:%M}"


def demonstration(values, file):
    """The example of the tool "Parents and families" of the web observatory: the reference file of its test, computed with the Python program."""
    for case in (read(file) or {"cases": []})["cases"]:
        if [case[k] for k in ("min_magnitude", "threshold", "d", "w", "r_min", "km", "days")] == [None, None, 1.6, 1.0, 10.0, 100.0, 365.0]:
            key, changes, families = f"demo.{case['catalogue']}", case["changes"], case["complete"]["families"]
            values[f"{key}.events"], values[f"{key}.families"] = whole(case["events"]), whole(families)
            values[f"{key}.with_parent"] = whole(case["events"] - 1)                          # the first event has no earlier one (the tool of the observatory counts the same)
            for label, part, total in (("parents", changes["parents"], case["events"]), ("types", changes["types"], case["events"]),
                                       ("links_lost", changes["strong_links_lost"], case["complete"]["strong_links"]), ("families_broken", changes["families_broken"], families)):
                values[f"{key}.{label}"], values[f"{key}.{label}.share"] = whole(part), percent(part, total)


def parallel_times(values, directory):
    """Additional experiment. Ratios use two contemporaneous medians."""
    report = read(directory / "strips12" / "summary.json")
    assert report["runs"] == 60 and len(report["cells"]) == 10
    for weight in (0, 1):
        rows = []
        for cat in ("scsn-hs2011", "scsn-gc2025", "scedc-qtm", "comcat-global", "geonet-nz"):
            cell = f"{cat}.w{weight}"
            row = report["cells"][cell]
            rows.append(row)
            fast, slow = ("tree", "strips") if weight else ("strips", "tree")
            assert row[fast + "_range_s"][1] < row[slow + "_range_s"][0]
            for design in ("tree", "strips"):
                values[f"extra12.{cell}.{design}"] = f"{row[design + '_s']:.4f}"
        assert all((row["strips_s"] < row["tree_s"]) == (weight == 0) for row in rows)
        for tag, func in (("low", min), ("high", max)):
            prefix = f"extra12.w{weight}." + tag
            values[prefix] = f"{func(r['strips_s'] / r['tree_s'] for r in rows):.2f}"
            values[prefix + ".build"] = f"{100 * func(r['tree_build_s'] / r['tree_s'] for r in rows):.1f}"
    load = report["load"]
    values["extra12.load"] = str(len(load["disturbed"]))
    values["extra12.brief"] = str(len(load["subsecond_above_5_percent"]))
    values["extra12.before"] = f"{load['load_before_percent']['max']:.1f}"
    values["extra12.during"] = f"{load['others_percent']['max']:.1f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=pathlib.Path, required=True)
    parser.add_argument("--registry", type=pathlib.Path, required=True)
    parser.add_argument("--model", type=pathlib.Path, help="folder of the triggering model; without it only the exact search is collected")
    parser.add_argument("--demonstration", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[3] / "tests" / "expected_parents.json")
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--draft", action="store_true", help="go on without the results of the exact search")
    options = parser.parse_args()
    values = Values()
    catalogues(values, read(options.registry))
    summary = [read(options.results / "summary" / file) for file in ("cells.json", "derived.json")]
    if all(summary):
        setting(values, *summary)
        timed(values, *summary)
        audited(values, options.results / "audit")
        judged(values, options.results / "audit", read(options.results / "decisions" / "decisions.json"))
        repeated(values, options.results / "repeated")
        scripts(values, options.results / "javascript")
        counts(values, options.results / "counts")
        cohorts(values, options.results / "published")
        program(values, options.results / "program")
        card(values, options.results / "card", summary[0])
        growth(values)
        loaded(values, options.results)
        original(values, options.results / "added", summary[0])
        reviewed(values, options.results / "added")
        parallel_times(values, options.results / "added")
        proof_checked(values, options.results / "added")
    elif options.draft:
        print("no results of the exact search yet")
    else:
        raise SystemExit("no results of the exact search")
    if options.model:
        triggering(values, options.model)
    demonstration(values, options.demonstration)
    frozen(values, {"exact": options.results.parent, "model": options.model} if options.model else {"exact": options.results.parent})
    options.out.write_text(json.dumps({key: commas(value) for key, value in sorted(values.items())}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(values), "values")


if __name__ == "__main__":
    main()
