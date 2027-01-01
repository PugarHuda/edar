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
print('ok')
