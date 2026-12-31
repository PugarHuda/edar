"""What should a missed round cost?  python absen.py   (seconds; log in bukti-absen.txt)
Until 31 December 2026 a missed round scored -1. One power cut at a deadline then cost an honest miner most of its pay for the next two weeks, because one outlier hides the proof.
Now a missed round counts as 0.25 worse than the free model, and who is missing in the newest round is not paid in that round. Handing in the free model was always possible, so skipping
opens no new door. First table: our better model over all stretches of 24 rounds in November and December. Second: skipping as an attack, with a foresight no miner has."""
import json, random
import numpy as np
import janji, jujur, nilai as N, serangan as A
def play(w, miss=(), low=None):
    """low: the old rule, a missed round is handed in as this score"""
    B = N.Board()
    for i, (m, y) in enumerate(w): B.add(i, ({'m': {l: low for l in N.LANES}} if low is not None else {}) if i in miss else {'m': m}, {'m': ''}, None, y)
    return [B.pay(l).get('m', 0) for l in N.LANES]

if __name__ == '__main__':
    half = {s: [[x / 2 for x in r] for r in v] for s, v in N.REF.items()}; S = [janji.season('kalibrasi', [], half), janji.season('buta', jujur.backtest('kalibrasi.jsonl'), json.load(open('data/sigma_model.json')))]
    W = [o[i:i + 24] for o in S for i in range(len(o) - 23)]; print(f"share of the pot after 24 rounds{'':12}old rule: position honesty   new rule: position honesty")
    for k in (0, 1, 2, 4):
        g = random.Random(1); M = [(w, set(g.sample(range(23), k))) for w in W for _ in range(6 if k else 1)]
        a, b = (np.mean([play(w, m, low) for w, m in M], axis=0) for low in (-1., None)); print(f"{f'{k} of them missed':44}{a[0]:18.2f} {a[1]:7.2f} {b[0]:19.2f} {b[1]:7.2f}")
    a, b = (np.mean([play(o[i:i + 25], {24}, low) for o in S for i in range(len(o) - 24)], axis=0) for low in (-1., None)); print(f"{'stopped one round ago':44}{a[0]:18.2f} {a[1]:7.2f} {b[0]:19.2f} {b[1]:7.2f}")
    print(f"\none season of December, pay on average{'':25}position honesty"); D = [t for t in A.ROUNDS]; low = {}
    for w in (1., .5):
        s, f = A.miner(w), A.miner(A.FREE); bad = {k for k, t in enumerate(D) if A.DATA[t] and s(k, t)['posisi'] < f(k, t)['posisi']}
        def mix(k, t, s=s, f=f, bad=bad): return (f if k in bad else s)(k, t)
        for name, p in (('always there', s), ('skips every round in which it would lose', A.miner(w, skip=lambda k: k in bad)), ('hands in the free model in those rounds', mix)):
            q = A.season({'x': p}).get('x', [0, 0]); print(f"{f'model {w:.1f}: {name}':64}{q[0]:7.2f} {q[1]:7.2f}")
