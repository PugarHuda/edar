"""Forecast in the format operators already read (CCSDS Orbit Ephemeris Message, 502.0-B): python ekspor.py [folder of a validator] -> data/oem/
One file per satellite: a position and velocity every minute for 24 h, and the uncertainty at the five lead times."""
import json, math, pathlib, sys, time
import numpy as np
import langit as L, ramal, tabrakan
IDS = dict(S1C='2024-235A', S1D='2025-251A', GF1='2018-047A', GF2='2018-047B', TSX='2007-026A')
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
        sg = [x / 1e3 for x in (rows[i][3:] if rows else tabrakan.ours(s, h))]; n = 1.1e-3; v = [n * sg[1], n * sg[0], n * sg[2]]; d = [*sg, *v]
        out += [f'EPOCH = {f(e)}', 'COV_REF_FRAME = RTN'] + [' '.join(f'{d[a]**2 if a == b else 0:.6e}' for b in range(a + 1)) for a in range(6)]
    out += ['COVARIANCE_STOP']
    return '\n'.join(out) + '\n'

if __name__ == '__main__':
    now = L.from_unix(time.time()); t0 = math.ceil(now / 60) * 60.; b = tabrakan.best(sys.argv[1]) if len(sys.argv) > 1 else None
    D = pathlib.Path(__file__).parent/'data/oem'; D.mkdir(exist_ok=True)
    for s in L.SATS: (D/f'{s}.oem').write_text(oem(s, now, t0, b and b[1].get(s), b and b[0])); print(D/f'{s}.oem')
