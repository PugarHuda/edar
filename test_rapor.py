"""Report card. Run: python test_rapor.py"""
import numpy as np
import rapor as R
g = np.random.default_rng(0); s = np.tile([10., 200., 3.], (400, 1)); true = np.array([1., .1, 2.])
assert (abs(R.ratio(g.normal(size=s.shape) * s * true, s) / true - 1) < .2).all()                    # finds how wrong the stated sigma is
e = g.normal(size=s.shape) * s; e[:20] *= 1e4; assert (abs(R.ratio(e, s) - 1) < .2).all()              # 5% engine burns do not matter
row = lambda h, d='2026-01-01': dict(day=d, c=[h, [1., 2., 2.], [1., 1., 1.], [1., 1., 1.]])
S = R.summary([row(7.9)] * 30 + [row(16.2)] * 29); assert len(S) == 1 and S[0]['hours'] == 8 and S[0]['miss'] == 3.0
# the server sometimes lists an older file again: that is not a newer forecast
import json, pathlib, tempfile
R.D = pathlib.Path(tempfile.mkdtemp()); f = lambda n, m: f'MEME_{n}_X_1_Operational_{m}_UNCLASSIFIED.txt'
R.get = lambda *a: '\n'.join(f(n, 5) for n in range(200)); R.compare = lambda a, b: [8., [1.] * 3, [1.] * 3, [1.] * 3]
(R.D/'antre.json').write_text(json.dumps([[1000, [f(1, 4), f(2, 5), f(3, 6), f(999, 1)]]]))
assert R.run(2000) == (1, 1) and R.run(2100) [0] <= 100 and len({(r['old'], r['new']) for r in R.load()}) == len(R.load())
print('ok')
