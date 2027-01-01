"""The file for TraCSS against its own specification (TraCSS-SE-Spec-002, release 2.1).  python test_ekspor.py   (no network)"""
import numpy as np
import ekspor as E, langit as L, tabrakan
t0 = L.sec('20270102T030000'); T = t0 + 60. * np.arange(-10, 1451); a = 7e6; n = (3.986004415e14 / a**3)**.5; u = n * (T - t0); o = 0 * u
Y = np.c_[a * np.cos(u), a * np.sin(u), o, -a * n * np.sin(u), a * n * np.cos(u), o]; tabrakan.path = lambda *_: (T, Y)
rows = [[0, 0, 0, .1 * k, 1. * k, .2 * k, -.5] for k in (1, 2, 3, 4, 5)]; text = E.ocm('S1C', t0 - 600, t0, rows, t0); lines = text.splitlines()
# the mandatory keywords of tables 2, 3, 4 and 6, in this order
want = """CCSDS_OCM_VERS CREATION_DATE ORIGINATOR MESSAGE_ID META_START INTERNATIONAL_DESIGNATOR OBJECT_DESIGNATOR ORIGINATOR_PHONE ORIGINATOR_EMAIL ORIGINATOR_ADDRESS OPERATOR OWNER COUNTRY TIME_SYSTEM EPOCH_TZERO
OCM_DATA_ELEMENTS START_TIME STOP_TIME META_STOP TRAJ_START TRAJ_ID TRAJ_BASIS CENTER_NAME TRAJ_REF_FRAME USEABLE_START_TIME USEABLE_STOP_TIME TRAJ_TYPE TRAJ_UNITS TRAJ_STOP COV_START COV_ID COV_REF_FRAME
COV_TYPE COV_ORDERING COV_UNITS COV_STOP""".split()
have = [l.split(' = ')[0] for l in lines if l and not l[0].isdigit()]; assert [k for k in have if k != 'OBJECT_NAME'] == want
V = dict(l.split(' = ') for l in lines if ' = ' in l); data = lambda x: [l.split() for l in lines[lines.index(x + '_START'):lines.index(x + '_STOP')] if l[:1] == '2' and ' = ' not in l]
O, C = data('TRAJ'), data('COV'); assert len(O) == len(C) == len(T) and [x[0] for x in O] == [x[0] for x in C] and {len(x) for x in O} == {7} and {len(x) for x in C} == {7}
assert sum(x[0] < V['USEABLE_START_TIME'] for x in O) >= 5 and sum(x[0] > V['USEABLE_STOP_TIME'] for x in O) >= 5 and V['START_TIME'] == V['USEABLE_START_TIME'] and V['EPOCH_TZERO'] == O[0][0] and V['TRAJ_REF_FRAME'] == 'EME2000'
c = {x[0]: list(map(float, x[1:])) for x in C}                                                          # lower triangle: RR, SR, SS, WR, WS, WW in km2
for k, h in enumerate((1, 3, 6, 12, 24)): r = rows[k]; assert np.allclose(c[L.stamp(t0 + h * 3600, '%Y-%m-%dT%H:%M:%S')], [r[3]**2 / 1e6, -.5 * r[3] * r[4] / 1e6, r[4]**2 / 1e6, 0, 0, r[5]**2 / 1e6], rtol=1e-6, atol=1e-15)
assert all(np.all(np.linalg.eigvalsh(m) > 0) for m in E.spread('S1C', T - t0, rows)) and np.all(np.linalg.eigvalsh(E.spread('S1C', T - t0)) > 0)
p = np.array(O[10][1:4], float) * 1e3; assert np.allclose(E.TURN @ E.TURN.T, np.eye(3), atol=1e-12) and .3 < np.linalg.norm(p - Y[10, :3]) < 1.2     # the turn between the two frames, under a metre or so
try: import erfa; assert np.allclose(E.TURN, erfa.bp00(2451545., 0.)[0], atol=1e-12); print('frame bias as in ERFA')
except ImportError: pass
print('ok')
