"""Export and recheck. Run: python test_hasil.py"""
import json, pathlib, tempfile
import hasil as H, nilai
from gudang import Store
H.D = pathlib.Path(tempfile.mkdtemp()); S = Store(tempfile.mkdtemp()); R0, R1 = 35000000, 35014400
sky = {s: [[7e6, 1e5 * i, 0., 0., 7500., 0.] for i in range(5)] for s in nilai.SATS}; truth = lambda s, t0, t, now: sky[s]
def entry(r, h, off): return nilai.pack(r, h, {s: [[p[0] + off, *p[1:3], 5., 50., 5.] for p in sky[s]] for s in nilai.SATS})
B = nilai.Board(); f = {h: entry(R0, h, o) for h, o in (('ani', 1.), ('budi', 30.))}
bar = lambda t0: {s: [[p[0] + 3, *p[1:3], *r] for p, r in zip(sky[s], nilai.REF[s])] for s in nilai.SATS}
B.add(R0, {h: nilai.score(nilai.unpack(b, R0, h), sky) for h, b in f.items()}, {h: h for h in f}, None, nilai.score(bar(0), sky))
for b in f.values(): S.put(b)
S.put(b'junk'); S.put(b'[1]'); late = entry(R1, 'ani', 1.); locked = S.put(late); S.put(entry(R1, 'ani', 2.))
sha = S.put(json.dumps(dict(round=R1, pending={R1: {'ani': [locked, 'y']}}, since=B.since, rounds=B.rounds)).encode()); (S.dir/'HEAD').write_text(sha)
H.export(S.dir, 7, truth); z = json.loads((H.D/'papan.json').read_text())['misfit'][str(R0)]; assert len(z['ani']) == 25 and all(abs(abs(x[0]) - .2) < .01 for x in z['ani'][:5]), z['ani'][:5]   # 1 m off along x at a stated 5 m
assert H.check(truth=truth, bar=bar) == 0
assert sorted(p.name for p in (H.D/'ronde').iterdir()) == [f'{R0}.json', f'{R1}.json']
assert json.loads((H.D/f'ronde/{R1}.json').read_text()) == {'ani': late.decode()}      # out before the answer exists, and only the file that was committed on chain
p = H.D/f'ronde/{R0}.json'; j = json.loads(p.read_text()); j['budi'] = entry(R0, 'budi', 2.).decode(); p.write_text(json.dumps(j)); assert H.check(truth=truth, bar=bar) == 1  # a swapped forecast shows
try:
    import rantai
    assert all(H.start(r) == rantai.start(r, H.GRACE) for r in range(R0, R0 + 40))      # same clock as the validators
except ModuleNotFoundError: print('bittensor not installed: clock not compared')
print('ok')
