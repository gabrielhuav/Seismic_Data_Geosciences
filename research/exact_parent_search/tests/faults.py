"""Test of the tests: put one fault at a time in a copy of the package and see whether the tests notice it.

    python faults.py --out <folder> [--workers 6] [--only T05 S01 ...]

faults.json lists the faults: the file, what the fault does and the replacement of text that introduces it. Those with a reason under
``harmless`` cannot change a parent, or only in the case that the reason names, and should go unnoticed; any other fault that goes
unnoticed is a gap in the tests, except those of card.py on a computer without a graphics card, where its tests are skipped. Every worker
has its own copy, where the tests must pass without a fault. With six workers the whole list takes some hours.
"""
import argparse
import ctypes
import json
import os
import pathlib
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
PACKAGE = HERE.parent
SMALL = ["tests.test_small_cases", "tests.test_results"]
CELL, CARD = ["tests.test_cell"], ["tests.test_card"]
ENGINE = [f"tests.test_engine.{name}" for name in ("Identity", "Bounds", "Input", "Clusters", "Rules")]          # the slowest one last
SCRIPTS = ("summarise.py", "decide.py", "execute.py", "common.py", "tune.py", "plans.py", "freeze.py", "javascript.py")
FEWER = {**dict.fromkeys(SCRIPTS, SMALL[1:]), "cell.py": CELL, "card.py": CARD, "rules.py": SMALL + ENGINE[::-1],     # the tests that use a file
         **dict.fromkeys(("audit.py", "published_counts.py", "clusters.py"), SMALL + ENGINE[3:4])}
# compiled functions that contain code of each file: Numba does not notice a change in a function that another one calls
USERS = {"arithmetic.py": ("arithmetic.", "tree.", "scan.", "structures.", "rules."), "tree.py": ("tree.", "structures."), "scan.py": ("scan.",),
         "structures.py": ("structures.",), "rules.py": ("rules.",), "clusters.py": ("clusters.",)}
LIMIT_S = 1500                                                                        # a program that does not end is noticed too


def replaced(text, edits):
    for old, new, *which in edits:                                                    # which: the k-th occurrence, else the only one
        places = [m.start() for m in re.finditer(re.escape(old), text)]
        if not which and len(places) != 1:
            raise SystemExit(f"{len(places)} places for {old!r}")
        at = places[which[0] if which else 0]
        text = text[:at] + new + text[at + len(old):]
    return text


class Copy:
    def __init__(self, folder):
        self.folder, self.package = folder, folder / "research" / "exact_parent_search"
        shutil.copytree(PACKAGE, self.package, ignore=shutil.ignore_patterns("__pycache__", "results", "FREEZE.json"))
        if (PACKAGE / "results" / "development").exists():
            shutil.copytree(PACKAGE / "results" / "development", self.package / "results" / "development")
        path = self.package / "experiments" / "common.py"                             # the compiled code of this copy goes to its own folder
        path.write_text(re.sub(r'os\.environ\["NUMBA_CACHE_DIR"\] = .*', 'os.environ["NUMBA_CACHE_DIR"] = os.environ["COMPILED"]',
                               path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")

    def run(self, command, compiled):
        env = {**os.environ, "COMPILED": str(compiled), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
        try:
            done = subprocess.run(command, cwd=self.package, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=LIMIT_S)
        except subprocess.TimeoutExpired:
            return 1, f"no end after {LIMIT_S} s"
        return done.returncode, done.stdout + done.stderr

    def tests(self, names, compiled="clean"):
        return self.run([sys.executable, "-B", "-m", "unittest", "-f", "-v", *names], self.folder / compiled)

    def scripts(self):
        for name in ("test_small_cases.cjs", "test_engine.cjs"):
            code, output = self.run(["node", f"tests/{name}"], self.folder / "clean")
            if code:
                break
        return code, output

    def trial(self, fault):
        path = self.package / fault["file"]
        original, compiled = path.read_bytes(), self.folder / "changed"
        try:
            path.write_text(replaced(original.decode("utf-8"), fault["edits"]), encoding="utf-8", newline="\n")
            if path.suffix == ".js":
                return self.scripts()
            if compiled.exists():
                shutil.rmtree(compiled)
            shutil.copytree(self.folder / "clean", compiled)
            for stored in compiled.rglob("*.nb?"):
                if stored.name.startswith(USERS.get(path.name, ("none",))):
                    stored.unlink()
            return self.tests(FEWER.get(path.name, SMALL + ENGINE), "changed")
        finally:
            path.write_bytes(original)


def work(folder, faults, rows, lock, out):
    copy = Copy(folder)
    for name, (code, output) in (("Python", copy.tests(SMALL + CELL + CARD + ENGINE)), ("JavaScript", copy.scripts())):
        if code:
            raise SystemExit(f"the {name} tests fail without a fault:\n{output[-3000:]}")
    print(folder.name, "passes without a fault", flush=True)
    while True:
        try:
            fault = faults.get_nowait()
        except queue.Empty:
            return
        begin = time.perf_counter()
        code, output = copy.trial(fault)
        if re.search("TypingError|LoweringError|SyntaxError|IndentationError", output):
            print(f"{fault['id']} is not a program:\n{output[-3000:]}", flush=True)                      # its row is missing: main() ends with an error
            continue
        by = re.search(r"^(?:FAIL|ERROR): (\S+)", output, re.M)
        row = {key: fault[key] for key in ("id", "file", "what", "harmless") if key in fault}
        row.update(noticed=bool(code), by=by.group(1) if by else output.strip()[-200:] if code else None, seconds=round(time.perf_counter() - begin))
        with lock:
            rows.append(row)
            out.write_text(json.dumps(sorted(rows, key=lambda r: r["id"]), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(len(rows), row["id"], row["by"] if code else "UNNOTICED" if "harmless" not in fault else "unnoticed, harmless", row["seconds"], flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--only", nargs="*")
    options = parser.parse_args()
    if sys.platform == "win32":                                                       # hours without input: do not suspend the computer
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    wanted = [f for f in json.loads((HERE / "faults.json").read_text(encoding="utf-8")) if not options.only or f["id"] in options.only]
    faults, rows, lock = queue.Queue(), [], threading.Lock()
    for fault in sorted(wanted, key=lambda f: "harmless" not in f):                   # the harmless ones run every test: first, side by side
        faults.put(fault)
    options.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="faults-", ignore_cleanup_errors=True) as folder:
        threads = [threading.Thread(target=work, args=(pathlib.Path(folder) / f"copy{k}", faults, rows, lock, options.out / "faults.json"))
                   for k in range(options.workers)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    gaps = [row["id"] for row in rows if not row["noticed"] and "harmless" not in row]
    changed = [row["id"] for row in rows if row["noticed"] and "harmless" in row]
    print(len(rows), "faults,", sum(row["noticed"] for row in rows), "noticed; unnoticed without a reason:", gaps, "; noticed although harmless:", changed)
    sys.exit(len(rows) != len(wanted) or bool(gaps))


if __name__ == "__main__":
    main()
