# A deposit behind a forecast

`src/Warranty.sol`: whoever sells forecasts puts TAO behind a written promise, for example "over 30 days the true error is at most 1.2 times the uncertainty we state".
Two of three judges decide after the period. Promise broken: the buyer gets the deposit. Promise kept, or no two judges agree in time: the seller gets it back.
The sha256 of the promise is on chain. A miner can use it as collateral, but the subnet does not ask for it and the pay rules do not look at it: skill is proven with
scores, not with money.

**The judges are trusted.** A contract cannot see satellites. What the judges decide on is public, so a wrong vote can be shown, but not undone.

On the Bittensor **testnet** EVM (chain 945): `0xFBF07bd5C54Db1703CfD1A3AF5a6089Da8a369Dd`. We played one deposit of 0.05 test TAO to the end there: opened
(`0xb57ec0f04daece0f8c55721950189bb806d4d812cf804c19474d55d204c8eee4`), two votes for "broken", and the buyer took it out
(`0x532643c032f031221e6c2ffc93f0ee576d0e614d08b4f3310fd8935d57bb7186`). All keys were ours, the three judges too. No audit, no real money, no customer yet.

## What the judges vote on
`python garansi.py TERMS.json` turns the promise into a sum: it prints the exact text, its sha256 (the `terms` on chain) and the verdict, from the
published rounds of the subnet. Everybody can run it, so a judge that votes otherwise can be shown. A missing forecast counts against the miner, and the promise
also limits how large the stated uncertainty may be; otherwise stating kilometres would keep every promise. The deposit we played used a free text, before this existed.

## Our own audit
Done by us, on 1 January 2027. That is no substitute for an outside audit, and no real money should go in before one.

| Question | Answer |
|---|---|
| Can money be paid twice, or get lost? | Balances are set to zero before paying; `testFuzz_money_is_conserved` plays random orders of votes, expiries and withdrawals |
| Can one party block the other's money? | No: everybody withdraws for themselves. A buyer contract that cannot receive TAO only blocks its own share |
| Silent or divided judges? | One vote each way, or silence, sends the deposit back to the seller. So a seller who gets two judges to stay silent keeps it: choose judges who lose something by that |
| Two dishonest judges? | They decide. The contract cannot prevent it, and there is no appeal |
| A judge loses the key? | Judges cannot be replaced; a new contract is needed |
| A deposit with an end date far away? | The money stays locked until two judges agree or the date comes. The seller chooses the date, there is no limit |
| A vote before the rounds are settled? | `from` must lie after the last round settles, about 32 hours after it starts; the contract does not check this |
| Owner keys, upgrades, other tokens? | None |

    forge test        # 8 tests: who may vote and when, silent judges, two deposits side by side, a buyer that tries to be paid twice, and money that is never lost in any order of calls
