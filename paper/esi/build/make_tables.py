"""Write online_resource_4.md: its text (online_resource_4_text.md) and the complete tables of the audit, from the result files of audit.py.

    python make_tables.py --audit <folder of results> --decisions <decisions.json> --text ../online_resource_4_text.md --out ../online_resource_4.md

Every number of the tables of the audit is a share, in per cent, of the total named in the heading of its column; the totals stand below each table. The table
with the answers to the questions of the protocol takes the place of the line <!-- answers --> of the text.
"""
import argparse
import json
import pathlib

from collect_values import MISSING, percent, ratio, whole
from model_values import commas

ORDER = ("scsn-hs2011", "scsn-gc2025", "scedc-qtm", "comcat-global", "geonet-nz")
NAMES = {"scsn-hs2011": "HS2011, southern California", "scsn-gc2025": "GC2025, southern California", "scedc-qtm": "QTM, southern California",
         "comcat-global": "ComCat, the world", "geonet-nz": "GeoNet, New Zealand"}
COLUMNS = (("Links", "strong_links_changed", "strong_links"), ("Lost", "strong_links_lost", "strong_links"), ("Gained", "strong_links_gained", "strong_links"),
           ("Types", "types_changed", "events"), ("Mainshock", "mainshock_changed", "clustered_events"), ("Families", "families_broken", "families"),
           ("Leaf depth", "leaf_depth_changed", "large_families"))
SHORT = ("20 years", "scedc-qtm")                                        # this rule changes nothing in a catalogue of ten years, and its verdict says nothing (protocol, section 6)
HEAD = """
# Rules that leave out neighbours and conventions

@tbl:run1-restrictions to @tbl:run24-conventions use all events with a magnitude or those at or above 2 in HS2011 and GC2025, 0.2 in QTM, 4.6 in ComCat and 2.4 in GeoNet. @tbl:run25-restrictions to @tbl:run28-restrictions test the horizon rule at $M$ ≥ 3.5 in the four regional catalogues. @tbl:mainshocks gives mainshock counts by magnitude with and without the horizon rule. All runs use $w$ = 1. Shares are percentages. **Parents**: events whose parent changes, among those that have one. **Links**: strong links of the exact result whose parent changes; **Lost** and **Gained**: links that stop being strong and links that become strong, all three as shares of the strong links of the exact result; a link can also be lost with the same parent, if its proximity or the threshold changes. **Types**: events that change between single, foreshock, mainshock and aftershock, among all events. **Mainshock** gives the percentage of events clustered in the reference whose assigned mainshock changes. **Families**: families whose events no longer form exactly one family. **Leaf depth** gives the percentage of reference families of ten or more events whose mean leaf depth changes by more than 0.5. We compare each family with the group containing its first event in the other result. Depth counts strong links from the first event of a group to a leaf, an event with no children in that group. The last column is the logarithm of the threshold $\\eta_0$ between strong and weak links, in years and $\\mathrm{km}^{d}$, that was used for the row.

We fit a mixture of two normals to finite values of $\\log_{10} \\eta$. The threshold is the crossing of their unweighted densities between the two means. A dash marks an undefined threshold. In Q4 both searches use a 10 m floor and the threshold fitted to the unrestricted search without a floor. In Q5 the reference is *oldest* (zero proximity allowed, first minimizer). Each convention has its own fitted threshold unless stated otherwise.
"""


def span(values):
    low, high = ratio(min(values)), ratio(max(values))
    return low if low == high else f"{low} to {high}"


def listed(items):
    items = list(items)
    return "none" if not items else items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def answers(decisions):
    """The questions of the protocol that have a rule, and what the results say, whatever it is."""
    short, met = {name: text.split(",")[0] for name, text in NAMES.items()}, lambda holds: "Met." if holds else "Not met."                 # noqa: E731
    q1, q2, q3, q5 = decisions["Q1_exact"], decisions["Q2_cost"], decisions["Q3_frontier"], decisions["Q5_convention_needed"]
    fastest, strips, scan = q2["no_design_is_faster_than_the_main_one"], q2["faster_than_the_strip_search"], q2["an_order_of_magnitude_faster_than_the_scan"]
    mean, by_strips = fastest["geometric_mean_s"], strips["time_ratio"]
    others = sorted((value / mean["tree-frontier"], name) for name, value in mean.items() if name != "tree-frontier")
    slopes = {name: body["slope"] for name, body in q2["close_to_linear"].items()}
    series = {**short, "etas": "synthetic"}
    rows = [
        ("Q1. Are the parents exact? No run with another parent or another bit of $\\eta$, and no planned run missing",
         f"{whole(q1['cells'])} entries of the plans measured, {len(q1['with_differences'])} with a difference, {len(q1['missing'])} missing; one more, the definition written with array operations, uses another formula for the "
         f"distance and is not counted. {met(q1['met'])}"),
        ("Q2. Single-threaded CPU indexes at $w$ = 1. No index more than 1.1 times as fast as the frontier tree (geometric mean across five catalogues)",
         f"The closest competitor, {others[0][1].replace('-', ' ')}, takes {ratio(others[0][0])} times as long. {met(fastest['met'])}"),
        ("Q2. Is it faster than our version of the strips of Kasahara (2016)? At least 2 times in at least four catalogues",
         f"{span(by_strips.values())} times; at least 2 in {sum(value >= 2 for value in by_strips.values())} of 5. {met(strips['met'])}"),
        ("Q2. Is it an order of magnitude faster than the exhaustive scan on the processor? At least 10 times in the five catalogues, with 1 and with 12 threads",
         f"{span([r['1 thread'] for r in scan['time_ratio'].values()])} times with 1 thread, {span([r['12 threads'] for r in scan['time_ratio'].values()])} with 12. {met(scan['met'])}"),
        ("Q2. Does the time grow almost linearly? Slope of the logarithms of at most 1.2 from 100,000 events on, for each series",
         "; ".join(f"{series[key]}: {slopes[f'{key} tree-1']:.2f} with 1 thread and {slopes[f'{key} tree-12']:.2f} with 12" for key in ("scedc-qtm", "geonet-nz", "etas"))
         + f". At most 1.2 in {sum(value <= 1.2 for value in slopes.values())} of {len(slopes)}. {met(max(slopes.values()) <= 1.2)}"),
        ("Q3. Does the frontier make the tree faster? At least 1.5 times faster than with maxima in at least four catalogues, with the same and with its own leaf",
         f"{span([r['same leaf'] for r in q3['time_ratio'].values()])} times with the same leaf, {span([r['own leaf'] for r in q3['time_ratio'].values()])} with its own. {met(q3['met'])}"),
        ("Q4. Which rules are harmless? In every run, fewer than 1 % of strong links and families change. Fewer than 1 % of events change type and fewer than 1 % of events clustered in the reference change assigned mainshock",
         "; ".join(f"{rule}: {listed(short[name] for name in ORDER if decisions['Q4_harmless'][name][rule]['harmless'] and (rule, name) != SHORT)}" for rule in decisions["Q4_harmless"][ORDER[0]])
         + ". QTM lasts ten years, so that the limit of 20 years cannot act there."),
        ("Q5. Does the definition need a stated convention? One convention that changes 1 % of the types or of the leaf depths in two of the three regions",
         "; ".join(f"{rule}: {listed(where)}" for rule, where in q5["regions"].items()) + f". {met(q5['met'])}"),
    ]
    return "\n".join(["Table: Questions of the protocol (Online Resource 2) that have a rule, and their answers {#tbl:answers widths=86,84}", "| Question and rule | Answer |", "|---|---|",
                      *(f"| {question} | {answer} |" for question, answer in rows)])


def label(audit):
    cut = "all events" if audit["min_magnitude"] is None else f"$M$ ≥ {audit['min_magnitude']:g}"
    return f"{NAMES[audit['catalogue']]}, {cut}, $d$ = {audit['metric']['d']:g}"


def row(rule, result, body, threshold):
    shares = [percent(body[part], max(1, {**body['exact'], **body}[of])) if body else MISSING for _, part, of in COLUMNS]
    crossing = MISSING if threshold is None else f"−{abs(threshold):.2f}" if threshold < 0 else f"{threshold:.2f}"
    return f"| {rule} | {percent(result['changed_parents'], result['linked_events'])} | " + " | ".join(shares) + f" | {crossing} |"


def table(number, audit, group):
    section = audit["groups"][group]
    kind = "candidate rules" if group == "restrictions" else "conventions"
    head = f"| {'Rule' if group == 'restrictions' else 'Convention'} | Parents | " + " | ".join(name for name, *_ in COLUMNS) + " | $\\log_{10} \\eta_0$ |"
    lines = [f"Table: {label(audit)}: {kind} {{#tbl:run{number}-{group} widths=46,17,13,12,16,13,20,17,13,16}}", head, "|---|" + "---:|" * (len(COLUMNS) + 2)]
    for rule, result in section["rules"].items():
        if rule == "oldest":
            continue
        at = result["at_thresholds"]
        body, threshold = (at.get("mixture"), audit["mixture"]["crossing"]) if group == "restrictions" else (at.get("refitted"), result["own_mixture"]["crossing"])
        lines.append(row(rule, result, body, threshold))
    exact = section["exact"].get("mixture")
    if exact:
        lines.append(f"Note: Exact result: {whole(exact['events'])} events, {whole(exact['strong_links'])} strong links, {whole(exact['singles'])} singles, "
                     f"{whole(exact['families'])} families, {whole(exact['foreshocks'])} foreshocks, {whole(exact['aftershocks'])} aftershocks; "
                     f"{whole(section['zero_eta'])} proximities equal to zero."
                     + (f" If the last and not the first of several largest events were the mainshock, {whole(section['equal_mainshocks']['mixture']['types_changed'])} "
                        "events would have another type." if group == "conventions" else ""))
    return "\n".join(lines) + "\n"


def mainshocks(audits):
    """What the authors of the horizon take from the parents: the mainshocks, singles included, by class of magnitude."""
    lines = ["Table: Mainshocks by class of magnitude, singles included, with the exact parents and with the rule of the horizon. In brackets, the "
             "events that are mainshocks in only one of the two results {#tbl:mainshocks widths=66,42,36,26}",
             "| Run | 4 ≤ $M$ < 5 | 5 ≤ $M$ < 6 | $M$ ≥ 6 |", "|---|---:|---:|---:|"]
    for audit in audits:
        body = audit["groups"]["restrictions"]["rules"]["horizon"]["at_thresholds"].get("mixture")
        if body and (audit["min_magnitude"] == 3.5 or (audit["catalogue"] == "comcat-global" and audit["min_magnitude"] is None)):
            cells = (f"{whole(exact)}, {whole(rule)} ({whole(changed)})" for exact, rule, changed in body["mainshocks_by_magnitude"])
            lines.append(f"| {label(audit)} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--audit", type=pathlib.Path, required=True)
    parser.add_argument("--decisions", type=pathlib.Path, required=True)
    parser.add_argument("--text", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    audits = [json.loads(path.read_text(encoding="utf-8")) for path in options.audit.glob("audit-*.json")]
    audits = [a for a in audits if a["catalogue"] in NAMES]
    audits.sort(key=lambda a: (len(a["groups"]) == 1, a["metric"]["d"] != 1.6, ORDER.index(a["catalogue"]), a["min_magnitude"] is not None))
    tables = [(audit, group) for audit in audits for group in audit["groups"]]
    text, mark = options.text.read_text(encoding="utf-8"), "<!-- answers -->"
    if text.count(mark) != 1:
        raise SystemExit("the text needs one line for the table of answers")
    text = text.replace(mark, answers(json.loads(options.decisions.read_text(encoding="utf-8"))))
    unnamed = {rule for audit, group in tables for rule in audit["groups"][group]["rules"] if f"\n| {rule} |" not in text}
    if unnamed:
        raise SystemExit(f"rules without a source in the text: {sorted(unnamed)}")
    options.out.write_text(commas("\n".join([text, HEAD, *(table(k + 1, *one) for k, one in enumerate(tables)), mainshocks(audits)])), encoding="utf-8", newline="\n")
    print(len(tables) + 1, "tables")


if __name__ == "__main__":
    main()
