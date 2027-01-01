"""Six ideas that did not make it. python dicoba.py   (seconds; log in bukti-dicoba.txt)
Density  NOAA's forecast of the air density (WAM-IPE, https://registry.opendata.aws/noaa-nws-wam-ipe/, the run that was out before each start) at the height of GRACE-FO, in the
         storms of January and July 2026. data/wam.json: start -> change of the density against the day before, added up twice over the first 24 hours, which is the shape
         of the miss along the track. The factor from one storm is tried on the other
Starlink do the misses of some Starlink satellites correct those of others on the same day? Half of them correct the other half, 200 random halves; days up to 1 January 2027
Storms   the same density forecast as a reason to state a wider uncertainty along the track (data/wam-jam.json: after 6, 12 and 24 hours), on top of the measured storm index that jujur.py uses.
         The factor is chosen on one storm and tried on the other. Numbers are scores of the honesty mechanism
Steering after every settled round all sigmas move up if more than 32% of the errors fell outside one sigma, and down if fewer (the idea of adaptive conformal prediction).
         The step was chosen on November and judged on December. It gained 0.01, too little to add a moving part to the miner
Two models  where our two models are far apart, state a wider uncertainty. And: after large misses on the day before, widen all lead times. Factors chosen on one period, tried on the others"""
import json, math, pathlib
import numpy as np
D = pathlib.Path(__file__).parent/'data'; med = lambda x: np.median(abs(x))
def storms():
    import jujur as J, langit as L, nilai as N
    P = json.loads((D/'wam-jam.json').read_text()); lev = dict(GF1=39, GF2=39, TSX=41); B = [r for r in map(json.loads, open(D/'badai.jsonl')) if r.get('serius') and r['sat'] in lev and f"{int(r['t0'])} {lev[r['sat']]}" in P]
    ap = [(L.sec(d + 'T000000') + 10800 * (i + 1), v) for d, x in json.loads((D/'ap.json').read_text()).items() for i, v in enumerate(x) if v >= 0]; fixed = json.loads((D/'sigma_model.json').read_text())
    H = [dict(sat=r['sat'], t0=r['t0'], e=r['serius']) for r in map(json.loads, open(D/'badai.jsonl')) if r.get('serius')]
    S = {(r['sat'], r['t0']): J.sigmas([h for h in H if r['t0'] - 20 * 86400 < h['t0'] <= r['t0'] - 32 * 3600], r['t0'], fixed, ap=ap, lean=True)[r['sat']] for r in B}
    def score(month, c):
        out = []
        for r in B:
            if (r['t0'] < 60 * 86400) != (month == 'January'): continue
            for k, (i, h) in enumerate(((2, 6), (3, 12), (4, 24))):
                if r['serius'][i]:
                    s = list(S[r['sat'], r['t0']][i]); s[1] = math.hypot(s[1], c[k] * abs(P[f"{int(r['t0'])} {lev[r['sat']]}"][k])); out.append((k, N.item(r['serius'][i], s, N.REF[r['sat']][i])['yakin'], J.storm(ap, r['t0'] + h * 3600) > 1.5))
        return out
    for a, b in (('January', 'July'), ('July', 'January')):
        c = [float(max([0, *np.geomspace(.5, 3000, 24)], key=lambda v: np.mean([x[1] for x in score(a, [v * (j == k) for j in range(3)]) if x[0] == k]))) for k in range(3)]
        o, n = ([x[1] for x in score(b, q) if x[2]] for q in ([0] * 3, c)); print(f'wider by the density forecast, chosen on {a}, storm hours of {b} ({len(o)}): score {np.mean(o):.2f} > {np.mean(n):.2f}')

def steering():
    import jujur as J, nilai as N
    fixed = json.loads((D/'sigma_model.json').read_text()); half = {s: [[x / 2 for x in r] for r in v] for s, v in N.REF.items()}; nov = J.backtest('kalibrasi.jsonl')
    def run(file, past, prior, step):
        new = J.backtest(file); T = sorted({h['t0'] for h in new}); used = {}; out = []
        for t in T:
            S = J.sigmas([h for h in past + new if h['t0'] <= t - 32 * 3600], t, prior, (J.PRIOR, J.HALF, J.CUT), lean=True); g = [[0.] * 3 for _ in range(5)]
            for u in used:
                if u > t - 32 * 3600: continue                     # only rounds that are settled
                for i in range(5):
                    for a in range(3):
                        z = [abs(h['e'][i][a]) > used[u][h['sat']][i][a] for h in new if h['t0'] == u and h['e'][i]]
                        if z: g[i][a] += step * (np.mean(z) - .317)
            used[t] = {s: [[max(.01, S[s][i][a] * math.exp(max(-1.5, min(1.5, g[i][a])))) for a in range(3)] + S[s][i][3:] for i in range(5)] for s in S}
            z = [N.item(h['e'][i], used[t][h['sat']][i], N.REF[h['sat']][i])['yakin'] for h in new if h['t0'] == t for i in range(5) if h['e'][i]]
            if z: out.append(np.mean(z))
        return np.mean(out)
    v = {e: run('kalibrasi.jsonl', [], half, e) for e in (0, .05, .1, .2, .4, .8)}; best = max(v, key=v.get)
    print('steering, score in November per step:', ', '.join(f'{e} {x:.2f}' for e, x in v.items())); print(f"steering, December: without {run('buta.jsonl', nov, fixed, 0):.2f}, with step {best} {run('buta.jsonl', nov, fixed, best):.2f}")

def warnings():
    import jujur as J, langit as L, nilai as N
    rd = lambda f: [r for r in map(json.loads, open(D/f)) if r.get('serius') and r.get('awal')]; fixed = json.loads((D/'sigma_model.json').read_text()); half = {s: [[x / 2 for x in r] for r in v] for s, v in N.REF.items()}
    ap = [(L.sec(d + 'T000000') + 10800 * (i + 1), v) for d, x in json.loads((D/'ap.json').read_text()).items() for i, v in enumerate(x) if v >= 0]; B = rd('badai.jsonl'); nov = rd('kalibrasi.jsonl')
    sets = dict(November=(nov, half, []), December=(rd('buta.jsonl'), fixed, nov), January=([r for r in B if r['t0'] < 60 * 86400], fixed, []), July=([r for r in B if r['t0'] >= 60 * 86400], fixed, [])); P = {}
    for n, (R, prior, past) in sets.items():
        H = [dict(sat=r['sat'], t0=r['t0'], e=r['serius']) for r in past + R]; used = {}; P[n] = []
        for t in sorted({r['t0'] for r in R}):
            K = J.seen([h for h in H if h['t0'] < t], t, 3 * 3600); S = used[t] = J.sigmas(K, t, prior, ap=ap, lean=True)
            z = [abs(e[1]) / used[h['t0']][h['sat']][i][1] for h in K if h['t0'] in used and h['t0'] >= t - 86400 for i, e in enumerate(h['e']) if e]; day = math.sqrt(np.mean(np.minimum(z, 20) ** 2)) if len(z) > 2 else 1
            P[n] += [(i, r['serius'][i], S[r['sat']][i], N.REF[r['sat']][i], [abs(a - b) for a, b in zip(r['awal'][i], r['serius'][i])], max(1, day)) for r in R if r['t0'] == t for i in range(5) if r['serius'][i] and r['awal'][i]]
    def score(n, c, p): return np.mean([N.item(e, [math.hypot(s[a], c * d[a]) * (g ** p if a < 2 else 1) for a in range(3)] + s[3:], ref)['yakin'] for i, e, s, ref, d, g in P[n]])
    for name, G in (('two models far apart', [(c, 0) for c in (0, .1, .2, .3, .4, .5, .7, 1)]), ('large misses the day before', [(0, p) for p in (0, .2, .3, .4, .5, .6, .8, 1)])):
        for a in ('November', 'January', 'July'):
            b = max(G, key=lambda g: score(a, *g)); print(f'{name}, chosen on {a} ({max(b)}):', ', '.join(f'{n} {score(n, 0, 0):.2f} > {score(n, *b):.2f}' for n in P if n != a))

if __name__ == '__main__':
    W = json.loads((D/'wam.json').read_text()); R = [json.loads(l) for l in open(D/'badai.jsonl')]
    for who, name in (('awal', 'free model'), ('serius', 'better model')):
        x = {False: [], True: []}
        for r in R:
            if r['sat'][:2] == 'GF' and r.get(who) and r[who][4] and str(int(r['t0'])) in W: x[r['t0'] < 60 * 86400].append((r[who][4][1], W[str(int(r['t0']))]))
        a, b = np.array(x[True]), np.array(x[False])
        for m, n, A, B in (('January', 'July', a, b), ('July', 'January', b, a)):
            e = B[:, 0]; c = e - A[:, 0] @ A[:, 1] / (A[:, 1] @ A[:, 1]) * B[:, 1]; rms = lambda v: np.sqrt(np.mean(v * v))
            print(f'density, {name}, GRACE-FO 24 h, factor from {m}, {n} ({len(e)}): typical miss {med(e):.0f} > {med(c):.0f} m, root mean square {rms(e):.0f} > {rms(c):.0f} m, better in {100 * np.mean(abs(c) < abs(e)):.0f}%')
    G = {}
    for f in sorted((D/'rapor').glob('20*.jsonl')):
        for r in map(json.loads, open(f)) if f.stem <= '2027-01-01' else (): G.setdefault((r['day'], min((8, 16, 24), key=lambda h: abs(h - r['c'][0]))), []).append(r['c'][1][1])
    g = np.random.default_rng(1)
    for (day, h), x in sorted(G.items()):
        o = []
        for _ in range(200): a, b = np.array_split(g.permutation(x), 2); o.append((med(b), med(b - np.median(a))))
        a, b = np.mean(o, 0); print(f'Starlink, {day}, {h} h ahead ({len(x)}): typical miss along the track {a:.0f} > {b:.0f} m')
    storms(); steering(); warnings()
