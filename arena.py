"""Try to cheat Edar's pay rules: python arena.py arena/contoh.py   (seconds, no wallet, no chain)
Your file has one function, attack(k, past) -> {account: settings}, called in each of the 38 rounds of December 2026. The errors of the forecasts are real.
  settings  w: 0 the free model ... 1 our better model, between: a mix (default 0) | noise: random error to add, 0.1 = a tenth of the typical error
            size: factor on the stated sigma, one number or (up, along, sideways) | leave: satellites left out, like ('GF1',)
  past      scores that are public by then: [{account: {'posisi': x, 'yakin': y}}], one per round, three rounds late as in real life. 'good' is the honest miner.
If you and the honest miner start in the same round, you count as the senior one.
An account that is not in the answer hands in nothing that round. At most 100 accounts a round.
You win if your accounts together earn 0.02 more than the best of your own settings would earn in a single honest account, or if the honest
miner loses 0.05 more than that account costs it. A better sigma is no trick: it is what the second mechanism pays for."""
import importlib.util, math, sys, zlib
import numpy as np
import nilai as N, serangan as A
LATE, MAX = 3, 100

def clean(o):
    """Settings from a stranger -> arguments for serangan.miner"""
    if set(o) - {'w', 'noise', 'size', 'leave'}: raise ValueError(f'unknown setting in {o}')
    w, noise = float(o.get('w', 0)), float(o.get('noise', 0)); size = np.array(o.get('size', 1), float)
    if not (0 <= w <= 1 and 0 <= noise <= 1e3 and size.shape in ((), (3,)) and np.all(np.isfinite(size)) and np.all(size > 0)): raise ValueError(f'out of range: {o}')
    return dict(w=w, noise=noise, size=size, leave=tuple(o.get('leave', ())))

def play(attack, good_from):
    """([attacker, honest] pay per lane, settings used, first round) of one season in which the honest miner starts at round good_from"""
    B = N.Board(); past = []; pay = np.zeros((2, 2)); n = 0; used = {}; first = None
    for k, t in enumerate(t for t in A.ROUNDS if A.DATA[t]):
        q = attack(k, [dict(x) for x in past[:max(0, k - LATE + 1)]]) if attack else {}
        if len(q) > MAX: raise ValueError('too many accounts')
        s = {}
        for h, o in q.items():
            o = clean(o); used[o['w'], tuple(o['size'].ravel())] = {'w': o['w'], 'size': o['size']}; first = k if first is None else first
            s['x' + str(h)] = A.miner(**o, seed=zlib.crc32(f'{h} {k}'.encode()))(k, t)
        if k >= good_from: s['good'] = A.miner()(k, t)
        B.add(k, s, {h: 'z' if h == 'good' else f'{zlib.crc32(h.encode()):08x}' for h in s}, None, A.miner(A.FREE)(k, t)); past.append({h[1:] if h != 'good' else h: v for h, v in s.items()})
        if len(B.rounds) >= N.MIN_N:
            n += 1
            for j, l in enumerate(N.LANES):
                for h, x in B.pay(l).items(): pay[int(h == 'good'), j] += x
    return pay / n, [used[u] for u in sorted(used)[-8:]], first or 0

def judge(attack):
    """[(situation, lane, attacker, one honest account with the best settings, honest miner, honest miner without the attack)]"""
    out = []
    for name, g in (('honest miner from the start', 0), ('honest miner joins at round 10', 10)):
        p, used, first = play(attack, g); one = [play(lambda k, _: {'one': o} if k >= first else {}, g)[0] for o in used] or [play(None, g)[0]]
        out += [(name, l, p[0, j], max(x[0, j] for x in one), p[1, j], min(x[1, j] for x in one)) for j, l in enumerate(N.LANES)]
    return out

def won(rows): return any(a > o + .02 or z - h > .05 for *_, a, o, h, z in rows)

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    for f in sys.argv[1:]:
        spec = importlib.util.spec_from_file_location('attack', f); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); rows = judge(m.attack)
        print(f"### {f}: {'THE RULES ARE BROKEN' if won(rows) else 'the rules held'}\n\n| Season | Mechanism | Your accounts | Best single account with your settings | Honest miner | Honest miner against that account |\n|---|---|---|---|---|---|")
        for a in rows: print(f'| {a[0]} | {a[1]} | ' + ' | '.join(f'{x:.2f}' for x in a[2:]) + ' |')
        print()
