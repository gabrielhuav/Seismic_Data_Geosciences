"""Run with python -B -X utf8 research/triggering_limits/added/test_score_sensitivity.py."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from math import log
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_sensitivity as score                                             # noqa: E402


class ScoreTests(unittest.TestCase):
    def test_scaled_log_likelihood_from_individual_intensities(self):
        # Unequal block sizes. The multiplicative factors apply to the entire period.
        limited = np.array([1., 4., 2., 1., 3.])
        complete = np.array([2., 3., 4., 3., 2.])
        Cb, Lb, n = np.array([5., 2.]), np.array([4., 6.]), np.array([3, 2])
        N, L, C = len(limited), Lb.sum(), Cb.sum()
        D = np.add.reduceat(np.log(limited / complete), [0, 3])
        G, S = D - (Lb - Cb), D - n * log(L / C)
        limited_score = np.add.reduceat(np.log(limited * N / L), [0, 3]) - Lb * N / L
        complete_score = np.add.reduceat(np.log(complete * N / C), [0, 3]) - Cb * N / C
        for direct in (None, Lb):
            F, recovered = score.scaled_blocks(G, S, n, L, C, Cb, direct)
            np.testing.assert_allclose(F, limited_score - complete_score, rtol=0, atol=1e-14)
            np.testing.assert_allclose(recovered, Lb, rtol=0, atol=1e-14)
            self.assertAlmostEqual(F.sum(), S.sum())
        with self.assertRaises(AssertionError):
            score.scaled_blocks(G, S, n, L, C, Cb, Lb[::-1])

    def test_absolute_integrals_matter_even_with_both_saved_series(self):
        # Same G, S, C, L and n. Redistributing the common part of L_b and C_b
        # preserves their difference but can change the classification under F.
        n = np.array([1, 1])
        S = np.array([-0.4, -0.4])
        G = S + log(2) - 2
        for Cb, decision in (([2., 2.], "reject"), ([1., 3.], "undecided")):
            F, _ = score.scaled_blocks(G, S, n, 8., 4., np.array(Cb))
            self.assertAlmostEqual(F.sum(), -0.8)
            self.assertEqual(score.assess(F, 2)[2], decision)

    def test_invalid_integrals_and_invalid_fits_fail(self):
        zero, n = np.zeros(2), np.ones(2)
        with self.assertRaisesRegex(ValueError, "positive"):
            score.scaled_blocks(zero, zero, n, 0, 2, n)
        with self.assertRaisesRegex(ValueError, "Negative"):
            score.scaled_blocks(zero, zero, n, 2, 2, np.array([-1., 3.]))
        for converged, edge in ((False, []), (True, ["p"])):
            with self.assertRaisesRegex(ValueError, "Invalid early fit"):
                score.integrate(dict(converged=converged, at_the_edge_of_the_box=edge), None, None, None, None)

    def test_contiguous_pairs_and_strict_threshold(self):
        data = np.arange(20, dtype=float)
        total, spread, _ = score.assess(data, 10)
        self.assertEqual(total, data.sum())
        self.assertAlmostEqual(spread, np.std(data[::2] + data[1::2], ddof=1) * np.sqrt(10))
        for gain, expected in ((0., "undecided"), (0.01, "prefer"), (-0.01, "reject")):
            self.assertEqual(score.assess(np.full(20, gain), 20)[2], expected)
        with self.assertRaises(ValueError):
            score.assess(data, 7)

    def test_horizon_requires_whole_suffix_to_pass(self):
        rows = [{"limit": f"{t} days", "decision_S": decision}
                for t, decision in [(1000, "prefer"), (100, "undecided"), (300, "reject")]]
        rows.append({"limit": "2000 km", "decision_S": "reject"})
        self.assertEqual(score.horizon(rows, "S"), 1000)
        rows[0]["decision_S"] = "reject"
        self.assertIsNone(score.horizon(rows, "S"))


class SavedStudyTests(unittest.TestCase):
    @unittest.skipUnless(all((score.common.PREPARED / f"{key}.npz").exists() for key in score.common.EXTERNAL),
                         "Prepare the five external catalogues for the full regression test")
    def test_exported_grid_and_controls(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "scores"
            subprocess.run([sys.executable, "-B", "-X", "utf8", score.__file__, "--out", str(out)], check=True)
            report = json.loads((out / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual((report["protocol_rules"], report["supported"]), (15, 11))
            self.assertEqual((report["direct_checks"], report["example_checks"]), (15, 10))
            for blocks, changes in (("20", 13), ("10", 26)):
                part = report["partitions"][blocks]
                self.assertEqual((part["cases"], part["changed"]), (116, changes))
                self.assertLess(part["max_abs_F_minus_S"], 1e-8)
                self.assertEqual(part["rejections_300"], {"G": 5, "S": 4, "F": 5})
                hs = part["catalogues"]["scsn-hs2011"]
                self.assertEqual(hs["decision_300"], {"G": "reject", "S": "undecided", "F": "reject"})
                self.assertEqual(hs["horizon_days"]["F"], 1500 if blocks == "20" else 700)
            checks = list(report["controls"].values())
            self.assertEqual(sum(c["score_records"] for c in checks), 4194)
            self.assertEqual(sum(c["with_G_and_S_blocks"] for c in checks), 1064)
            self.assertEqual(sum(c["matched_to_fixed_grid"] for c in checks), 15)
            self.assertLess(max(c["max_abs_total_difference"] for c in checks), 1e-8)
            for name, count in (("comparisons", 232), ("changes", 39), ("blocks", 2320)):
                with (out / f"{name}.csv").open(encoding="utf-8", newline="") as file:
                    self.assertEqual(len(list(csv.DictReader(file))), count)


if __name__ == "__main__":
    unittest.main()
