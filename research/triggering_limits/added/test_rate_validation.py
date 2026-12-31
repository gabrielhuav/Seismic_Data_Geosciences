"""Small CPU tests of the sensitivity checks, using synthetic catalogues.

    python -B research/triggering_limits/added/test_rate_validation.py
"""
import copy
import unittest

import numpy as np

import rate_validation as rates


def sample():
    # Includes a tied origin time, an exact 300-day lag and one just beyond it.
    t = np.array([0, 5, 9, 9, 30, 40, 80, 300, 301, 305, 350, 401, 475, 520])
    i = np.arange(len(t))
    return rates.common.catalogue(t * 86_400_000_000, 34 + np.sin(i) / 100,
                                  -117 + np.cos(i) / 100, 2.5 + i % 4 / 10)


def fit(k0):
    return {"law": {"k0": k0, "alpha": 1.1, "c": 0.1, "p": 1.15, "D": 1.5, "gamma": 0.6, "q": 0.8}}


def dense_rates(events, early, fitted, longest):
    """Direct pairwise evaluation, for a few events only."""
    n = len(early.m)
    lag = events.day[:, None] - events.day
    r2 = ((events.place[:, None, :] - events.place) ** 2).sum(axis=2)
    law = fitted["law"]
    s2 = (law["D"] * np.exp(law["gamma"] * events.m)) ** 2
    pairs = (law["k0"] * np.exp(law["alpha"] * events.m)
             * (1 + np.maximum(0, lag) / law["c"]) ** -law["p"]
             * law["q"] / (np.pi * s2) * (1 + r2 / s2) ** (-1 - law["q"]))
    triggered = np.where((lag > 0) & (lag <= longest), pairs, 0).sum(axis=1)
    gaussians = np.exp(-r2[:, :n] / (2 * early.width ** 2)) / (2 * np.pi * early.width ** 2)
    np.fill_diagonal(gaussians, 0)
    weight = np.full(n, 0.5)
    for _ in range(500):
        background = gaussians[:n] @ weight / early.span
        weight = background / (background + triggered[:n])
    fitted["background_share"] = float(weight.mean())
    return triggered, np.log(gaussians[n:] @ weight / early.span + triggered[n:])


class RateTests(unittest.TestCase):
    def setUp(self):
        self.events = sample()
        self.name = "5 neighbours, at least 1 km"
        self.early = rates.common.smoothed(rates.common.until(self.events, 0.7 * self.events.span), self.name)

    def test_all_pairs_with_ties_and_inclusive_limit(self):
        complete, limited = fit(2.5), fit(2.6)
        matrix = rates.gaussian_matrix(self.events, self.early)
        for model, longest in ((complete, np.inf), (limited, 300.0)):
            triggered, logs = dense_rates(self.events, self.early, model, longest)
            np.testing.assert_allclose(rates.triggered(self.events, model, longest), triggered, rtol=1e-12)
            ours = rates.fixed_rates(self.events, self.early, matrix, model, longest)
            np.testing.assert_allclose(ours, logs, rtol=0, atol=1e-7)

    def test_coherent_change_detected_even_after_replacing_checksum(self):
        row = {"smoothing": self.name, "complete": fit(2.5), "limited": fit(2.6)}
        delta = (dense_rates(self.events, self.early, row["limited"], 300.0)[1]
                 - dense_rates(self.events, self.early, row["complete"], np.inf)[1])

        def store(values):
            row["log_ratio_by_event"] = values.tolist()
            row["rate_sha256"] = rates.rate_digest(row)
            row["blocks"] = {"n": [2, 1], "D": [sum(values[:2]), values[2]]}
            row["equal_duration"] = {"blocks": {"n": [1, 2], "D": [values[0], sum(values[1:])]}}

        store(delta)
        rates.check_fixed_point(self.events, self.early, row)
        digest = row["rate_sha256"]
        store(delta - [5, 5, 10])
        self.assertNotEqual(digest, row["rate_sha256"])
        with self.assertRaisesRegex(AssertionError, "CPU log ratios"):
            rates.check_fixed_point(self.events, self.early, row)

    def test_short_check_integrals_order_and_shares(self):
        row = {"smoothing": self.name, "complete": fit(0.1), "limited": fit(0.11),
               "log_ratio_by_event": [-0.2, -0.1, 0.03]}
        train = self.early
        for label, limit in (("complete", rates.common.NONE), ("limited", rates.common.limits(train)[rates.LIMIT])):
            model = row[label]
            expected = rates.common.expected(rates._law(model), train.m, train.span - train.day, limit).sum()
            model.update(expected=expected, background_share=1 - expected / len(train.m))
        row["rate_sha256"] = rates.rate_digest(row)
        rates.check_rates(self.events, row, False)
        row["log_ratio_by_event"].reverse()
        with self.assertRaisesRegex(ValueError, "Changed log ratios"):
            rates.check_rates(self.events, row, False)
        row["complete"]["background_share"] -= 0.01
        row["rate_sha256"] = rates.rate_digest(row)
        with self.assertRaisesRegex(ValueError, "Background share"):
            rates.check_rates(self.events, row, False)

    def test_seconds_criterion_is_part_of_the_comparison(self):
        saved = {"utc": "old", "local_date": "old", "criteria": {"seconds": 2}, "fit": {"seconds": 12, **fit(2.5)}}
        new = copy.deepcopy(saved)
        new.update(utc="now", local_date="today")
        new["fit"]["seconds"] = 50
        rates.compare_replay(new, saved)
        new["criteria"]["seconds"] = 3
        with self.assertRaisesRegex(ValueError, "criteria/seconds"):
            rates.compare_replay(new, saved)


if __name__ == "__main__":
    unittest.main()
