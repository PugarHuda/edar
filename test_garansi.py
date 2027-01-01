"""python test_garansi.py"""
import garansi as G
terms = dict(edar_warranty=1, miner='ani', first_round=100, last_round=300, max_ratio=1.2, max_sigma=50, min_rounds=2)
def papan(z, rounds=(100, 200, 300), waiting=()): return dict(rounds=[dict(round=r) for r in rounds], waiting=list(waiting), misfit={str(r): {'ani': [[z, -z, z, 1, 1, 1, 3]] * 4} for r in rounds})
v = lambda *a, **k: G.verdict(terms, papan(*a, **k))[0]
assert v(.67) == 'kept' and v(.8) == 'kept' and v(.82) == 'broken'                                  # 1.4826 * .82 = 1.216
assert v(.67, waiting=[300]) == v(.67, rounds=(100, 200)) == 'wait', 'the last round is not settled yet'
p = papan(.67); del p['misfit']['100'], p['misfit']['200']; assert G.verdict(terms, p)[0] == 'broken', 'forecasts that were not delivered break the promise'
p = papan(.67, (100, 200, 300, 400)); p['misfit']['400']['ani'] = [[9, 9, 9, 1, 1, 1, 3]] * 99; assert G.verdict(terms, p)[0] == 'kept', 'later rounds do not count'
a = G.text(terms); assert a == G.text(dict(reversed(terms.items()))) and G.digest(terms) != G.digest({**terms, 'max_ratio': 1.3}), 'one promise, one hash'
for bad in ({}, {**terms, 'extra': 1}, {**terms, 'max_ratio': 0}, {**terms, 'max_sigma': -1}, {**terms, 'first_round': 301}, {**terms, 'min_rounds': 0}, {**terms, 'max_ratio': float('nan')}):
    try: G.text(bad); raise SystemExit(f'accepted {bad}')
    except ValueError: pass
p = papan(.01)
for m in p['misfit'].values(): m['ani'] = [[.01, .01, .01, 1, 51, 1, 3]] * 4
assert G.verdict(terms, p)[0] == 'broken', 'a huge stated uncertainty keeps no promise'
print('ok')
