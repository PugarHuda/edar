"""What is a better and more honest forecast worth to an operator?  python keputusan.py   (seconds; log in bukti-keputusan.txt)
Real errors of the blind test (2-21 Dec 2026), 12 and 24 hours ahead, for the three satellites that also have an official prediction (GRACE-FO, TerraSAR-X).
The passes are made up: another satellite, known to 20 m (or to 100 m), crosses from every side, equally likely at every distance. The operator moves when the
computed chance of a hit is above 1 in 10,000. We count the moves for every hit that would really have happened, and the hits nobody was warned of.
`same safety`: the limit is changed until 1% of the hits is missed, so that only the number of moves differs."""
import json, math
import numpy as np
import jujur, nilai as N
A, LIMIT, LEADS = 20., 1e-4, (3, 4)                           # m, both objects together; chance; index in N.HOURS
R = {f: [json.loads(l) for l in open(f'data/{f}.jsonl')] for f in ('kalibrasi', 'buta')}; SG = json.load(open('data/sigma_model.json'))
NOV = lambda who: jujur.backtest('kalibrasi.jsonl', who)

def passes(other, who, sigma, k=1.):
    """(squared distance of every sampled hit in stated sigmas, area of one sigma ellipse) for every forecast and direction of the pass"""
    g = np.random.default_rng(1); D, S = [], []
    for r in R['buta']:
        if 'resmi' not in r: continue
        for i in LEADS:
            if not (r['resmi'][i] and r['serius'][i] and r['awal'][i]): continue
            e, s = np.array(r[who][i]), k * np.array(sigma(r)[r['sat']][i])
            for f in np.arange(8) * math.pi / 8:              # the plane of a pass holds the vertical and one horizontal direction
                c = np.array([[1, 0, 0], [0, math.cos(f), math.sin(f)]]); var = c**2 @ s**2 + other**2 + A * A / 4   # a disc of radius A spreads like a normal of A/2
                d = A * np.sqrt(g.random(200))[:, None] * np.stack([np.cos(q := 2 * math.pi * g.random(200)), np.sin(q)], 1)   # true passes that hit
                D.append(((d - c @ e + other * g.normal(size=(200, 2)))**2 / var).sum(1)); S.append(math.sqrt(var.prod()))
    return np.array(D), np.array(S)

def count(D, S, limit):
    """(moves per real hit, share of the hits missed). chance = A^2 / (2 S) exp(-D / 2)"""
    edge = np.maximum(0, 2 * np.log(A * A / (2 * S * limit))); return (S * edge).mean() / A**2, (D > edge[:, None]).mean()

def same_safety(D, S, missed=.01):
    lo, hi = -60., 0.                                         # log10 of the limit
    for _ in range(60):
        m = (lo + hi) / 2; lo, hi = (m, hi) if count(D, S, 10**m)[1] <= missed else (lo, m)
    return count(D, S, 10**lo)[0]

def learned(who, prior, past):
    new = jujur.backtest('buta.jsonl', who); return lambda r: jujur.sigmas([h for h in past + new if h['t0'] <= r['t0'] - 32 * 3600], r['t0'], prior)

if __name__ == '__main__':
    g = np.random.default_rng(2); s = np.array([30., 90.]); p = np.array([25., 120.]); hit = (((p + s * g.normal(size=(4_000_000, 2)))**2).sum(1) < A * A).mean()   # the formula against dice
    v = s**2 + A * A / 4; f = A * A / (2 * math.sqrt(v.prod())) * math.exp(-(p**2 / v).sum() / 2); assert abs(f / hit - 1) < .03, (f, hit)
    gfz = jujur.sigmas(NOV('resmi'), 0, N.REF, (1e-6, 1e15, 1e9)); own = learned('serius', SG, NOV('serius'))
    rows = [('official GFZ prediction, with its typical error of November', 'resmi', lambda r: gfz, 1), ('free starter model, fixed sigma', 'awal', lambda r: N.REF, 1),
            ('better model, fixed sigma', 'serius', lambda r: SG, 1), ('better model, learned sigma (what our miner hands in)', 'serius', own, 1),
            ('  the same, but it claims a third of that sigma', 'serius', own, 1 / 3), ('  the same, but it claims three times that sigma', 'serius', own, 3)]
    for other in (20, 100):
        print(f"{f'the other satellite is known to {other} m':60}moves per real hit   hits missed   moves at the same safety")
        for name, *a in rows: D, S = passes(other, *a); m, x = count(D, S, LIMIT); print(f'{name:60}{m:18.0f}{x:14.1%}{same_safety(D, S):27.0f}')
    print(len(S) // 8, 'forecasts x 8 directions x 200 hits')
