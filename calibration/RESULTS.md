# Calibration check

**Read this first:** every case below was scored by hand, with hindsight, by someone who knew how it turned out. So this shows the rubric is internally coherent, not that it can predict. Treat the separation as an upper bound.

| Case | Outcome | Rubric | Final (after mechanism cap) | Band | Source |
|---|---|---|---|---|---|
| ChatGPT launch (2022) | hit | 87.7 | 87.7 | Strong candidate | https://en.wikipedia.org/wiki/ChatGPT |
| ALS Ice Bucket Challenge (2014) | hit | 82.4 | 82.4 | Strong candidate | https://en.wikipedia.org/wiki/Ice_Bucket_Challenge |
| Hotmail (1996) | hit | 82.3 | 82.3 | Strong candidate | https://en.wikipedia.org/wiki/Outlook.com |
| Dropbox referral programme (2008 to 2010) | hit | 78.5 | 78.5 | Strong candidate | https://en.wikipedia.org/wiki/Dropbox |
| Pokemon Go (2016) | hit | 78.5 | 78.5 | Strong candidate | https://en.wikipedia.org/wiki/Pok%C3%A9mon_Go |
| Spotify Wrapped (2016 onwards) | hit | 77.6 | 77.6 | Strong candidate | https://en.wikipedia.org/wiki/Spotify_Wrapped |
| Wordle (2021) | hit | 76.9 | 76.9 | Strong candidate | https://en.wikipedia.org/wiki/Wordle |
| Color photo app (2011) | flop | 47.7 | 34.0 | Unlikely to spread on its own | https://en.wikipedia.org/wiki/Color_Labs |
| Amazon Fire Phone (2014) | flop | 39.2 | 34.0 | Unlikely to spread on its own | https://en.wikipedia.org/wiki/Fire_Phone |
| Google Glass Explorer Edition (2013) | flop | 53.1 | 34.0 | Unlikely to spread on its own | https://en.wikipedia.org/wiki/Google_Glass |
| Google+ (2011) | flop | 49.2 | 34.0 | Unlikely to spread on its own | https://en.wikipedia.org/wiki/Google%2B |
| Juicero (2016) | flop | 37.7 | 34.0 | Unlikely to spread on its own | https://en.wikipedia.org/wiki/Juicero |
| Quibi (2020) | flop | 35.4 | 34.0 | Unlikely to spread on its own | https://en.wikipedia.org/wiki/Quibi |

| Score | Hits | Flops | Hit mean | Flop mean | Lowest hit | Highest flop | AUC |
|---|---|---|---|---|---|---|---|
| Rubric only | 7 | 6 | 80.6 | 43.7 | 76.9 | 53.1 | 1.000 |
| With mechanism cap | 7 | 6 | 80.6 | 34.0 | 76.9 | 34.0 | 1.000 |

AUC is the share of hit and flop pairs where the hit scored higher (1.0 is perfect, 0.5 is chance).
