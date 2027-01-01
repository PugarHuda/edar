"""python test_latihan.py  (no network)"""
import latihan as A, nilai as N
T = [[7e6, 0., 0., 0., 7500., 0.]] * 5; near = [[7e6 + 1, 1., 1., *N.REF['S1C'][i]] for i in range(5)]; far = [[7e6 + 300, 900., 300., *N.REF['S1C'][i]] for i in range(5)]
q = [(s, 'TimeoutError()', None, None) if s in ('GF1', 'GF2', 'TSX') else (s, T, near, far) for s in N.SATS]
t, you, free = A.entry(q); assert t['GF1'] == [None] * 5 and set(you) == set(free) == {'S1C', 'S1D'}
B = A.play([A.entry(q)] * 8); assert len(B.rounds) == 8 and all(s['you'][0] > b[0] for _, s, b in B.rounds), 'a source that is away must not cost the whole round'
q[0] = ('S1C', T, None, far); assert A.play([A.entry(q)]).rounds[0][1]['you'][0] < B.rounds[0][1]['you'][0], 'leaving out a satellite must cost'
print('ok')
