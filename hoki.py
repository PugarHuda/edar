"""Is "proven at 99%" really 99%, and what does a stricter proof cost?  python hoki.py   (under a minute; log in bukti-hoki.txt)
A lead is certain down to mean - c(n) * standard error over n rounds. Five rules:
  normal         all rounds since the account joined, c = 2.33 at every n (our rule until 31 Dec 2026)
  student        the same, c from the t table at 99% (our rule until 2 Jan 2027). An owner could start the same forecast on several days and be paid for the best one
  best start     the newest rounds, as many as suit the account best, 6 or more, so that starting again brings nothing. No correction: too many lucky ones
  split by 7     the same, with the 1% split by 7 (our rule now). Found with 7 as the smallest whole number that keeps 1% at every number of rounds
  every look     best start at 0.01%, so that a miner without any skill hardly ever passes in a season of 60 rounds, looked at every round"""
import json, math
import numpy as np
import nilai as N, serangan as A
T1 = [31.821, 6.965, 4.541, 3.747, 3.365, 3.143, 2.998, 2.896, 2.821, 2.764, 2.718, 2.681, 2.65, 2.624, 2.602, 2.583, 2.567, 2.552, 2.539, 2.528, 2.518, 2.508, 2.5, 2.492, 2.485, 2.479, 2.473]     # 99%
T01 = [3183.099, 70.7, 22.204, 13.034, 9.678, 8.025, 7.063, 6.442, 6.01, 5.694, 5.453, 5.263, 5.111, 4.985, 4.88, 4.791, 4.714, 4.648, 4.59, 4.539, 4.493, 4.452, 4.415, 4.382, 4.352, 4.324, 4.299]  # 99.99%
T1, T01 = (dict(enumerate(t, 2)) for t in (T1, T01))

class FirstDay(N.Board):
    """The rule until 2 January 2027: every account is judged over all its rounds, from its own first day"""
    def lead(self, h, best, k):
        val = lambda h, s, b: s[h][k] if h in s else b[k] - N.MISS
        def sure(bar):
            d = [val(h, s, b) - bar(s, b) for r, s, b in self.rounds if r >= self.since[h][0]]; n = len(d)
            if n < N.MIN_N: return 0.
            m = sum(d) / n; return m - N.T99[n] * math.sqrt(sum((x - m)**2 for x in d) / (n - 1) / n)
        return sure(lambda s, b: val(best, s, b)) if best else min(sure(lambda s, b: 0.), sure(lambda s, b: b[k]))

NEW = N.Board; RULES = {'normal': (dict.fromkeys(T1, 2.33), FirstDay), 'student': (T1, FirstDay), 'best start': (T1, NEW), 'split by 7': (N.T99, NEW), 'every look': (T01, NEW)}

def looks(c, first, n=40000, R=60, seed=3):
    """A miner exactly as good as the yardstick: how often its lead counts as proven at round 6, at round 28, and at any round up to 60"""
    x = np.pad(np.random.default_rng(seed).normal(size=(n, R)), ((0, 0), (1, 0))); s, q = x.cumsum(1), (x * x).cumsum(1); seen = np.zeros(n, bool); each = []
    for r in range(N.MIN_N, R + 1):
        ok = np.zeros(n, bool); most = min(r, N.WINDOW)
        for m in [most] if first else range(N.MIN_N, most + 1): a = r - m; mean = (s[:, r] - s[:, a]) / m; sd = np.sqrt((q[:, r] - q[:, a] - m * mean**2) / (m - 1)); ok |= mean > c[m] * sd / m**.5
        seen |= ok; each.append(ok.mean())
    return each[0], each[N.WINDOW - N.MIN_N], seen.mean()

def real(f):
    """Pay of the better model on real errors, per lane: (average from round 6 on, at the end, first round with pay)"""
    R = [json.loads(l) for l in open(f)]; B = N.Board(); P = []
    for k, t in enumerate(sorted({r['t0'] for r in R})):
        q = [(r, i) for r in R if r['t0'] == t and 'serius' in r for i in range(len(N.HOURS)) if r['serius'][i]]
        if not q: continue
        z = [{l: sum(v[l] for v in x) / len(x) for l in N.LANES} for m, g in (('serius', A.SG), ('awal', N.REF)) for x in [[N.item(r[m][i], g[r['sat']][i], N.REF[r['sat']][i]) for r, i in q]]]
        B.add(k, {'m': z[0]}, {'m': ''}, None, z[1])
        if len(B.rounds) >= N.MIN_N: P.append([B.pay(l).get('m', 0) for l in N.LANES])
    P = np.array(P); return [(P[:, j].mean(), P[-1, j], str(N.MIN_N + int(np.argmax(P[:, j] > 0))) if P[:, j].any() else 'never') for j in (0, 1)]

def crowd(seed, n=200, R=40):
    """200 accounts with the free model and a lot of luck: their pay together"""
    g = np.random.default_rng(seed); B = N.Board(); out = []
    for r in range(R):
        B.add(r, {f'x{i}': dict(posisi=v, yakin=0.) for i, v in enumerate(g.normal(0, .3, n))}, {f'x{i}': f'{g.integers(1 << 30):x}' for i in range(n)}, None, dict(posisi=0., yakin=0.))
        if r >= 5 and r % 3 == 0: out.append(sum(B.pay('posisi').values()))
    return np.mean(out)

def rule(k):
    c, N.Board = RULES[k]; N.T99 = c; a = np.mean([looks(c, N.Board is FirstDay, seed=s) for s in range(6)], axis=0); p = np.mean([crowd(s) for s in range(12)]); n, d = ([f'{x:.2f} {y:.2f} {z:>5}' for x, y, z in real(f'data/{f}.jsonl')] for f in ('kalibrasi', 'buta'))
    return f'{k:12}{a[0]:7.2%} {a[1]:9.2%} {a[2]:10.1%} {p:9.1%}      {n[0]:22}{d[0]:22}{d[1]}'

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    print(f"{'':12}no skill, yet proven at        200 lucky     better model: mean, end, first paid round\n{'rule':12}round 6  round 28  any of 60  accounts      position, November     position, December     honesty, December")
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(rule, RULES): print(x, flush=True)
