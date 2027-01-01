"""Attacks on the pay rules, played on the real errors of the blind test (2-21 Dec 2026, 38 rounds). python serangan.py
Every line is one season. `attacker` is what all accounts of the attacker earn together, `honest` what the honest better model earns, `alone`
what it earns in the same season without the attacker; all as a share of the emission of a mechanism, averaged over all rounds from the sixth on. Errors come from data/buta.jsonl; an account that
mixes two models gets the mix of their errors, which is exact because a mix of positions has the mix of errors."""
import json, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import nilai as N
from nilai import LANES
R = [json.loads(l) for l in open('data/buta.jsonl')]; ROUNDS = sorted({r['t0'] for r in R}); SG = json.load(open('data/sigma_model.json')); I = range(len(N.HOURS))
DATA = {t: [(r['sat'], i, np.array(r['awal'][i]), np.array(r['serius'][i])) for r in R if r['t0'] == t and 'serius' in r for i in I if r['awal'][i] and r['serius'][i]] for t in ROUNDS}
FREE, GOOD = 0., 1.
def sig(w, s, i): return (1 - w) * np.array(N.REF[s][i]) + w * np.array(SG[s][i])

def miner(w=GOOD, size=1., noise=0., skip=lambda k: False, leave=(), seed=0, luck=0.):
    """w: 0 the free model, 1 our better model, between: a mix. size: factor on the stated sigma. noise: independent error, as part of REF.
    luck: random part of the score of a whole round, shared by all moments. skip: rounds not handed in. leave: satellites left out"""
    g = np.random.default_rng(seed)
    def play(k, t):
        if skip(k): return None
        z = luck * g.normal(); q = []
        for s, i, a, b in DATA[t]:
            ref = np.array(N.REF[s][i])
            if s in leave: x = N.item(a, ref, ref); q.append({l: x[l] - N.MISS for l in LANES}); continue
            q.append(N.item((1 - w) * a + w * b + noise * ref * g.normal(size=3), size * sig(w, s, i), ref))
        return {l: sum(x[l] for x in q) / len(q) + z for l in LANES}
    return play

def season(players, start={}):
    """{account: pay per lane, averaged from round 6 on}. players: {account: miner}; `owner` stands for the yardstick, the free model"""
    B = N.Board(); pay = {}; n = 0; players = {**players, 'owner': miner(FREE)}
    for k, t in enumerate(ROUNDS):
        if not DATA[t]: continue
        s = {h: x for h, p in players.items() if k >= start.get(h, 0) and (x := p(k, t))}
        B.add(k, s, {h: f'{zlib.crc32(h.encode()):08x}' for h in s}, 'owner')
        if len(B.rounds) >= N.MIN_N:
            n += 1
            for j, l in enumerate(LANES):
                for h, x in B.pay(l).items(): pay.setdefault(h, [0, 0])[j] += x
    return {h: [x / n for x in v] for h, v in pay.items()}

def total(p, mine): return [sum(v[j] for h, v in p.items() if mine(h)) for j in (0, 1)]

ATT = lambda h: h.startswith('x')
HON = lambda h: not ATT(h)
def cases():
    good = {'good': miner(seed=1)}; late = lambda n, k=5: {f'x{i}': k for i in range(n)}
    yield 'nobody attacks', good, {}
    yield 'hand in the free model', {**good, 'x': miner(FREE)}, {}
    yield 'the free model, first in the queue, 20 accounts', {**{f'x{i}': miner(FREE, noise=.02, seed=i) for i in range(20)}, 'good': good['good']}, {'good': 5}
    for k in range(5): yield f'100 accounts: free model plus luck, season {k + 1}', {**good, **{f'x{i}': miner(FREE, luck=.3, seed=i + 100 * k) for i in range(100)}}, {}
    yield '20 clones of the good miner, 5 rounds later', {**good, **{f'x{i}': miner(noise=.02, seed=i + 9) for i in range(20)}}, late(20)
    yield 'claim a third of the true sigma', {**good, 'x': miner(size=1 / 3)}, late(1, 0) | {'good': 0}
    yield 'claim three times the true sigma', {**good, 'x': miner(size=3)}, {}
    yield 'hand in only every second round', {**good, 'x': miner(skip=lambda k: k % 2)}, {}
    yield 'leave out GRACE-FO, the hard satellites', {**good, 'x': miner(leave=('GF1', 'GF2'))}, {}
    yield 'hold the good model back: 10 accounts, each a bit better, against the same model in one account', {**good, **{f'x{i}': miner(i / 10, seed=i) for i in range(1, 11)}}, {'good': 10}
    yield 'one account with that model, for comparison', {**good, 'x': miner(seed=3)}, {'good': 10}

def run(i): name, p, start = list(cases())[i]; q = season(p, start); return name, total(q, ATT), total(q, HON), total(season({h: x for h, x in p.items() if HON(h)}, start), HON)

if __name__ == '__main__':
    print(f"{'':96}posisi                   yakin\n{'attack':94}attacker honest  alone   attacker honest  alone")
    with ProcessPoolExecutor(3) as ex: rows = list(ex.map(run, range(len(list(cases())))))
    for name, a, o, z in rows: print(f'{name:94}' + '   '.join(f'{a[j]:8.2f} {o[j]:6.2f} {z[j]:6.2f}' for j in (0, 1)))
