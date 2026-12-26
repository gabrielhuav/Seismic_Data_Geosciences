"""Run the cells of a plan, each in a fresh process, one at a time and only while the computer is otherwise idle.

    python execute.py plan.json --out <folder>

A plan is a list of {"id", "cell", "repetitions", "reference"}. Repetition k of every cell runs before repetition k + 1 of any:
first the references, then the others in an order shuffled with a fixed seed. Finished results are kept, so an interrupted plan can
be resumed. A measurement is repeated, up to three runs in all, if the computer was suspended or if, in a run of a
second or more, other programs used on average more than 5 per cent of it; the least disturbed run is kept. The plan stops at the first result that differs from its
reference or that has none to be compared with (question Q1 of the protocol).
"""
import argparse
import json
import pathlib
import subprocess
import sys

import numpy as np

from common import disturbed, keep_awake, wait_until_idle, write_json

HERE = pathlib.Path(__file__).resolve().parent
ATTEMPTS = 3


def verify(item, body):
    if item.get("reference") or item["cell"]["method"] == "numpy-rows":                 # its formula of the distance is another one
        return
    if body.get("different_parents", 1) or body.get("different_eta", 1):
        raise SystemExit(f"{item['id']}: different from the reference, or no reference to compare with. Stop: question Q1 of the protocol")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=pathlib.Path)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--idle", type=float, default=5.0)
    parser.add_argument("--patience", type=float, default=3600.0)
    options = parser.parse_args()
    keep_awake()
    plan = json.loads(options.plan.read_text(encoding="utf-8"))
    options.out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for step in range(max(item["repetitions"] for item in plan)):
        batch = [(item, step) for item in plan if step < item["repetitions"]]
        first = [job for job in batch if job[0].get("reference")]                       # references before their comparisons
        rest = [job for job in batch if not job[0].get("reference")]
        jobs += first + [rest[k] for k in np.random.default_rng(100 + step).permutation(len(rest))]
    failed = 0
    for position, (item, step) in enumerate(jobs):
        result = options.out / f"{item['id']}.r{step}.json"
        if result.exists():
            verify(item, json.loads(result.read_text(encoding="utf-8")))
            continue
        attempt = result.with_suffix(".attempt")
        command = [sys.executable, "-X", "utf8", str(HERE / "cell.py"), json.dumps(item["cell"]), str(attempt)]
        body, error = None, None
        for number in range(1, ATTEMPTS + 1):
            load, waited = wait_until_idle(options.idle, options.patience)
            done = subprocess.run(command + (["--reference"] if item.get("reference") else []), capture_output=True, text=True,
                                  encoding="utf-8", errors="replace")
            if done.returncode:
                error = done.stdout + done.stderr
                break
            seen = {**json.loads(attempt.read_text(encoding="utf-8")), "load_before_percent": load, "waited_s": round(waited, 1), "attempts": number}
            verify(item, seen)                                                          # a run that differs stays on disk
            attempt.unlink()
            if body is None or (seen["suspended_s"], seen["others_percent"]) < (body["suspended_s"], body["others_percent"]):
                body = seen
            body["attempts"] = number
            if not disturbed(body):
                break
        if error is not None:
            failed += 1
            result.with_suffix(".error.txt").write_text(error, encoding="utf-8")
            print(f"[{position + 1}/{len(jobs)}] {item['id']} FAILED", flush=True)
            continue
        write_json(result, body)
        print(f"[{position + 1}/{len(jobs)}] {item['id']} r{step} {body['info']['total_s']:.3f} s "
              f"different {body.get('different_parents', '-')}/{body.get('different_eta', '-')} others {body['others_percent']} %", flush=True)
    print("failed:", failed, flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
