"""Post-freeze tests of the six-step procedure. Run with Python from this folder or the repository root."""
import io
import json
import unittest
from unittest.mock import patch

import numpy as np

import judge_limit as judge


def fixture(n=1200):
    """An input for the generator with two distinct radii and a substantial number of offspring."""
    index = np.arange(n)
    events = judge.common.catalogue(index * 86_400_000_000, 32 + index / n, -118 + index / n,
                                    np.where(index % 2, 2.5, 5.0))
    return events._replace(width=np.ones(n)), {"share": np.full(n, 0.65), "law": np.array([0.7, 0.1, 0.2, 1.3, 1.5, 0.12, 0.9])}


def fit_result(converged=True, edge=False):
    """Only the fields that run.parts reads."""
    _, result = fixture(10)
    if edge:
        result["law"][3] = judge.run.BOX[3][0]
    return dict(result, background=np.ones(10), pairs=45, log_likelihood=-100, expected=2, turns=4, passes=20,
                seconds=0, converged=converged, last=(0, 0, 0))


class Radii(unittest.TestCase):
    def test_same_radii_as_the_frozen_study(self):
        events, _ = fixture()
        study = judge.common.limits(events)
        reach = judge.Rule(lengths=2.5)(events).reach2
        np.testing.assert_array_equal(reach, study["2.5 lengths, matched"].reach2)
        self.assertEqual(reach.min(), judge.common.chord2(1))
        self.assertGreater(reach.max(), reach.min())
        np.testing.assert_array_equal(judge.Rule(lengths=100)(events).reach2, study["100 lengths, matched"].reach2)
        self.assertLess(judge.Rule(lengths=1)(events).reach2.min(), judge.common.chord2(1))
        self.assertEqual(judge.Rule(days=300, km=100)(events), study[judge.common.ENDS])

    def test_constant_radius_reproduces_the_frozen_generator(self):
        events, result = fixture()
        # The 1 km minimum makes this array constant. Both simulators must consume identical random draws.
        events = events._replace(magnitude=np.full(len(events.m), 2.5), m=np.zeros_like(events.m))
        limit = judge.Rule(days=5, lengths=2.5)
        sample = judge.simulate_lengths(events, result, 17, limit)
        expected = judge.run.simulate(events, result, 17, float(judge.common.chord2(1)), 5)
        self.assertTrue((sample[-1] >= 0).any())
        for field, reference in zip(sample, expected):
            np.testing.assert_array_equal(field, reference)

    def test_children_use_their_own_synthetic_parents_radius(self):
        events, result = fixture()
        limit = judge.Rule(days=5, lengths=2.5)
        *columns, parents = judge.simulate_lengths(events, result, 19, limit)
        sample = judge.common.catalogue(*columns)
        children = np.flatnonzero(parents >= 0)
        sources = parents[children]
        self.assertTrue((parents[sources] >= 0).any())  # at least one grandchild
        self.assertTrue((sources < children).all())
        lags = sample.day[children] - sample.day[sources]
        self.assertTrue(((lags > 0) & (lags <= 5)).all())
        squared = np.sum((sample.place[children] - sample.place[sources]) ** 2, axis=1)
        reach = limit(sample).reach2[sources]
        self.assertTrue((squared <= reach + 1e-9).all())
        self.assertTrue((squared > judge.common.chord2(1)).any())
        self.assertEqual(len(np.unique(reach)), 2)

    def test_both_generators_repeat_all_eight_smoothings(self):
        events, result = fixture()
        limit = judge.Rule(days=5, lengths=2.5)
        best = judge.SMOOTHINGS[0]
        with patch.object(judge.run, "say"), patch.object(judge, "choose", return_value=(best, {})) as choose, \
                patch.object(judge, "fitted", return_value=({}, (events, result, result))) as fit, \
                patch.object(judge, "on_later_events", return_value=judge.invalid("test")) as later:
            output = judge.drawn((events, result, result), limit, 1, 7)
        self.assertEqual(choose.call_count, 2)
        self.assertEqual(fit.call_count, 2 * 8)
        self.assertEqual(later.call_count, 2)
        self.assertEqual(len(output), 2)
        for number, (row,) in enumerate(output.values()):
            self.assertEqual(row["seed"], [7, number, 1])
            self.assertEqual(set(row["fits"]), set(judge.SMOOTHINGS))
            self.assertTrue(0 < row["true_background_share"] < 1)

    def test_unfinished_draws_stay_in_the_record(self):
        events, result = fixture()
        with patch.object(judge.run, "say"), patch.object(judge.run, "simulate", side_effect=RuntimeError("size")):
            output = judge.drawn((events, result, result), judge.Rule(km=100), 2, 7)
        for rows in output.values():
            self.assertEqual(judge.summary(rows)["failed_draws"], 2)
            self.assertEqual(judge.summary(rows)["valid_comparisons"], 0)


class Band(unittest.TestCase):
    def test_threshold_is_strict_and_has_no_absolute_floor(self):
        self.assertEqual(judge.position(0.01, 0.001), judge.ABOVE)
        self.assertEqual(judge.position(-0.01, 0.001), judge.BELOW)
        self.assertEqual(judge.position(0, 0), judge.WITHIN)
        for sign in (1, -1):
            self.assertEqual(judge.position(sign * 0.02, 0.01), judge.WITHIN)
        self.assertIsNone(judge.position(np.nan, 1))

    def test_failed_selection_cannot_produce_a_score_or_a_generator(self):
        events, _ = fixture()
        with patch.object(judge.common, "on_card"), patch.object(judge.common, "fit", return_value=fit_result(edge=True)), \
                patch.object(judge.run, "score") as score:
            body, sources = judge.judged(events, judge.Rule(km=100))
        score.assert_not_called()
        self.assertEqual(len(body["choice"]), 8)
        self.assertIsNone(sources)
        self.assertIsNone(body["background"])
        self.assertFalse(body["later"]["sound"])
        self.assertIsNone(body["later"]["position"])

    def test_full_period_invalid_fits_cannot_generate_or_enter_a_sensitivity(self):
        events, _ = fixture()
        for bad in (fit_result(converged=False), fit_result(edge=True)):
            with patch.object(judge.common, "on_card"), patch.object(judge.common, "fit", side_effect=[fit_result(), bad, bad]), \
                    patch.object(judge.run, "compared") as compare:
                rows, sources = judge.fitted(events, judge.Rule(km=100), None)
            compare.assert_not_called()
            self.assertIsNone(sources)
            for label in judge.LIMITED:
                self.assertFalse(rows[label]["sound"])
                self.assertNotIn("change_percent", rows[label])

    def test_invalid_early_comparison_is_neither_scored_nor_counted(self):
        events, _ = fixture()
        for fits in ([fit_result(converged=False)], [fit_result(), fit_result(edge=True)]):
            with patch.object(judge.common, "on_card"), patch.object(judge.common, "fit", side_effect=fits), \
                    patch.object(judge.run, "score") as score:
                later = judge.on_later_events(events, judge.SMOOTHINGS[0], judge.Rule(km=100))
            score.assert_not_called()
            self.assertFalse(later["sound"])
            self.assertIsNone(later["position"])
            self.assertIsNone(later["position_S"])
            valid = {"sound": True, "position": judge.position(-0.01, 0.001), "position_S": judge.position(0.1, 0.1), "position_F": judge.ABOVE}
            summary = judge.summary([{"later": later}, {"later": valid}, {"failed": "size"}])
            self.assertEqual(summary["valid_comparisons"], 1)
            self.assertEqual(summary["excluded"], 2)
            self.assertEqual(summary["position"][judge.BELOW], 1)
            self.assertEqual(summary["position_S"][judge.WITHIN], 1)
            self.assertIsNone(later["position_F"])
            self.assertEqual(summary["position_F"][judge.ABOVE], 1)

    def test_unequal_expectations_use_retrospective_per_event_S(self):
        events, _ = fixture(121)
        n = len(events.m) - len(judge.run.until(events, 0.7 * events.span).m)
        counts = np.arange(1, judge.BLOCKS + 1, dtype=float)
        data = [(np.zeros(n), counts), (np.arange(n, dtype=float), 2 * counts[::-1])]
        with patch.object(judge.common, "on_card"), patch.object(judge.common, "fit", return_value=fit_result()), \
                patch.object(judge.run, "with_later"), patch.object(judge.run, "score", side_effect=data):
            later = judge.on_later_events(events, judge.SMOOTHINGS[0], judge.Rule(km=100))
        blocks = np.array_split(np.arange(n), judge.BLOCKS)
        original = np.array([b.sum() for b in blocks]) - (2 * counts[::-1] - counts)
        retrospect = np.array([b.sum() - len(b) * np.log(2) for b in blocks])
        np.testing.assert_allclose(later["gain_by_block"], original)
        np.testing.assert_allclose(later["retrospective_S_by_block"], retrospect)
        self.assertAlmostEqual(later["error_scaled"], np.std(retrospect, ddof=1) * np.sqrt(judge.BLOCKS))
        full = retrospect - n * (counts[::-1] - counts) / counts.sum()
        np.testing.assert_allclose(later["expected_complete_by_block"], counts)
        np.testing.assert_allclose(later["expected_limited_by_block"], 2 * counts[::-1])
        np.testing.assert_allclose(later["retrospective_F_by_block"], full)
        self.assertAlmostEqual(later["gain_F"], later["gain_scaled"])
        self.assertAlmostEqual(later["error_F"], np.std(full, ddof=1) * np.sqrt(judge.BLOCKS))
        self.assertNotAlmostEqual(later["error_F"], later["error_scaled"])
        costs = later["number_cost_of_the_complete_law"] - later["number_cost_of_the_law_that_ends"]
        self.assertAlmostEqual(later["gain"] - later["gain_scaled"], costs)

    def test_reports_never_speak_of_a_decision(self):
        events, _ = fixture(121)
        counts = np.arange(1, judge.BLOCKS + 1, dtype=float)
        n = len(events.m) - len(judge.run.until(events, 0.7 * events.span).m)
        with patch.object(judge.common, "on_card"), patch.object(judge.common, "fit", return_value=fit_result()), \
                patch.object(judge.run, "with_later"), patch.object(judge.run, "score", side_effect=[(np.zeros(n), counts), (np.zeros(n) - 1, counts)]):
            later = judge.on_later_events(events, judge.SMOOTHINGS[0], judge.Rule(km=100))
        body = {"events": 121, "smallest_magnitude": 3, "years": 1, "left_out": 0, "limit": "100 km", "background": None, "fits": {}, "later": later}
        text = judge.tell(body) + judge.tell_synthetic({"the law has no end": [{"later": later, "fits": {}, "background": None}]})
        self.assertIn("below the band", text)
        for word in ("reject", "prefer", "decide", "verdict"):
            self.assertNotIn(word, text.lower())


class Interface(unittest.TestCase):
    def test_csv_inputs_and_repeated_epicentres(self):
        csv = """time,lat,lon,mag,depth,type
2026-01-01T00:00:00Z,30,-117,3,20,earthquake
2026-01-02T00:00:00Z,30,-117,4,,earthquake
2026-01-03T00:00:00Z,31,-117,4,71,earthquake
2026-01-04T00:00:00Z,32,-117,5,10,explosion
2026-01-05T00:00:00Z,32,-117,nan,10,earthquake
2026-01-06T00:00:00Z,33,-117,3,10,eq
"""
        with patch("builtins.open", return_value=io.StringIO(csv)):
            events, repeated = judge.prepared(*judge.read("example.csv", 70), 3)
        self.assertEqual(repeated, 1)
        np.testing.assert_array_equal(events.magnitude, [4, 3])
        np.testing.assert_array_equal(events.day, [0, 4])

    def test_invalid_options_fail_before_opening_a_catalogue(self):
        for args in (["--lengths", "0"], ["--days", "inf"], ["--km", "-1"], ["--days", "300", "--draws", "-1"]):
            with patch("sys.argv", ["judge_limit.py", "unused.csv", *args]), patch("sys.stderr", io.StringIO()):
                with self.assertRaises(SystemExit) as raised:
                    judge.main()
                self.assertEqual(raised.exception.code, 2)

    def test_invalid_diagnostics_are_strict_json(self):
        report = judge.finite_report({"last": (0, 1e-5, np.inf), "undefined": np.float64(np.nan)})
        self.assertEqual(json.loads(json.dumps(report, allow_nan=False)), {"last": [0, 1e-5, None], "undefined": None})


if __name__ == "__main__":
    unittest.main()
