"""The miner hands in twice: an early entry, in case something breaks in the last minutes, and a fresher one over it. No chain. Run: python test_simpul.py"""
import asyncio, tempfile
from types import SimpleNamespace as NS
import bittensor as bt, rantai as R, ramal, jujur, nilai, simpul
from gudang import Store
class Stop(Exception): pass
def play(begin, broken=(), refused=(), once=False):
    """-> (drand rounds at which a forecast was made, forecasts kept to learn from). broken: entries whose forecast fails; refused: whose commitment fails without a clear answer"""
    now = [begin]; made = []; sent = []; box = tempfile.mkdtemp(); R.start = lambda r, g: 0; R.sky = lambda u: 0
    async def sleep(s): now[0] += 1
    def forecast(*_):
        made.append(now[0]); now[0] += 20
        if len(made) in broken: raise OSError('source away')
        return {'S1C': [[len(made), 1, 1, 1, 1, 1]] * 5}
    async def commit(c, w, n, t, r):
        sent.append(t)
        if len(made) in refused: raise TimeoutError('no answer')
        return NS(success=True)
    async def thread(f, *a): return f(*a)
    def learn(*_): raise Stop
    simpul.asyncio = NS(sleep=sleep, to_thread=thread, wait_for=lambda x, s: x); bt.timelock.current_round = lambda: now[0]; ramal.forecast, R.commit, jujur.learn = forecast, commit, learn; simpul.say = lambda *a: 0
    class Done(BaseException): pass
    put = Store.put; out = []
    def keep(self, b): out.append(json.loads(b)['sat']['S1C'][0][0]); return put(self, b)
    def end(*_):
        if once: return 0
        raise Done
    jujur.learn = end; Store.put = keep
    bt.timelock.reveal_time = lambda q: NS(timestamp=lambda: 0)
    try: asyncio.run(simpul.miner(None, NS(every=1000, lead=100, early=300, grace=5, model='x', folder=box, netuid=1, once=once), NS(hotkey=NS(ss58_address='ani'))))
    except Done: pass
    finally: Store.put = put
    return made, out
import json
assert play(1500) == ([1700, 1900], [2])                                   # the fresher one counts
assert play(1500, broken=(2,)) == ([1700, 1900], [1])                      # the last one fails: the early one stands
assert play(1500, broken=(1,)) == ([1700, 1900], [2])
assert play(1500, refused=(2,)) == ([1700, 1900], [1, 2])                  # no answer: either of them may be on chain, keep both
assert play(1850) == ([1900], [1])                                         # started too late for an early one
assert play(1200, once=True) == ([1200], [1])                              # one entry right away, then it stops
try: play(1200, broken=(1,), once=True); raise SystemExit('a failed entry must be seen')
except OSError: pass
print('ok')
