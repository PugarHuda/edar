"""Can the satellites we judge correct the forecast of another satellite? python koreksi.py   (seconds; log in bukti-koreksi.txt)
On one day satellites miss in the same direction, because they fly through the same upper air. So the misses of reference satellites, known half an hour
after they happened, say how far yesterday's forecast of another satellite is off by now. The idea is known in science as calibration with reference satellites; here it is tested on ours.
  rule      every miss along the track is divided by its usual size (REF); the helpers' number is the middle one of the other families (Sentinel-1, GRACE-FO, TerraSAR-X),
            and the target is moved by K times that number. K per target and lead time comes from November only.
  scored    on December, and on the storms of January and July 2026, where K was not touched
  placebo   the same with helpers from five days earlier: must bring nothing
Fixed before the first run of this file. An earlier look with plain averages gave the idea, on the same months, so December is not a blind test.
  outside   the same rule on satellites that were never in the network (luar.py): four COSMIC-2 satellites and PAZ. Added on 2 January 2027
python koreksi.py baru   the blind test: factors for GRACE-FO and TerraSAR-X locked on 2 January 2027 (data/koreksi.json), on the settled rounds of the testnet"""
import json, pathlib, sys
import numpy as np
import langit as L, nilai as N
HOME = dict(S1C='Sentinel-1', S1D='Sentinel-1', GF1='GRACE-FO', GF2='GRACE-FO', TSX='TerraSAR-X') | {f'cosmic2 L{n}': 'COSMIC-2' for n in (76, 77, 80, 81)} | {'paz L66': 'PAZ'}; DAY = 86400

def helper(a, sat, i):
    """The middle one of the other families, each the mean of its satellites; None without any"""
    f = {}
    for s, e in a.items():
        if s in N.SATS and HOME[s] != HOME[sat] and e[i]: f.setdefault(HOME[s], []).append(e[i][1] / N.REF[s][i][1])
    return float(np.median([np.mean(v) for v in f.values()])) if f else None

def pairs(A, fam, i, shift=0) -> np.ndarray:
    """[(miss of the target, number of the helpers)], metres along the track"""
    return np.array([(a[s][i][1], h) for t, a in sorted(A.items()) for s in a if HOME[s] == fam and a[s][i] and (h := helper(A.get(t - shift, {}), s, i)) is not None]).reshape(-1, 2)

def rounds(folder='data/testnet') -> dict:
    """{name of the forecaster: {start: {satellite: misses}}} of the settled rounds"""
    A = {}
    for f in sorted(pathlib.Path(folder).glob('benar/*.json')):
        j = json.loads(f.read_text()); r = int(f.stem)
        for h, q in {'free model': j['free'], **{h: N.unpack(b.encode(), r, h) for h, b in json.loads((pathlib.Path(folder)/f'ronde/{r}.json').read_text()).items()}}.items():
            if q: A.setdefault(h, {})[int(j['start'])] = {s: [x and N.rtn(x, p[:3]) for x, p in zip(j['truth'][s], q[s])] for s in q}
    return A

def fit(x) -> float: return float(x[:, 0] @ x[:, 1] / (x[:, 1] @ x[:, 1]))

if __name__ == '__main__':
    if sys.argv[1:] == ['baru']:
        L = json.load(open('data/koreksi.json')); print('locked on 2 January 2027. Median miss along the track: as forecast > after the correction (share that got better, number of cases)')
        for who, A in rounds().items():
            for fam, k in L['free model' if who == 'free model' else 'better model'].items():
                for i, h in enumerate(N.HOURS):
                    if str(h) in k and len(x := pairs(A, fam, i)): old, new = abs(x[:, 0]), abs(x[:, 0] - k[str(h)] * x[:, 1]); print(f'{who[:12]:12} {fam:10} {h:2} h   {np.median(old):.1f} > {np.median(new):.1f} m ({100 * np.mean(new < old):.0f}%, {len(x)})')
        sys.exit()
    rd = lambda f: [json.loads(l) for l in open(f'data/{f}.jsonl')]; B = rd('badai'); S = {'Nov': rd('kalibrasi'), 'Dec': rd('buta'), 'Jan storm': [r for r in B if r['t0'] < 60 * DAY], 'Jul storm': [r for r in B if r['t0'] > 60 * DAY]}
    print('median miss along the track in metres: as forecast > after the correction (share of cases that got better, number of cases) [placebo]')
    lock = {}; V = rd('luar')
    for who, name in (('awal', 'free model'), ('serius', 'better model')):
        A = {}
        for k, q in S.items():
            for r in q:
                if r.get(who): A.setdefault(k, {}).setdefault(r['t0'], {})[r['sat']] = r[who]
        for r in V if who == 'serius' else ():
            for k in ('Nov', 'Dec'):
                if r['t0'] in A[k]: A[k][r['t0']][r['sat']] = [None if v is None else (0, v, 0) for v in r['along']]
        for fam in dict.fromkeys(HOME.values()):
            for i, h in enumerate(N.HOURS):
                x = pairs(A['Nov'], fam, i)
                if h < 6 or len(x) < 10: continue
                K = fit(x); o = []; lock.setdefault(name, {}).setdefault(fam, {})[str(h)] = round(K, 2)
                for k in ('Dec', 'Jan storm', 'Jul storm'):
                    y, z = pairs(A[k], fam, i), pairs(A[k], fam, i, 5 * DAY)
                    if len(y) < 10: o.append(f'{k}: too few'); continue
                    new = abs(y[:, 0] - K * y[:, 1]); old = abs(y[:, 0]); o.append(f'{k}: {np.median(old):.0f} > {np.median(new):.0f} ({100 * np.mean(new < old):.0f}%, {len(y)})' + (f' [{np.median(abs(z[:, 0])):.0f} > {np.median(abs(z[:, 0] - K * z[:, 1])):.0f}]' if len(z) >= 10 else ''))
                print(f'{name:12} {fam:10} {h:2} h  ', '   '.join(o))
    lock = {w: {f: k for f, k in v.items() if f in ('GRACE-FO', 'TerraSAR-X')} for w, v in lock.items()}; f = pathlib.Path('data/koreksi.json')
    if not f.exists(): f.write_text(json.dumps(lock))
    assert json.loads(f.read_text()) == lock, 'these are not the locked factors'
