"""The figure of the web observatory: four captures, two of its workspace "Large catalogues" and the two charts of its tool "Parents and families".

    python observatory_figure.py --captures ../figures/captures --out ../figures

The windows were 460 and 440 pixels wide, so that the letters stay readable in print. The buttons and the attribution of the maps, and the titles and readings of
the charts, were hidden: the caption gives them. The observatory opens the two maps from their addresses:
    index.html?workspace=large&lang=en&theme=blue&mode=light
    index.html?workspace=large&catalogue=scsn-gc2025&from=2019-07-04&to=2019-12-31&mmin=1.5&unknown=0&area=35.3,-118.1,36.3,-117.1&lang=en&theme=blue&mode=light
"""
import argparse
import pathlib

from PIL import Image, ImageDraw, ImageFont

WIDTH, GAP, TOP, DPI = 174, 6, 5, 600                                          # mm, mm, mm, dots per inch
ROWS = ("observatory_world.png", "observatory_ridgecrest.png"), ("observatory_cloud.png", "observatory_histogram.png")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--captures", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    dots = lambda mm: round(mm / 25.4 * DPI)                                    # noqa: E731
    each = dots((WIDTH - GAP) / 2)
    rows = [[Image.open(options.captures / name).convert("RGB") for name in names] for names in ROWS]
    rows = [[part.resize((each, round(part.height * each / part.width)), Image.LANCZOS) for part in parts] for parts in rows]
    tall = [dots(TOP) + max(part.height for part in parts) for parts in rows]
    figure = Image.new("RGB", (dots(WIDTH), sum(tall) + dots(GAP / 2) * (len(rows) - 1)), "white")
    letters, draw = ImageFont.truetype("arialbd.ttf", round(9 / 72 * DPI)), ImageDraw.Draw(figure)
    top = 0
    for row, parts in enumerate(rows):
        for k, part in enumerate(parts):
            left = k * (each + dots(GAP))
            figure.paste(part, (left, top + dots(TOP)))
            draw.text((left, top + dots(0.6)), "abcd"[2 * row + k], fill="#191919", font=letters)
        top += tall[row] + dots(GAP / 2)
    options.out.mkdir(parents=True, exist_ok=True)
    figure.save(options.out / "observatory.png", dpi=(DPI, DPI), optimize=True)
    figure.save(options.out / "observatory.tif", dpi=(DPI, DPI), compression="tiff_lzw")
    print("observatory", figure.size)


if __name__ == "__main__":
    main()
