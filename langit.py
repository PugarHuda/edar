"""Where the satellites really were. Public files, no account, never changed after publication.

S1C, S1D  Sentinel-1 restituted orbits (ESA/Copernicus, open bucket s1-orbits), out 10-30 min after the end of an arc
GF1, GF2, TSX  GRACE-FO and TerraSAR-X near-real-time orbits (GFZ), out about 1.5 h after the end of an arc

Many files cover the same moment. `track` always takes the one published first, so every validator stitches the same
track no matter when it looks. Times are seconds since 2026-01-01 UTC, positions metres in the Earth-fixed frame."""
import datetime as dt, gzip, http.client, os, pathlib, re, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
SATS = ['S1C', 'S1D', 'GF1', 'GF2', 'TSX']
E0 = dt.datetime(2026, 1, 1); LEAP = 18                 # GPS - UTC, seconds
S3 = 'https://s1-orbits.s3.us-west-2.amazonaws.com/'; GFZ = 'https://isdc-data.gfz.de/orbit/'; DIR = dict(GF1='L64', GF2='L65', TSX='L13')
SOURCE = {s: 'gfz' if s in DIR else 'esa' for s in SATS}
CACHE = pathlib.Path(os.environ.get('EDAR_CACHE') or pathlib.Path(__file__).parent/'data/cache')
EDGE = 120; GAP = 60                                    # s trimmed from the end of an arc; grid step
BURN = 1e-3                                             # m/s within a minute that no natural force explains
PRE = 6 * 3600                                          # s before t0: a burn this recent is not in the data of a miner yet
W = np.array([0, 0, 7.292115e-5]); GM, RE = 3.986004415e14, 6378136.46

def sec(s: str, f='%Y%m%dT%H%M%S') -> float: return (dt.datetime.strptime(s, f) - E0).total_seconds()
def stamp(t: float, f='%Y%m%d') -> str: return (E0 + dt.timedelta(seconds=t)).strftime(f)
def unix(t: float) -> float: return t + 1767225600
def from_unix(u: float) -> float: return u - 1767225600

def get(url: str) -> bytes:
    """Missing file -> b''. Any other trouble raises, so that an outage is never mistaken for missing data."""
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'edar'}), timeout=25) as r: return r.read(20 << 20)
        except urllib.error.HTTPError as e:
            if e.code == 404: return b''
            if e.code < 500 or i == 2: raise
        except (OSError, http.client.HTTPException):         # a hiccup must not cost a miner the satellite
            if i == 2: raise
        time.sleep(2 + 3 * i)

def files(sat: str, a: float, b: float, now: float) -> list:
    """[(published, start, end, url)] of the arcs that touch a..b and were out at `now`, first published first.
    Nothing at all for these days: then the ten days before must show that the archive is there. A server with somebody else's page (GFZ off the net,
    31 December 2026) says 404 too, and that is an outage."""
    out = listed(sat, a, b, now)
    if not out and not listed(sat, a - 10 * 86400, a, now): raise OSError(f'{sat}: the archive shows no files at all')
    return sorted(x for x in set(out) if x[1] < b and x[2] > a and x[0] <= now)

def listed(sat: str, a: float, b: float, now: float) -> list:
    out = []; days = [a - 86400 + 86400 * i for i in range(int((b - a) // 86400) + 4)]
    for d in days:
        if d > min(b + 2 * 86400, now + 86400): break
        if sat[:2] == 'S1':
            x = get(f'{S3}?list-type=2&max-keys=1000&prefix=AUX_RESORB/{sat}_OPER_AUX_RESORB_OPOD_{stamp(d)}').decode()
            if '<KeyCount>' not in x: raise OSError('unexpected listing')
            for k, p, s, e in re.findall(r'<Key>(AUX_RESORB/\w+_OPOD_(\w{15})_V(\w{15})_(\w{15})\.EOF)</Key>', x): out.append((sec(p), sec(s), sec(e), S3 + k))
        else:
            u = f"{GFZ}{DIR[sat]}/NRT/{stamp(d, '%Y/%j')}/"
            for n, s1, s2, e1, e2, p in re.findall(r'href="(GFZOP_NRT_L\d\d_G_(\d{8})_(\d{6})_(\d{8})_(\d{6})_v\d+\.sp3\.gz)".*?(\d{4}-\d\d-\d\d \d\d:\d\d)', get(u).decode()):
                # these names contain times such as 040060; the zone of the listing (CET) only shifts `published`
                f = lambda x, y: sec(x, '%Y%m%d') + int(y[:2]) * 3600 + int(y[2:4]) * 60 + int(y[4:]) - LEAP
                out.append((sec(p, '%Y-%m-%d %H:%M'), f(s1, s2), f(e1, e2), u + n))
    return out

def arc(url: str) -> np.ndarray:
    """(n, 7): time, position, velocity."""
    c = CACHE/(url.rsplit('/', 1)[1] + '.npy')
    if c.exists(): return np.load(c)
    b = get(url)
    if not b: raise OSError('listed file is gone: ' + url)
    if url.endswith('.gz'):
        P = {}; V = {}
        for l in gzip.decompress(b).decode().splitlines():
            if l[:1] == '*': y = l.split(); t = (dt.datetime(*map(int, y[1:6])) - E0).total_seconds() + float(y[6]) - LEAP
            elif l[:1] in 'PV' and len(l) > 45: (P if l[0] == 'P' else V)[t] = [float(l[i:i + 14]) for i in (4, 18, 32)]
        T = sorted(P.keys() & V.keys()); x = np.array([[t, *(1e3 * v for v in P[t]), *(.1 * v for v in V[t])] for t in T])
    else:
        f = [re.findall(rf'<{k}[^>]*>(.*?)</{k}>', b.decode()) for k in ('UTC', 'X', 'Y', 'Z', 'VX', 'VY', 'VZ')]
        x = np.column_stack([[(dt.datetime.fromisoformat(u[4:]) - E0).total_seconds() for u in f[0]], *(np.array(v, float) for v in f[1:])])
    if len(x) < 20: raise OSError('unreadable file: ' + url)
    CACHE.mkdir(parents=True, exist_ok=True); t = c.with_suffix(f'.{os.getpid()}.tmp.npy'); np.save(t, x); os.replace(t, c); return x

def at(x: np.ndarray, t: np.ndarray, n=10) -> np.ndarray:
    """Lagrange interpolation of an arc through the n nearest points."""
    i = np.clip(np.searchsorted(x[:, 0], t) - n // 2, 0, len(x) - n)[:, None] + np.arange(n)
    d = t[:, None] - x[i, 0]; g = x[i, 0]; w = np.ones_like(d)
    for j in range(n):
        for k in range(n):
            if j != k: w[:, j] *= d[:, k] / (g[:, j] - g[:, k])
    return np.einsum('ij,ijk->ik', w, x[i, 1:])

def track(sat: str, a: float, b: float, now: float):
    """Stitched track on the grid a, a+60, ... <= b: (t, (n,6) state, arc number). Moments without data are left out."""
    F = files(sat, a, b, now); T, X, N = [], [], []; t = a; n = 0; pick = lambda t: next((f for f in F if f[1] + EDGE <= t < f[2] - EDGE - GAP), None)
    with ThreadPoolExecutor(6) as ex:                    # the same walk by file names only, to download in parallel
        q, need = a, []
        while q <= b: f = pick(q); need += [f[3]] if f else []; q = f[2] - EDGE - GAP if f else q + GAP
        list(ex.map(arc, dict.fromkeys(need)))
    while t <= b:
        f = pick(t)
        if not f: t += GAP; continue
        g = np.arange(t, min(b, f[2] - EDGE) + 1e-6, GAP); x = arc(f[3]); g = g[g <= x[-1, 0]]
        if len(g) < 2: F.remove(f); continue
        T.append(g); X.append(at(x, g)); N += [n] * len(g); n += 1; t = g[-1] + (0 if g[-1] + GAP <= b else GAP)
    if not T: return np.zeros(0), np.zeros((0, 6)), np.zeros(0, int)
    return np.concatenate(T), np.concatenate(X), np.array(N)

_G = dict(np.load(pathlib.Path(__file__).parent/'data/tabel.npz'))  # read now: forked processes share the open file
def pull(x: np.ndarray, L=50) -> np.ndarray:
    """Acceleration in the rotating Earth-fixed frame: gravity to degree L plus frame terms."""
    from model import grav
    r, v = x[:, :3], x[:, 3:]; a = grav(r, _G['C'][:L + 1, :L + 1], _G['S'][:L + 1, :L + 1], 2) - GM * r / np.linalg.norm(r, axis=1, keepdims=True)**3
    return a - np.cross(W, np.cross(W, r)) - 2 * np.cross(W, v)

def burns(t, x, n) -> list:
    """Moments at which the engine ran: the speed changes by more than the forces explain."""
    out = []
    for k in np.unique(n):
        i = np.where(n == k)[0]
        if len(i) < 8: continue
        a = pull(x[i]); m = len(i); o = np.clip(np.arange(m - 1) - 2, 0, m - 6)     # 6 nodes around every minute
        q = np.arange(m - 1) - o; c = np.array([np.linalg.solve(np.arange(-s, 6 - s, dtype=float)[None]**np.arange(6)[:, None], 1 / np.arange(1., 7)) for s in range(5)])
        dv = np.diff(x[i, 3:], axis=0) - GAP * np.einsum('ij,ijk->ik', c[q], a[o[:, None] + np.arange(6)])
        out += list(t[i[:-1]][np.linalg.norm(dv, axis=1) > BURN])
    return out

def truth(sat: str, t0: float, targets, now: float) -> list:
    """State (6,) at every target, or None when there is no data or the engine ran between t0 - PRE and the target."""
    t, x, n = track(sat, t0 - PRE, t0 + max(targets) + 600, now); B = burns(t, x, n); out = []
    for h in targets:
        i = np.where(t == t0 + h)[0]; whole = len(np.unique(t[t <= t0 + h])) >= .98 * (h + PRE) / GAP
        out.append(x[i[0]] if len(i) and whole and not any(b < t0 + h for b in B) else None)
    return out
