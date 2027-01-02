"""Let dice invent attacks on the pay rules and play them in the arena: python cari_serangan.py [N] [noskill] [gaps] [leave] [days]
200 take about 50 s. `noskill`: only the free model, with noise and false sigmas. Accounts start and stop at different times, are replaced when
they are behind, slowly improve, or state a wrong sigma. `gaps`: they also stay away for a tenth to half of the rounds. `leave`: most accounts leave out one to four satellites.
`days`: no dice. One half-way model in 2 to 16 accounts that start 1 to 5 rounds apart, all 100 plans. Printed: what they earned more than the best single honest account with the same settings."""
import random, sys
from nilai import SATS
from concurrent.futures import ProcessPoolExecutor

def make(seed, skill=True, gaps=False, leave=False):
    g = random.Random(seed); n = g.choice([1, 2, 3, 5, 10, 20] if skill else [5, 10, 20, 40]); top = g.choice([0, 0, .3, .6, 1, 1]) if skill else 0
    base = [dict(w=round(top * g.random()**g.choice([0, 1, 1]), 2), noise=g.choice([0, .05, .2]), size=g.choice([1, 1, .6, 1.6, (1, .6, 1), (1, 1.5, 1)])) for _ in range(n)]
    begin = [g.choice([0, 0, 3, 6, 12, 18]) for _ in range(n)]; life = [g.choice([99, 99, 8, 14, 20]) for _ in range(n)]; ramp = g.random() < .3; retire = g.random() < .4; need = g.choice([3, 5, 8])
    miss = random.Random(seed + 10**6); miss = [set(k for k in range(60) if miss.random() < p) if gaps else () for p in (miss.choice([.1, .2, .35, .5]) for _ in range(n))]
    away = random.Random(seed + 2 * 10**6); away = [tuple(away.sample(SATS, away.choice([0, 1, 2, 3, 4]))) if leave else () for _ in range(n)]
    def attack(k, past):
        out = {}
        for i in range(n):
            if not begin[i] <= k < begin[i] + life[i] or k in miss[i]: continue
            gen = 0
            for j in range(len(past) if retire else 0):
                s = [r[f'{i}-{gen}']['posisi'] for r in past[:j + 1] if f'{i}-{gen}' in r]; gen += len(s) >= need and sum(s) < 0
            out[f'{i}-{gen}'] = {**base[i], **({'w': min(top, base[i]['w'] * (k + 1) / 20)} if ramp else {}), 'leave': away[i]}
        return out
    return attack

def days(n, apart, w): return lambda k, past: {i: {'w': w} for i in range(n) if k >= i * apart}
PLANS = [(n, a, w) for n in (2, 4, 8, 12, 16) for a in (1, 2, 3, 4, 5) for w in (.3, .45, .6, .8)]

def one(a):
    import arena; r = arena.judge(days(*PLANS[a[0]]) if len(a) == 1 else make(*a)); return max(float(x[2] - x[3]) for x in r), max(float(x[2]) for x in r), arena.won(r), a[0]

if __name__ == '__main__':
    n = next((int(a) for a in sys.argv[1:] if a.isdigit()), 200); skill = 'noskill' not in sys.argv; gaps = 'gaps' in sys.argv; leave = 'leave' in sys.argv; plan = 'days' in sys.argv; n = len(PLANS) if plan else n
    with ProcessPoolExecutor(3) as ex: out = sorted(ex.map(one, [(s,) if plan else (s, skill, gaps, leave) for s in range(n)], chunksize=4), reverse=True)
    print(n, 'plans with one model in several accounts on different days |' if plan else 'random attacks', '' if plan else 'with part of our better model' if skill else 'without any skill', 'that also skip rounds |' if gaps else 'that leave out satellites |' if leave else '' if plan else '|', sum(x[2] for x in out), 'beat the arena | most earned', f'{max(x[1] for x in out):.3f}')
    for g, e, _, s in out[:5]: print(f'  attack {s}: {g:+.3f} against the best single account, {e:.3f} of the pot')
