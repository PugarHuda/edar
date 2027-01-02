"""Would a longer window pay the better miner more?  python jendela.py   (a few minutes; log in bukti-jendela.txt)
Swift Bot Labs asked this on 2 January 2027 (issue #1): with 56 rounds instead of 28 a better miner earns more next to a half-way miner that registered first.
Here the same question with our own code. Long seasons are drawn from the December rounds of the blind test, once round by round and once in blocks of 7 rounds in a row, because neighbouring
rounds are alike. The longer window gets its own stricter proof, so that luck stays under 1%. And we look at the price: how long a miner is still paid after its model has gone bad.
The rule is locked until the end of the hackathon; this is the record for afterwards."""
import zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.stats import t as student
import nilai as N, serangan as S

LONG, EVERY, SEEDS = 140, 4, 16                     # rounds in a season, pay is looked at every 4th round, seasons
table = lambda w, split: {n: float(student.ppf(1 - .01 / split, n - 1)) for n in range(2, w + 1)}

def lucky(w, split, n=150000, seed=3):
    """Share of miners exactly as good as the yardstick whose lead counts as proven with a full window"""
    T = table(w, split); x = np.random.default_rng(seed).normal(size=(n, w)); ok = np.zeros(n, bool); s = x[:, ::-1].cumsum(1); q = (x[:, ::-1]**2).cumsum(1)
    for m in range(N.MIN_N, w + 1): a = s[:, m - 1] / m; ok |= a > T[m] * np.sqrt((q[:, m - 1] - m * a * a) / (m - 1) / m)
    return ok.mean()

def draw(seed, block, n):
    g = np.random.default_rng(seed); out = []
    while len(out) < LONG: a = g.integers(n - block + 1); out += range(a, a + block)
    return out[:LONG]

def one(job):
    (w, split), block, case, seed = job; N.WINDOW = w; N.T99 = table(w, split); B = N.Board(); days = [t for t in S.ROUNDS if S.DATA[t]]; play = {m: S.miner(m) for m in (0., .5, 1.)}; pay = {'x': [], 'good': []}
    score = {(m, t): play[m](0, t) for m in play for t in days}
    who = {'alone': {'good': 0}, 'first': {'x': 0, 'good': 1}, 'bad': {'good': 0}}[case]
    for k, d in enumerate(draw(seed, block, len(days))):
        m = {'x': .5, 'good': 0. if case == 'bad' and k >= 70 else 1.}
        B.add(k, {h: score[m[h], days[d]] for h, a in who.items() if k >= a}, {h: f'{zlib.crc32(h.encode()):08x}' for h in who}, None, score[0., days[d]])
        if k >= 70 and k % EVERY == 0: q = [B.pay(l) for l in N.LANES]; [pay[h].append([p.get(h, 0.) for p in q]) for h in pay]
    g, x = (np.array(pay[h]) for h in ('good', 'x')); return [*g.mean(0), *x.mean(0)] if case != 'bad' else [*(g.sum(0) * EVERY), 0, 0]

if __name__ == '__main__':
    rules = []
    for w in (28, 56): split = next(s for s in range(1, 40) if lucky(w, s) < .01); rules.append((w, split)); print(f'{w} rounds: the 1% has to be split by {split}; lucky ones {lucky(w, split):.2%}', flush=True)
    assert rules[0] == (28, 7) and all(abs(table(28, 7)[n] - c) < .001 for n, c in N.T99.items()), 'the first row must be the rule in use'
    jobs = [(r, b, c, s) for b in (1, 7) for c in ('alone', 'first', 'bad') for r in rules for s in range(SEEDS)]
    with ProcessPoolExecutor(3) as ex: out = np.array(list(ex.map(one, jobs, chunksize=4))).reshape(2, 3, 2, SEEDS, 4)
    print(f'\nshare of the pot, position and honesty, rounds 70 to {LONG} of {SEEDS} seasons (+- is the error of the mean)')
    for i, b in enumerate(('drawn round by round', 'drawn in blocks of 7 rounds')):
        for j, c in enumerate(('the better miner alone', 'a half-way miner registered first')):
            for k, (w, _) in enumerate(rules):
                m, e = out[i, j, k].mean(0), out[i, j, k].std(0, ddof=1) / SEEDS**.5
                print(f'{b:28}{c:40}{w} rounds   better {m[0]:.3f} +-{e[0]:.3f}  {m[1]:.3f} +-{e[1]:.3f}   half-way {m[2]:.3f}  {m[3]:.3f}')
        for k, (w, _) in enumerate(rules): m = out[i, 2, k].mean(0); print(f'{b:28}{"its model goes bad: pay after that":40}{w} rounds   as much as {m[0]:.1f} and {m[1]:.1f} rounds of a full pot')
