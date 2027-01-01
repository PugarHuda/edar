"""Forecasts for satellites that were never in the network: four of COSMIC-2 and PAZ. python luar.py -> data/luar.jsonl   (about 20 minutes, three processes)
Our better model, from UCAR's orbits up to the start, at the same starts as our tests of November and December; only the misses along the track are kept.
koreksi.py asks whether the satellites of the network can correct them."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import json, pathlib
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
import langit as L, nilai as N
from satelit_baru import day, stitch
D = pathlib.Path(__file__).parent/'data'; DAY = 86400; SPAN = 3.2 * DAY

def along(t, x, n, sat, t0):
    """Miss along the track in metres per lead time; None after an engine burn or without data. None at all: too little to forecast from"""
    import model
    k = (t <= t0) & (t > t0 - SPAN); q, y = t[k], x[k]
    if not len(q): return None
    c = np.where(np.diff(q) > 60)[0]; c = c[-1] + 1 if len(c) else 0; q, y = q[c:], y[c:]
    if len(q) < 600 or q[-1] < t0 - 7200: return None
    w = (t > q[-1] - 6 * 3600) & (t < t0 + 25 * 3600); B = L.burns(t[w], x[w], n[w]); f = np.asarray(model.tebak(q, y, sat, q[-1])); out = []
    for h in N.HOURS:
        u = t0 + 3600 * h; i = np.where(t == u)[0]; out.append(round(N.rtn(x[i[0]].tolist(), f[round((u - q[-1]) / 60) - 1][:3].tolist())[1], 2) if len(i) and not any(b < u for b in B) else None)
    return out if any(v is not None for v in out) else None

def targets(T) -> dict:
    """{t0: {satellite: misses}} for starts that UCAR covers by now"""
    import datetime as dt
    days = sorted({L.E0 + dt.timedelta(seconds=t0 + k * DAY) for t0 in T for k in range(-4, 3)}); days = sorted({(d.year, d.timetuple().tm_yday) for d in days}); S = {}
    with ThreadPoolExecutor(4) as ex:
        for q in ex.map(day, [(s, f'{d:03d}', y) for s in ('cosmic2', 'paz') for y, d in days]):
            for s, x in q: S.setdefault(s, []).append(x)
    G = {s: stitch(sorted(A, key=lambda x: x[0, 0])) for s, A in S.items()}; jobs = []
    for s, (t, x, n) in G.items():
        for t0 in T:
            k = (t > t0 - SPAN - 60) & (t < t0 + 25 * 3600)
            if k.any() and t[k][-1] >= t0 + DAY: jobs.append((t[k], x[k], n[k], s, t0))
    out = {}
    with ProcessPoolExecutor(3) as ex:
        for j, e in zip(jobs, ex.map(along, *zip(*jobs)) if jobs else ()):
            if e: out.setdefault(int(j[4]), {})[j[3]] = e
    return out

if __name__ == '__main__':
    T = sorted({int(json.loads(l)['t0']) for f in ('kalibrasi', 'buta') for l in open(D/f'{f}.jsonl')})
    (D/'luar.jsonl').write_text(''.join(json.dumps(dict(sat=s, t0=t, along=e)) + '\n' for t, x in sorted(targets(T).items()) for s, e in sorted(x.items())))
