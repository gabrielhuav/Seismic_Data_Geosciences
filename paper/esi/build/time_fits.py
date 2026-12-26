"""Time of the complete fits of the triggering model on an idle computer, with the sealed programs of research/triggering_limits.

    python time_fits.py --model <triggering_limits> [--out <file>] [--repetitions 3] [--only scsn-hs2011 ...]

The results of run.py were computed while other programs used the computer, which does not change them but makes their times useless. Every fit is repeated
here as run.py makes the first one of each catalogue: the same background and start, from the arrays in memory to law, background and origins. The program
waits until the processor and the graphics card are free, and stops if a background share differs from the one of the result files."""
import argparse
import json
import pathlib
import statistics
import subprocess
import sys
import time

import psutil


def card_load():
    text = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
    return float(text.split()[0])


def wait(limit, patience):
    begin = time.monotonic()
    while True:
        loads = psutil.cpu_percent(1.0), card_load()
        if max(loads) < limit:
            return loads
        if time.monotonic() - begin > patience:
            raise SystemExit(f"the computer was busy for {patience:.0f} s: processor {loads[0]} %, card {loads[1]} %")
        time.sleep(4)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path)
    parser.add_argument("--repetitions", type=int, default=3)
    parser.add_argument("--only", nargs="*")
    parser.add_argument("--idle", type=float, default=8.0)
    parser.add_argument("--patience", type=float, default=14_400.0)
    options = parser.parse_args()
    sys.path.insert(0, str(options.model / "experiments"))
    import common
    results = options.model / "results"
    out = options.out or results / "timing.json"
    rows = json.loads(out.read_text(encoding="utf-8"))["fits"] if out.exists() else {}
    largest = next((results / "largest").glob("*.json"))
    jobs = [(results / "limits" / f"{name}-{common.main_of(floors)}" / "complete.json", options.repetitions) for name, floors in common.EXTERNAL.items()]
    for path, repetitions in [*jobs, (largest, 1)]:
        known = json.loads(path.read_text(encoding="utf-8"))
        name, floor = known["catalogue"], known["smallest_magnitude"]
        key = f"{name}-{floor}"
        if key in rows or (options.only and name not in options.only):
            continue
        times = []
        for _ in range(repetitions):
            events = common.load(name, floor)
            loads = wait(options.idle, options.patience)
            begin, used = time.perf_counter(), psutil.cpu_times()
            events = common.smoothed(events, common.chosen(name, results))
            card = common.on_card(events)
            result = common.fit(card, events)
            seconds = time.perf_counter() - begin
            card.close()
            now, mine = psutil.cpu_times(), psutil.Process().cpu_times()
            share = float(result["share"].mean())
            if abs(share - known["background_share"]) > 2e-6:
                raise SystemExit(f"{key}: share {share}, not {known['background_share']}")
            times.append({"seconds": seconds, "fit_seconds": result["seconds"], "passes": result["passes"], "load_before_percent": loads,
                          "processor_percent": 100 * (1 - (now.idle - used.idle) / (seconds * psutil.cpu_count())), "own_processor_s": mine.user + mine.system})
        rows[key] = {"catalogue": name, "smallest_magnitude": floor, "events": len(events.m), "seconds": statistics.median(row["seconds"] for row in times), "runs": times}
        common.write_json(out, {"fits": rows, **common.stamp()})
        print(key, len(events.m), "events:", [round(row["seconds"], 1) for row in times], "s", flush=True)


if __name__ == "__main__":
    main()
