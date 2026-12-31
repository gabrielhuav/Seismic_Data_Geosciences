"""Small integrity tests on copies in memory. No searches, clocks or file changes."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_scalar_math
import strips12


class Records(unittest.TestCase):
    def setUp(self):
        self.job = strips12.plan()[0]
        self.name = self.job["id"] + ".r0.json"
        self.run = strips12.read(strips12.ARCHIVE / "runs" / self.name)
        self.env = strips12.read(strips12.ARCHIVE / "environment.json")
        self.scan = strips12.scan_reference(self.job["cell"]["catalogue"], 0)

    def check(self, run):
        return strips12.validate(run, self.job, self.scan, self.env, self.name)

    def test_archive(self):
        summary = strips12.summary(strips12.ARCHIVE)
        self.assertEqual(summary, strips12.read(strips12.ARCHIVE / "summary.json"))
        self.assertEqual((summary["runs"], len(summary["cells"])), (60, 10))

    def test_changes(self):
        self.check(self.run)
        for key, value in (("parent_sha256", "0" * 64), ("eta_sha256", "0" * 64),
                           ("different_parents", 1), ("different_eta", 1),
                           ("load_before_percent", self.env["idle_percent"]), ("code", "bad")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(dict(self.run, **{key: value}))
        for key, value in (("total_s", 100.0), ("threads", 1), ("running", False)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(dict(self.run, info=dict(self.run["info"], **{key: value})))
        wrong = deepcopy(self.run)
        wrong["cell"]["options"]["w"] = 1.0
        with self.assertRaises(ValueError):
            self.check(wrong)

    def test_load_rule(self):
        run = dict(self.run, elapsed_s=max(self.run["elapsed_s"], 1.0), attempts=1, suspended_s=0.0)
        self.assertFalse(self.check(dict(run, others_percent=5.0)))
        with self.assertRaises(ValueError):
            self.check(dict(run, others_percent=5.01))
        self.assertTrue(self.check(dict(run, others_percent=5.01, attempts=3)))

    def test_vector_math(self):
        report = strips12.read(strips12.ARCHIVE.parent / "scalar_math.json")
        check_scalar_math.verify(report)
        row = report["kernels"]["exact_parent.tree.search"][0]
        row["svml_symbols"] = ["__svml_asin4"]
        with self.assertRaises(RuntimeError):
            check_scalar_math.verify(report)


if __name__ == "__main__":
    unittest.main()
