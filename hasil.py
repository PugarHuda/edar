"""Results of the subnet, in a form that anyone can check without a wallet, a node or our word.
python hasil.py ekspor FOLDER_OF_A_VALIDATOR NETUID   -> data/testnet/papan.json and the forecasts of every round,
                                                         also of rounds that nobody can know the answer to yet
python hasil.py periksa [ROUND]                       scores the published forecasts again, from the public orbit files"""
import gzip, hashlib, json, math, pathlib, re, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import langit as L
import nilai, ramal
from nilai import HOURS, LANES, SATS, Board, unpack
from tabrakan import DRAND, GRACE
D = pathlib.Path(__file__).parent/'data/testnet'; LAG = 8 * 3600                       # as in rantai.py
def start(r): return math.ceil(L.from_unix(DRAND + 3 * (r + 2 * GRACE - 1)) / 60) * 60  # as in rantai.py, without bittensor

def truths(r, truth, away=()):
    t0 = start(r); return {s: [None] * len(HOURS) if L.SOURCE[s] in away else truth(s, t0, [h * 3600 for h in HOURS], t0 + max(HOURS) * 3600 + LAG) for s in SATS}
def misfit(f, T):
    """error / stated sigma and that sigma in metres, for every moment: [[radial, along, across, s_radial, s_along, s_across, hours ahead], ...]"""
    return [[*(round(e / x, 3) for e, x in zip(nilai.rtn(T[s][i], f[s][i][:3]), f[s][i][3:])), *(round(x, 2) for x in f[s][i][3:6]), HOURS[i]] for s in SATS if s in f for i in range(len(HOURS)) if T[s][i] is not None]

def sources(r, away=()) -> dict:
    """{name of a public orbit file: SHA-256}: all files that the truth of this round is read from. If ESA or GFZ ever replaces one, anybody can see that it is another file"""
    t0 = start(r); U = sorted({f[3] for s in SATS if L.SOURCE[s] not in away for f in L.files(s, t0 - L.PRE, t0 + max(HOURS) * 3600 + 600, t0 + max(HOURS) * 3600 + LAG)})
    with ThreadPoolExecutor(6) as ex: B = list(ex.map(L.get, U))
    if not all(B): raise OSError('a listed orbit file is gone')
    return {u.rsplit('/', 1)[1]: hashlib.sha256(b).hexdigest() for u, b in zip(U, B)}

def newest(sat, now):
    """(folder, name) of the official GFZ prediction (CPF, made for laser stations) that was out at `now`, or None."""
    x = []
    for y in sorted({L.stamp(now - 3 * 86400, '%Y'), L.stamp(now, '%Y')}) if sat in L.DIR else []:
        u = f'{L.GFZ}{L.DIR[sat]}/PRD/CPF/{y}/'; x += [(u, *a) for a in re.findall(r'href="(\w+_(\d{8})\.\d\.cpf\.gz)".*?(\d{4}-\d\d-\d\d \d\d:\d\d)', L.get(u).decode())]
    x = [a[:2] for a in x if L.sec(a[3], '%Y-%m-%d %H:%M') <= now and L.sec(a[2], '%Y%m%d') > now - 3 * 86400]; return x[-1] if x else None

def official(sat, now, t0):
    """Positions [[x, y, z] per lead time] of that prediction, or None."""
    n = newest(sat, now)
    if not n: return None
    p = [l.split() for l in gzip.decompress(L.get(''.join(n))).decode().splitlines() if l.startswith('10 ')]
    x = np.array([[(int(r[2]) - 61041) * 86400 + float(r[3]), *map(float, r[5:8])] for r in p]); return L.at(x, np.array([t0 + h * 3600 for h in HOURS], float)).tolist()

def misses(sets, T):
    """{who: {sat: [distance to the measured position in metres, or None, per lead time]}}"""
    return {w: {s: [None if y is None else round(math.dist(p[:3], y[:3]), 2) for p, y in zip(f[s], T[s])] for s in SATS if f.get(s)} for w, f in sets.items()}

def export(folder, netuid, truth=L.truth, bar=ramal.yardstick, gfz=official, air=ramal.activity, prints=sources):
    from gudang import Store
    S = Store(folder); d = json.loads(S.get((S.dir/'HEAD').read_text())); B = Board(d['since'], d['rounds']); done = {r for r, *_ in B.rounds}
    for p in S.dir.glob('round-*.json'):                            # collected, but the state waits for an older round
        if (r := int(p.stem[6:])) > d['round']: d['pending'][str(r)] = json.loads(p.read_text())[1]
    wait = {int(r): {h: v[0] for h, v in e.items()} for r, e in d['pending'].items()}; F = {}
    for p in S.dir.iterdir():
        b = S.get(p.name)
        try: j = json.loads(b or b''); r, h = j['round'], j['hotkey']
        except (ValueError, KeyError, TypeError): continue          # state files and strangers' junk
        if j.get('edar') == 1 and (r in done or wait.get(r, {}).get(h) == p.name) and unpack(b, r, h): F.setdefault(r, {})[h] = b.decode()
    (D/'ronde').mkdir(parents=True, exist_ok=True)
    for r, f in F.items(): (D/f'ronde/{r}.json').write_text(json.dumps(f, sort_keys=True))
    # the state of a round is sealed on chain until the next round; then it is published, so that anyone can compare it (awasi.py)
    q = S.dir/'states.json'; mine = json.loads(q.read_text()) if q.exists() else {}; mine[str(d['round'])] = (S.dir/'HEAD').read_text(); q.write_text(json.dumps(mine)); (D/'state').mkdir(exist_ok=True)
    for r in sorted(map(int, mine))[-3:]:
        if r < d['round'] or time.time() > DRAND + 3 * (r + 14500): (D/f'state/{r}.json').write_bytes(S.get(mine[str(r)]))
    old = json.loads((D/'papan.json').read_text()) if (D/'papan.json').exists() else {}; Z, M, W = ({r: v for r, v in old.get(k, {}).items() if int(r) in done} for k in ('misfit', 'miss', 'ap'))
    for r, f in ((r, f) for r, f in F.items() if r in done):        # shown on the page only; the scores never depend on this
        if str(r) in M: continue
        try:
            gone = d.get('away', {}).get(str(r), []); T = truths(r, truth, gone); t0 = start(r); q = {h: unpack(b.encode(), r, h) for h, b in f.items()}
            free = bar(t0, [s for s in SATS if L.SOURCE[s] not in gone]); M[str(r)] = misses({**q, 'free': free, 'official': {s: gfz(s, t0 - ramal.AGE, t0) for s in SATS if L.SOURCE[s] not in gone}}, T); Z[str(r)] = {h: misfit(v, T) for h, v in {**q, 'free': free}.items()}
            (D/'benar').mkdir(exist_ok=True); (D/f'benar/{r}.json').write_text(json.dumps(dict(start=start(r), truth={s: [None if x is None else list(map(float, x)) for x in v] for s, v in T.items()}, free=free, sources=prints(r, gone))))      # for ronde.html
        except Exception as e: print('round not measured yet:', r, repr(e)[:100])
    for r in sorted(done - set(map(int, W))):                        # strongest ap (3-hourly storm index) during the flight
        if q := [v for e, v in air(start(r) + 97200, 2) if start(r) < e < start(r) + 97200]: W[str(r)] = max(q)
    out = dict(since=B.since, away=d.get('away', {}), misfit=Z, miss=M, ap=W, netuid=int(netuid), waiting=sorted(map(int, d['pending'])), entries={r: len(e) for r, e in d['pending'].items()}, rounds=[dict(round=r, start=L.stamp(start(r), '%Y-%m-%d %H:%M'), scores=s, yardstick=b) for r, s, b in B.rounds],
               pay={l: B.pay(l) for l in LANES}, need=nilai.MIN_N)
    (D/'papan.json').write_text(json.dumps(out)); print(len(out['rounds']), 'settled rounds,', len(out['waiting']), 'waiting')

def check(only=None, truth=L.truth, bar=ramal.yardstick, prints=sources):
    """Number of scores that differ from the published ones, the yardstick included."""
    bad = n = 0
    P = json.loads((D/'papan.json').read_text())
    for x in P['rounds']:
        r = x['round']
        if only and r != only: continue
        gone = P.get('away', {}).get(str(r), []); T = truths(r, truth, gone); free = bar(start(r), [s for s in SATS if L.SOURCE[s] not in gone]); f = json.loads((D/f'ronde/{r}.json').read_text())
        y = nilai.score(free, T, free); ok = all(abs(y[l] - v) < 2e-3 for l, v in zip(LANES, x['yardstick'])); bad += not ok; n += 1; print(r, 'yardstick', 'same' if ok else 'DIFFERENT', y)
        for h, s in x['scores'].items():
            q = nilai.score(unpack(f[h].encode(), r, h), T, free) if h in f else None; ok = q is not None and all(abs(q[l] - v) < 1e-4 for l, v in zip(LANES, s)); bad += not ok; n += 1
            print(r, h[:8], 'same' if ok else 'DIFFERENT', q, '| sha256 on chain should be', hashlib.sha256(f.get(h, '').encode()).hexdigest())
        if only and (was := json.loads((D/f'benar/{r}.json').read_text()).get('sources')):       # many downloads, so only when one round is asked for
            new = prints(r, gone); odd = sorted(k for k in was.keys() | new.keys() if was.get(k) != new.get(k)); print(len(was), 'orbit files,', 'all the same as when the round was scored' if not odd else 'CHANGED SINCE: ' + ' '.join(odd))
    print(n, 'scores checked,', bad, 'different'); return bad

if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'ekspor': export(*sys.argv[2:])
    elif len(sys.argv) in (2, 3) and sys.argv[1] == 'periksa': sys.exit(check(*map(int, sys.argv[2:])) > 0)
    else: sys.exit(__doc__)
