"""Forecast in the format operators already read (CCSDS Orbit Ephemeris Message, 502.0-B): python ekspor.py [folder of a validator] -> data/oem/
One file per satellite: a position and velocity every minute for 24 h, and the uncertainty at the five lead times.
Also data/ocm/: the same as an Orbit Comprehensive Message, the format TraCSS takes (specification 002, release 2.1), with an uncertainty for every minute. TraCSS is the free warning service of the
US Office of Space Commerce. Only the operator of a satellite can hand one in there: the lines with FILL_IN are theirs. We have not handed in any.
After tabrakan.py also data/cdm/: every close approach in its list as a collision warning (CDM), the format operators get from others."""
import json, math, pathlib, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import langit as L, ramal, tabrakan
IDS = dict(S1C='2024-235A', S1D='2025-251A', GF1='2018-047A', GF2='2018-047B', TSX='2007-026A')
NUMBER = dict(S1C=62261, S1D=66315, GF1=43476, GF2=43477, TSX=31698)
NAMES = dict(S1C='SENTINEL-1C', S1D='SENTINEL-1D', GF1='GRACE-FO 1', GF2='GRACE-FO 2', TSX='TERRASAR-X')

def oem(s, now, t0, rows=None, start=None) -> str:
    f = lambda t: L.stamp(t, '%Y-%m-%dT%H:%M:%S'); out = ['CCSDS_OEM_VERS = 2.0', f'CREATION_DATE = {f(now)}', 'ORIGINATOR = EDAR']
    T, Y = tabrakan.path(s, now, t0, rows, start); k = (T >= t0) & (T <= t0 + 86400); T, Y = T[k], Y[k]
    out += ['', 'META_START', f'OBJECT_NAME = {NAMES[s]}', f'OBJECT_ID = {IDS[s]}', 'CENTER_NAME = EARTH', 'REF_FRAME = GCRF', 'TIME_SYSTEM = UTC', f'START_TIME = {f(T[0])}', f'STOP_TIME = {f(T[-1])}', 'META_STOP', '']
    out += [f(t) + ''.join(f' {x / 1e3:.6f}' for x in y[:3]) + ''.join(f' {x / 1e3:.9f}' for x in y[3:]) for t, y in zip(T, Y)] + ['', 'COVARIANCE_START']
    for i, h in enumerate(ramal.TARGETS):  # with a miner's forecast: at its own lead times that are still ahead
        e = (t0 if start is None else start) + h
        if not T[0] <= e <= T[-1]: continue
        # RTN = radial, along, across. Velocity: an along-track error grows with the radial one; only a rough floor is given
        sg = [x / 1e3 for x in (rows[i][3:6] if rows else tabrakan.ours(s, h))]; n = 1.1e-3; v = [n * sg[1], n * sg[0], n * sg[2]]; d = [*sg, *v]; c = rows[i][6] if rows and len(rows[i]) > 6 else 0
        out += [f'EPOCH = {f(e)}', 'COV_REF_FRAME = RTN'] + [' '.join(f'{d[a]**2 if a == b else c * d[0] * d[1] if (a, b) == (1, 0) else 0:.6e}' for b in range(a + 1)) for a in range(6)]
    out += ['COVARIANCE_STOP']
    return '\n'.join(out) + '\n'

# EME2000 is turned against GCRF by three tiny constant angles (IERS Conventions 2010, 5.4.4), up to 0.8 m in low orbit
MAS = math.pi / 648e6; TURN = np.array([[1, -14.6 * MAS, 16.617 * MAS], [14.6 * MAS, 1, 6.8192 * MAS], [-16.617 * MAS, -6.8192 * MAS, 1]])
def spread(s, lead, rows=None):
    """[(3x3 covariance in km2, radial along across) per lead time]. Between the lead times of the forecast the sigmas follow a straight line on a log scale; before the first they stay as they are"""
    if not rows: sg = np.array([tabrakan.ours(s, x) for x in lead]); c = np.zeros(len(lead))
    else:
        h = np.log(ramal.TARGETS); x = np.log(np.maximum(lead, 600)); sg = np.exp([np.interp(x, h, np.log([r[3 + k] for r in rows])) for k in range(3)]).T; c = np.interp(x, h, [r[6] if len(r) > 6 else 0 for r in rows])
    C = np.zeros((len(lead), 3, 3)); C[:, range(3), range(3)] = (sg / 1e3)**2; C[:, 0, 1] = C[:, 1, 0] = c * sg[:, 0] * sg[:, 1] / 1e6; return C

def ocm(s, now, t0, rows=None, start=None) -> str:
    f = lambda t: L.stamp(t, '%Y-%m-%dT%H:%M:%S'); T, Y = tabrakan.path(s, now, t0, rows, start); Y = np.c_[Y[:, :3] @ TURN.T, Y[:, 3:] @ TURN.T]; a, b = T[5], T[-6]      # five records on both sides, to interpolate
    out = ['CCSDS_OCM_VERS = 3.0', f'CREATION_DATE = {f(now)}', 'ORIGINATOR = FILL_IN', f'MESSAGE_ID = {NUMBER[s]}_{f(now)}', '', 'META_START', f'OBJECT_NAME = {NAMES[s]}', f'INTERNATIONAL_DESIGNATOR = {IDS[s]}', f'OBJECT_DESIGNATOR = {NUMBER[s]}']
    out += [f'ORIGINATOR_{k} = FILL_IN' for k in ('PHONE', 'EMAIL', 'ADDRESS')] + ['OPERATOR = UNKNOWN', 'OWNER = UNKNOWN', 'COUNTRY = UNKNOWN', 'TIME_SYSTEM = UTC', f'EPOCH_TZERO = {f(T[0])}', 'OCM_DATA_ELEMENTS = ORB, COV', f'START_TIME = {f(a)}', f'STOP_TIME = {f(b)}', 'META_STOP', '']
    # CANDIDATE: looked at once, nobody else gets a warning because of it
    out += ['TRAJ_START', 'TRAJ_ID = 1', 'TRAJ_BASIS = CANDIDATE', 'CENTER_NAME = EARTH', 'TRAJ_REF_FRAME = EME2000', f'USEABLE_START_TIME = {f(a)}', f'USEABLE_STOP_TIME = {f(b)}', 'TRAJ_TYPE = CARTPV', 'TRAJ_UNITS = [km,km,km,km/s,km/s,km/s]']
    out += [f(t) + ''.join(f' {x / 1e3:.6f}' for x in y[:3]) + ''.join(f' {x / 1e3:.9f}' for x in y[3:]) for t, y in zip(T, Y)] + ['TRAJ_STOP', '']
    out += ['COV_START', 'COV_ID = 1', 'COV_REF_FRAME = RSW_INERTIAL', 'COV_TYPE = CARTP', 'COV_ORDERING = LTM', 'COV_UNITS = [km,km,km]']
    out += [f(t) + ''.join(f' {c[i][j]:.8e}' for i in range(3) for j in range(i + 1)) for t, c in zip(T, spread(s, T - (t0 if start is None else start), rows))] + ['COV_STOP']; return '\n'.join(out) + '\n'

AX = ('R', 'T', 'N', 'RDOT', 'TDOT', 'NDOT'); SPEED = 1.1e-3         # rad/s in low orbit
def cdm(x, now) -> str:
    """One close approach of tabrakan.py as a CCSDS Conjunction Data Message (508.0-B), the format in which operators get their warnings."""
    f = lambda t: L.stamp(t, '%Y-%m-%dT%H:%M:%S.%f')[:-3]; a, b = map(np.array, x['state']); F = tabrakan.frame(a[None])[0]; d, v = F @ (b[:3] - a[:3]), F @ (b[3:] - a[3:])
    out = ['CCSDS_CDM_VERS = 1.0', f'CREATION_DATE = {f(now)}', 'ORIGINATOR = EDAR', f"MESSAGE_ID = EDAR_{x['sat']}_{x['id'][0]}_{L.stamp(x['tca'], '%Y%m%dT%H%M%S')}", f'COMMENT combined radius {tabrakan.HBR:.0f} m, assumed', f"TCA = {f(x['tca'])}", f"MISS_DISTANCE = {np.linalg.norm(d):.1f} [m]", f'RELATIVE_SPEED = {np.linalg.norm(v):.1f} [m/s]']
    out += [f'RELATIVE_POSITION_{k} = {y:.1f} [m]' for k, y in zip('RTN', d)] + [f'RELATIVE_VELOCITY_{k} = {y:.1f} [m/s]' for k, y in zip('RTN', v)] + [f"COLLISION_PROBABILITY = {x['chance']:.6e}", 'COLLISION_PROBABILITY_METHOD = FOSTER-1992']
    star = x['source'] != 'catalogue'
    for i, (name, num, des, s, sg, src, how, move) in enumerate(((NAMES[x['sat']], NUMBER[x['sat']], IDS[x['sat']], a, x['ours'], 'EDAR FORECAST', 'CALCULATED', 'YES'), (x['other'], *x['id'], b, x['theirs'], 'OPERATOR FILE' if star else 'GP ELEMENTS', 'CALCULATED' if star else 'DEFAULT', 'YES' if star else 'N/A'))):
        out += [f'OBJECT = OBJECT{i + 1}', f'OBJECT_DESIGNATOR = {num}', 'CATALOG_NAME = SATCAT', f'OBJECT_NAME = {name}', f'INTERNATIONAL_DESIGNATOR = {des}', f'EPHEMERIS_NAME = {src}', f'COVARIANCE_METHOD = {how}', f'MANEUVERABLE = {move}', 'REF_FRAME = GCRF']
        out += [f'{k} = {y / 1e3:.6f} [km]' for k, y in zip('XYZ', s[:3])] + [f'{k}_DOT = {y / 1e3:.9f} [km/s]' for k, y in zip('XYZ', s[3:])]
        r, t, n = (max(y, .1) for y in sg); q = [r, t, n, SPEED * t, SPEED * r, SPEED * n]                               # velocity: the same rough floor as in the OEM
        out += [f"C{AX[j]}_{AX[k]} = {q[j]**2 if j == k else 0:.6e} [{('m**2', 'm**2/s', 'm**2/s**2')[(j > 2) + (k > 2)]}]" for j in range(6) for k in range(j + 1)]
    return '\n'.join(out) + '\n'

if __name__ == '__main__':
    now = L.from_unix(time.time()); t0 = math.ceil(now / 60) * 60.; b = tabrakan.best(sys.argv[1]) if len(sys.argv) > 1 else None
    D = pathlib.Path(__file__).parent/'data/oem'; D.mkdir(exist_ok=True)
    O = D.parent/'ocm'; O.mkdir(exist_ok=True)
    def write(s):
        for p, f in ((D/f'{s}.oem', oem), (O/f'{s}.ocm', ocm)):
            p.unlink(missing_ok=True)                                  # never leave yesterday's forecast behind
            try: p.write_text(f(s, now, t0, b and b[1].get(s), b and b[0])); print(p, flush=True)
            except OSError as e: return print('no forecast for', s, '-', L.SOURCE[s], 'cannot be reached:', repr(e)[:80], flush=True)
    with ThreadPoolExecutor(5) as ex: list(ex.map(write, L.SATS))      # one source that hangs must not hold up the others
    P = pathlib.Path(__file__).parent/'data/tabrakan.json'; P = [x for x in json.loads(P.read_text())['close'] if 'state' in x] if P.exists() else []; C = D.parent/'cdm'; C.mkdir(exist_ok=True)
    for f in C.glob('*.cdm'): f.unlink()                             # yesterday's list
    for x in P: (C/f"{x['sat']}_{x['id'][0]}_{L.stamp(x['tca'], '%Y%m%dT%H%M%S')}.cdm").write_text(cdm(x, now))
    print(len(P), 'close approaches in', C)
