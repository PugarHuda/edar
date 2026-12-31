"""The hard days: do the forecasts, and their stated uncertainty, survive a solar storm?  python badai.py   (seconds, from data/badai.jsonl)
python badai.py hitung   makes that file again from public orbits (about 10 minutes)
November and December 2026 were calm (daily Ap at most 20 up to 23 December), so the blind test says nothing about storms. Here the same frozen models fly through the two
strongest storms of 2026 for which orbits are archived: 19-21 January (Ap 73, 144, 72) and 4 July (Ap 73); Ap from GFZ Potsdam. Two forecasts a day, files as they were out then.
Not a blind test: the models were made later. Their table of the slow changes of gravity starts in September 2026, so January uses the same season a year
later and July the nearest date. The calm days of the same weeks have that handicap too, so compare storm with calm."""
import json, sys
import numpy as np
import langit as L, nilai
FILE = 'data/badai.jsonl'; WEEKS = (('20260113T030000', 27), ('20260629T030000', 19)); STORMS = (('20260119T000000', '20260122T000000'), ('20260704T000000', '20260705T000000'))
stormy = lambda t: any(L.sec(a) <= t <= L.sec(b) for a, b in STORMS)

def season(t, lo, hi):
    """Day of the gravity table for time t: the same date a year later if that is in the table, else its nearest end."""
    d = np.mean(t) / 86400; d = d if d >= lo else d + 365; return min((d, lo, hi), key=lambda x: (not lo <= x <= hi, min(abs(x - d) % 365, 365 - abs(x - d) % 365)))

def one(a):
    import kalibrasi, model
    if not hasattr(model, 'real'):
        model.real, ep = model._koef, model.Z2['ep']
        def koef(n, t=None, s=None):                      # move the table, not the time: the tides need the real time
            if t is not None: model.Z2['ep'] = ep + np.mean(t) / 86400 - season(t, ep[0], ep[-1])
            return model.real(n, t, s)
        model._koef = koef
    return kalibrasi.satu(a)

def table(R):
    """rows (when, forecast, moments, median distance per lead time, size of the error / stated sigma along the track)"""
    SG = json.load(open('data/sigma_model.json')); out = []
    for when in ('calm', 'storm'):
        for who, name, sig in (('awal', 'free starter model', nilai.REF), ('serius', 'better model', SG), ('resmi', 'official GFZ prediction', None)):
            E = [[] for _ in nilai.HOURS]; Q = [[] for _ in nilai.HOURS]
            for r in R:
                for i, h in enumerate(nilai.HOURS):
                    if stormy(r['t0'] + h * 3600) != (when == 'storm') or not all(r.get(k) and r[k][i] for k in ('awal', 'serius')) or not (r.get(who) and r[who][i]): continue
                    e = r[who][i]; E[i].append(np.linalg.norm(e))
                    if sig: Q[i].append(abs(e[1]) / sig[r['sat']][i][1])
            out.append((when, name, sum(map(len, E)), [np.median(x) if x else np.nan for x in E], [1.4826 * np.median(x) if x else np.nan for x in Q]))
    return out

if __name__ == '__main__':
    if sys.argv[1:] == ['hitung']:
        from concurrent.futures import ProcessPoolExecutor
        A = [(s, L.sec(a) + 43200 * i) for a, n in WEEKS for i in range(n) for s in L.SATS]
        with ProcessPoolExecutor(4) as ex, open(FILE, 'w') as f:
            for r in ex.map(one, A): f.write(json.dumps(r) + '\n'); f.flush()
    R = [json.loads(l) for l in open(FILE)]
    for title, S in (('all five satellites', L.SATS), ('GRACE-FO and TerraSAR-X, which also have an official prediction', L.DIR)):
        T = table([r for r in R if r['sat'] in S]); print(f"\n{title}\n{'':32}moments   median distance in m after" + ''.join(f'{h:6} h' for h in nilai.HOURS) + '   error / stated sigma, along the track')
        for when, name, n, e, q in T:
            if name[0] != 'o' or S is L.DIR: print(f'{when:6}{name:26}{n:7}{"":29}' + ''.join(f'{x:8.1f}' for x in e) + ('   ' + ''.join(f'{x:6.1f}' for x in q) if name[0] != 'o' else ''))
