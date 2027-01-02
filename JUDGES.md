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

**See one forecast from seal to pay:** [an example with real numbers](README.md#one-forecast-from-seal-to-pay), then [score a whole round in your browser](https://pugarhuda.github.io/edar/ronde.html).
That page has the rules written a second time, in another language, and compares the positions with ESA's own files.

**Outsiders:** [two teams tested the pay rule, each found a hole, and both were fixed the same day](TESTED.md). [One tells the same story in its own README](https://github.com/mryavascann/loophole#five-teams-changed-their-rule-after-our-check);
the other ran its attacks again on the fixed rule, 0 of 96 plans won, and [added its attack to our tests](https://github.com/PugarHuda/edar/pull/2).

**Two minutes, no reading:** [how sure would you be?](https://pugarhuda.github.io/edar/tebak.html) Ten real cases against our model. Or [one picture](https://pugarhuda.github.io/edar/sasaran.html#storm): where the satellites really were, against what the forecast promised.

**Would we pass our own test?** [Not everywhere](DETAILS.md#is-our-own-uncertainty-honest). And [two claims we took back](DETAILS.md#known-gaps) after testing them on new data. **Slides:** [eight of them](https://pugarhuda.github.io/edar/deck.html).

## What is not there yet
- **No testnet round is settled yet.** GFZ, our source for three of the five satellites, [went off the public network](https://www.gfz.de/) on 31 December. Rounds then wait 48 hours and are judged by the two Sentinels, after a vote of the validators.
  [What we expect of the first 24 rounds](bukti-janji-kini-esa.txt) was written down before any result; [older versions and why they changed](DETAILS.md#known-gaps). A miss will be shown as a miss.
- **No operator has agreed to pay,** and no price has been tested.
- **The miner and both validators on testnet are ours.** A miner by somebody else is welcome: [MINER.md](MINER.md).
- **In the first weeks, a half-way miner that registered first earns more than a better one.** In longer simulated seasons the better one overtakes it for the position, not for honesty. We tried four ways around it; none passed the conditions we had written down first ([BREAK.md](BREAK.md)).
- **Five satellites.** Five more were measured and would not help at our round length yet.
