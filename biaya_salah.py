"""What does a wrong uncertainty cost an operator?  python biaya_salah.py   (seconds; log in bukti-biaya.txt)
An operator moves a satellite when the computed chance of a hit is above a limit. Take passes that are equally likely everywhere around the
satellite, a round uncertainty of true size s in the plane of the pass, and a stated size k * s. For a combined size of the two objects
a << s the chance at miss distance m is a^2 / (2 sigma^2) exp(-m^2 / (2 sigma^2)), so the operator moves inside a circle with
R^2 = 2 (k s)^2 ln(a^2 / (2 (k s)^2 limit)). The risk left outside it is exp(-R^2 / (2 s^2)), the number of moves grows with R^2.
A model, not a measurement: real uncertainties are long and thin, and operators also use other rules."""
import math
import numpy as np
PASS = dict(at=(85.3, -325.4), other=200.)   # a real pass of bukti-tabrakan.txt: TerraSAR-X and RASSVET-3 6, 23 Dec 2026 08:29:24 UTC, from public data; metres across the flight direction
A, LIMIT = 20., 1e-4            # m, both objects together; a common limit for a manoeuvre

def cost(s, k):
    """(share of the collision risk that is missed, moves compared with an honest uncertainty)"""
    r2 = lambda k: max(0., 2 * (k * s)**2 * math.log(A * A / (2 * (k * s)**2 * LIMIT)))
    return math.exp(-r2(k) / (2 * s * s)), r2(k) / r2(1) if r2(1) else math.nan

def simulated(s, k, n=4_000_000, seed=1):
    """The same by dice: predicted passes in a square, true pass = predicted + error; hits are counted in a disc of 20 m"""
    g = np.random.default_rng(seed); L = 5 * s; m = g.uniform(-L, L, (n, 2)); q = m + s * g.normal(size=(n, 2)); hit = (q**2).sum(1) < A * A; z = k * s
    move = A * A / (2 * z * z) * np.exp(-(m**2).sum(1) / (2 * z * z)) > LIMIT; return (hit & ~move).sum() / hit.sum(), int(hit.sum())

def warning(k, size=None):
    """Computed chance of a hit in that pass when the uncertainty of the other satellite is stated k times as large (or is `size` m). Ours (0.2 m) does not matter here"""
    import tabrakan
    return tabrakan.chance(np.array([*PASS['at'], 0.]), np.array([0, 0, 1.]), np.eye(3) * (size or k * PASS['other'])**2, A)

if __name__ == '__main__':
    print('A real warning: TerraSAR-X and RASSVET-3 6, 23 Dec 2026 08:29:24 UTC, computed miss 336 m, limit for a manoeuvre 1 in 10000')
    for t, c in (('as measured, 200 m', warning(1)), ('stated half as large', warning(.5)), ('stated three times as large', warning(3)), ('if the other one were known to 20 m', warning(1, 20.))):
        print(f'  uncertainty {t:36}', f'1 in {1 / c:.0f}' if c > 1e-12 else 'practically none', '-> move' if c > LIMIT else '-> stay')
    assert warning(1) > 10 * LIMIT and warning(.5) < LIMIT
    print('true size   stated / true   risk missed   moves compared with honest')
    for s in (50, 100, 200):
        for k in (1 / 3, 1 / 2, 1, 2, 3): c = cost(s, k); print(f'{s:6d} m {k:14.2f} {100 * c[0]:12.1f}% {c[1]:16.1f} x')
    for k in (1 / 3, 1):
        x, n = simulated(100, k); y = cost(100, k)[0]; print(f'check by dice at 100 m, stated / true {k:.2f}: missed {100 * x:.1f}% of {n} hits, formula {100 * y:.1f}%'); assert abs(x - y) < 4 * math.sqrt(max(y * (1 - y), 1e-3) / n) + .01
