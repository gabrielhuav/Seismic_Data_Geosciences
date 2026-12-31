"""Build the Word manuscript from its Markdown source.

    python build_docx.py --out <file.docx> [--source <file.md>] [--resource "<number> <title>"] [--draft]

Input, in the folder above: ``manuscript.md`` (text, tables, captions), ``metadata.json`` (title page), ``references.json``, ``figures/``
and ``values.json``: every measured number is written in the text as ``{{name}}`` and taken from there, never typed by hand
(``collect_values.py`` writes that file; a space or a comma in a name counts as a hyphen).
The format follows the instructions of the journal: Word, 10-point Times Roman, at most three levels of headings, tables made with
the table function, native equations, name-year citations, an alphabetical list of references with DOI links and automatic page
numbers. No field is used except the page number. The script stops when a citation, a figure, a table or an equation does not match.

Source syntax: ``#`` headings; ``*italic*``, ``**bold**``, `` `code` ``; ``$math$``; ``$$math$$ {#eq:key}`` on one line; ``[@key; @key]``
and ``@key`` for citations; ``@fig:key``, ``@fig:key/a``, ``@tbl:key`` and ``@eq:key`` for numbers; ``![caption](file){#fig:key width=174}``;
a pipe table after ``Table: caption {#tbl:key widths=3,2,2}`` and before optional ``Note: text`` lines; numbered lists; fenced blocks.
"""
import argparse
import json
import pathlib
import re
import unicodedata

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from PIL import ImageFont

import omml
from observatory_links import map_figure
from collect_values import name
from model_values import commas

HERE = pathlib.Path(__file__).resolve().parent.parent
BODY, MONO = "Times New Roman", "Courier New"
TEXT_WIDTH = 170                                                                       # mm: A4 with margins of 20 mm
INLINE = re.compile(r"(\$[^$]+\$|\^[a-z]\^|`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*|\[@[^\]]+\]|\[[^\]\n]+\]\(https?://[^\s)]+\)|(?<!\w)@[A-Za-z][\w:-]*\w(?:/[a-z])?|https?://[^\s)]+[^\s).,;:])")


# ------------------------------------------------------------------ width of the columns of a table
FONTS = {bold: ImageFont.truetype(file, 900) for bold, file in ((False, "times.ttf"), (True, "timesbd.ttf"))}     # 100 times the 9 points of a table
MARGINS = 4.3                                                                          # mm: left and right margin of a cell of Word, and a little more


def millimetres(text, bold):
    return FONTS[bold].getlength(text) / 100 * 25.4 / 72


def broken(text, width, bold):
    """The lines that a cell takes in a column with ``width`` mm for text."""
    count, line = 1, ""
    for word in text.split(" "):
        if line and millimetres(f"{line} {word}", bold) > width:
            count, line = count + 1, word
        else:
            line = f"{line} {word}".strip()
    return count


def no_word_cut(rows, sizes, draft, margins=MARGINS):
    """The ``sizes`` in mm, changed as little as possible so that no word of a cell has to be cut: what a narrow column needs is taken from the others in
    proportion to the space that they can spare. If it makes the table shorter, the cells of all the columns, or of all but the first, are kept on one line.
    In a draft the names of the missing values may be cut."""
    plain = [[re.sub(r"\\[A-Za-z]+|[$*{}^_]", "", cell) for cell in cells] for cells in rows]
    choices = []
    for whole in (0, 1, 2):                                                                # one line in no column, in all but the first, in all
        need = [max((millimetres(part, r == 0) for r, cells in enumerate(plain) for part in ([cells[c]] if r and whole + (c > 0) > 1 else cells[c].split(" "))), default=0) + margins + 0.1
                for c in range(len(sizes))]
        missing = sum(max(0, n - s) for n, s in zip(need, sizes))
        spare = sum(max(0, s - n) for n, s in zip(need, sizes))
        if missing <= spare:
            new = [n if s < n else s - (s - n) * missing / spare if spare else s for n, s in zip(need, sizes)]
            choices.append((sum(max(broken(cell, w - margins, r == 0) for cell, w in zip(cells, new)) for r, cells in enumerate(plain)), whole, new))
    if not choices and not draft:
        raise SystemExit(f"a table is too wide: {rows[0]}")
    return min(choices)[2] if choices else sizes


# ------------------------------------------------------------------ references
def ascii_key(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).lower()


class Bibliography:
    """Name-year citations and the alphabetical list, in the style that the journal shows in its instructions."""

    def __init__(self, path):
        self.items = {r["key"]: r for r in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
        self.used = []
        self.suffix = {}

    def prepare(self, keys):
        """Letters for works with the same citation, in the order of the list."""
        missing = sorted(set(keys) - set(self.items))
        if missing:
            raise SystemExit(f"citations without a reference: {missing}")
        self.used = sorted(set(keys), key=self.order)
        same = {}
        for key in self.used:
            same.setdefault((self.names(key), self.items[key]["year"]), []).append(key)
        for group in same.values():
            if len(group) > 1:
                self.suffix.update({key: chr(97 + k) for k, key in enumerate(group)})

    def order(self, key):
        """One author, then two (by coauthor), then more, each by year; then title."""
        r = self.items[key]
        family = [ascii_key(a[0]) for a in r["authors"]]
        count = min(len(family), 3)
        return family[0], count, ascii_key(r["authors"][0][1]) if count == 1 else family[1] if count == 2 else "", str(r["year"]), ascii_key(r["title"])

    def names(self, key):
        family = [a[0] for a in self.items[key]["authors"]]
        return family[0] if len(family) == 1 else f"{family[0]} and {family[1]}" if len(family) == 2 else f"{family[0]} et al."

    def year(self, key):
        return f"{self.items[key]['year']}{self.suffix.get(key, '')}"

    def entry(self, key):
        r = self.items[key]
        authors = ", ".join(f"{family} {initials}".strip() for family, initials in r["authors"])
        text = f"{authors} ({self.year(key)}) {r['title'].rstrip('.')}"
        text += "" if text[-1] in "?!" else "."
        where = r.get("container", "")
        if r.get("volume"):
            where += f" {r['volume']}" + (f"({r['issue']})" if r.get("issue") else "") + (f":{r['pages']}" if r.get("pages") else "")
        elif r.get("pages"):
            where += f", {r['pages']}"
        text += f" {where}." if where else ""
        text += f" {r['note'].rstrip('.')}." if r.get("note") else ""
        text += f" https://doi.org/{r['doi']}" if r.get("doi") else f" {r['url']}" if r.get("url") else ""
        return text + (f". Accessed {r['accessed']}" if r.get("accessed") else "")


# ------------------------------------------------------------------ low-level Word helpers
def child(parent, tag, **attributes):
    element = OxmlElement(tag)
    for name, value in attributes.items():
        element.set(qn(name.replace("_", ":", 1)), str(value))
    parent.append(element)
    return element


def add_link(p, address, size=10, bold=None, label=None, underline=True):
    """Attach a native link to a label or to the printed address."""
    run = p.add_run(label or address)
    if label and underline:
        run.underline = True
    set_font(run, size=size, bold=bold)
    rid = p.part.relate_to(address, RT.HYPERLINK, is_external=True)
    child(p._p, "w:hyperlink", r_id=rid).append(run._r)


def set_font(target, name=BODY, size=10, bold=None, italic=None):
    font = target.font
    font.name, font.size = name, Pt(size)
    if bold is not None:
        font.bold = bold
    if italic is not None:
        font.italic = italic
    fonts = target.element.get_or_add_rPr().get_or_add_rFonts()
    for slot in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(slot), name)
        fonts.attrib.pop(qn(slot + "Theme"), None)                                        # a theme font would win over the name


def rule(cell, **sides):
    borders = cell._tc.get_or_add_tcPr().find(qn("w:tcBorders"))
    if borders is None:
        borders = child(cell._tc.get_or_add_tcPr(), "w:tcBorders")
    for side in ("top", "bottom"):
        if side in sides:
            child(borders, f"w:{side}", w_val="single", w_sz=sides[side], w_space=0, w_color="000000")


class Builder:
    def __init__(self, source, metadata, references, figures):
        self.lines = source.splitlines()
        found = re.match(r"\s*Resource:\s*(\d+)\s+(.+)", source)
        self.resource = (found[1], found[2].strip()) if found else None
        if found:
            self.lines = source[found.end():].splitlines()
        self.metadata, self.figures = metadata, figures
        self.bibliography = references
        self.numbers = {}
        self.document = Document()
        self.words = {}
        self.styles()

    # -------------------------------------------------------------- styles and page
    def styles(self):
        section = self.document.sections[0]
        section.page_width, section.page_height = Mm(210), Mm(297)
        section.left_margin = section.right_margin = section.top_margin = section.bottom_margin = Mm(20)
        styles = self.document.styles
        compatibility = self.document.settings.element.find(qn("w:compat"))
        if compatibility is None:
            compatibility = child(self.document.settings.element, "w:compat")
        child(compatibility, "w:compatSetting", w_name="compatibilityMode", w_uri="http://schemas.microsoft.com/office/word", w_val=15)
        set_font(styles["Normal"])
        styles["Normal"].paragraph_format.space_after, styles["Normal"].paragraph_format.line_spacing = Pt(6), 1.5
        for level, size in ((1, 12), (2, 11), (3, 10)):
            style = styles[f"Heading {level}"]
            set_font(style, size=size, bold=True, italic=level == 3)
            style.font.color.rgb = RGBColor(0, 0, 0)
            style.paragraph_format.space_before, style.paragraph_format.space_after = Pt(12 if level < 3 else 8), Pt(4)
            style.paragraph_format.keep_with_next = True
        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = footer.add_run()
        for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):                # automatic page number
            if kind:
                child(run._r, "w:fldChar", w_fldCharType=kind)
            else:
                child(run._r, "w:instrText").text = text

    def paragraph(self, text="", style=None, align=None, after=None, spacing=None, keep=False, size=10):
        p = self.document.add_paragraph(style=style)
        if align is not None:
            p.alignment = align
        if after is not None:
            p.paragraph_format.space_after = Pt(after)
        if spacing is not None:
            p.paragraph_format.line_spacing = spacing
        p.paragraph_format.keep_with_next = keep
        self.inline(p, text, size)
        return p

    # -------------------------------------------------------------- inline text
    def inline(self, p, text, size=10, bold=None):
        for part in INLINE.split(text.replace("k-d tree", "k\u2011d tree")):                  # a hyphen where the line cannot end
            if not part:
                continue
            if part[0] == "$":
                p._p.append(omml.math(part[1:-1], 2 * size))
            elif part[0] == "^":                                                              # ^a^: the letter of a table footnote
                run = p.add_run(part[1:-1])
                set_font(run, size=size, bold=bold)
                run.font.superscript = True
            elif part[0] == "`":
                set_font(p.add_run(part[1:-1]), MONO, size - 1)
            elif part[0] == "*":                                                              # **bold** or *italic*, which may hold a symbol
                strong = part.startswith("**")
                for piece in re.split(r"(\$[^$]+\$)", part.strip("*")):
                    if piece[:1] == "$":
                        p._p.append(omml.math(piece[1:-1], 2 * size))
                    elif piece:
                        set_font(p.add_run(piece), size=size, bold=True if strong else bold, italic=None if strong else True)
            elif part.startswith("[@"):
                for piece, key in self.cite(part):
                    self.citation_run(p, piece, key, size, bold)
            elif part[0] == "[" and "](http" in part:
                label, address = part[1:-1].split("](", 1)
                add_link(p, address, size=size, bold=bold, label=label)
            elif part[0] == "@":
                key = part[1:]
                self.citation_run(p, self.mention(key), None if ":" in key else key, size, bold)
            elif part.startswith(("https://", "http://")):
                add_link(p, part, size=size, bold=bold)
            else:
                self.plain_text(p, part, size, bold)

    def citation_run(self, p, text, key, size, bold):
        """Use the source key even when the visible citation is only a year or a suffix."""
        if not text:
            return
        run = p.add_run(text)
        set_font(run, size=size, bold=bold)
        if key:
            if key not in self.bibliography.used:
                raise ValueError(f"missing local bibliography entry for {key}")
            child(p._p, "w:hyperlink", w_anchor="ref_" + key,
                  w_tooltip="References: " + self.mention(key)).append(run._r)

    def cite(self, part):
        """Yield (text, source key), preserving the original punctuation of grouped citations."""
        previous = None, None
        yield "(", None
        for i, item in enumerate(part[1:-1].split(";")):
            if not item.strip().startswith("@"):
                yield ("; " if i else "") + item.strip(), None
                continue
            key, _, detail = item.strip()[1:].partition(",")
            names, year = self.bibliography.names(key), str(self.bibliography.items[key]["year"])
            letter = self.bibliography.suffix.get(key, "")
            if i:
                yield ", " if names == previous[0] else "; ", None
            label = letter if (names, year) == previous else year + letter
            if names != previous[0]:
                label = names + " " + label
            yield label + ("," + detail if detail else ""), key
            previous = names, year
        yield ")", None

    def literal_links(self):
        """Link literal citations in the published protocols and tables without editing frozen inputs."""
        entries = {}
        if self.resource and self.resource[0] in {"2", "3", "4"}:
            for key in self.bibliography.used:
                author, year = self.bibliography.names(key), self.bibliography.year(key)
                for label in (self.mention(key), f"{author}, {year}", f"{author} {year}"):
                    entries[label] = [(label, key)]
        if self.resource and self.resource[0] == "2":
            # Part I defines the clusters. Part II classifies them by tree depth.
            for label in ("Zaliapin and Ben-Zion, 2013", "Zaliapin and Ben-Zion (2013)"):
                entries[label] = [(label, "zaliapin2013a")]
            label = "Zaliapin and Ben-Zion, 2013, part II"
            entries[label] = [(label, "zaliapin2013b")]
            entries["Zaliapin and Ben-Zion (2013, parts I and II"] = [
                ("Zaliapin and Ben-Zion (2013, parts I", "zaliapin2013a"), (" and ", None), ("II", "zaliapin2013b")]
            entries["Zaliapin and Ben-Zion (2016, 2020)"] = [
                ("Zaliapin and Ben-Zion (2016", "zaliapin2016"), (", ", None), ("2020)", "zaliapin2020")]
        terms = [re.escape(t) for t in sorted(entries, key=len, reverse=True)]
        terms.append(r"arXiv:\d{4}\.\d{4,5}")
        return entries, re.compile(r"(?<!\w)(?:" + "|".join(terms) + r")(?!\w)")

    def plain_text(self, p, text, size, bold):
        start = 0
        for m in self.literal_pattern.finditer(text):
            self.citation_run(p, text[start:m.start()], None, size, bold)
            label = m.group()
            if label.startswith("arXiv:"):
                # These inline preprint identifiers have no printed reference entry.
                add_link(p, "https://arxiv.org/abs/" + label[6:], size, bold, label, underline=False)
            else:
                for piece, key in self.literal_entries[label]:
                    self.citation_run(p, piece, key, size, bold)
            start = m.end()
        self.citation_run(p, text[start:], None, size, bold)

    def mention(self, key):
        if key.split(":")[0] in ("fig", "tbl", "eq"):
            kind = {"fig": "Fig. ", "tbl": "Table ", "eq": "Eq. "}[key.split(":")[0]]
            key, _, panel = key.partition("/")
            return f"{kind}{self.numbers[key]}{panel}"
        return f"{self.bibliography.names(key)} ({self.bibliography.year(key)})"

    # -------------------------------------------------------------- numbering and checks before writing
    def scan(self):
        text = "\n".join(self.lines)
        counters = {"fig": 0, "tbl": 0, "eq": 0}
        for key in re.findall(r"\{#((?:fig|tbl|eq):[\w-]+)", text):
            counters[key.split(":")[0]] += 1
            if key in self.numbers:
                raise SystemExit(f"duplicate label {key}")
            self.numbers[key] = ("S" if self.resource else "") + str(counters[key.split(":")[0]])
        body = re.sub(r"\{#[^}]*\}", "", text)
        mentions = re.findall(r"(?<!\w)@((?:fig|tbl|eq):[\w-]+)", body)
        unknown, unused = set(mentions) - set(self.numbers), {k for k in self.numbers if k[:3] != "eq:"} - set(mentions)
        if unknown or (unused and not self.resource):                                  # an online resource may be only tables
            raise SystemExit(f"labels: unknown {sorted(unknown)}, never cited {sorted(unused)}")
        for kind in ("fig", "tbl"):                                                        # first citations in numerical order
            first = list(dict.fromkeys(m for m in mentions if m.startswith(kind)))
            if [int(self.numbers[k].lstrip("S")) for k in first] != sorted(int(self.numbers[k].lstrip("S")) for k in first):
                raise SystemExit(f"{kind}: first citations out of order: {[(k, self.numbers[k]) for k in first]}")
        self.bibliography.prepare([k for k in re.findall(r"(?<!\w)@([A-Za-z][\w-]*)", body) if k not in ("fig", "tbl", "eq")])

    # -------------------------------------------------------------- blocks
    def equation(self, source, key):
        self.document.add_paragraph()._p.append(omml.display(source, self.numbers.get(key), 20))

    def figure(self, caption, file, key, width):
        path = self.figures / file
        p = self.paragraph(align=WD_ALIGN_PARAGRAPH.CENTER, keep=True, after=4, spacing=1.0)
        if self.draft and not path.exists():
            p.add_run(f"[{file}]")
        elif key == "fig:observatory":
            lower = self.paragraph(align=WD_ALIGN_PARAGRAPH.CENTER, keep=True, after=4, spacing=1.0)
            map_figure(p, lower, path, min(width, TEXT_WIDTH), self.metadata["alternative_texts"][key])
        else:
            p.add_run().add_picture(str(path), width=Mm(min(width, TEXT_WIDTH)))
            properties = p._p.find(".//" + qn("wp:docPr"))
            described = self.metadata["alternative_texts"].get(key)                      # what a reader who cannot see the figure is told
            if not described and not self.draft:
                raise SystemExit(f"no alternative text for {key} in metadata.json")
            properties.set("descr", described or re.sub(r"[*$`\\]", "", caption)[:250])
        self.paragraph(f"**Fig. {self.numbers[key]}** {caption.rstrip('.')}", spacing=1.15, after=12).paragraph_format.keep_together = True

    def table(self, caption, key, rows, notes, widths):
        if key:
            self.paragraph(f"**Table {self.numbers[key]}** {caption.rstrip('.')}", keep=True, spacing=1.15, after=4).paragraph_format.keep_together = True
        header, body = rows[0], rows[2:]
        align = ["r" if re.fullmatch(r"-+:", c) else "c" if re.fullmatch(r":-+:", c) else "l" for c in rows[1]]
        table = self.document.add_table(rows=1 + len(body), cols=len(header))
        table.alignment, table.autofit = WD_TABLE_ALIGNMENT.CENTER, False
        margins = MARGINS
        if key == "tbl:zone-refits":
            # Six scores per row. Keep each gain, dispersion and marker together.
            margins = 2.6
            padding = child(table._tbl.tblPr, "w:tblCellMar")
            for side in ("left", "right"):
                child(padding, "w:" + side, w_w=46, w_type="dxa")
        share = widths or [1] * len(header)
        total = TEXT_WIDTH if sum(share) <= len(header) * 40 else min(TEXT_WIDTH, sum(share))
        heads = [r for r, cells in enumerate(body, 1) if cells[0] and not any(cells[1:]) and len(cells) > 1]           # rows that name the rows below them
        divided = self.resource and len(body) >= 20                                         # a long table of a supplement may go on on the next page, with its head again
        sizes = [Mm(size) for size in no_word_cut([header] + [cells for r, cells in enumerate(body, 1) if r not in heads], [total * s / sum(share) for s in share], self.draft, margins)]
        for r, cells in enumerate([header] + body):
            if len(cells) != len(header):
                raise SystemExit(f"table {key}: row {r} has {len(cells)} cells instead of {len(header)}")
            row = table.rows[r]
            child(row._tr.get_or_add_trPr(), "w:cantSplit")
            if r == 0:
                child(row._tr.get_or_add_trPr(), "w:tblHeader")
            if r in heads:
                row.cells[0].merge(row.cells[-1])
                cells = cells[:1]
            for c, text in enumerate(cells):
                cell = row.cells[c]
                cell.width = sum(sizes) if r in heads else sizes[c]
                p = cell.paragraphs[0]
                p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(1), 1.0
                if r == len(body):
                    p.paragraph_format.keep_with_next = bool(notes)
                else:
                    p.paragraph_format.keep_with_next = r < 6 or r > len(body) - 6 or r in heads or not divided
                p.alignment = {"r": WD_ALIGN_PARAGRAPH.RIGHT, "c": WD_ALIGN_PARAGRAPH.CENTER, "l": WD_ALIGN_PARAGRAPH.LEFT}[align[c]]
                self.inline(p, text, 9, bold=True if r == 0 else None)
                if r == 0:
                    rule(cell, top=8, bottom=4)
                if r == len(body):
                    rule(cell, bottom=8)
        for k, note in enumerate(notes):
            p = self.paragraph(spacing=1.0, after=12 if k == len(notes) - 1 else 0, size=9, keep=k < len(notes) - 1)
            p.paragraph_format.keep_together = True
            self.inline(p, note, 9)
        if not notes:
            self.paragraph(after=4, spacing=1.0)

    def listing(self, lines):
        """A fenced block in one framed cell, so that it does not split."""
        table = self.document.add_table(rows=1, cols=1)
        table.alignment, table.autofit = WD_TABLE_ALIGNMENT.CENTER, False
        cell = table.rows[0].cells[0]
        cell.width = Mm(TEXT_WIDTH)
        child(table.rows[0]._tr.get_or_add_trPr(), "w:cantSplit")
        rule(cell, top=6, bottom=6)
        for k, line in enumerate(lines):
            p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
            p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(2 if k == len(lines) - 1 else 0), 1.0
            indent = len(line) - len(line.lstrip(" "))
            p.paragraph_format.left_indent = Mm(2.2 * indent)
            self.inline(p, line.strip(), 9)
            p.add_run("\u2009")                                                           # Word centres a paragraph that holds only an equation
        self.paragraph(after=4, spacing=1.0)

    # -------------------------------------------------------------- document
    def resource_page(self):
        """An online resource names itself, the article, the journal, the authors and the corresponding author."""
        meta = self.metadata
        self.paragraph(f"**Online Resource {self.resource[0]}. {self.resource[1]}**", align=WD_ALIGN_PARAGRAPH.LEFT, after=8, spacing=1.15, size=12)
        self.paragraph(f"Supplementary information of the article \u201c{meta['title']}\u201d, {meta['journal']}", after=3, spacing=1.15)
        self.paragraph(", ".join(a["name"] for a in meta["authors"]), after=3, spacing=1.15)
        writer = next(a for a in meta["authors"] if any(line.startswith("Corresponding author") for line in a["lines"]))
        place = next(k for k, line in enumerate(writer["lines"]) if line.startswith("Corresponding author"))    # the affiliations come before it
        address = "; ".join(part for part in writer["lines"][place].split(": ")[1].split("; ") if "@" in part)
        self.paragraph(f"Corresponding author: {writer['name']}, {'; '.join(writer['lines'][:place])}. E-mail: {address}", after=12, spacing=1.15)
        core = self.document.core_properties
        core.title, core.author = f"Online Resource {self.resource[0]}. {self.resource[1]}", "; ".join(a["name"] for a in meta["authors"])
        core.last_modified_by, core.comments = meta["authors"][-1]["name"], ""

    def title_page(self):
        if self.resource:
            return self.resource_page()
        meta = self.metadata
        self.paragraph(f"**{meta['title']}**", align=WD_ALIGN_PARAGRAPH.LEFT, after=12, spacing=1.15, size=14)
        p = self.document.paragraphs[-1]
        for run in p.runs:
            run.font.size = Pt(14)
        for author in meta["authors"]:
            p = self.paragraph(after=2, spacing=1.15)
            set_font(p.add_run(author["name"]), bold=True)
            for line in author["lines"]:
                prefix, marker, identifier = line.partition("ORCID ")
                set_font(p.add_run("\n" + prefix + marker))
                if marker:
                    if not re.fullmatch(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", identifier):
                        raise ValueError(f"Invalid ORCID for {author['name']}")
                    add_link(p, f"https://orcid.org/{identifier}", label=identifier)
        core = self.document.core_properties
        core.title, core.author = meta["title"], "; ".join(a["name"] for a in meta["authors"])
        core.last_modified_by, core.comments, core.keywords = meta["authors"][-1]["name"], "", ", ".join(meta["keywords"])

    def write(self, path):
        self.scan()
        self.literal_entries, self.literal_pattern = self.literal_links()
        self.title_page()
        k, section = 0, ""
        while k < len(self.lines):
            line = self.lines[k].rstrip()
            if not line or line.startswith("<!--"):
                k += 1
            elif line.startswith("#"):
                level = len(line) - len(line.lstrip("#"))
                if level > 3:
                    raise SystemExit(f"too many levels of headings: {line}")
                section = line.lstrip("# ") if level == 1 else section
                heading = self.document.add_heading(level=level)
                self.inline(heading, line.lstrip("# "), {1: 12, 2: 11, 3: 10}[level], bold=True)
                k += 1
                if section == "Keywords":
                    self.paragraph(" · ".join(self.metadata["keywords"]))
                    self.paragraph("**Acknowledgements**", after=2, spacing=1.15).paragraph_format.space_before = Pt(12)      # the journal wants them on the title page
                    self.paragraph(self.metadata["acknowledgements"], after=12, spacing=1.15)
            elif line.startswith("$$"):
                found = re.fullmatch(r"\$\$(.+)\$\$\s*(?:\{#(eq:[\w-]+)\})?", line)
                self.equation(found[1].strip(), found[2])
                k += 1
            elif line.startswith("!["):
                found = re.fullmatch(r"!\[(.+)\]\(([^)]+)\)\{#(fig:[\w-]+)\s+width=(\d+)\}", line)
                self.figure(found[1], found[2], found[3], int(found[4]))
                k += 1
            elif line.startswith("Table:"):
                found = re.fullmatch(r"Table:\s*(.+?)\s*\{#(tbl:[\w-]+)(?:\s+widths=([\d.,]+))?\}", line)
                k += 1
                while not self.lines[k].strip():
                    k += 1
                rows, notes = [], []
                while k < len(self.lines) and self.lines[k].startswith("|"):
                    rows.append([c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", self.lines[k].strip())[1:-1]])
                    k += 1
                while k < len(self.lines) and self.lines[k].startswith("Note:"):
                    notes.append(self.lines[k][5:].strip())
                    k += 1
                self.table(found[1], found[2], rows, notes, [float(v) for v in found[3].split(",")] if found[3] else None)
            elif line.startswith("```"):
                k += 1
                block = []
                while not self.lines[k].startswith("```"):
                    block.append(self.lines[k])
                    k += 1
                k += 1
                self.listing(block)
            elif line.startswith("|"):                                                      # a table without caption, in an online resource
                rows = []
                while k < len(self.lines) and self.lines[k].startswith("|"):
                    rows.append([c.strip() for c in self.lines[k].strip()[1:-1].split("|")])
                    k += 1
                longest = [max(len(r[c]) for r in rows[:1] + rows[2:]) for c in range(len(rows[0]))]
                self.table(None, None, rows, [], [min(max(n, 18), 60) for n in longest])
            elif re.match(r"(\d+\.|-)\s", line):
                mark, text = line.split(" ", 1)
                while k + 1 < len(self.lines) and re.match(r"  \S", self.lines[k + 1]):
                    k += 1
                    text += " " + self.lines[k].strip()
                p = self.paragraph(after=3)
                p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Mm(7), Mm(-7)
                p.paragraph_format.tab_stops.add_tab_stop(Mm(7))
                self.inline(p, ("•" if mark == "-" else mark) + "\t" + text)
                k += 1
            else:
                block = [line]
                k += 1
                while k < len(self.lines) and self.lines[k].strip() and not re.match(r"#|\$\$|!\[|Table:|```|(\d+\.|-)\s", self.lines[k]):
                    block.append(self.lines[k].strip())
                    k += 1
                text = " ".join(block)
                following = next((n for n in self.lines[k:] if n.strip()), "")
                p = self.paragraph(text, keep=following.startswith("$$"))                     # keep introductory text with its equation
                if not self.resource and section == "Supplementary Information":
                    # Keep the descriptions together without a forced page break.
                    p.paragraph_format.keep_together = True
                    p.paragraph_format.keep_with_next = following.startswith("**Online Resource ")
                if section == "Use of language models":
                    p.paragraph_format.keep_together = True
                self.words[section] = self.words.get(section, 0) + len(re.sub(r"\$[^$]+\$", "x", text).split())
        if self.bibliography.used:
            self.document.add_heading("References", level=1)
        for index, key in enumerate(self.bibliography.used, 1):
            p = self.paragraph(spacing=1.15, after=3)
            p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Mm(7), Mm(-7)
            if not re.fullmatch(r"[A-Za-z0-9_]{1,36}", key):
                raise ValueError(f"invalid Word reference bookmark: {key}")
            child(p._p, "w:bookmarkStart", w_id=index, w_name="ref_" + key)
            self.inline_reference(p, self.bibliography.entry(key), self.bibliography.items[key])
            child(p._p, "w:bookmarkEnd", w_id=index)
        unresolved = re.findall(r"@(?:tbl|fig|eq):[\w-]+", self.document._element.xml)
        if unresolved:
            raise SystemExit(f"unresolved cross-references in Word output: {sorted(set(unresolved))}")
        self.document.save(path)
        return self.words

    def inline_reference(self, p, text, record):
        # Keep the printed DOI and access date. A publisher mirror can replace a stale redirect.
        doi = record.get("doi")
        address = ("https://doi.org/" + doi) if doi else record.get("url")
        if not address:
            set_font(p.add_run(text))
            return
        target = record.get("publisher_url", address)
        if not target.startswith("https://"):
            raise ValueError(f"expected a public HTTPS reference for {record['key']}")
        label, marker, date = text.rpartition(address)
        if not marker:
            raise ValueError(f"missing reference address: {address}")
        add_link(p, target, label=label + marker, underline=False)
        if date:
            set_font(p.add_run(date))


def resource_tables(numbers=(4, 5)):
    """table.<online resource>.<label> and figure.<online resource>.<label>: the number of every table and figure of Online Resources 4 and 5, for the text of the article;
    table.article.<label> and figure.article.<label>: those of the article, for the other texts."""
    found = {}
    for number, name, sign in (*((number, f"online_resource_{number}.md", "S") for number in numbers), ("article", "manuscript.md", "")):
        text = (HERE / name).read_text(encoding="utf-8") if (HERE / name).exists() else ""
        for kind, pattern in (("table", r"(?m)^Table:.*\{#tbl:([\w-]+)"), ("figure", r"(?m)^!\[.*\{#fig:([\w-]+)")):
            found.update({f"{kind}.{number}.{label}": f"{sign}{k}" for k, label in enumerate(re.findall(pattern, text), 1)})
    return found


def check(source, values, draft):
    """A comment ``<!-- holds: value = 0; value < 1; value > other value -->`` stands before a sentence whose words rest on results, and not only its numbers:
    the script stops if one of its conditions is not true."""
    number = lambda text: float(text.replace(",", "").replace("−", "-").lstrip("<+"))                                                       # noqa: E731
    for condition in (part.strip() for claim in re.findall(r"<!-- holds: (.*?) -->", source, flags=re.S) for part in claim.split(";")):
        key, sign, other = re.fullmatch(r"(.+?) ([=<>]) (.+)", condition, flags=re.S).groups()
        found, other = values.get(name(key)), values.get(name(other), other)
        if found is None:
            print(f"cannot be checked yet: {condition}")
            if not draft:
                raise SystemExit("a sentence of the text cannot be checked")
        elif not {"=": lambda: found == other, "<": lambda: number(found) < number(other), ">": lambda: number(found) > number(other)}[sign]():
            raise SystemExit(f"a sentence of the text no longer holds: {condition}; the value is {found}")


def with_values(source, path, draft):
    """Put the computed values in the text; a missing one stops the script, except in a draft."""
    values = {**(json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}), **resource_tables()}
    check(source, values, draft)
    source = re.sub(r"(?m)^(?:<!--.*?-->[ \t]*)+|[ \t]*<!--.*?-->", "", source, flags=re.S)
    wanted = {name(key) for key in re.findall(r"\{\{([^{}]+)\}\}", source)}
    if wanted - set(values):
        message = f"values without a result: {sorted(wanted - set(values))}"
        if not draft:
            raise SystemExit(message)
        print("DRAFT:", message)
    if set(values) - wanted:
        print("values not used:", len(set(values) - wanted))
    return re.sub(r"\{\{([^{}]+)\}\}", lambda found: str(values.get(name(found[1]), f"[{found[1]}]")), source)


def publication_protocol(source, number):
    """Condense four tool attributions only in the post-freeze logs of the publication copies."""
    if number == "2":
        heading = "## 10. Changes after freezing"
        edits = (
            ("Two other language models (OpenAI GPT and Google Gemini) read the programs at the request of the authors and ran their own tests.",
             "OpenAI GPT and Google Gemini independently tested the code."),
            ("OpenAI GPT read a draft of the article at the request of the authors.",
             "OpenAI GPT reviewed the draft."),
        )
    elif number == "3":
        heading = "## 9. Changes after the freeze"
        edits = (
            ("Two other language models (OpenAI GPT and Google Gemini) read the programs at the request of the authors.",
             "OpenAI GPT and Google Gemini reviewed the code."),
            ("OpenAI GPT and Google Gemini read a draft of the article, as reviewers would, at the request of the authors.",
             "OpenAI GPT and Google Gemini reviewed the draft."),
        )
    else:
        return source
    frozen, marker, notes = source.partition("\n" + heading + "\n")
    if not marker or source.count(marker) != 1:
        raise ValueError(f"Cannot identify post-freeze notes for Online Resource {number}")
    for original, shorter in edits:
        if notes.count(original) != 1:
            raise ValueError(f"Check the post-freeze attribution in Online Resource {number}: {original}")
        notes = notes.replace(original, shorter)
    return frozen + marker + notes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--source", default="manuscript.md", help="a file beside manuscript.md; an online resource starts with 'Resource: <number> <title>'")
    parser.add_argument("--resource", help="'<number> <title>': make an online resource of a plain Markdown file, whose first heading is replaced")
    parser.add_argument("--note", type=pathlib.Path, help="with --resource: a text printed between the names of the authors and the file, which is not changed")
    parser.add_argument("--draft", action="store_true")
    options = parser.parse_args()
    metadata = json.loads((HERE / "metadata.json").read_text(encoding="utf-8"))
    source = (HERE / options.source).read_text(encoding="utf-8")
    if options.resource:
        source = publication_protocol(source, options.resource.split()[0])
        note = commas(with_values(options.note.read_text(encoding="utf-8"), HERE / "values.json", options.draft)) if options.note else ""
        source = f"Resource: {options.resource}\n{note}\n" + re.sub(r"^#(#+ )", r"\1", re.sub(r"\A# .*\n", "", source), flags=re.M)
    else:
        source = commas(with_values(source, HERE / "values.json", options.draft))
    source = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "\u00a0", source)                              # 39 730 stays in one line
    source = re.sub(r"(?<=\d) (?=(?:%|km|mm|m|s|GB|MB|days?|years?)(?![\w-]))", "\u00a0", source)   # and so does a number with its unit
    source = source.replace(" ± ", "\u00a0±\u00a0")                                                # and a value with its error
    source = re.sub(r"(\$[^$\n]{1,12}\$) ([=≥]) (?=\d)", "\\1\u00a0\\2\u00a0", source)                 # and "d = 1.6"
    builder = Builder(source, metadata, Bibliography(HERE / "references.json"), HERE / "figures")
    builder.draft = options.draft
    options.out.parent.mkdir(parents=True, exist_ok=True)
    words = builder.write(options.out)
    abstract = words.get("Abstract", 0)
    if builder.resource:
        print("words by section:", words, "total", sum(words.values()))
        return
    if not 150 <= abstract <= 250:
        print(f"WARNING: the abstract has {abstract} words; the journal asks for 150 to 250")
    if not 4 <= len(metadata["keywords"]) <= 6:
        print("WARNING: the journal asks for 4 to 6 keywords")
    print("words by section:", words, "total", sum(words.values()))
    print("references:", len(builder.bibliography.used), "never cited:", sorted(set(builder.bibliography.items) - set(builder.bibliography.used)))


if __name__ == "__main__":
    main()
