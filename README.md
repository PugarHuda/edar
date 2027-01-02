# Edar

[![tests](https://github.com/PugarHuda/edar/actions/workflows/tes.yml/badge.svg)](https://github.com/PugarHuda/edar/actions/workflows/tes.yml) [![watchdog](https://github.com/PugarHuda/edar/actions/workflows/awasi.yml/badge.svg)](https://github.com/PugarHuda/edar/actions/workflows/awasi.yml)

**A Bittensor subnet that predicts where satellites will be, and how sure we can be of it.**
(*Edar*: Indonesian root of "to orbit".)

**Judges:** [three minutes, one proof per criterion](JUDGES.md) · [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/PugarHuda/edar/blob/main/periksa.ipynb)

**Check your own orbit files, in your browser:** https://pugarhuda.github.io/edar/periksa.html

**Testnet results (NetUID 823):** https://pugarhuda.github.io/edar/papan.html · **Daily report card on others:** https://pugarhuda.github.io/edar/rapor.html · **Technical report, five minutes:** [REPORT.md](REPORT.md)

Take part: [mine](MINER.md) · [attack it](BREAK.md) · [dataset](https://huggingface.co/datasets/PugarHuda/edar-orbit-forecasts) · [plan and costs](MAINNET.md).
**Play it first:** [how sure would you be?](https://pugarhuda.github.io/edar/tebak.html) Ten real cases against our model, two minutes.

More pages: [demo](https://pugarhuda.github.io/edar/halaman.html) · [Starlink says how sure it is, we checked](https://pugarhuda.github.io/edar/starlink.html) · [promise against reality](https://pugarhuda.github.io/edar/sasaran.html) · [score a round in your browser](https://pugarhuda.github.io/edar/ronde.html) · [open models](https://pugarhuda.github.io/edar/model.html) · [status](https://pugarhuda.github.io/edar/status.html)

Close-approach warnings are already free: SpaceX opened [Stargaze](https://satnews.com/2026/08/25/spacex-expands-stargaze-free-space-safety-service-for-commercial-satellite-operators/)
to other operators in August 2026. Edar does something else. It is an independent judge of orbit forecasts: how close they were,
and whether their stated uncertainty was honest. Miners compete to pass that test, and a daily
[report card](https://pugarhuda.github.io/edar/rapor.html) applies the honesty part to forecasts that others publish. **First result:** in 57 forecasts of the GPS satellites by the International
GNSS Service (December 2026), the true error was 2.3 to 3.2 times larger than stated, judged by the orbits measured a day later.

Operators move satellites out of the way of predicted collisions. Most warnings are false, because the predicted positions
are uncertain and the stated uncertainty is often wrong. NASA's handbook of August 2026 calls realistic
uncertainty "an elusive achievement for many providers" ([who needs a referee](DETAILS.md#who-needs-a-referee)). The main unknown is the drag of the upper atmosphere, which changes
from day to day. Nobody can look up tomorrow's drag, so this never becomes a solved task: there is always something to win.

## Check it yourself

| Claim | Check | Needs |
|---|---|---|
| The better model beats the free one and the official prediction | `python latihan.py model` replays the last days | 5 minutes, no wallet |
| Attacks do not pay | `python serangan.py` plays whole seasons of them on real errors; write your own for the [arena](BREAK.md): `python arena.py arena/contoh.py` | seconds |
| A better, honest forecast saves an operator manoeuvres | `python keputusan.py` | seconds |
| The whole subnet runs and the chain pays what the rules say | [public runs](https://github.com/PugarHuda/edar/actions/workflows/chain.yml) of six rounds on a local chain | a click |
| Published testnet scores are right | `python hasil.py periksa ROUND` scores a round again from public orbits | after the first settled round |
| We cannot quietly change a result | the [watchdog](https://github.com/PugarHuda/edar/actions/workflows/awasi.yml) runs on GitHub after every result: it scores the forecasts again and compares files, validator states, pay and weights with the chain. `python awasi.py` does it on your computer | a click |
| The orbits we score against are right | `python laser.py` compares them with laser stations | 4 minutes, no account |
| Others are too sure of their forecasts | the [report card](https://pugarhuda.github.io/edar/rapor.html), new numbers every day; [your own files](https://pugarhuda.github.io/edar/periksa.html), and what a wrong uncertainty costs in manoeuvres | a click |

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
- **Worth to an operator.** With the GRACE-FO and TerraSAR-X errors of the blind test and made-up passing satellites, 45 manoeuvres for every hit that would really have happened, instead of 112 with the official prediction. [Numbers](DETAILS.md#what-it-is-worth-to-an-operator)
- **Our own uncertainty does not pass NASA's test everywhere.** In calm weeks it is about a fifth too wide. [Numbers](DETAILS.md#is-our-own-uncertainty-honest)

## A round

Two rounds a day, five satellites, five lead times.

1. **Seal.** Each miner seals the whole forecast on chain, about 600 characters, timelocked to a future drand round. Nobody can read or copy it in time. A miner needs no server, no public address and no open port.
2. **Close.** When the round starts the chain opens all entries together. The positions asked for do not exist yet.
3. **Settle.** About 32 hours later the satellites have arrived. Every validator reads the published orbits, drops moments after an engine burn, and scores. If a source is away for two days, the validators vote it out of the round.

## Two mechanisms, one forecast

| Mechanism | Question | Score, relative to the free starter model |
|---|---|---|
| 0 `posisi` | How close is the position? | log of the error ratio |
| 1 `yakin` | Is the stated uncertainty honest? | log score of the true position |

- **Only added value is paid.** Miners are ordered by seniority, and each is compared round by round with the best before it. The first has to beat the free model, which every validator computes itself.
- **Only what is proven at 99% counts.** What nobody has proven is burned. Nothing is paid before six settled rounds.
- **Half of the pot goes to every proven step, half to the best miner of today.** A clearly better newcomer earns more than all others together; being a hair better is no jackpot.
- **Copies and crowds earn next to nothing:** the free model nothing, twenty clones next to nothing, the same model in eight accounts exactly as much as in one. [Play the attacks](BREAK.md), or read [the exact rule](DETAILS.md#two-mechanisms-one-forecast).

Uses drand timelock, channel commitments, two mechanisms, commit-reveal weights, stake-weighted recovery of the validator state and the owner burn. [Details](DETAILS.md#bittensor-primitives)

## Run

    pip install -r requirements.txt
    python ramal.py                                                  # forecast for the coming 24 h, no wallet needed
    python latihan.py yourmodel                                      # practise on the last days with the real rules
    python simpul.py miner     --netuid 823 --folder m --model yourmodel
    python simpul.py validator --netuid 823 --ip YOUR_IP --folder v

A model is a python module with `tebak(t, x, sat, T)`: copy `model_awal.py` and beat it. A CPU is enough. Step by step: [MINER.md](MINER.md). [All files and tests](DETAILS.md#run).

## Known gaps

- **All nodes on the testnet are ours so far,** and no customer has been interviewed.
- **GFZ, the source for three of the five satellites, went off the public network on 31 December 2026** and named no date of return. Until then rounds are judged by the two Sentinels, two days late.
- **Pay starts late.** On old data the better model was first paid after 16 or 17 rounds, more than a week. Under the looser proof before 2 January it was 11 to 15.
- **The honesty mechanism is the harder one.** On old data our own miner earned nothing there in November and 0.20 of that pot in December.
- **Burns cannot be predicted,** so forecasts hold only while the engine is off.
- **Luck.** One look at the board calls pure luck proven in 1% of cases, but over 60 rounds that adds up to 13.5%. Two hundred accounts without skill got 4.7% of the pot together.
- **Claims we took back:** [correcting satellites outside the network](DETAILS.md#can-one-satellite-correct-another), and one fixed correction for Starlink.

What we expect of the testnet was [written down before the first round was settled](https://pugarhuda.github.io/edar/papan.html), and a miss stays on that page. [All gaps, with numbers, and what we tried and dropped](DETAILS.md#known-gaps).
