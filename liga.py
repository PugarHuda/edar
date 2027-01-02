"""The live league: open models forecast the next round of the subnet, before the satellites get there. No wallet, no chain, no pay.
python liga.py ramal NAME FOLDER   models/NAME.py forecasts the next round -> FOLDER/NAME.json   (code of a stranger: a machine without rights)
python liga.py terima FOLDER       keep what is valid -> data/liga/ROUND.json, only before the start (another machine, runs no model)
python liga.py nilai               score the rounds that are over -> data/liga/papan.json
The same rounds and the same rules as on the subnet (nilai.py). GitHub shows when a round file was pushed, and the file names the run that made it, so
anyone can see that it is older than the orbits it is judged by. Started by .github/workflows/liga.yml"""
import json, math, os, pathlib, re, statistics, sys, time
import langit as L, nilai, ramal
from hasil import start
from nilai import LANES, SATS, Board
D = pathlib.Path(__file__).parent/'data/liga'; EVERY = 14400                                # drand rounds between two starts, as on the subnet
EARLY = 300                                                                                  # s: later than this before the start, a file might not be public in time
SOON = 4 * 3600                                                                              # s: a run long before the start would forecast with old data
DONE, PATIENCE = 32 * 3600, 48 * 3600                                                        # as in rantai.py

def upcoming(now) -> int:
    r = EVERY * (int((now - start(0)) / (3 * EVERY)) - 2)
    while start(r) <= now: r += EVERY
    return r

def baseline(now, t0) -> dict:
    """The free model, from the files that are out now: what a model of the league has too."""
    ramal.AGE = t0 - now; out = {}
    for s in SATS:
        try: out |= ramal.yardstick(t0, [s])
        except OSError as e: print('left out:', s, repr(e)[:100])                            # source away: no model has it, nobody is judged on it
    return out

def accept(folder, now, free=baseline) -> bool:
    r = upcoming(now); t0 = start(r); O = D/f'{r}.json'
    if O.exists() or not EARLY <= t0 - now <= SOON: return False
    F = {'free': free(now, t0)}
    if not F['free']: return False
    for p in sorted(pathlib.Path(folder).glob('*.json')):
        if re.fullmatch(r'\w{1,40}', p.stem, re.A) and p.stem not in F and p.stat().st_size <= nilai.MAX_BYTES and (f := nilai.unpack(p.read_bytes(), r, p.stem)): F[p.stem] = f
    D.mkdir(parents=True, exist_ok=True); O.write_text(json.dumps(dict(round=r, start=L.stamp(t0, '%Y-%m-%d %H:%M'), made=L.stamp(now, '%Y-%m-%d %H:%M'), run=os.getenv('GITHUB_RUN_ID'), forecasts=F))); return True

def settle(now, truth=L.truth) -> list:
    P = D/'papan.json'; old = json.loads(P.read_text())['rounds'] if P.exists() else []; have = {q['round'] for q in old}; out = []
    for p in sorted(D.glob('[0-9]*.json')):
        d = json.loads(p.read_text()); r = d['round']; t0 = start(r); F = d['forecasts']; free = F['free']; T = {}; away = []
        if r in have or now < t0 + DONE: continue
        for s in SATS:
            try: T[s] = truth(s, t0, ramal.TARGETS, t0 + DONE) if s in free else [None] * len(ramal.TARGETS)      # nobody had data: nobody is judged
            except OSError as e: print(r, s, repr(e)[:100]); away.append(s); T[s] = [None] * len(ramal.TARGETS)
        if away and now < t0 + DONE + PATIENCE: continue
        X = {n: nilai.score(f, T, free) for n, f in F.items()}; near = lambda f, i: [math.dist(f[s][i][:3], T[s][i][:3]) for s in f if T[s][i] is not None]
        out.append(dict(round=r, start=d['start'], away=away, free=[X['free'][l] for l in LANES] if X['free'] else None, scores={n: [x[l] for l in LANES] for n, x in X.items() if x and n != 'free'},
                        miss={n: [round(statistics.median(m), 2) if (m := near(f, i)) else None for i in range(len(ramal.TARGETS))] for n, f in F.items()}))
    B = sorted(old + out, key=lambda q: q['round']); wait = sorted({int(p.stem) for p in D.glob('[0-9]*.json')} - {q['round'] for q in B}); D.mkdir(parents=True, exist_ok=True)
    P.write_text(json.dumps(dict(table=table(B), waiting=wait, rounds=B))); return B

def table(rounds) -> list:
    """Average lead over the free model, and what the rules of the subnet would pay. Of two equal models the one that was here first is senior."""
    B = Board(); R = [q for q in rounds if q['scores']]
    for q in R: B.add(q['round'], {n: dict(zip(LANES, x)) for n, x in q['scores'].items()}, {n: n for n in q['scores']}, base=dict(zip(LANES, q['free'])))
    pay = {l: B.pay(l) for l in LANES} if R else {}; out = []
    for n in sorted({n for q in R for n in q['scores']}):
        d = [[a - b for a, b in zip(q['scores'][n], q['free'])] for q in R if n in q['scores']]
        out.append(dict(name=n, rounds=len(d), better=sum(x[0] > 0 for x in d), position=round(statistics.mean(x[0] for x in d), 3), honesty=round(statistics.mean(x[1] for x in d), 3), earn=[round(100 * pay[l].get(n, 0)) for l in LANES]))
    return sorted(out, key=lambda x: -x['position'])

if __name__ == '__main__':
    import latihan
    now = L.from_unix(time.time()); what = sys.argv[1] if len(sys.argv) > 1 else ''
    if what not in ('ramal', 'terima', 'nilai'): sys.exit(__doc__)
    if what != 'nilai' and ((D/f'{upcoming(now)}.json').exists() or start(upcoming(now)) - now > 6 * 3600): sys.exit(print('nothing to do for round', upcoming(now)))
    latihan.skip(latihan.silent())
    if what == 'ramal':
        n, folder, r = sys.argv[2], sys.argv[3], upcoming(now); f = ramal.forecast(now, start(r), 'models.' + n); print(n, r, *f)
        if f: (pathlib.Path(folder)/f'{n}.json').write_bytes(nilai.pack(r, n, f))
    elif what == 'terima': print('sealed' if accept(sys.argv[2], now) else 'too late')
    else: B = settle(now); print(len(B), 'rounds scored'); print(*table(B), sep='\n')
