"""Put the figures of a Word file into the PDF that Word made from it, sharper than Word does.

    python sharpen_pdf.py --docx <file.docx> --pdf <file.pdf> [--dots 600]

Word reduces every picture to about 200 dots per inch when it exports a PDF, whatever the settings of the file say. The pictures of the PDF are replaced, in the order of the
document, by lossless copies of the Word images, optionally reduced to ``--dots`` per inch. The script stops if their number or their shape is not the same.
"""
import argparse
import io
import pathlib
import posixpath
import re
import zipfile

import pymupdf
from PIL import Image


def pictures(docx):
    """The bytes of the pictures in the order in which the text shows them."""
    with zipfile.ZipFile(docx) as file:
        targets = dict(re.findall(r'<Relationship (?=[^>]*Id="([^"]+)")(?=[^>]*Target="([^"]+)")[^>]*>', file.read("word/_rels/document.xml.rels").decode("utf-8")))
        shown = re.findall(r'<a:blip [^>]*r:embed="([^"]+)"', file.read("word/document.xml").decode("utf-8"))
        return [file.read(posixpath.join("word", targets[key])) for key in shown]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--docx", type=pathlib.Path, required=True)
    parser.add_argument("--pdf", type=pathlib.Path, required=True)
    parser.add_argument("--dots", type=int, help="Optional output resolution in pixels per inch, capped at native resolution")
    options = parser.parse_args()
    sources = pictures(options.docx)
    if not sources:
        print("no pictures")
        return
    with pymupdf.open(options.pdf) as document:
        places = [(page, image) for page in document for image in sorted(page.get_image_info(xrefs=True), key=lambda one: (round(one["bbox"][1], 1), one["bbox"][0]))]
        if len(places) != len(sources):
            raise SystemExit(f"{options.pdf.name}: {len(places)} pictures in the PDF and {len(sources)} in the Word file")
        for (page, image), data in zip(places, sources):
            real = Image.open(io.BytesIO(data))
            if abs(real.width / real.height - image["width"] / image["height"]) > 0.01 * real.width / real.height:
                raise SystemExit(f"{options.pdf.name}: a picture of page {page.number + 1} has another shape")
            wide = real.width
            if options.dots:
                wide = min(wide, int((image["bbox"][2] - image["bbox"][0]) / 72 * options.dots) + 1)
            if wide > image["width"]:
                small, stream = real.convert("RGB"), io.BytesIO()
                if wide < real.width:
                    small = small.resize((wide, round(wide * real.height / real.width)), Image.LANCZOS)
                small.save(stream, "PNG")
                page.replace_image(image["xref"], stream=stream.getvalue())
        sharp = options.pdf.with_suffix(".sharp.pdf")
        document.save(sharp, garbage=3, deflate=True)
    sharp.replace(options.pdf)
    print(f"{len(places)} pictures")


if __name__ == "__main__":
    main()
