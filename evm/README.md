# A deposit behind a forecast

`src/Warranty.sol`: whoever sells forecasts puts TAO behind a written promise, for example "over 30 days the true error is at most 1.2 times the uncertainty we state".
Two of three judges decide after the period. Promise broken: the buyer gets the deposit. Promise kept, or no two judges agree in time: the seller gets it back.
The sha256 of the promise is on chain. A miner can use it as collateral, but the subnet does not ask for it and the pay rules do not look at it: skill is proven with
scores, not with money.

**The judges are trusted.** A contract cannot see satellites. What the judges decide on is public, so a wrong vote can be shown, but not undone.

On the Bittensor **testnet** EVM (chain 945): `0xFBF07bd5C54Db1703CfD1A3AF5a6089Da8a369Dd`. We played one deposit of 0.05 test TAO to the end there: opened
(`0xb57ec0f04daece0f8c55721950189bb806d4d812cf804c19474d55d204c8eee4`), two votes for "broken", and the buyer took it out
(`0x532643c032f031221e6c2ffc93f0ee576d0e614d08b4f3310fd8935d57bb7186`). All keys were ours, the three judges too. No audit, no real money, no customer yet.

    forge test        # 7 tests: who may vote and when, silent judges, two deposits side by side, a buyer that tries to be paid twice
