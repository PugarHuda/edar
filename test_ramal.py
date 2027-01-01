"""A source that hangs must not cost the other satellites the round (1 January 2027: GFZ was unreachable). No network. Run: python test_ramal.py"""
import time
import jujur, model_awal, ramal                         # imported here: loading them is not what is timed
def positions(s, *_):
    if s[:2] != 'S1': time.sleep(.5); raise OSError('timed out')
    return [[1, 2, 3]] * 5, 0
# solar storms: when GFZ cannot be reached, the same index from NOAA; without both, no reason to miss a round
import json, langit as L
def only(name, text):
    def get(u):
        if name not in u: raise OSError('timed out')
        return text
    return get
real = L.get; L.get = only('noaa', b'[{"time_tag":"2026-12-31T15:00:00","Kp":3.67,"a_running":22,"station_count":6},{"time_tag":"2026-12-31T18:00:00","Kp":3.0,"a_running":null}]')
assert ramal.activity(L.sec('20270101T000000')) == [(L.sec('20261231T180000'), 22.)]
L.get = only('gfz', b'{"datetime": ["2026-12-31T15:00:00Z"], "ap": [22]}'); assert ramal.activity(L.sec('20270101T000000')) == [(L.sec('20261231T180000'), 22.)]
L.get = only('nobody', b''); assert ramal.activity(0) == []
L.get = only('noaa', b'<html>'); assert ramal.activity(0) == []; L.get = only('noaa', b'{"x": 1}'); assert ramal.activity(0) == []; L.get = real
def activity(*_): time.sleep(.5); return []
ramal.positions, ramal.activity = positions, activity
T = time.time(); out = ramal.forecast(3e7, 3e7); took = time.time() - T
assert list(out) == ['S1C', 'S1D'] and len(out['S1C']) == 5, out
assert took < 1, f'one after the other: {took:.1f} s'
# the yardstick states what everybody can know for free: the correlation of the free model's own misses in November (data/miring.json)
ramal.positions = lambda s, *_: ([[1, 2, 3]] * 5, 0); y = ramal.yardstick(3e7, ['GF1', 'S1C']); assert list(y) == ['GF1', 'S1C'] and all(len(r) == 7 and -.95 <= r[6] < 0 for v in y.values() for r in v)
import json; assert jujur.table() == json.load(open('data/miring.json')), 'data/miring.json is not what jujur.table() gives'
print('ok')
