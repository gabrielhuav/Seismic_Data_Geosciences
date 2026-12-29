"""Everything of the article from the result files, in one command:

    python build_all.py [--out FOLDER] [--draft] [--no-pdf] [--only values figures tables word pdf] [--demonstration FILE]

values: values.json, every number of the text; figures: the figures and the artwork of the submission; tables: the text of Online Resources 4 and 5;
word: the manuscript and the five online resources in ../out; pdf: their PDF, with Microsoft Word on Windows. Nothing is measured or fitted here. With
``--draft`` a value that does not exist yet stays in the text as {{name}} and parts without results are left out. The numbers of the example of the web
observatory come from tests/expected_parents.json, written by tests/expected_parents.py; ``--demonstration`` names another copy of that file."""
import argparse
import pathlib
import subprocess
import sys
import time

BUILD = pathlib.Path(__file__).resolve().parent
ARTICLE, RESEARCH = BUILD.parent, BUILD.parents[2] / "research"
EXACT, MODEL, OUT, FIGURES = RESEARCH / "exact_parent_search", RESEARCH / "triggering_limits", ARTICLE / "out", ARTICLE / "figures"
RESOURCES = {1: ("online_resource_1.md", None), 2: (EXACT / "PROTOCOL.md", "2 Protocol of the exact search"),
             3: (MODEL / "PROTOCOL.md", "3 Protocol of the study of limits in the triggering model"), 4: ("online_resource_4.md", None), 5: ("online_resource_5.md", None)}


def steps(draft, demonstration, OUT):
    python = lambda name, *rest: [sys.executable, "-B", "-X", "utf8", str(BUILD / name), *map(str, rest)]                                  # noqa: E731
    results = EXACT / "results"
    yield "values", python("collect_values.py", "--results", results, "--registry", EXACT / "data" / "CATALOGS.json", "--model", MODEL, "--out", ARTICLE / "values.json",
                           *(["--demonstration", demonstration] if demonstration.exists() or not draft else []), *(["--draft"] if draft else [])), True
    yield "figures", python("model_figures.py", MODEL / "experiments", MODEL / "results", FIGURES), True
    yield "figures", python("collect_figures.py", "--exact", EXACT, "--out", FIGURES), (results / "figures").exists()
    yield "figures", python("observatory_figure.py", "--captures", FIGURES / "captures", "--out", FIGURES), True
    yield "figures", python("collect_figures.py", "--artwork", ARTICLE / "manuscript.md", "--out", FIGURES), (results / "figures").exists()
    yield "tables", python("make_tables.py", "--audit", results / "audit", "--decisions", results / "decisions" / "decisions.json", "--text", ARTICLE / "online_resource_4_text.md", "--out", ARTICLE / "online_resource_4.md"), \
        (results / "audit").exists()
    yield "tables", python("model_tables.py", "--model", MODEL, "--out", ARTICLE / "online_resource_5.md", *(["--draft"] if draft else [])), True
    files = {"manuscript": python("build_docx.py", "--out", OUT / "manuscript.docx", *(["--draft"] if draft else []))}
    for number, (source, title) in RESOURCES.items():
        if draft and not (ARTICLE / source).exists():
            continue
        frozen = ["--resource", title, "--note", ARTICLE / f"online_resource_{number}_note.md"] if title else []                   # a protocol is printed as it was frozen
        files[f"ESM_{number}"] = python("build_docx.py", "--out", OUT / f"ESM_{number}.docx", "--source", source, *frozen, *(["--draft"] if draft else []))
    for command in files.values():
        yield "word", command, True
    for name in files:
        yield "pdf", ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(BUILD / "export_pdf.ps1"), "-Docx", str(OUT / f"{name}.docx"),
                      "-Pdf", str(OUT / f"{name}.pdf")], True
        yield "pdf", python("sharpen_pdf.py", "--docx", OUT / f"{name}.docx", "--pdf", OUT / f"{name}.pdf"), True                   # Word prints its pictures at 200 dots per inch


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--no-pdf", action="store_true")
    parser.add_argument("--only", nargs="*", choices=("values", "figures", "tables", "word", "pdf"))
    parser.add_argument("--demonstration", type=pathlib.Path, default=BUILD.parents[2] / "tests" / "expected_parents.json")
    parser.add_argument("--out", type=pathlib.Path, default=OUT, help="folder of the Word and PDF files")
    options = parser.parse_args()
    options.out.mkdir(parents=True, exist_ok=True)
    for part, command, ready in steps(options.draft, options.demonstration.resolve(), options.out.resolve()):
        if (options.only and part not in options.only) or (part == "pdf" and options.no_pdf):
            continue
        label = " ".join(pathlib.Path(word).name if ("/" in word or "\\" in word) else word for word in command[4:])
        if not ready:
            if not options.draft:
                raise SystemExit(f"no results for: {label}")
            print("left out:", label)
            continue
        begin = time.perf_counter()
        done = subprocess.run(command, cwd=BUILD, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        print(f"{part:8s} {time.perf_counter() - begin:6.1f} s  {label}\n" + "".join(f"         {line}\n" for line in (done.stdout + done.stderr).strip().splitlines()[-6:]), end="", flush=True)
        if done.returncode:
            raise SystemExit(done.returncode)


if __name__ == "__main__":
    main()
