# Break Edar

Find a way to be paid without a better forecast, or to make honest validators disagree. These we tried ourselves:

| Attack | What stops it | Test |
|---|---|---|
| Copy another entry | It is sealed until the round; the file names its author | `test_nilai.py`, `uji_lokal.py` |
| Commit after seeing the others | Validators check when the chain opened it; lead times start later | `uji_lokal.py` |
| Hand in the free model | It is the yardstick; every validator computes it itself | `test_nilai.py`, `test_rantai.py` |
| Hand in the free model with better sigmas, learned from its misses | Earned nothing in December, also when it states the correlation of its misses: the yardstick states that too | `jujur.py` |
| Hold a good model back and release it in ten small steps | In one season on real errors: 0.10 to 0.13 of the pot, against 0.13 to 0.19 for one account | `serangan.py` |
| Several accounts that start in the same round, for more places in the queue | Who registered first goes first; more accounts add nothing | `antre.py`, `test_rantai.py` |
| 20 clones of a good miner | Each is only paid for what it adds to the one before | `test_nilai.py` |
| Many random accounts hoping for luck | The lead must be proven at 99%. In a simulation 200 accounts got 3.8% together | `hoki.py`, `test_nilai.py` |
| Claim a huge or tiny sigma | The log score is best for the true sigma | `test_nilai.py` |
| Earn once, then stop | Who is missing in the newest round is not paid | `test_nilai.py`, `absen.py` |
| Skip the rounds you expect to lose | A missed round counts as 0.25 worse than the free model | `absen.py`; 160 random attacks that skip rounds, 0 won |
| A hostile file server: wrong bytes, redirects, endless data, addresses in the home network | Size and time limits, hash check, no redirects, public addresses only | `test_gudang.py` |
| Serve the file to some validators only, at the last second, so that they disagree | In the second half of the hand-in time only validators are asked, so a late file still spreads | `test_rantai.py` |
| 100 accounts with servers that hang, to keep others out or to stall a new validator | One download slot for every uid; a new validator asks the other validators first | `test_rantai.py` |
| A lying minority validator | The state needs more than half of the validator stake | `test_rantai.py` |

**What we publish is watched as well.** After every result GitHub compares our files with the chain (`awasi.py`). On 31 December we changed one digit of a published forecast on a
test branch: the watchdog [turned red](https://github.com/PugarHuda/edar/actions/runs/52900014010).

**A whole season of each attack, on real data.** `python serangan.py` replays the 38 rounds of 2-21 December with the errors that two real models
made. Free models, 100 lucky accounts (five seasons), 20 clones, false sigmas, skipped rounds and skipped satellites earned 0 to 0.01 of the
pot, and cost the honest miner at most 0.01 of it. Log: `bukti-serangan.txt`. It is one month and one pair of models, so not a proof.

**Found and fixed so far**
- A copy of the starter model earned about 5% in the blind test and cut the total pay from 0.86 to 0.32. Now it earns nothing.
- With `--local`, any stranger could make a validator call devices in its home network. Now only its own address is allowed.
- A dishonest owner could hand in a bad yardstick, and the free model would have earned a little on easy days. Now the owner has no say in it.
- A miner could split the validators by serving its file to one of them at the last second (found 31 Dec, never seen in use). With no majority of
  stake on one side they would have disagreed for weeks. 100 hanging servers could keep an honest file out. Both have a test that failed before.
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

**Known to be open**
- **Staggered accounts pay a little for real skill.** We let dice invent attacks (`cari_serangan.py`, log in `bukti-arena.txt`). 100 without skill earned exactly 0. Of 200 that
  owned a part of our better model, 4 earned 0.02 to 0.035 of the pot more than one honest account would, mostly by starting accounts on different days, so that bad first rounds are left behind.
- **A middling miner that was there first can hold back a better one.** The newcomer is only paid for what it is proven to add. In the December season an account half way between
  the free and our better model, ten rounds ahead, cut the position pay of the better one from 0.04 to under 0.01 for the rest of the season.
  We tried to let the best-of-today half move over on weaker proof. That raised it to 0.01 at most without opening a door, and with still weaker proof 20 lucky
  clones took up to 0.03 from the honest miner. So we left the rule as it is.
  We also tried a yardstick that rises: an open model half way to our better one replaces the free model. That removes the middling account, but the pot is measured from the
  yardstick, so in the same season the position pay of the better newcomer fell from 0.04 to 0. Dropped too.
- A *validator* that serves a late file to only some of the others can still split them, as long as neither side holds more than half of the stake.
- Whoever holds more than half of the validator stake decides the state, and can vote a source away. That is true for every subnet.
- Somebody who knows an engine burn in advance has no gain from it: those moments are dropped.

**Try it: the arena.** Write a file with one function that says, round by round, what each of your accounts hands in. It plays the season of
December against the real errors, in seconds, without a wallet:

    python arena.py arena/contoh.py          # an example: 100 accounts, losers are replaced by fresh ones

`python arena.py` lists the settings. Open a pull request that adds your file to `arena/`: GitHub plays it and shows the table on the page of the check.
If it wins, we fix the rule and name you here. There is no cash prize. The arena covers the pay rules (`nilai.py`); for holes in the validator, open an issue.
