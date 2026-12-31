"""Is "proven at 99%" really 99%, and what does a stricter proof cost?  python hoki.py   (half a minute; log in bukti-hoki.txt)
Three rules for the certain part of a lead, mean - c(n) * standard error after n rounds:
  normal     c = 2.33 at every n (our rule until 31 Dec 2026)
  student    c from the t table at 99% (the rule now)
  every look the same at 99.9%, so that a miner without any skill passes in under 2% of whole seasons of 60 rounds, looked at every round"""
import json
import numpy as np
import nilai as N, serangan as A
T999 = [318.309, 22.327, 10.215, 7.173, 5.893, 5.208, 4.785, 4.501, 4.297, 4.144, 4.025, 3.93, 3.852, 3.787, 3.733, 3.686, 3.646, 3.61, 3.579, 3.552, 3.527, 3.505, 3.485, 3.467, 3.45, 3.435, 3.421]
RULES = {'normal': dict.fromkeys(N.T99, 2.33), 'student': N.T99, 'every look': dict(enumerate(T999, 2))}

def looks(c, n=40000, R=60):
    """A miner exactly as good as the yardstick: how often its lead counts as proven at round 6, at round 60, and at any round up to 60"""
    x = np.pad(np.random.default_rng(3).normal(size=(n, R)), ((0, 0), (1, 0))); s, q = x.cumsum(1), (x * x).cumsum(1); seen = np.zeros(n, bool); each = []
    for r in range(N.MIN_N, R + 1):
        a = max(0, r - N.WINDOW); m = r - a; mean = (s[:, r] - s[:, a]) / m; sd = np.sqrt((q[:, r] - q[:, a] - m * mean**2) / (m - 1)); ok = mean > c[m] * sd / m**.5; seen |= ok; each.append(ok.mean())
    return each[0], each[-1], seen.mean()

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

if __name__ == '__main__':
    print(f"{'':12}no skill, yet proven at        200 lucky     better model, position: mean, end, first paid round\n{'rule':12}round 6  round 60  any of 60  accounts      November              December")
    for k, c in RULES.items():
        N.T99 = c; a = looks(c); p = np.mean([crowd(s) for s in range(12)]); n, d = real('data/kalibrasi.jsonl')[0], real('data/buta.jsonl')[0]
        print(f'{k:12}{a[0]:7.1%} {a[1]:9.1%} {a[2]:10.1%} {p:9.1%}      ' + '      '.join(f'{x:.2f} {y:.2f} {z:>5}' for x, y, z in (n, d)), flush=True)
