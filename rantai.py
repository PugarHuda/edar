"""Edar on Bittensor. Lane = mechanism; forecasts travel over commitment channel 0 of mechanism 0.

A round is a future drand round R. Miners seal their whole forecast on chain (segel.py), timelocked to R, so the chain opens all of
them together. Nothing is downloaded from a miner. The chain also accepts commitments for a round that has passed, so validators enforce
the deadline: an entry counts only if the chain opened it within `grace` rounds after R. The forecast starts at `start(R)`, after that deadline:
the positions asked for do not exist while entries count.

Judging a round does two things: it collects the forecasts of R, and it settles the older rounds whose satellites have
arrived in the meantime. Both read the chain at one block and the orbit files as published at one moment, so all
validators get the same state, now or later.

A source of orbits can be away for days. A validator that has waited PATIENCE for a round commits `edar1-away ROUND SOURCE`. Once more than half of
the validator stake has done so, that round is judged without the satellites of that source. Everybody reads the same votes, also who can reach it.

After a round each validator commits the hash of its state, timelocked to the next round. A new validator, or one that was
offline or disagrees, takes over the state backed by more than half of the validator stake."""
import asyncio, concurrent.futures, copy, hashlib, ipaddress, json, math, os, time, urllib.request
import bittensor as bt
import langit, nilai, ramal, segel
from gudang import Store, download
from nilai import HOURS, LANES, MAX_BYTES, SATS, Board

MECH = {lane: i for i, lane in enumerate(LANES)}
ENTRY, AWAY, STATE = 0, 254, 255     # channels: forecasts, votes that a source is away, state hashes
LAG = 8 * 3600                       # by then the orbit files of a moment are out (usually 0.5 to 5 h)
PATIENCE = 48 * 3600                 # so long do validators wait for a source that cannot be reached, before they vote to judge without it
S = bt.storage.SubtensorModule
NOW = bt.storage.Timestamp.Now
NET = concurrent.futures.ThreadPoolExecutor(256)  # downloads of states from other validators: slow servers do not make others wait
# Local tests only: let the sky run faster than the chain, over a stretch of the past. "chain unix time,sky time,speed"
SKY = [float(x) for x in os.environ['EDAR_SKY'].split(',')] if 'EDAR_SKY' in os.environ else None

def digest(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def when(r: int) -> int: return round(bt.timelock.reveal_time(r).timestamp() * 1000)
def sky(unix: float) -> float: return SKY[1] + (unix - SKY[0]) * SKY[2] if SKY else langit.from_unix(unix)
def start(r: int, grace: int) -> int:
    """First full minute after the forecasts of round r are closed; lead times count from here."""
    return math.ceil(sky(when(r + 2 * grace) / 1000) / 60) * 60
def due(r: int, grace: int) -> int: return start(r, grace) + max(HOURS) * 3600 + LAG

def next_round(every: int, margin: int = 5) -> int:
    """First multiple of `every` drand rounds (3 s each) that leaves `margin` rounds to commit."""
    return (bt.timelock.current_round() + margin) // every * every + every

def publish(client, wallet, netuid, channel, data, r):
    return client.execute(bt.SetChannelCommitment(netuid=netuid, mechid=0, channel=channel, data=data, reveal_round=r), wallet)

def commit(client, wallet, netuid, sealed: str, r: int): return publish(client, wallet, netuid, ENTRY, f'edar2 {r} {sealed}', r)
def entry(data, r: int, hk: str):
    """The forecast file in an opened commitment, or None. Miners control this text."""
    f = str(data).split(' '); return segel.unseal(f[2], r, hk) if len(f) == 3 and f[:2] == ['edar2', str(r)] else None

class NotYet(Exception): pass

def first_block(head: int, t0: int, when, step: int) -> int:
    """First block whose timestamp is >= t0: gallop back from head, then bisect."""
    if when(head) < t0: raise NotYet('block')
    hi, d = head, max(1, (when(head) - t0) // step + 2)
    while hi - d > 0 and when(hi - d) >= t0: hi -= d; d *= 2
    lo = max(0, hi - d)
    while hi - lo > 1:
        m = (lo + hi) // 2
        if when(m) >= t0: hi = m
        else: lo = m
    return hi

async def pulse(client, r: int) -> bytes:
    """Randomness of drand round r, as stored on chain."""
    while not (p := await client.query(bt.storage.Drand.Pulses, [r])):
        if r < await client.query(bt.storage.Drand.OldestStoredRound): raise LookupError(f'pulse {r} is not on chain any more')
        await asyncio.sleep(1)
    x = p['randomness']; return bytes.fromhex(x.removeprefix('0x')) if isinstance(x, str) else bytes(x)

async def block_at(client, ms: int) -> int:
    """First finalized block at or after a moment."""
    loop = asyncio.get_running_loop(); step = max(1, int(await client.block_time() * 1000))
    def ask(n): return int(asyncio.run_coroutine_threadsafe(client.query(NOW, block=n), loop).result(30))
    while True:
        try: return await asyncio.to_thread(first_block, await client.finalized_block(), ms, ask, step)
        except NotYet: await asyncio.sleep(1)

async def opened(client, view, netuid, r: int, grace: int, hotkeys) -> dict:
    """hotkey -> forecast file, for commitments the chain opened for round r before the deadline. The newest one that can be read counts."""
    end = when(r + grace); seen = {}
    async def in_time(block):
        if block not in seen: seen[block] = int(await client.query(NOW, block=block))
        return seen[block] <= end
    async def one(hk):
        c = await view.read('channel_commitment', netuid=netuid, mechid=0, channel=ENTRY, hotkey_ss58=hk)
        for e in reversed(c.revealed if c else []):
            if (b := entry(e['data'], r, hk)) and await in_time(e['block']): return hk, b
    return dict(x for x in await asyncio.gather(*map(one, hotkeys)) if x)

async def uids(view, netuid) -> dict:
    return {str(k): int(u) for u, k in await view.query_map(S.Keys, [netuid])}

async def owner_of(view, netuid) -> str: return str(await view.query(S.SubnetOwnerHotkey, [netuid]))

async def axons(view, netuid) -> dict:
    out = {}
    for hk, a in await view.query_map(S.Axons, [netuid]):
        ip = ipaddress.IPv4Address if int(a['ip_type']) == 4 else ipaddress.IPv6Address
        if int(a['port']): out[str(hk)] = str(ip(int(a['ip']))), int(a['port'])
    return out

class Validator:
    def __init__(self, netuid, folder, hotkey, every, grace=20, local='', say=print, mirror=''):
        self.mirror = mirror
        self.netuid, self.store, self.hotkey, self.every, self.grace, self.local, self.say = netuid, Store(folder), hotkey, every, grace, local, say
        self.r = None; self.lost = None; self.vote = None; self.voted = set(); self.away = {}; self.pending = {}; self.board = Board(); self.head = self.store.dir/'HEAD'
        if self.head.exists():
            try: self.load(self.store.get(self.head.read_text()) or b''); say('state restored, round', self.r)
            except (ValueError, LookupError) as e: say('own state is damaged, will ask the others:', e)

    # State: small canonical JSON. pending = {round: {hotkey: [sha256 of the forecast, place in the queue: block of registration, then a lottery]}}
    def dump(self) -> bytes:
        return json.dumps({'round': self.r, 'pending': {str(r): self.pending[r] for r in sorted(self.pending)}, 'since': self.board.since, 'rounds': self.board.rounds, 'away': {str(r): self.away[r] for r in sorted(self.away)}}, separators=(',', ':'), sort_keys=True).encode()
    def load(self, b: bytes):
        d = json.loads(b); p = {int(r): {str(h): [str(x) for x in v] for h, v in e.items()} for r, e in d['pending'].items()}
        for e in p.values():
            for sha, _ in e.values():
                if self.store.get(sha) is None: raise LookupError(f'forecast {sha} is missing')
        self.r, self.pending, self.board, self.away = int(d['round']), p, Board(d['since'], d['rounds']), {int(r): v for r, v in d.get('away', {}).items()}
    def save(self):
        # ponytail: files are never deleted (about 3 KB per forecast); drop old ones by age if disks fill up
        sha = self.store.put(self.dump()); tmp = self.head.with_suffix('.tmp'); tmp.write_text(sha); os.replace(tmp, self.head)

    async def fetch(self, sha: str, addresses, cap=MAX_BYTES):
        if b := self.store.get(sha): return b
        for ip, port in addresses:
            if b := await asyncio.get_running_loop().run_in_executor(NET, download, ip, port, sha, cap, 15, self.local): self.store.put(b); return b

    async def consensus(self, client, r: int):
        """(state hash backed by more than half of the validator stake for round r, or None; do others publish states)"""
        votes, total, others = {}, 0, False
        for n in (await client.subnets.metagraph(netuid=self.netuid)).neurons:
            if not n.validator_permit: continue
            if n.hotkey == self.hotkey:
                if self.r != r: continue  # nothing to say about this round
                sha = digest(self.dump())
            else:
                c = await client.identity.channel_commitment(netuid=self.netuid, mechid=0, channel=STATE, hotkey_ss58=n.hotkey); others |= c is not None
                f = [x[2] for e in (c.revealed if c else []) if len(x := str(e['data']).split(' ')) == 3 and x[:2] == ['edar1-state', str(r)]]
                sha = f[0] if f else None
            total += n.total_stake.rao
            if sha: votes[sha] = votes.get(sha, 0) + n.total_stake.rao
        best = max(votes, key=votes.get, default=None)
        return (best if best and 2 * votes[best] > total else None), others

    async def ballots(self, client, q: int) -> dict:
        """source -> share of the validator stake that says it is away for round q"""
        votes, total = {}, 0
        for n in (await client.subnets.metagraph(netuid=self.netuid)).neurons:
            if not n.validator_permit: continue
            c = await client.identity.channel_commitment(netuid=self.netuid, mechid=0, channel=AWAY, hotkey_ss58=n.hotkey); total += n.total_stake.rao
            said = {s for e in (c.revealed if c else []) if (x := str(e['data']).split(' '))[:2] == ['edar1-away', str(q)] for s in x[2:]}
            for s in said & set(langit.SOURCE.values()): votes[s] = votes.get(s, 0) + n.total_stake.rao
        return {s: v / total for s, v in votes.items()}

    async def truths(self, client, q: int) -> tuple:
        """({sat: states}, sources that were voted away)"""
        g = self.grace; t0, t = start(q, g), [h * 3600 for h in HOURS]; late = sky(time.time()) > due(q, g) + PATIENCE
        gone = sorted(s for s, v in (await self.ballots(client, q)).items() if v > .5) if late else []
        up = [s for s in SATS if langit.SOURCE[s] not in gone]; x = await asyncio.gather(*(asyncio.to_thread(langit.truth, s, t0, t, due(q, g)) for s in up), return_exceptions=True)
        bad = [e for e in x if isinstance(e, BaseException)]; lost = sorted({langit.SOURCE[s] for s, e in zip(up, x) if isinstance(e, OSError)})
        if late and lost and self.vote and (q, *lost) not in self.voted:
            await self.vote(f'edar1-away {q} ' + ' '.join(gone + lost)); self.voted.add((q, *lost)); self.say(f'round {q}: voted that this source is away:', *lost)
        if bad: raise bad[0]
        return {s: [None] * len(HOURS) for s in SATS} | dict(zip(up, x)), gone

    async def copy(self, name: str):
        """A file from the public mirror: the folder data/testnet of the repository. For a validator that cannot reach any other; what it gets is checked against the votes on chain."""
        def get():
            try:
                with urllib.request.urlopen(self.mirror + name, timeout=20) as x: return x.read(4 << 20)
            except OSError: return None
        return await asyncio.to_thread(get) if self.mirror else None

    async def adopt(self, client, sha: str, r: int):
        vals = {n.hotkey for n in (await client.subnets.metagraph(netuid=self.netuid)).neurons if n.validator_permit}  # they come first: servers of miners may hang
        ax = [a for h, a in sorted((await axons(client, self.netuid)).items(), key=lambda x: x[0] not in vals)]; b = await self.fetch(sha, ax, 4 << 20) or await self.copy(f'state/{r}.json')
        if not b or digest(b) != sha: raise LookupError(f'nobody serves state {sha}')
        for q, e in json.loads(b)['pending'].items():
            if all([await self.fetch(x, ax) for x, _ in e.values()]): continue
            for t in json.loads(await self.copy(f'ronde/{q}.json') or b'{}').values(): self.store.put(str(t).encode())   # load() checks that every file is there
        self.load(b); self.save()

    async def gather(self, client, r: int) -> list:
        """[hotkey of the owner, the entries of round r as in `pending`]. Read once and kept on disk: chain nodes forget old blocks, while
        the files that settle an older round can be away for days (GFZ on 1 January 2027)."""
        f = self.store.dir/f'round-{r}.json'
        if f.exists(): return json.loads(f.read_text())
        g = self.grace; seed = await pulse(client, r + 2 * g); view = await client.at(await block_at(client, when(r + 2 * g))); u = await uids(view, self.netuid)
        entries = await opened(client, view, self.netuid, r, g, u); owner = await owner_of(view, self.netuid)
        # Seniority inside a round: who registered first. A lottery alone gave an owner of four accounts four tickets (antre.py); now the pulse only orders one block
        reg = {int(i): int(b) for i, b in await view.query_map(S.BlockAtRegistration, [self.netuid])}
        out = [owner, {h: [self.store.put(b), f'{reg[u[h]]:010d} {digest(seed + h.encode())[:16]}'] for h, b in entries.items()}]
        self.say(f'round {r}: {len(entries)} valid forecasts')
        tmp = f.with_suffix('.tmp'); tmp.write_text(json.dumps(out)); os.replace(tmp, f); return out

    async def judge(self, client, r: int) -> list:
        """Work on copies, so that a failure half way changes nothing. Returns [(round, hotkey, scores)] of settled rounds."""
        g = self.grace; owner, new = await self.gather(client, r); pending = copy.deepcopy(self.pending); board = copy.deepcopy(self.board); away = dict(self.away); log = []; pending[r] = new
        for q in sorted(pending):
            if due(q, g) > start(r, g): continue
            truth, gone = await self.truths(client, q); e = pending.pop(q)
            # the free model as yardstick, computed here so that nobody has to trust the owner for it. Computers differ by about 1e-7: rounded
            free = await asyncio.to_thread(ramal.yardstick, start(q, g), [s for s in SATS if langit.SOURCE[s] not in gone])
            if nilai.score(None, truth, free) is None: self.say(f'round {q}: nothing to judge'); continue
            scores = {h: nilai.score(nilai.unpack(self.store.get(sha), q, h), truth, free) for h, (sha, _) in e.items()}
            bar = {l: round(x, 3) for l, x in nilai.score(free, truth, free).items()}
            if gone: away[q] = gone
            board.add(q, scores, {h: x for h, (_, x) in e.items()}, owner, bar); log += [(q, h, s) for h, s in sorted(scores.items())]
            self.say(f'round {q} settled,', sum(x is not None for v in truth.values() for x in v), 'of', len(SATS) * len(HOURS), 'moments usable', *(f'| without {x}' for x in gone))
        self.pending, self.board, self.r, self.away = pending, board, r, {q: v for q, v in away.items() if q in {x[0] for x in board.rounds}}; self.save(); return log

    async def weights(self, client, lane) -> dict:
        """uid -> weight. The burned part goes to the owner's uid, whose miner emission the chain burns."""
        u = await uids(client, self.netuid); owner = u[await owner_of(client, self.netuid)]; p = self.board.pay(lane); w = {owner: 1 - sum(p.values())}
        for h, s in p.items(): i = u.get(h, owner); w[i] = w.get(i, 0) + s
        return {i: s for i, s in w.items() if s > 0}

    async def step(self, client):
        """Judge one finished round if there is any left to do. Returns (round, log, state hash) or None."""
        last = (bt.timelock.current_round() - 2 * self.grace) // self.every * self.every; prev = last - self.every
        if self.lost == last or (self.r is not None and self.r >= last): return None
        best, others = await self.consensus(client, prev)
        if self.r is None and others:                   # new here. While a source is away all validators are some rounds behind: take the newest state that they agree on
            while not best and prev > last - 9 * self.every: prev -= self.every; best, _ = await self.consensus(client, prev)
            if best: last = prev + self.every
        if best and not (self.r == prev and best == digest(self.dump())):
            self.say('taking over the majority state', best[:12], 'of round', prev, '| own round:', self.r); await self.adopt(client, best, prev)
        elif self.r is None:
            if others: return None  # validators exist but no majority is visible yet
            self.r = last; self.say('first validator, starting empty after round', last); return None
        elif self.r < prev:
            try: await self.gather(client, last)         # the newest round now; the older ones may be waiting for orbit files
            except (bt.ChainError, LookupError): pass    # its turn comes below
            last = self.r + self.every; self.say('catching up, round', last)
        try: log = await self.judge(client, last)
        except (bt.ChainError, LookupError) as e:
            if isinstance(e, bt.ChainError) and 'discarded' not in str(e): raise  # else: the node no longer has that block
            if others: self.lost = last if last > prev else prev + self.every; self.say('that round can no longer be read, waiting for the majority state')
            else: self.r = prev; self.say('no other validators to ask, skipping to round', prev)
            return None
        return last, log, digest(self.dump())
