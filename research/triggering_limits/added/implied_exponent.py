"""Added after the freeze (section 9 of the protocol): which alpha would the pairs above a lag show under a published law whose decay depends on the magnitude?

    python implied_exponent.py --out ../results/added

Nandan et al. (2022, Journal of Geophysical Research, section 4.2) fitted to California a law in which p and c grow with the magnitude m of the parent: p = 0.46 + 0.15 m, c = 10^(-3.91 + 0.33 m) days,
with a decay that is cut exponentially at about 10^3.65 days and a number of aftershocks proportional to exp(1.05 (m - 3)). Such a law has no single alpha: the number of events above a lag grows less and less with the
magnitude as the lag grows. This program computes the numbers that this law expects above a lag, after events of magnitude 3 to 7.3 with b = 1, and the one alpha that a likelihood would give them. It is
arithmetic and not a fit: it leaves out the distances, the background and the ends of a catalogue. The last two numbers of the law are read from their figure 5 and from their discussion."""
import argparse
import math
import pathlib
import sys

import numpy as np

PACKAGE = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PACKAGE / "experiments"), str(PACKAGE / "added")]
import common                                                                 # noqa: E402

LAW = {"alpha": 1.05, "p0": 0.46, "p1": 0.15, "c0": -3.91, "c1": 0.33, "cut": 10 ** 3.65}
BOUNDARIES, YEARS, LOW, HIGH = (1, 10, 100, 300, 1000), 30, 3.0, 7.3


def expected(m, above, longest, law):
    """Direct aftershocks of an event of magnitude m between two lags."""
    p, c = law["p0"] + law["p1"] * m, 10 ** (law["c0"] + law["c1"] * m)
    u = np.linspace(math.log(1e-10), math.log(60 * law["cut"]), 200_001)
    t = np.exp(u)
    rate, inside = t * (t + c) ** -p * np.exp(-t / law["cut"]), (t >= above) & (t <= longest)
    return math.exp(law["alpha"] * (m - LOW)) * np.trapz(rate[inside], u[inside]) / np.trapz(rate, u)


def one_alpha(above, longest, law):
    """The alpha of the law N = k exp(alpha m) of greatest Poisson likelihood for these numbers, with parents of b = 1."""
    m = np.arange(LOW + 0.05, HIGH, 0.1)
    weight, number = 10 ** -(m - LOW), np.array([expected(x, above, longest, law) for x in m])
    mean, low, high = (weight * number * m).sum() / (weight * number).sum(), -5.0, 5.0
    for _ in range(60):
        middle = (low + high) / 2
        e = weight * np.exp(middle * (m - LOW))
        low, high = (middle, high) if (e * m).sum() / e.sum() < mean else (low, middle)
    return low


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=pathlib.Path, required=True)
    options = parser.parse_args()
    found = {f"{days}": one_alpha(days, YEARS * 365.25, LAW) for days in BOUNDARIES}
    print({days: round(value, 3) for days, value in found.items()})
    common.write_json(options.out / "implied_exponent.json", {"law": LAW, "years": YEARS, "magnitudes": [LOW, HIGH], "alpha": found, **common.stamp()})


if __name__ == "__main__":
    main()
