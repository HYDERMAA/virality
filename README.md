<img src="assets/hero.svg" alt="Virality: could this idea go viral? An honest score, what helps, what hurts and what to change." width="100%">

<p align="center">
  <a href="#install"><b>Install</b></a> &nbsp;·&nbsp;
  <a href="#how-it-works">How it works</a> &nbsp;·&nbsp;
  <a href="#example">Example</a> &nbsp;·&nbsp;
  <a href="#what-the-research-says">Research</a> &nbsp;·&nbsp;
  <a href="#calibration-check">Calibration</a> &nbsp;·&nbsp;
  <a href="#faq">FAQ</a>
</p>

**Bottom line:** Virality is a free skill for AI agents that tells you whether a business idea,
product, post or campaign has what it takes to spread, and what to change so it spreads more. It
gives a score band with a confidence level, the factors helping and hurting most, the specific
changes that would raise it, and a plain caveat about the limits of prediction. It is a
structured judgement aid built on the research, **not an oracle**: nobody can reliably predict a
hit from the idea alone, and this skill says so.

## Install

| Where | How |
|---|---|
| Claude Code | `/plugin marketplace add HYDERMAA/virality` then `/plugin install virality@virality` |
| Codex, Cursor and other agents | `npx skills add HYDERMAA/virality` |
| Claude.ai | Download [`virality.zip`](https://github.com/HYDERMAA/virality/releases/latest) (do not unzip it), turn on **Settings > Capabilities > Code execution**, then upload the zip under **Plugins** (once called **Customize**) |
| Cursor rules only | Copy `.cursor/rules/virality.mdc` into your project |
| Any chat app | Paste [`AGENTS.md`](AGENTS.md) into the chat or custom instructions |

Then ask: *"Use Virality on this idea: ..."*

## How it works

1. **Mechanism check.** Every self-spreading idea has three things: a reason to share, a moment
   that prompts the share, and a payoff for the person sharing. Miss one and the score is capped
   at 54; miss two and it is capped at 34. Liking something is not the same as sharing it.
2. **Twelve factors, scored 0 to 5,** weighted by how strong the research behind them is, with
   separate weights for products and for content:

   | Factor | Research strength |
   |---|---|
   | Built-in sharing (invites, collaboration, network effects) | strong |
   | High-arousal emotion (awe, amusement, anger, anxiety) | strong |
   | Broadcast and cross-community reach | strong |
   | Payoff for the sharer (social currency, identity) | moderate |
   | Practical value | moderate |
   | Everyday triggers | moderate |
   | Public and visible use | moderate |
   | Novelty and surprise | moderate |
   | Low friction to try | moderate |
   | Simple to explain | weak |
   | Story or demo carrier | weak |
   | Timing and momentum | weak |

3. **Early signals, when you have them.** Real numbers beat any checklist. Give it invites per
   user, invite conversion, cycle time, weekly counts or the number of communities reached, and
   it computes the K-factor, amplification, a growth projection and trend status, then blends
   that 50/50 with the rubric.
4. **The report:** band (Strong candidate, Plausible, Possible with heavy push, Unlikely to
   spread on its own), score, confidence (High only with measured data), top factors helping and
   hurting, the 3 or 4 changes worth most, the cheapest real test to run, and the caveat.

The scorer is a small deterministic Python script with no dependencies:

```
python3 skills/virality/scripts/virality_score.py skills/virality/examples/wordle.json
python3 skills/virality/scripts/virality_score.py kfactor --invites 3 --conversion 0.2 --cycle-days 2 --seed 100 --days 30
python3 skills/virality/scripts/virality_score.py trend 120 150 210 300 420
```

## Example

Illustrations scored with hindsight, as of launch. Not blind predictions.

| Case | Score | Band | Why, in one line |
|---|---|---|---|
| [Wordle, late 2021](skills/virality/examples/wordle-report.md) | 77 | Strong candidate | Spoiler-free grid gave sharers a payoff, once a day, with zero friction |
| [Quibi, April 2020](skills/virality/examples/quibi-report.md) | 34 | Unlikely to spread on its own | No reason or moment to share (screenshots were even blocked); ad spend was not spread |
| [Streak Mates (made up)](skills/virality/examples/streak-mates-made-up-report.md) | 61 | Plausible, confidence Medium | Shows how measured K = 0.75 and a growing trend change the reading |

A report opens like this:

> **Bottom line:** Plausible, score 61/100, confidence Medium. Could spread with a good launch
> and a few fixes. Not self-propelling yet.
>
> **Changes that would raise it most:** 1. Broadcast and cross-community reach: line up 3 to 5
> broadcasters before launch. 2. Novelty: sharpen the one thing that is genuinely new ...

## What the research says

Full notes with sources: [`references/research.md`](skills/virality/references/research.md).

- **What predicts sharing of content:** high-arousal emotion, practical value and novelty
  ([Berger and Milkman 2012](https://doi.org/10.1509/jmr.10.0353),
  [Vosoughi et al. 2018](https://doi.org/10.1126/science.aap9559)), plus Berger's STEPPS
  ([Contagious](https://jonahberger.com/books/contagious/)) and the Heaths' SUCCESs
  ([Made to Stick](https://heathbrothers.com/books/made-to-stick/)) as checklists.
- **What makes growth compound:** a K-factor above 1 and, often more important, a short cycle
  time ([Skok](https://www.forentrepreneurs.com/lessons-learnt-viral-marketing/)). Network effects
  give people a selfish reason to invite, though Metcalfe-style maths overstates the value
  ([Briscoe, Odlyzko and Tilly](https://spectrum.ieee.org/metcalfes-law-is-wrong)).
- **How big spread actually happens:** mostly through a few large broadcasts, not long chains of
  friends ([Goel et al. 2016](https://doi.org/10.1287/mnsc.2015.2158),
  [Goel, Watts and Goldstein 2012](https://doi.org/10.1145/2229012.2229058)).
- **What works for prediction:** early behaviour. After the first 5 reshares, cascade growth was
  predicted with about 80% accuracy, while content features were weak
  ([Cheng et al. 2014](https://arxiv.org/abs/1403.4608)). Early spread across many communities
  predicts virality ([Weng et al. 2013](https://www.nature.com/articles/srep02522)).
- **The ceiling:** social influence makes success unequal and unpredictable
  ([Salganik et al. 2006](https://doi.org/10.1126/science.1121066)), and the best models explain
  under half the variance in cascade size
  ([Martin et al. 2016](https://arxiv.org/abs/1602.01013)).

## Calibration check

Seven well-known hits (Wordle, Hotmail, Dropbox referrals, the Ice Bucket Challenge, Pokemon Go,
ChatGPT, Spotify Wrapped) and six flops (Google+, Quibi, Juicero, Fire Phone, Google Glass
Explorer, Color) were scored with the rubric.

| | Hit mean | Flop mean | Lowest hit | Highest flop | AUC |
|---|---|---|---|---|---|
| Rubric only | 80.6 | 43.7 | 76.9 | 53.1 | 1.000 |

**Do not read too much into this.** The cases were scored by hand by someone who already knew
the outcomes, so perfect separation shows the rubric is coherent, not that it predicts. A real
test needs scores written before the outcome is known. Details: [`calibration/RESULTS.md`](calibration/RESULTS.md).

## Tests

```
python3 -m unittest discover -s tests
```

## FAQ

**Can it tell me my idea will go viral?** No. Nothing can, from the idea alone. It can tell you
whether the ingredients are there and what is missing, and it gets more confident once you feed
it real early numbers.

**Why is my confidence Low?** Because your factor scores are assumptions. Run a small test, mark
factors as `anecdotal` or `tested`, and add early signals.

**Why cap the score when the mechanism check fails?** Because a pleasant idea that nobody has a
reason to pass on scores well on a plain checklist and still does not spread.

**Will it help me make outrage bait?** No. Outrage does spread, but mostly within its own tribe,
and the skill will not help design deception or fake engagement.

## Support this skill

Virality is free and stays free under the MIT licence. If it saves you time and you want to back its development (or grab a packaged zip ready for Claude.ai), you can pick up the [Virality Supporter Pack (£15)](https://payhip.com/b/4AZtM).

## Licence

MIT. Made by [Hyder](https://github.com/HYDERMAA). Also by Hyder:
[Closer](https://github.com/HYDERMAA/closer).
