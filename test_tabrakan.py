"""python test_tabrakan.py  (no network)"""
import math, numpy as np
import langit as L, tabrakan as K
g = np.random.default_rng(1); d = np.array([30., -20., 400.]); v = np.array([100., 50., 9000.]); A = np.array([[40., 5, 0], [0, 25, 0], [10, 0, 90]]); C = A @ A.T
x = d + g.normal(size=(400000, 3)) @ A.T; z = v / np.linalg.norm(v); m = np.linalg.norm(x - (x @ z)[:, None] * z, axis=1)
p = K.chance(d, v, C); q = (m < K.HBR).mean(); assert abs(p - q) < 4 * math.sqrt(q / 4e5), (p, q)                          # formula against dice
assert K.chance(np.array([5., 0, 0]), v, np.eye(3)) > .999 and K.chance(np.array([5e4, 0, 0]), v, np.eye(3) * 100) < 1e-30
t, m = K.closest(np.zeros(6), np.array([-3e4, 500., 0, 1e4, 0, 0])); assert t == 3 and m == 500
row = '2026357020242.000 5208.4 2198.1 3852.4 -3.4 -2.7 6.2\n1.0e-06 0 4.0e-06 0 0 9.0e-06 0\n' + '0 0 0 0 0 0 0\n' * 2
o = K.parse('header\n' + row * 2 + '2026357020342.000 5208.4 2198.1'); assert o.shape == (2, 13 - 3) and np.allclose(o[0, 7:], [1, 2, 3]) and o[0, 0] == L.sec('20261223T020242')
q = K.plane(np.array([0., 300, 400]), np.array([-9000., 0, 0]), np.eye(3)[[2, 0, 1]], np.eye(3), np.diag([9., 1e6, 4.])); assert np.allclose(np.abs(q['at']), [300, 400]) and q['at'][1] == 400 and q['theirs'][:2] == [1000, 2]  # up is up
# the forecast of the best miner, out of a validator's folder, bends our path through its positions
import json, tempfile, gudang, nilai, ramal
w = 1.08e-3; T = 60. * np.arange(1500); y = 7e6 * np.c_[np.cos(w * T), np.sin(w * T), 0 * T]; i = [int(h / 60) + 10 for h in ramal.TARGETS]; rows = [[*(y[j] + [50, -20, 9]), 1, 1, 1] for j in i]
z = K.shift(T, y, 600., rows); assert np.abs(z[i] - np.array(rows)[:, :3]).max() < 1e-6 and np.abs(z[10] - y[10]).max() < 1e-6 and np.abs(z - y).max() < 90
S = gudang.Store(tempfile.mkdtemp()); B = nilai.Board()
for q in range(8): B.add(q, {h: {'posisi': v + .01 * (-1)**q, 'yakin': 0.} for h, v in (('ani', .3), ('budi', .8))}, {'ani': 'a', 'budi': 'b'})
fc = lambda h, r: S.put(nilai.pack(r, h, {'GF1': rows})); d = {'round': 200, 'pending': {'100': {'ani': [fc('ani', 100), 'x'], 'budi': [fc('budi', 100), 'x']}, '200': {'ani': [fc('ani', 200), 'x']}}, 'since': B.since, 'rounds': B.rounds}
def head(): (S.dir/'HEAD').write_text(S.put(json.dumps(d).encode())); return K.best(S.dir)
assert head()[2] == 'ani'; d['pending']['200']['budi'] = [fc('budi', 200), 'x']; b = head(); assert b[2] == 'budi' and b[1]['GF1'] == rows and b[0] % 60 == 0; d['rounds'] = []; assert head() is None
# a pass in the format of collision warnings (CCSDS CDM): what was put in comes out, and the covariance can be used
import ekspor
A = [7e6, 0, 0, 0, 7500., 0]; B_ = [7e6 + 300, 40., -20., 0, 0, 7500.]; x = dict(sat='GF1', other='COSMOS 1 DEB', id=[12345, '1990-001B'], source='catalogue', tca=L.sec('20261231T100000') + .5, miss=303, speed=10607, chance=2.5e-4, state=[A, B_], ours=[.2, 2., .2], theirs=[200., 1000., 200.])
c = ekspor.cdm(x, L.sec('20261231T080000')); k = [l.split(' = ') for l in c.splitlines() if ' = ' in l]; first = {a: b for a, b in reversed(k)}; last = dict(k)
assert first['TCA'] == '2026-12-31T10:00:00.500' and first['OBJECT_DESIGNATOR'] == '43476' and last['OBJECT_DESIGNATOR'] == '12345' and first['COLLISION_PROBABILITY'] == '2.500000e-04' and last['COVARIANCE_METHOD'] == 'DEFAULT'
assert float(first['X'].split()[0]) == 7000 and [round(float(first[f'RELATIVE_POSITION_{a}'].split()[0])) for a in 'RTN'] == [300, 40, -20] and float(last['CT_T'].split()[0]) == 1e6
n = [a for a, _ in k]; E = [f'C{a}_{b}' for i, a in enumerate(ekspor.AX) for b in ekspor.AX[:i + 1]]; assert all(n.count(e) == 2 for e in E) and len(E) == 21
print('ok')
