"""Is every defence in the pay rules needed?  python tameng.py   (about ten seconds; log in bukti-tameng.txt)
First table: one defence at a time is switched off, and the attack it is there for is played on the real errors of the blind test (as in serangan.py). Pay is the
share of a mechanism's emission, averaged over all rounds from the sixth on. A defence that changes nothing here says so. Second table: the better model alone, with one satellite or one source
left out of every round. Both were made after the rules, so they explain them; they did not choose them.
The first idea is from Assay (subnet 743), the second from Clearance (756), both in this hackathon."""
import contextlib
from concurrent.futures import ProcessPoolExecutor
import hoki, langit as L, nilai as N, serangan as S
from serangan import FREE, miner

class Alone(N.Board):
    """everybody is compared with the free model only, not with the better miners before"""
    def ladder(self, lane): return [(h, g) for h in sorted(self.since, key=lambda h: (*self.since[h], h)) if (g := self.lead(h, None, N.LANES.index(lane))) > .01]
class Fixed(N.Board):
    """the bar is the fixed table only, not what the free model really did that day"""
    def add(self, r, scores, tickets, owner=None, base=None): super().add(r, {h: s for h, s in scores.items() if h != owner}, tickets, None, dict.fromkeys(N.LANES, 0.))
class Gone(N.Board):
    """who did not hand in the newest round is paid all the same"""
    def pay(self, lane):
        r = self.rounds[-1]; self.rounds[-1] = [r[0], dict.fromkeys(self.since, 0), r[2]]; here = r[1]
        try:
            real = self.ladder; rows = None
            self.rounds[-1] = r; rows = real(lane); lead = {h: self.lead(h, None, N.LANES.index(lane)) for h, _ in rows}
            self.rounds[-1] = [r[0], dict.fromkeys(self.since, 0), r[2]]; self.ladder = lambda l: rows; self.lead = lambda h, best, k: lead[h]; return super().pay(lane)
        finally: self.rounds[-1] = r; self.__dict__.pop('ladder', None); self.__dict__.pop('lead', None)

@contextlib.contextmanager
def without(**k):
    old = {x: getattr(N, x) for x in k}
    for x, v in k.items(): setattr(N, x, v)
    try: yield
    finally:
        for x, v in old.items(): setattr(N, x, v)

good = {'good': miner(seed=1)}; crowd = {f'x{i}': miner(FREE, luck=.3, seed=i) for i in range(100)}; clones = {f'x{i}': miner(noise=.02, seed=i + 9) for i in range(20)}
CASES = [('proof at 99%', dict(T99=dict.fromkeys(N.T99, 0.)), '100 accounts with the free model, hoping for luck', {**good, **crowd}, {}),
         ('only what is better than the miners before', dict(Board=Alone), '20 clones of the good miner, 5 rounds later', {**good, **clones}, {h: 5 for h in clones}),
         ('the free model runs along every round', dict(Board=Fixed), 'hand in the free model', {**good, 'x': miner(FREE)}, {}),
         ('the best start day for everybody', dict(Board=hoki.FirstDay, T99=hoki.T1), 'a half-way model in 8 accounts, one every two rounds', {**good, **{f'x{i}': miner(.45) for i in range(8)}}, {'good': 10, **{f'x{i}': 2 * i for i in range(8)}}),
         ('pay only for who is there', dict(Board=Gone), 'the good model, stops working after 15 rounds', {**good, 'x': miner(seed=3, skip=lambda k: k >= 15)}, {'good': 1}),
         ('a missed round costs something', dict(MISS=0.), 'hand in only every second round', {**good, 'x': miner(skip=lambda k: k % 2)}, {'good': 1}),
         ('a satellite left out costs something', dict(MISS=0.), 'leave out GRACE-FO, the hard satellites', {**good, 'x': miner(leave=('GF1', 'GF2'))}, {'good': 1})]

ALL = S.DATA
def defence(a):
    S.DATA = ALL; i, off = a; _, patch, _, p, start = CASES[i]
    with without(**patch) if off else contextlib.nullcontext(): q = S.season(p, start); return [*S.total(q, S.ATT), *S.total(q, S.HON)]

def fewer(gone):
    S.DATA = {t: [x for x in v if x[0] not in gone] for t, v in ALL.items()}; return S.season(good).get('good', [0., 0.])

if __name__ == '__main__':
    OUT = [(), *((s,) for s in N.SATS), ('GF1', 'GF2', 'TSX'), ('S1C', 'S1D')]; name = lambda g: 'nothing' if not g else 'GFZ (GF1, GF2, TSX)' if len(g) == 3 else 'ESA (S1C, S1D)' if len(g) == 2 else g[0]
    with ProcessPoolExecutor(4) as ex: A = list(ex.map(defence, [(i, off) for i in range(len(CASES)) for off in (False, True)])); B = list(ex.map(fewer, OUT))
    print(f"what the attacker earns on posisi and yakin, and the honest miner next to it\n{'defence switched off':46}{'attack':56}{'attacker, with it':>20}{'without':>14}{'honest, with it':>20}{'without':>14}")
    f = lambda v: f'{v[0]:.2f} {v[1]:.2f}'
    for i, c in enumerate(CASES): a, b = A[2 * i:2 * i + 2]; print(f'{c[0]:46}{c[2]:56}{f(a[:2]):>20}{f(b[:2]):>14}{f(a[2:]):>20}{f(b[2:]):>14}')
    print(f"\nwhat the better model earns alone\n{'left out of every round':28}posisi yakin")
    for g, v in zip(OUT, B): print(f'{name(g):28}{v[0]:6.2f}{v[1]:6.2f}')
