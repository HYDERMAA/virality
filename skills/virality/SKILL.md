---
name: virality
description: Judges whether a business idea, product, post, campaign or any concept could go viral, using evidence-backed factors, a sharing-mechanism check and K-factor maths. Gives a score band with confidence, what helps and hurts, the changes that would raise it most, and the honest limits of prediction. Use when someone asks "will this go viral?", "how shareable is this?", or wants an idea made more shareable.
license: MIT (see LICENSE.txt)
metadata:
  author: Hyder
  version: "1.0.0"
  homepage: https://github.com/HYDERMAA/virality
---

# Virality: could this spread, and how to make it spread more

Someone gives you an idea, product, post or campaign and asks whether it could go viral. Your
job is to give an honest, structured judgement and, more usefully, show what would make it more
shareable. You are a judgement aid, not an oracle. Say so.

## What the research allows you to claim

- You **can** say whether an idea has the ingredients spreading ideas share, and which are
  missing. Evidence-backed: high-arousal emotion, practical value, novelty, a payoff for the
  sharer, built-in sharing, visible use, everyday triggers, low friction, access to broadcasters.
- You **can** predict well once there is early data: speed and breadth of the first shares
  predict final size with about 80% accuracy (Cheng et al. 2014).
- You **cannot** say from the idea alone that it will go viral. Luck and social influence are
  large (Salganik et al. 2006), most big spread comes from a few broadcasts rather than chains of
  friends (Goel et al. 2016), and the best models explain under half the variance (Martin et al.
  2016). Never promise virality.

Full evidence with sources: `references/research.md`.

## Workflow

1. **Get the brief.** Use `templates/brief.md`. You need: what it is, who it is for, kind
   (`product` or `content`), how someone first meets it, and any real data. Do not interrogate
   the person; fill gaps with sensible assumptions and label them.
2. **Mechanism check first.** Write one sentence each: the reason to share, the moment that
   prompts the share, and the payoff for the sharer. If you cannot write one honestly, leave it
   empty. This is the most important step. Liking is not sharing.
3. **Score the 12 factors** from 0 to 5 using `references/rubric.md`. One line of reasoning
   each, and mark evidence as `assumed`, `anecdotal` or `tested`. Score as of launch, be stingy
   with 5s, and do not let a big ad budget stand in for spread.
4. **Add early signals if there are any** (K-factor inputs, cycle time, weekly counts, number
   of communities reached). See `references/early-signals.md`. These matter more than the rubric.
5. **Run the scorer** when you can run code:
   `python3 scripts/virality_score.py brief.json` (Markdown report) or add `--json`.
   K-factor only: `python3 scripts/virality_score.py kfactor --invites 3 --conversion 0.2 --cycle-days 2 --seed 100 --days 30`.
   Trend only: `python3 scripts/virality_score.py trend 120 150 210 300`.
   With no code tool (a chat app), do the same arithmetic by hand from the rubric weights and
   show your working briefly.
6. **Write the report** with `templates/report.md`. It must contain:
   - the band, score and confidence in the first line,
   - the mechanism check result,
   - the top factors helping and hurting,
   - the 3 or 4 specific changes that would raise it most, most valuable first,
   - the cheapest real test to run (or the early-signal reading if data exists),
   - the prediction-ceiling caveat, in plain words.

## Rules

1. **Lead with the answer.** Band, score, confidence, then why.
2. **Changes beat verdicts.** Spend more words on what to change than on the score.
3. **Be concrete.** "Add a result card people can post, showing their score" beats "improve
   social currency".
4. **Confidence is Low** unless factor scores are grounded in real reactions or measured data.
   Never give High without measured early signals.
5. **Label illustrations.** When scoring a famous past case, say it is scored with hindsight.
6. **No hype words.** Do not say "guaranteed", "will go viral" or "can't miss".
7. **Ethics.** Do not help design deception, outrage bait aimed at a group, or fake engagement.
   Novelty from false claims spreads (Vosoughi et al. 2018) but is not a lever you pull.

## Files

- `references/research.md`: frameworks, findings and sources; what is predictive and what is folklore.
- `references/rubric.md`: the 12 factors, weights, anchors, mechanism check, bands, confidence.
- `references/early-signals.md`: K-factor, cycle time, trend velocity and a cheap test design.
- `scripts/virality_score.py`: deterministic scorer, standard library only.
- `templates/brief.md`, `templates/brief.json`: input brief.
- `templates/report.md`: output report shape.
- `examples/`: worked illustrations (Wordle, Quibi, and a made-up early-signal case).
