"""Small inputs whose results are worked out by hand, each for an error that a comparison between methods cannot show.

    python -B -m unittest discover -s research/exact_parent_search/tests
"""
import itertools
import json
import pathlib
import sys
import unittest
import unittest.mock

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "python"), str(HERE.parent / "experiments")]

import audit                                                               # noqa: E402
import published_counts                                                    # noqa: E402
import synthetic                                                           # noqa: E402
from baselines import rules, run as other, structures                      # noqa: E402
from exact_parent import clusters, find_parents, scan, tree as kd          # noqa: E402
from exact_parent.api import log10_eta_years_km, run_threads               # noqa: E402
from exact_parent.arithmetic import EMIN, SUB, cell, lower_table, positions, spatial_factor   # noqa: E402


class Metric(unittest.TestCase):
    def test_formula_with_other_settings_lag_and_distance(self):
        t, lat, lon, m = synthetic.etas(800, 6)
        la, lo, d, w, floor = np.radians(lat), np.radians(lon), 2.3, 0.7, 3000.0
        got = find_parents(t, lat, lon, m, d=d, w=w, r_min=floor)
        for i in range(1, 800):
            a = np.sin((la[:i] - la[i]) / 2) ** 2 + np.cos(la[:i]) * np.cos(la[i]) * np.sin((lo[:i] - lo[i]) / 2) ** 2
            r = np.maximum(2 * 6_367_300 * np.arcsin(np.sqrt(a)), floor)
            eta = (t[i] - t[:i]) * 1e-6 * r ** d * 10.0 ** (-w * m[:i])
            p = int(np.argmin(eta))
            self.assertEqual(p, got.parent[i])
            np.testing.assert_allclose([got.eta[i], got.lag_s[i], got.distance_m[i]], [eta[p], (t[i] - t[p]) * 1e-6, r[p]], rtol=1e-6)

    def test_hypocentral_distance_is_a_straight_line(self):
        got = find_parents([0, 1], [0.0, 0.0], [0.0, 90.0], [1.0, 1.0], [0.0, 100.0])
        self.assertAlmostEqual(got.distance_m[1], 1000 * np.hypot(6367.3, 6267.3), places=3)
        self.assertAlmostEqual(got.eta[1] / (1e-6 * got.distance_m[1] ** 1.6 * 0.1), 1, places=12)

    def test_queries_equal_to_the_catalogue(self):
        for c in (synthetic.etas(300, 4), (*synthetic.etas(300, 4), np.linspace(0, 30, 300))):
            a, b = find_parents(*c), find_parents(*c, queries=(*c[:3], *c[4:]))
            self.assertTrue((a.parent == b.parent).all() and (a.eta == b.eta).all())

    def test_one_antimeridian(self):
        self.assertEqual(find_parents([0, 1], [10.0, 10.0], [180.0, -180.0], [1.0, 1.0]).eta[1], 0.0)

    def test_units(self):
        self.assertAlmostEqual(log10_eta_years_km(31_557_600.0 * 1000.0 ** 1.6, 1.6), 0.0, places=12)


class Ties(unittest.TestCase):
    def test_equal_positive_eta(self):
        """Simultaneous equal events at the same distance north and south: the first of the catalogue is the parent."""
        for lat in ((1.0, -1.0, 0.0), (-1.0, 1.0, 0.0)):
            c = (np.array([0, 0, 1]), np.array(lat), np.zeros(3), np.ones(3))
            for options in (dict(leaf=1), dict(leaf=2), dict(leaf=3), dict(method="scan"), dict(method="definition")):
                self.assertEqual(find_parents(*c, **options).parent[2], 0, options)
        for lat in ((1.0, -1.0), (-1.0, 1.0)):
            c = (np.repeat([0, 1], (8, 1)), np.r_[np.repeat(lat, 4), 0.0], np.zeros(9), np.ones(9))
            for name, options in (("strips", {}), ("strips", dict(running=True, stop_outward=True)), ("forest", dict(base=8, leaf=2)),
                                  ("forest", dict(base=32, leaf=2)), ("bands", dict(leaf=1)), ("bands", dict(leaf=8)), ("spacetime", dict(leaf=1)),
                                  ("spacetime", dict(leaf=8))):
                self.assertEqual(other.find_parents(name, *c, **options).parent[8], 0, name)

    def test_a_bound_equal_to_the_value(self):
        """Weights near 1e-314 have few digits: the margin of the table is lost, and the bound of a node equals the eta of its events. They
        are simultaneous and lie at distinct places nearer than the floor, in every order."""
        for n in (2, 3, 4):
            for order in itertools.permutations(range(n)):
                c = (np.repeat([0, 1], (n, 1)), np.r_[np.array(order) * 1e-6, 0.0], np.zeros(n + 1), np.full(n + 1, 3.14))
                for leaf in (1, 2):
                    self.assertEqual(find_parents(*c, w=100.0, r_min=10.0, leaf=leaf).parent[n], 0, (order, leaf))

    def test_one_epicentre_split_by_magnitude(self):
        """Every bound is zero, like eta, and the first event may lie in any node of the space-time tree."""
        for magnitudes in itertools.permutations(range(4)):
            got = other.find_parents("spacetime", np.arange(4), np.zeros(4), np.zeros(4), np.array(magnitudes, float), leaf=1, time_scale=0.0,
                                     magnitude_scale=1.0)
            self.assertEqual(got.parent.tolist(), [-1, 0, 0, 0], magnitudes)


class Margins(unittest.TestCase):
    """The allowances for rounding on which the proof rests."""

    def test_arcsine_argument_above_one(self):
        """Antipodal events can give a squared chord a few units above 4, whose square root is above 2 from the second unit on."""
        self.assertTrue(np.isfinite(spatial_factor(4.000000000000002, 1.6, 0.0, True)))

    def test_table(self):
        edges = 2.0 ** np.repeat(np.arange(EMIN, 2), 1 << SUB) * np.tile(1 + np.arange(1 << SUB) / (1 << SUB), 2 - EMIN)
        table = lower_table(1.6, 0.0, True)
        low, top = np.array([table[cell(v)] for v in edges]), np.array([spatial_factor(v, 1.6, 0.0, True) for v in edges])
        self.assertTrue((low <= top * (1 - 2.0 ** -41)).all())

    def test_guard_of_the_filter(self):
        """At powers of two the bound of the filter is attained, so that only the guard keeps the first of two equal candidates."""
        self.assertGreater(scan.GUARD, 700)
        for k in range(8, 40):
            for j in range(6, 24):
                lat = np.degrees(2 * np.arcsin(2.0 ** -(j + 1)))
                got = find_parents(np.array([0, 0, 2 ** k]), [lat, -lat, 0.0], np.zeros(3), np.zeros(3), method="scan")
                self.assertEqual(got.parent[2], 0, (k, j))

    def test_values_below_the_normal_floats(self):
        """Squared chords and weights that are zero or subnormal in single precision."""
        rng = np.random.default_rng(1)
        t = np.sort(rng.integers(0, 10 ** 6, 300))
        near = (t, rng.integers(0, 40, 300) * 1e-20, rng.integers(0, 40, 300) * 1e-20, np.round(rng.uniform(1, 3, 300), 1))
        large = (t, rng.uniform(30, 38, 300), rng.uniform(-122, -113, 300), np.round(rng.uniform(7.5, 9.5, 300), 1))
        for c, w in ((near, 1.0), (large, 5.0)):
            a, b = find_parents(*c, w=w, method="scan"), find_parents(*c, w=w, method="definition")
            self.assertTrue((a.parent == b.parent).all() and (a.eta == b.eta).all())

    def test_edges_of_the_strips(self):
        rng = np.random.default_rng(5)
        lat, lon = np.sort(rng.uniform(30, 38, 400)), np.full(400, -117.0)
        xyz, f = positions(lat, lon), 10.0 ** -rng.uniform(1, 5, 400)
        strips = structures.strips_build(np.arange(400.0), xyz, f, lat, 20, False)
        for b in range(20):
            self.assertEqual(set(strips.mark[strips.start[b]:strips.start[b + 1], 2]), {f[20 * b:20 * b + 20].min()})      # one value per strip
            for i in range(0, 400, 3):
                if not lat[20 * b] <= lat[i] <= lat[20 * b + 19]:
                    edge = strips.north if lat[i] > lat[20 * b + 19] else strips.south
                    nearest = min(((xyz[j] - xyz[i]) ** 2).sum() for j in (20 * b, 20 * b + 19))
                    self.assertLessEqual(structures._edge_gap(edge, b, np.hypot(xyz[i, 0], xyz[i, 1]), xyz[i, 2]), nearest)


class Reading(unittest.TestCase):
    def test_every_way_to_leave_an_event(self):
        """Five events of one group at 1.2, 1, 3, 9 and 5 m of the query, 90, 60, 40, 20 and 10 ticks before it, with d = 1.

        Read backwards: 10 x 1 x 5 = 50 is the best so far; 20 x 3 already exceeds it at 1 m, the least distance of the group; 40 x 1 x 3
        exceeds it at its own distance; 60 x 0.5 x 1 = 30 is better; and 90 x 0.4 exceeds that at 1 m, which ends the reading."""
        t, f, metres = np.array([10.0, 40, 60, 80, 90]), np.array([0.4, 0.5, 1, 3, 1]), np.array([1.2, 1, 3, 9, 5])
        xyz, order = np.zeros((5, 3)), np.arange(5)
        xyz[:, 0] = metres / 6_367_300
        place, mark = np.empty((5, 3)), np.empty((5, 3))
        kd.arrange.py_func(t, xyz, f, order, 0, 5, place, mark)
        self.assertEqual(mark.tolist(), [[a, b, 0.4] for a, b in zip(t, f)])
        kd.arrange.py_func(t, xyz, f[::-1].copy(), order, 0, 5, place.copy(), other_mark := mark.copy())
        self.assertEqual(other_mark[:, 2].tolist(), [1, 1, 1, 0.5, 0.4])                           # the smallest weight so far
        for omit, parent, eta, pairs, exact in ((-1, 1, 30.0, 4, 2), (1, 0, 43.2, 5, 2)):
            counts = np.zeros(6, np.int64)
            best, p = kd.read_backwards.py_func(order, place, mark, 0, 5, 1 - 1e-9, 100.0, 0.0, 0.0, 0.0, omit, 1.0, 0.0, False,
                                                lower_table(1.0, 0.0, False), np.inf, -1, counts)
            self.assertEqual((p, counts[kd.PAIRS], counts[kd.EXACT]), (parent, pairs, exact))
            self.assertAlmostEqual(best, eta, places=9)


class Counters(unittest.TestCase):
    def test_pairs(self):
        """In a single leaf, whose distance bound is zero, every earlier event is read."""
        c = synthetic.etas(700, 3)
        every = int(np.searchsorted(c[0], c[0], "left").sum())
        self.assertEqual(find_parents(*c, method="scan").info["pairs"], every)
        self.assertEqual(find_parents(*c, leaf=700).info["pairs"], every)

    def test_without_magnitudes_a_node_keeps_one_pair(self):
        """With w = 0 the frontier is the pair of maxima, whatever its capacity: the same work."""
        one, four = (find_parents(*synthetic.etas(3000, 8), w=0.0, r_min=10.0, cap=cap).info for cap in (1, 4))
        self.assertEqual([one[k] for k in kd.COUNTERS], [four[k] for k in kd.COUNTERS])

    def test_poorer_bounds_are_poorer(self):
        c, targets = synthetic.etas(3000, 3), np.arange(3000)
        pairs = {use: other.ablation(*c, use, cap=4, leaf=8, targets=targets).info["pairs"] for use in (kd.FRONTIER, kd.SPACE, kd.SPACE_TIME, kd.SPACE_MAGNITUDE)}
        self.assertTrue(all(pairs[use] > 1.1 * pairs[kd.FRONTIER] for use in pairs if use != kd.FRONTIER), pairs)
        self.assertEqual(len(set(pairs.values())), 4, pairs)


class TwoEvents(unittest.TestCase):
    def test_both_sides_of_every_rule(self):
        """(lag in s, distance in km, magnitude of the first and of the second event, admitted), from the published rules."""
        year = 365 * 86_400
        cases = {"horizon": ((31_547, 1, 2, 2, True), (31_548, 1, 2, 2, False), (50, 1, 0, 0, True), (50.000001, 1, 0, 0, False)),
                 "500 km": ((1e6, 499.9, 2, 2, True), (1e6, 500.1, 2, 2, False)), "20 km": ((1e6, 19.99, 2, 2, True), (1e6, 20.01, 2, 2, False)),
                 "20 years": ((20 * year, 1, 2, 2, True), (20 * year + 1, 1, 2, 2, False)),
                 "parent not smaller": ((1e6, 1, 2, 2, True), (1e6, 1, 1.9, 2, False)),
                 "travel time": ((17, 100, 2, 2, True), (16, 100, 2, 2, False), (1700, 10_000, 2, 2, True), (1600, 10_000, 2, 2, False)),
                 "skipped": ((1e6, 1, 2, 2, True), (1e6, 0, 2, 2, False))}
        self.assertEqual(set(cases) | {"previous 5000"}, set(rules.RESTRICTIONS) | {"skipped"})
        for name, rows in cases.items():
            for lag, km, first, second, admitted in rows:
                parent, *_ = rules.apply(name, np.array([0, round(lag * 1e6)]), np.array([0.0, np.degrees(km / 6367.3)]), np.zeros(2),
                                         np.array([first, second], float))
                self.assertEqual(parent[1], 0 if admitted else -1, (name, lag, km, first, second))

    def test_previous_rows(self):
        t, zero = np.arange(3) * 1_000_000, np.zeros(3)
        for rows, lat, expected in ((1, zero, [-1, 0, 1]), (2, zero + [0, 1, 0], [-1, 0, 0])):
            with unittest.mock.patch.dict(rules.ALL, {"previous 5000": {"previous": rows}}):
                self.assertEqual(rules.apply("previous 5000", t, lat, zero, np.array([5.0, 1.0, 1.0]))[0].tolist(), expected)
        self.assertEqual(rules.RESTRICTIONS["previous 5000"]["previous"], 5000)

    def test_order_of_equals(self):
        t, zero = np.arange(3) * 1_000_000, np.zeros(3)
        self.assertEqual(rules.apply("latest", t, zero, zero, zero)[0].tolist(), [-1, 0, 1])
        self.assertEqual(rules.apply("oldest", t, zero, zero, zero)[0].tolist(), [-1, 0, 0])
        for name in ("horizon", "500 km", "oldest"):                                # two equal events and a later one, at one epicentre with a floor
            self.assertEqual(rules.apply(name, np.array([0, 0, 1_000_000]), zero, zero, np.ones(3), r_min=10.0)[0].tolist(), [-1, -1, 0], name)

    def test_least_distances(self):
        """A pair at one epicentre, and one whose distance is 0.5, 5 and 50 m, one second apart."""
        t, zero = np.arange(2) * 1_000_000, np.zeros(2)
        for name, coincident, half, five, fifty, lag in (("coincident at 0.1 m", 0.1, 0.5, 5, 50, 1), ("coincident at 10 m", 10, 0.5, 5, 50, 1),
                                                         ("coincident at 10 m, 1 s added", 10, 0.5, 5, 50, 2), ("floor 1 m", 1, 1, 5, 50, 1),
                                                         ("floor 10 m", 10, 10, 10, 50, 1), ("floor 100 m", 100, 100, 100, 100, 1)):
            for metres, expected in ((0, coincident), (0.5, half), (5, five), (50, fifty)):
                eta = rules.apply(name, t, np.array([0.0, np.degrees(metres / 6_367_300)]), zero, zero)[1][1]
                self.assertAlmostEqual(eta / (lag * expected ** 1.6), 1, places=6, msg=(name, metres))

    def test_more_live_events_than_one_block(self):
        t, lat, lon, m = synthetic.etas(1200, 10)
        parent, eta, _ = rules.apply("horizon", t, lat, lon, m + 6)                 # nobody expires in the catalogue
        exact = find_parents(t, lat, lon, m + 6)
        self.assertTrue((parent == exact.parent).all() and (eta == exact.eta).all())


class Input(unittest.TestCase):
    def test_rejected(self):
        c = tuple(np.asarray(v) for v in ([0, 1], [0.0, 0.0], [0.0, 1.0], [1.0, 1.0]))
        for bad in ((np.array([0, 2 ** 53]), *c[1:]), (c[0], c[1], np.array([0.0, 361.0]), c[3]), (*c[:3], c[3][:1])):
            with self.assertRaises(ValueError):
                find_parents(*bad)
        for structure in other.DEFAULTS:
            with self.assertRaisesRegex(ValueError, "no events"):
                other.find_parents(structure, *np.zeros((4, 0)))

    def test_an_error_in_a_thread_is_raised(self):
        def work(pending):
            raise MemoryError
        with self.assertRaises(MemoryError):
            run_threads(range(2), 2, work)


class Clusters(unittest.TestCase):
    def test_strong_links(self):
        parent, log_eta = np.array([-1, 0, 1, 2]), np.array([np.inf, -6.0, -5.0, -4.0])
        totals, strong, *_ = clusters.summary(parent, log_eta, np.ones(4), -5.0)
        self.assertEqual(strong.tolist(), [False, True, False, False])                  # below the threshold, not at it
        self.assertEqual((totals["strong_links"], totals["events"]), (1, 4))

    def test_the_fit_is_converged(self):
        rng = np.random.default_rng(13)
        x = np.r_[rng.normal(-5, 1.5, 4000), rng.normal(-3, 0.8, 6000)]
        self.assertAlmostEqual(clusters.two_normals(x)["crossing"], clusters.two_normals(x, tolerance=1e-15)["crossing"], delta=1e-4)

    def test_the_best_start_is_kept(self):
        """Three populations: from the quartiles the fit stops at a poorer maximum of the likelihood."""
        rng = np.random.default_rng(2)
        x = np.r_[rng.normal(-12, 0.9, 3000), rng.normal(-6, 1.0, 2000), rng.normal(-2, 0.6, 5000)]
        place, count = np.unique(np.floor(x / clusters.BIN), return_counts=True)
        fits = [clusters._fit((place + 0.5) * clusters.BIN, count, start, 1e-12, 10_000) for start in clusters.STARTS]
        self.assertGreater(max(f[0] for f in fits), fits[0][0] + 1e-3)
        best = max(fits, key=lambda f: f[0])
        np.testing.assert_allclose(clusters.two_normals(x)["mean"], np.sort(best[1]), atol=1e-12)

    def test_no_crossing(self):
        """A narrow and a wide population with the same mean: the densities are not equal between the means."""
        rng = np.random.default_rng(1)
        self.assertIsNone(clusters.two_normals(np.r_[rng.normal(0, 0.3, 5000), rng.normal(0.02, 3, 5000)])["crossing"])


class Audit(unittest.TestCase):
    def test_counts(self):
        t, lat, lon, mag = np.arange(4) * 86_400_000_000, np.full(4, 60.0), np.array([0.0, 1.0, 1.0, 2.0]), np.array([5.0, 3.0, 2.0, 4.0])
        exact = np.array([-1, 0, 1, 2]), np.array([np.inf, 1.0, 1.0, 1e30])
        rule = np.array([-1, 0, -1, 2]), np.array([np.inf, 1.0, np.inf, 1e30])
        body, changed = audit.compare(exact, rule, (t, lat, lon, mag), 1.6, {"x": 5.0})
        self.assertEqual((body["linked_events"], body["changed_parents"], body["changed_eta"], body["left_without_parent"]), (3, 1, 1, 1))
        got = body["at_thresholds"]["x"]
        self.assertEqual(got["clustered_events"], 3)
        self.assertEqual(got["type_table"], [[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 1, 0], [1, 0, 0, 1]])    # rows: exact; an aftershock becomes single
        lost = audit.shape((t, lat, lon, mag), exact[0], np.array([False, True, False, False]))
        self.assertAlmostEqual(lost["distance_km"][2], 55.5649, places=3)                               # one degree of longitude at 60 N
        self.assertEqual((lost["lag_days"][2], lost["parent_magnitude"][2]), (1.0, 5.0))
        none, gained = (np.array([-1, -1]), np.full(2, np.inf)), (np.array([-1, 0]), np.array([np.inf, 1.0]))     # no exact parent to change
        body, changed = audit.compare(none, gained, (t[:2], lat[:2], lon[:2], mag[:2]), 1.6, {"x": 5.0})
        self.assertEqual((body["linked_events"], body["changed_parents"], int(changed.sum())), (0, 0, 0))

    def test_floor_and_threshold_of_each_group(self):
        """With coincident events eta = 0 appears among the conventions only, and one threshold, fitted without a floor, serves both groups."""
        t, lat, lon, m = synthetic.etas(3000, 3)
        lat[1::3], lon[1::3] = lat[::3], lon[::3]
        with unittest.mock.patch.object(audit, "load", return_value=(t, lat, lon, m)), unittest.mock.patch("builtins.print"):
            body = audit.audit("etas-x", None, 1.6, ("oldest", "500 km", "floor 10 m"), threads=1)
        two, one = body["groups"]["restrictions"], body["groups"]["conventions"]
        self.assertEqual((two["zero_eta"], two["floor_m"], one["floor_m"]), (0, 10.0, 0.0))
        self.assertGreater(one["zero_eta"], 0)
        self.assertEqual(one["rules"]["oldest"]["changed_eta"], 0)
        free, floored = (clusters.two_normals(log10_eta_years_km(find_parents(t, lat, lon, m, r_min=r).eta, 1.6))["crossing"] for r in (0.0, 10.0))
        self.assertGreater(abs(free - floored), 0.05)
        self.assertEqual([section["exact"]["mixture"]["threshold_log10"] for section in (two, one)], [free, free])
        sides = one["rules"]["floor 10 m"]["at_thresholds"]["refitted"]
        self.assertEqual((sides["exact"]["threshold_log10"], sides["rule"]["threshold_log10"]), (free, floored))              # each with its own
        self.assertEqual((set(two["rules"]["500 km"]["at_thresholds"]), set(one["rules"]["oldest"]["at_thresholds"])), ({"mixture"}, {"mixture", "refitted"}))
        json.dumps(body)

    def test_magnitude_cut(self):
        c = synthetic.etas(500, 3)
        c[3][:] = np.round(c[3], 1)
        with unittest.mock.patch.object(audit, "load", return_value=c), unittest.mock.patch("builtins.print"):
            body = audit.audit("etas-x", 2.3, 1.6, ("oldest",), threads=1)
        self.assertEqual((body["events"], body["min_magnitude"], list(body["groups"])), (sum(round(v * 10) >= 23 for v in c[3]), 2.3, ["conventions"]))


class Published(unittest.TestCase):
    def test_analyse(self):
        """Ten events along a parallel, one per day (two foreshocks, a mainshock, seven aftershocks), and two weakly linked ones far away."""
        near = np.arange(10)
        c = (np.arange(12) * 86_400_000_000, np.r_[np.full(10, 33.0), -40.0, -40.0], np.r_[-117.0 - near / 1000, 60.0, 61.2],
             np.array([2.0, 3.0, 5.0, 2.5, 3.0, 2.1, 2.2, 2.3, 2.4, 2.6, 4.0, 2.0]))
        with unittest.mock.patch.object(published_counts, "SEQUENCES", {"x": (2, 33.0, -117.002, 5.0, {})}):
            got = published_counts.analyse(c, 2, 0.0)
        self.assertEqual(got["classes"], [[1, 0, 6, 1], [0, 0, 1, 1], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0]])     # single, mainshock, aftershock, foreshock
        self.assertEqual([round(got[k] * n) for k, n in (("childless_all_links", 12), ("childless_strong_links", 12), ("childless_in_families", 9))], [8, 9, 7])
        s = got["sequences"]["x"]
        self.assertEqual((s["is_mainshock"], s["events"], s["foreshocks"], s["aftershocks"], got["families_of_10_below_7"]), (True, 10, 2, 7, 1))

    def test_the_nearest_of_the_similar_events(self):
        """The event of the paper, not a larger one nearby."""
        c = (np.arange(3) * 86_400_000_000, np.array([35.7, 36.0, 35.0]), np.array([-117.7, -117.6, 10.0]), np.array([5.1, 5.2, 5.1]))
        with unittest.mock.patch.object(published_counts, "SEQUENCES", {"x": (4, 35.71, -117.7, 5.12, {}), "y": (3, 36.0, -117.6, 5.2, {})}):
            got = published_counts.analyse(c, 4, 0.0)["sequences"]
        self.assertEqual((list(got), got["x"]["event"]["magnitude"]), (["x"], 5.1))


if __name__ == "__main__":
    unittest.main()
