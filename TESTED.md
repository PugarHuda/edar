# Tested by others

What people outside our team did with Edar, what they found, and what we changed. Things that found nothing are listed too. Our own attacks are in [BREAK.md](BREAK.md).

| Date | Who | What they did | What they found | What we changed |
|---|---|---|---|---|
| 31 Dec 2026 | [Loophole](https://github.com/mryavascann/loophole), testnet subnet 770, where miners race to find holes in pay rules | Rewrote our pay rule in their own words, got our published numbers, and let a search play 24,000 plans with 1 to 4 accounts | The search found nothing: the best plan earned 1.04 times one honest account. They call that a measure of how much they looked, not a proof | Nothing |
| 31 Dec 2026 | Loophole, reading the code by hand | Looked at how accounts are ordered that start in the same round | A hole. A lottery gave every account a ticket, so an owner with the same model as an honest miner got 50% of the pay with one account, 67% with two and 80% with four | Who registered first now goes first, as they proposed. We get the same numbers (`antre.py`); the case is a test in `test_rantai.py` |
| 2 Jan 2027 | [Swift Bot Labs](https://github.com/swiftbotlabs/incentive-ci), makers of Incentive CI, which plays honest and cheating miners through the pay code of a subnet | Took the point that we had listed as open, several accounts that start on different days, and tried 96 plans on purpose where we had used dice | A hole. 82 plans won. Eight accounts with one half-way model took 0.12 of the honesty pot where one account got 0.04, and an honest newcomer fell from 0.15 to 0.04 | Every account now gets its best start day by itself, as they proposed, with the 1% split by 7 (they tried 3 and 8). 0 of 100 plans win (`cari_serangan.py days`). They ran it again the same day: [0 of 96 plans, 0 of 191 new ones, 0 of 300 random attacks](https://github.com/PugarHuda/edar/issues/1), and added [their attack](arena/swiftbot_stagger.py) to our tests. It stays true that a half-way miner that registered first earns more than a better one. Honest miners pay for it with a later first pay, see [BREAK.md](BREAK.md) |

Want to be in this table? [Attack the pay rules](BREAK.md) with one Python file, [send a model](MINER.md), or [check your own orbit files](https://pugarhuda.github.io/edar/periksa.html).
We name you only if you say so.
