"""python test_realisme.py  (no network)"""
import random
import numpy as np
from scipy import stats
import realisme as R
r = random.Random(3); g = lambda k, n: [sum((k * r.gauss(0, 1))**2 for _ in range(3)) for _ in range(n)]
for x in (.01, 1., 3., 20.): assert abs(R.chi3(x) - stats.chi2.cdf(x, 3)) < 1e-12
d = g(1, 40); n = 40; w = stats.cramervonmises(d, 'chi2', args=(3,)); assert abs(R.cvm(d) - (w.statistic - .4 / n + .6 / n**2) * (1 + 1 / n)) < 1e-12
q = [R.cvm(g(1, 30)) for _ in range(4000)]                                                         # the table: 1% and 5% of honest forecasters fail
assert .006 < np.mean(np.array(q) > R.TABLE[1]) < .015 and .04 < np.mean(np.array(q) > R.TABLE[5]) < .062
for k in (.4, 1, 2): x = R.realism(g(k, 600)); assert abs(x['scale'] / k - 1) < .06 and (R.verdict(x) == 'realistic') == (k == 1), (k, x)
S = np.array([[4., -6, 0], [-6, 25, 0], [0, 0, 9]]); e = np.array([1., 7, -2]); assert abs(R.d2(e, (2, 5, 3), -.6) - e @ np.linalg.inv(S) @ e) < 1e-12      # with a correlation
print('ok')
