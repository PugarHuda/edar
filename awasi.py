"""Watchdog: do the files we publish agree with the chain? It needs no wallet and no node of ours, and runs on GitHub after every new result.
python awasi.py [NETUID]          (python hasil.py periksa scores the forecasts again; this looks at everything around them)
  forecast  every published forecast is the one its miner sealed on chain, before the deadline
  state     the state of the validators (all scores, who came first) is the one that more than half of the validator stake signed on chain; who signed another one is named
  away      a source that the validators voted away was not read by the live league either, which GitHub runs on another computer (data/liga)
  own work  every validator sealed its result before anybody else's was open; who signed later could have copied it, and is named
  left out  no forecast that stands on chain, whole and on time, is missing in that state
  scores    the results page shows the scores of that state
  pay       the pay on the page follows from those scores by the rules (nilai.py)
  weights   the weights that the validators set on chain are that pay, and the rest is burned
The chain shows only the last ten opened commitments of a miner (about five days); older ones are named as not checked."""
import asyncio, hashlib, json, pathlib, sys
import nilai
from tabrakan import DRAND, GRACE
D = pathlib.Path(__file__).parent/'data/testnet'
def deadline(r): return DRAND + 3 * (r + GRACE - 1)                                     # unix seconds, as in rantai.py
def same(a, b, tol): return all(abs(a.get(k, 0) - b.get(k, 0)) < tol for k in {*a, *b})

def reached(q, source, L=None) -> list:
    """Rounds of the league whose forecasts needed fresh files of `source` while the validators were waiting for it to settle round q"""
    import langit; L = L or D.parent/'liga'; sats = {s for s, x in langit.SOURCE.items() if x == source}; end = deadline(q) + 32 * 3600
    return sorted(int(p.stem) for p in L.glob('[0-9]*.json') if end <= deadline(int(p.stem)) <= end + 48 * 3600 and sats & set(json.loads(p.read_text())['forecasts']['free']))

def compare(c, D=D):
    """[(True, False or None = cannot be checked, text)]. c: what the chain says, see read()"""
    out = []; say = lambda ok, t: out.append((ok, t)); P = json.loads((D/'papan.json').read_text()); seen = set()
    for p in sorted((D/'ronde').glob('*.json')):
        r = int(p.stem)
        for h, b in json.loads(p.read_text()).items():
            seen.add((r, h)); e = [x for x in c['entries'].get(h, []) if x[0] == r]; t = f'{r} {h[:8]} forecast'
            if not e: say(None, t + ' is no longer shown by the chain')
            elif hashlib.sha256(b.encode()).hexdigest() not in [x[1] for x in e]: say(False, t + ' is NOT the one on chain')
            elif min(x[2] for x in e if x[1] == hashlib.sha256(b.encode()).hexdigest()) > deadline(r): say(False, t + ' came too late')
            else: say(True, t + ' is the one on chain')
    for h, e in c['entries'].items():
        for r, *_ in e:
            if (r, h) not in seen: say(None, f'{r} {h[:8]} committed on chain, but no file is published')
    pays = [P['pay']]; page = {x['round']: [x['scores'], x['yardstick']] for x in P['rounds']}
    for p in sorted((D/'state').glob('*.json')):
        r = int(p.stem); b = p.read_bytes(); d = json.loads(b); sha = hashlib.sha256(b).hexdigest(); B = nilai.Board(d['since'], d['rounds'])
        if not any(r in s for s in c['states'].values()): say(None, f'{r} state is not opened, or no longer shown, by the chain'); continue
        yes = sum(c['stake'].get(h, 0) for h, s in c['states'].items() if s.get(r) == sha); ok = d['round'] == r and 2 * yes > sum(c['stake'].values())
        say(ok, f'{r} state is ' + ('' if ok else 'NOT ') + 'the one signed by a majority of the validator stake'); pays.append({l: B.pay(l) for l in nilai.LANES})
        T = {h: s[r] for h, s in c.get('signed', {}).items() if r in s}                  # when each signature opened. They open together; a copy can only be sealed after that, so it opens at least two blocks later
        for h, t in T.items() if len(T) > 1 else (): late = t > min(T.values()) + 12.5; say(None if late else True, f'{r} {h[:8]} signed ' + ("after another validator's result was open: late, or a copy" if late else "before anybody else's result was open"))
        for h, s in c['states'].items():
            if ok and s.get(r, sha) != sha: say(False, f'{r} {h[:8]} signed ANOTHER state than the majority')
        known = {int(q): e for q, e in d['pending'].items()} | {q: s for q, s, _ in d['rounds']}
        for h, e in c['entries'].items():                                                # only entries with the whole forecast prove something (x[3]); of the older kind the file may never have been handed out
            for q in sorted({x[0] for x in e if x[0] in known and h not in known[x[0]] and x[3:] == (True,) and x[2] <= deadline(x[0])}): say(False, f'{q} {h[:8]} is on chain, whole and on time, but was LEFT OUT')
        for q, gone in d.get('away', {}).items():
            for s in gone: a = reached(int(q), s, D.parent/'liga'); say(False if a else None, f'{q} judged without {s}: ' + (f'but GitHub READ that source for its rounds {a}' if a else 'GitHub did not read it either in the league rounds of those days, as far as there are any'))
        if ok: ok = all(page.get(q, [s, y]) == [s, y] for q, s, y in d['rounds']); say(ok, f'{r} scores on the page ' + ('are' if ok else 'are NOT') + ' those of the state')
    B = nilai.Board(); states = sorted((D/'state').glob('*.json')); since = json.loads(states[-1].read_bytes())['since'] if states else {}
    for x in P['rounds']:                                                               # seniority of accounts newer than the newest open state: first round, place inside it unknown
        for h in x['scores']: B.since.setdefault(h, since.get(h, [x['round'], '']))
        B.rounds.append([x['round'], x['scores'], x['yardstick']])
    ok = all(same(B.pay(l), P['pay'][l], 1e-6) for l in nilai.LANES); say(ok, 'pay on the page ' + ('follows' if ok else 'does NOT follow') + ' from the scores')
    for l in nilai.LANES:
        want = []                                                                       # weights open up to a round late: the pay of the state before is fine too
        for p in pays:
            w = {c['owner']: 1 - sum(p[l].values())}
            for h, s in p[l].items(): i = c['uids'].get(h, c['owner']); w[i] = w.get(i, 0) + s
            want.append(w)
        for h, w in c['weights'][l].items(): ok = any(same(w, x, 2e-3) for x in want); say(ok, f'{h[:8]} weights for {l} are ' + ('' if ok else 'NOT ') + 'what the rules pay')
    return out

async def read(netuid, network='test'):
    import bittensor as bt, rantai as R
    async with bt.Subtensor(network) as c:
        u = await R.uids(c, netuid); by = {i: h for h, i in u.items()}; owner = u[await R.owner_of(c, netuid)]; E, S, G, t = {}, {}, {}, {}
        async def opened(h, ch):
            x = await c.identity.channel_commitment(netuid=netuid, mechid=0, channel=ch, hotkey_ss58=h); return [(e['block'], str(e['data']).split(' ')) for e in (x.revealed if x else [])]
        for h in u:
            for b, f in await opened(h, R.ENTRY):
                if len(f) == 3 and f[0] in ('edar1', 'edar2') and f[1].isascii() and f[1].isdigit():
                    if f[0] == 'edar2':                                                  # the whole forecast; edar1 was only its sha256 (until 2 January 2027)
                        if not (x := R.entry(' '.join(f), int(f[1]), h)): continue
                        f[2] = R.digest(x)
                    if b not in t: t[b] = int(await c.query(R.NOW, block=b)) / 1000
                    E.setdefault(h, []).append((int(f[1]), f[2], t[b], f[0] == 'edar2'))
            for b, f in await opened(h, R.STATE):
                if len(f) == 3 and f[0] == 'edar1-state' and f[1].isascii() and f[1].isdigit() and int(f[1]) not in S.setdefault(h, {}):
                    if b not in t: t[b] = int(await c.query(R.NOW, block=b)) / 1000
                    S[h][int(f[1])] = f[2]; G.setdefault(h, {})[int(f[1])] = t[b]
        stake = {n.hotkey: n.total_stake.rao for n in (await c.subnets.metagraph(netuid=netuid)).neurons if n.validator_permit}; W = {}
        for l, m in R.MECH.items():
            W[l] = {by[int(i)]: {int(a): b / sum(y for _, y in w) for a, b in w} for i, w in await c.query_map(R.S.Weights, [netuid + 4096 * m]) if w and by.get(int(i)) in stake}
        return dict(entries=E, states={h: s for h, s in S.items() if h in stake}, signed={h: s for h, s in G.items() if h in stake}, stake=stake, owner=owner, uids=u, weights=W)

if __name__ == '__main__':
    q = compare(asyncio.run(read(int(sys.argv[1]) if len(sys.argv) > 1 else json.loads((D/'papan.json').read_text())['netuid']))); n = [sum(ok is x for ok, _ in q) for x in (True, False, None)]
    for ok, t in q: print({True: 'ok       ', False: 'DIFFERENT', None: 'unknown  '}[ok], t)
    print(f'{n[0]} agree with the chain, {n[1]} differ, {n[2]} cannot be checked'); sys.exit(n[1] > 0)
