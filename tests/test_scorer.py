import copy
import io
import json
import math
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "virality", "scripts")
EXAMPLES = os.path.join(ROOT, "skills", "virality", "examples")
sys.path.insert(0, SCRIPTS)
import virality_score as vs  # noqa: E402


def brief(value=3, kind="product", mech=True, **over):
    b = {
        "name": "Test idea",
        "kind": kind,
        "mechanism": {
            "reason_to_share": "a reason" if mech else "",
            "share_moment": "a moment" if mech else "",
            "sharer_payoff": "a payoff" if mech else "",
        },
        "scores": {k: value for k in vs.FACTORS},
    }
    b["scores"].update(over)
    return b


class KFactorMaths(unittest.TestCase):
    def test_k_is_invites_times_conversion(self):
        self.assertAlmostEqual(vs.k_factor(10, 0.2), 2.0)
        self.assertAlmostEqual(vs.k_factor(3, 0.2), 0.6)

    def test_k_rejects_bad_inputs(self):
        with self.assertRaises(vs.BriefError):
            vs.k_factor(-1, 0.2)
        with self.assertRaises(vs.BriefError):
            vs.k_factor(1, 1.5)

    def test_amplification(self):
        self.assertAlmostEqual(vs.amplification(0.5), 2.0)
        self.assertAlmostEqual(vs.amplification(0.0), 1.0)
        self.assertTrue(math.isinf(vs.amplification(1.0)))

    def test_projection_matches_skok_first_cycle(self):
        # Skok's example: 10 customers, K = 2, after one cycle there are 30.
        p = vs.project_users(10, 2.0, 1, 1)
        self.assertEqual(p["generations"], 1)
        self.assertAlmostEqual(p["total_users"], 30)

    def test_projection_geometric_sum(self):
        p = vs.project_users(100, 0.5, 2, 6)  # 3 generations: 100 + 50 + 25 + 12.5
        self.assertEqual(p["generations"], 3)
        self.assertAlmostEqual(p["total_users"], 187.5)

    def test_projection_k_equal_one(self):
        self.assertAlmostEqual(vs.project_users(50, 1.0, 1, 4)["total_users"], 250)

    def test_shorter_cycle_grows_more(self):
        slow = vs.project_users(100, 1.2, 4, 40)["total_users"]
        fast = vs.project_users(100, 1.2, 2, 40)["total_users"]
        self.assertGreater(fast, slow * 5)

    def test_projection_rejects_zero_cycle(self):
        with self.assertRaises(vs.BriefError):
            vs.project_users(10, 1.0, 0, 10)


class Trend(unittest.TestCase):
    def test_exploding(self):
        self.assertEqual(vs.trend_status([100, 130, 170, 230, 310, 420])["status"], "exploding")

    def test_growing(self):
        self.assertEqual(vs.trend_status([100, 108, 117, 126, 136])["status"], "growing")

    def test_flat(self):
        self.assertEqual(vs.trend_status([100, 101, 99, 100, 102])["status"], "flat")

    def test_declining(self):
        self.assertEqual(vs.trend_status([100, 90, 80, 72, 65])["status"], "declining")

    def test_peaked(self):
        self.assertEqual(vs.trend_status([10, 50, 200, 120, 60])["status"], "peaked")

    def test_needs_three_points(self):
        with self.assertRaises(vs.BriefError):
            vs.trend_status([1, 2])

    def test_zero_start_does_not_crash(self):
        self.assertIn(vs.trend_status([0, 0, 5, 10, 20])["status"], ("exploding", "growing"))


class Rubric(unittest.TestCase):
    def test_all_fives_scores_100(self):
        r = vs.score(brief(5))
        self.assertEqual(r["final_score"], 100.0)
        self.assertEqual(r["band"], "Strong candidate")

    def test_all_zeros_scores_0(self):
        r = vs.score(brief(0, mech=False))
        self.assertEqual(r["final_score"], 0.0)
        self.assertEqual(r["band"], "Unlikely to spread on its own")

    def test_all_threes_is_sixty(self):
        self.assertEqual(vs.score(brief(3))["rubric_score"], 60.0)

    def test_weights_differ_by_kind(self):
        b = brief(2, emotion_arousal=5, built_in_sharing=0)
        p = vs.score(b)["rubric_score"]
        b["kind"] = "content"
        c = vs.score(b)["rubric_score"]
        self.assertGreater(c, p)

    def test_weights_cover_all_factors_and_are_positive(self):
        self.assertEqual(len(vs.FACTORS), 12)
        for spec in vs.FACTORS.values():
            self.assertGreater(spec[1], 0)
            self.assertGreater(spec[2], 0)
            self.assertIn(spec[3], vs.EVIDENCE_NOTES)

    def test_every_factor_has_a_lever(self):
        self.assertEqual(set(vs.LEVERS), set(vs.FACTORS))

    def test_detailed_and_plain_scores_agree(self):
        plain = vs.score(brief(4))["rubric_score"]
        b = brief(4)
        b["scores"] = {k: {"score": 4, "evidence": "assumed", "why": "x"} for k in vs.FACTORS}
        self.assertEqual(vs.score(b)["rubric_score"], plain)

    def test_deterministic(self):
        b = brief(3, novelty=5, triggers=1)
        self.assertEqual(json.dumps(vs.score(b), default=str), json.dumps(vs.score(copy.deepcopy(b)), default=str))


class Validation(unittest.TestCase):
    def test_missing_factor(self):
        b = brief(3)
        del b["scores"]["novelty"]
        with self.assertRaises(vs.BriefError):
            vs.score(b)

    def test_unknown_factor(self):
        b = brief(3)
        b["scores"]["vibes"] = 5
        with self.assertRaises(vs.BriefError):
            vs.score(b)

    def test_out_of_range(self):
        with self.assertRaises(vs.BriefError):
            vs.score(brief(3, novelty=6))
        with self.assertRaises(vs.BriefError):
            vs.score(brief(3, novelty=-1))

    def test_bool_is_not_a_score(self):
        with self.assertRaises(vs.BriefError):
            vs.score(brief(3, novelty=True))

    def test_bad_kind(self):
        with self.assertRaises(vs.BriefError):
            vs.score(brief(3, kind="meme"))

    def test_bad_evidence(self):
        with self.assertRaises(vs.BriefError):
            vs.score(brief(3, novelty={"score": 3, "evidence": "vibes"}))

    def test_not_an_object(self):
        with self.assertRaises(vs.BriefError):
            vs.score([1, 2, 3])


class Mechanism(unittest.TestCase):
    def test_all_pass_no_cap(self):
        r = vs.score(brief(4))
        self.assertIsNone(r["mechanism_cap"])
        self.assertTrue(all(m["passed"] for m in r["mechanism"].values()))

    def test_one_fail_caps_at_54(self):
        b = brief(5)
        b["mechanism"]["sharer_payoff"] = ""
        r = vs.score(b)
        self.assertEqual(r["mechanism_cap"], 54.0)
        self.assertEqual(r["final_score"], 54.0)
        self.assertEqual(r["band"], "Possible with heavy push")

    def test_two_fails_cap_at_34(self):
        b = brief(5)
        b["mechanism"]["sharer_payoff"] = ""
        b["mechanism"]["share_moment"] = ""
        r = vs.score(b)
        self.assertEqual(r["final_score"], 34.0)

    def test_stated_but_low_scores_fails(self):
        r = vs.score(brief(4, sharer_payoff=2))
        self.assertFalse(r["mechanism"]["sharer_payoff"]["passed"])
        self.assertIn("below 3", r["mechanism"]["sharer_payoff"]["reason"])

    def test_cap_does_not_raise_a_low_score(self):
        b = brief(1)
        b["mechanism"]["sharer_payoff"] = ""
        self.assertEqual(vs.score(b)["final_score"], vs.score(b)["rubric_score"])

    def test_failed_mechanism_change_listed_first(self):
        b = brief(4)
        b["mechanism"]["sharer_payoff"] = ""
        r = vs.score(b)
        self.assertEqual(r["changes"][0]["factor"], "sharer_payoff")
        self.assertIn("mechanism", r["changes"][0]["why"])


class Output(unittest.TestCase):
    def test_helping_and_hurting(self):
        r = vs.score(brief(3, built_in_sharing=5, broadcast_access=0))
        self.assertEqual(r["helping"][0]["factor"], "built_in_sharing")
        self.assertEqual(r["hurting"][0]["factor"], "broadcast_access")

    def test_changes_target_biggest_headroom(self):
        r = vs.score(brief(4, low_friction=0))
        self.assertEqual(r["changes"][0]["factor"], "low_friction")
        self.assertLessEqual(len(r["changes"]), 4)

    def test_no_changes_when_perfect(self):
        self.assertEqual(vs.score(brief(5))["changes"], [])

    def test_caveat_always_present(self):
        r = vs.score(brief(5))
        self.assertIn("not a forecast", r["caveat"])
        self.assertIn("Caveat", vs.render_markdown(r))

    def test_report_has_required_sections(self):
        md = vs.render_markdown(vs.score(brief(3)))
        for section in ("**Bottom line:**", "## Mechanism check", "## Helping most", "## Hurting most",
                        "## Changes that would raise it most", "## Cheapest way to find out for real", "## Caveat"):
            self.assertIn(section, md)

    def test_band_boundaries(self):
        for value, band in ((75, "Strong candidate"), (74.9, "Plausible"), (55, "Plausible"),
                            (54.9, "Possible with heavy push"), (35, "Possible with heavy push"),
                            (34.9, "Unlikely to spread on its own")):
            self.assertEqual(next(b for b in vs.BANDS if value >= b[0])[1], band)


class Confidence(unittest.TestCase):
    def test_assumed_only_is_low(self):
        self.assertEqual(vs.score(brief(4))["confidence"]["level"], "Low")

    def test_grounded_without_signals_is_medium_at_most(self):
        b = brief(4)
        b["scores"] = {k: {"score": 4, "evidence": "tested"} for k in vs.FACTORS}
        self.assertEqual(vs.score(b)["confidence"]["level"], "Medium")

    def test_high_needs_signals_and_grounding(self):
        b = brief(4)
        b["scores"] = {k: {"score": 4, "evidence": "tested"} for k in vs.FACTORS}
        b["early_signals"] = {"invites_per_user": 2, "invite_conversion": 0.6}
        self.assertEqual(vs.score(b)["confidence"]["level"], "High")

    def test_signals_with_assumptions_is_medium(self):
        b = brief(4)
        b["early_signals"] = {"weekly_counts": [1, 2, 3, 4]}
        self.assertEqual(vs.score(b)["confidence"]["level"], "Medium")


class EarlySignals(unittest.TestCase):
    def test_none_when_empty(self):
        self.assertIsNone(vs.signal_score({}))
        self.assertIsNone(vs.signal_score({"invites_per_user": None, "invite_conversion": None, "weekly_counts": []}))

    def test_k_above_one_scores_high(self):
        self.assertEqual(vs.signal_score({"invites_per_user": 5, "invite_conversion": 0.3})["score"], 90.0)

    def test_k_mid_range(self):
        self.assertEqual(vs.signal_score({"invites_per_user": 1, "invite_conversion": 0.75})["score"], 75.0)

    def test_low_k(self):
        self.assertEqual(vs.signal_score({"invites_per_user": 1, "invite_conversion": 0.25})["score"], 30.0)

    def test_blend_is_half_and_half(self):
        b = brief(3)
        b["early_signals"] = {"invites_per_user": 5, "invite_conversion": 0.3}
        r = vs.score(b)
        self.assertEqual(r["final_score"], round(0.5 * 60 + 0.5 * 90, 1))

    def test_projection_included(self):
        s = vs.signal_score({"invites_per_user": 2, "invite_conversion": 0.25, "cycle_time_days": 2,
                             "seed_users": 100, "horizon_days": 6})
        self.assertEqual(s["projection"]["generations"], 3)
        self.assertEqual(s["projection"]["total_users"], 188)

    def test_communities_score_capped(self):
        self.assertEqual(vs.signal_score({"communities_reached": 50})["score"], 90.0)


class Cli(unittest.TestCase):
    def run_cli(self, args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = vs.main(args)
        return code, buf.getvalue()

    def test_markdown_report(self):
        code, out = self.run_cli([os.path.join(EXAMPLES, "wordle.json")])
        self.assertEqual(code, 0)
        self.assertIn("# Virality report: Wordle", out)

    def test_json_report(self):
        code, out = self.run_cli([os.path.join(EXAMPLES, "quibi.json"), "--json"])
        self.assertEqual(code, 0)
        self.assertIn("final_score", json.loads(out))

    def test_kfactor_command(self):
        code, out = self.run_cli(["kfactor", "--invites", "10", "--conversion", "0.2", "--cycle-days", "1", "--seed", "10", "--days", "1"])
        self.assertEqual(code, 0)
        self.assertIn("K = 2.000", out)
        self.assertIn("Projected users = 30", out)

    def test_trend_command(self):
        code, out = self.run_cli(["trend", "100", "90", "80", "72", "65"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["status"], "declining")

    def test_bad_brief_exits_2(self):
        self.assertEqual(subprocess.run([sys.executable, os.path.join(SCRIPTS, "virality_score.py"), "-"],
                                        input="{}", capture_output=True, text=True).returncode, 2)

    def test_runs_as_script(self):
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "virality_score.py"), os.path.join(EXAMPLES, "wordle.json")],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)

    def test_saved_example_reports_are_current(self):
        for slug in ("wordle", "quibi", "streak-mates-made-up"):
            code, out = self.run_cli([os.path.join(EXAMPLES, slug + ".json")])
            with open(os.path.join(EXAMPLES, slug + "-report.md"), encoding="utf-8") as fh:
                self.assertEqual(out, fh.read(), slug)


if __name__ == "__main__":
    unittest.main()
