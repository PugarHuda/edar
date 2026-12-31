"""A third witness: is the orbit that we score against really where the satellite was?  python laser.py [FROM TO]   (dates like 20261202 20261221; log in bukti-laser.txt)
The truth of the subnet comes from GFZ and ESA. Laser stations around the world, run by others, measure the distance to GRACE-FO and TerraSAR-X to about a centimetre.
We compare each of these distances with the distance to our truth. Public files, no account: normal points from EDC (Munich), station positions from ILRS (NASA).
Corrected: air (Marini and Murray, 1973) and the offset between ground mark and telescope. 
The reflector is not at the centre of mass of the satellite: the first numbers ignore that, the last column fits one fixed position of it per satellite.
TanDEM-X flies next to TerraSAR-X, and stations sometimes hit the wrong one. A distance that is more than 5 m off for TerraSAR-X and less than 5 m for TanDEM-X counts as such a hit.
Left out: 7807, 7816 and 7817, new stations for which the file of ILRS itself says that the positions are place holders.
A distance sees an error only along the line of sight. Sentinel-1 is not tracked by lasers."""
import math, re, sys, urllib.request
import numpy as np
import langit as L, nilai
ILRS = 'https://ilrs.gsfc.nasa.gov/docs/'; EDC = 'https://edc.dgfi.tum.de/pub/slr/data/npt_crd_v2/'; NAME = dict(GF1='gracefo1', GF2='gracefo2', TSX='terrasarx', TDX='terrasarx'); C = 299792458.; NEW = ('7807', '7816', '7817')

def snx(text, year=2027.0):
    """{station: position} at `year`; the last solution of each station counts"""
    P = {}
    for l in text[text.index('+SOLUTION/ESTIMATE'):text.index('-SOLUTION/ESTIMATE')].splitlines():
        f = l.split()
        if len(f) >= 9 and f[1][:3] in ('STA', 'VEL'): P.setdefault((f[2], f[4]), {})[f[1]] = float(f[8]); P[f[2], f[4]]['t'] = f[5]
    out = {}
    for (s, n), d in sorted(P.items(), key=lambda x: (x[0][0], int(x[0][1]) if x[0][1].isdigit() else 0)):
        y, k, _ = d['t'].split(':'); dt = year - (2000 + int(y) + int(k) / 365.25); out[s] = np.array([d['STA' + a] + dt * d.get('VEL' + a, 0) for a in 'XYZ'])
    return out

def ecc(text):
    """{station: (telescope minus ground mark)}, newest entry"""
    out = {}
    for l in text.splitlines():
        if m := re.match(r' *(\d{4}) .* XYZ *(-?\d+\.\d{4}) *(-?\d+\.\d{4}) *(-?\d+\.\d{4})', l): out[m[1]] = np.array([float(v) for v in m.groups()[1:]])   # in order of date
    return out

def points(text):
    """[(station, seconds since 2026 when the light met the satellite, metres one way, wavelength in um, pressure hPa, temperature K, humidity %)]"""
    out = []; sta = day = None; wave = {}; met = []; pts = []; last = 0
    def close():
        for t, tof, w in pts:
            if met: m = min(met, key=lambda x: abs(x[0] - t)); out.append((sta, day + t + tof / 2, tof * C / 2, w, *m[1:]))
    for l in text.splitlines():
        f = l.split(); k = f[0].lower() if f else ''
        if k in ('h1', 'h8', 'h9'): close(); wave, met, pts, last = {}, [], [], 0
        elif k == 'h2': sta = f[2]
        elif k == 'h4': day = L.sec(f'{int(f[2]):04}{int(f[3]):02}{int(f[4]):02}T000000')
        elif k == 'c0': wave[f[3]] = float(f[2]) / 1000
        elif k in ('20', '11'):
            t = float(f[1]); t += 86400 * (t < last - 43200); last = t
            if k == '20': met.append((t, *map(float, f[2:5])))
            elif f[4] == '2' and f[3] in wave: pts.append((t, float(f[2]), wave[f[3]]))      # 2: the time is that of the shot
    close(); return out

def air(sinE, P, T, rh, lat, h, w):
    """Metres that the air adds to a one-way distance (Marini and Murray)."""
    e = rh / 100 * 6.11 * 10**(7.5 * (T - 273.15) / (237.3 + T - 273.15)); c = math.cos(2 * lat); K = 1.163 - .00968 * c - .00104 * T + .00001435 * P
    A = .002357 * P + .000141 * e; B = 1.084e-8 * P * T * K + 4.734e-8 * P * P / T * 2 / (3 - 1 / K); f = .9650 + .0164 / w**2 + .000228 / w**4
    return f / (1 - .0026 * c - .00031 * h / 1000) * (A + B) / (sinE + B / (A + B) / (sinE + .01))

def misses(sat, a, b, P):
    """{(station, time): (measured minus computed distance in metres, direction from the station in the frame radial, along, across)} on the days a..b"""
    out = {}; t, x, _ = L.track(sat, a - 1800, b + 86400 + 1800, b + 4 * 86400); t, i = np.unique(t, return_index=True); x = x[i]
    for d in np.arange(a, b + 1, 86400.):
        u = f'{EDC}{NAME[sat]}/{L.stamp(d, '%Y')}/{NAME[sat]}_{L.stamp(d)}.np2'; q = L.get(u).decode('latin1')
        for s, tb, r, w, pr, T, rh in points(q) if q.lower().startswith('h1') else []:
            if s not in P: continue
            i = int(np.clip(np.searchsorted(t, tb) - 5, 0, len(t) - 10)); k = slice(i, i + 10)
            if not t[k][0] <= tb <= t[k][-1] or t[k][-1] - t[k][0] > 541: continue
            y = L.at(np.c_[t[k], x[k]], np.array([tb]))[0]; v = y[:3] - P[s]; g = np.linalg.norm(v); up = P[s] / np.linalg.norm(P[s]); sinE = v @ up / g; R = np.linalg.norm(P[s]); sl = up[2]
            h = R - 6378137 * (1 - sl * sl / 298.257)
            if sinE > .17: out[s, tb] = r - air(sinE, pr, T, rh, math.asin(sl), h, w) - g, -np.array(nilai.rtn(y, P[s])) / g
    return out

if __name__ == '__main__':
    a, b = (L.sec(x + 'T000000') for x in (sys.argv[1:3] if len(sys.argv) == 3 else ('20261202', '20261221')))
    P = snx(L.get(ILRS + '2023/SLRF2020_POS+VEL_2023.10.02.snx').decode('latin1')); E = ecc(L.get(ILRS + '2026/slrecc.260527.ILRS.xyz.snx').decode('latin1')); P = {s: p + E[s] for s, p in P.items() if s in E and s not in NEW}
    L.DIR['TDX'] = 'L20'; print(f'{L.stamp(a)} to {L.stamp(b)}: laser distance minus distance to our truth\n{"":6}distances  stations   typical (median)   within 1 m   within 2 m   typical, reflector fitted')
    for s in ('GF1', 'GF2', 'TSX'):
        q = misses(s, a, b, P); odd = [k for k, v in q.items() if abs(v[0]) > 5]; twin = misses('TDX', a, b, P) if odd and s == 'TSX' else {}; hit = [k for k in odd if k in twin and abs(twin[k][0]) < 5]
        for k in hit: del q[k]
        m = np.array([v[0] for v in q.values()]); U = np.array([v[1] for v in q.values()]); ok = abs(m) < 5; d = np.linalg.lstsq(U[ok], m[ok], rcond=None)[0]; f = np.median(abs(m - U @ d))
        print(f'{s:6}{len(m):9}{len({k[0] for k in q}):10}{np.median(abs(m)):17.2f} m{(abs(m) < 1).mean():13.1%}{(abs(m) < 2).mean():13.1%}{f:26.2f} m', f'  reflector at {np.round(d, 2).tolist()} m (up, along, sideways)', flush=True)
        if odd: print(f'      left out: {len(hit)} distances of {len({(h, t // 1800) for h, t in hit})} passes that hit the twin TanDEM-X; {len(odd) - len(hit)} unexplained', flush=True)
