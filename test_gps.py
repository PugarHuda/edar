"""GPS report card. Run: python test_gps.py"""
import numpy as np
import gps as G
g = np.random.default_rng(1); n = [10, 14, 17]; sg = 1.25**np.array(n, float)
def row(s, x, sig=True, p=' ', m=' '): return ('P' + s + ''.join(f'{v:14.6f}' for v in x) + f'{12.5:14.6f}' + (' ' + ' '.join(f'{k:2d}' for k in n) if sig else '')).ljust(78) + m + p
def file(err, sig, half): # 48 h, a point every 15 minutes, the second half predicted
    o = ['%f  1.2500000  1.025000000  0.00000000000  0.000000000000000']
    for k in range(192):
        o.append(f'*  2026 12 {27 + k // 96:2d} {k % 96 // 4:2d} {k % 4 * 15:2d}  0.00000000')
        for s in range(1, 33): o.append(row(f'G{s:02d}', np.array([15000. + s, -20000., 100. + k]) + err(k, s) / 1e6, sig, 'P' if half and k >= 96 else ' ', 'M' if s == 5 and k == 100 else ' '))
    return '\n'.join(o)
R = G.sp3(file(lambda k, s: np.zeros(3), False, False)); assert len(R) == 192 * 32
F = G.sp3(file(lambda k, s: g.normal(size=3) * sg * 3 + (1e6 if s == 5 else 0), True, True)); assert abs(F['G01', max(t for _, t in F)][1] - sg).max() < 1e-9
q = G.judge(F, R); assert [x[:3] for x in q] == [[a, b, 31] for a, b in G.BINS], q                      # the satellite that moved is left out
assert all(abs(x[5] / 3 - 1) < .1 for x in q), q                                                        # errors three times as large as stated
print('ok')
