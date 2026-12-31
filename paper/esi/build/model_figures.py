"""Figures of the limits, drawn only from the result files: python model_figures.py <experiments of triggering_limits> <results> <out> [--development]

Sizes, fonts and formats follow the artwork rules of the journal: 174 mm wide, Arial of at least 8 points, no title inside, parts named a, b, c,
vector files (PDF and EPS) and a 600 dpi PNG for the word processor.
"""
import json
import pathlib
import sys

import block_scores
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                               # noqa: E402
from matplotlib.lines import Line2D                                           # noqa: E402
from matplotlib.ticker import FuncFormatter, MaxNLocator, NullLocator         # noqa: E402

MM = 1 / 25.4
INK, SOFT, GRID, WHITE, GRAY = "#191919", "#555555", "#e4e4e4", "#ffffff", "#7a7a7a"
COLORS, MARKS = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"), "osD^v"            # fixed order, one for each catalogue
NAMES = {"scsn-hs2011": "HS2011", "scsn-gc2025": "GC2025", "scedc-qtm": "QTM", "comcat-global": "ComCat", "geonet-nz": "GeoNet",
         "usgs-m35": "USGS", "ssn-m45": "SSN 4.5", "ssn-m35": "SSN 4.0", "nrcan-full": "NRCan"}
DAYS = "300 days, matched"


def style():
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 8, "axes.labelsize": 8,
        "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "axes.linewidth": 0.6, "axes.edgecolor": SOFT,
        "axes.labelcolor": INK, "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT, "xtick.labelcolor": INK, "ytick.labelcolor": INK,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5,
        "axes.axisbelow": True, "lines.linewidth": 1.4, "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
        "legend.frameon": False, "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.facecolor": WHITE})


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(figure, folder, name):
    folder.mkdir(parents=True, exist_ok=True)
    for suffix in ("pdf", "eps", "png"):
        figure.savefig(folder / f"{name}.{suffix}", dpi=600)
    plt.close(figure)


def letters(axes):
    for axis, letter in zip(axes, "abcd"):
        axis.text(-0.02, 1.04, letter, transform=axis.transAxes, fontweight="bold", fontsize=9, ha="right", va="bottom")


def dots(sets):
    return [(name, dict(color=color, marker=mark, markersize=4.5, markeredgecolor=WHITE, markeredgewidth=0.5)) for name, color, mark in zip(sets, COLORS, MARKS)]


def signed(value, _=None):
    return f"{value:g}".replace("-", "\u2212")


def procedure(out):
    """The six steps of the procedure: what each one does, which part of the time of a catalogue it uses and what it gives. A drawing, without results."""
    steps = (("Choose the smoothing of the\nbackground, without a limit", (50, 70), "the background that predicts best"),
             ("Fit the model with all the pairs\nand the whole integral", (100, 100), "the reference: background share\nand most probable origins"),
             ("Fit it with the limit, and end the\nintegral where the pairs end", (100, 100), "the same quantities with the limit"),
             ("Compare the two fits, also with\nthe other smoothings", "the fits of steps 2 and 3", "change in share and fraction\nkeeping the same origin"),
             ("Compare the complete law with\nthe law that ends, on later events", (70, 100), "gain, dispersion and cost of the\ncount, for valid fits"),
             ("Repeat steps 1 to 5 on catalogues\ndrawn from the fits of 2 and 3", "synthetic catalogues, whose\nparents and law are known", "error in share, and how often each\nlaw falls below the band"))
    row, foot, fitted, tested = 11.0, 15.0, {"facecolor": "#46566a", "linewidth": 0}, {"facecolor": "#dfe5ec", "edgecolor": "#46566a", "linewidth": 0.6, "hatch": "////"}
    height = foot + row * len(steps) + 1
    figure = plt.figure(figsize=(174 * MM, height * MM))
    axis = figure.add_axes([0, 0, 1, 1])
    axis.set(xlim=(0, 174), ylim=(0, height))                                   # millimetres
    axis.axis("off")
    left, wide, thick = 62.0, 52.0, 4.2
    at = lambda percent: left + wide * percent / 100                            # noqa: E731
    for number, (words, use, result) in enumerate(steps):
        y = height - 1 - row * (number + 0.5)
        axis.text(3, y, f"{number + 1}", fontweight="bold", fontsize=9, ha="center", va="center")
        axis.text(7, y, words, ha="left", va="center", linespacing=1.15)
        axis.text(left + wide + 6, y, result, ha="left", va="center", linespacing=1.15)
        if isinstance(use, str):
            axis.add_patch(plt.Rectangle((at(0) + 1, y - row / 2 + 1), wide - 2, row - 2, facecolor=WHITE, linewidth=0, zorder=1))
            axis.text(at(50), y, use, ha="center", va="center", color=SOFT, linespacing=1.15)
        else:
            fit, test = use
            axis.plot((at(0), at(100)), (y, y), color=SOFT, linewidth=0.6, zorder=1)                              # the whole time of the catalogue
            axis.add_patch(plt.Rectangle((at(0), y - thick / 2), at(fit) - at(0), thick, zorder=2, **fitted))
            if test > fit:
                axis.add_patch(plt.Rectangle((at(fit), y - thick / 2), at(test) - at(fit), thick, zorder=2, **tested))
        if number:
            axis.plot((1, 173), (y + row / 2, y + row / 2), color=GRID, linewidth=0.6, zorder=0.5)
    for percent in (0, 50, 70, 100):
        axis.plot((at(percent), at(percent)), (foot, height - 1), color=GRID, linewidth=0.6, zorder=0.4)
        axis.plot((at(percent), at(percent)), (foot, foot - 1.2), color=SOFT, linewidth=0.6)
        axis.text(at(percent), foot - 2, f"{percent}", ha="center", va="top")
    axis.plot((at(0), at(100)), (foot, foot), color=SOFT, linewidth=0.6)
    axis.text(at(50), foot - 6, "Part of the time of the catalogue (%)", ha="center", va="top")
    for x, look, words in ((40, fitted, "events to which a model is fitted"), (94, tested, "events that it predicts, not used in the fit")):
        axis.add_patch(plt.Rectangle((x, 1.4), 6, 2.6, **look))
        axis.text(x + 7.5, 2.6, words, ha="left", va="center")
    save(figure, out, "procedure")


def limits(folder, sets, common, out):
    """Change of the background share with limits in time and in distance, with the background of each catalogue, and against the prediction."""
    figure, axes = plt.subplots(1, 3, figsize=(174 * MM, 72 * MM))
    for name, look in dots(sets):
        main = common.main_of(sets[name])
        table = {path.stem: read(path) for path in (folder / "limits" / f"{name}-{main}").glob("*.json")}
        for axis, unit, values in ((axes[0], "days", (30, 100, 300, 1000, 3000)), (axes[1], "km", (25, 50, 100, 200, 400))):
            for kind, dash in (("matched", "-"), ("whole", (0, (2, 1.5)))):
                points = [(v, table[f"{v} {unit}, {kind}"]["change_percent"]) for v in values if f"{v} {unit}, {kind}" in table]
                if points and (kind == "matched" or unit == "days"):
                    axis.plot(*zip(*points), linestyle=dash, **look)
        for key, value in common.SMOOTHINGS.items():
            if value:
                row = read(folder / "smoothings" / f"{name}-{main}" / f"{key}.json")["limits"][DAYS]
                axes[2].plot(row["predicted_change_percent"], row["change_percent"], linestyle="none", **look)
    axes[0].set(xscale="log", xlabel="Time limit (days)", ylabel="Change of the background share (%)")
    axes[1].set(xscale="log", xlabel="Distance limit (km)", ylabel="Change of the background share (%)")
    drawn = [value for line in axes[2].lines for value in (*line.get_xdata(), *line.get_ydata())]
    steps = (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500)
    low, high = max(step for step in steps if step < min(drawn)), min(step for step in steps if step > max(drawn))
    x = np.geomspace(low, high, 200)
    axes[2].fill_between(x, x / 2, 1.5 * x, color=GRID, linewidth=0, zorder=0.5)              # rule R4a
    axes[2].plot((low, high), (low, high), color=GRAY, linewidth=0.8, zorder=1)
    axes[2].set(xscale="log", yscale="log", xlim=(low, high), ylim=(low, high), xlabel="Change predicted, 300 days (%)", ylabel="Change measured, 300 days (%)")
    for axis, ticks in ((axes[0], (30, 100, 300, 1000, 3000)), (axes[1], (25, 50, 100, 200, 400))):
        axis.axhline(0, color=SOFT, linewidth=0.8)
        axis.set_xticks(ticks, [f"{t}" for t in ticks])
        axis.xaxis.set_minor_locator(NullLocator())
        axis.yaxis.set_major_locator(MaxNLocator(6, steps=(1, 2, 5, 10)))
        axis.yaxis.set_major_formatter(FuncFormatter(signed))
    for axis in (axes[2].xaxis, axes[2].yaxis):
        axis.set_ticks([step for step in steps if low <= step <= high])
        axis.set_major_formatter(FuncFormatter(signed))
        axis.set_minor_locator(NullLocator())
    handles = [Line2D([], [], label=NAMES[name], **look) for name, look in dots(sets)]
    handles += [Line2D([], [], color=GRAY, label="matched"), Line2D([], [], color=GRAY, linestyle=(0, (2, 1.5)), label="whole integral")]
    figure.legend(handles=handles, loc="lower center", ncols=7, handlelength=2.0, columnspacing=1.3)
    letters(axes)
    figure.subplots_adjust(left=0.065, right=0.98, bottom=0.25, top=0.92, wspace=0.36)
    save(figure, out, "limits")


def backgrounds(folder, sets, common, run, out):
    """The change by 300 days with each Gaussian background, and the errors in synthetic catalogues with known parents. The even background stays out: it
    leaves so few events to the background that a relative change says little."""
    figure, axes = plt.subplots(1, 2, figsize=(174 * MM, 80 * MM), width_ratios=(1.25, 1))
    keys = [key for key, value in common.SMOOTHINGS.items() if value]
    for name, look in dots(sets):
        main = common.main_of(sets[name])
        change = [read(folder / "smoothings" / f"{name}-{main}" / f"{key}.json")["limits"][DAYS]["change_percent"] for key in keys]
        axes[0].plot(range(len(keys)), change, **look)
        best = keys.index(common.chosen(name, folder))
        axes[0].plot([best], [change[best]], marker="o", markersize=11, markerfacecolor="none", markeredgecolor=look["color"], markeredgewidth=1.0)
    axes[0].set_xticks(range(len(keys)), [f"{'3rd' if near == 3 else f'{near}th'}\n{least:g}" for near, least in map(common.SMOOTHINGS.get, keys)])
    axes[0].set(xlabel="Background: neighbour and least width (km) of the Gaussians", ylabel="Change by 300 days (%)", xlim=(-0.5, len(keys) - 0.5))
    axes[0].yaxis.set_major_formatter(FuncFormatter(signed))
    axes[0].set_ylim(bottom=0)
    groups = [f"{kind} background, law {law}" for law in ("without end", "that ends") for kind in ("fine", "smooth")]
    for g, world in enumerate(groups):
        for k, (name, look) in enumerate(dots(sets)):
            bodies = [read(path) for path in sorted((folder / "synthetic").glob(f"{name}-{sets[name][0]}, {world}, *.json"))]
            pairs = [[body["fits"][run.WORLDS[world][0]][label]["error_percent"] for label in ("complete", DAYS)] for body in bodies if "fits" in body]
            if pairs:
                complete, limited = np.mean(pairs, axis=0)
                x = g + (k - (len(sets) - 1) / 2) * 0.16
                axes[1].plot((x, x), (complete, limited), color=look["color"], linewidth=1.0)
                axes[1].plot(x, limited, linestyle="none", **look)
                axes[1].plot(x, complete, linestyle="none", **{**look, "markerfacecolor": WHITE, "markeredgecolor": look["color"], "markeredgewidth": 1.0})
    axes[1].axhline(0, color=SOFT, linewidth=0.8)
    axes[1].axvline(1.5, color=SOFT, linewidth=0.6)
    axes[1].set_xticks(range(4), ["fine", "smooth"] * 2)
    axes[1].set(ylabel="Error of the background share (%)", xlim=(-0.5, 3.5))
    for x, words in ((0.5, "Background;\nlaw without end"), (2.5, "Background; law that ends\nat 300 days and 100 km")):
        axes[1].text(x, -0.115, words, transform=axes[1].get_xaxis_transform(), ha="center", va="top", linespacing=1.15)
    axes[1].grid(axis="x", visible=False)
    axes[1].yaxis.set_major_formatter(FuncFormatter(signed))
    figure.legend(handles=[Line2D([], [], label=NAMES[name], **look) for name, look in dots(sets)], loc="lower center", bbox_to_anchor=(0.5, 0.06), ncols=5, handlelength=2.0,
                  columnspacing=1.6)
    handles = [Line2D([], [], color=GRAY, marker="o", markersize=10, markerfacecolor="none", linestyle="none", label="background chosen (a)"),
                Line2D([], [], color=GRAY, marker="o", markersize=4.5, markerfacecolor=WHITE, linestyle="none", label="complete (b)"),
                Line2D([], [], color=GRAY, marker="o", markersize=4.5, linestyle="none", label="300 days (b)")]
    figure.legend(handles=handles, loc="lower center", ncols=3, handlelength=1.8, columnspacing=1.6, handletextpad=0.5)
    letters(axes)
    figure.subplots_adjust(left=0.065, right=0.99, bottom=0.335, top=0.94, wspace=0.17)
    save(figure, out, "backgrounds")


FINER = {"linestyle": "none", "markersize": 3.8, "markeredgewidth": 0.8, "color": "#b3261e"}
FINER_KINDS = {"constant": "+", "changing": "x"}                                # two marks that a reader without colours can tell apart


def ends(folder, sets, out):
    """Later events under laws with each limit of a list in time and in distance, against the complete law (added after the freeze): in time as the laws stand and with their rates scaled to
    the number of events that occurred. The lower row has the synthetic catalogues of the control beside the observed one, if they have been calculated."""
    file, known, finer = folder / "added" / "later_ends.json", folder / "added" / "control.json", folder / "added" / "control_patches.json"
    if not file.exists():
        return print("no laws that end yet")
    table, control, patches = read(file)["catalogues"], read(known)["catalogues"] if known.exists() else None, read(finer)["catalogues"] if finer.exists() else None
    audit_path = folder / "added" / "score_sensitivity"
    grid = block_scores.load(audit_path.parent)[1] if audit_path.exists() else {}
    more = 4.6 if control and patches else 0                                    # mm for one more row of the simulation key
    height = 141 + more if control else 78
    figure = plt.figure(figsize=(174 * MM, height * MM))
    place = lambda left, bottom, width, tall: figure.add_axes([left, bottom / height, width, tall / height])                                           # noqa: E731  bottom and height in mm
    low = 89 + more if control else 23.4                                       # mm from the foot of the figure to the upper axes
    axes = [place(0.085 + number * 0.3105, low, 0.284, 46 if control else 49) for number in range(3)]
    for axis in axes[1:]:
        axis.sharey(axes[0])

    def observed(axis, name, look, unit, wanted=None, placed=False):
        keys = ("gain_by_place_and_time", "error_of_the_gain_by_place_and_time") if placed else ("gain", "error")
        rows = [(int(end.split()[0]), *(row[key] for key in keys)) for end, row in table[name]["laws"].items() if end.split()[1] == unit]
        x, gain, error = map(np.array, zip(*[row for row in rows if not wanted or row[0] in wanted]))
        clear = np.abs(gain) > 2 * error
        axis.plot(x, gain, color=look["color"], zorder=2)
        axis.plot(x[clear], gain[clear], linestyle="none", zorder=3, **look)
        axis.plot(x[~clear], gain[~clear], linestyle="none", zorder=3, **{**look, "markerfacecolor": WHITE, "markeredgecolor": look["color"], "markeredgewidth": 1.0})

        if placed and grid:
            # Highlight changed positions without moving the common total gain.
            changed = [bool(int(grid["20", name, f"{lag} days"]["changed"])) for lag in x]
            axis.plot(x[changed], gain[changed], linestyle="none", zorder=4,
                      **{**look, "markerfacecolor": WHITE, "markeredgecolor": look["color"], "markeredgewidth": 1.0})
            axis.plot(x[changed], gain[changed], linestyle="none", marker="o", markersize=7.7,
                      markerfacecolor="none", markeredgecolor=INK, markeredgewidth=0.7, zorder=4)

    def scales(axis, ticks, names, values):
        axis.axhline(0, color=SOFT, linewidth=0.8)
        axis.set_xscale("log")
        axis.set_xticks(ticks, names)
        axis.xaxis.set_minor_locator(NullLocator())
        axis.set_yticks(values, [f"{v}".replace("-", "\u2212") for v in values])
        axis.yaxis.set_minor_locator(NullLocator())

    for name, look in dots(sets):
        for axis, unit, placed in zip(axes, ("days", "days", "km"), (False, True, False)):
            observed(axis, name, look, unit, placed=placed)
    for axis, label, ticks in ((axes[0], "Time limit (days)", (100, 300, 1000, 3000, 10000)), (axes[1], "Time limit (days), score S", (100, 300, 1000, 3000, 10000)),
                               (axes[2], "Distance limit (km)", (25, 50, 100, 200, 500, 1000, 2000))):
        axis.set_yscale("symlog", linthresh=100, linscale=1.6)
        scales(axis, ticks, [f"{t:,}" if t >= 10000 else f"{t}" for t in ticks], (-3000, -1000, -300, -100, -50, 0, 50, 100, 200))
        axis.set(xlabel=label, ylim=(-6000, 260))
    for axis in axes[1:]:
        axis.tick_params(labelleft=False)
    for axis in axes[:2]:
        axis.axvline(300, color="#979797", linewidth=0.8, linestyle=(0, (3, 2)), zorder=1.5)
    axes[0].set_ylabel("Gain on later events (nats)", labelpad=2)
    letters(axes)
    rows = [[Line2D([], [], label=NAMES[name], **look) for name, look in dots(sets)],
            [Line2D([], [], color=GRAY, marker="o", markersize=4.5, linestyle="none", label="beyond two dispersions"),
             Line2D([], [], color=GRAY, marker="o", markersize=4.5, markerfacecolor=WHITE, linestyle="none", label="within two dispersions")]]
    if grid:
        rows[1].append(Line2D([], [], marker="o", markersize=7.7, markerfacecolor="none", markeredgecolor=INK,
                              markeredgewidth=0.7, linestyle="none", label="b: position changes from S to F"))
    for number, handles in enumerate(rows):
        figure.legend(handles=handles, loc="center", bbox_to_anchor=(0.5, (low - 12.2 - 4.6 * number) / height),
                      ncols=len(handles), handlelength=2.0 if number == 0 else 1.8,
                      columnspacing=1.6, handletextpad=0.8 if number == 0 else 0.5)
    if control:
        divider = (low - 20.3) / height
        figure.add_artist(Line2D([0.01, 0.99], [divider, divider], transform=figure.transFigure, color="#bdbdbd", linewidth=0.7))
        lags, kinds = (300, 1000, 3000, 10000), (("law that ends at 300 days", 0.83, "#8a8a8a"), ("law without end", 1.2, INK))
        for number, (name, look) in enumerate(dots(sets)):
            axis = place(0.085 + number * 0.1832, 19.8 + more, 0.167, 42)
            axis.set_yscale("symlog", linthresh=100, linscale=0.9)
            for world, shift, color in kinds:
                for lag in lags:
                    gains = control[name][world]["with the background chosen"].get(f"{lag} days, matched", {"gain": []})["gain"]
                    axis.plot([lag * shift] * len(gains), gains, linestyle="none", marker="_", markersize=5.5, markeredgewidth=0.7, color=color, zorder=2.5)
            for kind, mark in FINER_KINDS.items() if patches else ():
                for lag in lags:
                    gains = patches[name]["kinds"][kind]["test"].get(f"{lag} days, matched", {"gain": []})["gain"]
                    axis.plot([lag * 0.72] * len(gains), gains, zorder=2.6, marker=mark, **FINER)
            observed(axis, name, look, "days", lags)
            scales(axis, lags, ["0.3", "1", "3", "10"], (-3000, -1000, -300, -100, 0, 100, 300, 1000))
            axis.set(xlim=(170, 17500), ylim=(-3600, 1300))
            axis.tick_params(labelleft=number == 0)
            axis.text(0.97, 0.04, NAMES[name], transform=axis.transAxes, ha="right", va="bottom")
            if number == 0:
                letters([axis])
                axis.texts[-1].set_text("d")
                axis.set_ylabel("Gain on later events (nats)", labelpad=2)
            if number == 2:
                axis.set_xlabel("Time limit (thousands of days)")
        simulations = [Line2D([], [], color=color, marker="_", markersize=10, markeredgewidth=1.6, linestyle="none",
                              label=f"Smooth, constant background, {limit}")
                       for (_, _, color), limit in zip(kinds, ("300-day limit", "no time limit"))]
        if patches:
            crosses = [Line2D([], [], marker=FINER_KINDS[kind], label=f"Narrow, {behaviour} sources, 300-day limit",
                              **{**FINER, "markersize": 6, "markeredgewidth": 1.2})
                       for kind, behaviour in (("constant", "constant"), ("changing", "time-varying"))]
            # Matplotlib fills each column first. Keep both dashes on the first row and both crosses on the second.
            simulations = [handle for column in zip(simulations, crosses) for handle in column]
        figure.legend(handles=simulations, loc="lower center", bbox_to_anchor=(0.5, 0.8 / height), ncols=2,
                      title="Generating laws for simulated catalogues (d)", title_fontproperties={"weight": "bold", "size": 9},
                      fontsize=9, handlelength=1.3, columnspacing=2.0, handletextpad=0.5, borderaxespad=0, borderpad=0)
    save(figure, out, "ends")


def before_after(folder, sets, out):
    """Events after large events against events before them, by lag, around all the main events and around the largest ones, in observed and in synthetic catalogues (added after the freeze)."""
    file = folder / "added" / "strict_count.json"
    if not file.exists():
        return print("no count before and after yet")
    table, height = read(file)["catalogues"], 113
    ended = ("ends at 300 days", "changing", "narrow", "narrow and changing")
    figure = plt.figure(figsize=(174 * MM, height * MM))
    plain, hatched = {"facecolor": "#c9c9c9", "linewidth": 0}, {"facecolor": "#f9dcd8", "edgecolor": "#b8443a", "hatch": "////////", "linewidth": 0}               # different in grey too
    for number, (name, look) in enumerate(dots(sets)):
        body = table[name]
        for part, bottom, label in (("a", 69.5, "1.5"), ("b", 19, "3")):
            rows, worlds, mixed = body["observed"][label]["by lag"], {world: row["asymmetry"][label] for world, row in body["worlds"].items()}, body["shuffled"][label]
            edges = [float(lags.split()[0]) for lags in rows] + [3000.0]
            axis = figure.add_axes([0.072 + number * 0.1865, bottom / height, 0.172, 37 / height])
            shown = [(k, lags, row) for k, (lags, row) in enumerate(rows.items()) if row[0] is not None and row[1] and row[2] > 4]
            for group, fill, side in ((("no end",), plain, 0.05), (ended, hatched, 0.5)):                                                       # side by side, so that both can be seen
                for k, lags, _ in shown:
                    x = [v for v in sum((worlds[world][lags] for world in group), []) if v is not None]
                    axis.fill_between((k + side, k + side + 0.45), min(x), max(x), zorder=1.5, **fill)
            for k, lags, _ in shown:
                x = [v for v in mixed[lags] if v is not None]
                axis.plot((k + 0.05, k + 0.95), [sum(x) / len(x)] * 2, color=INK, linewidth=0.9, zorder=2.5, solid_capstyle="butt")
            x, y, error = zip(*((k + 0.5, row[0], 2 * row[1]) for k, _, row in shown))
            axis.errorbar(x, y, yerr=error, elinewidth=0.9, capsize=1.6, zorder=3, linestyle="none", **look)
            axis.axhline(0, color=SOFT, linewidth=0.8, zorder=1.8)
            axis.axvline(edges.index(300.0), color=INK, linewidth=0.8, linestyle=(0, (3, 1.6)), zorder=1.8)
            ticks = range(0, len(edges), 2)
            axis.set_xticks(ticks, [f"{edges[k]:g}" for k in ticks])
            axis.set_xticks([k for k in range(len(edges)) if k not in ticks], minor=True)
            axis.set(xlim=(-0.15, len(edges) - 0.85), ylim=(-0.62, 1.05))
            axis.set_yticks((-0.4, 0, 0.4, 0.8), ("\u22120.4", "0", "0.4", "0.8"))
            axis.grid(axis="x", visible=False)
            axis.tick_params(labelleft=number == 0)
            axis.text(0.04, 0.03, NAMES[name], transform=axis.transAxes, ha="left", va="bottom")
            if number == 0:
                axis.set_ylabel("Asymmetry")
                axis.text(-0.02, 1.04, part, transform=axis.transAxes, fontweight="bold", fontsize=9, ha="right", va="bottom")
            if number == 2:
                axis.set_xlabel("Lag (days)")
    handles = [Line2D([], [], color=GRAY, marker="o", markersize=4.5, markeredgecolor=WHITE, linestyle="none", label="observed, twice the error"), Line2D([], [], color=INK, linewidth=0.9, label="with shuffled magnitudes, mean"),
               plt.Rectangle((0, 0), 1, 1, label="synthetic, no end", **plain), plt.Rectangle((0, 0), 1, 1, label="synthetic, law that ends at 300 days", **hatched)]
    figure.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.2 / height), ncols=4, handlelength=1.6, columnspacing=1.5, handletextpad=0.5)
    save(figure, out, "before")


if __name__ == "__main__":
    experiments, results, out = map(pathlib.Path, sys.argv[1:4])
    sys.path.insert(0, str(experiments))
    import common
    import run
    sets = common.DEVELOPMENT if "--development" in sys.argv else common.EXTERNAL
    if "--only" in sys.argv:
        sets = {name: sets[name] for name in sys.argv[sys.argv.index("--only") + 1:]}
    style()
    procedure(out)
    limits(results, sets, common, out)
    backgrounds(results, sets, common, run, out)
    if sets is common.EXTERNAL:
        ends(results, sets, out)
        before_after(results, sets, out)
