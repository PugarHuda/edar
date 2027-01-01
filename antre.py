"""Do more accounts help when several miners start in the same round?  python antre.py   (seconds; log in bukti-antre.txt)
Until 31 December 2026 a lottery ordered the accounts that start in the same round, one ticket per account. An owner with four accounts then held four tickets. Found by Loophole (testnet 770), which read the code.
Now the account that registered first on the chain goes first. One honest miner and one owner hand in the same good forecast from the first round on; December errors, both mechanisms together."""
import nilai as N, serangan as A

def owner_part(n, honest, noise=0.):
    """The owner's part of all pay when the honest miner stands at place `honest` in the queue of n + 1 accounts"""
    q = [f'x{i}' for i in range(n)]; q.insert(honest, 'good'); B = N.Board(); pay = {'x': 0., 'good': 0.}
    P = {h: A.miner(noise=noise if h != 'good' else 0., seed=i) for i, h in enumerate(q)}
    for k, t in enumerate(t for t in A.ROUNDS if A.DATA[t]):
        B.add(k, {h: p(k, t) for h, p in P.items()}, {h: f'{i:02d}' for i, h in enumerate(q)}, None, A.miner(A.FREE)(k, t))
        for l in N.LANES:
            for h, x in B.pay(l).items(): pay['good' if h == 'good' else 'x'] += x
    return pay['x'] / sum(pay.values())

if __name__ == '__main__':
    for noise in (0., .02):
        print(f"{'the same forecast' if not noise else 'a little noise added'}\n{'accounts of the owner':24}lottery (old)   registered after the honest miner   registered before")
        for n in (1, 2, 4, 8):
            p = [owner_part(n, i, noise) for i in range(n + 1)]; print(f'{n:<24}{sum(p) / len(p):13.0%}{p[0]:36.0%}{p[-1]:20.0%}')
