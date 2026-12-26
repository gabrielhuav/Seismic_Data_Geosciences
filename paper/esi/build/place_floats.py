"""Move the figures and tables of manuscript.md later, by whole paragraphs, where that leaves less empty space at the foot of the pages.

    python place_floats.py [--furthest 5] [--draft] [--write]

A figure or a table that does not fit on a page goes to the next one and leaves a gap. The script tries for each of them, in order, the places after the next
paragraphs of the same main section, builds the Word and PDF files in a temporary folder, and keeps the place with the least empty space. The text, the
order of the figures and the order of the tables do not change. Without --write it only says what it would do.
"""
import argparse
import pathlib
import subprocess
import sys
import tempfile

import fitz

BUILD = pathlib.Path(__file__).resolve().parent
SOURCE = BUILD.parent / "manuscript.md"
FOOT = 841.9 - 72                                                              # points: lower margin of an A4 page


def is_float(block):
    return block.startswith(("![", "Table:"))


def empty_space(pdf):
    """Points without text or figure at the foot of the pages, the last one apart; a gap of one paragraph more or less does not count."""
    total = 0
    with fitz.open(pdf) as document:
        for page in list(document)[:-1]:
            boxes = [fitz.Rect(b[:4]) for b in page.get_text("blocks") if b[1] < FOOT] + [fitz.Rect(i["bbox"]) for i in page.get_image_info()]
            gap = FOOT - max((box.y1 for box in boxes if box.y1 <= FOOT + 15), default=0)      # small print can end a little below; the page number is lower
            total += max(0, gap - 40)
    return total


def measure(blocks, folder, draft):
    source = SOURCE.with_name("manuscript.trial.md")
    source.write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")
    docx, pdf = folder / "trial.docx", folder / "trial.pdf"
    try:
        subprocess.run([sys.executable, "-B", "-X", "utf8", BUILD / "build_docx.py", "--source", source.name, "--out", docx, *(["--draft"] if draft else [])],
                       check=True, cwd=BUILD, stdout=subprocess.DEVNULL)
        subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", BUILD / "export_pdf.ps1", "-Docx", docx, "-Pdf", pdf],
                       check=True, stdout=subprocess.DEVNULL, timeout=300)                    # if Word does not answer the script stops; the text is not changed
    finally:
        source.unlink()
    return empty_space(pdf)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--furthest", type=int, default=5)
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--write", action="store_true")
    options = parser.parse_args()
    blocks = SOURCE.read_text(encoding="utf-8").strip().split("\n\n")
    with tempfile.TemporaryDirectory(prefix="floats-", ignore_cleanup_errors=True) as folder:
        folder = pathlib.Path(folder)
        best = measure(blocks, folder, options.draft)
        print(f"now: {best:.0f} points empty", flush=True)
        for name in [block.split("\n")[0] for block in blocks if is_float(block)]:
            start = next(i for i, block in enumerate(blocks) if block.split("\n")[0] == name)
            chosen = blocks
            for step in range(1, options.furthest + 1):
                passed = blocks[start + 1:start + 1 + step]
                kind = name[:2]
                if len(passed) < step or passed[-1].startswith("# ") or any(is_float(block) and block[:2] == kind for block in passed):
                    break
                if passed[-1].startswith("#"):                                 # a float does not stand between a heading and its text
                    continue
                trial = blocks[:start] + passed + [blocks[start]] + blocks[start + 1 + step:]
                space = measure(trial, folder, options.draft)
                if space < best - 20:
                    best, chosen = space, trial
                    print(f"{name[:60]}... later by {step}: {space:.0f}", flush=True)
            blocks = chosen
    if options.write:
        SOURCE.write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")
        print("written")


if __name__ == "__main__":
    main()
