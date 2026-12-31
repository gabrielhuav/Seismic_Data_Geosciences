"""CPU checks on the exploratory GeoNet calculation.

    python -B research/triggering_limits/added/test_geonet_sensitivity.py

Uses the released results, without reconstructing the catalogues or refitting
the laws. The same checks can be run on a new calculation by setting
GEONET_RESULT to the path of the new JSON file.
"""
import json
import math
import os
from pathlib import Path
from statistics import stdev
import unittest

import numpy as np

import geonet_sensitivity as geo


class GeoNetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(os.environ.get("GEONET_RESULT", geo.RESULTS / "added/geonet_sensitivity.json"))
        cls.result = json.loads(path.read_text(encoding="utf-8"))
        cls.samples = [cls.result[k] for k in (geo.BASE, geo.CORE, geo.PLUS)]

    def test_control_and_population_changes(self):
        base, core, plus = self.samples
        geo.check_main(base)
        self.assertEqual(self.result["smallest_magnitude"], geo.FLOOR)
        self.assertEqual(self.result["depth_limit_km"], geo.common.SHALLOW[geo.NAME])
        self.assertEqual(core["north_east"], 0)
        self.assertEqual(core["events"], base["events"] - base["north_east"])
        self.assertEqual(plus["events"], base["events"] + sum(plus["event_types"][k] for k in geo.EXTRA))
        self.assertEqual(plus["rows_before_reducing_epicentres"] - base["rows_before_reducing_epicentres"], 1611)
        self.assertEqual([plus["event_types"][k] for k in geo.EXTRA], [1137, 473])
        for item in self.samples:
            self.assertEqual(item["first_utc"], base["first_utc"])
            self.assertEqual(item["last_utc"], base["last_utc"])
            self.assertEqual(item["events"], sum(item["event_types"].values()))
            self.assertEqual(item["events"], item["later"]["first_events"] + item["later"]["later_events"])

    def test_reselection_and_fits(self):
        for item in self.samples:
            choices = item["selection"]
            self.assertEqual(set(choices), set(geo.common.SMOOTHINGS))
            for fit in choices.values():
                self.assertEqual(fit["sound"], geo.run.sound(fit))
            legal = [k for k in choices if geo.common.SMOOTHINGS[k] and choices[k]["sound"]]
            best = max(legal, key=lambda k: choices[k]["later_log_likelihood"])
            self.assertEqual(item["smoothing"], best)
            fits, later = item["fits"], item["later"]
            self.assertEqual(set(fits), {"complete", *geo.regional.FITS})
            self.assertEqual(set(later["limits"]), set(geo.regional.SCORED))
            for fit in [*fits.values(), later["complete"], *(s["fit"] for s in later["limits"].values())]:
                self.assertTrue(fit["converged"] and fit["sound"])
                self.assertFalse(fit["at_the_edge_of_the_box"])
            for name in geo.regional.FITS:
                expected = 100 * (fits[name]["background_share"] / fits["complete"]["background_share"] - 1)
                self.assertAlmostEqual(fits[name]["change_percent"], expected)

    def test_all_block_scores(self):
        for sample in self.samples:
            later = sample["later"]
            n = np.array(later["events_by_block"])
            self.assertEqual(len(n), 20)
            self.assertEqual(n.sum(), later["later_events"])
            self.assertLessEqual(np.ptp(n), 1)
            self.assertAlmostEqual(later["edges_days"][0], 0.7 * sample["span_days"])
            self.assertAlmostEqual(later["edges_days"][-1], sample["span_days"])
            Cb = np.array(later["complete_by_block"])
            C, N = math.fsum(Cb), later["later_events"]
            for row in later["limits"].values():
                D = np.array(row["log_ratio_by_block"])
                Lb = np.array(row["limited_by_block"])
                L = math.fsum(Lb)
                G, S = D - Lb + Cb, D + n * (math.log(C) - math.log(L))
                F = D + n * (math.log(N / L) - math.log(N / C)) + Cb * (N / C) - Lb * (N / L)
                for name, expected in zip("GSF", (G, S, F)):
                    values = row[name]
                    np.testing.assert_allclose(values["blocks"], expected, rtol=0, atol=1e-8)
                    total, spread = math.fsum(expected), math.sqrt(20) * stdev(expected)
                    self.assertAlmostEqual(values["total"], total)
                    self.assertAlmostEqual(values["dispersion"], spread)
                    position = "above" if total > 2 * spread else "below" if total < -2 * spread else "within"
                    self.assertEqual(values["position"], position)

    def test_invalid_fits_are_not_reportable(self):
        for converged, boundary in [(False, []), (True, ["alpha"])]:
            with self.assertRaises(ValueError):
                geo.valid({"converged": converged, "at_the_edge_of_the_box": boundary}, "test")


if __name__ == "__main__":
    unittest.main()
