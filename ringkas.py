"""data/kalibrasi.jsonl -> data/ref.json (starter model), data/sigma_model.json, and the comparison table for the README.
`ringkas.py buta`: the same table for the blind test in data/buta.jsonl; changes nothing, uses REF and sigmas as they are."""
import json, sys, numpy as np
from nilai import HOURS, SATS
BUTA = 'buta' in sys.argv
R = [json.loads(l) for l in open('data/buta.jsonl' if BUTA else 'data/kalibrasi.jsonl')]; bad = [r for r in R if 'galat' in r]; print(len(R), 'cases,', len(bad), 'failed', [r['galat'] for r in bad][:3])
def errs(n, sats, i): return np.array([r[n][i] for r in R if r['sat'] in sats and n in r and r[n][i]])
def table(n): return {s: [[round(max(.05, 1.4826 * float(np.median(np.abs(errs(n, [x for x in SATS if x[:2] == s[:2]], i)[:, a])))), 3) for a in range(3)] for i in range(5)] for s in SATS}
if not BUTA: json.dump(table('awal'), open('data/ref.json', 'w')); json.dump(table('serius'), open('data/sigma_model.json', 'w'))
ref = json.load(open('data/ref.json')); print('REF', ref['S1C'], ref['GF1'], ref['TSX'])
for g in ('S1', 'GF', 'TS'):
    for n in ('awal', 'serius', 'resmi'):
        q = [errs(n, [s for s in SATS if s[:2] == g], i) for i in range(5)]
        if len(q[0]): print(g, f'{n:7}', 'median |error| m at', HOURS, [round(float(np.median(np.linalg.norm(x, axis=1))), 1) for x in q], 'n', len(q[4]))
for both in ([r for r in R if 'resmi' in r and r['sat'] in S] for S in (('GF1', 'GF2'), ('TSX',))):
    print(both[0]['sat'])
    for i, h in enumerate(HOURS):
        z = [(np.linalg.norm(r['serius'][i]), np.linalg.norm(r['resmi'][i])) for r in both if r['serius'][i] and r['resmi'][i]]; print(f'  {h:2} h: closer than the official GFZ prediction in {sum(a < b for a, b in z)} of {len(z)}')
# the pay rule on real errors: starter with REF as sigma, better model with its own sigmas
import nilai as N; N.REF = ref; sg = json.load(open('data/sigma_model.json')); B = N.Board(); S = []
for t0 in sorted({r['t0'] for r in R}):
    s = {}
    for n, sig in (('starter', ref), ('model', sg)):
        k = 'awal' if n == 'starter' else 'serius'; q = [N.item(r[k][i], sig[r['sat']][i], ref[r['sat']][i]) for r in R if r['t0'] == t0 and k in r for i in range(5) if r[k][i]]
        if q: s[n] = {l: round(sum(x[l] for x in q) / len(q), 6) for l in N.LANES}
    if s: B.add(int(t0), s, {h: str(i) for i, h in enumerate(s)}, 'starter'); S.append(s)
    if len(B.rounds) in (6, 8, 10, 14, 20, 28): print('rounds', len(B.rounds), {l: {h: round(x, 2) for h, x in B.pay(l).items()} for l in N.LANES})
print('mean score', {n: [round(float(np.mean([s[n][l] for s in S if n in s])), 2) for l in N.LANES] for n in ('starter', 'model')})
