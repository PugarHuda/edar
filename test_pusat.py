"""python test_pusat.py  (no network: made-up orbits)"""
import datetime as dt
import numpy as np
import pusat as P
g = np.random.default_rng(0); IDS = ['G%02d' % i for i in range(1, 13)]; day = dt.date(2026, 12, 20); T0 = (day - dt.date(2026, 1, 1)).days * 86400
def orbit(i, t): a = 1.46e-4 * t + i; return 26.56e9 * np.array([np.cos(a), np.sin(a) * np.cos(.96 + i), np.sin(a) * np.sin(.96 + i)])      # mm
def text(code, miss=0., turn=0., step=900, hours=48, moved=()):
    ids = ''.join(IDS) + '  0' * 5; ac = ''.join('%3d' % code for _ in IDS) + '  0' * 5; o = ['+   12   ' + ids, '++       ' + ac, '%f  1.2500000  1.025000000  0.00000000000  0.000000000000000']
    for s in range(0, hours * 3600, step):
        d = dt.datetime.combine(day, dt.time()) + dt.timedelta(seconds=s); o.append(f'*  {d:%Y %m %d %H %M}  0.00000000')
        for i, n in enumerate(IDS): x = orbit(i, s); x = x + turn * np.array([-x[1], x[0], 0]) + g.normal(size=3) * miss; o.append(('P' + n + ''.join('%14.6f' % v for v in x / 1e6) + '%14.6f' % 0).ljust(78) + ('M' if n in moved else ' ') + ' ')
    return '\n'.join(o)
R = P.sp3(text(4)); assert P.codes(text(5)) == {n: 32. for n in IDS}
q = P.judge(text(5, miss=32.), R); assert q['sats'] == 12 and abs(q['whole'] - 1) < .1 and abs(q['plain'] - 1) < .05 and q['stated'] == 32, q       # honest; with 12 satellites the shared turn takes 4% with it
q = P.judge(text(4, miss=64.), R); assert abs(q['whole'] - 4) < .3 and abs(q['mm'] - 64) < 5, q                                               # four times too sure
q = P.judge(text(4, miss=16., turn=1e-8), R); assert q['plain'] > 8 and q['whole'] < 1.1, q                                                   # one turn shared by all satellites is told apart
assert P.judge(text(4, moved=IDS[:3]), R)['sats'] == 9 and P.judge(text(0), R) is None                                                        # moved satellites; 0 = accuracy unknown
# the format does not say whether the number is per axis or for all three together, and it only has steps of two: a verdict must survive both
assert P.verdict(1.6) == 'too sure' and P.verdict(1.2) == P.verdict(.5) == 'about right' and P.verdict(.35) == 'too careful'
print('ok')
