"""python test_janji.py  (no network)"""
import janji as J, nilai as N
y = dict(posisi=0., yakin=0.); g = lambda k: dict(posisi=.7 + .01 * (-1)**k, yakin=.4 + .01 * (-1)**k)
q = J.result([(g(k), y) for k in range(24)]); assert abs(q[0] - .7) < 1e-9 and q[1] == 24 and q[2] == 6 and q[3] > .9 and .5 < q[5] < .6, q     # paid as soon as six rounds count
q = J.result([(dict(y), y)] * 24); assert q[1:4] == [0, 25, 0.] and J.show(q[2], 2) == 'later', q                                               # as good as free: never paid
q = J.result([(None, y)] * 24); assert q[0] == -N.MISS and q[3] == 0, q                                                                               # a miner that is not there loses
# the published ranges are read row by row; the heading 'lowest to highest' once counted as the first row and moved all the others
for f in ('bukti-janji.txt', 'bukti-janji-putus.txt', 'bukti-janji-baru.txt', 'bukti-janji-esa.txt', 'bukti-janji-kini.txt', 'bukti-janji-kini-esa.txt'): t = J.told(f); assert len(t) == len(J.NAMES) and all(float(a) <= (25 if b == 'later' else float(b)) for a, b in t), (f, t)
assert J.told('bukti-janji-esa.txt')[2] == ('13', 'later')
R = lambda n: dict(rounds=[dict(scores={'m': [.5 + .01 * (-1)**i, .3], **({'late': [.1, .1]} if i > 3 else {})}, yardstick=[0., 0.]) for i in range(n)])
assert J.live(R(0)) == (0, None) and J.live(R(5)) == (5, None) and J.live(R(8))[0] == 8 and abs(J.live(R(8))[1][0] - .5) < 1e-9              # the miner that was there most often; too early before six
p = J.path([[(g(k), y) for k in range(24)], [(None if k == 0 else g(k), y) for k in range(24)]])['posisi']                                          # one stretch starts with a missed round
assert len(p['band']) == 24 and p['band'][0] == [-N.MISS, round((.71 - N.MISS) / 2, 2), .71] and p['behind'][0] == .5 and p['behind'][-1] == 0 and p['band'][-1][2] == .7, p
print('ok')
