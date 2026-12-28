"""Check the two steps from a citation to the local bibliography and then to the public source.

Run after build_all.py. Pass --word-only if PDFs have not been exported.
The counts below are regression checks for the author-approved text, including the unmarked
citations of the protocols and the two halves of condensed references to the same authors.
"""
import argparse
from itertools import groupby
import json
from pathlib import Path
from urllib.parse import urlsplit

from docx import Document
from docx.oxml.ns import qn

HERE = Path(__file__).resolve().parents[1]
# Number of citation links, bibliography entries and standalone arXiv identifiers.
COUNTS = {"manuscript": (160, 88, 3), "ESM_1": (2, 2, 0), "ESM_2": (30, 8, 0),
          "ESM_3": (14, 7, 0), "ESM_4": (25, 15, 0), "ESM_5": (10, 9, 4)}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def text(node):
    return "".join(node.xpath(".//w:t/text()"))


def public(url):
    address = urlsplit(url)
    check(address.scheme == "https" and address.hostname and not address.username, f"unexpected link: {url}")
    return url if address.path else url + "/"  # Word may add the slash on PDF export.


def word_links(path, records):
    doc = Document(path)
    root = doc.element
    external = {rel.rId: public(rel.target_ref) for rel in doc.part.rels.values() if rel.is_external}
    citations, targets, preprints = [], {}, []
    for item in root.xpath("//w:hyperlink"):
        key = item.get(qn("w:anchor"))
        if key:
            check(text(item).strip(), f"empty citation for {key}")
            citations.append(key)
        elif text(item).startswith("arXiv:"):
            check(external[item.get(qn("r:id"))] == "https://arxiv.org/abs/" + text(item)[6:], "arXiv mismatch")
            preprints.append(text(item))

    for start in root.xpath("//w:bookmarkStart"):
        key = start.get(qn("w:name"))
        if not key.startswith("ref_"):
            continue
        paragraph = start.getparent()
        record = records[key[4:]]
        expected = record.get("publisher_url") or (
            "https://doi.org/" + record["doi"] if record.get("doi") else record["url"])
        check(key not in targets and record["title"].rstrip(".") in text(paragraph), f"wrong reference: {key}")
        ends = paragraph.xpath("./w:bookmarkEnd")
        check(any(end.get(qn("w:id")) == start.get(qn("w:id")) for end in ends), f"unclosed bookmark: {key}")
        links = [external[h.get(qn("r:id"))] for h in paragraph.xpath("./w:hyperlink")]
        check(links == [public(expected)], f"wrong resource: {key}")
        targets[key] = links[0]
    check(set(citations) == set(targets), f"{path.name}: missing or unused citation target")
    counts = (len(citations), len(targets), len(preprints))
    check(counts == COUNTS[path.stem], f"{path.name}: check revised citation counts {counts}")
    return citations, targets, set(external.values())


def pdf_links(path, citations, targets, urls):
    import pymupdf as pdf

    with pdf.open(path) as doc:
        links = [link for page in doc for link in page.get_links()]
        jumps = [(a["page"], a["to"].y) for a in links if a["kind"] == pdf.LINK_GOTO]
        external = [a for a in links if a["kind"] == pdf.LINK_URI]
        check(len(jumps) + len(external) == len(links), "unknown PDF action")
        check({public(a["uri"]) for a in external} == urls, f"{path.name}: URL mismatch")
        destinations = sorted(set(jumps))
        check(len(destinations) == len(targets), f"{path.name}: lost bibliography links")
        # The reference list is one column. Verify the actual link at each target line.
        names = dict(zip(destinations, targets))
        for (page, y), key in names.items():
            check(0 <= page < len(doc), f"invalid page: {key}")
            here = [a for a in doc[page].get_links() if a["kind"] == pdf.LINK_URI and abs(a["from"].y0 - y) <= 2]
            check(any(public(a["uri"]) == targets[key] for a in here), f"wrong target line: {key}")
        # Word exports separate hit areas when a single link wraps over two lines.
        actual = [key for key, _ in groupby(names[jump] for jump in jumps)]
        check(actual == [key for key, _ in groupby(citations)], f"{path.name}: citation order mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "out")
    parser.add_argument("--word-only", action="store_true")
    args = parser.parse_args()
    records = {r["key"]: r for r in json.loads((HERE / "references.json").read_text(encoding="utf-8"))}
    for stem in COUNTS:
        citations, targets, urls = word_links(args.out / (stem + ".docx"), records)
        if not args.word_only:
            pdf_links(args.out / (stem + ".pdf"), citations, targets, urls)
        print(f"{stem}: {len(citations)} citations, {len(targets)} bibliography entries, {COUNTS[stem][2]} arXiv links")


if __name__ == "__main__":
    main()
