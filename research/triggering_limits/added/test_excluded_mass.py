"""Small CPU checks for the fixed-parameter diagnostic, without raw catalogues.

    python -I -B research/triggering_limits/added/test_excluded_mass.py
"""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import excluded_mass as mass  # noqa: E402


class MassTests(unittest.TestCase):
    def test_dense_parent_matrix(self):
        # Two simultaneous first events and targets just at and beyond 300 days.
        t = np.array([0, 0, 50, 300, 300, 450, 600]) * mass.DAY_US
        t[4] += 1
        events = mass.common.catalogue(t, np.zeros(len(t)),
                                       [0, 3, 0.2, 4, 0, 0.1, 2.5],
                                       [3, 3.4, 4, 5, 3, 3, 3.4])
        law = np.array([2.2, 1.1, 0.9, 1.2, 20.0, 0.4, 0.75])
        mu = np.linspace(1e-11, 1e-8, len(t))
        share, loss, new = mass.probabilities(events, law, mu)
        lag = (t[:, None] - t) / mass.DAY_US
        r = np.linalg.norm(events.place[:, None] - events.place, axis=2)
        s = 20 * np.exp(0.4 * events.m)
        rates = (2.2 * np.exp(1.1 * events.m) * (1 + np.maximum(0, lag) / 0.9) ** -1.2
                 * 0.75 / (np.pi * s ** 2) * (1 + (r / s) ** 2) ** -1.75)
        rates[lag <= 0] = 0
        total = mu + rates.sum(axis=1)
        parent = rates / total[:, None]
        np.testing.assert_allclose(share, mu / total, rtol=1e-13)
        np.testing.assert_array_equal(loss[:2], 0)
        for k, excluded in enumerate((r > np.sqrt(mass.common.chord2(100)), lag > 300)):
            np.testing.assert_allclose(loss[:, k], (parent * excluded).sum(axis=1), rtol=1e-13)
            np.testing.assert_allclose(new[:, k], share / (1 - loss[:, k]), rtol=1e-11)
        self.assertEqual(loss[3, 1], 0)
        self.assertGreater(loss[4, 1], 0)

    def test_both_limits_include_equality(self):
        # Exact binary coordinates isolate the boundary from spherical rounding.
        t = np.array([0, 300]) * mass.DAY_US
        place = np.array([[0., 0., 0.], [6., 8., 0.]])
        result = mass.sums(t, place, np.ones(2), np.ones(2), 1., 1., 1., 100., t[-1])
        self.assertGreater(result[1, 0], 0)
        np.testing.assert_array_equal(result[1, 1:3], 0)
        np.testing.assert_array_equal(result[1, 3:], result[1, 0])

    def test_archived_backgrounds(self):
        summary = mass.read(mass.ADDED / mass.SUMMARY)["catalogues"]
        with np.load(mass.ADDED / mass.ARCHIVE, allow_pickle=False) as data:
            self.assertEqual(set(data), set(mass.common.EXTERNAL))
            for name, floors in mass.common.EXTERNAL.items():
                floor = mass.common.main_of(floors)
                ref = mass.read(mass.RESULTS / "limits" / f"{name}-{floor}" / "complete.json")
                self.assertEqual(ref["arrays_sha256"], summary[name]["E1_arrays_sha256"])
                self.assertEqual(data[name].shape, (ref["events"],))
                self.assertEqual(mass.common.digest(data[name]), summary[name]["background_sha256"])


if __name__ == "__main__":
    unittest.main()
