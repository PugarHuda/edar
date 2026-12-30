"""Example for periksa.html: our forecasts in data/oem and the measured orbits of the same day -> data/contoh.json"""
import json, pathlib, re
import numpy as np
import ekspor, langit as L, tabrakan
D = pathlib.Path(__file__).parent/'data'; out = dict(forecast={}, truth={})
for s in L.SATS:
    t = (D/f'oem/{s}.oem').read_text(); t0, t1 = (L.sec(re.search(k + r' = (\S+)', t)[1], '%Y-%m-%dT%H:%M:%S') for k in ('START_TIME', 'STOP_TIME'))
    ep = [L.sec(e, '%Y-%m-%dT%H:%M:%S') for e in re.findall(r'EPOCH = (\S+)', t)]; near = lambda x: any(abs(x - e) <= 600 for e in ep)     # only around the moments judged
    T, x, n = L.track(s, t0 - L.PRE, t1 + 600, t1 + 3 * 86400); B = L.burns(T, x, n); T, i = np.unique(T, return_index=True); Y = tabrakan.inertial(T, x[i])  # burns first: the doubled points at the seams matter
    stop = min([b for b in B if b > t0 - L.PRE], default=1e12); meta = '\n'.join(re.search(r'META_START.*?META_STOP', t, re.S)[0].splitlines()); f = lambda a: L.stamp(a, '%Y-%m-%dT%H:%M:%S')
    rows = [f(a) + ''.join(f' {v / 1e3:.6f}' for v in y[:3]) + ''.join(f' {v / 1e3:.9f}' for v in y[3:]) for a, y in zip(T, Y) if near(a) and a < stop]; print(s, len(rows), 'burn' if stop < t1 else '')
    if not rows: continue                                # the engine ran shortly before: the subnet does not judge that either
    out['truth'][s + '_measured.oem'] = 'CCSDS_OEM_VERS = 2.0\n' + meta + '\n' + '\n'.join(rows) + '\n'
    out['forecast'][s + '_forecast.oem'] = '\n'.join(l for l in t.split('\n') if not re.match(r'20\d\d-', l) or near(L.sec(l.split()[0], '%Y-%m-%dT%H:%M:%S')))
(D/'contoh.json').write_text(json.dumps(out)); print((D/'contoh.json').stat().st_size)
