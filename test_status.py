"""python test_status.py  (no network)"""
import status as S
a = S.note([], 't0', dict(esa=True, gfz=False)); assert a == [['t0', 'esa', True], ['t0', 'gfz', False]]
assert S.note(a, 't1', dict(esa=True, gfz=False)) == a and S.note(a, 't2', dict(esa=True, gfz=True))[2:] == [['t2', 'gfz', True]]
print('ok')
