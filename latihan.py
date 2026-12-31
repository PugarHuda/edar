"""Practice before you spend a cent: does your model beat the free one? No wallet, no chain.
python latihan.py MODULE [ROUNDS]    MODULE has tebak(t, x, sat, T), like model_awal.py; ROUNDS: 6 to 28, default 10, 12 h apart
Replays the last days exactly as a miner would have seen them and applies the rules of the subnet (nilai.py), as if you were alone with
the free model. More rounds are slower and surer; on the subnet your lead is measured over up to 28."""
import sys, time
from concurrent.futures import ProcessPoolExecutor
import langit as L
import nilai
import ramal
from nilai import LANES, SATS, Board

def one(a):
    s, t0, name = a; now = t0 - 600
    try:
        T = L.truth(s, t0, ramal.TARGETS, t0 + max(ramal.TARGETS) + 8 * 3600); L.SATS, keep = [s], L.SATS
        try: return s, T, *(ramal.forecast(now, t0, n).get(s) for n in (name, 'model_awal'))
        finally: L.SATS = keep
    except Exception as e: return s, repr(e)[:150], None, None

def play(rounds):
    """rounds: [(truth, yours, free)] -> Board, scored like the subnet does it"""
    B = Board()
    for r, (T, mine, free) in enumerate(rounds):
        if nilai.score(None, T): B.add(r, {'you': nilai.score(mine, T), 'free': nilai.score(free, T)}, {'you': 'a', 'free': 'b'}, 'free')
    return B

def main(name, n):
    last = (L.from_unix(time.time()) - max(ramal.TARGETS) - 9 * 3600) // 43200 * 43200; S = [last - 43200 * i for i in range(n)][::-1]
    R = []; print(f'{n} rounds, {5 * n} forecasts each by your model and the free one; expect several minutes', flush=True)
    with ProcessPoolExecutor(4) as ex:
        for x in ex.map(one, [(s, t, name) for t in S for s in SATS]): R.append(x); print(f'\r{len(R)}/{5 * n}', end='', flush=True)
    print()
    rounds = []
    for i in range(n):
        q = R[5 * i:5 * i + 5]; bad = [(s, T) for s, T, *_ in q if isinstance(T, str)]
        if bad: print(L.stamp(S[i], '%Y-%m-%d %H:%M'), 'left out:', *bad); continue
        rounds.append(({s: T for s, T, *_ in q}, *({s: x[k] for s, *x in q if x[k]} for k in (1, 2))))
    B = play(rounds); print('round   position (you, free)   honesty (you, free)')
    for r, s, b in B.rounds: print(f"{r:5}   {s['you'][0]:8.2f} {b[0]:6.2f}   {s['you'][1]:10.2f} {b[1]:6.2f}")
    for k, l in enumerate(LANES): print(f"{l}: proven lead {B.lead('you', None, k):.2f}, would earn {100 * B.pay(l).get('you', 0):.0f}% of this mechanism") if B.rounds else None
    if len(B.rounds) < 20: print('Few rounds: 0% can also mean "not proven yet". On old data our better model needed 11 to 15.')

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], min(28, max(6, int(sys.argv[2]) if len(sys.argv) > 2 else 10)))
