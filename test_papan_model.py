"""python test_papan_model.py"""
import json, papan_model as P
g = dict(name='x', day='2027-01-01', rounds=10, better=8, position=.5, honesty=-.1, free=[0, 0]); J = json.dumps
assert P.read('ani', J(g)) == {**g, 'name': 'ani'}, 'the name comes from the file, not from the model'
for n, t in (('a b', J(g)), ('a', 'x'), ('a', '[]'), ('a', J({**g, 'day': '<b>'})), ('a', J({**g, 'position': 1e9})), ('a', J({**g, 'position': float('nan')})), ('a', J({**g, 'free': []})), ('a', J({**g, 'rounds': 'x'}))): assert P.read(n, t) is None, t
print('ok')
