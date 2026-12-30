"""Second report card: GPS. python gps.py   -> data/rapor/gps.jsonl, data/rapor/gps.json   (daily, with rapor.py)
The International GNSS Service publishes a forecast of all GPS satellites four times a day, with a sigma per satellite, axis and moment
(ultra-rapid, second half), and a day later the orbit from measurements (rapid). Both are combinations of the same analysis centres, but the
second one has seen the data that the first one had to predict. Open files at BKG, no account. By the combination reports of the
service the sigma describes how well the centres agree, so this asks: is agreement between experts a good measure of how wrong they are?"""
import datetime as dt, gzip, json, pathlib, re, urllib.error
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import langit as L
URL = 'https://igs.bkg.bund.de/root_ftp/IGS/products/'; D = pathlib.Path(__file__).parent/'data/rapor'; BINS = [(0, 3), (3, 6), (6, 12), (12, 24)]

def sp3(txt: str) -> dict:
    """{(satellite, seconds): (position mm, sigma mm or None, predicted, manoeuvre)}; rows without a position are left out"""
    base = float(re.search(r'^%f\s+(\S+)', txt, re.M)[1]); out = {}; t = None
    for l in txt.split('\n'):
        if l[:2] == '* ': y, m, d, H, M, s = l[1:].split()[:6]; t = (dt.datetime(int(y), int(m), int(d), int(H), int(M)) - dt.datetime(2026, 1, 1)).total_seconds() + float(s)
        elif l[:2] == 'PG' and t is not None:
            x = np.array([float(l[4 + 14 * i:18 + 14 * i]) for i in range(3)]) * 1e6; l = l.ljust(80); n = [l[61 + 3 * i:63 + 3 * i].strip() for i in range(3)]
            if x.any(): out[l[1:4], t] = x, np.array([base**int(k) for k in n]) if all(n) else None, l[79] == 'P', l[78] == 'M'
    return out

def judge(F: dict, R: dict) -> list:
    """[[from, to, satellites, median miss mm, median stated sigma mm, true / stated size]] per lead time; lead times count from the last measured moment"""
    t0 = max(t for (_, t), v in F.items() if not v[2]); moved = {k[0] for S in (F, R) for k, v in S.items() if v[3]}; q = []
    for (s, t), (x, sg, pred, _) in F.items():
        if pred and sg is not None and s not in moved and (s, t) in R: q.append(((t - t0) / 3600, s, x - R[s, t][0], sg))
    out = []
    for a, b in BINS:
        w = [z for z in q if a < z[0] <= b]
        if w: e, g = np.array([z[2] for z in w]), np.array([z[3] for z in w]); out.append([a, b, len({z[1] for z in w}), round(float(np.median(np.linalg.norm(e, axis=1))), 1), round(float(np.median(g)), 1), round(1.4826 * float(np.median(abs(e / g))), 3)])
    return out

def files() -> tuple:
    """{start: url} of forecasts and of measured days, for the last three GPS weeks"""
    wk = (dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) - dt.datetime(1980, 1, 6)).days // 7; U, R = {}, {}
    for w in range(wk - 2, wk + 1):
        for f, kind, day in re.findall(r'"(IGS0OPS(ULT|RAP)_(\d{11})_\w+_15M_ORB\.SP3\.gz)"', L.get(f'{URL}{w}/').decode('latin1')): (U if kind == 'ULT' else R)[dt.datetime.strptime(day, '%Y%j%H%M')] = f'{URL}{w}/{f}'
    return U, R

def summary(rows):
    out = []
    for i, (a, b) in enumerate(BINS):
        w = [x for r in rows for x in r['q'] if x[0] == a]
        if w: out.append(dict(hours=[a, b], files=len(w), miss=round(float(np.median([x[3] for x in w])), 1), sigma=round(float(np.median([x[4] for x in w])), 1), ratio=round(float(np.median([x[5] for x in w])), 2), range=[round(float(v), 2) for v in np.percentile([x[5] for x in w], [10, 90])]))
    return out

if __name__ == '__main__':
    O = D/'gps.jsonl'; rows = [json.loads(l) for l in O.open()] if O.exists() else []; have = {r['forecast'] for r in rows}; U, R = files(); day = dt.timedelta(1)
    def one(t):
        need = sorted({(t + day + dt.timedelta(minutes=m)).replace(hour=0, minute=0) for m in (0, 1425)})      # the days that the predicted half touches
        if any(d not in R for d in need): return None
        try: return dict(start=t.strftime('%Y-%m-%d %H:%M'), forecast=U[t].split('/')[-1], measured=[R[d].split('/')[-1] for d in need], q=judge(sp3(gzip.decompress(L.get(U[t])).decode()), {k: v for d in need for k, v in sp3(gzip.decompress(L.get(R[d])).decode()).items()}))
        except (OSError, ValueError, TypeError, EOFError) as e: print(t, repr(e)[:120])
    with ThreadPoolExecutor(4) as ex: new = [r for r in ex.map(one, [t for t in sorted(U) if U[t].split('/')[-1] not in have]) if r]
    with O.open('a') as o: o.writelines(json.dumps(r) + '\n' for r in new)
    rows = sorted(rows + new, key=lambda r: r['start']); S = dict(first=rows[0]['start'], last=rows[-1]['start'], bins=summary(rows)); (D/'gps.json').write_text(json.dumps(S)); print(len(new), 'new'); print(*S['bins'], sep='\n')
