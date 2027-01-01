"""State rules with a fake chain (needs bittensor, no network). Run: python test_rantai.py"""
import asyncio, tempfile
from types import SimpleNamespace as NS
import rantai as R
run = asyncio.run
def val(hk='me'): return R.Validator(1, tempfile.mkdtemp(), hk, 100, say=lambda *a: 0)
def chain(votes):
    """hotkey -> (stake, permit, [committed texts])"""
    async def meta(netuid): return NS(neurons=[NS(hotkey=h, total_stake=R.bt.Balance.from_rao(s), validator_permit=p) for h, (s, p, _) in votes.items()])
    async def com(netuid, mechid, channel, hotkey_ss58): t = votes[hotkey_ss58][2]; return NS(revealed=[{'data': x} for x in t]) if t is not None else None
    return NS(subnets=NS(metagraph=meta), identity=NS(channel_commitment=com))
def st(sha, r=100): return f'edar1-state {r} {sha}'
v = val(); ask = lambda votes, r=100: run(v.consensus(chain(votes), r))
assert ask({'me': (9, True, None)}) == (None, False)                                                   # nobody else yet
assert ask({'a': (6, True, [st('x')]), 'b': (4, True, [st('y')])}) == ('x', True)
assert ask({'a': (5, True, [st('x')]), 'b': (5, True, [st('y')])}) == (None, True)                      # a tie decides nothing
assert ask({'a': (6, True, None), 'b': (4, True, [st('y')])}) == (None, True)                           # silent stake counts against
assert ask({'a': (99, False, [st('x')]), 'b': (4, True, [st('y')])}) == ('y', True)                     # no permit, no vote
assert ask({'a': (6, True, [st('x'), st('z')]), 'b': (4, True, ['junk', st('y')])})[0] == 'x'           # the first vote stands
assert ask({'a': (6, True, [st('x', 0)])})[0] is None                                                   # vote for another round
v.r = 100; mine = R.digest(v.dump())
assert ask({'me': (6, True, None), 'a': (5, True, [st('x')])})[0] == mine and ask({'me': (4, True, None), 'a': (5, True, [st('x')])})[0] == 'x'
# restart: the same state comes back; damaged state is not used
f = v.store.put(b'forecast'); v.pending = {100: {'ani': [f, 'aa']}}; v.board.add(90, {'ani': {'posisi': .123456, 'yakin': -1.}}, {'ani': 'bb'}); v.save(); w = R.Validator(1, v.store.dir, 'me', 100, say=lambda *a: 0)
assert w.dump() == v.dump() and w.board == v.board and w.pending == v.pending
(v.store.dir/v.head.read_text()).write_bytes(b'{}'); assert R.Validator(1, v.store.dir, 'me', 100, say=lambda *a: 0).r is None
# rounds that can no longer be read: skip only when there is nobody to ask
async def gone(*_): raise LookupError('old')
R.bt.timelock.current_round = lambda: 1045
v = val(); v.judge = v.gather = gone; assert run(v.step(chain({}))) is None and v.r == 1000
v.r = 500; assert run(v.step(chain({}))) is None and v.r == 900
v.r = 500; c = chain({'a': (5, True, [])}); assert run(v.step(c)) is None and v.r == 500 and v.lost == 1000
assert run(v.step(None)) is None                                                                        # waits without asking the chain
R.bt.timelock.current_round = lambda: 1145; got = []
async def adopt(_, sha, r): got.append((sha, r))
v.adopt = adopt; c = chain({'a': (5, True, [st('x', 1000)])}); run(v.step(c)); assert got == [('x', 1000)]       # next round: majority visible
# a new validator while all others are two rounds behind (a source is away): the newest state they agree on, not an endless wait
v = val(); got.clear(); v.adopt = adopt
async def later(c, r): got.append(('judge', r)); raise OSError('source away')
v.judge = later; c = chain({'a': (5, True, [st('x', 700), st('y', 800)])})
try: run(v.step(c)); assert 0
except OSError: assert got == [('y', 800), ('judge', 900)], got
real = R.Validator.ballots
async def silent(*_): return {}
R.Validator.ballots = silent                                                                           # nobody votes that a source is away, see below
# one round: collect the new forecasts, settle the one whose satellites have arrived
import langit, nilai, ramal, segel
S0 = [6.8e6, 1e5, 2e5, 100., 5000., 5500.]; rows = [[*S0[:3], 1, 1, 1]] * 5; old, new = 14400 * 10, 14400 * 13; asked = []
R.bt.timelock.reveal_time = lambda r: NS(timestamp=lambda: 1.767e9 + 1e6 + 3 * r)
async def pulse(*_): return b's'
async def block_at(*_): return 5
async def uids(*_): return {'ani': 1, 'budi': 2, 'copy': 3}
whole = {s: rows for s in nilai.SATS}; text = lambda r, h: f'edar2 {r} {segel.seal(r, h, whole)}'; v = val(); v.r = new - 14400
# what the chain shows -> the entries that count: on time, for this round, by this author; the newest that can be read. The chain opens entries in order
T = {1: R.when(new) + 3000, 2: R.when(new + 20), 3: R.when(new + 20) + 1}
fresher = {s: [[x + 1 for x in S0[:3]] + [2, 2, 2]] * 5 for s in nilai.SATS}; ink = lambda f: segel.unseal(segel.seal(new, 'ani', f), new, 'ani')
def shown(**E):
    async def read(what, netuid, mechid, channel, hotkey_ss58): e = E[hotkey_ss58]; return NS(revealed=[dict(data=d, block=b) for d, b in e]) if e is not None else None
    async def query(item, block): return T[block]
    return run(R.opened(NS(query=query), NS(read=read), 1, new, 20, list(E)))
good = ink(whole)
assert shown(ani=[(text(new, 'ani'), 1)], budi=None, copy=[(text(new, 'ani'), 1)], eve=[('junk', 1), (f'edar2 {new} junk', 1), (f'edar1 {new} ' + 'a' * 64, 1)], tua=[(text(old, 'tua'), 1)], telat=[(text(new, 'telat'), 3)]) == {'ani': good}
assert shown(ani=[(text(new, 'ani'), 1), (f'edar2 {new} ' + segel.seal(new, 'ani', fresher), 2), (text(new, 'ani'), 3)]) == {'ani': ink(fresher)} != {'ani': good}      # a second entry replaces the first, a late one does not count
assert shown(ani=[(text(new, 'ani'), 1), (f'edar2 {new} broken', 2)]) == {'ani': good}
async def opened(*_): return {'ani': good}
async def owner_of(*_): return 'own'
R.pulse, R.block_at, R.uids, R.opened, R.owner_of = pulse, block_at, uids, opened, owner_of
def truth(s, t0, t, now): asked.append((s, t0, now)); return [S0] * 4 + [None]
langit.truth = truth; bars = []; free = {s: [[x + 9 for x in S0[:3]] + g for g in nilai.REF[s]] for s in nilai.SATS}
def yard(t0, sats=nilai.SATS): bars.append(t0); return {s: free[s] for s in sats}
ramal.yardstick = yard; first = nilai.pack(old, 'budi', {s: rows for s in nilai.SATS}); v.pending = {old: {'budi': [v.store.put(first), 'aa']}, new - 14400: {}}
class C:
    async def at(self, b): return self
    async def query(self, *_): return []
    async def query_map(self, item, _): return list(REG.items()) if item == R.S.BlockAtRegistration else []
REG = {1: 900, 2: 7, 3: 7}
log = run(v.judge(C(), new)); assert set(v.pending) == {new - 14400, new} and list(v.pending[new]) == ['ani'] and v.store.get(v.pending[new]['ani'][0]) == good
assert [x[:2] for x in log] == [(old, 'budi')] and log[0][2] == nilai.score({x: rows for x in nilai.SATS}, {x: [S0] * 4 + [None] for x in nilai.SATS}) and log[0][2]['posisi'] > 1.5 and v.board.rounds[0][0] == old and v.r == new
assert all(t0 == R.start(old, 20) and now == R.due(old, 20) <= R.start(new, 20) for _, t0, now in asked) and len(asked) == len(nilai.SATS)
assert bars == [R.start(old, 20)] and v.board.rounds[0][2] == [round(nilai.score(free, {x: [S0] * 4 + [None] for x in nilai.SATS})[l], 3) for l in nilai.LANES]   # own yardstick, nobody handed it in
# several miners start in the same round: who registered first goes first. A lottery per account would give more chances to more accounts
async def three(*_): return {h: nilai.pack(new, h, whole) for h in ('ani', 'budi', 'copy')}
for word in (b's', b't', b'u', b'v'):
    async def pulse(*_, word=word): return word
    v2 = R.Validator(1, v.store.dir, 'me', 14400, say=lambda *a: 0); v2.pending = {}; v2.r = new - 14400; (v.store.dir/f'round-{new}.json').unlink(missing_ok=True); R.pulse, R.opened = pulse, three; run(v2.judge(C(), new))
    t = {h: x[1] for h, x in v2.pending[new].items()}; assert max(t['budi'], t['copy']) < t['ani'], t
R.opened = opened
before = v.dump()
def boom(*_): raise OSError('no network')
langit.truth = boom; v.pending[old] = {}; keep = v.dump()
try: run(v.judge(C(), new + 14400)); assert 0
except OSError: assert v.dump() == keep                                                                 # a failure changes nothing
# the source of the truth is down for long (GFZ, 1 January 2027): new rounds are still read from the chain on time, and a chain node that has
# forgotten the old blocks when the source is back does not matter
v = val(); v.every = 14400; v.r = new - 14400; v.store.put(good); v.pending = {old: {'budi': [v.store.put(first), 'aa']}}; head = [new]; read = []
async def nobody(*_): return None, False
async def opened(_, view, netuid, r, *a):
    if r != head[0]: raise LookupError('block discarded')
    read.append(r); return {'ani': good} if r == new else {}
v.consensus, R.opened = nobody, opened; R.bt.timelock.current_round = lambda: head[0] + 45
def step():
    try: return run(v.step(C()))
    except OSError: return 'down'
assert step() == 'down' and step() == 'down' and read == [new] and v.r == new - 14400
head[0] += 14400; assert step() == 'down' and read == [new, head[0]]                                   # the next round is not missed
langit.truth = truth
assert step()[0] == new and step()[0] == head[0] and read == [new, head[0]] and v.board.rounds[0][0] == old and list(v.pending[new]) == ['ani']
# a source that stays away: after PATIENCE the validators vote on chain, and when more than half of the stake says so, the round is judged without it
def half(s, t0, t, now):
    if s[:2] != 'S1': raise OSError('gfz is away')
    return [S0] * 5
langit.truth = half; said = []; R.publish = None; votes = {}
def fresh():
    v = val(); v.every = 14400; v.consensus = nobody; v.r = new - 14400; v.store.put(good); v.store.put(first); v.pending = {old: {'budi': [R.digest(first), 'aa']}}; v.ballots = lambda c, q: nobody_yet(); return v
async def nobody_yet(): return dict(votes)
async def vote(text): said.append(text)
head[0] = new; read.clear(); v = fresh(); v.vote = vote; clock = R.sky; over = R.due(old, 20); import time; at = [0]
R.sky = lambda u: at[0] if abs(u - time.time()) < 60 else clock(u)                                      # only `now` is moved
at[0] = over + R.PATIENCE - 60
assert step() == 'down' and said == []                                                                  # not yet: outages of hours are normal
at[0] = over + R.PATIENCE + 60
assert step() == 'down' and step() == 'down' and said == [f'edar1-away {old} gfz'] and v.r == new - 14400   # one vote, and nothing is decided by it alone
votes['gfz'] = .5; assert step() == 'down'                                                             # half is not more than half
votes['gfz'] = .6; assert step()[0] == new and v.away == {old: ['gfz']} and v.board.rounds[0][0] == old
want = {s: [S0] * 5 if s[:2] == 'S1' else [None] * 5 for s in nilai.SATS}; assert v.board.rounds[0][1]['budi'] == [nilai.score({x: rows for x in nilai.SATS}, want, free)[l] for l in nilai.LANES]
assert R.Validator(1, v.store.dir, 'me', 100, say=lambda *a: 0).away == v.away                            # part of the state, so that others can redo the sum
langit.truth = truth; v = fresh(); v.vote = vote; assert step()[0] == new and v.away == {old: ['gfz']}     # who can reach the source follows the vote too
R.sky = clock
def ballot(texts): return run(real(val(), chain(texts), 7))
assert ballot({'a': (6, True, ['edar1-away 7 gfz']), 'b': (4, True, ['edar1-away 8 gfz', 'junk']), 'c': (99, False, ['edar1-away 7 esa'])}) == {'gfz': .6}   # other round, no permit
assert ballot({'a': (6, True, None)}) == {} and ballot({'a': (5, True, ['edar1-away 7 gfz esa gfz nonsense'])}) == {'gfz': 1., 'esa': 1.}
# a new validator asks the other validators first: hanging servers of miners must not delay it
v, w = val(), val('new'); v.r = 7; f = '{"file":1}'; v.pending = {7: {'ani': [v.store.put(f.encode()), 'aa']}}; v.save(); asked = []
def download(ip, p, x, cap, sec, me): asked.append(p); return v.store.get(x) if p == 101 else None
async def ax(*_): return {f'slow{i}': ('1.1.1.1', i + 1) for i in range(100)} | {'a': ('1.1.1.1', 101)}
R.download, R.axons = download, ax; run(w.adopt(chain({'slow1': (0, False, None), 'a': (5, True, [])}), R.digest(v.dump()), 7)); assert w.dump() == v.dump() and asked == [101, 101], asked
# nobody can be reached: the public mirror, but only the state that the majority signed
import json, pathlib
M = pathlib.Path(tempfile.mkdtemp()); (M/'state').mkdir(); (M/'ronde').mkdir(); (M/'state/7.json').write_bytes(v.dump()); (M/'ronde/7.json').write_text(json.dumps({'ani': f})); R.download = lambda *_: None
def new_one(mirror): return R.Validator(1, tempfile.mkdtemp(), 'new', 100, say=lambda *a: 0, mirror=mirror)
w = new_one(M.as_uri() + '/'); run(w.adopt(chain({'a': (5, True, [])}), R.digest(v.dump()), 7)); assert w.dump() == v.dump() and w.store.get(R.digest(f.encode()))
def refuses(w, sha=R.digest(v.dump())):
    try: run(w.adopt(chain({'a': (5, True, [])}), sha, 7)); return False
    except LookupError: return w.r is None
assert refuses(new_one('')) and refuses(new_one(M.as_uri() + '/'), 'b' * 64)
(M/'ronde/7.json').write_text('{}'); assert refuses(new_one(M.as_uri() + '/'))                           # a forecast is missing
print('ok')
