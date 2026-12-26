"""From result files to numbers and decisions, on small artificial results whose values are worked out by hand."""
import collections
import json
import pathlib
import sys
import tempfile
import unittest
import unittest.mock

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "python"), str(HERE.parent / "experiments")]

import decide                                                              # noqa: E402
import execute                                                             # noqa: E402
import freeze                                                              # noqa: E402
import javascript                                                          # noqa: E402
import plans                                                               # noqa: E402
import summarise                                                           # noqa: E402
import tune                                                                # noqa: E402
from baselines import run                                                 # noqa: E402
from common import EXTERNAL, Watch, disturbed                              # noqa: E402
from exact_parent import api                                               # noqa: E402


def write(root, plan, name, catalogue, totals, *, method="index", options=None, events=1000, build=1.0, result="a", different=0,
          reference=True, elapsed=5.0, others=1.0, code="c", **variant):
    """One file per repetition, as execute.py leaves them."""
    (root / plan).mkdir(exist_ok=True)
    results = result if isinstance(result, (list, tuple)) else [result] * len(totals)
    codes = code if isinstance(code, (list, tuple)) else [code] * len(totals)
    for k, total in enumerate(totals):
        body = {"cell": {"catalogue": catalogue, **variant, "method": method, "options": {"w": 1.0, "r_min": 10.0, **(options or {})}},
                "label": "synthetic", "events": events, "info": {"total_s": total, "build_s": build, "search_s": total - build, "pairs": 7},
                "elapsed_s": elapsed, "suspended_s": 0.0, "others_percent": others, "parent_sha256": results[k] * 64, "eta_sha256": "e" * 64,
                "environment": {}, "code": codes[k]}
        if reference:
            body.update(different_parents=different, different_eta=different)
        (root / plan / f"{name}.r{k}.json").write_text(json.dumps(body), encoding="utf-8")


def rows_of(root):
    return [row for folder in sorted(root.iterdir()) for row in summarise.collect(folder, set(), collections.Counter())]


class Summary(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.folder.name)
        self.addCleanup(self.folder.cleanup)

    def change(self, name, **values):
        path = self.root / "designs" / f"{name}.json"
        path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), **values}), encoding="utf-8")

    def test_medians_ranges_and_scaled_time(self):
        write(self.root, "designs", "x.w1.a", "x", [4.0, 9.0, 5.0], others=2.0)
        write(self.root, "designs", "x.w1.b", "x", [10.0], events=100_000, build=2.0, targets=20_000)
        write(self.root, "designs", "x.w1.c", "x", [10.0, 11.0, 12.0], events=100_000, build=2.0, targets=20_000)
        for k, search in enumerate((9.0, 1.0, 2.0)):                                            # the total and the search have their medians in other runs
            self.change(f"x.w1.c.r{k}", info={"total_s": 10.0 + k, "search_s": search})
        a, b, c = rows_of(self.root)
        self.assertEqual((c["scaled_total_s"], c["scaled_total_min_s"], c["scaled_total_max_s"]), (20.0, 15.0, 46.0))
        self.assertEqual((a["total_s"], a["total_min_s"], a["total_max_s"], a["repetitions"], a["others_percent"]), (5.0, 4.0, 9.0, 3, 2.0))
        self.assertNotIn("scaled_total_s", a)
        self.assertEqual(b["scaled_total_s"], 10.0 + 8.0 * 4)                                   # five times the search, once the rest

    def test_identity(self):
        write(self.root, "designs", "x.w1.a", "x", [1.0, 1.0])
        write(self.root, "designs", "x.w1.b", "x", [1.0], method="strips")
        write(self.root, "designs", "x.memory.b", "x", [1.0], method="strips", memory=True)
        self.assertEqual(summarise.derive(rows_of(self.root))["identity"], {
            "cells": 3, "compared": 3, "problems": 1, "problems_with_more_than_one_result": [], "with_differences": [], "unstable": []})
        write(self.root, "designs", "x.w1.c", "x", [1.0], method="forest", result="b")
        write(self.root, "designs", "x.w1.d", "x", [1.0], method="forest", different=1)
        write(self.root, "designs", "x.w1.e", "x", [1.0, 1.0], method="forest", result=("a", "c"))
        got = summarise.derive(rows_of(self.root))["identity"]
        self.assertEqual((len(got["problems_with_more_than_one_result"]), got["with_differences"], got["unstable"]), (1, ["x.w1.d"], ["x.w1.e"]))

    def test_repetitions_of_one_cell_and_one_code(self):
        write(self.root, "designs", "x.w1.a", "x", [4.0, 9.0], code=("c", "d"))
        with self.assertRaisesRegex(SystemExit, "different code"):
            rows_of(self.root)
        write(self.root, "designs", "x.w1.a", "x", [4.0, 9.0], options={"leaf": 8})
        write(self.root, "designs", "x.w1.a", "x", [4.0], options={"leaf": 64})                 # only the first repetition
        with self.assertRaisesRegex(SystemExit, "different cells"):
            rows_of(self.root)

    def test_differences_and_load_are_the_largest_of_the_repetitions(self):
        write(self.root, "designs", "q.w1.tree-frontier", "q", [2.0, 2.0])
        write(self.root, "designs", "q.w1.strips-as-published", "q", [6.0, 6.0], method="strips")
        write(self.root, "designs", "q.w0.tree-frontier", "q", [1.0, 1.0, 1.0], options={"w": 0.0}, result="b")
        for name, key, value in (("q.w1.strips-as-published.r1", "different_eta", 1), ("q.w0.tree-frontier.r1", "different_parents", 1),
                                 ("q.w1.tree-frontier.r0", "others_percent", 7.0), ("q.w1.tree-frontier.r1", "suspended_s", 60.0)):
            self.change(name, **{key: value})
        rows = rows_of(self.root)
        got = summarise.derive(rows)
        self.assertEqual(sorted(got["identity"]["with_differences"]), ["q.w0.tree-frontier", "q.w1.strips-as-published"])
        self.assertEqual(got["identity"]["problems_with_more_than_one_result"], [])              # another weight is another problem
        self.assertEqual(got["time_relative_to_the_tree_with_frontier_one_thread"]["q.w1"], {"strips-as-published": 3.0})
        self.assertEqual({row["id"]: row["others_percent"] for row in rows}["q.w1.tree-frontier"], 7.0)
        self.assertEqual(got["still_disturbed"], {"designs/q.w1.tree-frontier": {"others_percent": 7.0, "suspended_s": 60.0}})

    def test_the_load_counts_from_one_second_on(self):
        write(self.root, "designs", "x.w1.a", "x", [1.0, 1.0, 1.0])
        self.change("x.w1.a.r0", elapsed_s=0.97, others_percent=80.0)                           # shorter than a second: it says nothing
        self.change("x.w1.a.r2", elapsed_s=1.05, others_percent=31.0)
        write(self.root, "designs", "x.w1.b", "x", [0.1], elapsed=0.2)
        a, b = rows_of(self.root)
        self.assertEqual((a["others_percent"], a["disturbed"], b["others_percent"], b["disturbed"]), (31.0, 1, None, 0))

    def test_the_complete_catalogue_ends_the_series(self):
        write(self.root, "designs", "scedc-qtm.w1.tree-frontier", "scedc-qtm", [3.0], events=1_811_362)
        write(self.root, "designs", "scsn-gc2025.w1.tree-frontier", "scsn-gc2025", [3.0], events=806_005)
        write(self.root, "scaling", "scedc-qtm.n1000.tree-1", "scedc-qtm", [0.1], events=1000, thin=1000)
        self.assertEqual(summarise.derive(rows_of(self.root))["series"], {"scedc-qtm tree-1": [(1000, 0.1), (1_811_362, 3.0)]})
        for design, cap, seconds in (("forest-maxima", 1, 8.0), ("forest-frontier", 3, 9.0)):          # the variant of the plan scaling, not both
            write(self.root, "designs", f"scedc-qtm.w1.{design}", "scedc-qtm", [seconds], events=1_811_362, method="forest", options={"cap": cap})
        for cap, seconds in ((1, 8.0), (3, 9.0)):
            write(self.root, "scaling", "scedc-qtm.n1000.forest-1", "scedc-qtm", [0.2], events=1000, thin=1000, method="forest", options={"cap": cap})
            self.assertEqual(summarise.derive(rows_of(self.root))["series"]["scedc-qtm forest-1"], [(1000, 0.2), (1_811_362, seconds)])

    def test_slope_and_crossover(self):
        for n, tree, scan in ((1000, 3.0, 1.0), (10_000, 2.0, 4.0), (100_000, 10.0, 9.0), (1_000_000, 100.0, 900.0), (10_000_000, 1000.0, 90_000.0)):
            write(self.root, "scaling", f"q.n{n}.tree-1", "q", [tree], events=n, thin=n)
            write(self.root, "scaling", f"q.n{n}.scan-1", "q", [scan], events=n, thin=n, method="scan")
        body = summarise.derive(rows_of(self.root))
        self.assertAlmostEqual(body["slopes_from_100000_events"]["q tree-1"], 1.0)              # sizes under 100 000 do not count
        self.assertAlmostEqual(body["slopes_from_100000_events"]["q scan-1"], 2.0)
        self.assertEqual(body["crossover_with_the_scan"]["q, 1 threads"]["tree_faster_from"], 1_000_000)
        write(self.root, "scaling", "q.n1000.scan-sample", "q", [1.0], events=1000, method="scan", targets=20)
        self.assertNotIn("q scan-sample", summarise.derive(rows_of(self.root))["series"])          # a sample of queries is not a point of a series


class Complete(unittest.TestCase):
    """Q1 fails when a planned cell is missing, was not compared or differs; the plan stops at the same three."""

    def setUp(self):
        def item(name, repetitions, reference=False, method="index"):
            return {"id": name, "cell": {"method": method}, "repetitions": repetitions, "reference": reference}

        def row(method, repetitions, compared):
            return {"cell": {"method": method}, "repetitions": repetitions, "compared": compared}
        self.planned = {("designs", i["id"]): i for i in (item("scan", 1, True, "scan"), item("tree", 3), item("rows", 1, method="numpy-rows"))}
        self.row = row
        self.table = {("designs", "scan"): row("scan", 1, 0), ("designs", "tree"): row("index", 3, 3), ("designs", "rows"): row("numpy-rows", 1, 1)}
        self.identity = {"problems_with_more_than_one_result": [], "with_differences": [], "unstable": []}

    def met(self, **identity):
        return decide.exact(self.table, {**self.identity, **identity}, self.planned)

    def test_exact(self):
        self.assertTrue(self.met()["met"])
        for key in self.identity:
            self.assertFalse(self.met(**{key: ["tree"]})["met"])
        self.table["designs", "tree"] = self.row("index", 3, 2)
        self.assertEqual((self.met()["met"], self.met()["not_compared"]), (False, ["designs/tree"]))
        self.table["designs", "tree"] = self.row("strips", 3, 3)
        self.assertEqual((self.met()["met"], self.met()["another_cell"]), (False, ["designs/tree"]))
        self.table["designs", "tree"] = self.row("index", 2, 2)
        self.assertEqual((self.met()["met"], self.met()["missing"]), (False, ["designs/tree"]))
        self.table["designs", "tree"] = self.row("index", 4, 4)                                    # one more than planned
        self.assertEqual((self.met()["met"], self.met()["missing"]), (False, ["designs/tree"]))
        del self.table["designs", "tree"]
        self.assertEqual((self.met()["met"], self.met()["missing"]), (False, ["designs/tree"]))
        self.table.update({("designs", "tree"): self.row("index", 3, 3), ("designs", "old"): self.row("index", 3, 3)})
        self.assertEqual((self.met()["met"], self.met()["not_planned"]), (False, ["designs/old"]))
        self.planned = {}
        self.assertFalse(self.met()["met"])

    def test_the_plan_stops(self):
        tree, scan, rows = (self.planned["designs", name] for name in ("tree", "scan", "rows"))
        execute.verify(tree, {"different_parents": 0, "different_eta": 0})
        execute.verify(scan, {})
        execute.verify(rows, {"different_parents": 5, "different_eta": 1000})
        for body in ({}, {"different_parents": 0}, {"different_parents": 1, "different_eta": 0}, {"different_parents": 0, "different_eta": 1}):
            with self.assertRaises(SystemExit):
                execute.verify(tree, body)

    def test_every_planned_cell_has_a_reference(self):
        def problem(cell):
            options = cell["options"]
            return json.dumps([{k: v for k, v in cell.items() if k not in ("method", "options", "memory", "targets")},
                               options.get("d", 1.6), options.get("w", 1.0), options.get("r_min", 0.0)], sort_keys=True)
        tuned, known = plans.configurations(), set()
        for name in ("designs", *(p for p in plans.PLANS if p != "designs")):
            plan = plans.PLANS[name](tuned)
            known |= {problem(item["cell"]) for item in plan if item["reference"]}
            self.assertEqual([item["id"] for item in plan if problem(item["cell"]) not in known], [], name)
            self.assertTrue(all(item["cell"]["method"] == "scan" or item["cell"]["catalogue"].startswith("etas") for item in plan if item["reference"]))
            for item in plan:                                                   # a reference which is not the scan is compared with it
                if item["reference"] and item["cell"]["method"] != "scan":
                    self.assertTrue(any(i["cell"]["method"] == "scan" and problem(i["cell"]) == problem(item["cell"]) for i in plan), item["id"])


class Attempts(unittest.TestCase):
    """execute.main() with a stand-in for cell.py, which gives the seconds of suspension and the load of other programs written here."""

    def run_plan(self, root, plan, runs):
        """The names of the cells in the order in which they were measured."""
        order, runs = [], iter(runs)

        def cell(command, **_):
            order.append(json.loads(command[4])["name"] + ("*" if "--reference" in command else ""))
            suspended, others, *different = next(runs)
            if others is None:
                return execute.subprocess.CompletedProcess(command, 1, "", "it broke")
            pathlib.Path(command[5]).write_text(json.dumps({"elapsed_s": 9.0, "suspended_s": suspended, "others_percent": others, "info": {"total_s": 1.0},
                                                            "different_parents": sum(different), "different_eta": 0}), encoding="utf-8")
            return execute.subprocess.CompletedProcess(command, 0, "", "")
        (root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
        with unittest.mock.patch.object(execute.subprocess, "run", cell), unittest.mock.patch.object(execute, "wait_until_idle", lambda *_: (1.0, 0.0)), \
                unittest.mock.patch.object(execute, "keep_awake"), unittest.mock.patch("builtins.print"), \
                unittest.mock.patch.object(sys, "argv", ["execute.py", str(root / "plan.json"), "--out", str(root / "out")]):
            self.status = execute.main()
        return order

    def test_what_is_measured_again_and_what_is_kept(self):
        plan = [{"id": "x", "cell": {"name": "x", "method": "index"}, "repetitions": 1, "reference": False}]
        for runs, attempts, kept in (([(0.0, 5.0)], 1, (0.0, 5.0)), ([(0.0, 9.0), (0.0, 2.0)], 2, (0.0, 2.0)), ([(0.0, 9.0), (0.0, 7.0), (0.0, 8.0)], 3, (0.0, 7.0)),
                                     ([(60.0, 0.0), (0.0, 3.0)], 2, (0.0, 3.0))):
            with tempfile.TemporaryDirectory() as folder:
                root = pathlib.Path(folder)
                self.assertEqual(self.run_plan(root, plan, runs), ["x"] * attempts)
                got = json.loads((root / "out" / "x.r0.json").read_text(encoding="utf-8"))
                self.assertEqual(((got["suspended_s"], got["others_percent"]), got["attempts"], self.status), (kept, attempts, 0))
                self.assertEqual(self.run_plan(root, plan, []), [])                                # a finished cell is not measured again

    def test_a_run_that_differs_stays_on_disk(self):
        plan = [{"id": "x", "cell": {"name": "x", "method": "index"}, "repetitions": 1, "reference": False}]
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(SystemExit, "Q1"):
                self.run_plan(pathlib.Path(folder), plan, [(0.0, 0.0, 3)])
            self.assertEqual([p.name for p in (pathlib.Path(folder) / "out").iterdir()], ["x.r0.attempt"])

    def test_order_and_failures(self):
        def item(name, repetitions, reference=False):
            return {"id": name, "cell": {"name": name, "method": "index"}, "repetitions": repetitions, "reference": reference}
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            order = self.run_plan(root, [item("a", 2), item("b", 1), item("scan", 2, True)], [(0.0, 0.0), (0.0, None), (0.0, 0.0), (0.0, 0.0), (0.0, 0.0)])
            self.assertEqual((order[0], sorted(order[1:3]), order[3:], self.status), ("scan*", ["a", "b"], ["scan*", "a"], 1))
            failed = order[1]
            self.assertEqual([p.name for p in (root / "out").glob("*.error.txt")], [f"{failed}.r0.error.txt"])
            self.assertEqual((self.run_plan(root, [item("a", 2), item("b", 1), item("scan", 2, True)], [(0.0, 0.0)]), self.status), ([failed], 0))


class Tuning(unittest.TestCase):
    """The rules of tune.py on costs written by hand."""

    def test_ranking(self):
        order, score = tune.ranked(np.array([[1.0, 80.0], [3.0, 20.0], [2.0, 10.0]]))                # ratios 1 and 8, 3 and 2, 2 and 1
        self.assertEqual(order.tolist(), [2, 1, 0])
        np.testing.assert_allclose(score, np.sqrt([8.0, 6.0, 2.0]))

    def test_main_design(self):
        self.assertEqual(tune.main_design({"forest, frontier": 1.0, "tree, frontier": 1.09, "tree, maxima": 1.2}), "tree, frontier")
        self.assertEqual(tune.main_design({"forest, frontier": 1.0, "tree, frontier": 1.11, "tree, maxima": 1.2}), "forest, frontier")
        self.assertEqual(tune.main_design({"tree, frontier": 1.05, "magnitude bands": 1.0, "tree, maxima": 9.0}), "magnitude bands")   # two each
        self.assertEqual(tune.main_design({"tree, maxima": 1.05, "tree, frontier": 1.0}), "tree, maxima")

    def test_edges(self):
        offered = [dict(cap=cap, leaf=leaf, stop=stop) for cap in (1, 2, 3) for leaf in (16, 32, 64) for stop in (False, True)]
        got = {(name, value) for name, values in (("cap", (1, 2, 3)), ("leaf", (16, 32, 64)), ("stop", (False, True))) for value in values
               if tune.at_the_edge(name, value, offered)}
        self.assertEqual(got, {("cap", 3), ("leaf", 16), ("leaf", 64)})
        self.assertFalse(tune.at_the_edge("factor", 1.0, [{"factor": 1.0}]))
        self.assertFalse(tune.at_the_edge("cap", 2, [dict(cap=2), dict(cap=3)]))                      # one pair is another design
        self.assertTrue(tune.at_the_edge("cap", 3, [dict(cap=3), dict(cap=4)]))

    def test_the_whole_script(self):
        """Every weight has its own choice; a design tuned again leaves the others as they were; the main design is the best with w = 1."""
        catalogue, seconds = tuple(np.arange(4.0) for _ in range(4)), {("index", 1): 1.0, ("bands", 1): 2.0, ("bands", 0): 0.1}
        with tempfile.TemporaryDirectory() as folder, unittest.mock.patch.multiple(
                tune, load=lambda name: catalogue, keep_awake=lambda: None, wait_until_idle=lambda patience_s: None, disturbed=lambda seen: False,
                SPACE={"tree, frontier": ("index", {1: [dict(cap=2), dict(cap=3), dict(cap=4)]}), "magnitude bands": ("bands", {1: [dict(cap=3)], 0: [dict(cap=3)]})},
                cost=lambda method, c, w, config: seconds[method, w] * (1 + abs(config["cap"] - 3))), unittest.mock.patch("builtins.print"):
            out = pathlib.Path(folder) / "tuning.json"
            def run_it(*more):
                with unittest.mock.patch.object(sys, "argv", ["tune.py", "--out", str(out), *more]):
                    tune.main()
                return json.loads(out.read_text(encoding="utf-8"))
            first = run_it()
            self.assertEqual((first["main_design"], first["designs"]["tree, frontier"]["w=1"]["chosen"]), ("tree, frontier", {"cap": 3}))
            self.assertEqual({name: set(body) for name, body in first["designs"].items()},
                             {"tree, frontier": {"method", "w=1"}, "magnitude bands": {"method", "w=1", "w=0"}})
            self.assertAlmostEqual(first["designs"]["magnitude bands"]["w=0"]["geometric_mean_s"], 0.1)
            seconds.update({("index", 1): 8.0, ("bands", 1): 9.0})
            again = run_it("--only", "tree, frontier")
            self.assertEqual(again["designs"]["magnitude bands"], first["designs"]["magnitude bands"])
            self.assertAlmostEqual(again["designs"]["tree, frontier"]["w=1"]["geometric_mean_s"], 8.0)
            self.assertEqual(again["main_design"], "magnitude bands")
            self.assertEqual(again["designs"]["tree, frontier"]["w=1"]["attempts"], 1)
            with unittest.mock.patch.object(tune, "disturbed", side_effect=[False, True, True] + [False] * 20):
                self.assertEqual(run_it("--only", "magnitude bands")["designs"]["magnitude bands"]["w=1"]["attempts"], 3)     # after two disturbed ones
            self.assertEqual(sorted(name.split("/")[-1] for name in again["sources"]), sorted(tune.TIMED))
            for key in ("catalogues", "sources"):
                out.write_text(json.dumps({**again, key: {}}), encoding="utf-8")
                with self.assertRaises(SystemExit):
                    run_it("--only", "tree, frontier")

    def test_ranking_and_choice_use_the_measured_costs(self):
        """Stage 1 leaves out all but five; stage 2 may prefer another one of them, and keeps the median of three passes."""
        calls = collections.Counter()

        def cost(method, catalogue, w, config):
            calls[config["leaf"]] += 1
            quick = calls[config["leaf"]] <= 1 + len(tune.FIRST)                                     # the warm-up and stage 1
            return {1: 1.0, 2: 1.1, 3: 1.2, 4: 1.3, 5: 1.4, 6: 9.0}[config["leaf"]] if quick else {1: 5.0, 2: 1.0, 3: 2.0, 4: 3.0, 5: 4.0}[config["leaf"]]
        space = {"tree, maxima": ("index", {1: [dict(leaf=leaf) for leaf in (6, 5, 4, 3, 2, 1)]})}
        with unittest.mock.patch.multiple(tune, SPACE=space, cost=cost, wait_until_idle=lambda patience_s: None):
            got = tune.tuned("tree, maxima", 1, dict.fromkeys(tune.DEVELOPMENT), None)
        self.assertEqual([r["leaf"] for r in got["stage_1"]["ranking"]], [1, 2, 3, 4, 5, 6])
        self.assertEqual([r["leaf"] for r in got["stage_2"]["ranking"]], [2, 3, 4, 5, 1])
        self.assertEqual((got["chosen"], got["edges"]), ({"leaf": 2}, []))
        self.assertEqual(calls[2], 1 + len(tune.FIRST) + tune.PASSES * len(tune.DEVELOPMENT))

    def test_the_tuning_never_opens_an_external_catalogue(self):
        self.assertFalse(set(tune.DEVELOPMENT) & set(EXTERNAL))
        self.assertLessEqual(set(tune.FIRST), set(tune.DEVELOPMENT))
        self.assertEqual(set(tune.PARAMETERS), set(tune.SPACE))
        for name, (_, space) in tune.SPACE.items():                                                  # free parameters of the grid for w = 1
            self.assertEqual(sum(len({c[key] for c in space[1]}) > 1 for key in space[1][0]), tune.PARAMETERS[name], name)


TUNING = HERE.parent / "results" / "development" / "tuning.json"


@unittest.skipUnless(TUNING.exists(), "the designs have not been tuned")
class Tuned(unittest.TestCase):
    """The parameters written in the code, and the design that decide.py takes as the main one, are those of tuning.json."""

    def test_defaults(self):
        tuning = json.loads(TUNING.read_text(encoding="utf-8"))
        chosen = {name: body["w=1"]["chosen"] for name, body in tuning["designs"].items()}
        self.assertEqual(tuning["main_design"].replace(", ", "-"), decide.MAIN)
        self.assertEqual({"leaf": api.LEAF, "cap": api.CAP}, chosen["tree, frontier"])
        script = (HERE.parent / "js" / "exact-parent.js").read_text(encoding="utf-8")
        self.assertIn(f"LEAF = {api.LEAF}, CAP = {api.CAP};", script)
        self.assertEqual(run.DEFAULTS["strips"], chosen["strips, as published"])
        self.assertIn(run.DEFAULTS["forest"], (chosen["forest, frontier"], chosen["forest, maxima"]))
        self.assertEqual(run.DEFAULTS["bands"], chosen["magnitude bands"])
        self.assertEqual(run.DEFAULTS["spacetime"], chosen["space-time tree"])

    def test_each_weight_has_its_parameters(self):
        designs, zero = json.loads(TUNING.read_text(encoding="utf-8"))["designs"], plans.configurations(0)
        self.assertEqual(set(zero), {"tree, frontier"} | {name for name, body in designs.items() if "w=0" in body})
        self.assertEqual(zero["tree, frontier"][1], {"leaf": api.LEAF, "cap": api.CAP})              # what a user of the library gets
        self.assertEqual(zero["tree, maxima"][1], designs["tree, maxima"]["w=0"]["chosen"])
        for item in plans.designs(plans.configurations()):
            for name, (_, chosen) in plans.configurations(int(item["cell"]["options"]["w"] > 0)).items():
                if item["id"].split(".")[-1] == name.replace(", ", "-").replace(" ", "-"):
                    self.assertLessEqual(chosen.items(), item["cell"]["options"].items(), item["id"])

    def test_the_plans_are_those_of_the_tuning(self):
        tuned = plans.configurations()
        for name, make in plans.PLANS.items():
            path = HERE.parent / "experiments" / "plans" / f"{name}.json"
            if path.exists():
                self.assertEqual(json.loads(path.read_text(encoding="utf-8")), json.loads(json.dumps(list(make(tuned)))), name)


class Measurement(unittest.TestCase):
    def test_watch(self):
        seen = Watch().read()
        self.assertEqual(set(seen), {"elapsed_s", "suspended_s", "others_percent"})
        self.assertEqual(seen["suspended_s"], 0.0)
        for asleep, expected in ((0.016, 0.0), (1.2, 1.2)):                                       # the two clocks differ by a tick of 15.6 ms
            watch = Watch()
            with unittest.mock.patch("common.time.perf_counter", return_value=watch.begin + 5), \
                    unittest.mock.patch.object(Watch, "_awake", return_value=watch.awake + 5 - asleep):
                self.assertEqual(watch.read()["suspended_s"], expected)

    def test_disturbed(self):
        for elapsed, suspended, others, expected in ((9.0, 0.0, 5.0, False), (9.0, 0.0, 5.1, True), (0.9, 0.0, 50.0, False), (9.0, 1.1, 0.0, True)):
            self.assertEqual(disturbed({"elapsed_s": elapsed, "suspended_s": suspended, "others_percent": others}), expected)


class Seal(unittest.TestCase):
    def test_only_section_10_may_grow(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "PROTOCOL.md"
            seals = [path.write_bytes(text) and freeze.digest(path) for text in (b"a\n## 9. b\n\n## 10. c\n\nNone.\n", b"a\n## 9. b\n\n## 10. c\n\nA change.\n",
                                                                               b"A\n## 9. b\n\n## 10. c\n\nNone.\n")]
        self.assertEqual((seals[0] == seals[1], seals[0] == seals[2]), (True, False))

    def test_only_a_tuning_of_the_present_code_is_sealed(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            for name in ("experiments/plans", "results/development"):
                (root / name).mkdir(parents=True)
            (root / "experiments" / "plans" / "designs.json").touch()
            now = {"files": {"tree.py": "a", "run.py": "b"}, "prepared_catalogues": {}, "engines_published_earlier": {}}
            for body, sealed in (({}, False), ({"sources": {"tree.py": "c"}}, False), ({"sources": {"tree.py": "a"}}, True)):
                (root / "results" / "development" / "tuning.json").write_text(json.dumps(body), encoding="utf-8")
                with unittest.mock.patch.multiple(freeze, PACKAGE=root, SEAL=root / "FREEZE.json", state=lambda: now), \
                        unittest.mock.patch.object(sys, "argv", ["freeze.py"]), unittest.mock.patch("builtins.print"):
                    if sealed:
                        freeze.main()
                    else:
                        with self.assertRaisesRegex(SystemExit, "tuning.json"):
                            freeze.main()
                self.assertEqual((root / "FREEZE.json").exists(), sealed)


class JavaScript(unittest.TestCase):
    def test_what_is_finished_is_kept_and_compared(self):
        """javascript.measure() with a stand-in for Node, twice, and then with another hash in one of the finished files."""
        calls = []

        def node(inputs, name, method, repetitions):
            calls.append(method)
            return json.dumps({"seconds": [1.0] * repetitions, "different_from_python": 0, "digest": "a"})
        with tempfile.TemporaryDirectory() as folder, unittest.mock.patch("builtins.print"), unittest.mock.patch.multiple(
                javascript, CATALOGUES={"ssn-m35": None}, wait_until_idle=lambda limit: (0.0, 0.0), disturbed=lambda seen: False):
            out = pathlib.Path(folder)
            for _ in range(2):
                javascript.measure("node", node, None, out, 5.0, {})
                self.assertEqual(calls, ["index", "definition"])
            (out / "node-ssn-m35-index.json").write_text(json.dumps({"digest": "b"}), encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "Q7"):
                javascript.measure("node", node, None, out, 5.0, {})


class Decisions(unittest.TestCase):
    def table(self, strips, scan, wide, frontier=2.0):
        table = {}
        for k, name in enumerate(EXTERNAL):
            table["designs", f"{name}.w0.tree-maxima"] = {"total_s": 0.001}                      # another weight does not count
            for design, seconds in (("tree-frontier", frontier), ("tree-maxima", 3.0), ("strips-as-published", 2.0 * strips[k]), ("scan-1", 2.0 * scan[k]),
                                    ("tree-frontier-12", 0.5), ("scan-12", 0.5 * wide[k])):
                table["designs", f"{name}.w1.{design}"] = {"total_s": seconds}
            table["designs", f"{name}.w1.space-time-tree"] = {"total_s": 1.0, "scaled_total_s": 50.0}
        return table

    def test_costs(self):
        got = decide.costs(self.table([2, 2.5, 1.9, 3, 9], [10] * 5, [10, 11, 12, 13, 14]))
        main = got["no_design_is_faster_than_the_main_one"]
        self.assertEqual((main["met"], main["fastest"]), (True, "tree-frontier"))
        self.assertAlmostEqual(main["geometric_mean_s"]["space-time-tree"], 50.0)
        self.assertNotIn("scan-1", main["geometric_mean_s"])
        self.assertTrue(got["faster_than_the_strip_search"]["met"])                              # four of five
        self.assertTrue(got["an_order_of_magnitude_faster_than_the_scan"]["met"])
        got = decide.costs(self.table([2, 1.9, 1.9, 3, 9], [10] * 5, [10, 9.9, 12, 13, 14]))
        self.assertFalse(got["faster_than_the_strip_search"]["met"])                             # three of five
        self.assertFalse(got["an_order_of_magnitude_faster_than_the_scan"]["met"])

    def test_times_closer_than_ten_per_cent(self):
        for frontier, met in ((3.29, True), (3.31, False)):                                      # against the 3 s of the maxima
            got = decide.costs(self.table([9] * 5, [10] * 5, [10] * 5, frontier=frontier))["no_design_is_faster_than_the_main_one"]
            self.assertEqual((got["met"], got["fastest"]), (met, "tree-maxima"))

    def test_frontier(self):
        for same, own, met in (([1.5, 1.6, 1.7, 2.0, 1.0], [1.5] * 5, True), ([1.5, 1.6, 1.4, 2.0, 1.0], [1.5] * 5, False),
                               ([2.0] * 5, [1.5, 1.4, 1.4, 2.0, 2.0], False)):
            table = {}
            for name, value, tuned in zip(EXTERNAL, same, own):
                table["ablation", f"{name}.cap1"], table["ablation", f"{name}.cap4"] = {"total_s": value * 2}, {"total_s": 2.0}
                table["designs", f"{name}.w1.tree-maxima"], table["designs", f"{name}.w1.tree-frontier"] = {"total_s": tuned * 4}, {"total_s": 4.0}
            self.assertEqual(decide.frontier(table, 4)["met"], met)

    def test_shares(self):
        with tempfile.TemporaryDirectory() as folder:
            body = {"catalogue": "x", "groups": {"restrictions": {"rules": {"500 km": {"at_thresholds": {"mixture": {
                "exact": {"strong_links": 200, "events": 1000, "families": 20}, "strong_links_changed": 3, "types_changed": 4,
                "types_changed_in_one_family": 1, "clustered_events": 50, "mainshock_changed": 1, "families_broken": 3, "large_families": 8,
                "leaf_depth_changed": 2}}}}}}}
            (pathlib.Path(folder) / "audit-x-m2-d1.6-w1.json").write_text(json.dumps(body), encoding="utf-8")
            got = decide.shares(pathlib.Path(folder))["x"]["m2-d1.6-w1"]["restrictions"]["500 km"]["mixture"]
        for key, value in (("strong_links_changed", 1.5), ("types_changed", 0.4), ("mainshock_changed", 2.0), ("families_broken", 15.0),
                           ("leaf_depth_changed", 25.0),
                           ("one_family_percent_of_types_changed", 25.0)):
            self.assertAlmostEqual(got[key if key.startswith("one") else f"{key}_percent"], value)

    @staticmethod
    def audits(group, rules, threshold, values):
        """One complete run and one above completeness; ``values[catalogue][rule]`` gives the changed measures of each."""
        empty = {**{f"{k}_changed_percent": 0.0 for k in ("strong_links", "types", "mainshock", "leaf_depth")}, "families_broken_percent": 0.0}
        return {name: {run: {group: {rule: {threshold: {**empty, **values.get(name, {}).get(rule, ({}, {}))[k]}} for rule in rules}}
                       for k, run in enumerate(("d1.6-w1", "m2-d1.6-w1"))} for name in EXTERNAL}

    def test_harmless_needs_every_measure_in_every_run(self):
        one = {"strong_links_changed_percent": 1.0}, {}
        two = {}, {"mainshock_changed_percent": 2.0}
        three, four = ({"types_changed_percent": 1.0}, {}), ({}, {"families_broken_percent": 1.5})
        share = self.audits("restrictions", decide.RESTRICTIONS, "mixture", {
            "scsn-hs2011": {"500 km": one}, "geonet-nz": {"horizon": two, "20 years": ({"types_changed_percent": 0.99}, {})}, "scedc-qtm": {"20 km": three},
            "comcat-global": {"previous 5000": four}})
        share["scsn-hs2011"]["m3.5-d1.6-w1"] = {"restrictions": {"horizon": {"mixture": {"strong_links_changed_percent": 50.0}}}}    # not a judged run
        got = decide.harmless(share)
        self.assertNotIn("travel time", got["scsn-hs2011"])                                        # another definition, not a shortcut
        self.assertEqual({(name, rule) for name in got for rule in got[name] if not got[name][rule]["harmless"]},
                         {("scsn-hs2011", "500 km"), ("geonet-nz", "horizon"), ("scedc-qtm", "20 km"), ("comcat-global", "previous 5000")})
        del share["scsn-gc2025"]["d1.6-w1"]["restrictions"]["500 km"]["mixture"]                   # a fit without a crossing: no verdict
        self.assertIsNone(decide.harmless(share)["scsn-gc2025"]["500 km"]["harmless"])

    def test_convention_needed_in_two_regions(self):
        both = {"types_changed_percent": 1.0}, {"leaf_depth_changed_percent": 3.0}
        once = {"types_changed_percent": 9.0}, {}
        for values, met in (({"scsn-hs2011": {"latest": both}, "scedc-qtm": {"latest": both}}, False),               # one region
                            ({"scsn-hs2011": {"latest": both}, "geonet-nz": {"latest": both}}, True),
                            ({"scsn-hs2011": {"latest": both}, "geonet-nz": {"latest": once}}, False),
                            ({"scsn-hs2011": {"latest": both}, "geonet-nz": {"skipped": both}}, False),               # two conventions
                            ({name: {rule: both for rule in decide.CONVENTIONS if decide.CONVENTIONS[rule].get("resolved")} for name in EXTERNAL}, False)):
            self.assertEqual(decide.convention_needed(self.audits("conventions", decide.CONVENTIONS, "refitted", values))["met"], met)
        self.assertEqual([rule for rule, options in decide.CONVENTIONS.items() if options.get("resolved")],
                         ["coincident at 10 m, 1 s added", "floor 10 m", "floor 100 m", "noise 1e-5 degrees"])


class Main(unittest.TestCase):
    """decide.main() from files: every rule with a case that meets it and one that does not."""
    IDENTITY = ("problems_with_more_than_one_result", "with_differences", "unstable")
    TIMES = {"tree-frontier": 1.0, "tree-maxima": 2.0, "strips-as-published": 4.0, "scan-1": 20.0, "tree-frontier-12": 1.0, "scan-12": 20.0}

    def decide(self, *, wrong=(), slope=1.0, restriction=(0.5, 0.5), convention=(0.5, 0.5), catalogues=5, absent=None, unplanned=False,
               short=None, **times):
        def row(plan, name, seconds, cap):
            return {"plan": plan, "id": name, "cell": {"method": "index"}, "options": {"cap": cap}, "total_s": seconds, "repetitions": 1, "compared": 1}

        def rules_of(strong, types):
            return {"at_thresholds": {k: {"exact": {"strong_links": 100, "events": 100, "families": 100}, "strong_links_changed": strong, "types_changed": types,
                                          "types_changed_in_one_family": 0, "clustered_events": 100, "mainshock_changed": 0, "families_broken": 0,
                                          "large_families": 100, "leaf_depth_changed": 0} for k in ("mixture", "refitted")}}
        rows = [row("designs", f"{n}.w1.{d}", s, 4) for n in EXTERNAL for d, s in {**self.TIMES, **times}.items() if s is not None]
        rows += [row("designs", f"{n}.w0.{d}", s, 4) for n in EXTERNAL for d, s in (("tree-frontier", 1.0), ("tree-maxima", 1.0))]
        rows += [row("ablation", f"{n}.cap{k}", 3.0 - k / 2, k) for n in EXTERNAL for k in (1, 4)]
        planned = {(r["plan"], r["id"]): {"cell": r["cell"], "repetitions": 1, "reference": False} for r in rows}
        if unplanned:
            planned["adverse", "never run"] = {"cell": {"method": "index"}, "repetitions": 1, "reference": False}
        derived = {"identity": {k: ["x"] if k in wrong else [] for k in self.IDENTITY}, "still_disturbed": {"scaling/x": 6.0}, "slopes_from_100000_events": {"etas tree-1": slope, "etas scan-1": 2.0}}
        runs = [(name, cut, 1.6, None) for name in EXTERNAL for cut in (None, 2.0)]
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            (root / "cells.json").write_text(json.dumps(rows), encoding="utf-8")
            (root / "derived.json").write_text(json.dumps(derived), encoding="utf-8")
            for name, count in decide.FILES.items():
                (root / name).mkdir()
                for k in range(count - (name == short)):
                    (root / name / f"{k}.json").touch()
            for name, cut, d, _ in runs:
                if name == absent and cut:
                    continue
                shares = {"restrictions": {rule: rules_of(*restriction) if rule == "500 km" else rules_of(0, 0) for rule in decide.RESTRICTIONS},
                          "conventions": {rule: rules_of(*convention) if rule == "latest" and EXTERNAL.index(name) >= 5 - catalogues else rules_of(0, 0)
                                          for rule in decide.CONVENTIONS}}
                body = {"catalogue": name, "groups": {group: {"rules": rules} for group, rules in shares.items()}}
                (root / decide.file_name(name, cut, d)).write_text(json.dumps(body), encoding="utf-8")
            arguments = ["decide.py", "--summary", folder, "--audit", folder, "--results", folder, "--out", folder]
            with unittest.mock.patch.object(sys, "argv", arguments), \
                    unittest.mock.patch.object(decide, "PLANNED", runs), unittest.mock.patch.object(decide, "planned_cells", lambda: planned), \
                    unittest.mock.patch("builtins.print"):
                decide.main()
            return json.loads((root / "decisions.json").read_text(encoding="utf-8"))

    def test_every_rule_can_fail(self):
        good = self.decide()
        self.assertTrue(good["gate"] and good["Q1_exact"]["met"] and good["Q2_cost"]["close_to_linear"]["etas tree-1"]["met"] and good["Q3_frontier"]["met"]
                        and good["Q2_cost"]["no_design_is_faster_than_the_main_one"]["met"])
        self.assertEqual(list(good["Q2_cost"]["close_to_linear"]), ["etas tree-1"])                # the scan is not judged
        self.assertEqual(good["still_disturbed"], {"scaling/x": 6.0})
        self.assertTrue(good["Q4_harmless"]["scedc-qtm"]["500 km"]["harmless"])
        self.assertFalse(good["Q5_convention_needed"]["met"])
        for key in self.IDENTITY:
            bad = self.decide(wrong=(key,))
            self.assertFalse(bad["Q1_exact"]["met"] or bad["gate"], key)
        self.assertFalse(self.decide(unplanned=True)["gate"])
        for name in decide.FILES:
            bad = self.decide(short=name)
            self.assertEqual((bad["gate"], bad["incomplete"]), (False, [name]))
        for times in ({"strips-as-published": 1.9}, {"scan-1": 9.0}, {"scan-12": 9.0}):
            self.assertFalse(self.decide(**times)["gate"], times)
        self.assertFalse(self.decide(slope=1.21)["Q2_cost"]["close_to_linear"]["etas tree-1"]["met"])
        self.assertFalse(self.decide(**{"tree-maxima": 0.9})["Q2_cost"]["no_design_is_faster_than_the_main_one"]["met"])
        for share in ((1.0, 0.5), (0.5, 1.0)):
            self.assertFalse(self.decide(restriction=share)["Q4_harmless"]["scedc-qtm"]["500 km"]["harmless"])
        self.assertEqual([self.decide(convention=c, catalogues=k)["Q5_convention_needed"]["met"] for c, k in (((0, 1), 1), ((0, 1), 2), ((1, 0), 5))],
                         [False, True, False])                                                     # one region; two; links only

    def test_a_missing_time_stops_after_naming_it(self):
        with self.assertRaisesRegex(SystemExit, "no verdict: 'scan-1' is missing"):
            self.decide(**{"scan-1": None})

    def test_a_missing_audit_stops(self):
        with self.assertRaisesRegex(SystemExit, "audits missing.*geonet-nz-m2"):
            self.decide(absent="geonet-nz")

    def test_the_mean_uses_the_five_catalogues(self):
        for name in EXTERNAL:
            table = {("designs", f"{n}.{w}.{d}"): {"total_s": s} for n in EXTERNAL for w in ("w0", "w1") for d, s in self.TIMES.items()}
            table["designs", f"{name}.w1.tree-frontier"] = {"total_s": 2.0 ** 5}
            self.assertAlmostEqual(decide.costs(table)["no_design_is_faster_than_the_main_one"]["geometric_mean_s"]["tree-frontier"], 2.0)


if __name__ == "__main__":
    unittest.main()
