"""The game shows only what was known when the forecast was made, its data belong to the code, and its points are the honesty score in one direction."""
import json, math, tebak, nilai as N
d = json.load(open('data/tebak.json')); assert json.loads(json.dumps(tebak.build())) == d
Q = tebak.questions(d); assert len(Q) == 501 and all(len(q[2]) == tebak.SEEN for q in Q)
v = d['S1C']['24']; k, e, g = v[-1]; assert [q[2] for q in Q if q[:2] == ('S1C', '24') and q[3] == e][-1] == [x for j, x, _ in v if j <= k - 3][-8:]
one = lambda e, s, ref: N.item([0, e, 0], [1, s, 1], [1, ref, 1])['yakin']                # all three directions together: a third each
for e, s, ref in ((0, 2, 4), (3, 2, 4), (5, 8, 4)): assert abs(3 * one(e, s, ref) - 1 - tebak.points(e, s, ref) / 100) < 1e-9
page = open('tebak.html', encoding='utf8').read(); assert 'KNOWN=3,SEEN=8' in page and 'Over all 501 cases' in page
assert tebak.points(0, 1e-9, 1) == 300 and tebak.points(9, .01, 1) == -200
print('ok')
