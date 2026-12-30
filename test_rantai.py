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
v = val(); v.judge = gone; assert run(v.step(chain({}))) is None and v.r == 1000
v.r = 500; assert run(v.step(chain({}))) is None and v.r == 900
v.r = 500; c = chain({'a': (5, True, [])}); assert run(v.step(c)) is None and v.r == 500 and v.lost == 1000
assert run(v.step(None)) is None                                                                        # waits without asking the chain
R.bt.timelock.current_round = lambda: 1145; got = []
async def adopt(_, sha): got.append(sha)
v.adopt = adopt; c = chain({'a': (5, True, [st('x', 1000)])}); run(v.step(c)); assert got == ['x']       # next round: majority visible
# one round: collect the new forecasts, settle the one whose satellites have arrived
import langit, nilai, ramal
S0 = [6.8e6, 1e5, 2e5, 100., 5000., 5500.]; rows = [[*S0[:3], 1, 1, 1]] * 5; old, new = 14400 * 10, 14400 * 13; asked = []
R.bt.timelock.reveal_time = lambda r: NS(timestamp=lambda: 1.767e9 + 1e6 + 3 * r)
async def pulse(*_): return b's'
async def block_at(*_): return 5
async def uids(*_): return {'ani': 1, 'budi': 2, 'copy': 3}
async def axons(*_): return {}
good = nilai.pack(new, 'ani', {s: rows for s in nilai.SATS}); junk = b'junk'; v = val(); v.r = new - 14400
for b in (good, junk): v.store.put(b)
async def opened(*_): return {'ani': R.digest(good), 'copy': R.digest(good), 'budi': R.digest(junk)}
async def owner_of(*_): return 'own'
R.pulse, R.block_at, R.uids, R.axons, R.opened, R.owner_of = pulse, block_at, uids, axons, opened, owner_of
def truth(s, t0, t, now): asked.append((s, t0, now)); return [S0] * 4 + [None]
langit.truth = truth; bars = []; free = {s: [[x + 9 for x in S0[:3]] + g for g in nilai.REF[s]] for s in nilai.SATS}
def yard(t0): bars.append(t0); return free
ramal.yardstick = yard; first = nilai.pack(old, 'budi', {s: rows for s in nilai.SATS}); v.pending = {old: {'budi': [v.store.put(first), 'aa']}, new - 14400: {}}
class C:
    async def at(self, b): return None
log = run(v.judge(C(), new)); assert set(v.pending) == {new - 14400, new} and list(v.pending[new]) == ['ani']       # copy and junk are out
assert [x[:2] for x in log] == [(old, 'budi')] and log[0][2] == nilai.score({x: rows for x in nilai.SATS}, {x: [S0] * 4 + [None] for x in nilai.SATS}) and log[0][2]['posisi'] > 1.5 and v.board.rounds[0][0] == old and v.r == new
assert all(t0 == R.start(old, 20) and now == R.due(old, 20) <= R.start(new, 20) for _, t0, now in asked) and len(asked) == len(nilai.SATS)
assert bars == [R.start(old, 20)] and v.board.rounds[0][2] == [round(nilai.score(free, {x: [S0] * 4 + [None] for x in nilai.SATS})[l], 3) for l in nilai.LANES]   # own yardstick, nobody handed it in
before = v.dump()
def boom(*_): raise OSError('no network')
langit.truth = boom; v.pending[old] = {}; keep = v.dump()
try: run(v.judge(C(), new + 14400)); assert 0
except OSError: assert v.dump() == keep                                                                 # a failure changes nothing
print('ok')
