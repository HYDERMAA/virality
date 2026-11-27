# What the research says about predicting virality

Short version: you can name the ingredients that spreading ideas tend to share, and you can
predict spread well once you have early behaviour data. You cannot reliably predict a hit from the
idea alone. Luck, timing and who happens to broadcast it matter a lot. This file is the evidence
behind the Virality rubric, sorted into what holds up and what is folklore.

## 1. Content and psychology frameworks

**Berger, STEPPS (Contagious, 2013).** Six drivers of word of mouth: Social currency (sharing
makes you look good), Triggers (everyday cues bring it to mind), Emotion (high arousal), Public
(visible use), Practical value, Stories (a carrier narrative). Built from Berger's own studies.
Useful as a checklist; the individual effects come from separate papers, not one validated
model. https://jonahberger.com/books/contagious/

**Berger and Milkman, "What Makes Online Content Viral?" (Journal of Marketing Research, 2012).**
About 7,000 New York Times articles over three months. Positive content was more likely to
reach the most-emailed list than negative content, but the bigger driver was physiological
arousal: awe, anger and anxiety increased sharing, sadness reduced it. Practical value and
interest also helped. This is one of the strongest field results on content.
https://doi.org/10.1509/jmr.10.0353

**Berger and Schwartz, "What Drives Immediate and Ongoing Word of Mouth?" (JMR, 2011).**
Interesting products get talked about right away, but products cued by frequent triggers in the
environment get more ongoing talk. Evidence for the Triggers factor.
https://doi.org/10.1509/jmkr.48.5.869

**Brady et al., "Emotion shapes the diffusion of moralized content in social networks" (PNAS,
2017).** Each moral-emotional word in a political tweet raised its retweet rate by roughly 20%,
mostly within like-minded groups. Outrage spreads, but tends to stay inside its own community.
https://doi.org/10.1073/pnas.1618923114

**Vosoughi, Roy and Aral, "The spread of true and false news online" (Science, 2018).** False
stories spread further and faster than true ones on Twitter, and were about 70% more likely to be
retweeted. The authors tie this to novelty and to surprise and disgust in replies. Evidence that
novelty drives sharing (and a warning that it does not need to be true).
https://doi.org/10.1126/science.aap9559

**Heath and Heath, SUCCESs (Made to Stick, 2007).** Ideas that stick are Simple, Unexpected,
Concrete, Credible, Emotional and told as Stories. This is about memorability more than sharing,
and rests mostly on case studies and classroom exercises. Treat it as craft advice.
https://heathbrothers.com/books/made-to-stick/

**Rogers, Diffusion of Innovations (1962, 5th edition 2003).** Adoption is faster when an
innovation has relative advantage, compatibility, low complexity, trialability and
observability. Decades of field studies; observability and trialability map directly onto the
Public and Low friction factors.

## 2. Growth maths: viral coefficient and cycle time

**K-factor.** K = invites sent per user x share of invites that convert. K above 1 means each
cohort recruits a bigger one, so growth sustains itself until it saturates. K below 1 still
helps: every user you acquire brings 1 / (1 - K) users in total.

**Cycle time.** How long one loop takes, from a user joining to the people they invited joining.
Skok's analysis of Tabblo against YouTube shows that a shorter cycle often matters more than a
higher K, because growth compounds per cycle. In his model only the newest cohort sends invites,
which is the model the scorer uses.
https://www.forentrepreneurs.com/lessons-learnt-viral-marketing/

**Bass diffusion model (Management Science, 1969).** Adoption = innovation (outside influence,
p) + imitation (word of mouth, q). Still the standard way to forecast adoption, but it needs
early sales data to fit p and q. https://doi.org/10.1287/mnsc.15.5.215

**Practitioner caveat.** Andrew Chen's "law of shitty clickthroughs": any share or invite channel
decays as people get used to it, so a measured K falls over time.
https://andrewchen.com/the-law-of-shitty-clickthroughs/

## 3. Network effects

**Direct** network effects: the product is worth more as more people use it (messaging, social).
**Indirect** (two-sided): more users on one side attract the other (marketplaces, app stores).
NFX's manual lists many sub-types and argues network effects drove most value in tech since the
mid-1990s. https://www.nfx.com/post/network-effects-manual

**Metcalfe's law** (value grows with n squared) and **Reed's law** (value grows with 2 to the n
for group-forming networks) overstate it. Briscoe, Odlyzko and Tilly argue n log n fits better,
because not every connection is equally valuable.
https://spectrum.ieee.org/metcalfes-law-is-wrong and https://en.wikipedia.org/wiki/Reed%27s_law

What this means for virality: a network effect gives people a selfish reason to bring others in,
which is the most reliable built-in reason to share. It also means the product is weak until a
group is on it (the "empty room" problem that sank apps like Color in 2011).

## 4. How things actually spread: broadcast, not chains

**Goel, Watts and Goldstein, "The structure of online diffusion networks" (EC 2012).** Across
seven online domains, the vast majority of cascades end after one step, and large cascades are
extremely rare. https://doi.org/10.1145/2229012.2229058

**Goel, Anderson, Hofman and Watts, "The Structural Virality of Online Diffusion" (Management
Science, 2016).** About a billion Twitter diffusion events. Popularity and person-to-person
"viral" structure are only weakly related: most big events are driven by one or a few large
broadcasts, not long chains of friends sharing. So access to broadcasters is a big factor.
https://doi.org/10.1287/mnsc.2015.2158

**Bakshy, Hofman, Mason and Watts, "Everyone's an influencer" (WSDM 2011).** Large cascades
tend to start from users with big followings and past success, but individual cascades are hard
to predict, and targeting many ordinary users is often more cost-effective than a few stars.
https://doi.org/10.1145/1935826.1935845

**Centola, "The Spread of Behavior in an Online Social Network Experiment" (Science, 2010).**
Behaviours that cost something spread better in clustered networks where people hear about them
from several contacts (complex contagion). Information spreads like a simple contagion; costly
adoption needs reinforcement. https://doi.org/10.1126/science.1185231

## 5. Can it be predicted?

**Salganik, Dodds and Watts, MusicLab (Science, 2006).** 14,341 people downloaded songs in
separate "worlds". Showing download counts made success more unequal and less predictable: the
same song could top one world and flop in another. The best songs rarely did very badly and the
worst rarely did very well, but anything in between could happen.
https://doi.org/10.1126/science.1121066

**Cheng, Adamic, Dow, Kleinberg and Leskovec, "Can cascades be predicted?" (WWW 2014).** On
Facebook photo reshares, after seeing the first 5 reshares a model predicted whether a cascade
would reach the median size with about 80% accuracy (AUC 0.88) against 50% for guessing.
Temporal and structural features (how fast and how broad the early sharing was) did the work.
Content features were weak, and text sentiment features were no better than chance.
https://arxiv.org/abs/1403.4608

**Weng, Menczer and Ahn, "Virality Prediction and Community Structure in Social Networks"
(Scientific Reports, 2013).** Memes that spread early across many communities, rather than
staying concentrated in one, went on to be more viral.
https://www.nature.com/articles/srep02522

**Martin, Hofman, Sharma, Anderson and Watts, "Exploring limits to prediction in complex social
systems" (WWW 2016).** With rich data on users, content and past performance, the best models
explained less than half the variance in Twitter cascade sizes, and simulations suggest the real
ceiling is not much higher. https://arxiv.org/abs/1602.01013

## 6. Trend velocity and timing

**Google Trends** gives relative search interest (0 to 100, normalised to the peak in the window
and region, from a sample of searches). It is good for direction and acceleration, not absolute
volume. https://support.google.com/trends/answer/4365533

**Exploding Topics** and similar tools track search growth curves and try to separate lasting
trends from short fads. Useful for spotting a rising wave; the curation is proprietary.
https://explodingtopics.com/

**Bill Gross, "The single biggest reason why start-ups succeed" (TED, 2015).** Looking at about
200 companies, he rated timing as the most important of five factors. It is one investor's
ranking, not a controlled study, so the rubric gives timing a low weight.
https://www.ted.com/talks/bill_gross_the_single_biggest_reason_why_start_ups_succeed

## 7. What is predictive and what is folklore

| Claim | Verdict |
|---|---|
| High-arousal emotion raises sharing of content | Holds up (large field study, replicated in other settings) |
| Practical value raises sharing | Holds up, moderate effect |
| Novelty and surprise raise sharing | Holds up (Vosoughi et al.), including for false stories |
| Big spread usually comes from broadcasts, not chains of friends | Holds up strongly |
| K above 1 and short cycle time produce compounding growth | True by maths, if you can measure them |
| Early speed and breadth of sharing predict final size | Holds up strongly; the best signal there is |
| Network effects give a built-in reason to invite | Holds up, but Metcalfe-style maths overstates value |
| Visible use and everyday triggers help | Reasonable evidence (Rogers, Berger and Schwartz) |
| Simple, concrete, story-led ideas spread more | Plausible craft advice, thin direct evidence |
| Timing is the biggest factor | Anecdotal; important but hard to measure |
| "Find the right influencer and it will go viral" | Mostly folklore; big cascades are hard to target |
| Content alone predicts whether something goes viral | False; weak predictor in the data |
| A checklist score can tell you it will go viral | False; luck and social influence cap ex-ante prediction |

## 8. The honest ceiling

Before launch, a careful rubric can sort clearly weak ideas from ones that have the right
ingredients. It cannot tell you which of the good ones will take off. After launch, a few days of
real sharing data predicts much better. So the most useful thing a virality tool can do is (1)
fix the missing ingredients, and (2) push you to run a cheap early test and measure.
