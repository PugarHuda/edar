"""python test_koreksi.py  (made-up misses)"""
import numpy as np
import koreksi as K, nilai as N
g = np.random.default_rng(0); DAY = 86400
def world(shared, n=200):
    A = {}
    for d in range(n):
        air = g.normal() * shared; A[d * DAY] = {s: [[0, (air + .3 * g.normal()) * N.REF[s][i][1], 0] for i in range(5)] for s in N.SATS}
    return A
size = lambda x: np.median(abs(x))
A, B = world(1), world(1); x = K.pairs(B, 'GRACE-FO', 4); k = K.fit(K.pairs(A, 'GRACE-FO', 4)); assert size(x[:, 0] - k * x[:, 1]) < .5 * size(x[:, 0])      # shared air: helps
x = K.pairs(B, 'GRACE-FO', 4, 5 * DAY); assert size(x[:, 0] - k * x[:, 1]) > size(x[:, 0])                                                                 # wrong day: harm
a = A[0]; h = K.helper(a, 'GF1', 4); a['TSX'][4][1] = 1e9; a['GF2'][4][1] = 1e9; assert K.helper(a, 'S1C', 4) > 1e3 and K.helper({s: a[s] for s in ('GF1', 'GF2')}, 'GF1', 4) is None and len(K.pairs({0: {'GF1': a['GF1']}}, 'GRACE-FO', 4)) == 0   # its own family is no helper
import json, pathlib, tempfile                                              # settled rounds of the testnet, read back: the same sign as in our tests, truth minus forecast seen from the truth
d = pathlib.Path(tempfile.mkdtemp()); [(d/x).mkdir() for x in ('benar', 'ronde')]; T = [7e6, 0., 0., 0., 7500., 0.]; f = lambda off: [[7e6, off, 0., 5., 50., 5.]] * 5
(d/'benar/8.json').write_text(json.dumps(dict(start=60., truth={'GF1': [T] * 4 + [None], 'TSX': [T] * 5}, free={'GF1': f(30.)}))); (d/'ronde/8.json').write_text(json.dumps({'ani': N.pack(8, 'ani', {'GF1': f(10.)}).decode(), 'bad': '{}'}))
A = K.rounds(d); assert set(A) == {'free model', 'ani'} and A['ani'][60]['GF1'][4] is None and A['ani'][60]['GF1'][0][1] == N.rtn(T, [7e6, 10., 0.])[1] and abs(A['free model'][60]['GF1'][0][1]) == 30, A
o = K.pairs({0: {'GF1': [(0, 50., 0)] * 5, 'paz L66': [(0, 9., 0)] * 5}}, 'PAZ', 4); assert len(o) == 1 and not len(K.pairs({0: {'S1C': [(0, 5., 0)] * 5, 'paz L66': [(0, 9., 0)] * 5}}, 'Sentinel-1', 4))         # outsiders are corrected, they never help
print('ok')
