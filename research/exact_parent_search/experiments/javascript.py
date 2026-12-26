"""Inputs of the JavaScript measurements, and the runs in Node and in a browser (question Q7 of the protocol).

    python javascript.py export  --out <folder>        one binary file per catalogue, with the exact parents found by Python
    python javascript.py node    --inputs <folder> --out <folder>
    python javascript.py browser --inputs <folder> --out <folder> --program <msedge.exe or chrome.exe>

File layout, little endian: length of the header (uint32), header in JSON padded with spaces so that the arrays start at a
multiple of 8 bytes, then time (microseconds), latitude, longitude and magnitude as float64 and the parent as float64.
The browser page reads the same files; it is copied next to them with its scripts, so that only that folder has to be served.
Each catalogue and method is one process of Node, or one page of a browser without a window, which has an empty profile and reaches
nothing but this computer; the repetitions follow one another there. A disturbed run is made again as in ``execute.py``.
"""
import argparse
import contextlib
import http.server
import json
import pathlib
import queue
import shutil
import struct
import subprocess
import tempfile
import threading

import numpy as np
import psutil

from common import HERE, PACKAGE, Watch, disturbed, environment, keep_awake, label, load, source_hashes, take, wait_until_idle, write_json
from exact_parent import find_parents

FLOOR_M, ATTEMPTS = 10.0, 3
CATALOGUES = {"ssn-m35": None, "scsn-hs2011-m2": ("scsn-hs2011", 2.0), "scsn-hs2011": None, "comcat-global": None, "scsn-gc2025": None}


def export(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for source in (HERE / "browser.html", HERE / "measure.js", PACKAGE / "js" / "exact-parent.js"):
        shutil.copy(source, folder / source.name)
    for name, cut in CATALOGUES.items():
        catalogue = load(cut[0] if cut else name)
        if cut:
            catalogue = take(catalogue, catalogue[3] >= cut[1] - 1e-9)
        parent = find_parents(*catalogue, r_min=FLOOR_M, threads=12).parent
        header = json.dumps({"name": name, "label": label(cut[0] if cut else name), "events": len(parent), "d": 1.6, "w": 1.0,
                             "rMin": FLOOR_M, "tick": 1e-6}).encode()
        header += b" " * (-(4 + len(header)) % 8)
        t = catalogue[0] - catalogue[0][0]
        columns = [np.asarray(c, dtype="<f8").tobytes() for c in (t, *catalogue[1:4], parent)]
        (folder / f"{name}.bin").write_bytes(struct.pack("<I", len(header)) + header + b"".join(columns))
        print(name, len(parent), flush=True)


def node(inputs, name, method, repetitions):
    return subprocess.run(["node", str(HERE / "cell.cjs"), str(inputs / f"{name}.bin"), method, str(repetitions)],
                          capture_output=True, text=True, check=True).stdout


@contextlib.contextmanager
def browser(inputs, program):
    """A function like ``node``: the page, served from here, sends its text back to this process."""
    answers = queue.Queue()

    class Folder(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args):
            super().__init__(*args, directory=str(inputs))

        def do_POST(self):
            answers.put(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))
            self.send_response(204)
            self.end_headers()

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Folder)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def page(_, name, method, repetitions):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            profile = f"--user-data-dir={folder}"
            subprocess.Popen([program, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                              "--disable-background-networking", "--disable-component-update", "--disable-sync",
                              "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1", profile,
                              f"http://127.0.0.1:{server.server_port}/browser.html?name={name}&method={method}&repetitions={repetitions}"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                text = answers.get(timeout=7200)
            finally:                                          # Edge starts itself again: found by its profile, not by the first process
                opened = [p for p in psutil.process_iter(["cmdline"]) if profile in (p.info["cmdline"] or [])]
                for one in opened[:]:
                    with contextlib.suppress(psutil.Error):
                        opened += one.children(recursive=True)
                for one in opened:
                    with contextlib.suppress(psutil.Error):
                        one.kill()
                psutil.wait_procs(opened, timeout=20)
        if not text.startswith("{"):
            raise SystemExit(f"{name} in the browser: {text}")
        return text
    try:
        yield page
    finally:
        server.shutdown()


def measure(kind, run, inputs, out, idle, version):
    for name in CATALOGUES:
        digests = set()
        for method, repetitions in (("index", 5), ("definition", 1)):
            if method == "definition" and name not in ("ssn-m35", "scsn-hs2011-m2"):
                continue
            path = out / f"{kind}-{name}-{method}.json"
            if path.exists():                                 # finished in an earlier call
                digests.add(json.loads(path.read_text(encoding="utf-8"))["digest"])
                continue
            body = None
            for number in range(1, ATTEMPTS + 1):
                load_before, watch = wait_until_idle(idle)[0], Watch()
                text = run(inputs, name, method, repetitions)
                seen = {**json.loads(text), **watch.read(child_threads=1), "load_before_percent": load_before}
                if body is None or (seen["suspended_s"], seen["others_percent"]) < (body["suspended_s"], body["others_percent"]):
                    body = seen
                body["attempts"] = number
                if not disturbed(body):
                    break
            body.update(environment={**environment(), **version}, sources=source_hashes())
            write_json(path, body)
            print(kind, name, method, body["seconds"], "parents that differ from Python:", body["different_from_python"], body["digest"], flush=True)
            digests.add(body["digest"])
        if len(digests) > 1:
            raise SystemExit(f"{name}: in {kind}, the JavaScript index differs from its own definition. Stop: question Q7 of the protocol")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("export", "node", "browser"))
    parser.add_argument("--inputs", type=pathlib.Path)
    parser.add_argument("--program")
    parser.add_argument("--idle", type=float, default=5.0)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    o = parser.parse_args()
    keep_awake()
    if o.action == "export":
        export(o.out)
    elif o.action == "node":
        measure("node", node, o.inputs, o.out, o.idle, {"node": subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()})
    else:
        with browser(o.inputs, o.program) as page:
            measure("browser", page, o.inputs, o.out, o.idle, {})


if __name__ == "__main__":
    main()
