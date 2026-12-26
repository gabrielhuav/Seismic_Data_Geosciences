"""cell.py, which compares every measured result with its reference: one wrong parent or one wrong bit of eta must be counted."""
import collections
import itertools
import json
import pathlib
import sys
import tempfile
import time
import unittest
import unittest.mock

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "python"), str(HERE.parent / "experiments")]

import cell                                                                # noqa: E402


class Cell(unittest.TestCase):
    def measure(self, root, body, *more):
        with unittest.mock.patch.object(sys, "argv", ["cell.py", json.dumps(body), str(root / "result.json"), *more]), \
                unittest.mock.patch.object(cell, "REFERENCES", root / "references"):
            cell.main()
        got = json.loads((root / "result.json").read_text(encoding="utf-8"))
        self.assertEqual((got["cell"], got["events"], got["label"]), (body, 2000, "synthetic"))
        return got.get("different_parents"), got.get("different_eta")

    def test_differences_from_the_reference_are_counted(self):
        scan, tree = ({"catalogue": "etas-b1.0-2000", "method": method, "options": {"w": 1.0, "r_min": 10.0}} for method in ("scan", "index"))
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            self.assertEqual(self.measure(root, tree), (None, None))                             # nothing to compare with yet
            self.assertEqual(self.measure(root, scan, "--reference"), (None, None))
            self.assertEqual(self.measure(root, tree), (0, 0))
            self.assertEqual(self.measure(root, {**tree, "method": "strips", "memory": True}), (0, 0))
            path, = (root / "references").glob("*.npz")
            with np.load(path) as data:
                parent, eta = data["parent"], data["eta"]
            parent[1000:] += 1
            eta[1500:] = np.nextafter(eta[1500:], np.inf)                                         # the last bit
            np.savez(path, parent=parent, eta=eta)
            self.assertEqual(self.measure(root, tree), (1000, 500))
            some = np.sort(np.random.default_rng(7).choice(2000, 300, replace=False))
            expected = int((some >= 1000).sum()), int((some >= 1500).sum())
            for method in ("index", "spacetime"):                                                 # sampled queries, in both ways of passing them
                self.assertEqual(self.measure(root, {**tree, "method": method, "targets": 300}), expected, method)
            for options in ({"w": 0.0, "r_min": 10.0}, {"w": 1.0, "r_min": 0.0}, {"w": 1.0, "r_min": 10.0, "d": 1.3}):       # another problem
                self.assertEqual(self.measure(root, {**tree, "options": options}), (None, None), options)

    def test_memory_until_the_search_ends(self):
        """32 MB are taken in the second half of the search and 160 MB more after it."""
        def measure(body, catalogue):
            begin = time.perf_counter()
            time.sleep(0.4)
            held = [np.ones(4 << 20)]
            time.sleep(0.3)
            info = {"total_s": time.perf_counter() - begin}
            held.append(np.ones(20 << 20))
            time.sleep(0.3)
            return np.zeros(2000, np.int64), np.zeros(2000), info, None
        with tempfile.TemporaryDirectory() as folder, unittest.mock.patch.object(cell, "measure", measure):
            root = pathlib.Path(folder)
            self.measure(root, {"catalogue": "etas-b1.0-2000", "method": "index", "options": {}, "memory": True})
            got = json.loads((root / "result.json").read_text(encoding="utf-8"))["info"]["peak_increase_bytes"]
        self.assertTrue(30e6 < got < 60e6, got)

    def test_a_peak_between_two_readings(self):
        """The largest resident set that Windows keeps counts once it has grown; the 500 bytes of before the start do not."""
        reading = collections.namedtuple("reading", "rss peak_wset")
        readings = itertools.chain([reading(100, 500), reading(120, 500), reading(110, 700)], itertools.repeat(reading(90, 700)))
        _, maxima = cell.watched(unittest.mock.Mock(memory_info=lambda: next(readings)), lambda: time.sleep(0.5))
        self.assertEqual([size for _, size in maxima], [100, 120, 700])


if __name__ == "__main__":
    unittest.main()
