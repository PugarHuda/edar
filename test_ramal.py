"""A source that hangs must not cost the other satellites the round (1 January 2027: GFZ was unreachable). No network. Run: python test_ramal.py"""
import time
import jujur, model_awal, ramal                         # imported here: loading them is not what is timed
def positions(s, *_):
    if s[:2] != 'S1': time.sleep(.5); raise OSError('timed out')
    return [[1, 2, 3]] * 5, 0
def activity(*_): time.sleep(.5); return []
ramal.positions, ramal.activity = positions, activity
T = time.time(); out = ramal.forecast(3e7, 3e7); took = time.time() - T
assert list(out) == ['S1C', 'S1D'] and len(out['S1C']) == 5, out
assert took < 1, f'one after the other: {took:.1f} s'
# the yardstick states what everybody can know for free: the correlation of the free model's own misses in November (data/miring.json)
ramal.positions = lambda s, *_: ([[1, 2, 3]] * 5, 0); y = ramal.yardstick(3e7, ['GF1', 'S1C']); assert list(y) == ['GF1', 'S1C'] and all(len(r) == 7 and -.95 <= r[6] < 0 for v in y.values() for r in v)
import json; assert jujur.table() == json.load(open('data/miring.json')), 'data/miring.json is not what jujur.table() gives'
print('ok')
