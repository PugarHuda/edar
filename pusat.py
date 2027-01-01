"""Third report card: the GPS centres one by one. python pusat.py   -> data/rapor/pusat.jsonl, data/rapor/pusat.json   (daily, with rapor.py)
Five centres hand in their own ultra-rapid orbit to the International GNSS Service: 24 hours from measurements and 24 hours of forecast, with an
accuracy code per satellite. By the format (SP3-d, pages 15 and 20) the code is 2^n mm, "should represent one standard deviation and be based on the orbital
error in the entire file". So that is what we measure: the root mean square error of the whole file per satellite, against the rapid orbits of the service a day later.
A turn that all satellites share is a difference between reference frames, not between orbits; the service takes it out when it combines the
centres. It is shown apart. The rapid orbits are made by the same centres from more data, so this is a fair yardstick for forecasts, not an outside measurement."""
import datetime as dt, gzip, json, pathlib, re
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import langit as L
from gps import URL, sp3
AC = 'https://igs.bkg.bund.de/root_ftp/IGSac/products/'; D = pathlib.Path(__file__).parent/'data/rapor'; DAYS = 21
NAMES = dict(COD='CODE, University of Bern', EMR='Natural Resources Canada', ESA='European Space Agency', GFZ='GFZ Potsdam', USN='US Naval Observatory')
week = lambda d: (d - dt.date(1980, 1, 6)).days // 7

def codes(txt) -> dict:
    """{satellite: stated sigma in mm}; 0 means unknown and is left out"""
    ids, ac = (''.join(l[9:60].ljust(51) for l in txt.split('\n') if l[:2] == k) for k in ('+ ', '++'))
    return {ids[i:i + 3]: 2. ** int(ac[i:i + 3]) for i in range(0, len(ids), 3) if ids[i] == 'G' and int(ac[i:i + 3])}

def unturn(E, Y):
    """Errors without the small turn that all satellites share at this moment"""
    A = np.concatenate([[[0, y[2], -y[1]], [-y[2], 0, y[0]], [y[1], -y[0], 0]] for y in Y]); return E - (A @ np.linalg.lstsq(A, E.ravel(), rcond=None)[0]).reshape(-1, 3)

def judge(txt, R):
    """Median over the satellites of: true size of the error per axis (mm), stated size, and true / stated; `plain`: with the shared turn left in"""
    F = sp3(txt); C = codes(txt); moved = {k[0] for S in (F, R) for k, v in S.items() if v[3]}; at = {}
    for (s, t), v in F.items():
        if s in C and s not in moved and (s, t) in R: at.setdefault(t, []).append((s, v[0], R[s, t][0]))
    e = {}
    for w in at.values():
        if len(w) < 8: continue
        Y = np.array([x[2] for x in w]); E = np.array([x[1] for x in w]) - Y
        for (s, *_), a, b in zip(w, unturn(E, Y), E): e.setdefault(s, []).append((a, b))
    if not e: return None
    z = np.array([[*np.sqrt(np.mean(np.square(v), (0, 2))), C[s]] for s, v in e.items()]); m = lambda x: round(float(np.median(x)), 2)
    return dict(sats=len(z), mm=m(z[:, 0]), stated=m(z[:, 2]), whole=m(z[:, 0] / z[:, 2]), plain=m(z[:, 1] / z[:, 2]))

def verdict(x) -> str:
    """x: true / stated per axis. The code has steps of two, and the format does not say whether it is per axis or for all three together (then x is 1.7 times as large)"""
    return 'too sure' if x > 1.5 else 'too careful' if x * 3**.5 < .67 else 'about right'

def summary(rows) -> list:
    out = []
    for c, n in NAMES.items():
        w = [r for r in rows if r['centre'] == c]; m = lambda k: round(float(np.median([r[k] for r in w])), 2)
        if w: out.append(dict(centre=c, name=n, files=len(w), **{k: m(k) for k in ('mm', 'stated', 'whole', 'plain')}, range=[min(r['whole'] for r in w), max(r['whole'] for r in w)], verdict=verdict(m('whole')), last=max(r['day'] for r in w)))
    return out

if __name__ == '__main__':
    O = D/'pusat.jsonl'; rows = [json.loads(l) for l in O.open()] if O.exists() else []; have = {(r['centre'], r['day']) for r in rows}; now = dt.datetime.now(dt.timezone.utc).date(); new = []
    url = lambda d: f'{URL}{week(d)}/IGS0OPSRAP_{d:%Y%j}0000_01D_15M_ORB.SP3.gz'; file = lambda c, d: f'{c}0OPSULT_{d:%Y%j}0000_02D_05M_ORB.SP3.gz'
    for d in (now - dt.timedelta(i) for i in range(DAYS, 1, -1)):
        todo = [c for c in NAMES if (c, str(d)) not in have]; pair = [L.get(url(x)) for x in (d, d + dt.timedelta(1))] if todo else [None]
        if not all(pair): continue
        R = {k: v for b in pair for k, v in sp3(gzip.decompress(b).decode()).items()}
        def one(c):
            try: b = L.get(f'{AC}{week(d)}/{file(c, d)}'); q = b and judge(gzip.decompress(b).decode(), R); return q and dict(centre=c, day=str(d), file=file(c, d), **q)
            except (OSError, ValueError, EOFError) as e: print(c, d, repr(e)[:100])
        with ThreadPoolExecutor(3) as ex: got = [r for r in ex.map(one, todo) if r]
        new += got
        with O.open('a') as o: o.writelines(json.dumps(r) + '\n' for r in got)
    S = summary(rows + new); (D/'pusat.json').write_text(json.dumps(S)); print(len(new), 'new'); print(*S, sep='\n')
