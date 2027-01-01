"""Can Edar grow beyond five satellites?  python satelit_baru.py   (about 3 minutes, log in bukti-satelit-baru.txt)
UCAR publishes orbits of COSMIC-2 (four satellites with data) and PAZ every morning around 04:40 UTC for the day before: open files, no account,
one point per minute, arcs of two hours that overlap. This asks two things: are they precise enough to judge a forecast, and is there room
for a better model to win? Forecasts start at 05:00 UTC from data that end the evening before, as a miner would have to."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
import datetime as dt, io, tarfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np
import langit as L, nilai as N
URL = 'https://data.cosmic.ucar.edu/gnss-ro/{0}/nrt/level1b/{2}/{1}/leoOrb_nrt_{2}_{1}.tar.gz'; DAYS = range(345, 364); STARTS = (17, 19, 21, 23, 25, 27)   # December

def day(a) -> list:
    """[(satellite, arc as in langit.arc)] of one daily file; read in memory, nothing is unpacked to disk"""
    b = L.get(URL.format(*a[:2], a[2] if len(a) > 2 else 2026)); out = []
    if not b: return out
    tf = tarfile.open(fileobj=io.BytesIO(b))
    for m in tf:
        if not m.isfile() or m.size > 5 << 20: continue
        P, V = {}, {}
        for l in tf.extractfile(m).read().decode().splitlines():
            if l[:2] == '* ': y = l.split(); t = (dt.datetime(*map(int, y[1:6])) - L.E0).total_seconds() + float(y[6]) - L.LEAP
            elif l[:2] in ('PL', 'VL') and len(l) > 45: sat = l[1:4]; (P if l[0] == 'P' else V)[t] = [float(l[i:i + 14]) for i in (4, 18, 32)]
        T = sorted(P.keys() & V.keys())
        if len(T) >= 20: out.append((f'{a[0]} {sat}', np.array([[t, *(1e3 * v for v in P[t]), *(.1 * v for v in V[t])] for t in T])))
    return out

def stitch(A):
    T, X, M = [], [], []; t = -1e18
    for n, x in enumerate(A):
        g = np.arange(np.ceil(max(x[0, 0] + L.EDGE, t + 60) / 60) * 60, x[-1, 0] - L.EDGE + 1e-6, 60)
        if len(g) > 1: T.append(g); X.append(L.at(x, g)); M += [n] * len(g); t = g[-1]
    return np.concatenate(T), np.concatenate(X), np.array(M)

def overlap(A) -> float:
    """Typical distance in metres between two arcs at the same moment"""
    o = []
    for a, b in zip(A, A[1:]):
        g = np.arange(np.ceil(max(a[0, 0], b[0, 0]) / 60) * 60 + L.EDGE, min(a[-1, 0], b[-1, 0]) - L.EDGE, 60)
        if len(g): o.append(np.median(np.linalg.norm(L.at(a, g)[:, :3] - L.at(b, g)[:, :3], axis=1)))
    return float(np.median(o))

def one(a):
    """[[miss of the free model, miss of the better one] per lead time], None after an engine burn or without data; or a word why not"""
    import model, model_awal
    (t, x, n), s, d = a; t0 = L.sec(f'202612{d}T050000'); k = (t <= t0 - 5 * 3600) & (t > t0 - 5 * 3600 - 3.2 * 86400); q, y = t[k], x[k]
    c = np.where(np.diff(q) > 60)[0]; c = c[-1] + 1 if len(c) else 0; q, y = q[c:], y[c:]
    if len(q) < 600: return s, d, 'too little data since the last hole'
    w = (t > q[-1] - 3600) & (t < t0 + 25 * 3600); B = L.burns(t[w], x[w], n[w]); F = [np.asarray(m.tebak(q, y, s, q[-1])) for m in (model_awal, model)]; out = []
    for h in N.HOURS:
        u = t0 + 3600 * h; i = np.where(t == u)[0]; out.append([float(np.linalg.norm(x[i[0], :3] - f[round((u - q[-1]) / 60) - 1][:3])) for f in F] if len(i) and not any(b < u for b in B) else None)
    return s, d, out

if __name__ == '__main__':
    S = {}
    with ThreadPoolExecutor(6) as ex:
        for q in ex.map(day, [(s, d) for s in ('cosmic2', 'paz') for d in DAYS]):
            for s, x in q: S.setdefault(s, []).append(x)
    for s, A in sorted(S.items()): A.sort(key=lambda x: x[0, 0]); print(f'{s}: {len(A)} arcs, two arcs at the same moment differ by {overlap(A):.3f} m (median)', flush=True)
    G = {s: stitch(A) for s, A in S.items()}
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(one, [(G[s], s, d) for d in STARTS for s in sorted(G)]))
    for r in R:
        if isinstance(r[2], str): print(r[0], f'{r[1]} Dec left out:', r[2])
    for j, h in enumerate(N.HOURS):
        z = np.array([r[2][j] for r in R if not isinstance(r[2], str) and r[2][j]]); f, b = np.median(z, axis=0)
        print(f'{h:2d} h ahead, {len(z)} forecasts: typical miss {f:.1f} m free model, {b:.1f} m better model ({100 * (1 - b / f):.0f}% less), better in {(z[:, 1] < z[:, 0]).sum()}')
