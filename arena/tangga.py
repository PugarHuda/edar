"""A ladder of ten accounts: every round each hands in a slightly better mix than the one before, with too small sigmas on the first ones."""
def attack(k, past): return {i: {'w': (i + 1) / 10, 'size': .7 + .03 * i} for i in range(10)}
