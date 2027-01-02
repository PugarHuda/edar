"""The alarm is quiet on a normal day and rings when the computer is off or the miner is."""
import hidup, tabrakan
assert (hidup.DRAND, hidup.GRACE) == (tabrakan.DRAND, tabrakan.GRACE)
r = 35352000; t0 = hidup.DRAND + 3 * (r + hidup.GRACE); p = dict(waiting=[r - 14400, r], rounds=[dict(round=r - 28800)], entries={str(r): 1, str(r - 14400): 0}); H = 3600
assert not hidup.check(p, t0 + 2 * H) and not hidup.check(p, t0 + 14.9 * H)               # an old miss rings no more
assert 'no node' in hidup.check(p, t0 + 15.1 * H)[0]
assert 'nobody' in hidup.check(p | {'entries': {str(r): 0}}, t0 + 2 * H)[0]
assert hidup.check(dict(waiting=[], rounds=[], entries={}), t0)
print('ok')
