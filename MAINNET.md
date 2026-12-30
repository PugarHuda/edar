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
| 5. Mainnet | Steps 1-4 done, and the registration funded, for example through a Bitstarter crowdfund |

If step 3 or 4 fails, we do not register. The report card and the checker stay online for free; they cost nothing to run.

## Scaling
- **More satellites.** A satellite can only be scored where a precise orbit is published. An operator that shares its measured orbit can add its own:
  that is also the product. Starlink is left out because its only public reference is its own later files.
- **Five more satellites are ready to be added.** Four COSMIC-2 satellites (about 580 km up) and PAZ have public orbits every morning, without an
  account. Two arcs at the same moment differ by 4 to 6 cm; both come from the same centre, so that shows consistency, not the full error. On six
  days of December our better model missed by 24 to 33% less than the free one up to 12 h ahead, and by about the same at 24 h
  (`satelit_baru.py`, `bukti-satelit-baru.txt`). So there is something to win. The price is speed: files come once a day, so a round settles after
  about two days instead of 32 hours. We add them after the first rounds have settled. The general
  [terms of UCAR's data repositories](https://www.ucar.edu/terms-of-use/data) are CC BY 4.0, so commercial use with credit is allowed; before mainnet
  we ask UCAR to confirm that for these files.
- **GPS is a later candidate.** All 32 satellites have a public forecast and a public measured orbit a day later (`gps.py` already reads both). It is
  not scored yet: the forecasts are already good to centimetres, so we first have to check that there is room to win.
- **More miners.** 128 places. A forecast is about 3 KB, so the load on validators grows slowly.
- **More validators.** They need no trust in us: same public files, same rules, same state hash.
