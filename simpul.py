"""Edar node. python simpul.py {validator,miner} --help"""
import argparse, asyncio, random, time
T0 = time.time()
def say(*a): print(f'[{time.time() - T0:5.0f}s]', *a, flush=True)

async def start(c, a, w):
    import bittensor as bt, rantai as R
    from gudang import Store, serve
    if a.cmd == 'miner': return
    serve(Store(a.folder), a.port)
    if (await R.axons(c, a.netuid)).get(w.hotkey.ss58_address) == (a.ip, a.port): return say('address already published')  # the chain allows a new one every 50 blocks
    r = await c.execute(bt.ServeAxon(netuid=a.netuid, ip=a.ip, port=a.port), w)
    if not r.success: raise SystemExit(f'cannot publish the address: {r}')

async def validator(c, a, w):
    import bittensor as bt, rantai as R
    v = R.Validator(a.netuid, a.folder, w.hotkey.ss58_address, a.every, a.grace, a.ip if a.local else '', say, a.mirror)
    async def tx(what, make, tries=12):
        for i in range(tries):
            try: x = await make(); err = None if x.success else str(x)
            except Exception as e: err = repr(e)
            if not err: return say(what, 'ok')
            await asyncio.sleep(2 + 4 * random.random())  # not in step with the other validators
        say(what, 'failed:', err[:300])
    async def vote(text):
        x = await R.publish(c, w, a.netuid, R.AWAY, text, bt.timelock.current_round() + 3)
        if not x.success: raise RuntimeError(f'vote failed: {x}'[:300])
    v.vote = vote; paid = time.time()
    while True:
        try: res = await v.step(c)
        except Exception as e: say('round failed, trying again:', repr(e)[:300]); res = None; await asyncio.sleep(10)
        if not res: await asyncio.sleep(3); continue
        r, log, sha = res; say(f'round {r} state {sha[:12]}')
        for q, hk, sc in log: say(f'  round {q} {hk[:8]}', *(f'{l} {x:+.3f}' for l, x in sc.items()))
        for lane in R.MECH: say(f'  pay {lane}:', {h[:8]: round(x, 3) for h, x in v.board.pay(lane).items()} or 'all burned')
        # catching up: old results need no weights. But when a source is away we stay some rounds behind for days: then once per round
        if r + 2 * a.every < bt.timelock.current_round() and time.time() - paid < 3 * a.every: continue
        paid = time.time()
        await tx('state hash', lambda: R.publish(c, w, a.netuid, R.STATE, f'edar1-state {r} {sha}', max(r + a.every, bt.timelock.current_round() + 3)))
        for lane, m in R.MECH.items():
            ws = await v.weights(c, lane); await tx(f'weights {lane}', lambda: c.execute(bt.SetWeights(netuid=a.netuid, weights=ws, mechid=m), w))

async def miner(c, a, w):
    import bittensor as bt, jujur, langit, ramal, rantai as R, segel
    from gudang import Store
    store = Store(a.folder); hk = w.hotkey.ss58_address
    async def enter(r):
        sat = await asyncio.to_thread(ramal.forecast, R.sky(time.time()), R.start(r, a.grace), a.model, store.dir); t = segel.seal(r, hk, sat); b = segel.unseal(t, r, hk)
        if b is None: raise ValueError('the model made an invalid forecast')
        made.append(b); x = await R.commit(c, w, a.netuid, t, r)
        if not x.success: raise RuntimeError(str(x)[:300])
        say(f'round {r}: sealed {R.digest(b)[:12]} on chain for {", ".join(sat)}; the chain opens it when the round starts')
    learn = lambda wait: asyncio.wait_for(asyncio.to_thread(jujur.learn, store, hk, a.model, lambda q: R.start(q, a.grace), R.sky(time.time()), R.LAG, langit.truth), wait)
    if a.once:                                                         # one entry, now, and done: for a laptop that is not always on
        r = R.next_round(a.every, a.lead); made = []; await enter(r); store.put(made[0])
        try: say('learned from', await learn(300), 'forecasts of my own')
        except Exception as e: say('could not learn from old forecasts, next time again:', repr(e)[:200])
        t = lambda q: time.strftime('%d %b %H:%M UTC', time.gmtime(bt.timelock.reveal_time(q).timestamp()))
        return say(f'done. Round {r} starts {t(r)}; an entry for the one after it counts from then until {t(r + a.every)}, and the later the better')
    while True:
        r = R.next_round(a.every, a.lead); made = []; fine = False
        # as late as possible, for fresher orbits; but first an early one, in case something breaks at the last moment. The chain keeps the newest
        for lead in (a.early, a.lead) if a.early > a.lead and bt.timelock.current_round() < r - 2 * a.lead else (a.lead,):
            while bt.timelock.current_round() < r - lead: await asyncio.sleep(1)
            try: await enter(r); fine = True
            except Exception as e: fine = False; say(f'round {r}: entry failed:', repr(e)[:300])
        if not made: await asyncio.sleep(5); continue
        try:
            while bt.timelock.current_round() <= r + a.grace: await asyncio.sleep(1)
            await asyncio.sleep(3 * a.grace / 2)
            for b in made[-1:] if fine else made: store.put(b)         # to learn from; no clear answer from the chain: any of them may be the one that counts
            while bt.timelock.current_round() < R.next_round(a.every, a.early) - a.early - 600: await asyncio.sleep(1)    # half an hour before the next entry: the later, the more is known
            try: say('learned from', await learn(1500), 'forecasts of my own')
            except Exception as e: say('could not learn from old forecasts, next round again:', repr(e)[:200])
        except Exception as e: say(f'round {r} failed:', repr(e)[:300]); await asyncio.sleep(5)

async def main(a):
    import bittensor as bt
    if a.uri:  # throwaway dev keys, local chain only
        from types import SimpleNamespace as NS
        from bittensor.keyfiles import Keypair
        if a.network != 'local': raise SystemExit('--uri is for the local chain')
        k = Keypair.create_from_uri(a.uri); w = NS(coldkey=k, coldkeypub=k, hotkey=Keypair.create_from_uri(a.uri + '//hot'), name='dev')
    else: w = bt.Wallet(a.wallet, a.hotkey)
    async with bt.Subtensor(a.network) as c:
        await start(c, a, w)
        await {'validator': validator, 'miner': miner}[a.cmd](c, a, w)

if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__); sub = P.add_subparsers(dest='cmd', required=True)
    for n in ('validator', 'miner'):
        p = sub.add_parser(n)
        if n == 'miner':
            p.add_argument('--model', default='model_awal', help='python module with tebak(t, x, sat, T), see model_awal.py')
            p.add_argument('--lead', type=int, default=100, help='start this many drand rounds before the deadline')
            p.add_argument('--early', type=int, default=300, help='hand in a first entry this many drand rounds before the deadline; the last one replaces it. 0: no early entry')
            p.add_argument('--once', action='store_true', help='hand in one forecast for the next round now and stop; run it again for the round after')
        p.add_argument('--netuid', type=int, required=True); p.add_argument('--network', default='test'); p.add_argument('--uri')
        p.add_argument('--wallet', default='default'); p.add_argument('--hotkey', default='default')
        if n == 'validator':
            p.add_argument('--ip', required=True, help='public address of this machine, where other validators get your state'); p.add_argument('--port', type=int, default=8091)
            p.add_argument('--mirror', default='https://raw.githubusercontent.com/PugarHuda/edar/main/data/testnet/', help='published copies of the state, for a start without reaching another validator; checked against the votes on chain')
        p.add_argument('--folder', required=True); p.add_argument('--every', type=int, default=14400, help='round length in drand rounds of 3 s')
        p.add_argument('--grace', type=int, default=20); p.add_argument('--local', action='store_true', help='also accept nodes on our own --ip when that is a private address')
    a = P.parse_args(); asyncio.run(main(a))
