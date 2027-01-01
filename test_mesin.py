"""python test_mesin.py  (no network)"""
import mesin as M
assert M.events([]) == [] and M.events([60., 120., 180., 7200.]) == [(60., 180.), (7200., 7200.)]                                    # minutes of one push belong together
old = [dict(sat='S1C', start=60., end=120.)]
assert M.merge(old, 'S1C', [(60., 180.), (9000., 9060.)]) == [dict(sat='S1C', start=60., end=180.), dict(sat='S1C', start=9000., end=9060.)]  # seen longer now; new
assert M.merge(old, 'S1D', [(60., 60.)])[1]['sat'] == 'S1D' and len(M.merge(old, 'S1C', [])) == 1
print('ok')
