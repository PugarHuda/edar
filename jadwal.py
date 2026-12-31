"""Would five more satellites make the pay rules better on the clock of the live subnet?  python jadwal.py hitung (GitHub, ~15 minutes) ; python jadwal.py (seconds)
satelit_baru.py started its forecasts from data 5 hours old. The live rounds start at 03:05 and 15:05 UTC and the files of COSMIC-2 and PAZ come out at 04:40 and 05:02, so there the
data are 27 or 15 hours old. The rounds here are the 38 of the blind test, 2-21 December, so that they can be put together with the five satellites of today."""
import json, math, os, sys
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
import langit as L, nilai as N
FILE = 'data/jadwal.jsonl'; ROUNDS = [L.sec('20261202T030000') + 43200 * i for i in range(38)]
def newest(t0):
    """End of the newest day whose files are out (05:05 UTC the morning after)"""
    d = math.floor((t0 - 600 - 5 * 3600 - 300) / 86400) * 86400; return d

def one(a):
    import model, model_awal
    model.HZ = model_awal.HZ = 3240; (t, x, n), s, t0 = a; end = newest(t0); k = (t < end) & (t > end - 3.2 * 86400); q, y = t[k], x[k]; o = dict(sat=s, t0=t0)
    c = np.where(np.diff(q) > 60)[0]; c = c[-1] + 1 if len(c) else 0; q, y = q[c:], y[c:]
    if len(q) < 600: return o | {'galat': 'too little data since the last hole'}
    w = (t > q[-1] - 3600) & (t < t0 + 25 * 3600); B = L.burns(t[w], x[w], n[w]); o['umur'] = t0 - q[-1]
    try: F = [np.asarray(m.tebak(q, y, s, q[-1])) for m in (model_awal, model)]
    except Exception as e: return o | {'galat': repr(e)[:150]}
    for j, name in enumerate(('awal', 'serius')):
        o[name] = []
        for h in N.HOURS:
            u = t0 + 3600 * h; i = np.where(t == u)[0]; ok = len(i) and not any(b < u for b in B); o[name].append([round(v, 3) for v in N.rtn(x[i[0]], F[j][round((u - q[-1]) / 60) - 1][:3])] if ok else None)
    return o

def gain(R):
    """{round: log ratio of the misses, free over better model, mean over all moments}: what the position score measures"""
    size = lambda e: math.sqrt(sum(v * v for v in e)) + .1; by = {}
    for r in R:
        for a, b in zip(r.get('awal') or [], r.get('serius') or []):
            if a and b: by.setdefault(r['t0'], []).append(min(3, max(-3, math.log(size(a) / size(b)))))
    return {t: (sum(v), len(v)) for t, v in by.items()}

if __name__ == '__main__':
    if sys.argv[1:] == ['hitung']:
        from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
        import satelit_baru as B
        S = {}
        with ThreadPoolExecutor(6) as ex:
            for q in ex.map(B.day, [(s, d) for s in ('cosmic2', 'paz') for d in range(330, 358)]):
                for s, x in q: S.setdefault(s, []).append(x)
        for A in S.values(): A.sort(key=lambda x: x[0, 0])
        G = {s: B.stitch(A) for s, A in S.items()}
        with ProcessPoolExecutor(4) as ex, open(FILE, 'w') as f:
            for r in ex.map(one, [(G[s], s, t) for t in ROUNDS for s in sorted(G)]): f.write(json.dumps(r) + '\n'); f.flush()
    new = [json.loads(l) for l in open(FILE)]; old = [json.loads(l) for l in open('data/buta.jsonl')]
    print('five more satellites, live clock: median miss in metres\n' + f"{'':34}forecasts" + ''.join(f'{h:7} h' for h in N.HOURS))
    for hour, name in ((3, 'round of 03:05, data 27 h old'), (15, 'round of 15:05, data 15 h old')):
        for w, m in (('awal', 'free'), ('serius', 'better')):
            q = [r[w] for r in new if w in r and r['t0'] % 86400 == hour * 3600]; print(f'{name:30}{m:7}{len(q):6}' + ''.join(f"{np.median([np.linalg.norm(e[i]) for e in q if e[i]]):9.0f}" for i in range(5)))
    print('\nhow clearly a round shows that the better model is better (position)\n' + f"{'':34}rounds   mean gain   spread   t after 10 rounds"); A, B = gain(old), gain(new)
    for name, X in (('five satellites of today', (A,)), ('the five new ones', (B,)), ('all ten', (A, B))):
        v = np.array([sum(x[t][0] for x in X if t in x) / sum(x[t][1] for x in X if t in x) for t in ROUNDS if any(t in x for x in X)]); print(f'{name:34}{len(v):6}{v.mean():12.2f}{v.std(ddof=1):9.2f}{v.mean() / v.std(ddof=1) * 10**.5:12.1f}')
