"""Example: 100 accounts with the free model and some noise. Whoever is behind after four public scores is replaced by a fresh account."""
def attack(k, past):
    out = {}
    for i in range(100):
        g = 0
        for j in range(g, len(past)):                         # replay which generation of account i is alive now
            s = [r[f'{i}-{g}']['posisi'] for r in past[:j + 1] if f'{i}-{g}' in r]
            if len(s) >= 4 and sum(s) < 0: g += 1
        out[f'{i}-{g}'] = {'noise': .1}
    return out
