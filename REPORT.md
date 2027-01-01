# Honest uncertainty in orbit forecasts: what we measured, and what did not work

Edar technical report, version of 2 January 2027. Every number comes from a log in this repository and can be made again with the program named next to it. Please cite with `CITATION.cff`.

## Summary

A satellite operator needs two numbers: where its satellite will be, and how sure that is. We tested both against orbits measured afterwards.

1. **Published uncertainty is often wrong.** In 57 forecasts of the GPS satellites (December 2026) the true error was 2.3 to 3.2 times the stated one. Starlink's files are too careful along the track and too sure sideways.
2. **The fault moves.** For Starlink, 8 hours ahead, the factor between true and stated error along the track went from 0.15 to 0.72 within ten days. A correction learned on earlier days is closer on a typical day, but dangerous when the fault moves: in the worst group 53% of the forecasts then missed by more than three sigmas, against 14% as stated.
3. **Open physics on a normal computer beats the official prediction.** Our better model was closer than the GFZ prediction for GRACE-FO in 246 of 296 blind comparisons.
4. **We do not pass our own test everywhere.** In calm December our stated errors were a fifth too wide. In solar storms they were 7 to 13 times too small along the track.

The second point is why we run a contest instead of publishing a correction table.

## Data and method

Five satellites: Sentinel-1C and 1D (orbits from ESA/Copernicus), GRACE-FO 1 and 2 and TerraSAR-X (GFZ Potsdam). Two forecasts a day, 1, 3, 6, 12 and 24 hours ahead, each made only from files that were already public at its start. Errors are taken up, along and across the track. Moments after an engine burn are left out.

The models were tuned on 16 days of November 2026 and frozen, with published fingerprints, before any orbit of 2 to 21 December was scored. The reference orbits agree with 3,488 laser distances from ground stations: typically 0.32 and 0.44 m for the two GRACE-FO satellites and 0.98 m for TerraSAR-X, and 4 to 6 cm once the position of the reflector is fitted (`laser.py`).

## Results

**Position, December 2026, median distance in metres** (`bukti-buta.txt`)

| | 1 h | 3 h | 6 h | 12 h | 24 h |
|---|---|---|---|---|---|
| Sentinel-1, free model | 0.8 | 1.2 | 1.7 | 3.5 | 8.5 |
| Sentinel-1, better model | 0.3 | 0.4 | 0.7 | 1.9 | 6.8 |
| GRACE-FO, official GFZ prediction | 11.6 | 18.8 | 38.7 | 90.0 | 279.0 |
| GRACE-FO, free model | 6.4 | 10.0 | 18.8 | 46.2 | 155.2 |
| GRACE-FO, better model | 2.6 | 4.1 | 8.5 | 23.1 | 76.0 |

GFZ makes its prediction to point lasers, which needs less accuracy than we ask for.

**Uncertainty.** We use the test in NASA's handbook for operators (2026, volume 2, appendix I): squared error weighed with its stated covariance, compared with a chi-square distribution in 1,000 samples of 50 (`realisme.py`, `bukti-nasa.txt`).

| | Errors against stated size | Samples that pass at 1% |
|---|---|---|
| Starlink, 8 h ahead | 1.59 | 87% |
| Starlink, 24 h ahead | 0.77 | 0% |
| Our better model, 1 h ahead | 0.91 | 87% |
| Our better model, 24 h ahead | 0.82 | 18% |

The first line is a warning about the test itself. It passes although one direction is stated about 2.2 times too narrow and another almost 3 times too wide. Two faults can hide each other in one number, so we always show the three directions as well.

**Storms** (`badai.py`). In the storms of January and July 2026 the better model still beat the official prediction at every lead time, but its errors along the track were 6.6 to 12.6 times what it stated. Widening with the measured storm index helps, and so does learning from every lead time as soon as it has passed instead of after the whole forecast (honesty score of July -0.48 > -0.32 > -0.30). Neither repairs it. This is the largest open problem.

## What did not work

| Idea | Result | Log |
|---|---|---|
| Correct Starlink's uncertainty with the factors of earlier days | typically closer (2.2 instead of 3.3 times off along the track, 8 h ahead), but more errors beyond three sigmas: 14.1% instead of 10.6%, and 53% in the worst group. Only widening is safe | `besok.py` |
| Correct a satellite outside the network with the misses of those inside | fails on COSMIC-2 and PAZ. Inside the network it cuts the GRACE-FO miss from 77 to 44 m at 24 h | `bukti-koreksi.txt` |
| NOAA's density forecast, to move the position | large misses smaller, typical ones about twice as large | `bukti-dicoba.txt` |
| NOAA's density forecast, to widen the uncertainty in a storm | no gain | `bukti-dicoba.txt` |
| Steer all sigmas up or down after every round (adaptive conformal prediction) | +0.01 in score, not worth it | `bukti-dicoba.txt` |
| Take it as a warning when our two models are far apart (an idea from NASA's work on conflicting solutions) | no gain | `bukti-dicoba.txt` |
| Widen everything after large misses on the day before | no gain | `bukti-dicoba.txt` |
| Let the better model forget the drag of past days faster | good for the large misses of the Sentinels, worse for GRACE-FO; no gain overall | `bukti-hambatan.txt` |
| Let Starlink satellites correct each other | 0 to 15% on most days | `bukti-dicoba.txt` |
| Pay for a mix of forecasts | worse than the best one alone | `DETAILS.md` |

## From measurement to market

On Bittensor (testnet, NetUID 823) miners seal their forecasts on chain before the time they are about. Half of the pay is for position and half for honest uncertainty. Only a lead over the free model that is proven at 99% is paid; the rest is burned. The rules, and what attacks on them earned, are in [BREAK.md](BREAK.md).

**Open question, with the condition written down in advance.** Can tomorrow's factor for Starlink be forecast at all? After 20 new groups of forecasts per lead time, the newest group must be off by at least 20% less than all earlier days together, at two of three lead times. Only then do we build a league for it. The count is on the [report card](https://pugarhuda.github.io/edar/rapor.html#besok) every day.

## Limits

- The Starlink "truth" is Starlink's own later file. It shows whether the forecasts agree with themselves, not an independent error. The data cover few days so far.
- The December test covers 20 calm days. The storm test is not blind: the models were made later.
- GFZ's server has been out of reach since 31 December 2026, so new rounds count only the two Sentinels until it returns.
- At the time of this version no testnet round had been settled, and no operator had confirmed the results.

## Sources

Orbits: Copernicus Sentinel data, GFZ Potsdam, International GNSS Service, public Starlink ephemerides, UCAR COSMIC (COSMIC-2 and PAZ). Storm index ap: GFZ Potsdam, CC BY 4.0. Density forecasts: NOAA WAM-IPE. Laser distances: International Laser Ranging Service.
