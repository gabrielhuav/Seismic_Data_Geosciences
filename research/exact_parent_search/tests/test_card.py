"""The exhaustive search on the graphics card against the definition. Skipped where there is no such card or no compiler for it."""
import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "python"), str(HERE.parent / "experiments")]

import card                                                                # noqa: E402
import cell                                                                # noqa: E402
from common import load                                                    # noqa: E402
from exact_parent import find_parents                                      # noqa: E402
from exact_parent.arithmetic import positions, spatial_factor              # noqa: E402
from test_engine import catalogues                                         # noqa: E402


class Card(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            card.libraries()
        except Exception as error:
            raise unittest.SkipTest(f"no card for this program: {error!r}")

    def same(self, catalogue, label="", **options):
        with patch.object(card, "BLOCK", 1024):                                    # several blocks of sources in a small catalogue
            got = card.find_parents(*catalogue, **options)
        truth = find_parents(*catalogue, method="definition", **options)
        np.testing.assert_array_equal(got.parent, truth.parent, label)
        self.assertTrue((got.eta == truth.eta).all(), label)
        return got.info

    def test_adverse_catalogues(self):
        rng = np.random.default_rng(20261223)
        settings = [dict(), dict(r_min=10.0), dict(w=0.0), dict(w=1.5, d=2.3), dict(w=0.7, d=3.0, r_min=1.0), dict(w=-0.5, d=0.3)]
        for n in (1, 2, 5, 400, 2500):
            for name, c in catalogues(rng, n):
                for options in settings if n <= 400 else settings[:2]:
                    self.same(c, f"{name} n={n} {options}", **options)

    def test_nearly_equal_values(self):
        """Every event of the last instant has two earlier ones nearby, whose eta differ by some units of 2^-52 at most."""
        rng, now = np.random.default_rng(1), 10 ** 15
        lat, lon = (v.ravel() for v in np.meshgrid(np.arange(-60.0, 61, 5), np.arange(-180.0, 180, 5)))
        y, x, (stretch_y, stretch_x) = *rng.uniform(0.02, 0.1, (2, len(lat))), rng.uniform(1, 1.02, (2, len(lat)))
        places = np.array([(lat + y, lon + x), (lat + y * stretch_y, lon - x * stretch_x), (lat, lon)])
        for d in (1.6, 3.0):
            near, far = ([spatial_factor(c2, d, 0.0, True) for c2 in ((positions(*place) - positions(lat, lon)) ** 2).sum(axis=1)]
                         for place in places[:2])
            t = rng.integers(0, 10 ** 14, len(lat))
            t = np.concatenate([t, now - np.rint((now - t) * (np.array(near) / far)).astype(np.int64), np.full(len(lat), now)])
            order = np.argsort(t, kind="stable")
            self.same((t[order], *(places[:, k].ravel()[order] for k in range(2)), np.full(len(t), 3.0)), d=d)

    def test_worst_roundings(self):
        """The first candidate of every group is the parent by a hair, but the roundings of its position and of that of the event make it
        look farther than it is: without a margin the card would leave it out."""
        rng, now = np.random.default_rng(2), 2 ** 49 + 2 ** 30                            # lags just above a power of two
        lat, lon = (v.ravel() for v in np.meshgrid(np.arange(30.0, 45), np.arange(40.0, 50, 0.5)))
        metres = np.linspace(1.0, 1.05, len(lat)) * np.resize([47.5, 95.0], len(lat))     # around 2^7 and 2^8 units of the coordinates
        north = np.degrees(metres / card.RADIUS_M)

        def farthest(lat, lon, sign):                                            # the place, within 1 m, whose rounding moves it most
            lat, lon = lat + rng.uniform(-1e-5, 1e-5, 10_000), lon + rng.uniform(-1e-5, 1e-5, 10_000)
            p = positions(lat, lon)
            k = np.argmax(sign * ((p.astype(np.float32) - p) @ positions(lat[:1] + 90, lon[:1])[0]))
            return lat[k], lon[k]

        first, event = (np.array([farthest(*place, sign) for place in zip(y, lon)]).T for y, sign in ((lat + north, 1), (lat, -1)))
        second = event - [[0.001], [0.0]]
        factors = [[spatial_factor(c2, 3.0, 0.0, True) for c2 in ((positions(*place) - positions(*event)) ** 2).sum(axis=1)]
                   for place in (first, second)]
        t = np.arange(len(lat))
        t = np.concatenate([t, now - np.ceil((now - t) * np.divide(*factors) * (1 + 1e-12)).astype(np.int64), np.full(len(lat), now)])
        order = np.argsort(t, kind="stable")
        self.same((t[order], *np.hstack([first, second, event])[:, order], np.zeros(len(t))), d=3.0)

    def test_more_equal_pairs_than_the_list_holds(self):
        for many, again in ((card.KEEP, 0), (card.KEEP + 1, 3)):
            t = np.repeat([0, 10 ** 6], [many, 3])
            info = self.same((t, np.full(len(t), 35.0), np.full(len(t), -117.0), np.full(len(t), 3.0)), r_min=10.0)
            self.assertEqual(info["events_searched_again"], again)

    def test_empty_and_refused(self):
        self.same((np.zeros(0, np.int64), np.zeros(0), np.zeros(0), np.zeros(0)))
        t, zero = np.arange(3), np.zeros(3)
        for catalogue, options in (((t + 0.5, zero, zero, zero), {}), ((t, zero, zero, zero), {"d": 3.1}),
                                   ((t, zero, zero, np.array([-30.0, 0.0, 30.0])), {})):                # weights from 1e30 to 1e-30
            with self.assertRaises(ValueError):
                card.find_parents(*catalogue, **options)

    def test_command(self):
        """A synthetic catalogue in the place of the external ones: every run is compared with the stored reference."""
        name = "etas-b1.0-3000"
        with tempfile.TemporaryDirectory() as folder, patch.object(card, "EXTERNAL", (name,)), patch.object(card, "RUNS", 2), \
                patch.object(card, "wait_until_idle", lambda limit: (0.0, 0.0)), patch.object(cell, "REFERENCES", pathlib.Path(folder)), \
                patch.object(sys, "argv", ["card.py", "run", "--out", folder]):
            for w in (1.0, 0.0):
                truth = find_parents(*load(name), w=w, r_min=10.0)
                truth.eta[-1] = np.nextafter(truth.eta[-1], truth.eta[-1] + (1 - w))                    # one wrong bit with w = 0
                path, _ = cell.reference_path({"catalogue": name, "options": {"w": w, "r_min": 10.0}})
                np.savez(path, parent=truth.parent, eta=truth.eta)
            with self.assertRaisesRegex(SystemExit, "0 parents and 1 values"), contextlib.redirect_stdout(io.StringIO()):
                card.main()
            path, = pathlib.Path(folder).glob("*.json")
            body = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual((path.name, body["events"], body["label"]), (f"card-{name}-w1.json", 3000, "synthetic"))
            self.assertEqual([run["events_searched_again"] for run in body["runs"]], [0, 0])
            self.assertRegex(body["environment"]["compiler_of_the_kernel"], r"^nvrtc \d+\.\d+$")


if __name__ == "__main__":
    unittest.main()
