# Edar

[![tests](https://github.com/PugarHuda/edar/actions/workflows/tes.yml/badge.svg)](https://github.com/PugarHuda/edar/actions/workflows/tes.yml) [![watchdog](https://github.com/PugarHuda/edar/actions/workflows/awasi.yml/badge.svg)](https://github.com/PugarHuda/edar/actions/workflows/awasi.yml)

**A Bittensor subnet that predicts where satellites will be, and how sure we can be of it.**

Operators move satellites out of the way of predicted collisions. Most warnings are false, because the predicted positions are uncertain and the stated uncertainty is often wrong, in both directions:
in December 2026 the GPS forecasts of the International GNSS Service missed by 2.3 to 3.2 times what they stated, and the [daily report card](https://pugarhuda.github.io/edar/rapor.html) shows directions in which
Starlink states several times more than its real error. In Edar, miners compete to be close **and** honest about how close. Real satellites, and orbits published later by others, decide who was right.

[Judges: three minutes](JUDGES.md) · [Testnet results, NetUID 823](https://pugarhuda.github.io/edar/papan.html) · [Check your own orbit files](https://pugarhuda.github.io/edar/periksa.html) · [Play: how sure would you be?](https://pugarhuda.github.io/edar/tebak.html)

Take part: [mine](MINER.md) · [make a model in the browser, no wallet](https://colab.research.google.com/github/PugarHuda/edar/blob/main/model.ipynb) · [attack the pay rule](BREAK.md) · [dataset](https://huggingface.co/datasets/PugarHuda/edar-orbit-forecasts) · [plan and costs](MAINNET.md) · [report](REPORT.md)

## One forecast, from seal to pay

A real forecast from our tests (November 2026, before the testnet): Sentinel-1C, 12 hours ahead. [Score the whole round in your browser](https://pugarhuda.github.io/edar/ronde.html).

| | Free starter model | Our better model |
|---|---|---|
| Sealed before the round: "along the track I am sure to about" | 5.6 m | 2.2 m |
| 12 hours later the satellite was this far from the forecast | 5.4 m | 1.2 m |
| Score for the position | -0.35 | **1.10** |
| Score for honesty | 0.43 | **0.61** |

- **Lying costs.** If the free model claims half of its uncertainty, its honesty score over the round falls from -0.11 to -1.12.
- **A round** is the average over all satellites and over 1, 3, 6, 12 and 24 hours ahead. There are two rounds a day.
- **Pay** starts when a lead over the free model is proven at 99%. On the rounds of November and December that took our better model 17 and 16 rounds. Over December it would have earned 9% of the pot for position and 17% of the pot for honesty; over November 1% and 2%. The rest is burned.

**How a round runs.** Each miner seals its whole forecast on chain, about 600 characters, timelocked to a future drand round, so nobody can copy it in time. A miner needs no server and no open port. When the round starts
the chain opens all entries together. About 32 hours later every validator reads the published orbits, drops moments after an engine burn, and scores. If a source is away for two days, the validators vote it out of the round.

## Who is paid

Two mechanisms, one forecast: `posisi` (how close?) and `yakin` (was the stated uncertainty honest?). Everybody can hand in the free starter model, so it earns nothing.

- **Only added value is paid.** Say miner A beats the free model and is paid for that. B copies A and gets nothing. C is clearly better than A, and is paid for the difference. Who registered first counts as first.
- **Half of the pot goes to those steps, half to the best miner of today.** What nobody has proven is burned. Nothing is paid before six settled rounds.
- **Copies and crowds earn next to nothing:** twenty clones, or a hundred accounts with the free model plus luck. [Play the attacks, or write your own](BREAK.md). [The exact rule](DETAILS.md#two-mechanisms-one-forecast).

## Does it work?

**Blind test, 2 - 21 December 2026.** Models, reference and sigmas were frozen before anything from this period was scored. Two rounds a day, only files already published at each moment. Median 3D error in metres:

| Lead time | 1 h | 3 h | 6 h | 12 h | 24 h |
|---|---|---|---|---|---|
| Sentinel-1C/D, free starter model | 0.8 | 1.2 | 1.7 | 3.5 | 8.5 |
| Sentinel-1C/D, better model | 0.3 | 0.4 | 0.7 | 1.9 | 6.8 |
| GRACE-FO 1/2, official GFZ prediction | 11.6 | 18.8 | 38.7 | 90.0 | 279.0 |
| GRACE-FO 1/2, free starter model | 6.4 | 10.0 | 18.8 | 46.2 | 155.2 |
| GRACE-FO 1/2, better model | 2.6 | 4.1 | 8.5 | 23.1 | 76.0 |

The better model was closer than the official prediction in 246 of 296 comparisons (83%). GFZ makes that prediction for laser stations, which need less accuracy than we ask for.
The pay rule and the free model were corrected after this test, the better model in one line. [What is blind, what is not, and TerraSAR-X](DETAILS.md#does-it-work).

- **In a solar storm** the better model still beats the official prediction, but its stated uncertainty was 7 to 13 times too small. That is the largest open problem, and where a miner can win. [Numbers](DETAILS.md#and-in-a-solar-storm)
- **The truth is checked by others.** Laser stations around the world measured three of our satellites, not Sentinel-1: 3,488 distances, 4 to 6 cm from our truth after fitting where the reflector sits. [Numbers](DETAILS.md#who-checks-the-truth)
- **Worth to an operator.** At the same safety: 116 manoeuvres for every hit that would really have happened with the official prediction, 41 with the free model, 25 with ours. That is if the other satellite is known to 20 m. At 100 m it is 508, 324 and 261. Real errors, made-up passes. [Numbers](DETAILS.md#what-it-is-worth-to-an-operator)
- **Our own uncertainty does not pass NASA's test everywhere.** In calm weeks it is about a fifth too wide. [Numbers](DETAILS.md#is-our-own-uncertainty-honest)

## Check it yourself

No wallet needed. [In Colab](https://colab.research.google.com/github/PugarHuda/edar/blob/main/periksa.ipynb) it is one click, three minutes.

| Claim | Check |
|---|---|
| The better model beats the free one and the official prediction | `python latihan.py model` replays the last days, 5 minutes |
| Attacks do not pay | `python serangan.py` plays whole seasons of them on real errors, seconds |
| The whole subnet runs and the chain pays what the rules say | [public runs](https://github.com/PugarHuda/edar/actions/workflows/chain.yml) of six rounds on a local chain |
| We cannot quietly change a result | the [watchdog](https://github.com/PugarHuda/edar/actions/workflows/awasi.yml) on GitHub compares our files with the chain and scores settled rounds again; `python awasi.py` does it on your computer |

[All files, commands and tests](DETAILS.md#run). A model is one Python function, `tebak(t, x, sat, T)`; [MINER.md](MINER.md) goes from there to the testnet. A CPU is enough.

## Known gaps

- **No testnet round is settled yet.** GFZ, the source for three of the five satellites, went off the public network on 31 December 2026 and named no date of return. Until then rounds are judged by the two Sentinels, two days late.
- **All nodes on the testnet are ours so far.**
- **No customer has been interviewed,** and no price has been tested.

What we expect of the testnet was [written down before the first round was settled](https://pugarhuda.github.io/edar/papan.html), and a miss stays on that page.
[All gaps, with numbers, what we took back and what we tried and dropped](DETAILS.md#known-gaps).
