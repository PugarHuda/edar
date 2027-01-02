"""python test_nilai.py"""
import json, math, random
import nilai as N
R = random.Random(1); ME = 'a'
S = [6.8e6, 1e5, 2e5, 100., 5000., 5500.]; T = {s: [S] * 5 for s in N.SATS}
def fc(err, sig=None): return {s: [[S[0] + err * N.REF[s][i][0], S[1], S[2], *(sig * x if sig else x for x in N.REF[s][i])] for i in range(5)] for s in N.SATS}
b = N.pack(7, ME, fc(1)); assert N.unpack(b, 7, ME) and len(b) < 4000
assert N.unpack(b, 8, ME) is None and N.unpack(b, 7, 'b') is None                         # other round, copied file
for bad in (b'', b'[]', b'{"edar":1}', b'[' * 9000, b'x' * 99999, b.replace(b'6800', b'NaN'), b.replace(b'"S1C":[[', b'"S1C":[['  b'1e999,'), json.dumps({'edar': 1, 'round': 7, 'hotkey': ME, 'sat': {'S1C': 5}}).encode(),
            N.pack(7, ME, {}), N.pack(7, ME, {'X': 1}), N.pack(7, ME, {'S1C': [[1, 2, 3, 0, 1, 1]] * 5}), N.pack(7, ME, {'S1C': [[1, 2, 3, 1, 1, 1]] * 4})): assert N.unpack(bad, 7, ME) is None, bad[:40]
e = N.rtn(S, S[:3]); assert max(map(abs, e)) == 0
e = N.rtn(S, [S[0] * 1.000001, S[1] * 1.000001, S[2] * 1.000001]); assert abs(e[0] - 6.8) < .1 and abs(e[1]) < 1e-6 and abs(e[2]) < 1e-6
# honest sigma is the best sigma, on average
r = random.Random(5)
def mean(k): g = random.Random(5); return sum(N.item([g.gauss(0, 2) for _ in range(3)], [2 * k] * 3, [2.] * 3)['yakin'] for _ in range(4000)) / 4000
assert abs(mean(1)) < .03 and mean(1) > mean(.6) and mean(1) > mean(1.6) and mean(1) > mean(.1) and mean(1) > mean(10)
assert N.score(fc(0), T)['posisi'] > N.score(fc(1), T)['posisi'] and N.score(None, T) == {l: -N.MISS for l in N.LANES}
assert N.score(fc(0), {s: [None] * 5 for s in N.SATS}) is None                              # every moment had a burn
one = {s: [S if s == 'S1C' and i == 0 else None for i in range(5)] for s in N.SATS}; assert N.score({'S1D': fc(0)['S1D']}, one)['posisi'] == -N.MISS   # left out the hard satellite
# misses up and along the track belong together (a satellite that is too low runs ahead): a seventh number may say how much, and honesty is again the best policy
def tied(r, said):
    g = random.Random(6); t = 0
    for _ in range(4000): a, b, c = (g.gauss(0, 1) for _ in range(3)); t += N.item([2 * a, 2 * (r * a + math.sqrt(1 - r * r) * b), 2 * c], [2., 2., 2., said], [2.] * 3)['yakin'] / 4000
    return t
assert tied(-.8, -.8) > .14 and tied(-.8, -.8) > max(tied(-.8, x) for x in (-.95, -.6, 0., .8)) and abs(tied(0., 0.)) < .03 and tied(0., -.5) < tied(0., 0.)
assert N.item([1, 2, 3], [1., 2., 3., 0.], [2.] * 3) == N.item([1, 2, 3], [1., 2., 3.], [2.] * 3)
seven = lambda x: N.unpack(N.pack(7, ME, {'S1C': [[1, 2, 3, 1, 1, 1, x]] * 5}), 7, ME); assert seven(-.8)['S1C'][0][6] == -.8 and seven(.995) is None and seven(float('nan')) is None
# a satellite that is left out counts like a missed round: MISS worse than the free model on that satellite. Handing in the free model is always better
half = {s: fc(.5)[s] for s in ('S1C', 'S1D')}; free = fc(.2); a, b = N.score(half, T, free), N.score({**free, **half}, T, free)
assert all(abs(b[l] - a[l] - .6 * N.MISS) < 1e-3 for l in N.LANES), (a, b)
assert N.score(half, T, {s: free[s] for s in ('S1C', 'S1D')}) == N.score(half, {s: T[s] if s[:2] == 'S1' else [None] * 5 for s in T}, free)      # the free model had no data for it either: not judged
assert N.score(half, T, {}) is None
def play(skill, n=28, start={}, noise=.3, stop={}, seed=0, common=.3, owner=None):
    g = random.Random(seed); B = N.Board()
    for r in range(n):
        day = g.gauss(0, common); s = {h: {l: k + day + g.gauss(0, noise) for l in N.LANES} for h, k in skill.items() if start.get(h, 0) <= r < stop.get(h, 999)}
        B.add(r, s, {h: format(i, '02d') for i, h in enumerate(s)}, owner)
    return B
assert play({'starter': 0.}).pay('posisi') == {}                                            # the free model earns nothing
p = play({'good': .5}).pay('posisi'); assert .2 < p['good'] < .75                           # the rest is burned
p = play({'good': .5, 'better': 1.}, start={'better': 8}).pay('posisi'); assert p['good'] > 0 and p['better'] > 0 and sum(p.values()) <= 1 + 1e-9
p = play({'old': .3, 'new': .5}, start={'new': 3}, noise=.1).pay('posisi'); assert p['new'] > .5 * sum(p.values()) > p['old'] > 0, p   # clearly the best earns the most, also when it came later
p = play({'old': .3, 'tiny': .33}, start={'tiny': 3}, noise=.01).pay('posisi'); assert p['old'] > p['tiny'] > 0, p     # a hair better does not take it all
p = play({f'm{i}': .2 * i for i in range(1, 6)}, noise=.05).pay('posisi'); assert max(p, key=p.get) == 'm5' and p['m5'] > .5 * sum(p.values()) and sum(p.values()) <= 1 + 1e-9, p
q = dict(noise=.05, common=.5); solo = play({'new': .7}, start={'new': 1}, **q).pay('posisi')['new']; p = play({'weak': .3, 'new': .7}, start={'new': 1}, **q).pay('posisi'); assert 'weak' in p and sum(p.values()) > .95 * solo and p['new'] > .7 * solo, (solo, p)   # a weak miner ahead in the queue does not shrink the pot
q = {'yard': .5, 'copy': .5, 'good': 1.}; assert 'copy' in play({'copy': .5}, noise=.1).pay('posisi') and set(play(q, noise=.1, owner='yard').pay('posisi')) == {'good'}      # easy days: a copy of the free model earns nothing
p = play({'yard': -3., 'copy': 0.}, owner='yard').pay('posisi'); assert p == {}, p                                    # a bad yardstick does not lower the bar
late = {f'c{i}': .5 for i in range(20)}; hit = sum(len(set(play({'good': .5, **late}, start={h: 5 for h in late}, seed=s).pay('posisi')) - {'good'}) > 0 for s in range(40)); assert hit <= 16, hit
g = sum(play({'good': .5, **late}, start={h: 5 for h in late}, seed=s).pay('posisi').get('good', 0) for s in range(40)) / 40; h = sum(play({'good': .5}, seed=s).pay('posisi')['good'] for s in range(40)) / 40
print(f'20 equal clones: seen in {hit}/40 runs; pay of the original {g:.2f} vs {h:.2f} alone'); assert g > .85 * h
assert 'gone' not in play({'gone': 1.}, stop={'gone': 14}).pay('posisi')                    # who stops, stops earning
assert 'gone' not in play({'gone': 1.}, stop={'gone': 27}).pay('posisi')                    # at once, not after some rounds
def power_cut(n):
    B = play({'m': .7}, noise=.1); [B.rounds[i][1].pop('m') for i in range(10, 10 + n)]; return B.pay('posisi').get('m', 0)
assert power_cut(0) > power_cut(1) > .7 * power_cut(0) and power_cut(14) < .3 * power_cut(0), [power_cut(n) for n in (0, 1, 14)]   # one missed round costs something, not two weeks of proof
assert 'gone' not in play({'gone': 1., 'x': .1}, n=60, stop={'gone': 10}).since              # and loses seniority
lucky = sum(bool(play({'starter': 0.}, n=28, common=0, seed=s).pay('posisi')) for s in range(300)); print('lucky starter paid in', lucky, 'of 300'); assert lucky <= 9
# the same forecast again in accounts that start on other days brings its owner exactly nothing, next to an honest miner as well
def days(starts, seed, lane='posisi'):
    g = random.Random(seed); B = N.Board(); pay = []
    for r in range(34):
        x, y = .3 + g.gauss(0, .5), .5 + g.gauss(0, .5); s = {f'a{b:02d}': {l: x for l in N.LANES} for b in starts if r >= b}
        if r >= 8: s['good'] = {l: y for l in N.LANES}
        B.add(r, s, {h: h for h in s}); pay.append(sum(v for h, v in B.pay(lane).items() if h != 'good'))
    return pay
assert all(days([0], s) == days([0, 2, 4, 6, 8, 11, 14, 20], s) for s in range(30)) and any(max(days([0], s)) > 0 for s in range(30))
# "proven at 99%" has to hold with six rounds as well: a miner as good as the yardstick passes in about 1 of 100 seasons
def lucky(n, seasons=4000):
    g = random.Random(5); k = 0
    for _ in range(seasons):
        b = N.Board({'x': [0, '']}, [[r, {'x': [g.gauss(0, 1), 0]}, [0., 0.]] for r in range(n)]); k += b.lead('x', None, 0) > 0
    return k / seasons
assert all(lucky(n) < .0145 for n in (6, 10, 28)), [lucky(n) for n in (6, 10, 28)]
print('ok')
