# Edar in three minutes, for judges

Track 1. Miners predict where five real satellites will be and how sure they are. Public orbits, published later by others, decide who was right.
Every line below has one claim, what stands behind it, and what is still missing.

**No installation:** [run the checks in Google Colab](https://colab.research.google.com/github/PugarHuda/edar/blob/main/periksa.ipynb) (free Google account; about three minutes).

| Criterion | Our case in one line | Proof | Still missing |
|---|---|---|---|
| Incentive design, 30 | Only a lead over the free model that is proven at 99% is paid. The rest is burned. | [What people can try, and what it earned](BREAK.md). Attack it yourself with four lines of Python: `python arena.py arena/contoh.py`. [Every defence switched off once](BREAK.md) | Seasons are played on old rounds; no stranger has been paid on testnet |
| Technical execution, 25 | The subnet runs on testnet (NetUID 823), and a watchdog on GitHub scores every settled round again from public files. | [Live results](https://pugarhuda.github.io/edar/papan.html), [watchdog](https://github.com/PugarHuda/edar/actions/workflows/awasi.yml), [six rounds with six processes on a local chain](https://github.com/PugarHuda/edar/actions/workflows/chain.yml) | Settled rounds: see the results page. All nodes are ours |
| Market, 15 | Published uncertainty is often wrong. In 57 GPS forecasts of December 2026 the true error was 2.3 to 3.2 times the stated one. Of five GPS centres, one by one, only one states an accuracy that clearly fits. Of 20 real warnings published by NASA, 7 disappear when the uncertainty is stated half as large as it is. | [Daily report card](https://pugarhuda.github.io/edar/rapor.html), [what a wrong uncertainty costs in manoeuvres](DETAILS.md#what-it-is-worth-to-an-operator), [who needs a referee](DETAILS.md#who-needs-a-referee) | No operator has been interviewed or has agreed to pay |
| Bittensor fit, 10 | Nobody can look up tomorrow's air drag, so the task stays open. Whole forecasts are sealed on chain before the satellites get there, so a miner needs no server and no open port. | [Chain features we use](DETAILS.md#bittensor-primitives) | A validator run by somebody else |
| Scalability, 10 | A CPU is enough for miners and validators, all data is free, and validators download nothing from miners. | [Costs, and what limits the number of satellites](MAINNET.md) | More satellites than five; three of them depend on one source, which is away |
| Go to market, 10 | Operators can check their own forecasts today, in the browser, and get the next one back, widened where it was too narrow; the files do not leave their computer. | [The checker](https://pugarhuda.github.io/edar/periksa.html), [steps, each with a condition to stop](MAINNET.md#steps-each-with-a-condition) | A first user we can name |

**Do not trust our program:** [score a round in your browser](https://pugarhuda.github.io/edar/ronde.html) with the same rules written a second time, and compare the positions with ESA's own files. Random forecasts, broken files and whole seasons give the same numbers in both (`test_skor.py`). [Status](https://pugarhuda.github.io/edar/status.html) shows every round, also the missed ones.

**Outsiders:** [two teams tested the pay rule, each found a hole, and both were fixed the same day](TESTED.md), and [the same story in its own README](https://github.com/mryavascann/loophole#four-teams-changed-their-rule-after-our-check). **Slides:** [eight of them](https://pugarhuda.github.io/edar/deck.html).

**Two claims we took back.** Our checker used to narrow an uncertainty that was too wide. [We tested that on Starlink's next files](https://pugarhuda.github.io/edar/rapor.html#besok) and on a day that changed, more than half of the errors were larger than three sigmas. So now it only widens. And the misses of some satellites correct the forecast of others, [by about half inside the network](DETAILS.md#can-one-satellite-correct-another). On 2 January we tried the same rule on five satellites outside it, and it failed. Both are shown.

**No wallet needed:** open models forecast every round before it starts, in a [live league](https://pugarhuda.github.io/edar/model.html) run by GitHub.

**Would we pass our own test?** [Not everywhere](DETAILS.md#is-our-own-uncertainty-honest). We ran the test from NASA's handbook for operators on ourselves and show the result.

**Two minutes, no reading:** [how sure would you be?](https://pugarhuda.github.io/edar/tebak.html) Ten real cases against our model show why a stated uncertainty is worth paying for.

**One picture:** [where the satellites really were, against what the forecast promised](https://pugarhuda.github.io/edar/sasaran.html#storm), in calm weeks and in two solar storms.

## What is not there yet
- No operator has agreed to pay, and no price has been tested.
- The miner and both validators on testnet are ours. A miner by somebody else is welcome: [MINER.md](MINER.md).
- Five satellites. Five more were measured and would not help at our round length yet.
- No testnet round is settled yet: GFZ, our source for three of the five satellites, has been unreachable since 31 December: it [took its systems off the public network](https://www.gfz.de/) because of security risks. Rounds then wait 48 hours and are judged by the two Sentinels, after a vote of the validators. What we expect was [written down before](bukti-janji.txt), [again with the two rounds we missed](bukti-janji-putus.txt), [under the rules of 1 January](bukti-janji-baru.txt), and with the stricter proof of 2 January, [for five satellites](bukti-janji-kini.txt) and [for the case that GFZ stays away](bukti-janji-kini-esa.txt), all before any result. A miss will be shown as a miss.
- More in [Known gaps](DETAILS.md#known-gaps).
