"""python test_latihan.py  (no network)"""
import contextlib
import latihan as A, nilai as N
T = [[7e6, 0., 0., 0., 7500., 0.]] * 5; near = [[7e6 + 1, 1., 1., *N.REF['S1C'][i]] for i in range(5)]; far = [[7e6 + 300, 900., 300., *N.REF['S1C'][i]] for i in range(5)]
q = [(s, 'TimeoutError()', None, None) if s in ('GF1', 'GF2', 'TSX') else (s, T, near, far) for s in N.SATS]
t, you, free = A.entry(q); assert t['GF1'] == [None] * 5 and set(you) == set(free) == {'S1C', 'S1D'}
B = A.play([A.entry(q)] * 8); assert len(B.rounds) == 8 and all(s['you'][0] > b[0] for _, s, b in B.rounds), 'a source that is away must not cost the whole round'
q[0] = ('S1C', T, None, far); assert A.play([A.entry(q)]).rounds[0][1]['you'][0] < B.rounds[0][1]['you'][0], 'leaving out a satellite must cost'
# a server that does not answer is asked once, not again for every forecast: 82 s each time made practice last 19 minutes on 1 January 2027
def connect(a, timeout):
    if a[0] == 'gone.example': raise TimeoutError('timed out')
    return contextlib.nullcontext()
assert A.silent(['https://gone.example/x/', 'https://here.example/y'], connect) == ['gone.example']
asked = []; real = A.L.get; A.L.get = lambda u: asked.append(u) or b'x'; A.skip(['gone.example']); assert A.L.get('https://here.example/y') == b'x'
try: A.L.get('https://gone.example/x/1'); raise AssertionError('must count as an outage')
except OSError: pass
assert asked == ['https://here.example/y']; A.L.get = real
print('ok')
