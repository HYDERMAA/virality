# Early signals: where real prediction comes from

The research is clear that early behaviour beats any checklist (Cheng et al. 2014; Weng et al.
2013). Once an idea is in front of real people, measure these and pass them to the scorer under
`early_signals`.

| Field | What to measure | Why |
|---|---|---|
| `invites_per_user` | Average invites, shares or referrals sent per new user | First half of K |
| `invite_conversion` | Share of those that become users or sharers (0 to 1) | Second half of K |
| `cycle_time_days` | Median days from a user joining to their invitees joining | Growth compounds per cycle |
| `seed_users` | Users you start with | For the projection |
| `horizon_days` | How far ahead to project | For the projection |
| `weekly_counts` | Equally spaced counts: sign-ups, searches (Google Trends), mentions | Trend velocity |
| `communities_reached` | Distinct communities (subreddits, group chats, niches) the early shares reached | Breadth predicts reach |

## Maths

- **K-factor:** K = invites_per_user x invite_conversion.
- **Amplification when K < 1:** each acquired user brings 1 / (1 - K) users in total. K = 0.5
  doubles every acquisition channel.
- **Projection (Skok model, only the newest cohort invites):** after n = floor(horizon /
  cycle time) cycles, total = seed x (1 + K + K^2 + ... + K^n). This ignores churn,
  saturation and channel decay, so treat it as an upper bound.
- **Trend status** from a series: median growth over the last four periods. Exploding at 20% or
  more per period and not slowing, growing at 5% or more, flat in between, declining at -5% or
  worse, peaked when the latest value is 70% or less of a peak that came after the first point.

## Signal score

K of 1 or more scores 90; K from 0.5 to 1 scores 60 to 90; below 0.5 scores K x 120. Trend:
exploding 85, growing 65, flat 35, peaked 30, declining 15. Communities: 20 + 14 per community,
up to 90. The available parts are averaged, then blended 50/50 with the rubric score.

## A cheap test

Put the idea (landing page, demo video, prototype, post) in front of 50 to 200 real people from
two or three different communities for 48 to 72 hours. Count shares per person, how many of those
shares convert, how fast, and how many communities it reached. That beats any amount of debate.
