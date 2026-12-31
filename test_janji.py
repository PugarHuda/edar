"""python test_janji.py  (no network)"""
import janji as J, nilai as N
y = dict(posisi=0., yakin=0.); g = lambda k: dict(posisi=.7 + .01 * (-1)**k, yakin=.4 + .01 * (-1)**k)
q = J.result([(g(k), y) for k in range(24)]); assert abs(q[0] - .7) < 1e-9 and q[1] == 24 and q[2] == 6 and q[3] > .95 and .5 < q[5] < .6, q     # paid as soon as six rounds count
q = J.result([(dict(y), y)] * 24); assert q[1:4] == [0, 25, 0.] and J.show(q[2], 2) == 'later', q                                               # as good as free: never paid
q = J.result([(None, y)] * 24); assert q[0] == -N.MISS and q[3] == 0, q                                                                               # a miner that is not there loses
print('ok')
