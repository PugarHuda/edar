# Break Edar

Find a way to be paid without a better forecast, or to make honest validators disagree. These we tried ourselves:

| Attack | What stops it | Test |
|---|---|---|
| Copy another entry | It is sealed until the round; the file names its author | `test_nilai.py`, `uji_lokal.py` |
| Commit after seeing the others | Validators check when the chain opened it; lead times start later | `uji_lokal.py` |
| Hand in the free model | It is the yardstick; every validator computes it itself | `test_nilai.py`, `test_rantai.py` |
| Hand in the free model with better sigmas, learned from its misses | Earned nothing in December, also when it states the correlation of its misses: the yardstick states that too | `jujur.py` |
| Hold a good model back and release it in ten small steps | In one season on real errors: 0.09 of the position pot and 0.20 of the honesty pot, against 0.10 and 0.21 for the best of the ten steps alone in one account | `serangan.py` |
| Several accounts that start in the same round, for more places in the queue | Who registered first goes first; more accounts add nothing | `antre.py`, `test_rantai.py` |
| The same forecast in several accounts that start on different days, so that one of them misses the bad first rounds | The proof takes the best start day for every account by itself, so a second account adds exactly nothing | `test_nilai.py`, `python cari_serangan.py days`: 100 plans, 0 won |
| 20 clones of a good miner | Each is only paid for what it adds to the one before | `test_nilai.py` |
| Many random accounts hoping for luck | The lead must be proven at 99%. In a simulation 200 accounts got 4.7% together | `hoki.py`, `test_nilai.py` |
| Claim a huge or tiny sigma | The log score is best for the true sigma | `test_nilai.py` |
| Earn once, then stop | Who is missing in the newest round is not paid | `test_nilai.py`, `absen.py` |
| Skip the rounds you expect to lose | A missed round counts as 0.25 worse than the free model | `absen.py`; 160 random attacks that skip rounds, 0 won |
| Serve the file to some validators only, or from a server that hangs | Gone since 2 January: the whole forecast is on chain, validators download nothing from miners | `segel.py`, `test_rantai.py` |
| Seal junk, a broken entry or somebody else's entry | The entry names its author and round; what cannot be read does not count | `test_segel.py`, `test_rantai.py` |
| A hostile validator as file server for the state: wrong bytes, redirects, endless data, addresses in the home network | Size and time limits, hash check, no redirects, public addresses only | `test_gudang.py` |
| A lying minority validator | The state needs more than half of the validator stake; see the next table | `test_rantai.py` |

**And if a validator lies?** Anybody can run the watchdog `python awasi.py` and the recount `python hasil.py periksa`; GitHub runs both after every result.

| Lie | What happens |
|---|---|
| Signs another result than the others | It does not count without more than half of the stake, and the watchdog names the validator |
| Signs the right result, but pays somebody else | The watchdog compares the weights on chain with the pay that follows from the scores |
| Leaves out the forecast of a miner it does not like | The forecast stands on chain, whole and with its time. The watchdog names it, also when all validators leave it out |
| More than half of the stake signs wrong scores together | They win on chain. The recount from the public orbit files shows it to everybody |
| Gives a newcomer a false state | The newcomer only takes the state that the majority signed (its hash is on chain) |
| Reads the sealed forecasts early and tells a friend | It cannot: the key does not exist before the round |
| Says that ESA or GFZ is away when it is not | It takes more than half of the stake and two days of waiting, and the page names the round as judged without that source. The [live league](https://pugarhuda.github.io/edar/model.html) reads the same sources for every round, on GitHub: if it could read the source in those two days, the watchdog turns red (from round 35352000 on) |
| Does no work and copies the majority state | Results are sealed until the next round, so there is nothing on chain to copy in time. Who seals its own only after the others are open is named by the watchdog (a validator that was just restarted looks the same, so it is a note and not an alarm). Still open: a friend that passes the result on in private |

Played in `test_awasi.py`, `test_rantai.py` and `test_hasil.py`. At the moment both testnet validators are ours, so nobody has had a reason to lie yet. The idea for this table comes from [Last Ping](https://github.com/furkan3152/last-ping).

**What we publish is watched as well.** After every result GitHub compares our files with the chain (`awasi.py`). On 31 December we changed one digit of a published forecast on a
test branch: the watchdog [turned red](https://github.com/PugarHuda/edar/actions/runs/52900014010).

**In the browser:** [bend a real forecast and see the score](https://pugarhuda.github.io/edar/ronde.html#cheat), without installing anything.

**A whole season of each attack, on real data.** `python serangan.py` replays the 38 rounds of 2-21 December with the errors that two real models
made. Free models, 100 lucky accounts (five seasons), 20 clones, false sigmas, skipped rounds and skipped satellites earned 0 to 0.02 of the
pot. In four of five seasons the 100 lucky accounts cost the honest miner nothing, in one 0.01 and 0.04. Log: `bukti-serangan.txt`. It is one month and one pair of models, so not a proof.

**Is every defence needed?** `python tameng.py` switches one off at a time and plays the attack it is there for, on the same rounds (log: `bukti-tameng.txt`). Share of the emission for the position and for honesty:

| Switched off | Attack | Attacker earns, with the defence | without it | Honest miner, with it | without it |
|---|---|---|---|---|---|
| Proof at 99% | 100 accounts with the free model, hoping for luck | 0.00 and 0.00 | **0.35 and 0.20** | 0.09 and 0.17 | 0.46 and 0.32 |
| Pay only for what is better than the miners before | 20 clones of the good miner | 0.00 and 0.00 | **0.08 and 0.15** | 0.09 and 0.17 | 0.02 and 0.02 |
| The best start day for everybody | One half-way model in 8 accounts, a new one every two rounds | 0.04 and 0.10 | 0.02 and **0.12** | 0.02 and 0.06 | 0.00 and 0.04 |
| Pay only for who is there | A good model that stops after 15 rounds | 0.00 and 0.00 | 0.00 and 0.00 | 0.08 and 0.16 | 0.08 and 0.16 |
| A satellite left out costs something | Leave out the two hard ones | 0.00 and 0.00 | **0.01 and 0.08** | 0.08 and 0.16 | 0.04 and 0.08 |
| A missed round costs something | Hand in every second round | 0.00 and 0.00 | 0.00 and **0.03** | 0.08 and 0.16 | 0.08 and 0.11 |
| The free model runs along every round | Hand in the free model | 0.00 and 0.00 | 0.00 and 0.00 | 0.09 and 0.17 | 0.26 and 0.22 |

One account with the half-way model earns the same 0.04 and 0.10 as the eight; before, it earned 0.02 and 0.04, and the eight together took the difference.
"Pay only for who is there" and the last one stopped no attack here. The last one costs our own miner more than half of its pay for the position, because December was easier than the fixed table, and days that are easy for everybody are not skill. Proof at 99% is expensive as well: without it the honest miner
would earn more, and so would luck. The idea for this table comes from [Assay](https://github.com/AncungAulia/assay).

**Found and fixed so far**
- A copy of the starter model earned about 5% in the blind test and cut the total pay from 0.86 to 0.32. Now it earns nothing.
- With `--local`, any stranger could make a validator call devices in its home network. Now only its own address is allowed.
- A dishonest owner could hand in a bad yardstick, and the free model would have earned a little on easy days. Now the owner has no say in it.
- A miner could split the validators by serving its file to one of them at the last second (found 31 Dec, never seen in use). With no majority of
  stake on one side they would have disagreed for weeks. 100 hanging servers could keep an honest file out. Both were fixed the same day, and on 2 January the cause went too:
  miners no longer serve files, the forecast itself is sealed on chain.
- "Proven at 99%" was really 96.6% after six rounds (found 31 Dec). Now it is 99% at every number of rounds.
- Accounts that start in the same round were ordered by a lottery, one ticket per account. An owner with the same model as an honest miner got 50% of the pay with one
  account, 80% with four (found 31 Dec by [Loophole](https://github.com/mryavascann/loophole), which read the code; we get the same numbers in `antre.py`). Our own arena missed it because it always put the attacker first.
  Now the account that registered first goes first. The price: registering early is worth more.
- On 31 December and 1 January the GFZ server, our source for three of the five satellites, could not be reached. Our miner waited for one satellite after the other and
  came too late with all five. Now it asks for all at once and sends what it has (`test_ramal.py`). The validators rightly refused to settle without the data, but a long outage
  would have cost them the newer rounds too, on chain nodes that forget old blocks. Now they read every round on time and settle it when the source is back (`test_rantai.py`).
  A validator that has waited two days for a source now votes on chain that it is away. Once more than half of the validator stake says so, the round is judged without those
  satellites, by everybody in the same way (`rantai.py`; `uji_lokal.py putus` plays it on a local chain). Until then nothing is settled, and the weights stay as they were.
- The same outage showed that leaving out a satellite cost far more than leaving out a whole round: -2 against 0.25 below the free model. An honest miner that could not reach GFZ
  lost three of its five satellites that way. Now a satellite that is left out counts like a missed round. It opens no door: of 210 random attacks that leave out satellites 0 won
  (`cari_serangan.py 150 leave`). Changed on 1 January, before the first testnet round was settled.

- On 2 January the watchdog turned red on ourselves. We had added a field to the state of the validators, and the copy we published had that field, but the one signed on chain did not. The content was the
  same, the bytes were not. Now the signed bytes are published.

- **Accounts that start on different days.** We had listed this as open and small: 4 of 200 random attacks gained 0.02 to 0.035 of the pot. [Swift Bot Labs](TESTED.md) went at it on purpose and found
  that it was neither rare nor small: eight accounts with one half-way model took 0.12 of the honesty pot where one account got 0.04, and an honest newcomer fell from 0.15 to 0.04. 82 of their 96 plans won.
  An account was judged over all rounds since its first day, so the owner could start every other day and be paid for the day that turned out best. Now everybody gets the best start day, as they proposed.
  That is several chances to be lucky, so the 1% is split by 7, the smallest number that keeps it under 1% at every number of rounds. Of 100 plans and 200 random attacks with skill 0 win now (2 January, before the first round was settled).
  **The price:** the proof is harder. Alone, our better model earns 0.09 and 0.17 in the December season instead of 0.13 and 0.19, and its first pay for the position comes after 16 or 17 rounds instead of 11 to 15. In November it earns about 0.01 instead of 0.09 for the position.
  One that joins ten rounds late earns 0.08 instead of 0.04 for the position, but 0.13 instead of 0.18 for honesty.

**Known to be open**
- **A middling miner that was there first can hold back a better one.** The newcomer is only paid for what it is proven to add. In the December season an account half way between
  the free and our better model, ten rounds ahead, cuts the pay of the better one from 0.08 to 0.02 for the position and from 0.13 to 0.05 for honesty. The rule of 2 January made this worse when both start together
  (0.09 to 0.02, before 0.13 to 0.10), because the half-way miner can now prove its own lead sooner.
  Under the old rule we tried to let the best-of-today half move over on weaker proof. That raised it to 0.01 at most without opening a door, and with still weaker proof 20 lucky
  clones took up to 0.03 from the honest miner. So we left the rule as it is.
  We also tried a yardstick that rises: an open model half way to our better one replaces the free model. That removes the middling account, but the pot is measured from the
  yardstick, so in the same season the position pay of the better newcomer fell from 0.04 to 0. Dropped too.
  On 2 January we tried two more ways, each with its conditions written down before the first run (`tengah.py`, `bukti-tengah.txt`). First: a newcomer may also prove its step through the free model. In December
  the better miner then earned 0.05 instead of 0.02 for the position, but 20 noisy clones took 0.05. Second: the same, but not for near-copies of an older forecast. That stopped the clones and gave the better
  miner 0.06 instead of 0.02, but it missed our condition for a newcomer ten rounds late (0.027 gained, 0.03 asked), and 20 accounts as good, each with its own luck, took 0.05 of the honesty pot instead of 0.01.
  So the order of registration still counts, as [Swift Bot Labs](https://github.com/PugarHuda/edar/issues/1) also found: a half-way miner that registered first earns about twice as much as the better one next to it.
  That is a season of 38 rounds. Swift Bot Labs then pointed at the window of 28 rounds, and we measured it with our own code (`jendela.py`, `bukti-jendela.txt`) in seasons of 140 rounds drawn from the December ones.
  From round 70 on, the better miner earns 0.20 of the position pot and the half-way one 0.05, but honesty still goes the other way, 0.12 and 0.15. With 56 rounds the better miner gets 0.30 and 0.17, the half-way one 0.12 and 0.20.
  Drawing blocks of seven rounds in a row, because neighbouring rounds are alike, changes little. The price of 56 rounds: a miner whose model goes bad is still paid as much as 4 to 6 rounds of a full pot, against 1 now.
  All of it comes from one month of real errors, so we decide after the hackathon, with settled rounds.
  The pay rule is now locked until the end of the hackathon, unless somebody finds a hole.
- Whoever holds more than half of the validator stake decides the state, and can vote a source away. That is true for every subnet.
- Somebody who knows an engine burn in advance has no gain from it: those moments are dropped.

**Try it: the arena.** Write a file with one function that says, round by round, what each of your accounts hands in. It plays the season of
December against the real errors, in seconds, without a wallet:

    python arena.py arena/contoh.py          # an example: 100 accounts, losers are replaced by fresh ones

`python arena.py` lists the settings. Open a pull request that adds your file to `arena/`: GitHub plays it and shows the table on the page of the check.
If it wins, we fix the rule and name you here. There is no cash prize. The arena covers the pay rules (`nilai.py`); for holes in the validator, open an issue.
