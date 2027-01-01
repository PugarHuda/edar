"""python test_segel.py  (no network)"""
import base64, json, math, random
import nilai, segel
from nilai import HOURS, SATS
random.seed(1); HK = '5F' + 'x' * 46; R = 35366400
def made(sats=SATS, k=7): return {s: [[random.uniform(-7.1e6, 7.1e6) for _ in range(3)] + [10**random.uniform(-2, 5) for _ in range(3)] + [random.uniform(-.99, .99)][:k - 6] for _ in HOURS] for s in sats}
for sats in (SATS, SATS[:2], ['TSX']):
    for k in (6, 7):
        f = made(sats, k); t = segel.seal(R, HK, f); b = segel.unseal(t, R, HK); g = nilai.unpack(b, R, HK)
        assert list(g) == list(sats) and ' ' not in t and len(f'edar2 {R} {t}') <= 620
        for s in sats:
            for x, y in zip(f[s], g[s]):
                assert math.dist(x[:3], y[:3]) < .01 and all(abs(a / c - 1) < .051 and (a < 1 or abs(a / c - 1) < 1e-3) for a, c in zip(x[3:6], y[3:6])) and abs(sum(x[6:]) - sum(y[6:])) <= .0051
        assert segel.unseal(segel.seal(R, HK, g), R, HK) == b                                              # packing it again changes nothing
# the rounding is far below what the score can see (0.1 m)
T = {s: [[6.8e6, 1e5, 2e5, 100., 5000., 5500.]] * 5 for s in SATS}; f = {s: [[6.8e6 + 3.123456, 1e5 + 7.654321, 2e5 - 1.23456, 2.34567, 9.87654, 1.23456, -.456]] * 5 for s in SATS}
g = nilai.unpack(segel.unseal(segel.seal(R, HK, f), R, HK), R, HK); a, b = (nilai.score(x, T, {s: [[6.8e6 + 9, 1e5, 2e5] + r for r in nilai.REF[s]] for s in SATS}) for x in (f, g)); assert all(abs(a[l] - b[l]) < .002 for l in a), (a, b)
# strangers
t = segel.seal(R, HK, made()); raw = base64.b85decode(t); enc = lambda b: base64.b85encode(b).decode()
assert segel.unseal(t, R, 'other') is None and segel.unseal(t, R + 14400, HK) is None                          # a copied entry, or one of another round
head = segel.tag(R, HK)
for bad in ('', 'é', 'x y', '~' * 605, '"' * 50, t[:-1], t + t, enc(head), enc(head + b'\0'), enc(head + b'\xff' + raw[9:]), enc(head + b'\x01' + raw[9:]), enc(raw[:-19]), enc(raw + b'\0'), 'z' * 100000): assert segel.unseal(bad, R, HK) is None, bad[:20]
for _ in range(20000):                                                                                       # any bytes behind the right name: a valid file or None, never an error
    n = random.randrange(6); b = segel.unseal(enc(head + bytes([random.randrange(32)]) + random.randbytes(95 * n)), R, HK); assert b is None or nilai.unpack(b, R, HK)
assert segel.small(1e9) == 59999 and segel.small(.001) == 10 and segel.small(9.9996) == 10000 + 1000
print('ok', len(t), 'characters')
