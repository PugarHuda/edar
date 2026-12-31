"""Results of the subnet, in a form that anyone can check without a wallet, a node or our word.
python hasil.py ekspor FOLDER_OF_A_VALIDATOR NETUID   -> data/testnet/papan.json and the forecasts of every round,
                                                         also of rounds that nobody can know the answer to yet
python hasil.py periksa [ROUND]                       scores the published forecasts again, from the public orbit files"""
import hashlib, json, math, pathlib, sys
import langit as L
import nilai, ramal
from nilai import HOURS, LANES, SATS, Board, unpack
from tabrakan import DRAND, GRACE
D = pathlib.Path(__file__).parent/'data/testnet'; LAG = 8 * 3600                       # as in rantai.py
def start(r): return math.ceil(L.from_unix(DRAND + 3 * (r + 2 * GRACE - 1)) / 60) * 60  # as in rantai.py, without bittensor

def truths(r, truth): t0 = start(r); return {s: truth(s, t0, [h * 3600 for h in HOURS], t0 + max(HOURS) * 3600 + LAG) for s in SATS}
def misfit(f, T):
    """error / stated sigma, for every moment and axis: [[radial, along, across], ...]"""
    return [[round(e / x, 3) for e, x in zip(nilai.rtn(T[s][i], f[s][i][:3]), f[s][i][3:])] for s in SATS if s in f for i in range(len(HOURS)) if T[s][i] is not None]

def export(folder, netuid, truth=L.truth):
    from gudang import Store
    S = Store(folder); d = json.loads(S.get((S.dir/'HEAD').read_text())); B = Board(d['since'], d['rounds']); done = {r for r, *_ in B.rounds}; wait = {int(r): {h: v[0] for h, v in e.items()} for r, e in d['pending'].items()}; F = {}
    for p in S.dir.iterdir():
        b = S.get(p.name)
        try: j = json.loads(b or b''); r, h = j['round'], j['hotkey']
        except (ValueError, KeyError, TypeError): continue          # state files and strangers' junk
        if j.get('edar') == 1 and (r in done or wait.get(r, {}).get(h) == p.name) and unpack(b, r, h): F.setdefault(r, {})[h] = b.decode()
    (D/'ronde').mkdir(parents=True, exist_ok=True)
    for r, f in F.items(): (D/f'ronde/{r}.json').write_text(json.dumps(f, sort_keys=True))
    old = json.loads((D/'papan.json').read_text()).get('misfit', {}) if (D/'papan.json').exists() else {}; Z = {}
    for r, f in ((r, f) for r, f in F.items() if r in done):        # shown on the page only; the scores never depend on this
        try: Z[str(r)] = old.get(str(r)) or (lambda T: {h: misfit(unpack(b.encode(), r, h), T) for h, b in f.items()})(truths(r, truth))
        except Exception as e: print('no misfit for round', r, repr(e)[:100])
    out = dict(misfit=Z, netuid=int(netuid), waiting=sorted(map(int, d['pending'])), rounds=[dict(round=r, start=L.stamp(start(r), '%Y-%m-%d %H:%M'), scores=s, yardstick=b) for r, s, b in B.rounds],
               pay={l: B.pay(l) for l in LANES}, need=nilai.MIN_N)
    (D/'papan.json').write_text(json.dumps(out)); print(len(out['rounds']), 'settled rounds,', len(out['waiting']), 'waiting')

def check(only=None, truth=L.truth, bar=ramal.yardstick):
    """Number of scores that differ from the published ones, the yardstick included."""
    bad = n = 0
    for x in json.loads((D/'papan.json').read_text())['rounds']:
        r = x['round']
        if only and r != only: continue
        T = truths(r, truth); f = json.loads((D/f'ronde/{r}.json').read_text())
        y = nilai.score(bar(start(r)), T); ok = all(abs(y[l] - v) < 2e-3 for l, v in zip(LANES, x['yardstick'])); bad += not ok; n += 1; print(r, 'yardstick', 'same' if ok else 'DIFFERENT', y)
        for h, s in x['scores'].items():
            q = nilai.score(unpack(f[h].encode(), r, h), T) if h in f else None; ok = q is not None and all(abs(q[l] - v) < 1e-4 for l, v in zip(LANES, s)); bad += not ok; n += 1
            print(r, h[:8], 'same' if ok else 'DIFFERENT', q, '| sha256 on chain should be', hashlib.sha256(f.get(h, '').encode()).hexdigest())
    print(n, 'scores checked,', bad, 'different'); return bad

if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'ekspor': export(*sys.argv[2:])
    elif len(sys.argv) in (2, 3) and sys.argv[1] == 'periksa': sys.exit(check(*map(int, sys.argv[2:])) > 0)
    else: sys.exit(__doc__)
