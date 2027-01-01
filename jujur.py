"""How sure should a miner be? Learn it from its own settled forecasts instead of using one fixed table.
python jujur.py     the test: settings chosen on November, scored once on December (log in bukti-jujur.txt)

The stated sigma is the root mean square of the miner's own recent misses, per kind of satellite, lead time and direction. Old misses fade,
one huge miss is cut off, and a prior of a few forecasts keeps it steady at the start.
In a solar storm the air gets denser: then the stated sigma is widened up and along the track, by the strength of the storm that is known when the forecast is made (test: badai.py)."""
import itertools, json, math, pathlib
import nilai as N
D = pathlib.Path(__file__).parent/'data'; LOG = 'misses.jsonl'
KIND = dict(S1C='S1', S1D='S1', GF1='GF', GF2='GF', TSX='TSX')       # twins share their history
PRIOR, HALF, CUT = 5, 14 * 43200, 5                                  # forecasts; seconds until a miss counts half; in prior sigmas

STORM = 15.                                                          # ap (3-hourly index of GFZ) from which the sigma grows; chosen on January 2026
def storm(ap, t) -> float:
    """Factor on the sigma, from ap = [(end of the 3 hours, value)]: the strongest of the day before t."""
    return max(1., max((v for e, v in ap if t - 86400 < e <= t), default=0.) / STORM)

def sigmas(hist, now, prior: dict, settings=(PRIOR, HALF, CUT), ap=(), lean=False) -> dict:
    """hist: [{sat, t0, e: [[radial, along, across] or None per lead time]}], only of forecasts that have settled. Same shape as `prior`; with `lean` a fourth number:
    the correlation of the misses up and along the track. That is physics (too low is too fast) and does not change, so these misses do not fade; only the prior pulls it to 0."""
    n, half, cut = settings; out = {}; hist = [{**h, 'e': [x and [x[0] / f, x[1] / f, x[2]] for x in h['e']]} if (f := storm(ap, h['t0'])) > 1 else h for h in hist]; now_f = storm(ap, now)
    for s in prior:
        H = [(.5 ** ((now - h['t0']) / half), h['e']) for h in hist if KIND[h['sat']] == KIND[s]]; out[s] = []
        for i, p in enumerate(prior[s]):
            w = n + sum(k for k, e in H if e[i])
            out[s].append([max(.01, round(math.sqrt((n * x * x + sum(k * min(abs(e[i][a]), cut * x)**2 for k, e in H if e[i])) / w) * (now_f if a < 2 else 1), 3)) for a, x in enumerate(p)])
            q = [[max(-3., min(3., e[i][a] / out[s][i][a] * (now_f if a < 2 else 1))) for a in (0, 1)] for _, e in H if e[i]] if lean else []
            if q: a, b, c = (sum(x[j] * x[k] for x in q) for j, k in ((0, 0), (1, 1), (0, 1))); out[s][i].append(round(max(-.95, min(.95, c / math.sqrt(a * b) * len(q) / (len(q) + n))), 3) if a * b else 0.)
    return out

def backtest(f, who='serius') -> list: return [dict(sat=r['sat'], t0=r['t0'], e=r[who]) for r in map(json.loads, open(D/f)) if who in r]

def known(name, folder=None) -> list:
    """Misses of this model: those of the backtests for our own model, and those of the forecasts that this miner handed in."""
    h = backtest('kalibrasi.jsonl') + backtest('buta.jsonl') if name == 'model' else []; f = pathlib.Path(folder or '')/LOG
    for l in f.read_text().splitlines() if folder and f.exists() else []:
        try: r = json.loads(l)
        except ValueError: continue                                  # half a line after a power cut
        if r.get('model') == name and r.get('sat') in KIND: h.append(r)
    return list({(r.get('round', ('past', r['t0'])), r['sat']): r for r in h}.values())

def table() -> dict:
    """{sat: [correlation per lead time]} of the free model in November: public and free, so the yardstick states it and nobody is paid for it. Written once to data/miring.json"""
    R = sigmas(backtest('kalibrasi.jsonl', 'awal'), 0, N.REF, (PRIOR, 1e15, CUT), lean=True); return {s: [round(r[3], 2) for r in v] for s, v in R.items()}

def seen(hist, now, lag=8 * 3600) -> list:
    """What could be known at `now`: a lead time counts once its moment is `lag` old, not only when the whole forecast is over. In four periods the score of honesty went up by 0.00 to 0.02, never down (badai.py)"""
    return [h for h in ({**h, 'e': [e if h['t0'] + x * 3600 <= now - lag else None for x, e in zip(N.HOURS, h['e'])]} for h in hist) if any(h['e'])]

def learn(store, hotkey, name, start, now, lag, truth) -> int:
    """Measure the lead times of the own forecasts that have passed since the last time; a later line for the same forecast replaces the earlier one. Newest first, and a source
    that is away is asked once. It may take long, so the caller stops waiting for it well before a deadline."""
    f = store.dir/LOG; done = {}; n = 0; todo = []; away = set()
    for l in f.read_text().splitlines() if f.exists() else []:
        try: r = json.loads(l); done[r['round'], r['sat']] = r.get('leads', len(N.HOURS))
        except (ValueError, KeyError): pass
    for p in sorted(store.dir.iterdir()):
        try: j = json.loads(store.get(p.name) or b''); r = j['round']; sat = N.unpack(store.get(p.name), r, hotkey)
        except (ValueError, KeyError, TypeError): continue           # not a forecast
        k = sum(start(r) + h * 3600 + lag <= now for h in N.HOURS); todo += [(r, s, k, sat[s]) for s in sorted(sat or ()) if k > done.get((r, s), 0)]
    for r, s, k, p in sorted(todo, key=lambda x: -x[0]):
        if s in away: continue
        try: T = truth(s, start(r), [h * 3600 for h in N.HOURS[:k]], start(r) + N.HOURS[k - 1] * 3600 + lag)
        except OSError: away.add(s); continue                        # that source is away: the other satellites can still be learned from
        e = [None if x is None else [round(v, 3) for v in N.rtn(list(map(float, x)), q[:3])] for x, q in zip(T, p)] + [None] * (len(N.HOURS) - k)
        with open(f, 'a') as o: o.write('\n' + json.dumps(dict(round=r, sat=s, t0=start(r), model=name, leads=k, e=e)) + '\n')
        n += 1
    return n

def season(R, past, prior, settings, who='serius', lean=False, bar=N.REF):
    """[(score of honesty, that of the free model)] per round; at every round only what had settled by then is known"""
    out = []; new = backtest(R, who); A = past + new
    for t in sorted({r['t0'] for r in new}):
        q = [r for r in map(json.loads, open(D/R)) if r['t0'] == t and who in r]; S = sigmas([h for h in A if h['t0'] <= t - 32 * 3600], t, prior, settings, lean=lean) if settings else prior
        z = [[N.item(r[m][i], g[r['sat']][i], N.REF[r['sat']][i])['yakin'] for r in q for i in range(5) if r[who][i]] for m, g in ((who, S), ('awal', bar))]
        if z[0]: out.append([sum(x) / len(x) for x in z])
    return out

def result(o) -> str:
    B = N.Board(); P = []
    for k, (a, b) in enumerate(o):
        B.add(k, {'m': dict(posisi=0, yakin=a)}, {'m': ''}, None, dict(posisi=0, yakin=b))
        if len(B.rounds) >= N.MIN_N: P.append(B.pay('yakin').get('m', 0))
    return f'score {sum(a for a, _ in o) / len(o):6.3f}, paid {sum(P) / len(P):.2f} on average and {P[-1]:.2f} at the end'

if __name__ == '__main__':
    half = {s: [[x / 2 for x in r] for r in v] for s, v in N.REF.items()}; nov = 'kalibrasi.jsonl'; dec = 'buta.jsonl'     # half: a guess that has not seen November
    best = max(itertools.product((5, 10, 20, 40), (7 * 43200, 14 * 43200, 28 * 43200, 1e15), (3, 5, 10)), key=lambda p: sum(a for a, _ in season(nov, [], half, p)))
    print('chosen on November:', best); assert best == (PRIOR, HALF, CUT)
    fixed = json.load(open(D/'sigma_model.json'))
    print('November, fixed guess  ', result(season(nov, [], half, None))); print('November, learned      ', result(season(nov, [], half, best)))
    a = season(dec, [], fixed, None); b = season(dec, backtest(nov), fixed, best)
    print('December, fixed table  ', result(a)); print('December, learned      ', result(b)); d = [x[0] - y[0] for x, y in zip(b, a)]
    print('December, the free model with learned sigmas', result(season(dec, backtest(nov, 'awal'), N.REF, best, 'awal')))
    print(f'the better model: learned beats fixed in {sum(x > 0 for x in d)} of {len(d)} rounds')
    # Added on 1 January 2027, when we had already seen that the December misses are tied together; the rule itself was chosen on November. Since then the yardstick
    # states the correlation of the free model too (data/miring.json): without that, the free model with learned numbers would have earned 0.01 on average in December
    M = json.load(open(D/'miring.json')); bar = {s: [[*x, c] for x, c in zip(N.REF[s], M[s])] for s in N.SATS}; c = season(dec, backtest(nov), fixed, best, lean=True, bar=bar)
    print('with the correlation, for the miner and for the yardstick:'); print('November, learned      ', result(season(nov, [], half, best, lean=True, bar=bar))); print('December, learned      ', result(c))
    print('December, the free model with learned numbers', result(season(dec, backtest(nov, 'awal'), N.REF, best, 'awal', lean=True, bar=bar)))
    print('December, a miner that does not state it', result(season(dec, backtest(nov), fixed, best, bar=bar))); print(f'stating it helps in {sum(x[0] > y[0] for x, y in zip(c, b))} of {len(c)} rounds')
