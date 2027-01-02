"""A middling miner that was there first holds back a better one. Would a second way of proof help?  python tengah.py   (seconds; log in bukti-tengah.txt)
Tried: a newcomer may also prove its step through the free model, as its own certain lead over the free model minus the best certain lead of those before it.
The conditions were written down before the first run: the better miner gains 0.03 in November and in December, and clones cost an honest miner no more than 0.01. It failed both, so nilai.py
does not use it. This is only the record."""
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

def load(name):
    R = [json.loads(l) for l in open(f'data/{name}.jsonl')]; S.ROUNDS = sorted({r['t0'] for r in R})
    S.DATA = {t: [(r['sat'], i, np.array(r['awal'][i]), np.array(r['serius'][i])) for r in R if r['t0'] == t and 'serius' in r for i in S.I if r['awal'][i] and r['serius'][i]] for t in S.ROUNDS}

if __name__ == '__main__':
    good = {'good': miner(seed=1)}; half = {**good, 'x': miner(.5)}; clones = {**good, **{f'x{i}': miner(noise=.1, seed=i + 9) for i in range(20)}}; late = {f'x{i}': 5 for i in range(20)}; f = lambda v: f'{v[0]:.3f} {v[1]:.3f}'
    print(f"{'share of the pot for posisi and yakin':58}{'rule in use':>28}{'with the second way':>28}\n{'':58}{'others':>14}{'good miner':>14}{'others':>14}{'good miner':>14}")
    for month, file in (('November', 'kalibrasi'), ('December', 'buta')):
        load(file)
        for name, p, start in (('the good miner alone', good, {}), ('a half-way miner was there ten rounds before', half, {'good': 10}), ('20 clones of the good miner with a little noise', clones, late)):
            row = []
            for B in (Old := N.Board, TwoWays): N.Board = B; q = S.season(p, start); row += [f(S.total(q, S.ATT)), f(S.total(q, S.HON))]
            N.Board = Old; print(f'{month + ": " + name:58}' + ''.join(f'{x:>14}' for x in row), flush=True)
