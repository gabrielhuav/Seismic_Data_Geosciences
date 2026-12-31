"""Small CPU tests of the exploratory zone analysis, independent of the GPU.

    python -B research/triggering_limits/added/test_zone_sensitivity.py

For the actual five catalogues, also run zone_sensitivity.py --check.
"""
import math
from statistics import stdev
import unittest
from unittest.mock import patch

import numpy as np

import zone_sensitivity as zone


class ZoneTests(unittest.TestCase):
    def test_disjoint_assignment_uses_scaled_distance_and_only_training_sources(self):
        # At the equator 0.45 degrees from M7 is closer in units of L than
        # 0.15 degrees from M6. Two larger later events must not become centres.
        time = np.array([0, 1, 2, 3, 4, 5, 8, 9, 10]) * zone.DAY
        lon = [0, 0.6, 10, 20, 30, 40, 0.45, 20, -70]
        ev = zone.common.catalogue(time, np.zeros(9), lon, [7, 6, 6, 5, 5, 4, 8, 8, 8])
        key = np.arange(9).astype("S1")
        table = zone.tabulate("test", ev, time, key, [-4.0, 2.0, -1.0])
        sources = table["largest"]
        self.assertEqual([s["key"] for s in sources], list("01234"))
        self.assertEqual([s["events"] for s in sources], [1, 0, 0, 1, 0])
        self.assertEqual(sources[0]["worst"], 1)
        self.assertLess(sources[3]["D_percent"], 0)
        self.assertEqual(table["unassigned"]["events"], 1)
        self.assertAlmostEqual(sum(s["D_percent"] for s in sources + [table["unassigned"]]), 100)
        self.assertEqual([s["key"] for s in table["largest_whole"]], list("67801"))
        self.assertEqual([s["events"] for s in table["largest_whole"]], [1, 1, 1, 0, 0])
        self.assertEqual([s["events"] for s in table["largest_prior"]], [0, 0, 0, 1, 0])
        self.assertEqual(table["unassigned_prior"]["events"], 2)

    def test_prior_centre_is_strict_and_ties_follow_prepared_order(self):
        time = np.array([0, 1, 2, 3, 4, 8, 8, 10]) * zone.DAY
        lon = [0, 1, 10, 20, 30, 70, 70.01, 0.5]
        ev = zone.common.catalogue(time, np.zeros(8), lon, [7, 7, 6, 5, 4, 8, 4, 4])
        keys = np.arange(8).astype("S1")
        table = zone.tabulate("test", ev, time, keys, [-1.0, -2.0, -3.0])
        self.assertEqual(table["largest_whole"][0]["events"], 2)
        self.assertEqual(table["largest_prior"][0]["events"], 0)
        self.assertEqual(table["largest_prior"][1]["key"], "0")
        self.assertEqual(table["largest_prior"][1]["events"], 1)
        self.assertEqual(table["unassigned_prior"]["events"], 2)

    def test_northern_combinations_remove_union_before_reduction(self):
        lat = np.array([32.5, 32.6, zone.HECTOR[0], 35.0])
        lon = np.array([-114, -114, zone.HECTOR[1], -110])
        re = np.array([False, True, False, False])
        with patch.object(zone, "random_cells", return_value=[]):
            masks = {label: removed for label, removed, _ in zone.exclusions(zone.HS, (None, lat, lon, None, None), re)}
        self.assertEqual(masks["local_north"].tolist(), [True, True, False, False])
        self.assertEqual(masks["hector_30_north"].tolist(), [True, False, True, False])
        for radius in (20, 30, 40):
            self.assertEqual(masks[f"local_hector_{radius}_north"].tolist(), [True, True, True, False])

    def test_whole_exclusion_masks_every_copy_of_a_location(self):
        time = np.arange(8) * zone.DAY
        lon = np.array([0, 0, 10, 20, 30, 40, 50, 50.01])
        mag = np.array([4, 7, 6, 6, 6, 5, 4, 8])
        keys = np.arange(8).astype("S1")
        columns = time, np.zeros(8), lon, mag, keys
        reduced = [1, 2, 3, 4, 5, 6, 7]
        ev = zone.common.catalogue(*(v[reduced] for v in columns[:4]))
        with patch.object(zone, "select", return_value=(ev, time[reduced], keys[reduced], {})):
            removed, detail = zone.whole_exclusion("test", columns)
        self.assertEqual(detail["centre_keys"], list("71234"))
        self.assertEqual(removed.tolist(), [True, True, True, True, True, False, True, True])

    def test_fixed_geographic_masks(self):
        lat = np.array([35.90, 36.20, 33, 33, 32.6, 32.59])
        lon = np.array([-118, -118, -115.80, -115.35, -115, -115])
        zones = zone.areas(zone.GC, lat, lon)
        self.assertEqual(np.flatnonzero(zones["geothermal"]).tolist(), [0, 2])
        self.assertEqual(np.flatnonzero(zones["south_32_6"]).tolist(), [5])
        z = zone.areas(zone.HS, np.full(2, zone.HECTOR[0]), np.array([zone.HECTOR[1], -110]))
        self.assertEqual(z["hector_30"].tolist(), [True, False])

    def test_exclusion_precedes_epicentre_reduction(self):
        times = np.arange(1, 6) * zone.DAY
        columns = (times, np.array([0, 0, 1, 2, 3]), np.zeros(5), np.array([4, 3, 5, 5, 5]),
                   np.arange(5).astype("S1"))
        ev, _, keys, info = zone.select(zone.HS, columns, np.arange(5) == 0)
        self.assertEqual(keys.tolist(), [b"1", b"2", b"3", b"4"])
        self.assertEqual(ev.span, 3)
        self.assertEqual(info["first_events"], 3)

    def test_seeded_cell_draws_keep_pairs_together(self):
        lat = np.repeat(np.arange(32.0, 34.0, 0.1), 2)
        lon = np.full(len(lat), -115.0)
        re = np.arange(len(lat)) < 2
        samples = list(zone.random_cells(lat, lon, re, 10))
        self.assertEqual(len(samples), zone.TRIALS)
        for (mask, info), (other, _) in zip(samples, zone.random_cells(lat, lon, re, 10)):
            self.assertFalse(mask[re].any())
            self.assertEqual(mask.sum(), 10)
            self.assertEqual(info["cells"], 5)
            np.testing.assert_array_equal(mask[::2], mask[1::2])
            np.testing.assert_array_equal(mask, other)

    def test_all_scores_and_spreads(self):
        C, L = np.array([2.0, 9, 6]), np.array([5.0, 4, 1])
        n, d = np.array([4, 4, 3]), np.array([-1.0, -5, 3])
        result = zone.assess(d, C, L, n, np.arange(4))
        s = d + n * (math.log(C.sum()) - math.log(L.sum()))
        f = s + C * (n.sum() / C.sum()) - L * (n.sum() / L.sum())
        for name, values in zip("GSF", (d + C - L, s, f)):
            self.assertAlmostEqual(result[name]["total"], math.fsum(values))
            self.assertAlmostEqual(result[name]["dispersion"], math.sqrt(3) * stdev(values))
        self.assertAlmostEqual(result["F"]["total"], result["S"]["total"])

    def test_both_partitions_share_vector_and_preserve_empty_time_bins(self):
        time = np.r_[0, np.arange(71, 73, 0.05), 100] * zone.DAY
        ev = zone.common.catalogue(time, np.zeros(len(time)), np.zeros(len(time)), np.full(len(time), 5))
        log_ratio = np.arange(1, len(time), dtype=float)
        row = {"complete": 1.5, "limited": 2.0, "log_ratio_by_event": log_ratio.tolist()}
        with patch.object(zone, "integral", side_effect=lambda ev, edges, fit, lim: fit * np.diff(edges)):
            counts = zone.scores(ev, row, False)
            duration = zone.scores(ev, row, True)
        for k in "GSF":
            self.assertAlmostEqual(counts[k]["total"], duration[k]["total"])
        self.assertNotEqual(counts["G"]["dispersion"], duration["G"]["dispersion"])
        self.assertIn(0, duration["blocks"]["n"])
        self.assertEqual(sum(duration["blocks"]["n"]), len(log_ratio))
        self.assertEqual(counts["D"], log_ratio.sum())
        self.assertEqual(duration["D"], log_ratio.sum())

    def test_missing_rate_in_an_exclusion_is_rejected(self):
        time = np.arange(120) * zone.DAY
        ev = zone.common.catalogue(time, np.zeros(120), np.zeros(120), np.full(120, 5))
        with patch.object(zone, "integral", return_value=np.ones(20)), self.assertRaises(ValueError):
            zone.scores(ev, {"complete": {}, "limited": {}, "log_ratio_by_event": [1.]}, True)

    def test_consistently_modified_blocks_and_vector_fail_digest(self):
        time = np.arange(120) * zone.DAY
        ev = zone.common.catalogue(time, np.zeros(120), np.zeros(120), np.full(120, 5))
        delta = np.arange(len(ev.day[ev.day > 0.7 * ev.span]), dtype=float)
        fit = {"law": {}, "background_share": 0.5}
        row = {"smoothing": "test", "complete": fit, "limited": fit, "log_ratio_by_event": delta.tolist()}
        row["rate_sha256"] = zone.rate_validation.rate_digest(row)
        starts = np.r_[0, zone.partition(ev)[1].cumsum()[:-1]]
        delta[starts] -= 10
        row["log_ratio_by_event"] = delta.tolist()
        with patch.object(zone, "integral", return_value=np.ones(20)), patch.object(zone, "check_fit"):
            row.update(zone.scores(ev, row, False))
            row["equal_duration"] = zone.scores(ev, row, True)
            with self.assertRaisesRegex(ValueError, "Changed log ratios"):
                zone.check_scores(ev, row, False)

    def test_invalid_fit_is_rejected(self):
        for converged, bounds in [(False, []), (True, ["p"])]:
            with self.assertRaises(ValueError):
                zone.check_fit({"converged": converged, "at_the_edge_of_the_box": bounds})

    def test_historical_scores_cannot_disagree_with_recovery(self):
        v = np.arange(1, 21, dtype=float)
        result = zone.assess(-v, v * 5, v * 2, np.full(20, 2), np.arange(21))
        restored = {"steps": 5, "mean_abs_change": 1e-8, "background_share": 0.4}
        row = {**result, "complete": {"background_share": 0.4}, "limited": {"background_share": 0.4},
               "fit_equal_counts": result, "rate_recovery": {"complete": restored, "limited": restored}}
        zone.check_recovery(row)
        row["G"] = {**result["G"], "total": result["G"]["total"] - 0.5}
        with self.assertRaisesRegex(ValueError, "Inconsistent change"):
            zone.check_recovery(row)

    def test_count_fits_once_including_fixed_smoothing(self):
        original = {"selection": zone.common.SMOOTHINGS, "original_smoothing": {}}
        rows = {zone.HS: {}, "hs_north": original, "local_north": original,
                zone.WHOLE + zone.NZ: {"selection": zone.common.SMOOTHINGS}}
        meta = zone.provenance(rows, {"sha256": zone.PREVIOUS_FILE})
        self.assertEqual((meta["fits_reused"], meta["fits_new"]), (15, 24))
        fresh = zone.provenance(rows, None)
        self.assertEqual((fresh["fits_reused"], fresh["fits_new"]), (0, 39))


if __name__ == "__main__":
    unittest.main()
