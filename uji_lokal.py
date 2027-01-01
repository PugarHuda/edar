"""Full run on a local chain with throwaway dev keys and real processes: python uji_lokal.py (20 min, 4 GB), `uji_lokal.py putus` (the source of three satellites is away) or `uji_lokal.py bayar` (pay only, 3 min)
Real orbit files of November 2026; the sky runs 240 times faster than the chain, so a round of 3 min is 12 h of flight.
Six rounds; the first three get settled. val2 is killed after round 2 and misses round 3; val3 is new and joins with val2."""
import asyncio, os, pathlib, re, signal, socket, subprocess, sys, tempfile, time, urllib.request
from types import SimpleNamespace as NS
os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
import bittensor as bt
from bittensor.keyfiles import Keypair
import langit, nilai, rantai as R, segel
# This tests the plumbing, not the models. Three settled rounds must be enough to pay somebody, and at this speed the
# newest orbits are 10 h old, so the reference is made 5 times wider than the real one, and the yardstick gets orbits of the same age (156 s x 240).
EASY = 'import nilai, ramal; ramal.AGE = 37440; nilai.MIN_N = 2; nilai.T99 = dict.fromkeys(range(2, 29), .3); nilai.REF = {s: [[5 * x for x in r] for r in v] for s, v in nilai.REF.items()}'
AWAY = 'putus' in sys.argv
if not AWAY:
    try: urllib.request.urlopen(langit.GFZ, timeout=20).close()
    except OSError as e: AWAY = True; print('GFZ cannot be reached:', e, flush=True)
if AWAY:
    EASY += """; import langit, rantai; rantai.PATIENCE = 0
def files(s, *a, real=langit.files):
    if s in langit.DIR: raise OSError('gfz is away')
    return real(s, *a)
langit.files = files
"""
    print('THIS RUN IS WITHOUT GFZ: the validators have to vote on chain, and judge the two Sentinels', flush=True)
exec(EASY)
H = pathlib.Path(__file__).parent; T0 = time.time(); TAG = str(int(T0)); G, EVERY = 5, 60; TMP = pathlib.Path(tempfile.mkdtemp(prefix='edar-')); P = {}
def say(*a): print(f'[{time.time() - T0:5.0f}s]', *a, flush=True)
def uri(n): return f'//Edar{TAG}{n}'
def key(n): c = Keypair.create_from_uri(uri(n)); return NS(coldkey=c, coldkeypub=c, hotkey=Keypair.create_from_uri(uri(n) + '//hot'), name=n)
def ok(r, what):
    if not r.success: raise SystemExit(f'{what} failed: {r}')
    return r
async def retry(what, f, n=20):
    for _ in range(n):
        try: r = await f()
        except Exception as e: r = NS(success=False, e=e)
        if r.success: return r
        await asyncio.sleep(1)
    raise SystemExit(f'{what} failed: {r}')
def ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('192.0.2.1', 9)); return s.getsockname()[0]  # sends nothing
names = ['owner', 'val1', 'val2', 'val3', 'ani', 'budi', 'eve', 'telat']
MAIN = f'{EASY}\nimport runpy, sys; sys.argv[0] = "simpul.py"; runpy.run_path("simpul.py", run_name="__main__")'
def run(kind, n, netuid, *extra):
    log = open(TMP/f'{n}.log', 'a'); say('start', kind, n, *extra)
    P[n] = subprocess.Popen([sys.executable, '-B', '-c', MAIN, kind, '--network', 'local', '--local', '--uri', uri(n), '--netuid', str(netuid), *(['--ip', ip(), '--port', str(18100 + names.index(n))] if kind == 'validator' else []), '--folder', TMP/n, '--every', str(EVERY), '--grace', str(G), *map(str, extra)], stdout=log, stderr=subprocess.STDOUT, cwd=H)
def mine(n, netuid, model): run('miner', n, netuid, '--model', model, '--lead', 42)
def states(n): return dict(re.findall(r'round (\d+) state (\w+)', (TMP/f'{n}.log').read_text()))
async def wait(r, *vals):
    end = time.time() + 3 * (r + EVERY - bt.timelock.current_round())
    while not all(str(r) in states(v) for v in vals):
        if any((TMP/f'{v}.log').read_text().count('round failed') > (30 if AWAY else 3) for v in vals) or time.time() > end: raise SystemExit(f'round {r}: no result from all of {vals}')
        await asyncio.sleep(1)
    s = {v: states(v)[str(r)] for v in vals}; say('states', s); assert len(set(s.values())) == 1, 'validators disagree'
async def until(r):
    while bt.timelock.current_round() < r: await asyncio.sleep(.5)
async def paid(c, netuid, who):
    """The pay that the chain hands out is the pay that the rules compute, and the better model is part of it."""
    v = R.Validator(netuid, TMP/'val1', '', EVERY, say=lambda *a: 0); u = {i: who.get(h, h) for h, i in (await R.uids(c, netuid)).items()}
    for lane, m in R.MECH.items():
        want = await v.weights(c, lane)
        for _ in range(30):
            inc = {i: x / 65535 for i, x in enumerate(await c.query(R.S.Incentive, [netuid + 4096 * m]) or []) if x}
            if all(abs(inc.get(i, 0) - want.get(i, 0)) < .01 for i in {*inc, *want}): break
            await asyncio.sleep(5)
        say('chain incentive', lane, {u[i]: f'{x:.1%}' for i, x in inc.items()}, '| computed', {u[i]: f'{x:.1%}' for i, x in want.items()})
        assert all(abs(inc.get(i, 0) - want.get(i, 0)) < .01 for i in {*inc, *want}), 'chain and computed pay differ'
    assert 'budi' in {u[i] for lane in R.LANES for i in await v.weights(c, lane)}, 'the better model earned nothing'

async def pay_only(c, netuid, who, W):
    """Short version without miners: made-up scores of 28 rounds, then the real weights code of three validators."""
    b = nilai.Board()
    for r in range(28): b.add(r, {W[n].hotkey.ss58_address: {'posisi': p + .1 * (-1)**r, 'yakin': y + .1 * (-1)**r} for n, p, y in (('ani', .3, -.2), ('budi', .5, .2))}, {W[n].hotkey.ss58_address: t for n, t in (('ani', '0'), ('budi', '1'))})
    async def look(what):
        n = {i: who.get(h, h) for h, i in (await R.uids(c, netuid)).items()}; p = await c.query(R.S.ValidatorPermit, [netuid]) or []
        say(what, '| permits', [n.get(i) for i, x in enumerate(p) if x], '| weights on chain', {n[i]: len(await c.query(R.S.Weights, [netuid, i]) or []) for i in n if n[i][:3] == 'val'})
    for turn in range(3):
        await look(f'turn {turn}')
        for n in ('val1', 'val2', 'val3'):
            v = R.Validator(netuid, TMP/n, '', EVERY, say=lambda *a: 0); v.r, v.board = 0, b; v.save()
            for lane, m in R.MECH.items(): ws = await v.weights(c, lane); await retry(f'weights {n} {lane}', lambda: c.execute(bt.SetWeights(netuid=netuid, weights=ws, mechid=m), W[n]), 60)
        for _ in range(3): await asyncio.sleep(15); await look('  after')
    say('weights set'); await paid(c, netuid, who)
    p = b.pay('posisi'); assert p[W['budi'].hotkey.ss58_address] > p[W['ani'].hotkey.ss58_address] > 0, 'the better newcomer must earn the most'

async def main():
    async with bt.Subtensor('local') as c:
        if not await c.is_fast_blocks(): raise SystemExit('refusing: not a local dev chain')
        alice = Keypair.create_from_uri('//Alice'); W = {n: key(n) for n in names}; who = {w.hotkey.ss58_address: n for n, w in W.items()}
        for n, w in W.items(): ok(await c.execute(bt.Transfer(dest_ss58=w.coldkey.ss58_address, amount_tao=100_000 if n == 'owner' else 5000 if n[:3] == 'val' else 100), alice), 'fund')
        netuid = int(re.search(r'Subnet (\d+) registered', ok(await c.execute(bt.RegisterSubnet(), W['owner']), 'register subnet').message)[1]); say('netuid', netuid)
        # local chain only: epochs are 10 blocks (2.5 s) and so is the freeze window, which would lock the owner out for ever.
        # Epochs shorter than a drand round (3 s) also make sealed weights stale on arrival, so use 25 s.
        for what, call in (('freeze window', bt.calls.AdminUtils.sudo_set_admin_freeze_window(window=0)), ('tempo', bt.calls.AdminUtils.sudo_set_tempo(netuid=netuid, tempo=100))):
            ok(await c.submit_call(bt.calls.Sudo.sudo(call=await c.compose(call)), alice), what)
        # two mechanisms leave room for 128 uids (256 / 2)
        for what, i in (('start', bt.StartCall(netuid=netuid)), ('uid cap', bt.SetHyperparameter(netuid=netuid, name='max_allowed_uids', value=128)), ('mechanisms', bt.SetMechanismCount(netuid=netuid, mechanism_count=2))):
            await retry(what, lambda: c.execute(i, W['owner']))
        await asyncio.gather(*(retry(f'register {n}', lambda n=n: c.execute(bt.BurnedRegister(netuid=netuid, max_burn_tao=100), W[n]), 40) for n in names[1:]))
        for n, s in (('val1', 1000), ('val2', 800), ('val3', 600)): ok(await c.execute(bt.AddStake(hotkey_ss58=W[n].hotkey.ss58_address, netuid=netuid, amount_tao=s, slippage_protection=False), W[n]), 'stake')
        say('subnet ready, tempo', await c.query(R.S.Tempo, [netuid])); r1 = R.next_round(EVERY, 50)  # the miners need 42 rounds and a start
        if 'bayar' in sys.argv: await pay_only(c, netuid, who, W); return say('all checks passed (pay only)')
        R.SKY = [R.when(r1 + 2 * G) / 1000, langit.sec('20261116T030000'), 12 * 3600 / (3 * EVERY)]; os.environ['EDAR_SKY'] = ','.join(map(str, R.SKY))
        await until(r1 - EVERY + 2 * G + 1)  # start inside a clean round
        two = {k: segel.seal(r1, W['telat'].hotkey.ss58_address, {'S1C': [[x, 1, 1, 1, 1, 1]] * 5}) for k, x in (('early', 1), ('fresher', 2), ('late', 3))}
        for k in ('early', 'fresher'): await retry('two entries', lambda k=k: R.commit(c, W['telat'], netuid, two[k], r1))
        mine('ani', netuid, 'model_awal'); mine('budi', netuid, 'model')
        while 'sealed' not in (TMP/'ani.log').read_text():
            if bt.timelock.current_round() >= r1 - 4: raise SystemExit('ani was too slow')
            await asyncio.sleep(.5)
        m = await c.identity.channel_commitment(netuid=netuid, mechid=0, channel=R.ENTRY, hotkey_ss58=W['ani'].hotkey.ss58_address); sealed = m.fields[0]['TimelockEncrypted']; assert f'edar2 {r1} ' not in str(m)
        enc = sealed['encrypted']; enc = bytes.fromhex(enc.removeprefix('0x')) if isinstance(enc, str) else enc
        info = {'fields': [[{'TimelockEncrypted': {'encrypted': enc, 'reveal_round': r1}}]]}
        ok(await c.submit_call(bt.calls.Commitments.set_commitment_to(netuid=netuid, mecid=0, channel=R.ENTRY, hotkey=W['eve'].hotkey.ss58_address, info=info, max_burn=0), W['eve']), 'copy'); say('eve copied the sealed commitment of ani')
        await until(r1 + 1)
        for n in ('val1', 'val2'): run('validator', n, netuid)
        await until(r1 + G + 2)
        try: late = (await R.commit(c, W['telat'], netuid, two['late'], r1)).message
        except Exception as e: late = repr(e)
        say('late commit: chain says', str(late)[:60])
        r = [r1 + i * EVERY for i in range(6)]; await wait(r[0], 'val1', 'val2'); t = (TMP/'val1.log').read_text(); say(re.search(rf'round {r1}: .*', t)[0])
        assert f'round {r1}: 3 valid forecasts' in t                  # ani, budi and telat; the copy of eve names ani as its author
        hk = W['telat'].hotkey.ss58_address; assert await R.opened(c, c, netuid, r1, G, [hk, W['eve'].hotkey.ss58_address]) == {hk: segel.unseal(two['fresher'], r1, hk)}; say('the second entry replaced the first, the late one does not count')
        await wait(r[1], 'val1', 'val2'); P['val2'].kill(); P['val2'].wait(); say('val2 killed')
        await wait(r[2], 'val1'); run('validator', 'val2', netuid); run('validator', 'val3', netuid)
        for x in r[3:]: await wait(x, 'val1', 'val2', 'val3')
        r3 = r[-1]
        def done(n): t = (TMP/f'{n}.log').read_text().split(f'round {r3} state')[-1]; return all(f'weights {l} ok' in t for l in R.MECH)
        while not all(map(done, ('val1', 'val2', 'val3'))):
            if bt.timelock.current_round() > r3 + EVERY: raise SystemExit('weights not set')
            await asyncio.sleep(1)
        gone = R.Validator(netuid, TMP/'val1', '', EVERY, say=lambda *a: 0).away; say('rounds judged without a source:', gone); assert list(gone.values()) == ([['gfz']] * 3 if AWAY else []), gone
        await paid(c, netuid, who)
        say('all checks passed')
try: asyncio.run(main())
finally:
    for p in P.values(): p.kill()
    for n in P: print(f'--- {n}\n' + (TMP/f'{n}.log').read_text()[-2500:])
