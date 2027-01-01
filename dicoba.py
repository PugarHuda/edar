"""Two ideas that did not make it. python dicoba.py   (seconds; log in bukti-dicoba.txt)
Density  NOAA's forecast of the air density (WAM-IPE, https://registry.opendata.aws/noaa-nws-wam-ipe/, the run that was out before each start) at the height of GRACE-FO, in the
         storms of January and July 2026. data/wam.json: start -> change of the density against the day before, added up twice over the first 24 hours, which is the shape
         of the miss along the track. The factor from one storm is tried on the other
Starlink do the misses of some Starlink satellites correct those of others on the same day? Half of them correct the other half, 200 random halves; days up to 1 January 2027"""
import json, pathlib
import numpy as np
D = pathlib.Path(__file__).parent/'data'; med = lambda x: np.median(abs(x))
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
