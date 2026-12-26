"""Figures of the article, drawn only from the files written by ``summarise.py`` and ``audit.py``. Nothing is typed by hand.

    python figures.py --summary <folder> --audit <folder> --out <folder>

Sizes, fonts and formats follow the artwork rules of the journal: 174 or 84 mm wide, Arial of at least 8 points, no title inside,
parts named a, b, c, vector files (PDF and EPS) and a 600 dpi PNG for the word processor.
"""
import argparse
import json
import pathlib

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                                       # noqa: E402
from matplotlib.ticker import FuncFormatter, NullLocator                              # noqa: E402

from baselines.rules import RESTRICTIONS                                              # noqa: E402
from decide import shares                                                             # noqa: E402
from exact_parent import tree as kd                                                   # noqa: E402

MM = 1 / 25.4
INK, SOFT, GRID, WHITE = "#191919", "#555555", "#e4e4e4", "#ffffff"
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"        # fixed order
GRAY = "#7a7a7a"
STEPS = ("#ffffff", "#cce3fd", "#84b9f3", "#1f74d1", "#0f4a96")                      # 0, below 0.1, below 1, below 10, 10 or more %
NAMES = {"scsn-hs2011": "HS2011", "scsn-gc2025": "GC2025", "scedc-qtm": "QTM", "comcat-global": "ComCat", "geonet-nz": "GeoNet"}      # order of the tables


def style():
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 8, "axes.labelsize": 8,
        "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold",
        "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.linewidth": 0.6, "axes.edgecolor": SOFT,
        "axes.labelcolor": INK, "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT, "xtick.labelcolor": INK, "ytick.labelcolor": INK,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5,
        "axes.axisbelow": True, "lines.linewidth": 1.4, "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
        "legend.frameon": False, "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.facecolor": WHITE})


def part(axis, letter, x=-0.02, y=1.04):
    axis.text(x, y, letter, transform=axis.transAxes, fontweight="bold", fontsize=9, ha="right", va="bottom")


def save(figure, folder, name):
    folder.mkdir(parents=True, exist_ok=True)
    for suffix in ("pdf", "eps", "png"):
        figure.savefig(folder / f"{name}.{suffix}", dpi=600)
    plt.close(figure)


# ------------------------------------------------------------------ 1. what a node stores
def frontier(folder):
    """Events of one node (synthetic) and what is kept with one, four and all entries, computed with the code of the package."""
    rng = np.random.default_rng(20)
    n = 60
    t, m = np.sort(rng.uniform(0, 1, n)), 2 + rng.exponential(0.55, n)
    f, query = 10.0 ** -m, 1.04
    truth = ((query - t) * f).min()
    figure, axes = plt.subplots(1, 3, figsize=(174 * MM, 58 * MM), sharey=True, sharex=True)
    for axis, cap, letter, words in zip(axes, (1, 64, 4), "abc", ("latest time and largest magnitude", "complete frontier", "frontier with four pairs")):
        state = kd.State(np.empty((1, cap)), np.empty((1, cap)), np.zeros(1, np.int64), np.zeros(1, np.int64))
        for a, b in zip(t, f):
            kd.insert.py_func(state, 0, a, b)
        T, M = state.time[0, :state.size[0]], -np.log10(state.weight[0, :state.size[0]])
        bound = ((query - T) * 10.0 ** -M).min()
        steps_x, steps_y = [-0.05], [M[0]]
        for k in range(len(T)):
            steps_x += [T[k], T[k]]
            steps_y += [M[k], M[k + 1] if k + 1 < len(T) else 1.8]
        axis.fill_between(steps_x, 1.8, steps_y, color="#e3effc", linewidth=0, zorder=1)
        axis.plot(steps_x, steps_y, color=BLUE, zorder=2)
        axis.plot(t, m, "o", color=GRAY, markersize=3, markeredgewidth=0, zorder=3)
        axis.plot(T, M, "s", color=BLUE, markersize=5, markeredgecolor=WHITE, markeredgewidth=0.8, zorder=4)
        axis.axvline(query, color=SOFT, linewidth=1, linestyle=(0, (5, 3)), zorder=2)
        axis.text(0.03, 0.97, f"{words}\nbound = {bound / truth:.2f} of the minimum", transform=axis.transAxes, va="top")
        axis.set(xlim=(-0.05, 1.12), ylim=(1.8, m.max() + 1.3), xlabel="Time")
        axis.set_xticks([0, 1], ["oldest", "latest"])
        axis.grid(False)
        part(axis, letter)
    axes[0].set_ylabel("Magnitude")
    axes[2].text(query + 0.015, 2.0, "query", rotation=90, va="bottom", color=INK)
    figure.subplots_adjust(left=0.065, right=0.995, bottom=0.17, top=0.9, wspace=0.08)
    save(figure, folder, "Fig1")


# ------------------------------------------------------------------ 2. growth
def growth(derived, folder):
    lines = {"tree-1": ("tree with frontier", BLUE, "-", "o"), "strips-1": ("strips, as published", ORANGE, "-", "s"), "forest-1": ("forest", AQUA, "-", "^"),
             "scan-1": ("exhaustive scan", GRAY, "-", "D"), "tree-12": ("tree with frontier, 12 threads", BLUE, (0, (2, 1.5)), "o"),
             "scan-12": ("exhaustive scan, 12 threads", GRAY, (0, (2, 1.5)), "D")}
    figure, axes = plt.subplots(1, 3, figsize=(174 * MM, 72 * MM), sharey=True)
    for axis, key, words, letter in zip(axes, ("scedc-qtm", "geonet-nz", "etas"), ("QTM, thinned", "GeoNet, thinned", "synthetic"), "abc"):
        for name, (label, color, dash, marker) in lines.items():
            points = derived["series"].get(f"{key} {name}")
            if points:
                x, y = zip(*points)
                axis.plot(x, y, color=color, linestyle=dash, marker=marker, markersize=4, markeredgecolor=WHITE, markeredgewidth=0.5, label=label)
        axis.set(xscale="log", yscale="log", xlabel="Number of events")
        axis.text(0.03, 0.97, words, transform=axis.transAxes, va="top")
        axis.xaxis.set_minor_locator(NullLocator())
        axis.yaxis.set_minor_locator(NullLocator())
        part(axis, letter)
    axes[0].set_ylabel("Total time (s)")
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="lower center", ncols=3, handlelength=2.6, columnspacing=2.0)
    figure.subplots_adjust(left=0.075, right=0.985, bottom=0.31, top=0.92, wspace=0.08)
    save(figure, folder, "Fig2")


# ------------------------------------------------------------------ 3. capacity of the frontier
def capacity(cells, folder):
    figure, axes = plt.subplots(1, 2, figsize=(174 * MM, 66 * MM), sharex=True)
    marks = zip(NAMES, (BLUE, ORANGE, AQUA, YELLOW, MAGENTA), "osD^v")
    table = {row["id"]: row for row in cells if row["plan"] == "ablation"}
    for name, color, marker in marks:
        rows = [(int(k.rsplit(".cap", 1)[1]), row) for k, row in table.items() if k.startswith(name + ".cap")]
        rows.sort(key=lambda pair: pair[0])
        if not rows:
            continue
        x = [cap for cap, _ in rows]
        for axis, field in zip(axes, ("total_s", "pairs")):
            axis.plot(x, [row[field] / rows[0][1][field] for _, row in rows], color=color, marker=marker, markersize=4.5, markeredgecolor=WHITE,
                      markeredgewidth=0.5, label=NAMES[name])
    for axis, words, letter in zip(axes, ("Total time, relative to one pair", "Events examined, relative to one pair"), "ab"):
        axis.set(xscale="log", xlabel="Pairs kept per group", ylabel=words, ylim=(0, 1.08))
        axis.set_xticks([1, 2, 3, 4, 6, 8, 16, 64])
        axis.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
        axis.xaxis.set_minor_locator(NullLocator())
        part(axis, letter)
    figure.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncols=5, handlelength=2.2)
    figure.subplots_adjust(left=0.075, right=0.985, bottom=0.26, top=0.92, wspace=0.22)
    save(figure, folder, "Fig3")


# ------------------------------------------------------------------ 4. rules and conventions
SHOWN = {"restrictions": (("strong_links_changed", "Strong links with\nanother parent (%)", "mixture"), ("types_changed", "Events of another\ntype (%)", "mixture"),
                          ("mainshock_changed", "Clustered events with\nanother mainshock (%)", "mixture")),
         "conventions": (("strong_links_changed", "Strong links with\nanother parent (%)", "refitted"), ("types_changed", "Events of another\ntype (%)", "refitted"),
                         ("leaf_depth_changed", "Large families with\nanother leaf depth (%)", "refitted"))}


def audit(folder_in, folder):
    """Shares of the complete catalogues with d = 1.6 and w = 1, one row of three panels for each group of rules."""
    share = shares(folder_in)
    names = [name for name in NAMES if "d1.6-w1" in share.get(name, {})]
    rules = {group: [r for r in share[names[0]]["d1.6-w1"][group] if r != "oldest"] for group in SHOWN}
    gaps = {"restrictions": [r for r, options in RESTRICTIONS.items() if options.get("definition")][0], "conventions": None}
    rows = {group: len(rules[group]) + (0.35 if gaps[group] else 0) for group in SHOWN}
    figure, axes = plt.subplots(2, 3, figsize=(174 * MM, 142 * MM), sharey="row", height_ratios=[rows[g] for g in SHOWN])
    for line, group, letters in zip(axes, SHOWN, ("abc", "def")):
        start = rules[group].index(gaps[group]) if gaps[group] else len(rules[group])
        place = [r + (0.35 if r >= start else 0) for r in range(len(rules[group]))]
        for axis, (field, words, threshold), letter in zip(line, SHOWN[group], letters):
            for y, rule in zip(place, rules[group]):
                for c, name in enumerate(names):
                    value = share[name]["d1.6-w1"][group][rule].get(threshold, {}).get(f"{field}_percent")
                    if value is None:
                        axis.text(c, y, "\u2013", ha="center", va="center")
                        continue
                    step = 0 if value == 0 else 1 if value < 0.1 else 2 if value < 1 else 3 if value < 10 else 4
                    axis.add_patch(plt.Rectangle((c - 0.47, y - 0.44), 0.94, 0.88, facecolor=STEPS[step], edgecolor=GRID if step == 0 else "none",
                                                 linewidth=0.5))
                    text = "0" if value == 0 else "<0.01" if value < 0.01 else f"{value:.2f}" if value < 1 else f"{value:.1f}"
                    axis.text(c, y, text, ha="center", va="center", color=WHITE if step >= 3 else INK)
            axis.set(xlim=(-0.55, len(names) - 0.45), ylim=(place[-1] + 0.55, -0.55))
            axis.set_xticks(range(len(names)), [NAMES[name] for name in names], rotation=90)
            axis.set_yticks(place, [rule.replace("1e-5", "$10^{-5}$") for rule in rules[group]])
            axis.tick_params(length=0, top=False, bottom=False, labeltop=True, labelbottom=False)
            axis.grid(False)
            for side in axis.spines.values():
                side.set_visible(False)
            axis.set_xlabel(words)
            part(axis, letter, x=-0.02, y=1.0 + 1.6 / rows[group])
    figure.subplots_adjust(left=0.225, right=0.995, bottom=0.07, top=0.905, wspace=0.05, hspace=0.42)
    save(figure, folder, "Fig4")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary", type=pathlib.Path, required=True)
    parser.add_argument("--audit", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    style()
    frontier(options.out)
    growth(json.loads((options.summary / "derived.json").read_text(encoding="utf-8")), options.out)
    capacity(json.loads((options.summary / "cells.json").read_text(encoding="utf-8")), options.out)
    audit(options.audit, options.out)


if __name__ == "__main__":
    main()
