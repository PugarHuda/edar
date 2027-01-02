"""What we expect of our own miner on the testnet, written down before the first round was settled.
python janji.py        the expectation, from the seasons of November and December 2026 (seconds; log in bukti-janji.txt)
python janji.py putus  the same expectation with the third and the fourth round missed, as happened (log in bukti-janji-putus.txt)
python janji.py baru   the same two rounds missed, and the rules of 1 January: miner and yardstick state the correlation of their misses, the miner from the fifth round on (log in bukti-janji-baru.txt)
python janji.py esa    the same again, if GFZ stays away the whole time: every round judged by the two Sentinels only (log in bukti-janji-esa.txt)
python janji.py kini   like `baru`, with the pay rule of 2 January, stricter after a test from outside (log in bukti-janji-kini.txt); `kini-esa`: like `esa`. The four before keep the rule of their day
python janji.py halaman   the live numbers next to these last two -> data/testnet/janji.json for papan.html
python janji.py jalur  the path to those numbers, round by round, and how often we would be behind on the way -> data/jalur.json for papan.html
python janji.py cek    the same numbers from the live rounds, next to the published expectation (`cek putus`, `cek baru`, `cek esa`, `cek kini`, `cek kini-esa`: next to the later ones)
Every stretch of 24 rounds in those seasons is played with the real pay rules, against the free starter model, each time from an empty table. The range is the lowest and the
highest result of these stretches. They overlap and come from two calm months only, so a storm, an outage or plain luck can still lead outside. A miss will be shown as a miss."""
import json, re, sys
import numpy as np
import hoki, jujur, langit as L, nilai as N
LENGTH = 24; FILE = 'bukti-janji.txt'
GONE = (2, 3)     # the live rounds 35308800 and 35323200 got no forecast: GFZ could not be reached and our miner waited for it
NAMES = ['position: mean lead over the free model (nats)', 'position: rounds better than the free model', 'position: paid for the first time in round', 'position: share of the pot after 24 rounds',
         'honesty: mean score', 'honesty: share of the pot after 24 rounds']

def rule_of(case):
    if not case.startswith('kini'): N.Board, N.T99 = hoki.FirstDay, hoki.T1

def result(o) -> list:
    """o: [({lane: score of the miner}, {lane: score of the yardstick})] per round -> the numbers of NAMES. First pay 'later' = LENGTH + 1"""
    B = N.Board(); first = LENGTH + 1
    for k, (m, y) in enumerate(o):
        B.add(k, {} if m is None else {'m': m}, {'m': ''}, None, y)
        if first > LENGTH and B.pay('posisi').get('m', 0) > 0: first = k + 1
    m = [a or {l: y[l] - N.MISS for l in N.LANES} for a, y in o]; d = [a['posisi'] - y['posisi'] for a, (_, y) in zip(m, o)]
    return [float(np.mean(d)), sum(x > 0 for x in d), first, B.pay('posisi').get('m', 0.), float(np.mean([a['yakin'] for a in m])), B.pay('yakin').get('m', 0.)]

def season(name, past, prior, lean=False, sats=N.SATS) -> list:
    ap = [(L.sec(d + 'T000000') + 10800 * (i + 1), v) for d, x in json.load(open('data/ap.json')).items() for i, v in enumerate(x) if v >= 0]
    M = json.load(open('data/miring.json')); R = [json.loads(l) for l in open(f'data/{name}.jsonl')]; A = past + jujur.backtest(f'{name}.jsonl'); out = []
    for t in sorted({r['t0'] for r in R}):
        q = [r for r in R if r['t0'] == t and r.get('serius') and r['sat'] in sats]; S = jujur.sigmas([h for h in A if h['t0'] <= t - 32 * 3600], t - 1800, prior, ap=ap, lean=lean); z = []
        for who, sig in (('serius', S), ('awal', {s: [[*x, c] for x, c in zip(N.REF[s], M[s])] for s in M} if lean else N.REF)): x = [N.item(r[who][i], sig[r['sat']][i], N.REF[r['sat']][i]) for r in q for i in range(5) if r['serius'][i] and r[who][i]]; z.append({l: sum(v[l] for v in x) / len(x) for l in N.LANES} if x else None)
        if z[0]: out.append(z)
    return out

def live(d):
    """(rounds so far, the numbers of NAMES for the miner with the most rounds, or None while it is too early)"""
    R = d['rounds'][:LENGTH]; h = max({h for x in R for h in x['scores']}, key=lambda h: sum(h in x['scores'] for x in R), default=None)
    return len(R), result([(dict(zip(N.LANES, x['scores'][h])) if h in x['scores'] else None, dict(zip(N.LANES, x['yardstick']))) for x in R]) if len(R) >= N.MIN_N else None
told = lambda file: re.findall(r'(-?[\d.]+) to (-?[\d.]+|later)\s*$', open(file).read(), re.M)

def stretches(case='') -> list:
    """[[(miner or None when it missed the round, yardstick)] * LENGTH]: every stretch of past rounds under the circumstances of `case`"""
    half = {s: [[x / 2 for x in r] for r in v] for s, v in N.REF.items()}; new = case in ('baru', 'esa', 'kini', 'kini-esa'); sats = [s for s in N.SATS if not case.endswith('esa') or L.SOURCE[s] == 'esa']
    play = lambda lean: [season('kalibrasi', [], half, lean, sats), season('buta', jujur.backtest('kalibrasi.jsonl'), json.load(open('data/sigma_model.json')), lean, sats)]; S = play(False)
    if new: S = [[(*x, *z) for x, z in zip(a, b)] for a, b in zip(S, play(True))]      # (old miner, old yardstick, new miner, new yardstick)
    gone = GONE if case else ()
    return [[(None if k in gone else x[0] if len(x) == 2 or k < 4 else x[2], x[-1]) for k, x in enumerate(o[i:i + LENGTH])] for o in S for i in range(len(o) - LENGTH + 1)]

def path(Q) -> dict:
    """Running mean of the lead per lane after 1, 2, ... rounds: [lowest, middle, highest] of all stretches, and the share of stretches that were behind the free model then"""
    out = {}
    for l in N.LANES:
        M = np.array([np.cumsum([(y[l] - N.MISS if m is None else m[l]) - (y[l] if l == 'posisi' else 0) for m, y in q]) / np.arange(1, LENGTH + 1) for q in Q])
        out[l] = dict(band=np.quantile(M, [0, .5, 1], axis=0).T.round(2).tolist(), behind=(M < 0).mean(0).round(2).tolist())
    return out

def show(v, k): return 'later' if k == 2 and v > LENGTH else f'{v:.0f}' if k in (1, 2) else f'{v:.2f}'

if __name__ == '__main__':
    if sys.argv[1:] == ['halaman']:
        n, q = live(json.load(open('data/testnet/papan.json'))); E = [[' to '.join(x) for x in told(f'bukti-janji-{f}.txt')] for f in ('kini', 'kini-esa')]
        json.dump(dict(rounds=n, length=LENGTH, need=N.MIN_N, rows=[[m, show(q[k], k) if q else None, a, b] for k, (m, a, b) in enumerate(zip(NAMES, *E))]), open('data/testnet/janji.json', 'w')); sys.exit()
    if sys.argv[1:] == ['jalur']:
        json.dump(dict(miss=N.MISS, five=path(stretches('baru')), two=path(stretches('esa'))), open('data/jalur.json', 'w')); sys.exit()
    if sys.argv[1:2] == ['cek']:
        FILE = f'bukti-janji-{sys.argv[2]}.txt' if sys.argv[2:] in (['putus'], ['baru'], ['esa'], ['kini'], ['kini-esa']) else FILE; rule_of(''.join(sys.argv[2:]))
        n, q = live(json.load(open('data/testnet/papan.json'))); print(n, 'of', LENGTH, 'rounds settled')
        if not q: sys.exit(f'too early: at least {N.MIN_N} rounds are needed')
        for k, (m, v, (a, b)) in enumerate(zip(NAMES, q, told(FILE))):
            f = lambda x: LENGTH + 1 if x == 'later' else float(x); say = '' if n < LENGTH else 'as expected' if f(a) - .005 <= v <= f(b) + .005 else 'OUTSIDE'; print(f'{m:50}{show(v, k):>7}   expected {a} to {b}   {say}')
        sys.exit()
    case = ''.join(sys.argv[1:]); rule_of(case); gone = case; new = case in ('baru', 'esa', 'kini', 'kini-esa'); sats = [s for s in N.SATS if not case.endswith('esa') or L.SOURCE[s] == 'esa']; Q = np.array([result(q) for q in stretches(case)])
    print(f'our miner after the first {LENGTH} testnet rounds, from {len(Q)} stretches of past rounds{", rounds 3 and 4 missed" if gone else ""}{", rules of 2 January" if case.startswith("kini") else ", rules of 1 January" if new else ""}{", two Sentinels only" if len(sats) < len(N.SATS) else ""}\n{"":50} median   lowest to highest')
    for k, n in enumerate(NAMES): print(f'{n:50}{show(np.median(Q[:, k]), k):>7}   {show(Q[:, k].min(), k)} to {show(Q[:, k].max(), k)}')
