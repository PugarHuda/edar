"""python test_langit.py  (no network: made-up arcs)"""
import numpy as np
import langit as L
# a server that answers, but with somebody else's page: GFZ took its systems off the net on 31 December 2026, and the server of its notice says 404 to every address.
# That must be an outage, which validators vote on, and never "no data". A real gap of some days is still a gap
DAY = 86400; day = lambda d: f'<a href="GFZOP_NRT_L64_G_{L.stamp(d)}_000000_{L.stamp(d)}_120000_v01.sp3.gz">x</a> {L.stamp(d, "%Y-%m-%d")} 13:00'
def site(have): L.get = lambda u: next((day(d).encode() for d in have if L.stamp(d, '/%Y/%j/') in u), b'')
def ask():
    try: return len(L.files('GF1', 300 * DAY, 301 * DAY, 400 * DAY))
    except OSError: return 'away'
real = L.get; site([300 * DAY]); assert ask() == 1
site([296 * DAY]); assert ask() == 0                                                                     # the archive is there, these days are not
site([]); assert ask() == 'away'; L.get = lambda u: b'<h1>The GFZ is currently not available.</h1>'; assert ask() == 'away'; L.get = real
t = np.arange(0., 14400, 10); w = 1e-3
def orbit(t): return np.c_[7e6 * np.cos(w * t), 7e6 * np.sin(w * t), 0 * t, -7e3 * np.sin(w * t), 7e3 * np.cos(w * t), 0 * t]
x = np.c_[t, orbit(t)]; g = np.arange(63., 14000, 60); assert np.abs(L.at(x, g) - orbit(g)).max() < 1e-4          # interpolation
# stitching: the file published first wins, later files and files not yet out change nothing
A = {'a': x[:900], 'b': x[600:], 'c': x + [0, *[5] * 6]}; F = [(10, 0, 8990, 'a'), (20, 6000, 14390, 'b'), (30, 0, 14390, 'c')]
L.arc = A.get; L.files = lambda s, a, b, now: [f for f in F if f[0] <= now]
T, X, N = L.track('GF1', 60, 14000, 25); U, Y, _ = L.track('GF1', 60, 14000, 99); assert np.abs(X - orbit(T)).max() < 1e-4 and np.array_equal(X, Y) and N.max() == 1
T, X, N = L.track('GF1', 60, 14000, 15); assert T.max() < 8990 - L.EDGE                                                      # b is not out yet
# engine: a real gravity field, integrated, with a 5 mm/s push at one moment
def fly(push):
    y = np.array([6.83e6, 0, 0, 0, 5e2, 7.6e3]); o = [y]; h = 30.
    f = lambda y: np.r_[y[3:], L.pull(y[None])[0]]
    for i in range(120):
        a = f(y); b = f(y + h / 2 * a); c = f(y + h / 2 * b); d = f(y + h * c); y = y + h / 6 * (a + 2 * b + 2 * c + d)
        if i == 66: y = y + [0, 0, 0, 0, 0, push]
        o.append(y)
    return np.array(o)[::2]
q = 60. * np.arange(61); n = np.zeros(61, int); assert L.burns(q, fly(0), n) == [] and L.burns(q, fly(.005), n) == [1980.]
L.PRE = 0; y = fly(.005); L.track = lambda *a: (q, y, n); r = L.truth('GF1', 0, [600, 1800, 3600], 0); assert r[0] is not None and r[1] is not None and r[2] is None  # void only after the push
L.track = lambda *a: (q[30:], y[30:], n[30:]); assert L.truth('GF1', 0, [600, 3600], 0) == [None, None]                     # a hole could hide a push
L.track = lambda s, a, b, now: (q[q >= a], y[q >= a], n[q >= a]); assert L.truth('GF1', 2400, [600], 0)[0] is not None; L.PRE = 2400; assert L.truth('GF1', 2400, [600], 0) == [None]   # push just before the start
print('ok')
