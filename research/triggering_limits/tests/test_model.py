"""python -m unittest tests.test_model   (from the folder triggering_limits; needs an NVIDIA graphics card and PyTorch)"""
import pathlib
import sys
import unittest

import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize
from scipy.stats import kstest

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / folder) for folder in ("python", "experiments")]
import model as M                                                              # noqa: E402
from card import Card                                                          # noqa: E402

LAW = np.array([3.0, 0.9, 0.01, 1.03, 2.0, 0.3, 0.8])
DAY = 86_400_000_000


def with_width(events, neighbour=20):
    return events._replace(width=M.widths(events.place, neighbour, 5.0))


def on_card(events):
    return Card(events.day, events.place, events.m, events.width, events.area)


def some(n, seed, days=2000, box=(30, 6, 176, 8)):
    """Events on both sides of the antimeridian, some of them simultaneous, some with the same epicentre."""
    rng = np.random.default_rng(seed)
    t = np.sort(rng.integers(0, days * DAY, n))
    t[5::17] = t[4:-1:17][: len(t[5::17])]
    latitude, longitude = box[0] + box[1] * rng.random(n), box[2] + box[3] * rng.random(n)
    longitude = (longitude + 180) % 360 - 180
    latitude[7::13], longitude[7::13] = latitude[6:-1:13][: len(latitude[7::13])], longitude[6:-1:13][: len(longitude[7::13])]
    return with_width(M.catalogue(t, latitude, longitude, np.round(3 + rng.exponential(0.45, n), 1)))


def rates(events, law, limit=M.NONE):
    """Matrix of the rate of every pair, in double precision and written as in the formula."""
    k0, a, c, p, D, g, q = law
    lag = events.day[:, None] - events.day[None]
    r2 = ((events.place[:, None] - events.place[None]) ** 2).sum(axis=2)
    s2 = (D * np.exp(g * events.m)) ** 2
    keep = (lag > 0) & (lag <= limit.longest) & (r2 <= limit.reach2)
    with np.errstate(invalid="ignore"):
        return np.where(keep, k0 * np.exp(a * events.m) * (1 + np.where(keep, lag, 0) / c) ** -p * q / (np.pi * s2) * (1 + r2 / s2) ** (-1 - q), 0)


class Sums(unittest.TestCase):
    def setUp(self):
        self.events = some(700, 1)
        self.card = Card(self.events.day, self.events.place, self.events.m, self.events.width)

    def tearDown(self):
        self.card.close()

    def test_rates_and_largest_source(self):
        e = self.events
        for limit in (M.NONE, M.Limit(M.chord2(60.0), 300.0), M.Limit(M.chord2(20 * 10 ** (0.3 * e.magnitude)), np.inf)):
            self.card.keep(limit.reach2, limit.longest)
            out, true = self.card.sums(LAW), rates(e, LAW, limit)
            np.testing.assert_allclose(out[:, 0], true.sum(axis=1), rtol=3e-4)
            np.testing.assert_array_equal(out[:, 9], (true > 0).sum(axis=1))
            some_source = true.max(axis=1) > 0
            np.testing.assert_allclose(true[np.arange(len(e.m)), out[:, 8].astype(int)][some_source], true.max(axis=1)[some_source], rtol=3e-4)

    def test_background(self):
        e, weight = self.events, np.random.default_rng(3).random(700)
        r2 = ((e.place[:, None] - e.place[None]) ** 2).sum(axis=2)
        each = weight / (2 * np.pi * e.width ** 2) * np.exp(-r2 / 2 / e.width ** 2)
        np.testing.assert_allclose(self.card.smooth(weight, own=True), each.sum(axis=1), rtol=3e-5)
        np.testing.assert_allclose(self.card.smooth(weight), np.where(np.eye(700) > 0, 0, each).sum(axis=1), rtol=3e-5)

    def test_lists_give_the_same_sums(self):
        e, n = self.events, 700
        start = np.arange(n + 1) * (np.arange(n + 1) - 1) // 2
        lists = M.Lists(e, start, np.concatenate([np.arange(i) for i in range(n)]), self.card).sums(LAW)
        np.testing.assert_allclose(lists[:, 0], rates(e, LAW).sum(axis=1), rtol=1e-10)
        ours = self.card.sums(LAW)
        np.testing.assert_allclose(ours[:, [0, 1, 2, 3, 5, 6, 7]], lists[:, [0, 1, 2, 3, 5, 6, 7]], rtol=1e-3, atol=1e-12)

    def test_likelihood_and_gradient(self):
        e, background = self.events, np.full(700, 1e-7)
        for limit in (M.NONE, M.Limit(M.chord2(60.0), 300.0, True), M.Limit(M.chord2(60.0), 300.0, False)):
            self.card.keep(limit.reach2, limit.longest)
            v = M.to_vector(LAW)
            value, gradient = M.evaluate(v, self.card, e, limit, background)[:2]

            def exact(v):
                law = M.to_law(v)
                return -(np.log(background + rates(e, law, limit).sum(axis=1)).sum()
                         - M.expected(law, e.m, e.span - e.day, limit if limit.match else M.NONE).sum()) / 700

            self.assertAlmostEqual(value, exact(v), delta=1e-4)
            for k in range(7):
                step = np.zeros(7)
                step[k] = 1e-5
                self.assertAlmostEqual(gradient[k], (exact(v + step) - exact(v - step)) / 2e-5, delta=2e-4)

    def test_gradient_without_the_first_events_as_targets(self):
        e, background, day = self.events, np.full(700, 1e-7), 0.35 * self.events.span
        target = e.day >= day
        for limit in (M.NONE, M.Limit(M.chord2(60.0), 300.0, True)):
            self.card.keep(limit.reach2, limit.longest)
            v = M.to_vector(LAW)
            value, gradient, _ = M.evaluate(v, self.card, e, limit, background, day)

            def exact(v):
                law = M.to_law(v)
                counted = M.expected(law, e.m, e.span - e.day, limit) - M.expected(law, e.m, np.maximum(day - e.day, 0), limit)
                return -(np.log(background + rates(e, law, limit).sum(axis=1))[target].sum() - counted.sum()) / target.sum()

            self.assertAlmostEqual(value, exact(v), delta=1e-4)
            for k in range(7):
                step = np.zeros(7)
                step[k] = 1e-5
                self.assertAlmostEqual(gradient[k], (exact(v + step) - exact(v - step)) / 2e-5, delta=2e-4)

    def test_times_a_few_milliseconds_apart(self):
        t = np.repeat(np.arange(200) * DAY + 51_840_000_000, 2)
        t[1::2] += np.tile([1000, 2000, 3000, 4000], 50)                        # microseconds
        e = with_width(M.catalogue(t, 30 + np.arange(400) * 0.02, np.full(400, 10.0), np.full(400, 3.0)))
        card = on_card(e)
        np.testing.assert_array_equal(card.sums(LAW)[:, 9], np.arange(400))
        card.close()

    def test_nearest_earlier(self):
        e = self.events
        start, source = M.nearest_earlier(e.day, e.place, 10)
        r2 = ((e.place[:, None] - e.place[None]) ** 2).sum(axis=2)
        for i in range(1, 700, 23):
            mine = source[start[i]:start[i + 1]]
            np.testing.assert_allclose(np.sort(r2[i, mine]), np.sort(r2[i, :i])[:10], rtol=1e-9)
            self.assertEqual(len(set(mine)), min(i, 10))
        start, source = M.nearest_earlier(np.arange(30.0), np.zeros((30, 3)), 10)
        self.assertEqual(sorted(source[start[29]:start[30]]), list(range(19, 29)))                             # of equally distant ones, the latest


class Background(unittest.TestCase):
    def test_even(self):
        """Without widths the background is the same everywhere in the box, also across the antimeridian."""
        e = some(500, 2)
        south, north, west, width = M.box(e)
        self.assertAlmostEqual(south, e.latitude.min())
        self.assertLess(width, 8.0)
        self.assertGreater(west, 175)
        R = M.RADIUS_KM
        true = quad(lambda x: R * np.cos(np.radians(x)) * np.radians(width) * np.radians(1) * R, south, north)[0]
        self.assertAlmostEqual(M.area(e) / true, 1, delta=1e-9)
        card, weight = on_card(e._replace(width=None, area=M.area(e))), np.random.default_rng(3).random(500)
        np.testing.assert_allclose(card.smooth(weight), weight.sum() / true, rtol=1e-6)
        card.close()

    def test_widths(self):
        e = some(400, 3, box=(30, 0.4, 179.8, 0.4))
        r = np.sort(np.sqrt(((e.place[:, None] - e.place[None]) ** 2).sum(axis=2)), axis=1)
        for neighbour, least in ((5, 1.0), (20, 5.0), (40, 5.0)):
            np.testing.assert_allclose(M.widths(e.place, neighbour, least), np.maximum(r[:, neighbour], least), rtol=1e-9)

    def test_the_first_part_of_a_catalogue(self):
        e = some(300, 4)
        first = M.until(e, 0.5 * e.span)
        n = len(first.m)
        self.assertTrue((e.day[:n] <= 0.5 * e.span).all() and e.day[n] > 0.5 * e.span)
        self.assertEqual((first.span, first.width, first.area), (0.5 * e.span, None, None))
        np.testing.assert_array_equal(first.m, e.m[:n])                         # above the smallest magnitude of the whole catalogue

    def test_change_in_time(self):
        """Each Gaussian keeps a mass of one between the two days."""
        rng = np.random.default_rng(5)
        day, weight = np.sort(rng.uniform(1000, 9000, 3000)), rng.random(3000)
        rate = M.rhythm(day, weight, 1000, 9000, 2.0)
        x = np.linspace(1000, 9000, 4001)
        G = np.exp(-0.5 * ((x[:, None] - day) / 730.5) ** 2)
        true = (G / G.mean(axis=0)) @ weight
        np.testing.assert_allclose(rate, np.interp(day, x, true / true.mean()), rtol=5e-3)


class Shapes(unittest.TestCase):
    def test_two_free_factors(self):
        """The maximum of the likelihood in the two factors, found by brute force."""
        rng = np.random.default_rng(6)
        ground, shaken, G, S = rng.random(400) ** 3, rng.random(400) ** 5 * 4, 90.0, 260.0
        share = M.amplitudes(ground, shaken, G, S)
        best = minimize(lambda x: -(np.log(np.exp(x[0]) * ground + np.exp(x[1]) * shaken).sum() - np.exp(x[0]) * G - np.exp(x[1]) * S), [0, 0], method="Nelder-Mead",
                        options=dict(xatol=1e-9, fatol=1e-12, maxiter=4000)).x
        np.testing.assert_allclose(share, np.exp(best[0]) * ground / (np.exp(best[0]) * ground + np.exp(best[1]) * shaken), atol=1e-6)
        np.testing.assert_array_equal(M.amplitudes(ground, 1e-9 * shaken, G, S), 1)                            # triggering that explains nothing

    def test_aftershocks_outside_the_box(self):
        e = some(1000, 7)
        law = np.array([1.0, 0.0, 0.01, 1.1, 40.0, 0.0, 1.0])
        south, north, west, width = M.box(e)
        rng, count = np.random.default_rng(8), M.expected(law, e.m, e.span - e.day)
        r = np.sqrt(40.0 ** 2 * (1 / rng.random((200, 1000)) - 1))              # q = 1: P(chord > r) = 1 / (1 + r2 / s2); a flat map is enough for the comparison
        turn = 2 * np.pi * rng.random(r.shape)
        latitude = e.latitude + np.degrees(r * np.sin(turn) / M.RADIUS_KM)
        longitude = np.mod(e.longitude + np.degrees(r * np.cos(turn) / M.RADIUS_KM) / np.cos(np.radians(e.latitude)) - west, 360)
        out = (latitude < south) | (latitude > north) | (longitude > width)
        self.assertAlmostEqual(M.outside(e, law), (out * count).sum() / 200 / count.sum(), delta=0.01)


class Integrals(unittest.TestCase):
    def test_time(self):
        for p in (0.5, 0.95, 1 - 1e-9, 1.0, 1 + 1e-5, 1.3, 2.5):
            for x in (0.01, 1.0, 50.0, 1e4):
                true = quad(lambda y: np.exp(y) * (1 + np.expm1(y)) ** -p, 0, np.log1p(x), epsabs=0, epsrel=1e-10)[0]
                value, slope = M.omori(np.array([x]), p)
                self.assertAlmostEqual(value[0] / true, 1, delta=1e-8)
                self.assertAlmostEqual(slope[0], (M.omori(np.array([x]), p + 1e-5)[0][0] - M.omori(np.array([x]), p - 1e-5)[0][0]) / 2e-5, delta=1e-4 * abs(slope[0]) + 1e-9)

    def test_space_on_the_sphere(self):
        D, q, s2 = 300.0, 0.7, 300.0 ** 2
        R = M.RADIUS_KM

        def density(angle):                                                     # ring of the sphere at this angle, chord 2 R sin(angle / 2)
            return q / (np.pi * s2) * (1 + (2 * R * np.sin(angle / 2)) ** 2 / s2) ** (-1 - q) * 2 * np.pi * R ** 2 * np.sin(angle)

        for km in (50.0, 800.0, np.pi * R):
            law = np.array([1, 0, 1, 1, D, 0, q])
            self.assertAlmostEqual(1 - M.beyond(M.chord2(km), np.zeros(1), law)[0][0], quad(density, 0, km / R, epsrel=1e-10, limit=200)[0], delta=1e-8)


class Synthetic(unittest.TestCase):
    law = np.array([1.2, 1.0, 0.01, 1.1, 1.0, 0.5, 1.0])

    def drawn(self, seed=7, reach=M.WHOLE, longest=np.inf):
        source = some(3000, 5, days=5000, box=(30, 8, 170, 10))
        t, latitude, longitude, magnitude, parent = M.simulate(source, dict(law=self.law, share=np.full(3000, 0.4)), seed, reach, longest)
        return source, with_width(M.catalogue(t, latitude, longitude, magnitude)), t / DAY, magnitude, parent

    def test_laws_of_the_draw_and_the_fit(self):
        law = self.law
        for reach, longest in ((M.WHOLE, np.inf), (float(M.chord2(80.0)), 200.0)):
            source, events, day, magnitude, parent = self.drawn(7, reach, longest)
            place, child = events.place, np.flatnonzero(parent >= 0)
            self.assertTrue((day[child] >= day[parent[child]]).all())
            mother = parent[child]
            x = np.minimum(source.span - day[mother], longest) / law[2]
            r2 = ((place[child] - place[mother]) ** 2).sum(axis=1)
            s2 = (law[4] * np.exp(law[5] * (magnitude[mother] - source.magnitude.min()))) ** 2
            self.assertLessEqual(r2.max(), reach * (1 + 1e-9))
            u = M.omori((day[child] - day[mother]) / law[2], law[3])[0] / M.omori(x, law[3])[0]
            v = (1 - (1 + r2 / s2) ** -law[6]) / (1 - (1 + reach / s2) ** -law[6])
            self.assertGreater(kstest(u, "uniform").pvalue, 1e-3)
            self.assertGreater(kstest(v, "uniform").pvalue, 1e-3)
            count = M.expected(law, magnitude - source.magnitude.min(), source.span - day, M.Limit(reach, longest)).sum()
            self.assertLess(abs(len(child) - count), 4 * np.sqrt(count))
            card, limit = on_card(events), M.Limit(reach, longest)
            card.keep(reach, longest)
            result = M.fit(card, events, limit)
            card.close()
            self.assertTrue(result["converged"])
            self.assertAlmostEqual(result["share"].mean() / (parent < 0).mean(), 1, delta=0.15)
            self.assertAlmostEqual((result["expected"] + result["share"].sum()) / len(day), 1, delta=1e-4)

    def test_two_starts_agree_and_the_gradient_is_zero(self):
        _, e, *_ = self.drawn()
        card = on_card(e)
        one = M.fit(card, e)
        two = M.fit(card, e, start={"law": np.array([0.5, 1.0, 0.1, 1.0, 2.0, 0.2, 1.5]), "share": np.full(len(e.m), 0.2)})
        self.assertLess(np.abs(M.evaluate(M.to_vector(one["law"]), card, e, M.NONE, card.smooth(one["share"]) / e.span)[1]).max(), 5e-5)
        short = M.fit(card, e, most=1)
        q = rates(e, one["law"])
        card.close()
        self.assertAlmostEqual(one["share"].mean() / two["share"].mean(), 1, delta=1e-4)
        self.assertTrue(one["converged"] and two["converged"] and not short["converged"])
        self.assertAlmostEqual(one["log_likelihood"], np.log(one["background"] + q.sum(axis=1)).sum() - one["expected"] - one["share"].sum(), delta=0.05)
        self.assertGreater((one["origin"] == np.where(q.max(axis=1) > one["background"], q.argmax(axis=1), -1)).mean(), 0.995)

    def test_no_event_is_evidence_for_its_own_background(self):
        """The background of the fit is the smoothed one of its own probabilities, with or without the Gaussian of the event itself; one event is so far from
        the others that no other Gaussian reaches it."""
        _, e, *_ = self.drawn()
        far, place, width = 700, e.place.copy(), e.width.copy()
        place[far], width[far] = -place[far], 50.0
        e = e._replace(place=place, width=width)
        card, r2 = on_card(e), ((place[:, None] - place[None]) ** 2).sum(axis=2)
        for own in (False, True):
            result = M.fit(card, e, own=own)
            self.assertTrue(result["converged"])
            each = result["share"] / (2 * np.pi * e.width ** 2) * np.exp(-r2 / 2 / e.width ** 2)
            if not own:
                np.fill_diagonal(each, 0)
            np.testing.assert_allclose(result["background"] * e.span, np.maximum(each.sum(axis=1), 1e-30), rtol=1e-3)
            self.assertEqual(result["share"][far] > 0.5, own)                     # alone, it is background only if it counts for itself
            self.assertTrue(np.isfinite(result["log_likelihood"]))
        card.close()

    def test_events_that_are_only_sources(self):
        """Background and aftershocks expected after the opening add up to the events after it; a background free to change in time stays flat here."""
        _, e, _, _, parent = self.drawn()
        card, day = on_card(e), 0.35 * e.span
        late = e.day >= day
        result, slow = M.fit(card, e, opening=day), M.fit(card, e, years=4.0)
        plain = M.fit(card, e)
        card.close()
        self.assertTrue(result["converged"] and slow["converged"])
        self.assertAlmostEqual((result["expected"] + result["share"][late].sum()) / late.sum(), 1, delta=1e-4)
        self.assertAlmostEqual(result["share"][late].mean() / (parent < 0)[late].mean(), 1, delta=0.15)
        self.assertAlmostEqual(slow["share"].mean() / plain["share"].mean(), 1, delta=0.03)


if __name__ == "__main__":
    unittest.main()
