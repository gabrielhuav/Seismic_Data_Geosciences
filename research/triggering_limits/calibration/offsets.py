"""Is the loss of the law that ends at 300 days an offset common to the draws of a setting, or scatter?   python offsets.py --draws DIR --out FILE.json

Written after the draws, outside the seal. The autocorrelation of 20 gains around their own mean mixes a trend of the expected gain with dependence between blocks. The 20 draws of a setting
share the expected gain of each block, so that their mean profile can be taken away: what is left measures dependence and the differences between draws. The program also compares the rise of
the background share by the limit in the draws with that of the observed catalogue."""
import argparse
import json
import pathlib

import numpy as np

import summary


def lagged(rows):
    """Correlation at one block of deviations from zero, pooled over the rows."""
    return float((rows[:, 1:] * rows[:, :-1]).sum() / (rows * rows).sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draws", type=pathlib.Path, required=True)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options, result = parser.parse_args(), {}
    for name in summary.NAMES:
        for law in summary.LAWS:
            bodies = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(options.draws.glob(f"{name}, {law}, *.json"))]
            gains = np.array([summary.series(body, summary.PRIMARY)["G"] for body in bodies])
            totals, spread = gains.sum(1), gains.std(axis=1, ddof=1) * gains.shape[1] ** 0.5
            change = [body["fits"]["chosen"][summary.PRIMARY]["change_percent"] for body in bodies]
            result.setdefault(name, {})[law] = {
                "autocorrelation_around_the_mean_of_each_draw": float(np.mean([lagged((row - row.mean())[None]) for row in gains])),
                "autocorrelation_after_the_mean_profile": lagged(gains - gains.mean(0)),
                "autocorrelation_after_the_mean_profile_and_the_level_of_each_draw": lagged(gains - gains.mean(0) - gains.mean(1, keepdims=True) + gains.mean()),
                "mean_gain": float(totals.mean()), "sd_between_draws": float(totals.std(ddof=1)), "mean_dispersion": float(spread.mean()),
                "rise_of_the_share_percent": {"least": min(change), "mean": float(np.mean(change)), "most": max(change)}}
    options.out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
