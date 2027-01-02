# Edar in detail

The long version of the [README](README.md): every measurement, the whole pay rule, all files, and everything we know to be weak. Nothing here was shortened.

[Does it work?](#does-it-work) · [solar storms](#and-in-a-solar-storm) · [who checks the truth](#who-checks-the-truth) · [correcting other satellites](#can-one-satellite-correct-another) · [our own uncertainty](#is-our-own-uncertainty-honest) ·
[worth to an operator](#what-it-is-worth-to-an-operator) · [a round](#a-round) · [pay](#two-mechanisms-one-forecast) · [on chain](#bittensor-primitives) · [run and files](#run) · [known gaps](#known-gaps)

## Does it work?

**Blind test, 2 - 21 Dec 2026.** Models, reference and sigmas were frozen (hashes in `data/beku.sha256`) before anything from this
period was scored. Two rounds a day, only files already published at each moment. Median 3D error in metres:

| Lead time | 1 h | 3 h | 6 h | 12 h | 24 h |
|---|---|---|---|---|---|
| Sentinel-1C/D, free starter model | 0.8 | 1.2 | 1.7 | 3.5 | 8.5 |
| Sentinel-1C/D, better model | 0.3 | 0.4 | 0.7 | 1.9 | 6.8 |
| GRACE-FO 1/2, official GFZ prediction (CPF) | 11.6 | 18.8 | 38.7 | 90.0 | 279.0 |
| GRACE-FO 1/2, free starter model | 6.4 | 10.0 | 18.8 | 46.2 | 155.2 |
| GRACE-FO 1/2, better model | 2.6 | 4.1 | 8.5 | 23.1 | 76.0 |
| TerraSAR-X, official GFZ prediction (CPF) | 17.0 | 24.0 | 24.2 | 63.6 | 144.3 |
| TerraSAR-X, free starter model | 2.3 | 3.6 | 3.5 | 12.7 | 64.2 |
| TerraSAR-X, better model | 1.2 | 2.3 | 4.8 | 13.2 | 41.6 |

The better model was closer than the official GRACE-FO prediction in 246 of 296 comparisons (83%, the same as in the November
backtest). GFZ makes its prediction for laser stations, which need less accuracy than we ask for. All 190 cases gave a forecast
(one was run again after a network error); moments after an engine burn or without data are left out.

**A satellite the model had never seen.** TerraSAR-X was added after the test above. The better model was not tuned for it and
was closer than the official prediction in 117 of 126 comparisons (93%). It is not better everywhere: at 6 and 12 hours the free
starter model does as well. TerraSAR-X fires its engine often, so only 10 moments are left at 24 h.

**What is not blind.** After seeing the results we corrected the pay rule twice (see Pay), and the starter model once: it now
uses only data from after the last engine burn. That fixed errors of hundreds of metres on TerraSAR-X, made the starter slightly
worse on Sentinel-1 and left GRACE-FO unchanged. So the starter rows and the pay figures are not blind; the better model
changed in one line only, which makes it treat TerraSAR-X like GRACE-FO. The hashes in `data/beku.sha256` are those of the first
run, so the files changed since no longer match them. Logs: `bukti-buta.txt`, and `bukti-buta-4-satelit.txt` for the first run.

## And in a solar storm?

The weeks of the blind test were calm. `badai.py` flies the same models through the two strongest storms of 2026 for which we found orbits, 19-21 January and 4 July (log in `bukti-badai.txt`).
Median distance in metres for GRACE-FO and TerraSAR-X, moments that fall in the storm:

| Lead time | 1 h | 3 h | 6 h | 12 h | 24 h |
|---|---|---|---|---|---|
| Official GFZ prediction | 22.7 | 52.4 | 137 | 498 | 1661 |
| Free starter model | 41.0 | 64.7 | 135 | 401 | 597 |
| Better model | 12.8 | 29.2 | 82 | 322 | 622 |

The better model stays ahead of the official prediction, but at 24 hours it is no better than the free one, and **its stated uncertainty was 7 to 13 times too small**. That is what the second
mechanism punishes. The strength of a storm is public within the hour, so our miner now widens its sigma by it. The one number in that rule was chosen on January. In July it raised the honesty score from
-0.48 to -0.32, and it did no harm in the calm months. It is still below zero: how sure to be in a storm is wide open, and it is where a miner can win.
This is not a blind test, the models were made later, and it is two storms and 98 moments.

## Who checks the truth?

We score against orbits from GFZ. Laser stations around the world, run by others, measure the distance to the same satellites with light. `python laser.py` compares
every public laser distance of 2-21 December with the distance to our truth (log in `bukti-laser.txt`):

| Satellite | Laser distances | Stations | Typical difference | After fitting where the reflector sits |
|---|---|---|---|---|
| GRACE-FO 1 | 1318 | 19 | 0.32 m | 0.04 m |
| GRACE-FO 2 | 1070 | 15 | 0.44 m | 0.05 m |
| TerraSAR-X | 1100 | 16 | 0.98 m | 0.06 m |

The reflector is not at the centre of the satellite, which explains most of the first difference; the fit uses three numbers per satellite. For the two GRACE-FO satellites, which fly
facing each other, it finds the same place mirrored. We left out 68 TerraSAR-X distances from eight passes that were 15 to 440 m off: every one of them fits TanDEM-X, the twin that flies next to it,
within 5 m, so the station had hit the wrong satellite. A laser sees an error only along its line of sight, and it does not track Sentinel-1.

## Can one satellite correct another?

On one day satellites miss in the same direction, because they fly through the same upper air. So the misses of the satellites we judge, known about half an hour
(Sentinel-1) to an hour and a half later, might say how far yesterday's forecast of *another* satellite is off by now. `python koreksi.py` tests that: every satellite is corrected only by
the other families, with a factor from November. The typical miss of our better model along the track in December:

| Corrected satellite, never a helper for itself | 12 hours ahead | 24 hours ahead |
|---|---|---|
| GRACE-FO | 24 m → 12 m | 77 m → 44 m |
| TerraSAR-X | 13 m → 5 m | too few cases |
| Sentinel-1 | 2 m → 1 m | 7 m → 4 m |
| COSMIC-2, four satellites outside the network | 9 m → 13 m | 50 m → 49 m |
| PAZ, outside the network | 7 m → 13 m | 31 m → 95 m |

**Among the satellites of the network it works, for the first satellites outside it does not.** Until 2 January 2027 we wrote here that it helps satellites that are not in the network; then we tried the same rule on five of them, and
it failed. So a correction has to be tested on the satellite itself before anyone relies on it. With helpers from five days earlier it brings nothing anywhere, as it should. In the January storm it helped GRACE-FO 12 and
24 hours ahead, in the July storm the picture is mixed. We had looked at these months before, and cases from the same day are not independent, so this is not a blind test. That one
has begun: the factors for GRACE-FO and TerraSAR-X were locked on 2 January 2027 (`data/koreksi.json`), and `python koreksi.py baru` tries them on the settled rounds of the testnet. It
can only start when GFZ, the source for both, is back. All numbers, also the bad ones: [bukti-koreksi.txt](bukti-koreksi.txt).

Researchers of University College London argued in 2025 that the community needs such [a reference network](https://amostech.com/TechnicalPapers/2025/Poster/Bhattarai.pdf) of satellites with public precise orbits, to test orbit forecasts in a
transparent and repeatable way. Edar is a small one that runs, with a market that looks for the best forecast.
The idea to put orbits on Bittensor is not ours alone: [OrbitGuard](https://github.com/dexterhere-2k/OrbitGuard) described such a subnet in February 2026, as a design without code. We found it on 2 January 2027.

## Is our own uncertainty honest?

NASA's [handbook for satellite operators](https://www.nasa.gov/wp-content/uploads/2026/08/ca-handbook-volume2-nasa-sp-20205011318-rev2-vol2.pdf) (August 2026, appendix I) says how to test a stated uncertainty. Of the uncertainties that
operators compute themselves it says "the situation is much more uneven". `python realisme.py` runs that test on Starlink's public files and on us (log in `bukti-nasa.txt`).
**We do not pass it everywhere.** In the calm weeks of December our better model stated errors about a fifth too wide, and from 3 hours ahead on fewer than half of the samples of 50 pass. We leave it as it is: in November a wider
uncertainty scored better, and tuning on December would spoil the one month we kept apart. It is room for another miner.

## What it is worth to an operator

An operator moves a satellite when the computed chance of a hit is too high. We took the real errors of the blind test, 12 and 24 hours ahead, and let made-up
satellites cross from every side (`keputusan.py`, log in `bukti-keputusan.txt`). Limit 1 in 10,000, GRACE-FO and TerraSAR-X:

| Forecast | Moves per hit that would really have happened | Hits nobody was warned of | Moves at the same safety |
|---|---|---|---|
| Official GFZ prediction, with its typical error as uncertainty | 112 | 1.2% | 116 |
| Free starter model, fixed uncertainty | 50 | 0.8% | 41 |
| Better model, fixed uncertainty | 42 | 0.2% | 27 |
| Better model with learned uncertainty | 45 | **0.0%** | **25** |
| The same, claiming a third of its uncertainty | 26 | 2.1% | 33 |
| The same, claiming three times its uncertainty | 103 | 0.0% | 50 |

The last column is the fair one: fewer moves are easy if more hits are missed, so there every limit is set so that 1% of the hits is missed. Most of the gain over the official prediction comes from
the free model already; the better model takes another two fifths off, or a fifth if the other satellite is only known to 100 m.
So being three times too careful more than doubles the manoeuvres, and being three times too sure lets hits through. This assumes the other satellite is known to 20 m.
If it is only known to 100 m, the gain shrinks: at the same safety 261 moves, against 324 with the free model and 508 with the official prediction. The passes are made up, only the errors are real, and GFZ makes its prediction for laser
stations, not for this. The learned uncertainty was thought of after December.

**Real warnings instead of made-up passes.** NASA's team for collision warnings (CARA) publishes 53 real ones with the full uncertainty of both objects. `python uji_nasa.py` computes the chance of a hit for
each of them: ours differs from NASA's by 0.03% at most, and is on the same side of 1 in 10,000 in all 53 (log in `bukti-cara.txt`). 20 of them are above that limit. With an uncertainty stated half as large as it is,
7 of the 20 warnings disappear; at a third, 11. Stated twice as large, 4 disappear and 2 others appear. NASA chose these warnings to test methods, hard cases included, so the shares are an example, not a rate.

## Who needs a referee

Close-approach warnings are already free: SpaceX opened [Stargaze](https://satnews.com/2026/08/25/spacex-expands-stargaze-free-space-safety-service-for-commercial-satellite-operators/)
to other operators in August 2026. Edar does something else: it is an independent judge of orbit forecasts, how close they were and whether their stated uncertainty was honest.

An operator can get warnings from several services at once. NASA's [handbook](https://www.nasa.gov/wp-content/uploads/2026/08/ca-handbook-volume2-nasa-sp-20205011318-rev2-vol2.pdf) (August 2026, appendix L) describes what happens then:
- Results from several companies create "significant operational difficulties in trying to adjudicate among them".
- Realistic uncertainty "is an elusive achievement for many providers", and showing it takes "a rigorous V&V effort" (testing against known orbits).
- Testing one source against another "requires several months' worth of data and is complicated to perform".
- NASA's own remedy for tracking data: companies regularly track calibration satellites "for which precision ephemerides are available", and are compared with those.

Edar does the last point for forecasts, in public and twice a day: satellites with precise orbits, everybody on the same moments, a score for the stated uncertainty, and a proof at 99% instead of a first impression.
NASA itself is not a customer in waiting. The same appendix says that for now it takes only raw tracking data from companies, no finished orbits. The ones who have to choose are operators without NASA's staff. None of them has told us yet that they would pay.

## What it is good for: close approaches

`tabrakan.py` flies our satellites through 31,000 catalogued objects, including debris, and lists what comes within 5 km in the
next 24 hours, with the chance of a hit. For Starlink it reads the operator's own prediction and uncertainty. On 23 Dec 2026 it
found all 15 approaches that CelesTrak SOCRATES lists for our satellites, within about a second (`bukti-tabrakan.txt`).
`ekspor.py` writes forecasts as CCSDS OEM files and every close approach as a CDM, the format in which operators get their warnings.
It also writes them as OCM, the only format that [TraCSS](https://space.commerce.gov/traffic-coordination-system-for-space-tracss/) takes, the free warning service of the US Office of Space Commerce. Its
[specification](https://space.commerce.gov/wp-content/uploads/2026/01/TraCSS_SE_SPEC_002_v2.1.pdf) recommends an uncertainty for every position, because without it there is no chance of a collision to compute. `test_ekspor.py` checks our file against the
mandatory fields of that specification. We have not handed one in: only the operator of a satellite can. `halaman.py` makes a demo page. With the folder of a validator, both the list
and the export use the newest forecast of the best miner; without it they use our own model.

## A round

1. **Seal.** A round is a future drand round R. Each miner seals its whole forecast on chain, timelocked to R: about 600 characters for five satellites (`segel.py`). The chain
   opens all of them together, so nobody can see or copy another entry in time. A miner needs no server and no public address.
2. **Close.** Entries opened later than `grace` rounds after R do not count. Lead times start after that: the positions asked
   for do not exist yet while entries are accepted.
3. **Read.** Every validator reads the same forecasts from the chain. Each names its author, so a copied entry is worthless.
4. **Settle.** About 32 hours later the satellites have arrived. Validators read the published orbits, drop every moment after
   an engine burn (or a burn in the 6 hours before the start, which no miner could have seen), and score. Rounds overlap: each one collects new forecasts and settles an old round.

If a source of orbits cannot be reached, validators wait. After two days they vote on chain, and with more than half of the stake the round is judged without its satellites.

A forecast has 5 satellites x 5 lead times (1, 3, 6, 12, 24 h), each a position and three sigmas, and if the miner likes a correlation: an orbit that is too low runs ahead, so misses up and along the track belong together
(-0.5 to -0.9 in November). Stating it raised our honesty score in all 38 rounds of December, 0.40 to 0.51 on average (`jujur.py`). The free model's correlation is in the yardstick, so knowing that it exists earns nothing.

## Two mechanisms, one forecast

| Mechanism | Question | Score, relative to the starter model |
|---|---|---|
| 0 `posisi` | How close is the position? | log of the error ratio |
| 1 `yakin` | Is the stated uncertainty honest? | log score of the true position |

**Pay.** Miners are ordered by seniority: the first round they took part in, then who registered first. Each is compared, round by round over two weeks, with the best before it. The first
one has to beat two bars: the fixed reference, and a live yardstick, the free starter model, which every validator
computes itself from the files that were public at the start of the round. Nobody has to trust the owner for it. Only improvement that is proven at 99% counts, over the newest rounds, as many as suit the miner best (6 to 28), so starting again in a second account brings nothing. The best proven lead fills the pot, the
rest is burned. Half of the pot goes to every proven step in proportion, half to the best miner of today; that half moves over
gradually and is complete at a proven lead of 0.1 (10% less error). So a clearly better newcomer earns more than all others
together, being a hair better is no jackpot, a weak miner ahead in the queue cannot shrink the pot, and the free model earns
nothing even on easy days. The last two came from the blind test: before, a copy of the starter model earned about 5% there and
cut the total pay from 0.86 to 0.32. Twenty clones of a good
miner earn next to nothing, the same model in many accounts pays exactly as much as in one (`cari_serangan.py days`, played on the real errors of
December), and a miner that stops handing in stops earning. In simulation, 200 accounts
with random forecasts as good as the starter model collect about 5% of the emission together. The idea of
seniority plus paying only the added value is also used by TaoTell in this hackathon; ours differs in the 99% proof.

**Truth without a judge.** Sentinel-1 orbits (ESA, out within about half an hour) and GRACE-FO orbits (GFZ, about 1.5 h) are
public, need no account and agree with the final orbits to 3-6 cm and 5-44 cm (one day checked). Laser stations, run by others, confirm the GFZ orbits, see below. Engine burns are found in
the truth itself: a speed change above 1 mm/s in a minute that gravity does not explain. No announcement or vote is needed.

## Bittensor primitives

drand timelock (whole forecasts and validator states, sealed on chain) · channel commitments · two mechanisms · commit-reveal weights ·
axons of validators as shared, content-addressed storage · finalized-block reads · stake-weighted takeover of the validator state ·
owner-uid burn.

**The burn on the public testnet.** While nothing is proven, all weight goes to the owner's uid. At the epoch in block 8775487 that
uid had 100% of the incentive on both mechanisms, about 148 alpha, but the balance of its hotkey rose by only 65.4: about the owner's normal 18%
cut (64.8). So the chain did not pay the miners' share to us. The numbers are `Emission`, `Incentive` and `TotalHotkeyAlpha` of subnet 823.

A validator that was offline, is new, or disagrees takes over the state backed by more than half of the validator stake. If it can reach no other validator, it takes the
published copy from this repository and compares its hash with the votes on chain.

## Run

    pip install -r requirements.txt
    python ramal.py                                                  # forecast for the coming 24 h, no wallet needed
    python tabrakan.py [FOLDER_OF_A_VALIDATOR]                       # close approaches in the coming 24 h
    python simpul.py miner     --netuid N --folder m [--model model_awal]
    python simpul.py validator --netuid N --ip YOUR_IP --folder v

The subnet owner has to validate as well: the chain gives the owner's hotkey the weight of the root validators, and stake that stays silent would block the majority state.

**Check a result without trusting us:** `python hasil.py periksa ROUND` scores the published forecasts of a round again from the
public orbit files. `python awasi.py` compares the files with what the miners sealed on chain.

Your own model is a python module with `tebak(t, x, sat, T)`; copy `model_awal.py` and beat it. `python latihan.py yourmodel` tells you
whether it does. A CPU is enough.

**Whole subnet on a local chain** (`uji_lokal.py`): runs [in public](https://github.com/PugarHuda/edar/actions/workflows/chain.yml) after every change of the rules, on the Subtensor image of
the main chain. The run of 31 December 2026 (log in `bukti-lokal.txt`): six rounds, three settled, three validators, 21 minutes. All validators had the same state
in every round. A copied commitment and a late one were rejected. A killed validator caught up and a new one took over the majority
state. The chain paid what the rules compute, on both mechanisms: the better model got all of `posisi` and 87% of `yakin` (the rest was
burned), a miner with the free model got nothing. In the run of a day before, the better model got nothing on `posisi`. The cause was the test: at 240
times the speed of life the yardstick saw orbits 10 hours fresher than the miners did. Now both get orbits of the same age. An earlier run with four satellites passed too
(`bukti-lokal-4-satelit.txt`).

Tests: `test_nilai.py` (rules and attacks), `test_langit.py` (truth and burns), `test_rantai.py` (validator state),
`test_segel.py` (the sealed forecast, and what strangers could put there), `test_gudang.py` (downloads from other validators), `test_ramal.py` (a source that hangs), `test_simpul.py` (an early and a fresher entry), `test_tabrakan.py` (collision math), `test_ekspor.py` (the file for TraCSS against its specification), `test_rapor.py`, `test_gps.py`, `test_realisme.py` (report card),
`test_hasil.py` (published results), `test_musim.py` (seasons; needs node), `test_awasi.py` (watchdog), `test_laser.py` (laser distances), `test_badai.py` (storms), `test_jujur.py` (learned uncertainty), `test_periksa.js` (checker, needs node), `test_skor.py` (two programs, one set of rules; needs node), `test_garansi.py`, `test_latihan.py`, `test_papan_model.py`, `test_status.py`, `uji_lokal.py` (whole subnet; `uji_lokal.py bayar` checks the split between two paid miners, log in `bukti-bayar.txt`).

| File | |
|---|---|
| `nilai.py` | rules: file format, score, pay |
| `langit.py` | where the satellites really were |
| `rantai.py` | rounds, validator state, weights |
| `segel.py` | the whole forecast in 605 characters, to seal it on chain |
| `simpul.py` | miner and validator |
| `ramal.py`, `model_awal.py`, `model.py` | forecast, starter model, better model |
| `tabrakan.py`, `ekspor.py`, `halaman.py` | close approaches, CCSDS export, demo page |
| `uji_nasa.py` | our chance of a hit against NASA's, on 53 real warnings |
| `biaya_salah.py` | what a wrong uncertainty costs an operator, in a simple model, and what it does to one real warning |
| `satelit_baru.py`, `jadwal.py` | test of five more satellites: precise enough, is there room to win, and do they help on the clock of the live rounds? |
| `rapor.py`, `gps.py`, `gps_esa.py`, `pusat.py`, `rapor.html` | daily report card on the stated uncertainty of Starlink and GPS forecasts, and of five GPS centres one by one |
| `realisme.py` | the test of stated uncertainty from NASA's handbook for operators (appendix I), on Starlink and on our own models; log in `bukti-nasa.txt` |
| `besok.py` | can the fault in Starlink's uncertainty be forecast? The daily numbers, and the condition under which a league for it is worth building |
| `periksa.html`, `periksa.js`, `contoh.py` | check of an operator's own files; example data. The page also makes fingerprints of forecasts, to publish before the outcome is known |
| `TESTED.md`, `deck.html` | what others tried and found; slides |
| `evm/`, `Dockerfile` | optional: a deposit behind a forecast, on the testnet EVM; practice and mining in a container |
| `hasil.py`, `papan.html`, `awasi.py` | published testnet results, the recheck, and the comparison with the chain |
| `skor.js`, `ronde.html` | the pay rules written a second time, in JavaScript, and a page that scores a round with them and compares the truth with ESA's own files |
| `status.py`, `status.html` | which sources can be reached, and every round, also the missed ones |
| `garansi.py` | the verdict behind a deposit, computed from the published rounds |
| `papan_model.py`, `model.html` | ranking of the open models |
| `liga.py`, `data/liga/` | live league: the open models forecast every round of the subnet before it starts, without a wallet |
| `laser.py` | the truth against laser distances measured from the ground |
| `badai.py` | the forecasts and their uncertainty in two solar storms |
| `mesin.py`, `data/mesin.json` | engine burns found in the public orbits, every eight hours |
| `koreksi.py`, `luar.py` | do the misses of some satellites correct the forecast of another? Also on five satellites outside the network; log in `bukti-koreksi.txt` |
| `jujur.py` | the miner learns its uncertainty from its own settled forecasts, and widens it in a storm; test in `bukti-jujur.txt` |
| `latihan.py`, `models/` | practice for miners; a pull request with a model is scored by GitHub |
| `tameng.py` | every defence switched off once, and the better model with one satellite or source left out; log in `bukti-tameng.txt` |
| `absen.py` | what a missed round costs, and why not more |
| `antre.py` | why more accounts in the same round bring nothing |
| `sasaran.py`, `sasaran.html` | picture of the stated uncertainty against where the satellites were |
| `periksa.ipynb` | the checks for judges, in Google Colab |
| `arena.py`, `arena/`, `cari_serangan.py` | try your own attack on the pay rules; random search for attacks |
| `dicoba.py` | two ideas that did not work: NOAA's density forecast, and a correction for Starlink |
| `hoki.py`, `keputusan.py` | how strict the 99% proof is; what a better forecast saves an operator |
| `kalibrasi.py`, `ringkas.py`, `banding_skor.py` | backtest, blind test, choice of the honesty score |

## Known gaps

- **Five satellites.** Five more are tested, but on the clock of our rounds they would not help yet, see `MAINNET.md`. TanDEM-X, next to TerraSAR-X, is left out: it fired its engine nearly every day of the week we checked. Forecasts are only scored where precise public orbits exist. Debris is screened with catalogue
  positions, which are off by about 1 km (measured on our own satellites; debris can be worse). Dead satellites are only partly listed.
- **Burns cannot be predicted**, so forecasts hold only while the engine is off. Pushes below 1 mm/s stay unnoticed.
- **Outages.** GFZ published nothing for about a day around 22 Nov 2026. Moments without data are left out. On 31 December 2026 GFZ [took its systems off the public
  network](https://www.gfz.de/) because of security risks and named no date of return. It is our source for GRACE-FO 1 and 2 and TerraSAR-X. Until it is back every round waits 48 hours, then the
  validators vote, and the round is judged by the two Sentinels. We have no second open source for the other three.
  On the rounds of December our better model would earn 0.11 for the position and 0.11 for honesty with the two Sentinels alone, against 0.09 and 0.17 with all five (`tameng.py`). Without the Sentinels it would earn nothing for the position.
- **`yakin` is the harder mechanism.** With one fixed table of sigmas the better model earned nothing there in November and 0.17 of the pot on
  average in December. The miner then learned its sigmas from its own settled forecasts (`jujur.py`): 0.23 in December, 0.20 since the yardstick states its correlation as well, with settings chosen on
  November only, and still nothing in November. We had seen the December errors before we had the idea, so the live testnet is the real test. The free
  model with learned sigmas still earns nothing.
- **What we expect of the testnet was written down before the first round was settled** (`janji.py`, `bukti-janji.txt`; the commit shows when): over the
  first 24 rounds our miner leads the free model by 0.32 to 0.54 on position, is first paid for it between round 6 and round 23, and ends with 0 to 0.24 of
  that pot and 0 to 0.47 of the honesty pot. `python janji.py cek` puts the live numbers next to it. A miss will be shown as a miss.
  **Added on 1 January, still before the first round was settled:** rounds 3 and 4 got no forecast, because GFZ could not be reached and our miner waited for it. With those two
  missed, the same calculation gives a lead of 0.27 to 0.50, the first pay for position at round 10 at the earliest (median 24) and 0 to 0.21 of that pot (`bukti-janji-putus.txt`). The first expectation stays as it was.
  If GFZ stays away the whole time and only the two Sentinels count, the lead is 0.46 to 0.69, the first pay for position comes at round 13 at the earliest (median 22) and the share of that pot is 0 to 0.34 (`bukti-janji-esa.txt`).
  The same day the rules changed once more, also before the first round was settled: the forecast may state how much its errors up and along the track belong together, and the yardstick
  does so. With that: honesty score -0.03 to 0.54, 0.00 to 0.31 of the honesty pot, position unchanged (`bukti-janji-baru.txt`).
  On 2 January, still before the first settled round, the proof behind the pay became stricter, after a test by Swift Bot Labs ([BREAK.md](BREAK.md)). Only the rows about pay move: with five satellites the first pay for the position comes at round 16 at the earliest (median: not within 24 rounds), with 0 to 0.43 of that pot and 0 to 0.38 of the honesty pot;
  with the two Sentinels alone at round 14 at the earliest (median 21), with 0 to 0.52 and 0 to 0.44 (`bukti-janji-kini.txt`, `bukti-janji-kini-esa.txt`). This is what we will be measured by.
  The same day our own miner got a small improvement that is not in that calculation: it learns from every lead time as soon as it has passed (`jujur.py`, last column of `bukti-badai.txt`).
- **A missed round was punished too hard, found on 31 December.** One miss in 24 rounds took about nine tenths of an honest miner's position pay, for two weeks.
  Now it costs about a third of the position pay, and who is missing in the newest round is not paid (`absen.py`, `bukti-absen.txt`). Changed before the first testnet round was settled.
- **Pay starts late.** On real data the better model was first paid for its position after 17 rounds in November and 16 in December (8 to 9 days). With the looser proof before 2 January it was 15 and 11.
- **The yardstick is computed by every validator.** Windows and Linux gave the same forecast to within a micrometre on ten real cases; the score is
  rounded to 3 decimals. If two validators still fall on different sides of a rounding step, the smaller one takes over the majority state.
- **Starlink is not scored.** On 23-24 Dec 2026 we compared the operator's own forecasts of 150 random Starlink satellites with its
  next two files (300 comparisons, 8 and 16 h ahead). The typical along-track error was 7-10 times smaller than the stated sigma
  suggests, the cross-track error 1.6-2.2 times larger (`bukti-starlink.txt`). The truth would come from the operator itself, so it does not touch the pay; the daily report card (`rapor.py`) continues the measurement.
- **A second claim we took back, on 2 January.** Here we used to say that one fixed factor per axis repairs most of Starlink's fault. That came from one day. Over ten days the factor
  along the track, 8 hours ahead, moved between 0.15 and 0.72. Narrowed with the factors known at the time, 53% of the next forecasts in the worst group missed by more than three sigmas,
  against 14% as stated (`besok.py`, [every day](https://pugarhuda.github.io/edar/rapor.html#besok)). So our checker only widens an uncertainty now, and never narrows it. Whether tomorrow's factor can be forecast at all
  is open: the condition that decides it was written down before the data exist.
- **Tried and dropped:** paying for a mix of forecasts (on real data the mix was worse than the best one alone), and space
  weather as a signal for the sigmas in the calm autumn (rank correlation at most 0.3). In storms it does help, see above. A *forecast* of the storm
  (NOAA, as issued at the time) did not help: honesty rose by 0.01 to 0.04 in January and fell in July, November and December
  (`prakiraan.py`, `bukti-prakiraan.txt`). NOAA's forecast of the air density itself made large storm misses of GRACE-FO smaller but typical ones about twice as large. And Starlink satellites can correct
  each other, but on most days by less than 15%, too little to sell (both: `dicoba.py`, `bukti-dicoba.txt`).
- **Why not CRPS for `yakin`?** We compared it on the November and December errors (`banding_skor.py`), after having seen them. Both catch
  a dishonest sigma. The log score separates a miner that claims a third of its true sigma more clearly (t = 10.5 and 9.9 against 7.2 and
  4.9), CRPS is stricter on sigmas that are too wide. Too sure is the dangerous side here, so we kept the log score. The logarithm of
  CRPS would even have rewarded being too sure.
- **What "proven at 99%" means.** Each look at the board has a 1% chance to call pure luck proven; until 31 Dec 2026 our formula gave 3.4% after six rounds, because
  it ignored that a spread seen in six rounds is itself a guess. The board is looked at every round, so over 60 rounds a miner without skill still has a 13.5% chance to be paid
  something at some point. What counts is how much: 200 such accounts together got 4.7% of the pot. A rule that is safe over a whole season exists, but it
  cut the position pay of the better model from 0.09 to 0.01, so we did not take it. Since 2 January the proof may use any number of newest rounds from 6 up; that is several chances, so the 1% is split by 7 (`hoki.py`, `bukti-hoki.txt`).
- **Seniority.** An early miner that has been overtaken keeps part of the other half of the pot, also when it improves only
  with ideas that others publish.
- `data/tabel*.npz` (Earth rotation, tides) end in February 2027. `buat_tabel.py` renews them from public
  files it lists; all validators have to switch to the new tables together, because burn detection uses them.
- **The local chain is a rehearsal.** It ran six rounds with real miners and real orbit files of November, 240 times faster than
  life and with an easier pay threshold (2 rounds, a reference 5 times wider), so it proves the machinery, not the models.
- No customer has been interviewed yet. The public testnet subnet (NetUID 823) was registered on 30 Dec 2026; until a round shows up on the
  [results page](https://pugarhuda.github.io/edar/papan.html), nothing has been settled there. All nodes on it are ours so far. They run on a home PC
  without a public address: outside miners can take part, because forecasts travel over the chain, and an outside validator gets the state from the published copy.
