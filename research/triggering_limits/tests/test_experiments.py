"""python -m unittest tests.test_experiments   (from the folder triggering_limits; needs the same card)

What test_model.py does not touch: catalogues longer than one launch of the card, the table of limits, the measures of section 6, the rules of section 7, the
seal, and every action of run.py from the catalogue to the decision, on small synthetic catalogues in a temporary folder."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest

import numpy as np
from scipy.integrate import quad
from scipy.stats import kstest

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / folder) for folder in ("python", "experiments")]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import card as C                                                               # noqa: E402
import common                                                                  # noqa: E402
import decide                                                                  # noqa: E402
import model as M                                                              # noqa: E402
import run                                                                     # noqa: E402
from test_model import DAY, LAW, on_card, rates, some                          # noqa: E402

DAYS, NEAR = "300 days, matched", "100 km, matched"


@contextlib.contextmanager
def moved_to(folder, **more):
    """The package, the catalogues and the arrays in a temporary folder."""
    names = dict(PACKAGE=folder, SEAL=folder / "FREEZE.json", PREPARED=folder, ARRAYS=folder / "arrays")
    old = [(module, name, getattr(module, name)) for module in (common, run) for name in (*names, *more) if hasattr(module, name)]
    for module, name, _ in old:
        setattr(module, name, {**names, **more}[name])
    common.sealed.cache_clear()
    try:
        yield
    finally:
        for module, name, value in old:
            setattr(module, name, value)
        common.sealed.cache_clear()


class Launches(unittest.TestCase):
    """The larger catalogues need several launches (8192 targets, 65536 sources); the events of test_model.py fit in one."""

    def test_many_launches_give_the_sums_of_one(self):
        e = some(3000, 11)
        k, weight, size = on_card(e), np.random.default_rng(2).random(3000), (C.BLOCK, C.STEP)
        for limit in (M.NONE, M.Limit(M.chord2(60.0), 300.0)):
            k.keep(limit.reach2, limit.longest)
            C.BLOCK, C.STEP = size
            one, smooth = k.sums(LAW), [k.smooth(weight, own) for own in (False, True)]
            C.BLOCK, C.STEP = 256, 1024
            many, smooth_many = k.sums(LAW), [k.smooth(weight, own) for own in (False, True)]
            C.BLOCK, C.STEP = size
            np.testing.assert_allclose(many, one, rtol=1e-12)
            np.testing.assert_allclose(smooth_many, smooth, rtol=1e-12)
        k.close()


class Catalogue(unittest.TestCase):
    def test_deep_events(self):
        """Only where SHALLOW says so, and not those without a depth; a deep event does not take the epicentre from a shallow one."""
        depth = np.array([0.0, 69.9, 70.0, 70.1, 300.0, np.nan, 100.0])
        latitude, magnitude = np.array([30.0, 31, 32, 33, 34, 35, 30]), np.array([4.0, 4, 4, 4, 4, 4, 5])
        for deepest, plain in (({"usgs-m35": 70.0}, [30.0, 31, 32, 35]), ({}, [31.0, 32, 33, 34, 35, 30])):
            with tempfile.TemporaryDirectory() as folder, moved_to(pathlib.Path(folder), SHALLOW=deepest):
                np.savez(pathlib.Path(folder) / "usgs-m35.npz", t_us=np.arange(7) * DAY, lat=latitude, lon=np.full(7, -100.0), mag=magnitude, depth=depth)
                self.assertEqual(common.load("usgs-m35", 3.0).latitude.tolist(), plain)
                self.assertEqual(common.load("usgs-m35", 3.0, deep=True).latitude.tolist(), [31, 32, 33, 34, 35, 30])

    def test_repeated_epicentres(self):
        """The largest event of each epicentre stays, the first one of several; kept on demand, the others move by about 0.5 km in each direction."""
        rng = np.random.default_rng(1)
        t, latitude, longitude, magnitude = rng.permutation(3000) * DAY, rng.uniform(33, 34, 3000), rng.uniform(-118, -117, 3000), np.round(rng.uniform(2, 4, 3000), 1)
        latitude[1000:2000], longitude[1000:2000] = latitude[:1000], longitude[:1000]
        latitude[2000:2200], longitude[2000:2200] = latitude[:200], longitude[:200]
        magnitude[5] = np.nan
        with tempfile.TemporaryDirectory() as folder, moved_to(pathlib.Path(folder)):
            np.savez(pathlib.Path(folder) / "usgs-m35.npz", t_us=t, lat=latitude, lon=longitude, mag=magnitude, depth=np.full(3000, np.nan))
            plain, all_of_them = common.load("usgs-m35", 3.0), common.load("usgs-m35", 3.0, repeated=True)
        order, best = [i for i in np.argsort(t) if magnitude[i] >= 3.0 - 1e-9], {}                         # false for the one without a magnitude
        for i in order:
            other = best.setdefault((latitude[i], longitude[i]), i)
            if magnitude[i] > magnitude[other]:
                best[latitude[i], longitude[i]] = i
        first = np.array([best[latitude[i], longitude[i]] == i for i in order])
        self.assertGreater((~first).sum(), 100)
        np.testing.assert_array_equal(plain.magnitude, magnitude[order][first])
        self.assertEqual((len(plain.m), len(all_of_them.m)), (first.sum(), len(first)))
        self.assertEqual(len(set(zip(plain.latitude, plain.longitude))), len(plain.m))
        np.testing.assert_array_equal(all_of_them.latitude[first], plain.latitude)
        self.assertEqual(len(set(zip(all_of_them.latitude, all_of_them.longitude))), len(first))
        step = (all_of_them.latitude - latitude[order])[~first] * 111.2 / 0.5
        self.assertGreater(kstest(step, "norm").pvalue, 1e-3)

    def test_table_of_limits(self):
        e = some(300, 4)._replace(span=20000.0)
        table, R = common.limits(e), M.RADIUS_KM
        chord = lambda km: (2 * R * np.sin(np.minimum(km / R, np.pi) / 2)) ** 2                                                    # noqa: E731
        rupture = 10 ** (0.59 * e.magnitude - 2.44)
        self.assertAlmostEqual(10 ** (0.59 * 7 - 2.44), 48.98, places=2)
        planned = {f"{x} lengths, whole": (chord(x * rupture), np.inf, False) for x in (50, 100, 1000)}
        planned.update({"100 lengths, matched": (chord(100 * rupture), np.inf, True), "2.5 lengths, matched": (chord(np.maximum(2.5 * rupture, 1.0)), np.inf, True),
                        "34 to 200 km, twice, whole": (chord(2 * (1.67 * 10 ** (0.5 * e.magnitude - 2) + 33.3)), np.inf, False),
                        "100 km, whole": (chord(100.0), np.inf, False), "500 days and 120 km, whole": (chord(120.0), 500, False)})
        planned.update({f"{x} km, matched": (chord(float(x)), np.inf, True) for x in (25, 50, 100, 200, 400)})
        planned.update({f"{x} days, matched": (np.inf, x, True) for x in (30, 100, 300, 1000, 3000)})
        planned.update({f"{x} days, whole": (np.inf, x, False) for x in (300, 1000, 3000)})
        planned.update({f"{d} days and {x} km, matched": (chord(float(x)), d, True) for d, x in ((300, 50), (300, 100), (3650, 400))})
        self.assertEqual(set(table), set(planned))
        for name, (reach2, longest, match) in planned.items():
            np.testing.assert_allclose(table[name].reach2, reach2, rtol=1e-9, err_msg=name)
            self.assertEqual((table[name].longest, table[name].match), (longest, match))
        self.assertTrue(set(common.FEW) | set(common.LATER) | {common.ENDS} <= set(table))
        self.assertFalse(common.fits_in(table["3650 days and 400 km, matched"], e._replace(span=3600.0)))
        self.assertTrue(common.fits_in(table["100 km, matched"], e._replace(span=10.0)))


class Measures(unittest.TestCase):
    def test_share_lost(self):
        """Against the integral of the law in time and over the rings of the sphere, with a law wide enough to notice where the sphere ends."""
        LAW = np.array([3.0, 0.9, 0.01, 1.03, 40.0, 0.3, 0.4])
        m, left, D, R = np.array([0.0, 1.5]), np.array([50.0, 4000.0]), LAW[4] * np.exp(LAW[5] * np.array([0.0, 1.5])), M.RADIUS_KM
        for limit in (M.Limit(M.chord2(40.0)), M.Limit(np.inf, 300.0), M.Limit(M.chord2(40.0), 300.0)):
            inside = everything = 0.0
            for i in range(2):
                time = lambda t: LAW[0] * np.exp(LAW[1] * m[i]) * quad(lambda y: LAW[2] * np.exp(y * (1 - LAW[3])), 0, np.log1p(t / LAW[2]))[0]   # noqa: E731
                ring = lambda a: LAW[6] / np.pi / D[i] ** 2 * (1 + (2 * R * np.sin(a / 2)) ** 2 / D[i] ** 2) ** (-1 - LAW[6]) * 2 * np.pi * R * R * np.sin(a)   # noqa: E731
                near = quad(ring, 0, 40.0 / R, points=[D[i] / R], epsrel=1e-10, limit=300)[0]
                far = near + quad(ring, 40.0 / R, np.pi, epsrel=1e-10, limit=300)[0]
                everything += time(left[i]) * far
                inside += time(min(left[i], limit.longest)) * (near if np.isfinite(limit.reach2) else far)
            self.assertAlmostEqual(M.lost(LAW, m, left, limit), 1 - inside / everything, delta=1e-6)

    def test_compared(self):
        """Four events; every measure worked out by hand from the definitions of section 6."""
        e = some(4, 1, box=(30, 0.02, 176, 0.02))
        ground = rates(e, LAW).sum(axis=1).mean()
        reference = dict(law=LAW, share=np.array([1.0, 0.3, 0.2, 0.1]), background=np.full(4, ground), origin=np.array([-1, 0, 1, 1]), log_likelihood=-10.0)
        limited = dict(reference, law=LAW * np.array([0.5, 1, 1, 1.3, 1, 1, 1]), share=np.array([1.0, 0.6, 0.2, 0.2]), background=ground * np.array([1.5, 1.5, 1.5, 2]), origin=np.array([-1, -1, 1, 1]),
                       log_likelihood=-12.0, pairs=5.0, expected=1.5, turns=3, passes=20, seconds=1.0, converged=True, last=(0.0, 0.0, 0.0))
        limit, left = M.Limit(np.inf, 300.0, True), e.span - e.day
        card = on_card(e)
        card.keep(limit.reach2, limit.longest)
        row, whole = run.compared(e, limit, limited, reference, card), run.compared(e, limit._replace(match=False), limited, reference, card)
        nearest = run.compared(e, None, limited, reference)
        card.close()
        self.assertAlmostEqual(row["change_percent"], 25.0)
        self.assertAlmostEqual(row["same_origin"], 0.75)
        self.assertAlmostEqual(row["mean_difference"], 0.1)
        self.assertAlmostEqual(row["background_ratio_quantiles_5_50_95"][1], 1.5)
        self.assertAlmostEqual(row["log_likelihood_gain"], -2.0)
        seen = 100 * M.lost(LAW, e.m, left, limit)
        self.assertGreater(seen, 0.1)
        self.assertAlmostEqual(row["lost_percent"], seen)
        self.assertAlmostEqual(row["lost_percent_by_its_own_law"], 100 * M.lost(limited["law"], e.m, left, limit))
        self.assertGreater(abs(row["lost_percent"] - row["lost_percent_by_its_own_law"]), 1.0)
        self.assertAlmostEqual(row["predicted_change_percent"], seen * 0.6 / 0.4)
        self.assertAlmostEqual(row["restored_change_percent"], 100 * ((1 - M.expected(limited["law"], e.m, left).sum() / 4) / 0.4 - 1))
        size, everything, within = np.digitize(e.magnitude, (5, 6, 7)), M.expected(LAW, e.m, left), M.expected(LAW, e.m, left, limit)
        for name, k in zip(("below 5", "5 to 6", "6 to 7", "7 or more"), range(4)):
            mine = row["lost_percent_by_magnitude_of_the_source"][name]
            self.assertEqual(mine is None, not (size == k).any())
            if mine is not None:
                self.assertAlmostEqual(mine, 100 * (1 - within[size == k].sum() / everything[size == k].sum()))
        for other, cover in ((row, limit), (whole, M.NONE)):
            share = M.amplitudes(np.full(4, ground), rates(e, LAW, limit).sum(axis=1), 1.6, M.expected(LAW, e.m, left, cover).sum())
            self.assertTrue(0.3 < share.mean() < 0.99)
            self.assertAlmostEqual(other["change_with_the_same_shapes_percent"], 100 * (share.mean() / 0.4 - 1), delta=0.05)
        for other in (whole, nearest):                                          # not the likelihood of any law
            self.assertIsNone(other["log_likelihood"])
            self.assertNotIn("log_likelihood_gain", other)
        self.assertNotIn("lost_percent", nearest)


class Draw(unittest.TestCase):
    def test_places_of_background_and_aftershocks(self):
        """All the events at one place: the background is a Gaussian of the given width around it and the aftershocks lie in every direction."""
        e = some(4000, 8)
        e = e._replace(latitude=np.full(4000, 35.0), longitude=np.full(4000, 20.0), place=np.tile(M.on_sphere([35.0], [20.0]), (4000, 1)), width=np.full(4000, 30.0))
        law = np.array([1.2, 1.0, 0.01, 1.1, 1.0, 0.5, 1.0])
        _, latitude, longitude, _, parent = M.simulate(e, dict(law=law, share=np.full(4000, 0.5)), [5, 30, 0, 1])
        east, north = (longitude - 20) * np.cos(np.radians(35.0)) * np.pi / 180 * M.RADIUS_KM, (latitude - 35) * np.pi / 180 * M.RADIUS_KM
        far = np.hypot(east, north)[parent < 0]
        self.assertGreater(kstest(1 - np.exp(-far ** 2 / 2 / 30.0 ** 2), "uniform").pvalue, 1e-3)
        child, mother = np.flatnonzero(parent >= 0), parent[parent >= 0]
        x, y = east[child] - east[mother], north[child] - north[mother]
        near = (np.hypot(x, y) > 0.01) & (np.hypot(x, y) < 20)
        for angle in (np.arctan2(y, x)[near], np.arctan2(north, east)[parent < 0]):
            self.assertGreater(kstest((angle + np.pi) / 2 / np.pi, "uniform").pvalue, 1e-3)


def folder_of_results(folder, worse, unsound=None):
    """Result files with numbers for which every rule holds, some of them at its edge. ``worse``: rule -> catalogues in which it must fail."""
    fine = dict(converged=True, at_the_edge_of_the_box=[])
    row = lambda change, lost=10.0, own=7.4, predicted=9.0: {**fine, "change_percent": change, "lost_percent": lost, "lost_percent_by_its_own_law": own,   # noqa: E731
                                                                         "predicted_change_percent": predicted}
    for name, floors in common.EXTERNAL.items():
        bad, main = (lambda rule: name in worse.get(rule, ())), common.main_of(floors)                                                              # noqa: E731
        near = row(1.9, predicted=3.9 if not bad("R4b") else 3.7) if name != "geonet-nz" or bad("R4b") else row(0.5, predicted=0.1)
        if bad("R1"):
            near = row(-1.9, predicted=3.9)
        if bad("R2") and name != "geonet-nz":                                   # there with the background of 20 neighbours
            near = row(-2.1, predicted=4.3)
        table = {"complete": fine, DAYS: row(9.0 if bad("R1") else 11.0), "1000 days, matched": row(5), NEAR: near,
                 "300 days, whole": row(12, own=7.6 if bad("R3") else 7.4), "1000 days, whole": row(6)}
        if name == unsound:
            table[DAYS]["at_the_edge_of_the_box"] = ["q"]
        for label, x in table.items():
            common.write_json(folder / "limits" / f"{name}-{main}" / f"{label}.json", x)
        for floor, change in ((floors[0], 3.0), (floors[2], 2.9 if bad("R7") else 3.1)):
            common.write_json(folder / "limits" / f"{name}-{floor}" / "100 lengths, whole.json", row(change))
            common.write_json(folder / "limits" / f"{name}-{floor}" / "complete.json", fine)
        # measured over predicted change; the even background has no rule
        ratios = {**dict.fromkeys(common.SMOOTHINGS, 1.4), "20 neighbours": 0.51, "even": 0.01}
        if bad("R4a"):
            ratios["10 neighbours" if name == "geonet-nz" else "3 neighbours"] = 0.49 if name == "geonet-nz" else 1.6
        for k, smoothing in enumerate(common.SMOOTHINGS):
            measured = 4.0 + 6 * k if not (bad("R9") and smoothing == "10 neighbours") else 9.9       # below 5 neighbours of at least 1 km
            limits = {DAYS: row(measured, predicted=measured / ratios[smoothing]), "100 lengths, whole": row(9.9 if bad("R8") else 10.1), NEAR: row(-2.1 if bad("R2") and name == "geonet-nz" and smoothing == "20 neighbours" else -1.9)}
            common.write_json(folder / "smoothings" / f"{name}-{main}" / f"{smoothing}.json", {"complete": fine, "limits": limits})
        gain = lambda g, s: dict(gain=g, gain_error=s, fit=fine)                # noqa: E731
        common.write_json(folder / "later" / f"{name}-{main}.json", {"scores": {"complete; without a limit": gain(0, 0), f"{DAYS}; without a limit": gain(0, 1), f"{NEAR}; without a limit": gain(0, 1),
                          f"{DAYS}; with its limit": gain(-20.0, 10.1 if bad("R5a") else 9.9), f"{NEAR}; with its limit": gain(-20.0, 9.9 if bad("R5b") else 10.1)}})
        # model from which three catalogues are drawn -> with the background of 5 and of 20 neighbours: error of the complete fit, of the one with 300 days and
        # of the one that ends where the law does; change by 300 days; points of right origins that the 300 days take away
        less = 0.2 if bad("R6a") else 0.0
        drawn = {"fine background, law without end": ((7.0, 9.1 - less, 9.0, 4.0, 2.9), (9.0, 9.0, 9.0, 9.0, 9.0)),
                 "fine background, law that ends": ((-3.0 if not bad("R6d") else 3.2, 1.0, -0.1, 4.1 if bad("R6b") else 3.0, 0.0), (9.0, 9.0, 9.0, 4.4 if bad("R6c") else 6.2, 9.0)),
                 "smooth background, law without end": ((9.0, 9.0, 9.0, 9.0, 9.0), (-1.0, 3.1, 9.0, 15.0, 3.1 if bad("R10") else 2.9)),
                 "smooth background, law that ends": ((9.0, 9.0, 9.0, 9.0, 9.0), (2.9, 5.0, 0.0, 14.9, 0.0))}
        for world, both in drawn.items():
            for seed in range(1, run.SEEDS + 1):
                fits = {}
                for smoothing, (whole, limited, right, change, fall) in zip(("5 neighbours, at least 1 km", "20 neighbours"), both):
                    fits[smoothing] = {"complete": {**fine, "error_percent": whole, "right_origin": 0.8}, common.ENDS: {**fine, "error_percent": right},
                                       DAYS: {**row(change), "error_percent": limited, "right_origin": 0.8 - fall / 100}}
                common.write_json(folder / "synthetic" / f"{name}-{floors[0]}, {world}, {seed}.json", {"fits": fits})


class Rules(unittest.TestCase):
    def decisions(self, worse, unsound=None):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            folder_of_results(pathlib.Path(folder), worse, unsound)
            decide.main(pathlib.Path(folder), common.EXTERNAL)
            return {rule.split()[0]: row for rule, row in json.loads((pathlib.Path(folder) / "decisions.json").read_text(encoding="utf-8")).items()}

    def test_every_rule_at_its_edge(self):
        """Just inside its threshold everywhere: supported. Just outside in one catalogue: only the regions with one catalogue disagree."""
        clean = self.decisions({})
        self.assertEqual(sorted(clean), ["R1", "R10", "R2", "R3", "R4a", "R4b", "R5a", "R5b", "R6a", "R6b", "R6c", "R6d", "R7", "R8", "R9"])
        for rule, row in clean.items():
            self.assertTrue(row["supported"], (rule, row["by_catalogue"]))
            self.assertEqual(list(row["by_region"]), ["southern California", "world", "New Zealand"])
        for rule in clean:
            for bad, regions in ((["geonet-nz"], 2), (["scedc-qtm"], 3), (["scedc-qtm", "scsn-hs2011"], 2)):
                for other, row in self.decisions({rule: bad}).items():
                    if other == rule:
                        self.assertEqual([n for n, x in row["by_catalogue"].items() if not x["holds"]], sorted(bad, key=list(common.EXTERNAL).index), rule)
                        self.assertEqual((sum(row["by_region"].values()), row["supported"]), (regions, regions == 3), rule)
                    else:
                        self.assertTrue(row["supported"], (rule, other, row["by_catalogue"]))

    def test_no_verdict_from_an_unsound_or_missing_fit(self):
        table = self.decisions({}, unsound="comcat-global")
        for rule, row in table.items():
            x = row["by_catalogue"]["comcat-global"]
            self.assertEqual((x["sound"], x["holds"]), ((False, False) if rule in ("R1", "R3") else (True, True)), rule)
        with tempfile.TemporaryDirectory() as folder:
            folder_of_results(pathlib.Path(folder), {})
            self.assertRaises(SystemExit, decide.rules, pathlib.Path(folder), common.EXTERNAL, {"python/model.py": "another"})
            (pathlib.Path(folder) / "limits" / "geonet-nz-3.0" / f"{DAYS}.json").unlink()
            self.assertRaises(SystemExit, decide.rules, pathlib.Path(folder), common.EXTERNAL)


class Later(unittest.TestCase):
    def test_score(self):
        """Logarithms of the rate and numbers of events against the definition, with the rate of all the pairs and its integral in every block."""
        events = some(900, 9)
        early = M.until(events, 0.7 * events.span)
        early = early._replace(width=M.widths(early.place, 10, 5.0))
        n, edges, share = len(early.m), np.linspace(0.7, 1, 6) * events.span, np.random.default_rng(1).random(len(early.m))
        card = run.with_later(events, early)
        r2 = ((events.place[:, None] - early.place[None]) ** 2).sum(axis=2)
        ground = (share / (2 * np.pi * early.width ** 2) * np.exp(-r2 / 2 / early.width ** 2)).sum(axis=1) / early.span
        for limit in (M.NONE, M.Limit(M.chord2(60.0), 300.0, True)):
            logs, counted = run.score(card, events, early, dict(law=LAW, share=share), limit, edges)
            np.testing.assert_allclose(logs, np.log(ground + rates(events, LAW, limit).sum(axis=1))[n:], atol=3e-4)
            for begin, end, mine in zip(edges, edges[1:], counted):
                slow = sum(quad(lambda y: LAW[0] * np.exp(LAW[1] * m) * LAW[2] * np.exp(y * (1 - LAW[3])), *np.log1p(np.clip([begin - day, end - day], 0, limit.longest) / LAW[2]))[0]
                           * (1 - M.beyond(limit.reach2, np.array([m]), LAW)[0][0]) for m, day in zip(events.m, events.day))
                self.assertAlmostEqual(mine, slow + share.sum() / early.span * (end - begin), delta=1e-6 * mine)
        card.close()

    def test_gain_and_its_error(self):
        """Known scores in place of the fits: gains, errors and the limit that every score gets."""
        seen, old = [], (run.fit, run.score, run.on_card, run.load)
        day = np.sort(np.random.default_rng(3).random(1000)) * 5000             # no simultaneous events
        e = some(1000, 2)._replace(day=day, span=day[-1])
        early = M.until(e, 0.7 * e.span)
        n = len(early.m)
        wave = np.random.default_rng(4).standard_normal(1000 - n)

        class Nothing:
            def keep(self, *a): pass
            def close(self): pass

        def score(card, events, first, result, limit, edges):
            seen.append((limit, edges))
            short = limit.longest == 300 and np.isinf(limit.reach2)
            return (wave if short else np.zeros(1000 - n)), np.arange(20.0) * (2 if short else 1)
        result = dict(law=LAW, share=np.full(n, 0.5), background=np.ones(n), pairs=1.0, log_likelihood=0.0, expected=1.0, turns=1, passes=1, seconds=0.0, converged=True, last=(0.0, 0.0, 0.0))
        run.fit, run.score, run.on_card, run.load = (lambda *a, **k: result), score, (lambda events: Nothing()), (lambda name, floor: e)
        try:
            with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
                folder = pathlib.Path(folder)
                common.write_json(folder / "choice" / "scsn-hs2011.json", {"chosen": "10 neighbours"})
                run.run_later({"scsn-hs2011": (3.0, 2.5, 2.0)}, folder)
                body = json.loads((folder / "later" / "scsn-hs2011-2.5.json").read_text(encoding="utf-8"))
        finally:
            run.fit, run.score, run.on_card, run.load = old
        self.assertEqual((body["first_events"], body["later_events"], body["background"]), (n, 1000 - n, "10 neighbours"))
        matched = [label for label in common.LATER if label.endswith("matched")]
        self.assertEqual(set(body["scores"]), {"complete; without a limit", "complete, every event counts for itself; without a limit"} | {f"{x}; without a limit" for x in common.LATER} | {f"{x}; with its limit" for x in matched})
        self.assertEqual(sum(limit is not M.NONE for limit, _ in seen), len(matched) + 7)                       # and 300 days with the other backgrounds
        self.assertEqual(set(body["other_backgrounds"]), {k for k, v in common.SMOOTHINGS.items() if v} - {"10 neighbours"})
        self.assertEqual(set(body["other_backgrounds"]["5 neighbours"]), {"complete; without a limit", f"{DAYS}; without a limit", f"{DAYS}; with its limit"})
        gains = np.array([part.sum() for part in np.array_split(wave, 20)]) - np.arange(20.0)
        row = body["scores"][f"{DAYS}; with its limit"]
        self.assertAlmostEqual(row["gain"], gains.sum(), places=6)
        self.assertAlmostEqual(row["gain_error"], np.std(gains, ddof=1) * np.sqrt(20), places=6)
        self.assertAlmostEqual(row["gain_of_the_worst_percent_of_the_events"], np.sort(wave)[:int(np.ceil(len(wave) / 100))].sum(), places=6)
        self.assertEqual(body["scores"][f"{DAYS}; without a limit"]["gain"], 0)
        edges = seen[0][1]
        self.assertEqual((len(edges), edges[0], edges[-1]), (21, 0.7 * e.span, e.span))
        np.testing.assert_array_equal(np.histogram(e.day[n:], edges)[0], [len(part) for part in np.array_split(wave, 20)])


class Seal(unittest.TestCase):
    def test_what_the_seal_covers(self):
        with tempfile.TemporaryDirectory() as name, moved_to(pathlib.Path(name)):
            folder, files = pathlib.Path(name), ["python/a.py", "experiments/b.py", "tests/c.py"] + [f"{name}.npz" for name in common.EXTERNAL]
            for file in files:
                (folder / file).parent.mkdir(exist_ok=True)
                (folder / file).write_bytes(b"x = 1\n")
            np.savez(folder / "scsn-hs2011.npz", t_us=np.arange(30) * DAY, lat=np.linspace(33, 34, 30), lon=np.linspace(-118, -117, 30), mag=np.full(30, 3.0), depth=np.zeros(30))
            text = folder / "PROTOCOL.md"
            text.write_bytes(b"## 8. Known\n\nA\n\n## 9. Changes\n\nNone yet.\n")
            self.assertRaises(SystemExit, common.load, "scsn-hs2011", 3.0)       # no seal, no catalogue
            state = common.state()
            self.assertEqual(len(state), len(files) + 1)
            common.write_json(folder / "FREEZE.json", {"seals": [{"utc": "", "sha256": {}}, {"utc": "", "sha256": state}]})
            self.assertEqual(len(common.load("scsn-hs2011", 3.0).m), 30)
            text.write_bytes(text.read_bytes() + b"24 Dec: a reason\n")          # section 9 may grow
            self.assertEqual(common.state(), state)
            for file in files + ["PROTOCOL.md"]:
                before = (folder / file).read_bytes()
                (folder / file).write_bytes(before.replace(b"A", b"B") if file == "PROTOCOL.md" else before + b"#")
                common.sealed.cache_clear()
                self.assertRaisesRegex(SystemExit, file, common.sealed)
                (folder / file).write_bytes(before)
            common.sealed.cache_clear()
            (folder / "tests" / "c.py").write_bytes(b"x = 1\r\n")                # the ends of the lines do not count
            common.sealed()


class Whole(unittest.TestCase):
    """Every action and the decision, on synthetic catalogues in a temporary folder."""

    def test_from_the_catalogue_to_the_decision(self):
        sets = {"scedc-qtm": (2.0, 1.5)}
        few = {"5 neighbours, at least 0.25 km": (5, 0.25), "5 neighbours, at least 1 km": (5, 1.0), "5 neighbours, at least 2 km": (5, 2.0), "3 neighbours": (3, 5.0),
               "5 neighbours": (5, 5.0), "10 neighbours": (10, 5.0), "20 neighbours": (20, 5.0), "40 neighbours": (40, 5.0), "even": None}
        self.assertEqual(common.SMOOTHINGS, few)
        with tempfile.TemporaryDirectory() as name, contextlib.redirect_stdout(io.StringIO()), moved_to(pathlib.Path(name), SEEDS=1, SHALLOW={"scedc-qtm": 70.0}):
            folder = pathlib.Path(name)
            base = some(1300, 5, days=3653, box=(32, 4, -120, 4))
            base = base._replace(magnitude=1.5 + np.random.default_rng(1).exponential(0.6, 1300))
            t, latitude, longitude, magnitude, _ = M.simulate(base, dict(law=np.array([2.4, 1.0, 0.01, 1.1, 1.0, 0.5, 1.0]), share=np.full(1300, 0.6)), 3)
            again = np.arange(0, len(t) - 1, 20)
            latitude[again + 1], longitude[again + 1] = latitude[again], longitude[again]                     # 5 % without a place of their own
            depth = np.where(np.arange(len(t)) % 20 == 7, 100.0, 10.0)
            for file in common.EXTERNAL:
                np.savez(folder / f"{file}.npz", t_us=t, lat=latitude, lon=longitude, mag=magnitude, depth=depth)
            (folder / "PROTOCOL.md").write_text("A\n\n## 9. Changes\n", encoding="utf-8")
            common.write_json(folder / "FREEZE.json", {"seals": [{"utc": "", "sha256": common.state()}]})
            largest, out = run.run_largest, folder / "results"
            for action, function in run.ACTIONS.items():
                if function is not largest:
                    function(sets, out)
            stamps = {p: p.stat().st_mtime_ns for p in out.rglob("*.json")}
            for action, function in run.ACTIONS.items():                        # a second start changes nothing
                if function is not largest:
                    function(sets, out)
            self.assertEqual(stamps, {p: p.stat().st_mtime_ns for p in out.rglob("*.json")})
            old, decide.SEEDS = decide.SEEDS, 1
            try:
                decide.main(out, sets, common.sources())
            finally:
                decide.SEEDS = old
            rules = json.loads((out / "decisions.json").read_text(encoding="utf-8"))
            self.assertEqual({tuple(row["by_region"]) for row in rules.values()}, {("southern California",)})
            best = json.loads((out / "choice" / "scedc-qtm.json").read_text(encoding="utf-8"))
            scores = {k: row["later_log_likelihood"] for k, row in best["smoothings"].items() if k != "even" and run.sound(row)}
            self.assertEqual(best["chosen"], max(scores, key=scores.get))
            for floor in sets["scedc-qtm"]:
                events, where = common.load("scedc-qtm", floor), out / "limits" / f"scedc-qtm-{floor}"
                planned = {label for label, limit in common.limits(events).items() if (floor == 1.5 or label in common.FEW) and (np.isinf(limit.longest) or limit.longest < events.span)}
                if floor == 1.5:
                    self.assertGreater(len(planned), 20)
                    planned |= {"10 nearest, whole"}
                self.assertEqual({p.stem for p in where.glob("*.json")}, planned | {"complete"})
                whole = json.loads((where / "complete.json").read_text(encoding="utf-8"))
                self.assertEqual((whole["events"], len(whole["starts"]), whole["background"]), (len(events.m), 2 if floor == 1.5 else 1, best["chosen"]))
                self.assertEqual(whole["log_likelihood"], max(x["log_likelihood"] for x in whole["starts"]))
                self.assertEqual(whole["events"] + whole["events_left_out"], ((magnitude >= floor - 1e-9) & (depth < 70)).sum())
                self.assertEqual(sum(whole["events_in_each_half_of_the_time"]), len(events.m))
                for p in where.glob("*.json"):
                    row = json.loads(p.read_text(encoding="utf-8"))
                    self.assertTrue(0.2 < row["background_share"] < 0.95, p)
                    if row["converged"]:                                        # true at the maximum, with the right integral
                        self.assertAlmostEqual(row["expected"] / len(events.m) + row["background_share"], 1, delta=1e-3, msg=str(p))
                    if p.stem in ("30 days, matched", DAYS, "25 km, matched", "10 nearest, whole"):
                        self.assertLess(row["pairs"], 0.8 * whole["pairs"], p)
            drawn = sorted((out / "synthetic").glob("*.json"))
            self.assertEqual([p.stem for p in drawn], sorted(f"scedc-qtm-2.0, {world}, 1" for world in run.WORLDS))
            drawn = [json.loads(p.read_text(encoding="utf-8")) for p in drawn]
            self.assertEqual(len({tuple(x["seed"]) for x in drawn}), 4)
            self.assertTrue(all(set(x["fits"]) == {"5 neighbours, at least 1 km", "20 neighbours"} for x in drawn))
            others = json.loads((out / "others" / "scedc-qtm-1.5.json").read_text(encoding="utf-8"))["fits"]
            self.assertEqual(len(others), 8)
            counted, plain = others["background in which every event counts for itself"]["complete"], json.loads((out / "limits" / "scedc-qtm-1.5" / "complete.json").read_text(encoding="utf-8"))
            self.assertGreater(counted["background_share"], plain["background_share"])
            self.assertEqual(others["events without a place of their own kept, moved by 0.5 km"]["complete"]["events"], ((magnitude >= 1.5 - 1e-9) & (depth < 70)).sum())
            self.assertGreater(others["events of all depths"]["complete"]["events"], plain["events"])
            (folder / "arrays" / "scedc-qtm-1.5.npz").write_bytes((folder / "arrays" / "scedc-qtm-2.0.npz").read_bytes())
            self.assertRaises(SystemExit, run.kept, "scedc-qtm", 1.5, out)       # arrays of another fit
            (folder / "scedc-qtm.npz").write_bytes(b"")
            common.sealed.cache_clear()
            self.assertRaises(SystemExit, common.load, "scedc-qtm", 1.5)        # not the sealed catalogue


if __name__ == "__main__":
    unittest.main()
