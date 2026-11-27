#!/usr/bin/env python3
"""Score known hits and flops and report how well the rubric separates them.

Honest limits: every case was scored by hand by someone who already knew the outcome, so this
checks that the rubric is coherent, not that it predicts. A blind test needs scores written
before the outcome is known.

Run: python3 calibration/run_calibration.py   (writes calibration/RESULTS.md)
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "virality", "scripts"))
import virality_score as vs  # noqa: E402


def load_cases():
    cases = []
    for path in sorted(glob.glob(os.path.join(ROOT, "calibration", "cases", "*.json"))):
        with open(path, encoding="utf-8") as fh:
            brief = json.load(fh)
        r = vs.score(brief)
        cases.append({"name": brief["name"], "outcome": brief["outcome"], "source": brief["source"],
                      "rubric": r["rubric_score"], "final": r["final_score"], "band": r["band"]})
    return cases


def auc(hits, flops):
    """Share of hit/flop pairs where the hit scores higher (ties count half)."""
    pairs = [(h, f) for h in hits for f in flops]
    if not pairs:
        return None
    return sum(1.0 if h > f else 0.5 if h == f else 0.0 for h, f in pairs) / len(pairs)


def summary(cases):
    out = {}
    for key in ("rubric", "final"):
        hits = [c[key] for c in cases if c["outcome"] == "hit"]
        flops = [c[key] for c in cases if c["outcome"] == "flop"]
        out[key] = {
            "hits": len(hits), "flops": len(flops),
            "hit_mean": round(sum(hits) / len(hits), 1), "flop_mean": round(sum(flops) / len(flops), 1),
            "lowest_hit": min(hits), "highest_flop": max(flops),
            "auc": round(auc(hits, flops), 3),
        }
    return out


def main():
    cases = load_cases()
    s = summary(cases)
    lines = ["# Calibration check", "",
             "**Read this first:** every case below was scored by hand, with hindsight, by someone who "
             "knew how it turned out. So this shows the rubric is internally coherent, not that it can "
             "predict. Treat the separation as an upper bound.", "",
             "| Case | Outcome | Rubric | Final (after mechanism cap) | Band | Source |",
             "|---|---|---|---|---|---|"]
    for c in sorted(cases, key=lambda c: -c["final"]):
        lines.append("| %s | %s | %.1f | %.1f | %s | %s |" % (c["name"], c["outcome"], c["rubric"], c["final"], c["band"], c["source"]))
    lines += ["", "| Score | Hits | Flops | Hit mean | Flop mean | Lowest hit | Highest flop | AUC |", "|---|---|---|---|---|---|---|---|"]
    for key, label in (("rubric", "Rubric only"), ("final", "With mechanism cap")):
        v = s[key]
        lines.append("| %s | %d | %d | %.1f | %.1f | %.1f | %.1f | %.3f |" % (
            label, v["hits"], v["flops"], v["hit_mean"], v["flop_mean"], v["lowest_hit"], v["highest_flop"], v["auc"]))
    lines += ["", "AUC is the share of hit and flop pairs where the hit scored higher (1.0 is perfect, 0.5 is chance).", ""]
    text = "\n".join(lines)
    with open(os.path.join(ROOT, "calibration", "RESULTS.md"), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
