"""Data of tebak.html, the game "how sure would you be?".  python tebak.py -> data/tebak.json
Real errors of our better model along the track, 2 to 21 December 2026 (the blind test), and the uncertainty it states today (jujur.py, as in sasaran.py: only from misses that were known by then).
{satellite: {hours ahead: [[round, metres ahead of (+) or behind (-) the forecast, stated sigma], ...]}}. The player sees only misses that were settled when the forecast was made: KNOWN rounds back."""
import json, math
import jujur, nilai as N
from sasaran import AP
KNOWN, SEEN = 3, 8                                       # as in arena.py: scores are public three rounds later. The last SEEN of them are shown

def points(e, s, ref): return 100 * min(max(math.log(ref / s) + .5 - .5 * (e / s)**2, -2), 3)      # the same kind of score as the honesty mechanism, in one direction

def build():
    R = [json.loads(l) for l in open('data/buta.jsonl')]; H = jujur.backtest('kalibrasi.jsonl') + jujur.backtest('buta.jsonl'); SG = json.load(open('data/sigma_model.json')); out = {}
    for k, t in enumerate(sorted({r['t0'] for r in R})):
        S = jujur.sigmas([h for h in H if t - 40 * 86400 < h['t0'] <= t - 32 * 3600], t - 1800, SG, ap=AP)
        for r in (r for r in R if r['t0'] == t and r.get('serius')):
            for i, h in enumerate(N.HOURS):
                if r['serius'][i]: out.setdefault(r['sat'], {}).setdefault(h, []).append([k, round(-r['serius'][i][1], 2), round(S[r['sat']][i][1], 2)])
    return out

def questions(d): return [(s, h, [e for j, e, _ in v if j <= k - KNOWN][-SEEN:], e, g) for s, x in d.items() for h, v in x.items() for k, e, g in v if sum(j <= k - KNOWN for j, *_ in v) >= SEEN]

if __name__ == '__main__':
    d = build(); json.dump(d, open('data/tebak.json', 'w'), separators=(',', ':')); Q = questions(d); rms = lambda p: (sum(x * x for x in p) / len(p))**.5
    print(len(Q), 'possible questions. Average points, if the player states'); ref = lambda q: N.REF[q[0]][N.HOURS.index(q[1])][1]; f = lambda g: sum(points(q[3], g(q), ref(q)) for q in Q) / len(Q)
    for n, g in (('what our model states', lambda q: q[4]), ('the size of the misses shown', lambda q: max(rms(q[2]), .02)), ('1.3 times that', lambda q: max(1.3 * rms(q[2]), .02)), ('half of that, too sure', lambda q: max(.5 * rms(q[2]), .02)), ('three times that, too careful', lambda q: 3 * rms(q[2])), ('the fixed table of the free model', ref)): print(f'  {n:36}{f(g):6.0f}')
