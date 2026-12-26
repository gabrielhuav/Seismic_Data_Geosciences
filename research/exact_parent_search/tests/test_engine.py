"""Identity of every method with the definition, on inputs chosen to break an incorrect bound or tie rule.

    python -B -m unittest discover -s research/exact_parent_search/tests
"""
import pathlib
import sys
import unittest
import unittest.mock

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "python"), str(HERE.parent / "experiments")]

import audit                                                               # noqa: E402
from baselines import rules, run as other                                 # noqa: E402
from exact_parent import find_parents                                      # noqa: E402
from exact_parent import scan, tree as kd                                  # noqa: E402
from exact_parent.api import log10_eta_years_km, prepare, self_queries     # noqa: E402
from exact_parent.arithmetic import CELLS, EMIN, SUB, cell, lower_table, spatial_factor   # noqa: E402
from exact_parent.clusters import TYPES, depths, event_types, families, leaf_depth, summary, two_normals   # noqa: E402
import published_counts                                                    # noqa: E402
import synthetic                                                           # noqa: E402


def catalogues(rng, n):
    """Named (t_us, latitude, longitude, magnitude) cases, all synthetic."""
    t = np.sort(rng.integers(0, 10 ** 15, n))
    lat, lon = rng.uniform(30, 38, n), rng.uniform(-122, -113, n)
    m = np.round(rng.exponential(0.43, n) + 1.0, 1)
    yield "uniform", (t, lat, lon, m)
    yield "clustered", synthetic.etas(n, int(rng.integers(1 << 30)))
    yield "coarse times (many equal)", (np.sort(rng.integers(0, max(2, n // 3), n)) * 1_000_000, lat, lon, m)
    yield "all times equal", (np.zeros(n, np.int64), lat, lon, m)
    yield "few epicentres", (t, np.round(lat), np.round(lon), m)
    yield "one epicentre", (t, np.full(n, 35.0), np.full(n, -117.0), m)
    yield "one epicentre, equal magnitudes, regular times", (np.arange(n, dtype=np.int64) * 10 ** 9, np.full(n, 35.0), np.full(n, -117.0), np.full(n, 3.0))
    yield "coincident pairs", (t, np.repeat(lat[:(n + 1) // 2], 2)[:n], np.repeat(lon[:(n + 1) // 2], 2)[:n], m)
    yield "magnitudes decrease", (t, lat, lon, np.linspace(8.0, 0.0, n))
    yield "magnitudes increase", (t, lat, lon, np.linspace(-1.0, 8.0, n))
    yield "negative and extreme magnitudes", (t, lat, lon, rng.uniform(-3.0, 9.5, n))
    yield "antimeridian", (t, rng.uniform(-45, -30, n), (rng.uniform(170, 190, n) + 180) % 360 - 180, m)
    yield "poles and antipodes", (t, rng.choice([-90.0, 90.0, 0.0, 89.999999], n), rng.choice([-180.0, 180.0, 0.0, 90.0], n), m)
    yield "one pole, many longitudes", (t, np.full(n, 90.0), rng.uniform(-180, 180, n), m)          # chords near 1e-17
    yield "metres apart", (t, 35 + rng.integers(0, 4, n) * 1e-5, -117 + rng.integers(0, 4, n) * 1e-5, m)
    yield "below a nanometre", (t, 35 + rng.integers(0, 3, n) * 7.2e-15, -117 + rng.integers(0, 3, n) * 1.5e-14, m)


class Identity(unittest.TestCase):
    def same(self, a, b, label):
        np.testing.assert_array_equal(a.parent, b.parent, label)
        self.assertTrue((a.eta == b.eta).all(), label)

    def test_every_method_equals_the_definition(self):
        rng = np.random.default_rng(20261221)
        settings = [dict(), dict(w=0.0), dict(w=1.5, d=2.3), dict(d=1.0, r_min=10.0), dict(w=0.7, d=3.0, r_min=1.0), dict(w=-0.5)]
        for n in (1, 2, 3, 33, 400, 1500):
            for name, c in catalogues(rng, n):
                for keywords in settings if n <= 400 else settings[:1] + settings[3:4]:
                    truth = find_parents(*c, method="definition", **keywords)
                    label = f"{name} n={n} {keywords}"
                    self.same(find_parents(*c, method="scan", **keywords), truth, "scan " + label)
                    for leaf, cap in ((1, 1), (2, 64), (32, 4), (5, 2)):
                        self.same(find_parents(*c, leaf=leaf, cap=cap, **keywords), truth, f"index {leaf} {cap} " + label)
                    self.same(find_parents(*c, threads=3, chunk=37, **keywords), truth, "threads " + label)
                    self.same(other.find_parents("strips", *c, **keywords), truth, "strips " + label)
                    self.same(other.find_parents("strips", *c, factor=0.6, running=True, stop_outward=True, threads=2, **keywords), truth,
                              "strips " + label)
                    self.same(other.find_parents("forest", *c, **keywords), truth, "forest " + label)
                    self.same(other.find_parents("forest", *c, base=8, leaf=2, cap=1, threads=2, **keywords), truth, "forest " + label)
                    self.same(other.find_parents("bands", *c, **keywords), truth, "bands " + label)
                    self.same(other.find_parents("bands", *c, width=0.1, cap=4, **keywords), truth, "narrow bands " + label)     # roots are leaves
                    self.same(other.find_parents("spacetime", *c, magnitude_scale=0.5, **keywords), truth, "space-time " + label)
                    self.same(other.find_parents("spacetime", *c, leaf=2, time_scale=0.1, **keywords), truth, "space-time, small leaves " + label)

    def test_poorer_bounds_are_exact_too(self):
        rng = np.random.default_rng(1)
        for name, c in catalogues(rng, 600):
            truth, targets = find_parents(*c, method="definition"), np.arange(0, 600, 7)
            for use in (kd.SPACE, kd.SPACE_TIME, kd.SPACE_MAGNITUDE):
                got = other.ablation(*c, use, cap=4, leaf=8, targets=targets)
                np.testing.assert_array_equal(got.parent[targets], truth.parent[targets], name)

    def test_hypocentral_distance(self):
        rng = np.random.default_rng(2)
        for name, c in catalogues(rng, 500):
            for depth in (rng.uniform(-3, 40, 500), rng.choice([0.0, 10.0], 500)):
                truth = find_parents(*c, depth, method="definition", d=2.5, r_min=1.0)
                self.same(find_parents(*c, depth, d=2.5, r_min=1.0), truth, name)
                self.same(find_parents(*c, depth, d=2.5, r_min=1.0, method="scan"), truth, name)

    def test_other_queries_and_exclusion(self):
        rng = np.random.default_rng(3)
        for name, c in catalogues(rng, 700):
            order = rng.permutation(700)[:300]                               # unsorted queries, before and after the catalogue
            queries = (c[0][order] + rng.integers(-10 ** 14, 10 ** 14, 300), c[1][order], c[2][order])
            truth = find_parents(*c, queries=queries, exclude=order, method="definition")
            self.assertFalse((truth.parent == order).any())
            self.same(find_parents(*c, queries=queries, exclude=order), truth, name)
            self.same(find_parents(*c, queries=queries, exclude=order, threads=4, chunk=11), truth, name)
            self.same(find_parents(*c, queries=queries, exclude=order, method="scan"), truth, name)

    def test_float_times(self):
        t, lat, lon, m = synthetic.etas(3000, 5)
        years = t / 31_557_600e6 + 1970.0
        truth = find_parents(years, lat, lon, m, method="definition", tick_s=31_557_600.0)
        self.same(find_parents(years, lat, lon, m, tick_s=31_557_600.0), truth, "years")
        self.assertEqual((find_parents(t, lat, lon, m).parent != truth.parent).sum(), 0)

    def test_definition_is_the_formula(self):
        """An independent evaluation with haversines, in extended precision where the platform has it."""
        t, lat, lon, m = synthetic.etas(800, 6)
        got = find_parents(t, lat, lon, m)
        la, lo = np.radians(lat.astype(np.longdouble)), np.radians(lon.astype(np.longdouble))
        for i in range(1, 800):
            a = np.sin((la[:i] - la[i]) / 2) ** 2 + np.cos(la[:i]) * np.cos(la[i]) * np.sin((lo[:i] - lo[i]) / 2) ** 2
            eta = (t[i] - t[:i]) * 1e-6 * (2 * 6_367_300 * np.arcsin(np.sqrt(a))) ** np.longdouble(1.6) * 10.0 ** -m[:i]
            self.assertEqual(int(np.argmin(eta)), got.parent[i])
            self.assertLess(abs(float(eta.min()) / got.eta[i] - 1), 1e-9)


class Bounds(unittest.TestCase):
    def test_table_never_exceeds_the_factor(self):
        rng = np.random.default_rng(7)
        c2 = np.concatenate([2.0 ** rng.uniform(-90, 2, 200_000), [0.0, 4.0, np.nextafter(4.0, 5.0), 2.0 ** EMIN]])
        edges = 2.0 ** np.repeat(np.arange(EMIN, 2), 1 << SUB) * np.tile(1 + np.arange(1 << SUB) / (1 << SUB), 2 - EMIN)
        c2 = np.concatenate([c2, edges, np.nextafter(edges, 0), np.nextafter(edges, 9)])
        for arc in (True, False):
            for d in (0.5, 1.6, 3.0):
                for r_min in (0.0, 10.0):
                    table = lower_table(d, r_min, arc)
                    self.assertEqual(len(table), CELLS)
                    self.assertTrue((np.diff(table) >= 0).all())
                    low = np.array([table[cell(v)] for v in c2])
                    top = np.array([spatial_factor(v, d, r_min, arc) for v in c2])
                    self.assertTrue((low <= top).all())
                    near = (c2 > 1e-20) & (c2 < 1)                          # tight: one cell is 1/64 in c2
                    self.assertGreater((low[near] / top[near]).min(), 1 - 1.1 * d / 2 / (1 << SUB))

    def test_frontier_covers_the_active_events(self):
        """At any query time no frontier value may exceed the value of an active event; one entry per node is the pair of maxima."""
        rng = np.random.default_rng(8)
        for cap in (1, 2, 3, 4, 7, 64):
            t = np.sort(rng.integers(0, 10 ** 6, 300)).astype(np.float64)
            f = 10.0 ** -np.round(rng.exponential(0.5, 300), 1)
            xyz = rng.normal(size=(300, 3))
            tree = kd.build(t, xyz, f, 8)
            for s in (1, 50, 299):
                state = kd.empty_state(tree, cap)
                kd.activate_prefix(tree, state, s)
                for k in range(len(tree.start)):
                    j = np.sort(tree.order[tree.start[k]:tree.stop[k]])
                    j, c = j[j < s], state.size[k]
                    self.assertEqual(c == 0, len(j) == 0)
                    if c == 0:
                        continue
                    T, F = state.time[k, :c], state.weight[k, :c]
                    self.assertTrue((np.diff(T) >= 0).all() and (np.diff(F) > 0).all())
                    for now in (t[s - 1] + 1, t[s - 1] + 1e3, 1e9):
                        exact, bound = ((now - t[j]) * f[j]).min(), ((now - T) * F).min()
                        self.assertLessEqual(bound, exact)
                        if cap == 64:
                            self.assertEqual(bound, exact)
                    if cap == 1:
                        self.assertEqual((T[0], F[0]), (t[j].max(), f[j].min()))

    def test_single_precision_filter_is_a_lower_bound(self):
        rng = np.random.default_rng(9)
        n = scan.BLOCK
        c2, g, low = (np.empty(n, np.float32) for _ in range(3))
        for d in (0.3, 1.6, 3.0):
            for scale in (1e-9, 1e-4, 0.3):
                t, f = np.sort(rng.uniform(0, 1e15, n)), 10.0 ** -rng.uniform(-2, 9, n)
                x, y, z = rng.normal(0, scale, (3, n))
                scan.filter_block(1.1e15, 0.0, 0.0, 0.0, t, x, y, z, f, n, c2, g, c2.view(np.int32), g.view(np.int32), low, np.float32(d / 2))
                for o in range(n):
                    value = (1.1e15 - t[o]) * f[o] * spatial_factor(min(4.0, x[o] ** 2 + y[o] ** 2 + z[o] ** 2), d, 0.0, True)
                    self.assertLessEqual(low[o], scan.filter_limit(value, d) - scan.GUARD + 700)


class Rules(unittest.TestCase):
    def test_rules_match_a_plain_loop(self):
        """Every rule of the audit against a loop that applies its definition candidate by candidate."""
        t, lat, lon, m = synthetic.etas(1200, 10)
        rng = np.random.default_rng(11)
        lat[1::5], lon[1::5] = lat[::5], lon[::5]                                        # coincident epicentres
        t[2::7] = t[1::7][:len(t[2::7])]                                                 # simultaneous events
        m = np.where(rng.random(1200) < 0.02, m + 3, m)
        lat[600:], lon[600:] = lat[600:] * -0.9, lon[600:] + 40                          # some far away
        for name, rule in rules.ALL.items():
            rule = dict(rule)
            if "previous" in rule:
                rule["previous"] = 150
            if "km_per_s" in rule:
                rule["km_per_s"] = 1e-4
            if "days" in rule:
                rule["days"] = 400.0
            with unittest.mock.patch.dict(rules.ALL, {name: rule}):
                parent, eta, _ = rules.apply(name, t, lat, lon, m, r_min=5.0, threads=2)
            la, lo = lat, lon
            if "noise_deg" in rule:
                noise = np.random.default_rng(rules.NOISE_SEED).normal(0.0, rule["noise_deg"], (2, 1200))
                la, lo = lat + noise[0], lon + noise[1]
            events, _ = prepare(t, la, lo, m, 1.0)
            floor, added = rule.get("floor_m", 5.0), rule.get("added_s", 0.0) * 1e6
            changed = 0
            for i in range(1200):
                best, p = np.inf, -1
                for j in range(i):
                    lag = events.t[i] - events.t[j] + added
                    if lag <= 0:
                        continue
                    dx, dy, dz = events.xyz[j] - events.xyz[i]
                    c2 = dx * dx + dy * dy + dz * dz
                    metres = 2 * 6_367_300.0 * np.arcsin(min(1.0, np.sqrt(c2) / 2))
                    if "horizon" in rule and events.t[j] + 50e6 * 10.0 ** (1.4 * m[j]) < events.t[i]:
                        continue
                    if "previous" in rule and j < i - rule["previous"]:
                        continue
                    if "km" in rule and metres >= rule["km"] * 1000:
                        continue
                    if "days" in rule and lag > rule["days"] * 86_400e6:
                        continue
                    if "not_smaller" in rule and m[j] < m[i]:
                        continue
                    if "km_per_s" in rule and metres > rule["km_per_s"] * 1000 * lag * 1e-6:
                        continue
                    if "skip_coincident" in rule and c2 == 0:
                        continue
                    v = lag * events.f[j] * spatial_factor(c2, 1.6, rule.get("coincident_m", floor) if c2 == 0 else floor, True)
                    if v < best or (v == best and "latest" in rule):
                        best, p = v, j
                self.assertEqual((parent[i], eta[i]), (p, best * 1e-6), f"{name} {i}")


class Clusters(unittest.TestCase):
    """Families, event types and the counts of the audit against plain Python written from their definitions."""

    @staticmethod
    def plain(parent, strong, magnitude, choose=min):
        n = len(parent)
        member = {i: {i} for i in range(n)}                                             # merge the sets of every strong link
        for i in range(n):
            if strong[i]:
                union = member[i] | member[parent[i]]
                for j in union:
                    member[j] = union
        kind, main = [], []
        for i in range(n):
            largest = max(magnitude[j] for j in member[i])
            first = choose(j for j in member[i] if magnitude[j] == largest)
            main.append(first)
            kind.append("single" if len(member[i]) == 1 else "foreshock" if i < first else "mainshock" if i == first else "aftershock")
        return member, kind, main

    def test_families_types_and_audit_counts(self):
        rng = np.random.default_rng(12)
        for n in (1, 2, 60, 400):
            for case in range(6):
                magnitude = np.round(rng.exponential(0.6, n) + 2, 1)                     # many equal magnitudes
                links = []
                for _ in range(2):
                    parent = np.array([-1] + [int(rng.integers(max(0, i - 9), i)) for i in range(1, n)])
                    eta = np.where(parent < 0, np.inf, 10.0 ** rng.normal(8, 3, n))
                    links.append((parent, eta))
                threshold = float(np.median(log10_eta_years_km(links[0][1], 1.6)[1:])) if n > 1 else 0.0
                seen = []
                for parent, eta in links:
                    log_eta = log10_eta_years_km(eta, 1.6)
                    totals, strong, root, kind, main = summary(parent, log_eta, magnitude, threshold)
                    member, plain_kind, plain_main = self.plain(parent, strong, magnitude)
                    self.assertEqual([TYPES[k] for k in kind], plain_kind)
                    self.assertEqual(main.tolist(), plain_main)
                    self.assertTrue(all(root[i] == min(member[i]) for i in range(n)))
                    self.assertEqual(totals["largest_family"], max(map(len, member.values())))
                    self.assertEqual((totals["singles"], totals["families"], totals["foreshocks"], totals["aftershocks"]),
                                     tuple(plain_kind.count(k) for k in ("single", "mainshock", "foreshock", "aftershock")))
                    steps = [0] * n
                    for i in range(n):
                        j = i
                        while strong[j]:
                            steps[i], j = steps[i] + 1, parent[j]
                    self.assertEqual(depths(parent, strong).tolist(), steps)
                    childless = [i for i in range(n) if not any(strong[j] and parent[j] == i for j in range(n))]
                    leaf = {i: np.mean([steps[j] for j in childless if j in member[i]]) for i in range(n)}
                    average = leaf_depth(parent, strong, root)
                    self.assertTrue(all(abs(average[root[i]] - leaf[i]) < 1e-12 for i in range(n)))
                    _, last_kind, last_main = self.plain(parent, strong, magnitude, max)
                    other, last = event_types(root, magnitude, last=True)
                    self.assertEqual(([TYPES[k] for k in other], last.tolist()), (last_kind, last_main))
                    tie = audit.equal_mainshocks(root, kind, magnitude)
                    groups = {frozenset(s) for s in member.values() if len(s) > 1}
                    self.assertEqual(tie["families_with_equal_largest"], sum(sum(magnitude[j] == max(magnitude[list(s)]) for j in s) > 1 for s in groups))
                    self.assertEqual((tie["families"], tie["types_changed"]), (len(groups), sum(x != y for x, y in zip(plain_kind, last_kind))))
                    self.assertEqual(tie["foreshocks"], [k.count("foreshock") for k in (plain_kind, last_kind)])
                    seen.append((parent, strong, root, member, plain_kind, plain_main, leaf))
                a, b = seen
                with unittest.mock.patch.object(audit, "LARGE", 4):
                    body, changed = audit.compare(*links, (None, None, None, magnitude), 1.6, {"x": threshold, "two": (threshold, threshold + 1.0)})
                got = body["at_thresholds"]["x"]
                self.assertEqual(body["at_thresholds"]["two"]["exact"], got["exact"])
                self.assertEqual(body["at_thresholds"]["two"]["rule"], summary(links[1][0], log10_eta_years_km(links[1][1], 1.6), magnitude, threshold + 1.0)[0])
                retyped = [i for i in range(n) if a[4][i] != b[4][i]]
                self.assertEqual(got["types_changed_in_one_family"], max((sum(j in retyped for j in s) for side in (a, b) for s in side[3].values()), default=0))
                large = {min(s) for s in a[3].values() if len(s) >= 4}
                self.assertEqual((got["large_families"], got["leaf_depth_changed"]), (len(large), sum(abs(a[6][i] - b[6][i]) > 0.5 for i in large)))
                chief = [[side[5][i] == i for i in range(n)] for side in (a, b)]
                between = [[lo <= m + 1e-9 < hi for m in magnitude] for lo, hi in ((4, 5), (5, 6), (6, 11))]
                self.assertEqual(got["mainshocks_by_magnitude"], [[sum(x and y for x, y in zip(chief[0], k)), sum(x and y for x, y in zip(chief[1], k)),
                                                                   sum(x != y and z for x, y, z in zip(*chief, k))] for k in between])
                self.assertEqual(body["changed_parents"], sum(a[0][i] != b[0][i] for i in range(n)))
                self.assertEqual(got["types_changed"], sum(x != y for x, y in zip(a[4], b[4])))
                self.assertEqual(got["strong_links_changed"], sum(bool(a[1][i]) and a[0][i] != b[0][i] for i in range(n)))
                self.assertEqual(got["strong_links_lost"], sum(bool(a[1][i]) and not b[1][i] for i in range(n)))
                self.assertEqual(got["strong_links_gained"], sum(bool(b[1][i]) and not a[1][i] for i in range(n)))
                self.assertEqual(got["mainshock_changed"], sum(len(a[3][i]) > 1 and a[5][i] != b[5][i] for i in range(n)))
                whole = {frozenset(s) for s in b[3].values()}
                self.assertEqual(got["families_broken"], len({frozenset(s) for s in a[3].values() if len(s) > 1} - whole))

    def test_mixture_crossing(self):
        rng = np.random.default_rng(13)
        x = np.concatenate([rng.normal(-6, 0.8, 40_000), rng.normal(-2, 0.9, 60_000)])
        fit = two_normals(rng.permutation(x))
        np.testing.assert_allclose(fit["mean"], [-6, -2], atol=0.03)
        np.testing.assert_allclose(fit["sigma"], [0.8, 0.9], atol=0.03)
        np.testing.assert_allclose(fit["weight"], [0.4, 0.6], atol=0.01)
        density = [np.exp(-0.5 * ((fit["crossing"] - m) / s) ** 2) / s for s, m in zip(fit["sigma"], fit["mean"])]
        self.assertAlmostEqual(density[0], density[1], places=8)
        again = two_normals(np.concatenate([x, np.full(500, -np.inf)]))                       # eta = 0 is left out
        self.assertEqual(again["crossing"], fit["crossing"])
        self.assertIsNone(two_normals(np.array([-np.inf, -3.0]))["crossing"])

    def test_published_values_are_compared_at_their_decimals(self):
        got = published_counts.beside({"events": 12, "share": 0.71349, "other": 0.7135001}, {"events": 12, "share": 0.713, "other": 0.713})
        self.assertEqual([v["equal"] for v in got.values()], [True, True, False])
        self.assertFalse(published_counts.beside({"events": 13}, {"events": 12})["events"]["equal"])
        table = published_counts.beside({"classes": [[1, 2], [3, 5]]}, {"classes": [[1, 2], [3, 4]]})
        self.assertEqual([(k, v["equal"]) for k, v in table.items()], [("classes.0.0", True), ("classes.0.1", True), ("classes.1.0", True), ("classes.1.1", False)])


class Input(unittest.TestCase):
    def test_rejected(self):
        c = synthetic.etas(10, 1)
        bad = [(c[0][::-1], *c[1:]), (c[0], c[1], c[2], np.where(np.arange(10) == 3, np.nan, c[3])), (c[0], c[1][:9], *c[2:])]
        for args in bad:
            with self.assertRaises(ValueError):
                find_parents(*args)
        for keywords in (dict(d=0.0), dict(d=3.1), dict(r_min=-1.0), dict(method="guess"), dict(cap=0), dict(chunk=-1), dict(w=200.0), dict(depth_km=c[1] * 1e4),
                         dict(queries=(c[0] * 1.0, c[1], c[2])), dict(queries=(c[0], c[1] + 90.0, c[2]))):
            with self.assertRaises(ValueError):
                find_parents(*c, **keywords)
        with self.assertRaises(ValueError):
            find_parents(*c, exclude=np.full(10, -1))

    def test_infinite_proximities(self):
        """If every proximity of a query overflows it has no parent, in every method."""
        t, lat, lon = np.arange(40, dtype=np.int64) * 10 ** 9, np.linspace(30, 38, 40), np.linspace(-120, -115, 40)
        for m, some in ((np.full(40, -3.05), False), (np.where(np.arange(40) % 7 == 3, -2.9, -3.05), None)):
            truth = find_parents(t, lat, lon, m, w=100.0, method="definition")
            self.assertTrue(some is None or (truth.parent == -1).all())
            for got in [find_parents(t, lat, lon, m, w=100.0, method=k, leaf=2) for k in ("index", "scan")] + [
                    other.find_parents(k, t, lat, lon, m, w=100.0) for k in ("strips", "forest", "bands", "spacetime")]:
                np.testing.assert_array_equal(got.parent, truth.parent)
                np.testing.assert_array_equal(got.eta, truth.eta)

    def test_empty(self):
        self.assertEqual(len(find_parents(*(np.empty(0, np.int64), *[np.empty(0)] * 3)).parent), 0)


if __name__ == "__main__":
    unittest.main()
