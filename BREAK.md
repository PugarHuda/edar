# Break Edar

Find a way to be paid without a better forecast, or to make honest validators disagree. These we tried ourselves:

| Attack | What stops it | Test |
|---|---|---|
| Copy another entry | It is sealed until the round; the file names its author | `test_nilai.py`, `uji_lokal.py` |
| Commit after seeing the others | Validators check when the chain opened it; lead times start later | `uji_lokal.py` |
| Hand in the free model | It is the yardstick, handed in by the owner without pay | `test_nilai.py` |
| 20 clones of a good miner | Each is only paid for what it adds to the one before | `test_nilai.py` |
| Many random accounts hoping for luck | The lead must be proven at 99%. In a simulation 200 accounts got about 4% together | one account: `test_nilai.py`; the 200 were a separate simulation |
| Claim a huge or tiny sigma | The log score is best for the true sigma | `test_nilai.py` |
| Earn once, then stop | A missed round scores -1 | `test_nilai.py` |
| A hostile file server: wrong bytes, redirects, endless data, addresses in the home network | Size and time limits, hash check, no redirects, public addresses only | `test_gudang.py` |
| A lying minority validator | The state needs more than half of the validator stake | `test_rantai.py` |

**Found and fixed so far**
- A copy of the starter model earned about 5% in the blind test and cut the total pay from 0.86 to 0.32. Now it earns nothing.
- With `--local`, any stranger could make a validator call devices in its home network. Now only its own address is allowed.

**Known to be open**
- Whoever holds more than half of the validator stake decides the state. That is true for every subnet.
- A dishonest owner could hand in a bad yardstick. The fixed reference still holds then, but on easy days the free model could earn a little.
- Somebody who knows an engine burn in advance has no gain from it: those moments are dropped.

**Try it.** The rules are one file without network or chain, `nilai.py`. `test_nilai.py` shows how to play a whole season in a few lines.
Open an issue with a failing test. We will name you here. There is no cash prize.
