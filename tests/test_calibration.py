import os
import sys
import io
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "calibration"))
import run_calibration as rc  # noqa: E402


class Calibration(unittest.TestCase):
    def test_cases_load_and_have_sources(self):
        cases = rc.load_cases()
        self.assertGreaterEqual(len([c for c in cases if c["outcome"] == "hit"]), 5)
        self.assertGreaterEqual(len([c for c in cases if c["outcome"] == "flop"]), 5)
        for c in cases:
            self.assertTrue(c["source"].startswith("https://"), c["name"])

    def test_hits_outscore_flops_on_average(self):
        s = rc.summary(rc.load_cases())
        self.assertGreater(s["rubric"]["hit_mean"], s["rubric"]["flop_mean"])

    def test_auc_maths(self):
        self.assertEqual(rc.auc([3, 4], [1, 2]), 1.0)
        self.assertEqual(rc.auc([1], [1]), 0.5)
        self.assertEqual(rc.auc([1], [2]), 0.0)

    def test_results_file_says_hindsight(self):
        with redirect_stdout(io.StringIO()):
            rc.main()
        with open(os.path.join(ROOT, "calibration", "RESULTS.md"), encoding="utf-8") as fh:
            self.assertIn("hindsight", fh.read())


if __name__ == "__main__":
    unittest.main()
