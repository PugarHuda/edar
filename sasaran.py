"""Data of sasaran.html: where the satellites really were, seen from the forecast, in units of the stated uncertainty.  python sasaran.py -> data/sasaran.json
Past seasons only; the live rounds come from data/testnet/papan.json. The better model states what it would state today (jujur.py: learned from its own misses that had settled by
then, wider in a known storm), the free model its fixed table. Row, forecast minus truth: [along the track, sideways, hours ahead, satellite, miss in metres]"""
import json, math
import jujur, langit as L, nilai as N
from badai import stormy
AP = [(L.sec(d + 'T000000') + 10800 * (i + 1), v) for d, x in json.load(open('data/ap.json')).items() for i, v in enumerate(x) if v >= 0]
def dots(name, past, keep=lambda t: True):
    R = [json.loads(l) for l in open(f'data/{name}.jsonl')]; H = past + jujur.backtest(f'{name}.jsonl'); SG = json.load(open('data/sigma_model.json')); out = {'better': [], 'free': []}
    for t in sorted({r['t0'] for r in R}):
        S = jujur.sigmas([h for h in H if t - 40 * 86400 < h['t0'] <= t - 32 * 3600], t - 1800, SG, ap=AP)
        for r in (r for r in R if r['t0'] == t and r.get('serius')):
            for i, h in enumerate(N.HOURS):
                if not (r['serius'][i] and r['awal'][i] and keep(t + h * 3600)): continue
                for who, e, s in (('better', r['serius'][i], S[r['sat']][i]), ('free', r['awal'][i], N.REF[r['sat']][i])): out[who].append([round(e[1] / s[1], 2), round(e[2] / s[2], 2), h, r['sat'], round(math.hypot(*e), 1)])
    return out

if __name__ == '__main__':
    d = {'december': dots('buta', jujur.backtest('kalibrasi.jsonl')), 'storm': dots('badai', [], stormy)}; json.dump(d, open('data/sasaran.json', 'w'), separators=(',', ':'))
    for k, v in d.items():
        for w, q in v.items(): r = [math.hypot(x[0], x[1]) for x in q]; print(f'{k:10}{w:8}{len(q):5} moments | inside the half circle {sum(x < 1.177 for x in r) / len(r):.0%} | inside the 95% circle {sum(x < 2.448 for x in r) / len(r):.0%}')
