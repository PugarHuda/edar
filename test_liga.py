"""python test_liga.py  (no network: made-up orbits)"""
import json, pathlib, tempfile
import liga as G, nilai as N
from hasil import start
D = G.D = pathlib.Path(tempfile.mkdtemp()); I = pathlib.Path(tempfile.mkdtemp()); H = 3600
r = G.upcoming(0); assert r % G.EVERY == 0 and start(r) > 0 >= start(r - G.EVERY); t0 = start(r)
assert G.upcoming(t0 - 1) == r and G.upcoming(t0) == r + G.EVERY                                         # never a round that has begun
X = [7e6, 0, 0, 0, 5000., 5500.]; row = lambda e: [[7e6 + e, 0, 0, 1, 1, 1]] * 5; free = lambda *_: {'S1C': row(10), 'S1D': row(10)}
put = lambda n, b: (I/f'{n}.json').write_bytes(b); put('good', N.pack(r, 'good', free() | {'S1C': row(1)}))
put('thief', N.pack(r, 'good', free())); put('old', N.pack(r - G.EVERY, 'old', free())); put('bad', b'{"edar": 1'); put('big', b' ' * 99999); put('bad-name!', N.pack(r, 'bad-name!', free())); put('free', N.pack(r, 'free', free()))
# accepted only before the start, only once, and only what its own model wrote for this round; "free" is computed by the trusted machine
assert not G.accept(I, t0 - 60, free) and not G.accept(I, t0 - 5 * H, free) and not list(D.iterdir())                                          # too close to the start to be on the net before it
assert G.accept(I, t0 - H, free); f = json.loads((D/f'{r}.json').read_text()); assert sorted(f['forecasts']) == ['free', 'good'] and f['forecasts']['free'] == free()
put('good', N.pack(r, 'good', free())); assert not G.accept(I, t0 - H / 2, free) and json.loads((D/f'{r}.json').read_text()) == f
# one source away: the free model still forecasts the others
def bar(t0, sats):
    if sats[0][:2] != 'S1': raise OSError('timed out')
    return {sats[0]: row(10)}
real = G.ramal.yardstick; G.ramal.yardstick = bar; assert G.baseline(0, H) == free(); G.ramal.yardstick = real
# settled when the truth is complete, and never changed after that
ask = []; away = False
def truth(s, t, h, now):
    ask.append(s)
    if away: raise OSError('timed out')
    assert t == t0 and now == t0 + 32 * H; return [X, X, X, None, X]
assert G.settle(t0 + 31 * H, truth) == [] and not ask
away = True; assert G.settle(t0 + 33 * H, truth) == []                                                   # the source may come back
away = False; B = G.settle(t0 + 33 * H, truth); assert len(B) == 1 and {*ask} == {'S1C', 'S1D'}          # median of 1 m and 10 m; no question about satellites that nobody could forecast
q = B[0]; assert q['round'] == r and q['scores']['good'][0] > q['free'][0] and q['miss']['good'] == [5.5, 5.5, 5.5, None, 5.5] and q['miss']['free'][0] == 10
ask.clear(); assert G.settle(t0 + 99 * H, truth) == B and not ask and json.loads((D/'papan.json').read_text())['waiting'] == []
# a source that stays away for two days: the round is closed without it
r2 = r + G.EVERY; (D/f'{r2}.json').write_text(json.dumps(dict(f, round=r2))); away = True
assert len(G.settle(start(r2) + 79 * H, truth)) == 1 and len(B := G.settle(start(r2) + 81 * H, truth)) == 2 and B[1]['scores'] == {}
T = G.table(B); assert T[0]['name'] == 'good' and T[0]['rounds'] == 1 and T[0]['position'] > 0 and T[0]['earn'] == [0, 0]       # one round proves nothing
# many good rounds do; a model that stops handing in loses ground
C = [dict(round=r + i * G.EVERY, scores={'good': [.5 + .01 * (i % 2), .3 + .01 * (i % 3)], **({'quit': [.4 + .01 * (i % 2), .2]} if i < 6 else {})}, free=[0., 0.]) for i in range(12)]
T = {x['name']: x for x in G.table(C)}; assert T['good']['earn'][0] > 50 and T['quit']['earn'] == [0, 0] and T['quit']['rounds'] == 6
print('ok')
