"""Practice before you spend a cent: does your model beat the free one? No wallet, no chain.
python latihan.py MODULE [ROUNDS]    MODULE has tebak(t, x, sat, T), like model_awal.py; ROUNDS: 6 to 28, default 10, 12 h apart
Replays the last days exactly as a miner would have seen them and applies the rules of the subnet (nilai.py), as if you were alone with
the free model. More rounds are slower and surer; on the subnet your lead is measured over up to 28."""
import json, os, socket, sys, time, urllib.parse
from concurrent.futures import ProcessPoolExecutor
import langit as L
import nilai
import ramal
from nilai import LANES, SATS, Board

HOSTS = [L.S3, L.GFZ, 'https://kp.gfz.de/']
def silent(urls=HOSTS, connect=socket.create_connection) -> list:
    """Servers that cannot be reached now. Practice asks once, here: waiting for a dead one at every forecast takes a quarter of an hour. A node keeps asking."""
    def dead(h):
        for _ in range(2):
            try:
                with connect((h, 443), timeout=10): return False
            except OSError: pass
        return True
    return [h for h in map(lambda u: urllib.parse.urlsplit(u).hostname, urls) if dead(h)]

def skip(hosts):
    """From now on these servers fail at once (runs in every worker)."""
    get = L.get
    def quick(url):
        if urllib.parse.urlsplit(url).hostname in hosts: raise OSError('server cannot be reached')
        return get(url)
    L.get = quick

def one(a):
    s, t0, name = a; now = t0 - 600
    try:
        T = L.truth(s, t0, ramal.TARGETS, t0 + max(ramal.TARGETS) + 8 * 3600); L.SATS, keep = [s], L.SATS
        try: return s, T, ramal.forecast(now, t0, name).get(s), ramal.yardstick(t0, [s]).get(s)
        finally: L.SATS = keep
    except Exception as e: return s, repr(e)[:150], None, None

def entry(q):
    """[(sat, truth or an error text, yours, free)] -> (truth, yours, free). A satellite whose source is away is not judged, like on the subnet"""
    return {s: [None] * len(ramal.TARGETS) if isinstance(T, str) else T for s, T, *_ in q}, *({s: x[k] for s, *x in q if x[k] and not isinstance(x[0], str)} for k in (1, 2))

def play(rounds):
    """rounds: [(truth, yours, free)] -> Board, scored like the subnet does it"""
    B = Board()
    for r, (T, mine, free) in enumerate(rounds):
        if nilai.score(None, T, free): B.add(r, {'you': nilai.score(mine, T, free), 'free': nilai.score(free, T, free)}, {'you': 'a', 'free': 'b'}, 'free')
    return B

def main(name, n):
    last = (L.from_unix(time.time()) - max(ramal.TARGETS) - 9 * 3600) // 43200 * 43200; S = [last - 43200 * i for i in range(n)][::-1]
    R = []; print(f'{n} rounds, {5 * n} forecasts each by your model and the free one; expect several minutes', flush=True)
    away = silent(); print('cannot be reached now, its satellites are left out:', *away, flush=True) if away else None
    with ProcessPoolExecutor(4, initializer=skip, initargs=(away,)) as ex:
        for x in ex.map(one, [(s, t, name) for t in S for s in SATS]): R.append(x); print(f'\r{len(R)}/{5 * n}', end='', flush=True)
    print()
    rounds = []
    for i in range(n):
        q = R[5 * i:5 * i + 5]; bad = [(s, T) for s, T, *_ in q if isinstance(T, str)]
        if bad: print(L.stamp(S[i], '%Y-%m-%d %H:%M'), 'left out:', *bad)
        if len(bad) < 5: rounds.append(entry(q))
    B = play(rounds); print('round   position (you, free)   honesty (you, free)')
    for r, s, b in B.rounds: print(f"{r:5}   {s['you'][0]:8.2f} {b[0]:6.2f}   {s['you'][1]:10.2f} {b[1]:6.2f}")
    for k, l in enumerate(LANES): print(f"{l}: proven lead {B.lead('you', None, k):.2f}, would earn {100 * B.pay(l).get('you', 0):.0f}% of this mechanism") if B.rounds else None
    if os.getenv('EDAR_BOARD') and B.rounds:      # one line for model.html, written by models.yml
        y = [[s['you'][k] for _, s, _ in B.rounds] for k in (0, 1)]; f = [[b[k] for *_, b in B.rounds] for k in (0, 1)]; m = lambda a: round(sum(a) / len(a), 3)
        json.dump(dict(name=name.removeprefix('models.'), day=L.stamp(last, '%Y-%m-%d'), rounds=len(B.rounds), position=m(y[0]), honesty=m(y[1]), free=[m(f[0]), m(f[1])], better=sum(a > b for a, b in zip(y[0], f[0]))), open(os.environ['EDAR_BOARD'], 'w'))
    if len(B.rounds) < 20: print('Few rounds: 0% can also mean "not proven yet". On old data our better model needed 16 or 17.')

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1], min(28, max(6, int(sys.argv[2]) if len(sys.argv) > 2 else 10)))
