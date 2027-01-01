"""Export and recheck. Run: python test_hasil.py"""
import json, pathlib, tempfile
from types import SimpleNamespace as NS
import hasil as H, nilai
from gudang import Store
H.D = pathlib.Path(tempfile.mkdtemp()); S = Store(tempfile.mkdtemp()); R0, R1 = 35000000, 35014400; clock = [R1 + 14400]; H.time = NS(time=lambda: H.DRAND + 3 * clock[0])
sky = {s: [[7e6, 1e5 * i, 0., 0., 7500., 0.] for i in range(5)] for s in nilai.SATS}; truth = lambda s, t0, t, now: sky[s]
def entry(r, h, off): return nilai.pack(r, h, {s: [[p[0] + off, *p[1:3], 5., 50., 5.] for p in sky[s]] for s in nilai.SATS})
B = nilai.Board(); f = {h: entry(R0, h, o) for h, o in (('ani', 1.), ('budi', 30.))}
bar = lambda t0: {s: [[p[0] + 3, *p[1:3], *r] for p, r in zip(sky[s], nilai.REF[s])] for s in nilai.SATS}
bar0 = bar; bar = lambda t0, sats=nilai.SATS: {s: bar0(t0)[s] for s in sats}
B.add(R0, {h: nilai.score(nilai.unpack(b, R0, h), sky) for h, b in f.items()}, {h: h for h in f}, None, nilai.score(bar(0), sky))
for b in f.values(): S.put(b)
S.put(b'junk'); S.put(b'[1]'); late = entry(R1, 'ani', 1.); locked = S.put(late); S.put(entry(R1, 'ani', 2.))
sha = S.put(json.dumps(dict(round=R1, pending={R1: {'ani': [locked, 'y']}}, since=B.since, rounds=B.rounds)).encode()); (S.dir/'HEAD').write_text(sha)
gfz = lambda s, now, t0: [[p[0], p[1] + 40, p[2]] for p in sky[s]] if s == 'GF1' else None
air = lambda now, days: [(H.start(R0) + 3 * 3600 * i, 5. + 60 * (i == 9)) for i in range(20)]
prints = lambda r, away: {'a.EOF': 'x' * 64}
H.export(S.dir, 7, truth, bar, gfz, air, prints); assert json.loads((H.D/'papan.json').read_text())['ap'] == {str(R0): 5.}                 # strongest ap while the satellites fly, not after
m = json.loads((H.D/'papan.json').read_text())['miss'][str(R0)]
assert m['official'] == {'GF1': [40.] * 5} and m['free']['S1C'] == [3.] * 5 and m['budi']['TSX'] == [30.] * 5 and set(m) == {'official', 'free', 'ani', 'budi'}, m
b = json.loads((H.D/f'benar/{R0}.json').read_text()); assert nilai.score(nilai.unpack(f['ani'], R0, 'ani'), b['truth'], b['free']) == B.rounds[0][1]['ani'] or [*nilai.score(nilai.unpack(f['ani'], R0, 'ani'), b['truth'], b['free']).values()] == B.rounds[0][1]['ani']; assert json.loads((H.D/'papan.json').read_text())['since'] == B.since   # enough to redo the sum in a browser
assert not list((H.D/'state').iterdir())                                                 # the validators have sealed it until the next round
clock[0] += 200; H.export(S.dir, 7, truth, bar, gfz, None, prints); assert [p.name for p in (H.D/'state').iterdir()] == [f'{R1}.json']; (H.D/f'state/{R1}.json').unlink(); clock[0] -= 200   # the chain has opened it: published, also while the validators stand still
new = S.put(json.dumps(dict(round=R1 + 14400, pending={}, since=B.since, rounds=B.rounds)).encode()); (S.dir/'HEAD').write_text(new)
H.export(S.dir, 7, truth, bar, gfz, None, prints); assert [(p.name, p.read_bytes()) for p in (H.D/'state').iterdir()] == [(f'{R1}.json', S.get(sha))]; (S.dir/'HEAD').write_text(sha)
H.export(S.dir, 7, None, None, None, None, prints)                                                    # a settled round is measured once
# a source is away: the state stands still, while newer rounds are already collected and closed. They are published at once, not days later
R2 = R1 + 14400; b2 = nilai.pack(R2, 'a', {'GF1': [[7e6, 0, 0, 1, 1, 1]] * 5}); sha2 = S.put(b2); (S.dir/f'round-{R2}.json').write_text(json.dumps(['o', {'a': [sha2, 'x']}])); H.export(S.dir, 7, None, None, None, None, prints)
j = json.loads((H.D/'papan.json').read_text()); assert R2 in j['waiting'] and j['entries'][str(R2)] == 1 and json.loads((H.D/f'ronde/{R2}.json').read_text()) == {'a': b2.decode()}; (S.dir/f'round-{R2}.json').unlink(); (S.dir/sha2).unlink(); (H.D/f'ronde/{R2}.json').unlink(); H.export(S.dir, 7, None, None, None, None, prints)
z = json.loads((H.D/'papan.json').read_text())['misfit'][str(R0)]; assert set(z) == {'ani', 'budi', 'free'} and z['ani'][1][3:] == [5., 50., 5., 3] and len(z['ani']) == 25 and all(abs(abs(x[0]) - .2) < .01 for x in z['ani'][:5]), z['ani'][:5]   # 1 m off along x at a stated 5 m
assert H.check(truth=truth, bar=bar) == 0
import contextlib, io
for q, w in ((prints, 'all the same'), (lambda r, away: {'a.EOF': 'y' * 64}, 'CHANGED SINCE: a.EOF')):                       # a source that swaps a file afterwards is seen
    with contextlib.redirect_stdout(io.StringIO()) as o: H.check(R0, truth, bar, q)
    assert '1 orbit files, ' + w in o.getvalue(), o.getvalue()
page = H.D/'papan.json'; keep = page.read_text(); j = json.loads(keep); dark = {s: sky[s] if s[:2] == 'S1' else [None] * 5 for s in sky}     # a round judged without GFZ can be redone, also when GFZ is back
j['away'] = {str(R0): ['gfz']}; j['rounds'][0]['scores'] = {h: [nilai.score(nilai.unpack(b, R0, h), dark)[l] for l in nilai.LANES] for h, b in f.items()}; j['rounds'][0]['yardstick'] = [nilai.score(bar(0), dark)[l] for l in nilai.LANES]
page.write_text(json.dumps(j)); assert H.check(truth=truth, bar=bar) == 0; page.write_text(keep)
assert sorted(p.name for p in (H.D/'ronde').iterdir()) == [f'{R0}.json', f'{R1}.json']
assert json.loads((H.D/f'ronde/{R1}.json').read_text()) == {'ani': late.decode()}      # out before the answer exists, and only the file that was committed on chain
p = H.D/f'ronde/{R0}.json'; j = json.loads(p.read_text()); j['budi'] = entry(R0, 'budi', 2.).decode(); p.write_text(json.dumps(j)); assert H.check(truth=truth, bar=bar) == 1  # a swapped forecast shows
try:
    import rantai
    assert all(H.start(r) == rantai.start(r, H.GRACE) for r in range(R0, R0 + 40))      # same clock as the validators
except ModuleNotFoundError: print('bittensor not installed: clock not compared')
pages = {'2026/': 'href="gf1_20261231.1.cpf.gz"> 2026-12-31 02:51 \nhref="gf1_20261231.3.cpf.gz"> 2026-12-31 18:36 ', '2027/': 'href="gf1_20270101.1.cpf.gz"> 2027-01-01 02:51 '}
import langit as L
real, L.get = L.get, lambda u: pages.get(u[-5:], '').encode(); now = L.sec('20270101T010000')
assert H.newest('GF1', now)[1] == 'gf1_20261231.3.cpf.gz' and H.newest('GF1', now + 7200)[1] == 'gf1_20270101.1.cpf.gz' and H.newest('S1C', now) is None   # over New Year
L.get = real; print('ok')
