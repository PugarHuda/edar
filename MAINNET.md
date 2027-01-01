# From testnet to mainnet

## What it costs and what it brings in
Read from the main chain on 30 Dec 2026 (block 9,833,943). Prices are list prices: selling moves them, and they change every day.

| | A subnet at the 10th percentile of alpha price | A median subnet |
|---|---|---|
| Registering a subnet, paid once | 240 TAO | 240 TAO |
| Miners together, at most (41%) | 4.5 TAO a day | 10.5 TAO a day |
| Owner share (18%) | 2.0 TAO a day | 4.6 TAO a day |
| Days until the owner share has paid for the registration | 121 | 52 |

(7,200 alpha a day x share x alpha price; prices 0.00153 and 0.00355 TAO.) A new subnet may well stay below the 10th percentile. We burn what nobody
has proven, so miners get less than the maximum: in the first ten days probably nothing.

**What it costs to run.** Miners need a CPU and a few minutes per round. Validators download public orbit files and compute scores: no GPU, no
paid data. So a small subnet can keep going on little money, and the emission is a prize for better forecasts rather than a refund of costs.

**Beyond emissions.** Revenue has to come from operators or insurers: private reports, and forecasts with tested uncertainty. No price has been
tested and nobody has agreed to pay, so we give no forecast of revenue. Part of it would buy the subnet token.

## Steps, each with a condition
| Step | Go on only if |
|---|---|
| 1. Testnet, now | 28 rounds in a row settled, all validators in the same state |
| 2. Outside miners | At least 3 that are not ours, and one of them beats our better model or finds a hole in the rules |
| 3. Users | 5 conversations with operators, insurers or researchers, and 2 that check their own files with the tool |
| 4. Paid pilot | 1 operator or insurer that pays anything at all for a report |
| 5. Mainnet | Steps 1-4 done, and the registration funded, for example through a crowdloan (below) or a Bitstarter crowdfund |

If step 3 or 4 fails, we do not register. The report card and the checker stay online for free; they cost nothing to run.

### Paying for the registration with a crowdloan
Bittensor can do this itself: `btcli tx create-crowdloan` collects the registration cost, and when the goal is reached it registers a leased subnet (`register-leased-network`).
We would run the subnet; the backers receive a fixed share of the **owner's** emission (not of the miners' part) until a block that is fixed at the start. After it
`terminate-lease` hands the subnet to us. If the goal is not reached, the money can be refunded.

What half of the owner share for the backers would mean, at the prices above: 1.0 TAO a day at the 10th percentile, so 240 days until 240 TAO are back; 2.3 TAO a day for a median subnet, 104 days.
Both can turn out worse, and the alpha price can fall to nothing. We would show backers this table and the steps above. No crowdloan is open, and we have not asked anybody for money.

## Scaling
- **More satellites.** A satellite can only be scored where a precise orbit is published. An operator that shares its measured orbit can add its own:
  that is also the product. Starlink is left out because its only public reference is its own later files.
- **Five more satellites are tested, and not added.** Four COSMIC-2 satellites (about 580 km up) and PAZ have public orbits every morning, without an account; two arcs at the
  same moment differ by 4 to 6 cm (`satelit_baru.py`). Our first test started from data 5 hours old, and there our better model missed by 24 to 33% less up to 12 h ahead. But our rounds
  start at 03:05 and 15:05 UTC and the files come out around 05:00, so on the live clock the data are 27 or 15 hours old. We measured that on the 38 rounds of the blind test
  (`jadwal.py`, `bukti-jadwal.txt`): the better model still wins, with an 18 to 30% smaller typical miss at every lead time, but a round with ten satellites proves it no faster than one with five
  (t = 2.5 after ten rounds for both), and the average gain, which sets the pay, falls from 0.56 to 0.37. Rounds would also settle after two days instead of 32 hours. So more satellites
  help only if their orbits come out quickly, or if the rounds start just after the files. The general
  [terms of UCAR's data repositories](https://www.ucar.edu/terms-of-use/data) are CC BY 4.0, so commercial use with credit is allowed.
- **A spare source of truth.** Three of the five satellites depend on one server (GFZ), which went silent on 31 December. We looked for a second public source for the same satellites and found none without
  an account. Sentinel-3A/B and Sentinel-6 would be independent of GFZ: their quick orbits appear in the Copernicus Data Space within about half an hour. Downloading them needs a free account
  for every validator and miner, so they are not in the rules. Until then a source that stays away is [voted away](DETAILS.md#a-round), and the round counts with the rest.
- **GPS is a later candidate.** All 32 satellites have a public forecast and a public measured orbit a day later (`gps.py` already reads both). It is
  not scored yet: the forecasts are already good to centimetres, so we first have to check that there is room to win.
- **More miners.** 128 places. A forecast is 605 characters on chain, and validators download nothing from miners, so more miners hardly cost them anything.
- **Room on chain.** One sealed entry holds about six satellites. More would be spread over several entries: an account has room for about three per epoch.
- **More validators.** They need no trust in us: same public files, same rules, same state hash.
