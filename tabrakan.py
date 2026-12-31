"""Close approaches of our satellites with everything in the public catalogue, next 24 h: python tabrakan.py [folder of a validator]

Coarse sieve: every object flies by its public elements (CelesTrak, no account). What comes within 60 km is looked at again:
Starlink with its own published prediction and uncertainty, the rest (debris, other satellites) with the elements, whose
error we measured on our own satellites (SIG_TLE). Our path comes from the better model; with the folder of a
validator, the newest forecast of the best miner in the subnet corrects it.
Limits: uncertainties taken as normal and independent, size of the pair assumed (HBR), and elements of debris can be worse
than those of our satellites. A line in this list is a reason to look closer, not to move a satellite."""
import json, math, pathlib, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import langit as L, ramal
URL = 'https://api.starlink.com/public-files/ephemerides/'; STEP = 473; DRAND, GRACE = 1692803367, 20; HBR = 20.; NEAR = 60e3; SHOW = 5e3
CAT = pathlib.Path(__file__).parent/'data/katalog'; GROUPS = {'active': 'GROUP=active', 'debris': 'NAME=DEB', 'rockets': 'NAME=R/B',
          **{x.lower(): 'NAME=' + x for x in ('COSMOS', 'ORBCOMM', 'IRIDIUM', 'GLOBALSTAR', 'METEOR', 'NOAA', 'OBJECT')}}  # dead satellites; there is no public list of all of them
SIG_TLE = [200., 1000., 200.]

def get(name, a=None, b=None) -> str:
    h = {'User-Agent': 'edar', **({} if a is None else {'Range': f'bytes={a}-{b}'})}
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(URL + name, headers=h), timeout=40) as r: return r.read(20 << 20).decode()
        except OSError:
            if i == 2: raise
            time.sleep(1 + i)

def parse(txt: str) -> np.ndarray:
    """(n, 10): time, inertial state in metres, sigma radial/along/across in metres at one sigma. Cut rows are skipped."""
    l = txt.split('\n'); out = []
    for i in range(len(l) - 4):
        w = l[i].split()
        if len(w) != 7 or len(w[0]) != 17 or w[0][:2] != '20': continue
        c = ' '.join(l[i + 1:i + 4]).split()
        if len(c) == 21: d = w[0]; out.append([L.sec(d[:7], '%Y%j') + int(d[7:9]) * 3600 + int(d[9:11]) * 60 + float(d[11:]), *(1e3 * float(x) for x in w[1:]), *(1e3 * math.sqrt(abs(float(c[j]))) for j in (0, 2, 5))])
    return np.array(out)

def inertial(t, x):
    from model import rot
    R = np.swapaxes(rot(t), 1, 2); v = x[:, 3:] + np.cross(L.W, x[:, :3]); return np.c_[np.einsum('nij,nj->ni', R, x[:, :3]), np.einsum('nij,nj->ni', R, v)]

def best(folder):
    """(start, {sat: rows}, hotkey) of the newest forecast by the best miner, from the folder of a validator. None if nobody is proven."""
    from gudang import Store
    from nilai import Board, unpack
    S = Store(folder); d = json.loads(S.get((S.dir/'HEAD').read_text())); L_ = Board(d['since'], d['rounds']).ladder('posisi')
    for r in sorted(map(int, d['pending']), reverse=True):
        for h, _ in reversed(L_):
            e = d['pending'][str(r)].get(h)
            if e and (f := unpack(S.get(e[0]) or b'', r, h)): return math.ceil(L.from_unix(DRAND + 3 * (r + 2 * GRACE - 1)) / 60) * 60., f, h

def shift(T, y, t0, rows):
    """Bend the Earth-fixed path y so that it goes through the positions of the miner, smoothly in between."""
    h = np.array(ramal.TARGETS, float) + t0; q = np.array(rows)[:, :3]; k = (h >= T[0]) & (h <= T[-1]); h, q = h[k], q[k]
    if not len(h): return y
    a = frame(np.c_[y, np.gradient(y, 60, axis=0)]); i = np.rint((h - T[0]) / 60).astype(int); d = np.einsum('nij,nj->ni', a[i], q - y[i])
    if T[0] <= t0: h, d = np.r_[t0, h], np.r_[np.zeros((1, 3)), d]
    return y + np.einsum('nji,nj->ni', a, np.c_[[np.interp(T, h, d[:, k]) for k in range(3)]].T)

def path(sat, now, t0, rows=None, start=None):
    """Our satellite every minute from t0 to t0 + 24 h, inertial. rows: the forecast of a miner that starts at `start`."""
    import model
    t, x = ramal.state(sat, now, t0); y = np.asarray(model.tebak(t, x, sat, t[-1])); T = t[-1] + 60. * np.arange(1, len(y) + 1)
    if rows: y = shift(T, y, t0 if start is None else start, rows)
    k = (T >= t0 - 600) & (T <= t0 + 86400 + 600); T, y = T[k], y[k]; return T, inertial(T, np.c_[y, np.gradient(y, 60, axis=0, edge_order=2)])

def frame(s):
    """(n,3,3) radial, along, across of states."""
    r = s[:, :3] / np.linalg.norm(s[:, :3], axis=1, keepdims=True); w = np.cross(s[:, :3], s[:, 3:]); w /= np.linalg.norm(w, axis=1, keepdims=True); return np.stack([r, np.cross(w, r), w], 1)

def catalogue(now):
    """[(name, Satrec)]. CelesTrak asks not to fetch the same file more than once in two hours.
    CSV and not TLE: a TLE has five digits for the catalogue number, so objects from 100000 on are silently missing there."""
    from sgp4.api import Satrec; from sgp4 import omm
    CAT.mkdir(parents=True, exist_ok=True); out = {}
    for g, q in GROUPS.items():
        f = CAT/f'{g}.csv'
        if not f.exists() or time.time() - f.stat().st_mtime > 6 * 3600:
            with urllib.request.urlopen(urllib.request.Request(f'https://celestrak.org/NORAD/elements/gp.php?{q}&FORMAT=csv', headers={'User-Agent': 'edar'}), timeout=90) as r: b = r.read(20 << 20)
            if not b.startswith(b'OBJECT_NAME,') or b.count(b'\n') < 2: raise OSError('unexpected catalogue ' + g)
            f.write_bytes(b)
        for q in omm.parse_csv(f.open(encoding='utf-8')):
            if q['NORAD_CAT_ID'] not in out: k = Satrec(); omm.initialize(k, q); out[q['NORAD_CAT_ID']] = q['OBJECT_NAME'].strip(), k
    return list(out.values())

def fly(sats, T):
    """(m, n, 6) inertial metres from public elements at times T."""
    from sgp4.api import SatrecArray
    from sgp4.propagation import gstime
    from model import rot
    d = T / 86400; e, r, v = SatrecArray(sats).sgp4(np.full(len(T), 2461041.5), d); y = 1e3 * np.concatenate([r, v], 2); y[e != 0] = np.nan
    w = np.array([gstime(2461041.5 + x) for x in d]); c, s, o = np.cos(w), np.sin(w), 0 * w; Q = np.swapaxes(rot(T), 1, 2) @ np.moveaxis(np.array([[c, s, o], [-s, c, o], [o, o, o + 1]]), 2, 0)
    return np.concatenate([np.einsum('nij,mnj->mni', Q, y[..., :3]), np.einsum('nij,mnj->mni', Q, y[..., 3:])], 2)

def closest(a, b):
    """Time offset and distance of the closest approach of two states on straight lines."""
    d = b[..., :3] - a[..., :3]; v = b[..., 3:] - a[..., 3:]; s = -(d * v).sum(-1) / (v * v).sum(-1); return s, np.linalg.norm(d + v * s[..., None], axis=-1)

def chance(d, v, C, hbr=HBR) -> float:
    """Probability that the miss vector d (m) with covariance C is really below hbr, in the plane across the relative velocity."""
    z = v / np.linalg.norm(v); x = np.cross(z, [1, 0, 0] if abs(z[0]) < .9 else [0, 1, 0]); x /= np.linalg.norm(x); P = np.array([x, np.cross(z, x)])
    m = P @ d; w, E = np.linalg.eigh(P @ C @ P.T); m = E.T @ m; s = np.sqrt(np.maximum(w, 1.)); q = (np.arange(400) + .5) / 400 * 2 - 1; y = q * hbr; c = np.sqrt(hbr**2 - y**2)
    erf = np.vectorize(math.erf); g = np.exp(-.5 * ((y - m[0]) / s[0])**2) / s[0] / math.sqrt(2 * math.pi)       # the narrow axis is integrated as a sum
    return float((g * .5 * (erf((c - m[1]) / s[1] / 2**.5) - erf((-c - m[1]) / s[1] / 2**.5))).sum() * 2 * hbr / 400)

def plane(d, v, fa, Ca, Cb) -> dict:
    """The pass seen along the relative velocity (up = away from Earth): where the other one is, and both one-sigma ellipses."""
    z = v / np.linalg.norm(v); u = fa[0] - (fa[0] @ z) * z; u /= np.linalg.norm(u); P = np.array([np.cross(u, z), u])
    def ell(C): w, E = np.linalg.eigh(P @ C @ P.T); return [round(float(x), 1) for x in (*np.sqrt(np.maximum(w[::-1], 0)), math.degrees(math.atan2(E[1, 1], E[0, 1])))]
    return dict(at=(P @ d).round(1).tolist(), ours=ell(Ca), theirs=ell(Cb))

def ours(sat, lead):
    """One-sigma of our path (radial, along, across) at a lead time in seconds."""
    s = np.array(json.loads((pathlib.Path(__file__).parent/'data/sigma_model.json').read_text())[sat]); h = np.log(ramal.TARGETS)
    return np.exp([np.interp(math.log(max(lead, 600)), h, np.log(s[:, k])) for k in range(3)])

def starlink():
    """name -> (file, time of its first row); the file name holds the end of the 72 h in GPS seconds."""
    return {f.split('_')[2]: (f, L.from_unix(int(f.split('_')[5]) + 315964800 - L.LEAP) - 72 * 3600) for f in get('MANIFEST.txt').split() if f.count('_') == 6}

def scan(now, t0, forecast=None, start=None, say=lambda *a: None):
    cat = catalogue(now); link = starlink(); say(len(cat), 'objects in the catalogue,', len(link), 'Starlink predictions'); out = []; n = {}; mine = ('GRACE-FO', 'SENTINEL-1', 'TERRASAR-X', 'TANDEM-X')  # TanDEM-X flies next to TerraSAR-X on purpose
    a = np.array([s.a * s.radiusearthkm * 1e3 for _, s in cat]); e = np.array([s.ecco for _, s in cat])
    for sat in L.SATS:
        try: T, Y = path(sat, now, t0, (forecast or {}).get(sat), start)
        except Exception as x: say('no path for', sat, repr(x)); continue
        h = np.linalg.norm(Y[:, :3], axis=1); near = [i for i in np.where((a * (1 + e) > h.min() - 20e3) & (a * (1 - e) < h.max() + 20e3))[0] if not cat[i][0].startswith(mine)]; job = []
        for part in np.array_split(near, len(near) // 500 + 1):
            if not len(part): continue
            s, d = closest(Y[None], fly([cat[i][1] for i in part], T)); hit = (abs(s) <= 35) & (d < NEAR); job += [(part[j], T[i]) for j, i in zip(*np.where(hit)) if T[i] >= t0]
        seen = {}
        for i, t in job:
            if t - seen.get(i, -1e9) > 300: seen[i] = t; out.append((sat, i, t))
        n[sat] = [len(near), sum(isinstance(x, tuple) for x in out)]; say(sat, n[sat][0], 'objects at the same height,', n[sat][1], 'coarse passes')
        def fine(q):
            _, i, t = q; name, el = cat[i]; f = link.get(name)
            if f:
                k = int((t - f[1]) / 60) * STEP
                try: o = parse(get(f[0], max(0, k - 5000), k + 5000))
                except OSError: return 'unread'
                if len(o) < 10 or not o[3, 0] <= t <= o[-4, 0]: return 'unread'
            else: g = t + 60. * np.arange(-6, 7); o = np.c_[g, fly([el], g)[0]]
            for _ in range(8):  # both orbits are curved: step to the closest approach
                A = L.at(np.c_[T, Y], np.array([t]))[0]; B = L.at(o[:, :7], np.array([t]))[0]; s, d = closest(A, B); t += float(s)
                if abs(s) < 1e-4: break
            if not d <= SHOW or not t0 <= t <= t0 + 86400: return None
            sg = o[np.argmin(abs(o[:, 0] - t)), 7:10] if f else np.array(SIG_TLE); so = ours(sat, t - now); fa, fb = frame(A[None])[0], frame(B[None])[0]; Ca, Cb = fa.T @ np.diag(so**2) @ fa, fb.T @ np.diag(sg**2) @ fb; C = Ca + Cb; dd = B[:3] - A[:3]
            return dict(sat=sat, other=name, id=[el.satnum, ('19' if el.intldesg[:2] > '56' else '20') + el.intldesg[:2] + '-' + el.intldesg[2:].strip()], state=[A.round(3).tolist(), B.round(3).tolist()], tca=round(float(t), 3), source='Starlink file' if f else 'catalogue', time=L.stamp(t, '%Y-%m-%dT%H:%M:%SZ'), hours=round((t - t0) / 3600, 2), miss=round(float(d)), radial=round(float(fa[0] @ dd)), speed=round(float(np.linalg.norm(B[3:] - A[3:]))), chance=chance(dd, B[3:] - A[3:], C), plane=plane(dd, B[3:] - A[3:], fa, Ca, Cb), ours=so.round(1).tolist(), theirs=[round(float(x), 1) for x in sg])
        with ThreadPoolExecutor(16) as ex: R = list(ex.map(fine, [x for x in out if isinstance(x, tuple) and x[0] == sat]))
        n[sat].append(R.count('unread')); out = [x for x in out if isinstance(x, dict)] + [x for x in R if isinstance(x, dict)]
    return dict(start=L.stamp(t0, '%Y-%m-%dT%H:%M:%SZ'), catalogue=len(cat), counts=n, hbr=HBR, close=sorted(out, key=lambda x: -x['chance'] if x['chance'] > 1e-12 else x['miss']))

if __name__ == '__main__':
    now = L.from_unix(time.time()); t0 = math.ceil(now / 60) * 60.; b = best(sys.argv[1]) if len(sys.argv) > 1 else None
    if len(sys.argv) > 1: print('forecast of miner', b[2], 'from', L.stamp(b[0], '%Y-%m-%d %H:%M UTC')) if b else print('no miner is proven yet, using our own model')
    r = scan(now, t0, b and b[1], b and b[0], say=lambda *a: print(*a, flush=True)); (pathlib.Path(__file__).parent/'data/tabrakan.json').write_text(json.dumps(r)); print(len(r['close']), 'passes within', SHOW / 1e3, 'km; objects, coarse passes, unread:', r['counts'])
    for x in r['close'][:20]: print(f"{x['sat']} {x['other']:20} {x['time']} miss {x['miss']:5} m (radial {x['radial']:+5}) at {x['speed'] / 1e3:4.1f} km/s, chance {max(x['chance'], 1e-12):.1e}, sigma along ours {x['ours'][1]:.0f} theirs {x['theirs'][1]:.0f} m, {x['source']}")
