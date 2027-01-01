"""Is a stated uncertainty realistic, by the procedure that NASA recommends to satellite operators? python realisme.py   (seconds; log in bukti-nasa.txt)
Conjunction Assessment handbook, NASA/SP-20205011318 Rev 2, volume 2 (August 2026), appendix I. Every error is weighed with its own covariance: the squared Mahalanobis
distance, which follows a chi-square distribution with 3 degrees of freedom if the uncertainty is right.
  scale   the square root of its mean divided by 3: one number by which all sigmas are off. 1 is right, 2 means twice too sure. One huge miss moves it
  passes  does the whole distribution fit? Cramer-von Mises statistic against the published table, limit 1%. A large pile fails for tiny faults, so as the handbook
          suggests we draw 1000 samples of 50 and say how many of them pass
One comparison per forecast and lead time, as the handbook asks; errors of one day still have something in common."""
import json, math, pathlib, random
TABLE = {10: .347, 5: .461, 2.5: .581, 1: .743}                       # D'Agostino and Stephens (1986), all parameters known

def d2(e, s, c=0.) -> float:
    """Squared distance of the error e = (radial, along, across) in units of its sigmas s; c: correlation radial-along"""
    x, y, z = (a / b for a, b in zip(e, s)); return (x * x - 2 * c * x * y + y * y) / (1 - c * c) + z * z
def chi3(x) -> float: return math.erf(math.sqrt(x / 2)) - math.sqrt(2 * x / math.pi) * math.exp(-x / 2)
def cvm(d) -> float:
    """Cramer-von Mises statistic, adjusted for the number of points as in the table"""
    n = len(d); w = 1 / (12 * n) + sum((chi3(x) - (2 * i + 1) / (2 * n))**2 for i, x in enumerate(sorted(d))); return (w - .4 / n + .6 / n**2) * (1 + 1 / n)

def realism(d, size=50, draws=1000) -> dict:
    """d: squared distances. {n, scale, passes: share of the samples that pass at 1%}"""
    r = random.Random(1); q = [d] if len(d) <= size else [r.choices(d, k=size) for _ in range(draws)]
    return dict(n=len(d), scale=round(math.sqrt(sum(d) / len(d) / 3), 2), passes=round(sum(cvm(x) < TABLE[1] for x in q) / len(q), 2))
def verdict(x) -> str: return 'realistic' if x['passes'] > .5 else 'not realistic'

if __name__ == '__main__':
    import jujur, nilai as N, rapor
    say = lambda name, d: print(f'{name:58}', (x := realism(d)), verdict(x))
    S = {}
    for r in rapor.load(): S.setdefault(min((8, 16, 24), key=lambda c: abs(c - r['c'][0])), []).append(d2(r['c'][1], r['c'][2]))
    for h, d in sorted(S.items()): say(f'Starlink, {h} h ahead, against its own later files', d)
    past = jujur.backtest('kalibrasi.jsonl'); new = jujur.backtest('buta.jsonl'); fixed = json.load(open(jujur.D/'sigma_model.json')); free = jujur.backtest('buta.jsonl', 'awal'); C = json.load(open(jujur.D/'miring.json'))
    G = {t: jujur.sigmas([h for h in past + new if h['t0'] <= t - 32 * 3600], t, fixed, lean=True) for t in {r['t0'] for r in new}}
    for i, h in enumerate(N.HOURS):
        say(f'our better model with learned sigmas, December, {h} h', [d2(r['e'][i], g[:3], g[3]) for r in new if r['e'][i] for g in [G[r['t0']][r['sat']][i]]])
        say(f'free model with the reference as sigma, December, {h} h', [d2(r['e'][i], N.REF[r['sat']][i], C[r['sat']][i]) for r in free if r['e'][i]])
