"""The watchdog must see every way in which our published files could differ from the chain. Run: python test_awasi.py"""
import copy, hashlib, json, pathlib, tempfile
import awasi, nilai
sha = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()
R = [35000000 + 14400 * i for i in range(9)]; LATE = lambda r: awasi.deadline(r) + 1
B = nilai.Board()
for i, r in enumerate(R[:7]): B.add(r, {'ani': {'posisi': .5 + .01 * (i % 3), 'yakin': 0.}}, {'ani': 'a'}, None, {'posisi': 0., 'yakin': 0.})
f = {r: nilai.pack(r, 'ani', {}).decode() for r in R}; pay = {l: B.pay(l) for l in nilai.LANES}; p = pay['posisi']['ani']; assert p > .5
state = json.dumps(dict(round=R[7], since=B.since, rounds=B.rounds, pending={}))
D = pathlib.Path(tempfile.mkdtemp())/'testnet'; D.mkdir()
def files(papan=None, state=state, f=f):
    for d in ('ronde', 'state'): (D/d).mkdir(exist_ok=True)
    (D/'papan.json').write_text(json.dumps(papan or dict(rounds=[dict(round=r, scores=s, yardstick=b) for r, s, b in B.rounds], pay=pay, waiting=R[7:]))); (D/f'state/{R[7]}.json').write_text(state)
    for r in R: (D/f'ronde/{r}.json').write_text(json.dumps({'ani': f[r]}))
C = dict(entries={'ani': [(r, sha(f[r]), awasi.deadline(r) - 9) for r in R[3:]]}, states={'v1': {R[7]: sha(state)}, 'v2': {R[7]: sha(state)}}, stake={'v1': 60, 'v2': 40}, owner=0, uids={'own': 0, 'ani': 2},
         weights={l: {'v1': {0: 1 - sum(pay[l].values()), 2: sum(pay[l].values())}} for l in nilai.LANES})
bad = lambda c=C: [t for ok, t in awasi.compare(c, D) if ok is False]
files(); assert not bad(), bad()
assert sum(ok is None for ok, _ in awasi.compare(C, D)) >= 3                            # what the chain has forgotten is said, not passed
def broken(word, c=None, **k):
    files(**k); q = bad(c or C); assert q and word in q[0], (word, q); files()
def chain(edit): c = copy.deepcopy(C); edit(c); return c
broken('forecast', f=f | {R[8]: f[R[8]] + ' '})                                        # swapped after the fact
broken('late', chain(lambda c: c['entries'].update(ani=c['entries']['ani'][:-1] + [(R[8], sha(f[R[8]]), LATE(R[8]))])))
broken('state', state=state + ' ')
broken('state', chain(lambda c: c['states'].pop('v1')))                                 # 40% of the stake is no majority
broken('weights', chain(lambda c: c['weights']['posisi'].update(v1={2: 1.})))           # paid more than the rules say
x = json.loads((D/'papan.json').read_text()); x['rounds'][2]['scores']['ani'][0] = 2.; broken('scores', papan=x)
x = json.loads((D/'papan.json').read_text()); x['pay']['posisi']['ani'] = 1.; files(papan=x); assert any('pay' in t for t in bad()); files()
hid = chain(lambda c: c['entries'].update(eve=[(R[8], 'ab' * 32, 0)])); assert not bad(hid) and any('eve' in t for ok, t in awasi.compare(hid, D) if ok is None)   # handed in no file, or we hide it: named
# lies of a single validator, and of all of them together
broken('ANOTHER', chain(lambda c: c['states']['v2'].update({R[7]: 'cd' * 32})))          # 40% of the stake signs something else: it does not count, and it is named
out = lambda r, t, whole=True: chain(lambda c: c['entries'].update(eve=[(r, 'ab' * 32, t, whole)])); q = R[3]; on = awasi.deadline(q) - 9
broken('LEFT OUT', out(q, on)); assert not bad(out(q, LATE(q))) and not bad(out(q, on, False)) and not bad(out(R[8], awasi.deadline(R[8]) - 9))    # late, without the forecast itself, or newer than the state: proves nothing
wait = json.dumps(json.loads(state) | {'pending': {str(R[7]): {'ani': ['aa', 'b']}}}); w = {'states': {v: {R[7]: sha(wait)} for v in ('v1', 'v2')}}; files(state=wait)
assert not bad(C | w) and any('LEFT OUT' in t for t in bad(out(R[7], awasi.deadline(R[7]) - 9) | w)); files()                                     # also before the round is settled
# who signs only after the results of the others are open may have copied them: named, but a restart looks the same, so it is no alarm
q = lambda a, b: [(ok, t) for ok, t in awasi.compare(C | {'signed': {'v1': {R[7]: a}, 'v2': {R[7]: b}}}, D) if 'signed' in t and 'result' in t]
assert [ok for ok, _ in q(100., 112.)] == [True, True]; assert [ok for ok, _ in q(100., 124.)] == [True, None] and 'v2' in q(100., 124.)[1][1] and not bad()
# a source voted away, although the league on GitHub had fresh files from it in the two days of waiting
(D.parent/'liga').mkdir(exist_ok=True); gone = {'away': {str(R[2]): ['gfz']}}; g = json.dumps(json.loads(state) | gone); w = {'states': {v: {R[7]: sha(g)} for v in ('v1', 'v2')}}; files(state=g)
league = lambda r, sats: (D.parent/f'liga/{r}.json').write_text(json.dumps({'forecasts': {'free': dict.fromkeys(sats, 0)}}))
late = R[2] + 4 * 14400; league(late, ['S1C']); league(R[2], ['GF1']); assert not bad(C | w) and any('did not read' in t for ok, t in awasi.compare(C | w, D) if ok is None)      # only the Sentinels, or before the wait began: proves nothing
league(late, ['S1C', 'GF1']); assert any('READ' in t for t in bad(C | w)); files()
print('ok')
