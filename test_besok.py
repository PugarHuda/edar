"""Can the fault be forecast? Run: python test_besok.py"""
import numpy as np
import besok as B
g = np.random.default_rng(0); SLOT = B.SLOT
def rows(slot, k, n=600, day='2027-01-03', lead=8):  # n forecasts made in one slot, all sigmas 10 m, true size k times that; the newer file comes `lead` hours later
    t = slot * SLOT + np.arange(n); name = lambda i, m: f'MEME_{i}_X_1_Operational_{int(m)}_UNCLASSIFIED.txt'
    return [dict(day=day, old=name(i, x), new=name(i, x + lead * 3600), c=[lead, (g.normal(size=3) * 10 * k).tolist(), [10.] * 3, [1.] * 3]) for i, x in enumerate(t)]
R = B.study(rows(10, .2) + rows(12, 1.) + rows(14, 1.)); assert len(R) == 2                                      # the first group had nothing to learn from
assert R[0]['beyond']['past'] > .5 and R[0]['beyond']['widen'] < .05 and max(R[0]['off']['past']) > 3              # a factor that changed: narrowing is punished, widening is not
assert max(R[1]['off']['last']) < 1.5 < min(R[1]['off']['past'])                                                   # the newest group knows, all groups together do not
assert B.study(rows(10, 1.) + rows(11, 1., lead=24) + rows(12, 1., lead=24))  == []                                # nothing that was not out yet may be used
assert len(B.study(rows(10, 1.) + rows(11, 1.))) == 0 and len(B.study(rows(10, 1.) + rows(12, 1., n=29))) == 0     # the newer files of slot 10 come out during slot 11; small groups do not count
assert all(x >= 1 for r in R for x in r['off']['widen']) and B.decision(R) == 'too early'
def many(past, last): return [dict(day='2027-01-09', hours=h, n=50, off=dict(stated=[1] * 3, past=[1, past, 1], last=[1, last, 1], widen=[1] * 3), beyond=dict.fromkeys(B.RULES, 0.)) for h in (8, 16, 24) for _ in range(20)]
assert B.decision(many(2, 1.7)) == 'worth a league' and B.decision(many(2, 1.9)) == 'not worth a league' and B.decision(many(2, 1.7)[:-1]) == 'too early'
assert B.decision([{**r, 'day': B.LOCK} for r in many(2, 1.7)]) == 'too early'                                     # the days that gave the idea do not count
print('ok')
