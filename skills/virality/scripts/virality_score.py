#!/usr/bin/env python3
"""Virality scorer: a deterministic, evidence-weighted rubric for "could this spread?".

It is a structured judgement aid, not an oracle. Research on online diffusion shows that
predicting spread from the idea alone (ex ante) is weak, while early measured signals
(sharing rate, K-factor, breadth across communities) predict much better. So this script:

1. scores 12 factors (0 to 5 each) with weights set by how strong the research behind them is,
2. runs a mechanism check (a reason to share, a moment to share, a payoff for the sharer),
3. folds in early-signal maths when you have real numbers (K-factor, cycle time, growth curve),
4. reports a score band with a confidence level, the factors helping and hurting most, the
   changes that would raise the score most, and the prediction ceiling caveat.

Usage:
  python3 virality_score.py brief.json            # Markdown report to stdout
  python3 virality_score.py brief.json --json     # machine-readable result
  python3 virality_score.py kfactor --invites 3 --conversion 0.2 --cycle-days 2 --seed 100 --days 30
  python3 virality_score.py trend 120 150 210 300 420

Standard library only. Python 3.8+.
"""
import argparse
import json
import math
import statistics
import sys

VERSION = "1.0.0"

# key: (label, product weight, content weight, evidence strength, what a 5 looks like)
FACTORS = {
    "built_in_sharing": (
        "Built-in sharing", 3, 1, "strong",
        "Using it naturally pulls in or shows other people (invites, collaboration, network effect, output carries the brand)."),
    "sharer_payoff": (
        "Payoff for the sharer", 3, 3, "moderate",
        "Sharing makes the sharer look smart, generous, funny, early or in the know, or signals who they are."),
    "practical_value": (
        "Practical value", 2, 2, "moderate",
        "Clearly useful to pass on: saves money or time, solves a real problem for the receiver."),
    "emotion_arousal": (
        "High-arousal emotion", 1, 3, "strong",
        "Sparks awe, amusement, excitement, anger or anxiety (activating), not sadness or mild contentment."),
    "triggers": (
        "Everyday triggers", 2, 2, "moderate",
        "Something people see or do often reminds them of it, so it comes up again and again."),
    "public_observability": (
        "Public and visible", 2, 2, "moderate",
        "Others can see people using it (visible output, badges, screenshots, physical presence)."),
    "novelty": (
        "Novelty and surprise", 2, 2, "moderate",
        "Genuinely new or counter-intuitive; breaks a pattern people expect."),
    "simplicity": (
        "Simple to explain", 2, 2, "weak",
        "Understood in one sentence or one image; concrete, not abstract."),
    "story_demo": (
        "Story or demo carrier", 2, 2, "weak",
        "Comes with a story, before-and-after or 10-second demo people can retell."),
    "low_friction": (
        "Low friction to try", 3, 1, "moderate",
        "Free or near free, no setup, value in seconds or minutes, short share-to-use cycle."),
    "timing_momentum": (
        "Timing and momentum", 2, 2, "weak",
        "Rides a rising wave (search, cultural moment, new platform) rather than a peaked or dead one."),
    "broadcast_access": (
        "Broadcast and cross-community reach", 2, 3, "strong",
        "Credible path to big broadcasters (media, large accounts, featured slots) and appeal across several communities."),
}

EVIDENCE_NOTES = {
    "strong": "backed by large field studies or hard growth maths",
    "moderate": "backed by experiments or field studies, smaller effects",
    "weak": "plausible and widely taught, thinner direct evidence",
}

LEVERS = {
    "built_in_sharing": [
        "Make the core use multiplayer: inviting someone should be part of getting value, not an afterthought.",
        "Put a light brand mark or link on every output people send or post (the Hotmail footer move).",
        "Add a two-sided reward (Dropbox-style: both people get something real).",
    ],
    "sharer_payoff": [
        "Give sharers something that makes them look good: a score, rank, insider access or a result about themselves.",
        "Add scarcity or exclusivity people can show off (early access, limited drops, invites).",
        "Frame the share as helping a friend, so passing it on feels generous, not salesy.",
    ],
    "practical_value": [
        "Lead with a concrete saving (time, money, effort) people can quote in one number.",
        "Package the useful bit as a checklist, template or tool someone forwards to a colleague.",
    ],
    "emotion_arousal": [
        "Build in a moment of awe, laughter or surprise; avoid making the main feeling sad or merely pleasant.",
        "Show a striking before-and-after rather than describing the benefit.",
    ],
    "triggers": [
        "Tie it to a daily or weekly routine, place or object so people are reminded without ads.",
        "Create a recurring moment (daily puzzle, weekly recap, annual wrap-up).",
    ],
    "public_observability": [
        "Make usage visible: shareable result cards, profile badges, screenshots that carry the name.",
        "Design an output people want to post as-is (Spotify Wrapped style).",
    ],
    "novelty": [
        "Sharpen the one thing that is genuinely new and lead with it; cut the parts that look like everything else.",
    ],
    "simplicity": [
        "Write the one-sentence version a 12-year-old could repeat, and use it everywhere.",
        "Replace abstract claims with one concrete example or image.",
    ],
    "story_demo": [
        "Make a 10-second demo or before-and-after that works with the sound off.",
        "Collect one real user story with a vivid detail and lead with it.",
    ],
    "low_friction": [
        "Remove sign-up before first value; let people try it in one click.",
        "Cut the time from seeing a share to getting value (shorter cycle time compounds growth).",
    ],
    "timing_momentum": [
        "Check Google Trends and similar tools; anchor the launch to a rising topic or an upcoming moment.",
        "Launch on a new or fast-growing platform where attention is cheap.",
    ],
    "broadcast_access": [
        "Line up 3 to 5 broadcasters (journalists, large creators, newsletters) before launch.",
        "Make a version that lands in several distinct communities, not only one niche.",
    ],
}

MECHANISM = {
    "reason_to_share": ("A built-in reason to share", ("built_in_sharing", "practical_value", "emotion_arousal")),
    "share_moment": ("A moment or trigger that prompts the share", ("triggers", "public_observability", "built_in_sharing")),
    "sharer_payoff": ("A payoff for the person sharing", ("sharer_payoff",)),
}

BANDS = [
    (75, "Strong candidate", "Has most of the ingredients that spreading ideas share. Still needs luck and a broadcast push."),
    (55, "Plausible", "Could spread with a good launch and a few fixes. Not self-propelling yet."),
    (35, "Possible with heavy push", "Will mostly spread through paid or owned channels unless the weak factors are fixed."),
    (0, "Unlikely to spread on its own", "Missing core sharing mechanics. Treat growth as a distribution problem, not a viral one."),
]

CEILING = (
    "Prediction ceiling: research on millions of real cascades finds that the idea's content alone "
    "predicts spread weakly, luck and social influence matter a lot, and even the best models with rich "
    "data explain under half the variance in how far things spread (Martin et al. 2016). Early measured "
    "signals predict far better (Cheng et al. 2014: about 80% accuracy after the first 5 reshares). "
    "Treat this score as a structured judgement aid for improving the idea, not a forecast."
)

EVIDENCE_LEVELS = ("assumed", "anecdotal", "tested")


class BriefError(ValueError):
    pass


# ---------------------------------------------------------------- early-signal maths

def k_factor(invites_per_user, invite_conversion):
    """Viral coefficient K = invites sent per user x share of invites that convert."""
    if invites_per_user < 0 or not 0 <= invite_conversion <= 1:
        raise BriefError("invites_per_user must be >= 0 and invite_conversion between 0 and 1")
    return invites_per_user * invite_conversion


def project_users(seed_users, k, cycle_time_days, horizon_days):
    """Total users after horizon_days from seed_users, one viral generation per cycle.

    Each cycle, the newest cohort brings in k times its size. Total = seed x (1 + k + k^2 + ... + k^n)
    where n is the number of whole cycles that fit in the horizon.
    """
    if cycle_time_days <= 0:
        raise BriefError("cycle_time_days must be > 0")
    n = int(horizon_days // cycle_time_days)
    if abs(k - 1.0) < 1e-12:
        total = seed_users * (n + 1)
    else:
        total = seed_users * (k ** (n + 1) - 1) / (k - 1)
    return {"generations": n, "total_users": total}


def amplification(k):
    """Long-run multiplier on every user you acquire when K < 1: 1 / (1 - K)."""
    return math.inf if k >= 1 else 1.0 / (1.0 - k)


def trend_status(counts):
    """Classify a series of equally spaced counts (for example weekly searches or sign-ups)."""
    vals = [float(c) for c in counts]
    if len(vals) < 3:
        raise BriefError("need at least 3 points for a trend")
    growths = []
    for a, b in zip(vals, vals[1:]):
        growths.append((b - a) / a if a > 0 else (1.0 if b > 0 else 0.0))
    recent = growths[-4:]
    recent_growth = statistics.median(recent)
    half = len(growths) // 2
    early = sum(growths[:half]) / max(half, 1)
    late = sum(growths[half:]) / max(len(growths) - half, 1)
    peak = max(vals)
    if vals[-1] <= 0.7 * peak and 0 < vals.index(peak) < len(vals) - 1:
        status = "peaked"
    elif recent_growth >= 0.20 and late >= early * 0.8:
        status = "exploding"
    elif recent_growth >= 0.05:
        status = "growing"
    elif recent_growth <= -0.05:
        status = "declining"
    else:
        status = "flat"
    return {
        "status": status,
        "recent_growth_per_period": round(recent_growth, 3),
        "accelerating": late > early,
        "periods": len(vals),
    }


TREND_SCORE = {"exploding": 85, "growing": 65, "flat": 35, "peaked": 30, "declining": 15}


def signal_score(signals):
    """0 to 100 from measured early signals, or None when there are none."""
    parts = []
    notes = []
    out = {}
    if signals.get("invites_per_user") is not None and signals.get("invite_conversion") is not None:
        k = k_factor(float(signals["invites_per_user"]), float(signals["invite_conversion"]))
        out["k_factor"] = round(k, 3)
        out["amplification"] = None if math.isinf(amplification(k)) else round(amplification(k), 2)
        if k >= 1:
            parts.append(90.0)
            notes.append("K = %.2f: each user brings in at least one more, so growth can sustain itself while it lasts." % k)
        elif k >= 0.5:
            parts.append(60 + (k - 0.5) * 60)
            notes.append("K = %.2f: sharing amplifies every acquired user %.1fx but will not grow on its own." % (k, amplification(k)))
        else:
            parts.append(k * 120)
            notes.append("K = %.2f: sharing adds little; growth will depend on other channels." % k)
        if signals.get("cycle_time_days") and signals.get("seed_users") and signals.get("horizon_days"):
            proj = project_users(float(signals["seed_users"]), k, float(signals["cycle_time_days"]), float(signals["horizon_days"]))
            out["projection"] = {"generations": proj["generations"], "total_users": round(proj["total_users"])}
            notes.append("Projection: %s seed users become about %s in %s days at a %s-day cycle (before churn and saturation)." % (
                _fmt(signals["seed_users"]), _fmt(round(proj["total_users"])), _fmt(signals["horizon_days"]), _fmt(signals["cycle_time_days"])))
    if signals.get("weekly_counts"):
        t = trend_status(signals["weekly_counts"])
        out["trend"] = t
        parts.append(TREND_SCORE[t["status"]])
        notes.append("Trend: %s (median recent growth %+.0f%% per period%s)." % (
            t["status"], t["recent_growth_per_period"] * 100, ", accelerating" if t["accelerating"] else ""))
    if signals.get("communities_reached") is not None:
        c = int(signals["communities_reached"])
        out["communities_reached"] = c
        parts.append(min(90.0, 20 + c * 14))
        notes.append("Early spread reached %d distinct communities; breadth across communities is one of the better early predictors (Weng et al. 2013)." % c)
    if not parts:
        return None
    out["score"] = round(sum(parts) / len(parts), 1)
    out["notes"] = notes
    return out


def _fmt(x):
    x = float(x)
    return "{:,}".format(int(x)) if x == int(x) else "{:,.1f}".format(x)


# ---------------------------------------------------------------- rubric

def _validate(brief):
    if not isinstance(brief, dict):
        raise BriefError("brief must be a JSON object")
    kind = brief.get("kind", "product")
    if kind not in ("product", "content"):
        raise BriefError("kind must be 'product' or 'content'")
    scores = brief.get("scores")
    if not isinstance(scores, dict):
        raise BriefError("brief needs a 'scores' object")
    missing = [k for k in FACTORS if k not in scores]
    if missing:
        raise BriefError("missing scores: " + ", ".join(missing))
    unknown = [k for k in scores if k not in FACTORS]
    if unknown:
        raise BriefError("unknown factors: " + ", ".join(unknown))
    clean = {}
    for k, v in scores.items():
        if isinstance(v, dict):
            s, ev, why = v.get("score"), v.get("evidence", "assumed"), v.get("why", "")
        else:
            s, ev, why = v, "assumed", ""
        if isinstance(s, bool) or not isinstance(s, (int, float)) or not 0 <= s <= 5:
            raise BriefError("score for %s must be a number from 0 to 5" % k)
        if ev not in EVIDENCE_LEVELS:
            raise BriefError("evidence for %s must be one of %s" % (k, ", ".join(EVIDENCE_LEVELS)))
        clean[k] = {"score": float(s), "evidence": ev, "why": why}
    return kind, clean


def mechanism_check(brief, scores):
    mech = brief.get("mechanism") or {}
    results = {}
    for key, (label, factors) in MECHANISM.items():
        text = (mech.get(key) or "").strip()
        best = max(scores[f]["score"] for f in factors)
        passed = bool(text) and best >= 3
        if not text:
            reason = "not stated"
        elif best < 3:
            reason = "stated, but the related factor scores are below 3"
        else:
            reason = "present"
        results[key] = {"label": label, "passed": passed, "detail": text, "reason": reason}
    return results


def confidence(scores, signals_result, kind):
    weights = {"assumed": 0.0, "anecdotal": 0.5, "tested": 1.0}
    grounded = sum(weights[v["evidence"]] for v in scores.values()) / len(scores)
    if signals_result is not None:
        if grounded >= 0.5:
            level, why = "High", "measured early signals are in and most factor scores are grounded in real data"
        else:
            level, why = "Medium", "measured early signals are in, but most factor scores are still assumptions"
    elif grounded >= 0.5:
        level = "Medium"
        why = "factor scores are partly grounded in tests or real reactions, but no measured spread yet"
    else:
        level = "Low"
        why = "factor scores are mostly assumptions and there is no measured spread yet"
    return {"level": level, "grounding": round(grounded, 2), "why": why}


def score(brief):
    """Score a brief dict and return a result dict."""
    kind, scores = _validate(brief)
    widx = 1 if kind == "product" else 2
    total_w = sum(spec[widx] for spec in FACTORS.values())
    raw = sum(FACTORS[k][widx] * scores[k]["score"] for k in FACTORS)
    rubric = round(100.0 * raw / (5 * total_w), 1)

    mech = mechanism_check(brief, scores)
    fails = [m for m in mech.values() if not m["passed"]]
    cap = None
    if len(fails) >= 2:
        cap = 34.0
    elif len(fails) == 1:
        cap = 54.0
    capped = min(rubric, cap) if cap is not None else rubric

    sig = signal_score(brief.get("early_signals") or {})
    final = capped if sig is None else round(0.5 * capped + 0.5 * sig["score"], 1)

    band = next(b for b in BANDS if final >= b[0])

    contrib = []
    for k, (label, pw, cw, strength, _five) in FACTORS.items():
        w = pw if kind == "product" else cw
        contrib.append({
            "factor": k, "label": label, "score": scores[k]["score"], "weight": w,
            "evidence_strength": strength, "evidence": scores[k]["evidence"], "why": scores[k]["why"],
            "effect": round(100.0 * w * (scores[k]["score"] - 2.5) / (5 * total_w), 1),
            "headroom": round(100.0 * w * (5 - scores[k]["score"]) / (5 * total_w), 1),
        })
    helping = sorted([c for c in contrib if c["effect"] > 0], key=lambda c: (-c["effect"], c["factor"]))[:3]
    hurting = sorted([c for c in contrib if c["effect"] < 0], key=lambda c: (c["effect"], c["factor"]))[:3]

    changes = []
    mech_factor = {"reason_to_share": "built_in_sharing", "share_moment": "triggers", "sharer_payoff": "sharer_payoff"}
    for key, m in mech.items():
        if not m["passed"]:
            f = mech_factor[key]
            changes.append({"factor": f, "label": FACTORS[f][0], "gain": None,
                            "why": "Fixes a failed mechanism check (%s), which caps the score." % m["label"].lower(),
                            "do": LEVERS[f][0]})
    seen = {c["factor"] for c in changes}
    for c in sorted(contrib, key=lambda c: (-c["headroom"], c["factor"])):
        if len(changes) >= 4:
            break
        if c["factor"] in seen or c["headroom"] <= 0:
            continue
        changes.append({"factor": c["factor"], "label": c["label"], "gain": c["headroom"],
                        "why": "Up to +%.1f points if raised to 5 (%s evidence)." % (c["headroom"], c["evidence_strength"]),
                        "do": LEVERS[c["factor"]][0]})
        seen.add(c["factor"])

    return {
        "version": VERSION,
        "name": brief.get("name", "Untitled idea"),
        "kind": kind,
        "rubric_score": rubric,
        "mechanism_cap": cap,
        "early_signals": sig,
        "final_score": final,
        "band": band[1],
        "band_meaning": band[2],
        "confidence": confidence(scores, sig, kind),
        "mechanism": mech,
        "helping": helping,
        "hurting": hurting,
        "changes": changes,
        "factors": contrib,
        "caveat": CEILING,
    }


# ---------------------------------------------------------------- report

def render_markdown(r):
    L = []
    L.append("# Virality report: %s" % r["name"])
    L.append("")
    conf = r["confidence"]
    L.append("**Bottom line:** %s, score %.0f/100, confidence %s. %s" % (r["band"], r["final_score"], conf["level"], r["band_meaning"]))
    L.append("")
    L.append("Confidence is %s because %s." % (conf["level"].lower(), conf["why"]))
    if r["mechanism_cap"] is not None:
        L.append("")
        L.append("Score capped at %.0f because the mechanism check failed (rubric alone: %.0f)." % (r["mechanism_cap"], r["rubric_score"]))
    L.append("")
    L.append("## Mechanism check")
    L.append("")
    for m in r["mechanism"].values():
        mark = "Pass" if m["passed"] else "Fail"
        detail = (": " + m["detail"]) if m["detail"] else ""
        L.append("- **%s** %s (%s)%s" % (mark, m["label"], m["reason"], detail))
    L.append("")
    L.append("## Helping most")
    L.append("")
    if r["helping"]:
        for c in r["helping"]:
            L.append("- %s, %g/5 (%+.1f)%s" % (c["label"], c["score"], c["effect"], (": " + c["why"]) if c["why"] else ""))
    else:
        L.append("- Nothing scores above the midpoint yet.")
    L.append("")
    L.append("## Hurting most")
    L.append("")
    if r["hurting"]:
        for c in r["hurting"]:
            L.append("- %s, %g/5 (%+.1f)%s" % (c["label"], c["score"], c["effect"], (": " + c["why"]) if c["why"] else ""))
    else:
        L.append("- Nothing scores below the midpoint.")
    L.append("")
    L.append("## Changes that would raise it most")
    L.append("")
    for i, c in enumerate(r["changes"], 1):
        L.append("%d. **%s.** %s %s" % (i, c["label"], c["do"], c["why"]))
    L.append("")
    if r["early_signals"]:
        L.append("## Early signals (measured)")
        L.append("")
        for n in r["early_signals"]["notes"]:
            L.append("- " + n)
        L.append("- Signal score %.0f/100, blended 50/50 with the rubric." % r["early_signals"]["score"])
        L.append("")
    else:
        L.append("## Cheapest way to find out for real")
        L.append("")
        L.append("Early behaviour predicts spread far better than any rubric. Run a 48 to 72 hour seed test with 50 to 200 real people and measure: share rate per user, invite conversion (gives K), time from share to new use (cycle time), and how many separate communities it reaches. Then re-run this scorer with `early_signals` filled in.")
        L.append("")
    L.append("## Factor scores")
    L.append("")
    L.append("| Factor | Score | Weight | Research strength | Your evidence |")
    L.append("|---|---|---|---|---|")
    for c in r["factors"]:
        L.append("| %s | %g/5 | %d | %s | %s |" % (c["label"], c["score"], c["weight"], c["evidence_strength"], c["evidence"]))
    L.append("")
    L.append("## Caveat")
    L.append("")
    L.append(r["caveat"])
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------- CLI

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "kfactor":
        p = argparse.ArgumentParser(prog="virality_score.py kfactor")
        p.add_argument("--invites", type=float, required=True, help="invites or shares sent per user")
        p.add_argument("--conversion", type=float, required=True, help="share of invites that become users (0 to 1)")
        p.add_argument("--cycle-days", type=float, default=None)
        p.add_argument("--seed", type=float, default=None)
        p.add_argument("--days", type=float, default=None)
        a = p.parse_args(argv[1:])
        try:
            k = k_factor(a.invites, a.conversion)
        except BriefError as e:
            print("error: %s" % e, file=sys.stderr)
            return 2
        amp = amplification(k)
        print("K = %.3f" % k)
        print("Amplification = %s" % ("unbounded (K >= 1)" if math.isinf(amp) else "%.2fx" % amp))
        if a.cycle_days and a.seed and a.days:
            proj = project_users(a.seed, k, a.cycle_days, a.days)
            print("Generations = %d" % proj["generations"])
            print("Projected users = %s (before churn and saturation)" % _fmt(round(proj["total_users"])))
        return 0
    if argv and argv[0] == "trend":
        try:
            print(json.dumps(trend_status([float(x) for x in argv[1:]]), indent=2))
        except (BriefError, ValueError) as e:
            print("error: %s" % e, file=sys.stderr)
            return 2
        return 0
    p = argparse.ArgumentParser(description="Score a Virality brief (JSON).")
    p.add_argument("brief", help="path to a brief JSON file, or - for stdin")
    p.add_argument("--json", action="store_true", help="print the full result as JSON")
    p.add_argument("--version", action="version", version=VERSION)
    a = p.parse_args(argv)
    try:
        if a.brief == "-":
            text = sys.stdin.read()
        else:
            with open(a.brief, encoding="utf-8") as fh:
                text = fh.read()
        result = score(json.loads(text))
    except (OSError, json.JSONDecodeError, BriefError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(result, indent=2, default=lambda o: None))
    else:
        print(render_markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
