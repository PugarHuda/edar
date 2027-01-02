"""A middling miner that was there first holds back a better one. Would another way of proof help?  python tengah.py   (seconds; log in bukti-tengah.txt)
Tried first (TwoWays): a newcomer may also prove its step through the free model, as its own certain lead over the free model minus the best certain lead of those before it.
The conditions were written down before the first run: the better miner gains 0.03 in November and in December, and clones cost an honest miner no more than 0.01. It failed both, so nilai.py
does not use it.
Tried second (NoCopies): the same, but only for a forecast that is no near-copy of anybody before it, so that clones gain nothing. Near-copy: the two leads over the free model move together round by
round (spread of the difference below 0.8 of the spread of the lead; 0.8 was chosen on November alone). Conditions again first: 0.03 more in December next to a half-way miner, from the same start and ten rounds
later. It gave 0.04 and 0.027, and crowds whose luck is their own took more. Missed, so the rule stays. This is only the record."""
import json
import numpy as np
import nilai as N, serangan as S
from serangan import miner

class TwoWays(N.Board):
    def ladder(self, lane):
        k = N.LANES.index(lane); best = None; top = 0.; out = []
        for h in sorted(self.since, key=lambda h: (*self.since[h], h)):
            a = self.lead(h, None, k); g = max(self.lead(h, best, k), a - top if best else 0.)
            if g > .01: out.append((h, g)); best = h; top = max(top, a)
        return out

class NoCopies(N.Board):
    def near(self, h, s, k):
        R = [(x, b) for _, x, b in self.rounds if h in x and s in x]
        return len(R) < N.MIN_N or np.std([x[h][k] - x[s][k] for x, _ in R]) < .8 * np.std([x[s][k] - b[k] for x, b in R])
    def ladder(self, lane):
        k = N.LANES.index(lane); best = None; top = 0.; out = []; self.over = {}
        for h in sorted(self.since, key=lambda h: (*self.since[h], h)):
            a = self.lead(h, None, k); g = self.lead(h, best, k); f = min(1., g / N.TAKE)
            if best and a - top > .01 and not any(self.near(h, s, k) for s, _ in out): g = max(g, a - top); f = max(f, min(1., (a - top) / .02))
            if g > .01: out.append((h, g)); self.over[h] = f; best = h; top = max(top, a)
        return out
    def pay(self, lane):
        L = self.ladder(lane); t = sum(g for _, g in L); pot = min(1., max((self.lead(h, None, N.LANES.index(lane)) for h, _ in L), default=0.) / N.FULL); best = {}
        for h, _ in L: f = self.over[h] if best else 1.; best = {q: x * (1 - f) for q, x in best.items()}; best[h] = f
        return {h: float(pot * (g / t + best[h]) / 2) for h, g in L if h in self.rounds[-1][1]}

def load(name):
    R = [json.loads(l) for l in open(f'data/{name}.jsonl')]; S.ROUNDS = sorted({r['t0'] for r in R})
    S.DATA = {t: [(r['sat'], i, np.array(r['awal'][i]), np.array(r['serius'][i])) for r in R if r['t0'] == t and 'serius' in r for i in S.I if r['awal'][i] and r['serius'][i]] for t in S.ROUNDS}

if __name__ == '__main__':
    # made new for every rule, so that all three meet the same dice
    G = lambda: {'good': miner(seed=1)}; half = lambda: {**G(), 'x': miner(.5)}; some = lambda **k: lambda: {**G(), **{f'x{i}': miner(seed=i + 9, **k) for i in range(20)}}; late = {f'x{i}': 5 for i in range(20)}
    f = lambda v: f'{v[0]:.3f} {v[1]:.3f}'; RULES = (N.Board, TwoWays, NoCopies)
    print(f"{'share of the pot for posisi and yakin':66}{'rule in use':>28}{'through the free model':>28}{'the same, no near-copies':>28}\n{'':66}" + f"{'others':>14}{'good miner':>14}" * 3)
    for month, file in (('November', 'kalibrasi'), ('December', 'buta')):
        load(file)
        for name, p, start in (('the good miner alone', G, {}), ('a half-way miner was there ten rounds before', half, {'good': 10}), ('a half-way miner was there one round before', half, {'good': 1}),
                               ('20 clones of the good miner with a little noise', some(noise=.1), late), ('20 accounts as good, each with its own luck', some(luck=.3), late)):
            row = []
            for N.Board in RULES: q = S.season(p(), start); row += [f(S.total(q, S.ATT)), f(S.total(q, S.HON))]
            print(f'{month + ": " + name:66}' + ''.join(f'{x:>14}' for x in row), flush=True)
