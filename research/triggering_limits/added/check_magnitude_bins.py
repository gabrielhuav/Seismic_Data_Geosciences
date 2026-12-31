"""Check the two magnitude binning conventions on the five prepared catalogues.

From the repository root, run python -I -B research/triggering_limits/added/check_magnitude_bins.py
after preparing the input catalogues. No file is changed.
"""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "research/exact_parent_search/data"), str(HERE)]
from prepare_catalogs import b_value  # noqa: E402
from judge_limit import complete_from  # noqa: E402


def main():
    # Catalogue-wide descriptive proxy and optional CLI default respectively.
    expected = {"scsn-hs2011": (1.6, 1.6), "scsn-gc2025": (1.6, 1.2),
                "scedc-qtm": (0.2, 0.0), "comcat-global": (4.6, 4.6), "geonet-nz": (2.4, 2.4)}
    for name, pair in expected.items():
        with np.load(ROOT / "outputs/exact_parent_search/prepared" / (name + ".npz")) as data:
            m = data["mag"]
        m = m[np.isfinite(m)]
        if m.dtype != np.float64:
            raise ValueError(f"expected binary64 for {name}")
        result = (b_value(m)["mc_max_curvature_plus_0.2"], complete_from(m))
        if result != pair:
            raise ValueError(f"{name}: expected {pair}, got {result}")
        print(name, *result, "different bin indices:", np.count_nonzero(np.rint(m / 0.1) != np.rint(10 * m)))


if __name__ == "__main__":
    main()
