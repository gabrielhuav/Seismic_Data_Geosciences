"""Bring the figures of the article together under their names, and the artwork of the submission under the numbers of the text.

    python collect_figures.py --exact <exact_parent_search> --out ../figures
    python collect_figures.py --artwork ../manuscript.md --out ../figures

The figures of the exact search are drawn by its own package, those of the triggering model by model_figures.py and the one of the web observatory by
observatory_figure.py; this program copies files. Three of the exact search are drawn again, by the same functions of the package, because the package is sealed and
the article needs something else: the legend of the growth calls "strips, as published" what the article calls our version of the strips and shows a design ("forest")
that only Online Resource 4 describes; the frontier and the growth have headings inside, which the journal does not want; and the figure of the rules is cut in two, the
rules for the article and the conventions for Online Resource 4.
"""
import argparse
import json
import pathlib
import re
import shutil
import sys

EXACT = {"Fig3": "capacity"}


def drawn_again(package, folder):
    """The figures of the frontier and of the growth with the names of the article and without headings inside, and that of the rules and conventions in two parts."""
    sys.path[:0] = [str(package / "experiments"), str(package / "python")]
    import figures
    usual, found = figures.save, []

    def save(figure, folder, number):
        if number == "Fig1":
            for axis in figure.axes:
                heading = next(text for text in axis.texts if "\nbound = " in text.get_text())
                heading.set_text(heading.get_text().split("\n")[1])
                found.append("heading")
            usual(figure, folder, "frontier")
        elif number == "Fig4":
            old, name, height = figure.get_size_inches()[1] * 25.4, *parts.pop(0)
            for axis in figure.axes[3:] if name == "rules" else figure.axes[:3]:
                axis.remove()
            for axis, letter in zip(figure.axes, "abc"):
                place = axis.get_position()
                axis.set_position([place.x0, 10 / height, place.width, place.height * old / height])
                next(text for text in axis.texts if text.get_fontweight() == "bold").set_text(letter)
            figure.set_size_inches(figure.get_size_inches()[0], height / 25.4)
            usual(figure, folder, name)
        else:
            for text in figure.legends[0].get_texts():
                if text.get_text() in NAMES:
                    found.append(text.get_text())
                    text.set_text(NAMES[text.get_text()])
            for axis in figure.axes:
                for text in [text for text in axis.texts if text.get_text() in HEADINGS]:
                    text.remove()
                    found.append("heading")
            usual(figure, folder, "growth")

    figures.save, parts = save, [("rules", 68), ("conventions", 78)]                  # name and height in mm
    figures.style()
    figures.frontier(folder)
    derived = json.loads((package / "results" / "summary" / "derived.json").read_text(encoding="utf-8"))
    figures.growth({"series": {key: points for key, points in derived["series"].items() if not key.endswith(" forest-1")}}, folder)
    for _ in range(2):
        figures.audit(package / "results" / "audit", folder)
    assert sorted(found) == sorted([*NAMES, *["heading"] * 6]), found


NAMES = {"strips, as published": "strips, our version"}
HEADINGS = "QTM, thinned", "GeoNet, thinned", "synthetic"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exact", type=pathlib.Path)
    parser.add_argument("--artwork", type=pathlib.Path)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    if options.exact:
        for number, name in EXACT.items():
            for path in (options.exact / "results" / "figures").glob(f"{number}.*"):
                shutil.copyfile(path, options.out / f"{name}{path.suffix}")
        drawn_again(options.exact, options.out)
    if options.artwork:
        text = re.sub(r"<!--.*?-->", "", options.artwork.read_text(encoding="utf-8"), flags=re.S)
        for old in (options.out / "artwork").glob("Fig*.*"):                       # a figure can have moved or changed its format
            old.unlink()
        for number, name in enumerate(re.findall(r"^!\[.+\]\(([\w-]+)\.png\)", text, flags=re.M), 1):
            suffix = next(s for s in (".eps", ".tif") if (options.out / f"{name}{s}").exists())
            (options.out / "artwork").mkdir(exist_ok=True)
            shutil.copyfile(options.out / f"{name}{suffix}", options.out / "artwork" / f"Fig{number}{suffix}")
            print(f"Fig{number}{suffix}: {name}")


if __name__ == "__main__":
    main()
