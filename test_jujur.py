"""Learned uncertainty. Run: python test_jujur.py"""
import json, tempfile
import jujur as J, nilai as N, numpy as np
from gudang import Store
prior = {s: [[1., 10., 1.]] * 5 for s in N.SATS}; g = np.random.default_rng(0); day = 86400
def hist(size, sat='S1C', n=40): return [dict(sat=sat, t0=-i * day / 2, e=[list(g.normal(size=3) * size) for _ in range(5)]) for i in range(n)]
assert J.sigmas([], 0, prior) == prior                                                          # nothing known: the prior
S = J.sigmas(hist([3, 30, .3]), 0, prior); assert np.allclose(np.mean(S['S1C'], 0), [3, 30, .5], rtol=.25) and S['S1D'] == S['S1C'] and S['TSX'] == prior['TSX']
assert J.sigmas([dict(sat='TSX', t0=0, e=[[1e9] * 3] + [None] * 4)], 0, prior)['TSX'][0][0] < 3 and J.sigmas([dict(sat='TSX', t0=0, e=[None] * 5)], 0, prior) == prior   # one disaster; no data
assert J.sigmas(hist([3, 30, 3]) , 400 * day, prior)['S1C'][0][1] < 10.1                        # old misses fade
# a solar storm that is already known: wider up and along the track, not sideways; misses made in a storm do not make the calm days after it wide
ap = [(-3600, 150.), (-20 * day, 60.), (-20 * day + 3600, 9.)]; assert J.storm(ap, 0) == 10 and J.storm(ap, 2 * day) == 1 and J.storm([], 0) == 1 and J.storm(ap, -7200) == 1
assert J.sigmas([], 0, prior, ap=ap)['GF1'][0] == [10., 100., 1.]
h = [dict(sat='GF1', t0=-20 * day + 60, e=[[4., 40., 1.]] * 5)] * 40; assert np.allclose(J.sigmas(h, 2 * day, prior, ap=ap)['GF1'], [[1, 10, 1]] * 5) and J.sigmas(h, 2 * day, prior)['GF1'][0][1] > 25
# lean: also how much the misses up and along the track belong together, pulled to 0 when little is known
def tied(n): return [dict(sat='GF1', t0=-i * day / 2, e=[[a := g.normal(), -9 * a + 3 * g.normal(), g.normal()] for _ in range(5)]) for i in range(n)]
assert all(-.99 < r[3] < -.8 for r in J.sigmas(tied(60), 0, prior, lean=True)['GF2']) and abs(J.sigmas(tied(1), 0, prior, lean=True)['GF2'][0][3]) < .3
q = J.sigmas(tied(60), 0, prior, lean=True); assert all(len(r) == 3 for r in q['TSX']) and J.sigmas(h, 2 * day, prior, ap=ap, lean=True)['GF1'][0][3] > .8     # nothing known: nothing said
# learn: measures own settled forecasts once, leaves the rest alone, survives a broken line
s = Store(tempfile.mkdtemp()); x = [7e6, 0, 0, 0, 5000., 5500.]; row = [[7e6 + 5, 0, 0, 1, 1, 1]] * 5; start = lambda r: r; T = lambda *a: [x] * 4 + [None]
for r, h in ((10, 'me'), (20, 'me'), (10, 'other'), (10**6, 'me')): s.put(N.pack(r, h, {'GF1': row}))
s.put(b'{"round": 10}'); (s.dir/J.LOG).write_text('{"round": 20, "sat"')
assert J.learn(s, 'me', 'm', start, 200000, 0, T) == 2 and J.learn(s, 'me', 'm', start, 200000, 0, T) == 0
s2 = Store(tempfile.mkdtemp()); ask = []; s2.put(N.pack(10, 'me', {'GF1': row})); s2.put(N.pack(30000, 'me', {'GF1': row})); L2 = lambda now, f: J.learn(s2, 'me', 'm', start, now, 0, f); got = lambda *a: ask.append(a[2:]) or [x] * len(a[2])
assert L2(4 * 3600, got) == 1 and len(ask[0][0]) == 2 and ask[0][1] == 10 + 3 * 3600                     # only the lead times that have passed
assert L2(4 * 3600, got) == 0 and L2(200000, got) == 2 and len(J.known('m', s2.dir)) == 2 and all(all(h['e']) for h in J.known('m', s2.dir))      # later lines replace earlier ones
def gone(*a): ask.append(a); raise OSError
s3 = Store(tempfile.mkdtemp()); ask.clear(); [s3.put(N.pack(r, 'me', {'GF1': row, 'S1C': row})) for r in (10, 20, 30)]
assert J.learn(s3, 'me', 'm', start, 200000, 0, lambda sat, *a: gone(sat, *a) if sat == 'GF1' else [x] * 5) == 3 and len(ask) == 1 and ask[0][1] == 30    # a source that is away is asked once, newest first
q = J.seen([dict(sat='GF1', t0=0, e=[[1, 1, 1]] * 5)], 11 * 3600); assert [bool(e) for e in q[0]['e']] == [True, True, False, False, False] and J.seen([dict(sat='GF1', t0=0, e=[[1, 1, 1]] * 5)], 3600) == []
k = J.known('m', s.dir); assert len(k) == 2 and k[0]['e'][0] == [5, 0, 0] and k[0]['e'][4] is None and J.known('other model', s.dir) == []
print('ok')
