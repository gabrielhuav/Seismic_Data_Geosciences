"""Tests of the generators and of the scores. The first class needs no card.   python -B -X utf8 test_two_laws.py"""
import sys
import unittest

import numpy as np
from scipy.integrate import quad

import two_laws                                                               # first: it sets the paths
import common
import control_local
import run
import scores
from later_ends import split
from model import Limit, NONE, RADIUS_KM, WHOLE, catalogue, expected

LAW = np.array([2.0, 1.2, 0.02, 1.08, 0.4, 0.5, 0.7])


def invented(n=4000, seed=5, span=9000.0):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.random(n)) * span * 86_400e6
    events = catalogue(t.astype(np.int64), 34 + rng.standard_normal(n), -118 + rng.standard_normal(n), 2.5 + rng.exponential(1 / np.log(10), n).clip(0, 4))
    return events._replace(width=np.full(n, 1.0))


def omori_cdf(x, top, c, p):
    f = lambda s: (1 + s / c) ** -p                                             # noqa: E731
    points = [v for v in (c, 10 * c, 1, 10, 100, 1000) if v < x]
    whole = [v for v in (c, 10 * c, 1, 10, 100, 1000) if v < top]
    return quad(f, 0, x, points=points, limit=500)[0] / quad(f, 0, top, points=whole, limit=500)[0]


class Generators(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.events, cls.share = invented(), np.full(4000, 0.4)

    def draw(self, end, years=5.0, seed=1):
        limit = Limit(np.inf, end, True)
        return control_local.simulate(self.events, LAW, self.share, years, [seed], limit, most=50)

    def test_same_as_the_sealed_generator_when_the_background_is_constant(self):
        for end, limit in ((300.0, Limit(np.inf, 300.0, True)), (np.inf, NONE)):
            ours = control_local.simulate(self.events, LAW, self.share, None, [3], limit, most=50)
            usual = run.simulate(self.events, {"law": LAW, "share": self.share}, [3], WHOLE, end, most=50)
            self.assertTrue(all(np.array_equal(a, b) for a, b in zip(ours, usual)))

    def test_only_one_law_has_old_parents(self):
        for end, some in ((300.0, False), (np.inf, True)):
            t, *_, parent = self.draw(end)
            lag = (t[parent >= 0] - t[parent[parent >= 0]]) / 86_400e6
            self.assertEqual(bool((lag > 300.001).any()), some)
            self.assertTrue((lag >= 0).all())

    def test_number_of_direct_aftershocks(self):
        """Observed children of the known parents against the integral of the law, which is also computed by quadrature."""
        for end in (300.0, np.inf):
            observed, mean = 0, 0.0
            for seed in range(12):
                t, _, _, magnitude, parent = self.draw(end, seed=seed)
                left, m = self.events.span - t / 86_400e6, magnitude - self.events.magnitude.min()
                observed += (parent >= 0).sum()
                mean += expected(LAW, m, left, Limit(WHOLE, end)).sum()
            self.assertLess(abs(observed - mean), 4 * np.sqrt(mean))
            k0, a, c, p, D, g, q = LAW
            for left, m in ((50.0, 0.0), (2500.0, 1.5), (9000.0, 3.0)):
                top, s = min(left, end), D * np.exp(g * m)
                points = [v for v in (c, 10 * c, 1, 10, 100, 1000) if v < top]
                in_time = quad(lambda x: (1 + x / c) ** -p, 0, top, points=points, limit=500)[0]
                in_space = quad(lambda u: q / s ** 2 * (1 + u / s ** 2) ** -(1 + q), 0, 4 * RADIUS_KM ** 2, points=(1, 100, 1e4, 1e6), limit=500)[0]
                self.assertAlmostEqual(k0 * np.exp(a * m) * in_time * in_space / expected(LAW, m, left, Limit(WHOLE, end)), 1, places=6)

    def test_distribution_of_the_lags(self):
        """Every lag goes to the distribution that the law gives within the time left to its parent: the result must be uniform."""
        for end in (300.0, np.inf):
            t, *_, parent = self.draw(end, seed=8)
            day = t / 86_400e6
            child = np.random.default_rng(0).choice(np.flatnonzero(parent >= 0), 1500, replace=False)
            u = np.array([omori_cdf(day[i] - day[parent[i]], min(self.events.span - day[parent[i]], end), LAW[2], LAW[3]) for i in child])
            u.sort()
            worst = max((np.arange(1, 1501) / 1500 - u).max(), (u - np.arange(1500) / 1500).max())
            self.assertLess(worst, 1.95 / np.sqrt(1500))                        # one in a thousand

    def test_background_follows_the_gaussians_in_time(self):
        """With all the weight on one event the background must follow its bell, cut at the ends of the catalogue."""
        share = np.zeros(4000)
        share[3000] = 3000.0
        t, *_, parent = control_local.simulate(self.events, np.array([1e-9, *LAW[1:]]), share, 2.0, [4], NONE, most=50)
        from scipy.special import ndtr
        day, middle, wide = np.sort(t[parent < 0] / 86_400e6), self.events.day[3000], 730.5
        low, high = ndtr(-middle / wide), ndtr((self.events.span - middle) / wide)
        u = (ndtr((day - middle) / wide) - low) / (high - low)
        self.assertLess(np.abs(u - (np.arange(len(u)) + 0.5) / len(u)).max(), 1.95 / np.sqrt(len(u)))

    def test_scores(self):
        rng = np.random.default_rng(1)
        D, n, L, C = rng.standard_normal(20) * 30, rng.integers(500, 700, 20), 600 + 20 * rng.random(20), 620 + 30 * rng.random(20)
        s = scores.series(D, n, L, C)
        self.assertAlmostEqual(s["S"].sum(), s["F"].sum(), places=8)
        self.assertAlmostEqual(s["G"].sum(), D.sum() - L.sum() + C.sum(), places=8)
        for blocks in scores.PARTITIONS:
            self.assertAlmostEqual(scores.place(s["G"], blocks)[0], s["G"].sum(), places=8)
        self.assertEqual(scores.place(np.r_[np.full(10, -5.0), np.full(10, -5.1)], 20)[2], scores.BELOW)
        self.assertAlmostEqual(scores.exact(0, 20)[1], 1 - 0.025 ** (1 / 20), places=12)
        self.assertEqual(scores.separation([1, 2], [3, 4]), 1.0)


class WithTheCard(unittest.TestCase):
    def test_scores_of_the_study(self):
        """The same G and S as later_ends.split, block by block, on a development catalogue."""
        plain, name = common.load("ssn-m45", 4.5), common.chosen("ssn-m45", common.PACKAGE / "results" / "development")
        mine = two_laws.scored(plain, name, ("300 days, matched",))
        theirs = split(plain, name, {"300 days, matched": common.limits(plain)["300 days, matched"]})["laws"]["300 days, matched"]
        row = mine["laws"]["300 days, matched"]
        s = scores.series(row["log_ratio_by_block"], mine["events_by_block"], row["expected_limited_by_block"], mine["expected_complete_by_block"])
        np.testing.assert_allclose(s["G"], theirs["gain_by_block"], atol=1e-6)
        np.testing.assert_allclose(s["S"], theirs["gain_by_place_and_time_by_block"], atol=1e-6)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0], "-v"])
