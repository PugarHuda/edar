"""Forecast from the files that are out now: python ramal.py"""
import json, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import langit as L
TARGETS = [3600 * h for h in (1, 3, 6, 12, 24)]

def state(sat, now, t0, days=3.2):
    """The last days of a satellite on the grid of t0, since the last hole, without the doubled points where arcs meet."""
    a = t0 - 60 * int((t0 - now) // 60 + days * 1440); t, x, _ = L.track(sat, a, now, now)
    t, i = np.unique(t, return_index=True); x = x[i]; c = np.where(np.diff(t) > 60)[0]; k = c[-1] + 1 if len(c) else 0
    return t[k:], x[k:]                                  # models want an unbroken stretch

def positions(sat, now, t0, model=None, targets=TARGETS):
    if model is None: import model
    t, x = state(sat, now, t0)
    if len(t) < 600: raise LookupError(f'{sat}: not enough data')
    q = np.asarray(model.tebak(t, x, sat, t[-1])); k = [int(round((t0 + h - t[-1]) / 60)) - 1 for h in targets]
    if max(k) >= len(q): raise LookupError(f'{sat}: newest data are too old')
    return q[k], t0 - t[-1]

def activity(now, days=90) -> list:
    """[(end of the 3 hours, ap)]: how disturbed the upper atmosphere was, GFZ Potsdam (CC BY 4.0). If GFZ cannot be reached: the estimate of NOAA, which goes back
    a week. No answer is no reason to miss a round."""
    def gfz():
        j = json.loads(L.get('https://kp.gfz.de/app/json/?index=ap&start=' + L.stamp(now - days * 86400, '%Y-%m-%dT%H:%M:%SZ') + '&end=' + L.stamp(now, '%Y-%m-%dT%H:%M:%SZ')))
        return [(L.sec(d, '%Y-%m-%dT%H:%M:%SZ') + 10800, float(v)) for d, v in zip(j['datetime'], j['ap']) if v is not None and v >= 0]
    def noaa(): return [(L.sec(x['time_tag'], '%Y-%m-%dT%H:%M:%S') + 10800, float(x['a_running'])) for x in json.loads(L.get('https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json')) if x['a_running'] is not None]
    for ask in (gfz, noaa):
        try: return ask()
        except (OSError, ValueError, KeyError, TypeError) as e: print('space weather unknown:', ask.__name__, repr(e)[:100], flush=True)
    return []

def forecast(now, t0, name='model_awal', folder=None) -> dict:
    """{sat: rows for nilai.pack}. Sigmas: data/sigma_<model>.json (else REF), corrected by the misses
    of this model that had settled by now, see jujur.py; `folder` is that of the miner."""
    import importlib, pathlib
    import jujur, nilai
    f = pathlib.Path(__file__).parent/f'data/sigma_{name}.json'; sig = json.loads(f.read_text()) if f.exists() else nilai.REF; m = importlib.import_module(name)
    def one(s):
        try: return positions(s, now, t0, m)[0]
        except Exception as e: print(f"no forecast for {s}: {e!r}", flush=True)
    with ThreadPoolExecutor() as ex:                     # all at once: a source that hangs must not make the others late
        ap = ex.submit(activity, now); P = dict(zip(L.SATS, ex.map(one, L.SATS)))
    sig = jujur.sigmas([h for h in jujur.known(name, folder) if h['t0'] <= now - 32 * 3600], now, sig, ap=ap.result(), lean=True)
    return {s: [[*(round(float(v), 3) for v in x), *g] for x, g in zip(p, sig[s])] for s, p in P.items() if p is not None}

AGE = 600      # s before t0; a miner reads its files later than that (about 7 minutes before t0), so the yardstick has no head start
def yardstick(t0, sats=L.SATS) -> dict:
    """The free model with REF as sigma and the correlation of its own misses, from the files that were out 10 minutes before t0: the same for everybody, also later."""
    import model_awal, nilai, pathlib
    out = {}; C = json.loads((pathlib.Path(__file__).parent/'data/miring.json').read_text())
    for s in sats:
        try: out[s] = [[*map(float, x), *g, c] for x, g, c in zip(positions(s, t0 - AGE, t0, model_awal)[0], nilai.REF[s], C[s])]
        except LookupError: pass    # no data at that time: the same for everybody. Anything else, like a broken download: try again, never guess
    return out

if __name__ == '__main__':
    now = L.from_unix(time.time()); t0 = np.ceil(now / 60) * 60
    for s, rows in forecast(now, t0).items():
        for h, r in zip(TARGETS, rows): print(s, L.stamp(t0 + h, '%Y-%m-%d %H:%M UTC'), 'x y z', *r[:3], 'm | sigma radial along across', *r[3:])
