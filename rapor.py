"""Report card: is the uncertainty that Starlink publishes honest? python rapor.py   (every 8 hours, see .github/workflows/rapor.yml)
Every run takes 100 random satellites and notes the name of their newest forecast. Later runs compare those forecasts with the start of a
newer file of the same satellite. File names are kept, and the operator leaves old files online for days, so anyone can redo a line.
The newer file comes from the operator too: this shows whether the forecasts agree with themselves, it is not an independent measurement."""
import json, pathlib, random, sys, time
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import langit as L
from tabrakan import frame, get, parse
from realisme import d2, realism, verdict
D = pathlib.Path(__file__).parent/'data/rapor'; N = 100; KEEP = 27 * 3600; ROW = 473  # bytes per minute in a file
sat = lambda f: f.split('_')[1]; made = lambda f: int(f.split('_')[5])                # seconds, grows with every new file

def compare(old, new):
    """[hours ahead, error radial/along/across (m), stated sigma (m), sigma of the newer file (m)], None if the old file ends too early"""
    k = parse(get(new, 0, 2500))[0]; t = k[0]; t0 = parse(get(old, 0, 2500))[0, 0]; at = int((t - t0) / 60 * ROW)
    for w in (6000, 40000):  # the rows are not exactly equally long
        o = parse(get(old, max(0, at - w), at + w))
        if len(o) > 8 and o[3, 0] <= t <= o[-4, 0]:
            p = L.at(o[:, :7], np.array([t]))[0]; e = frame(k[None, 1:7])[0] @ (p[:3] - k[1:4]); s = o[np.argmin(abs(o[:, 0] - t)), 7:10]
            return [round((t - t0) / 3600, 2), *(np.round(q, 2).tolist() for q in (e, s, k[7:10]))]

def ratio(e, s):
    """true / stated size of the error, per axis: 1 is honest, below 1 too careful, above 1 too sure. A median, so a few engine burns do not decide."""
    return 1.4826 * np.median(abs(np.array(e) / np.array(s)), 0)

def summary(rows):
    """[{day, hours, n, miss, ratio, sigma}] per UTC day and lead time; groups under 30 are left out"""
    out = {}
    for r in rows: h = min((8, 16, 24), key=lambda c: abs(c - r['c'][0])); out.setdefault((r['day'], h), []).append(r['c'])
    return [dict(day=d, hours=h, n=len(c), miss=round(float(np.median([np.linalg.norm(x[1]) for x in c])), 1), ratio=ratio([x[1] for x in c], [x[2] for x in c]).round(3).tolist(),
                 sigma=np.median([x[2] for x in c], 0).round(1).tolist()) for (d, h), c in sorted(out.items()) if len(c) >= 30]

def nasa(rows):
    """NASA's test on the whole position (realisme.py) per lead time, all days together, next to the ratio per axis: faults in two directions can hide each other in one number"""
    G = {}
    for r in rows: G.setdefault(min((8, 16, 24), key=lambda c: abs(c - r['c'][0])), []).append(r['c'])
    return [dict(hours=h, **(x := realism([d2(k[1], k[2]) for k in c])), verdict=verdict(x), ratio=ratio([k[1] for k in c], [k[2] for k in c]).round(2).tolist()) for h, c in sorted(G.items()) if len(c) >= 50]

def load(): return [json.loads(l) for f in sorted(D.glob('20*.jsonl')) for l in f.open()]

def run(now):
    D.mkdir(parents=True, exist_ok=True); Q = D/'antre.json'; queue = json.loads(Q.read_text()) if Q.exists() else []; M = {sat(f): f for f in get('MANIFEST.txt').split()}
    have = {(r['old'], r['new']) for r in load()}; todo = [(f, M[sat(f)]) for q in queue for f in q[1] if sat(f) in M and made(M[sat(f)]) > made(f) and (f, M[sat(f)]) not in have]
    def one(p):
        try: c = compare(*p); return c and dict(old=p[0], new=p[1], c=c)
        except Exception as e: return repr(e)[:100]
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(one, todo))
    good = [r for r in R if isinstance(r, dict)]; day = time.strftime('%Y-%m-%d', time.gmtime(now))
    with (D/f'{day}.jsonl').open('a') as o: o.writelines(json.dumps(dict(day=day, **r)) + '\n' for r in good)
    queue = [q for q in queue if now - q[0] < KEEP] + [[int(now), random.sample(sorted(M.values()), N)]]; Q.write_text(json.dumps(queue))
    print(len(M), 'satellites,', len(todo), 'compared,', len(good), 'ok', {r for r in R if isinstance(r, str)}); return len(todo), len(good)

if __name__ == '__main__':
    todo, good = run(time.time()); S = summary(load()); (D/'ringkas.json').write_text(json.dumps(S)); Q = nasa(load()); (D/'nasa.json').write_text(json.dumps(Q)); print(*S[-6:], *Q, sep='\n')
    if todo and good < .8 * todo: sys.exit('too many failures')
