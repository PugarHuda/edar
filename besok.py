"""Can the fault in Starlink's stated uncertainty be forecast? python besok.py   (seconds; daily, after rapor.py)   -> data/rapor/besok.json
True size of the error divided by the stated size is a factor per direction. If it stayed the same, one repair would do for ever. It does not. So for every group of forecasts (same lead time, made in
the same 8 hours) we ask what somebody could have said when they were made, from the files that were out by then:
  stated  trust the file, factor 1        past  the factor of everything known so far        last  the factor of the newest group known        widen  as `past`, but never below 1
Measured per rule: how many times the factor was off (along, across, up and down; 1.0 is perfect), and how many errors were larger than three stated sigmas (honest: about 0.8%).
Condition, written on 2 January 2027 before these data exist: with 20 groups or more per lead time after that day, `last` must be off by at least 20% less than `past` along the track at two of the
three lead times. Then there is something to compete on and a league for it is worth building. Otherwise not."""
import json
import numpy as np
from rapor import D, load, made, ratio
RULES = ('stated', 'past', 'last', 'widen'); SLOT = 8 * 3600; LOCK = '2027-01-02'; MIN = 30

def groups(rows) -> dict:
    """{(lead time, 8 hours in which the forecasts were made): [(made, known from, error, sigma, day)]}"""
    G = {}
    for r in rows: G.setdefault((min((8, 16, 24), key=lambda h: abs(h - r['c'][0])), made(r['old']) // SLOT), []).append((made(r['old']), made(r['new']), r['c'][1], r['c'][2], r['day']))
    return {k: v for k, v in sorted(G.items()) if len(v) >= MIN}

def study(rows) -> list:
    G = groups(rows); out = []
    for (h, q), g in G.items():
        t = min(x[0] for x in g); E, S = (np.array([x[i] for x in g]) for i in (2, 3)); true = ratio(E, S)
        old = [[x for x in v if x[1] <= t] for (k, _), v in G.items() if k == h]; old = [v for v in old if len(v) >= MIN]      # only what had been seen when the first of these forecasts was made
        if not old: continue
        f = lambda v: ratio([x[2] for x in v], [x[3] for x in v]); past = f([x for v in old for x in v])
        F = dict(stated=np.ones(3), past=past, last=f(max(old, key=lambda v: max(x[1] for x in v))), widen=np.maximum(1, past))
        out.append(dict(day=max(x[4] for x in g), hours=h, n=len(g), true=true.round(3).tolist(), off={k: np.exp(abs(np.log(v / true))).round(2).tolist() for k, v in F.items()},
                        beyond={k: round(float(np.mean(np.any(abs(E) > 3 * S * v, 1))), 3) for k, v in F.items()}))
    return out

def table(R) -> list:
    """Per lead time and rule: typical (geometric mean) number of times off, worst share beyond three sigmas"""
    return [dict(hours=h, groups=len(q), new=sum(r['day'] > LOCK for r in q), **{k: dict(off=np.exp(np.mean(np.log([r['off'][k] for r in q]), 0)).round(2).tolist(), beyond=round(float(np.mean([r['beyond'][k] for r in q])), 3), worst=max(r['beyond'][k] for r in q)) for k in RULES})
            for h in (8, 16, 24) if (q := [r for r in R if r['hours'] == h])]

def decision(R) -> str:
    T = {t['hours']: t for t in table([r for r in R if r['day'] > LOCK])}
    if len(T) < 3 or min(t['groups'] for t in T.values()) < 20: return 'too early'
    return 'worth a league' if sum(t['last']['off'][1] - 1 <= .8 * (t['past']['off'][1] - 1) for t in T.values()) >= 2 else 'not worth a league'

if __name__ == '__main__':
    R = study(load()); (D/'besok.json').write_text(json.dumps(dict(groups=R, table=table(R), decision=decision(R))))
    for r in R: print(r['day'], r['hours'], 'h', r['n'], 'true', r['true'], 'off along', {k: v[1] for k, v in r['off'].items()}, 'beyond 3 sigma', r['beyond'])
    print(*table(R), decision(R), sep='\n')
