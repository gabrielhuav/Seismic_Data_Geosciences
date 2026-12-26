"""A small subset of LaTeX mathematics as native, editable Word equations (Office Math)."""
import re

from lxml import etree

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
FONT = "Cambria Math"

SYMBOLS = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "eta": "η", "theta": "θ", "kappa": "κ", "lambda": "λ", "mu": "μ", "pi": "π",
    "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ", "varphi": "φ", "omega": "ω", "Delta": "Δ", "Lambda": "Λ", "Sigma": "Σ", "Phi": "Φ",
    "le": "≤", "ge": "≥", "ne": "≠", "lt": "<", "gt": ">", "approx": "≈", "sim": "∼", "times": "×", "cdot": "·", "in": "∈", "notin": "∉",
    "infty": "∞", "to": "→", "ldots": "…", "cdots": "⋯", "pm": "±", "mid": "∣", "cup": "∪", "cap": "∩", "subset": "⊂", "emptyset": "∅",
    "lfloor": "⌊", "rfloor": "⌋", "lceil": "⌈", "rceil": "⌉", "langle": "⟨", "rangle": "⟩", "ell": "ℓ", "forall": "∀", "exists": "∃",
    "leftarrow": "←", "wedge": "∧", "vee": "∨", "prec": "≺", "quad": "\u2003", ",": "\u2009", ";": "\u2005", " ": " ", "{": "{", "}": "}", "%": "%", "|": "‖"}
FUNCTIONS = ("log", "ln", "exp", "min", "max", "sin", "cos", "arcsin", "arccos", "lim", "sup", "inf", "fl", "cell")
UNDER = ("min", "max", "lim", "sup", "inf")
TOKEN = re.compile(r"\\([A-Za-z]+|.)|(\d+(?:\.\d+)?)|(\S)|\s+")


def m(tag, *children, **attributes):
    element = etree.Element(f"{{{M}}}{tag}")
    for name, value in attributes.items():
        element.set(f"{{{M}}}{name}", str(value))
    element.extend(children)
    return element


def run(text, upright=False, bold=False, size=None):
    style = "p" if upright else "i"
    if bold:
        style = "b" if upright else "bi"
    r = m("r", m("rPr", m("sty", val=style)))
    properties = etree.SubElement(r, f"{{{W}}}rPr")
    fonts = etree.SubElement(properties, f"{{{W}}}rFonts")
    for name in ("ascii", "hAnsi", "cs"):
        fonts.set(f"{{{W}}}{name}", FONT)
    if size:
        for name in ("sz", "szCs"):
            etree.SubElement(properties, f"{{{W}}}{name}").set(f"{{{W}}}val", str(size))
    t = m("t")
    t.text = text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)
    return r


class Parser:
    def __init__(self, source, size, display):
        self.tokens = [(a or b or c, "command" if a else "number" if b else "character") for a, b, c in TOKEN.findall(source) if a or b or c]
        self.at, self.source, self.size, self.display = 0, source, size, display
        self.operand = False                                                               # the last item can multiply what follows

    def peek(self):
        return self.tokens[self.at] if self.at < len(self.tokens) else (None, None)

    def take(self):
        token = self.peek()
        if token[0] is None:
            raise ValueError(f"unexpected end of {self.source!r}")
        self.at += 1
        return token

    def expect(self, text):
        if self.take()[0] != text:
            raise ValueError(f"expected {text!r} in {self.source!r}")

    def group(self):
        """One argument: a braced sequence or a single item."""
        if self.peek() == ("{", "character"):
            self.take()
            body = self.sequence(("}", "character"))
            self.take()
            return body
        return self.item()

    def raw_group(self):
        """Text of a braced argument, spaces included."""
        depth, text = 0, []
        self.expect("{")
        while True:
            token, kind = self.take()
            if token == "}" and kind == "character" and depth == 0:
                return "".join(text)
            depth += (token == "{") - (token == "}")
            text.append(("\\" + token) if kind == "command" and token != " " else token)

    def sequence(self, stop):
        body = []
        while self.peek() != stop:
            if self.peek()[0] is None:
                raise ValueError(f"unbalanced {self.source!r}")
            body += self.scripted()
        return body

    def scripts(self):
        found = {}
        while self.peek() in (("_", "character"), ("^", "character")):
            mark = self.take()[0]
            found[mark] = self.group()
        return found

    def scripted(self):
        """An item with its subscript and superscript."""
        name, after_operand = self.peek(), self.operand
        word = name[1] == "command" and name[0] in FUNCTIONS
        base = self.item()
        if word and after_operand:
            base.insert(0, run("\u2009", True, size=self.size))
        scripts = self.scripts()
        self.operand = name[1] == "number" or name[0] in (")", "]", "}") or (name[1] == "character" and name[0].isalpha()) or (
            name[1] == "command" and SYMBOLS.get(name[0], "").isalpha())
        gap = [run("\u2009", True, size=self.size)] if word and self.peek()[0] not in ("(", "[", ")", None) else []
        if not scripts:
            return base + gap
        if self.display and word and name[0] in UNDER and "^" not in scripts:
            return [m("limLow", m("e", *base), m("lim", *scripts["_"]))] + gap
        if len(scripts) == 2:
            return [m("sSubSup", m("e", *base), m("sub", *scripts["_"]), m("sup", *scripts["^"]))] + gap
        kind, slot = ("sSub", "sub") if "_" in scripts else ("sSup", "sup")
        return [m(kind, m("e", *base), m(slot, *next(iter(scripts.values()))))] + gap

    def item(self):
        token, kind = self.take()
        if kind == "number":
            return [run(token, True, size=self.size)]
        if kind == "character":
            if token == "{":
                self.at -= 1
                return self.group()
            token = {"-": "−", "*": "∗", "'": "′"}.get(token, token)
            return [run(token, not token.isalpha(), size=self.size)]
        if token == "frac":
            top = self.group()
            return [m("f", m("num", *top), m("den", *self.group()))]
        if token == "sqrt":
            return [m("rad", m("radPr", m("degHide", val=1)), m("deg"), m("e", *self.group()))]
        if token in ("hat", "bar", "tilde"):
            mark = {"hat": "\u0302", "bar": "\u0305", "tilde": "\u0303"}[token]
            return [m("acc", m("accPr", m("chr", val=mark)), m("e", *self.group()))]
        if token in ("mathrm", "text", "operatorname"):
            return [run(self.raw_group(), True, size=self.size)]
        if token == "mathbf":
            return [run(self.raw_group(), True, True, size=self.size)]
        if token == "left":
            opening = self.delimiter()
            body = self.sequence(("right", "command"))
            self.take()
            return [m("d", m("dPr", m("begChr", val=opening), m("endChr", val=self.delimiter()), m("grow", val=1)), m("e", *body))]
        if token in ("sum", "int"):
            scripts = self.scripts()
            return [m("nary", m("naryPr", m("chr", val="∑" if token == "sum" else "∫"), m("limLoc", val="undOvr" if token == "sum" else "subSup"),
                                m("supHide", val=int("^" not in scripts))),
                      m("sub", *scripts.get("_", [])), m("sup", *scripts.get("^", [])), m("e", *self.scripted()))]
        if token in FUNCTIONS:
            return [run(token, True, size=self.size)]
        if token in SYMBOLS:
            text = SYMBOLS[token]
            return [run(text, not text.isalpha() or text.isupper(), size=self.size)]
        raise ValueError(f"unknown command \\{token} in {self.source!r}")

    def delimiter(self):
        token, kind = self.take()
        return "" if token == "." else SYMBOLS[token] if kind == "command" else token


def math(source, size=None, display=False):
    """``m:oMath`` element of a LaTeX expression; limits go below their operator only in displayed equations."""
    parser = Parser(source, size, display)
    body = []
    while parser.peek()[0] is not None:
        body += parser.scripted()
    return m("oMath", *body)


def display(source, number=None, size=None):
    """Displayed equation; the number goes to the right margin with Word's own numbering of equations (``#``)."""
    equation = math(source, size, display=True)
    if number:
        body = list(equation) + [run("#", True, size=size), m("d", m("dPr"), m("e", run(str(number), True, size=size)))]
        equation = m("oMath", m("eqArr", m("eqArrPr", m("maxDist", val=1)), m("e", *body)))
    return m("oMathPara", equation)


def plain(source):
    """Text of the expression, for word counts and searches."""
    return "".join(t.text for t in math(source).iter(f"{{{M}}}t"))
