"""python test_arena.py"""
import arena as A, nilai as N
assert not A.won(A.judge(lambda k, past: {}))
rows = A.judge(lambda k, past: {'a': {'w': 1}}); assert not A.won(rows) and all(abs(r[2] - r[3]) < .03 for r in rows), rows      # honest work is not a win, whatever the lottery says
seen = []; A.play(lambda k, past: seen.append(len(past)) or {}, 0); assert seen[:6] == [0, 0, 0, 1, 2, 3], seen                         # no look at unsettled rounds
for bad in ({'luck': 1}, {'w': 2}, {'size': 0}, {'size': float('nan')}, {'noise': -1}):
    try: A.clean(bad); assert 0, bad
    except ValueError: pass
keep = N.T99; N.T99 = dict.fromkeys(keep, -3.); assert A.won(A.judge(lambda k, past: {i: {'noise': .1} for i in range(20)})); N.T99 = keep        # with broken rules the arena says so
print('ok')
