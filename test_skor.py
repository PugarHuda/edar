"""Two programs for one set of rules: nilai.py (what the validators run) and skor.js (written again in another language, for ronde.html). They must agree on
thousands of random forecasts, broken files and whole seasons. Needs node. Run: python test_skor.py"""
import json, math, random, subprocess
import nilai as N
g = random.Random(4); S = [6.8e6, 1e5, 2e5, 100., 5000., 5500.]; ask, want = [], []
def rows(size, lean): return [[S[0] + g.gauss(0, size) * r[0], S[1] + g.gauss(0, size) * r[1], S[2] + g.gauss(0, size) * r[2], *(x * math.exp(g.gauss(0, .5)) for x in r), *([g.uniform(-.99, .99)] if lean else [])] for r in N.REF['S1C']]
def sky(): return {s: [None if g.random() < .2 else [x + g.gauss(0, 50) for x in S] for _ in range(5)] for s in N.SATS}
def cast(f): return {s: rows(f, g.random() < .5) for s in N.SATS if g.random() < .8}
for _ in range(600):
    T, free, b = sky(), cast(1), N.pack(7, 'a', cast(g.choice([.01, .5, 1, 5, 1e4]))); ask.append(['score', b.decode(), 7, 'a', T, free]); want.append(N.score(N.unpack(b, 7, 'a'), T, free))
b = N.pack(7, 'a', {'S1C': rows(1, True)}).decode()
for bad in ('', '[]', 'null', '5', '{"edar":1}', '[' * 9000, 'x' * 99999, b.replace('"round":7', '"round":8'), b.replace('"a"', '"b"'), b.replace('[[', '[[1e999,', 1), b.replace('[[', '[["x",', 1), b.replace('[[', '[[0,', 1), N.pack(7, 'a', {'S1C': [[1, 2, 3, 0, 1, 1]] * 5}).decode(),
            N.pack(7, 'a', {'S1C': [[1, 2, 3, 1, 1, 1, .995]] * 5}).decode(), N.pack(7, 'a', {'X': 1}).decode(), N.pack(7, 'a', {'S1C': 5}).decode(), N.pack(7, 'a', {'S1C': [[1, 2, 3, 1, 1, 1]] * 4}).decode(), b): T = sky(); ask.append(['score', bad, 7, 'a', T, None]); want.append(N.score(N.unpack(bad.encode(), 7, 'a'), T))
for k in range(60):                                                                     # whole seasons: who is paid what
    B = N.Board(); m = {f'm{i}': g.choice([0, .1, .3, .5, .55, 1]) for i in range(g.choice([1, 2, 5, 12]))}; begin = {h: g.choice([0, 0, 3, 9]) for h in m}
    for r in range(g.choice([4, 6, 15, 40])): B.add(r, {h: {l: v + g.gauss(0, .2) for l in N.LANES} for h, v in m.items() if r >= begin[h] and g.random() < .95}, {h: format(g.randrange(99), '02d') for h in m}, None, {l: g.gauss(0, .1) for l in N.LANES})
    ask.append(['pay', B.since, B.rounds]); want.append({l: B.pay(l) for l in N.LANES})
got = json.loads(subprocess.run(['node', '-e', "const S=require('./skor.js');let t='';process.stdin.on('data',x=>t+=x).on('end',()=>console.log(JSON.stringify(JSON.parse(t).map(([k,...a])=>k==='pay'?S.pay(...a):S.score(S.unpack(a[0],a[1],a[2]),a[3],a[4])))))"],
    input=json.dumps(ask), capture_output=True, text=True, check=True).stdout)
def same(a, b): return a == b if a is None or b is None else set(a) == set(b) and all(same(a[k], b[k]) if isinstance(a[k], dict) else abs(a[k] - b[k]) < 2e-6 for k in a)
bad = [(i, a, b) for i, (a, b) in enumerate(zip(want, got)) if not same(a, b)]; assert len(got) == len(want) and not bad, bad[:3]
assert sum(w is not None for w in want) > 600 and any(w and w.get('posisi') for w in want[-60:])
print('ok', len(want), 'cases, the same in both programs')
