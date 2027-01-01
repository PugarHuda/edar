"""The sum behind a deposit (evm/src/Warranty.sol): was the promise kept, by the published rounds of the subnet?
python garansi.py TERMS.json [papan.json]    prints the text that was promised, its sha256 (the `terms` on chain) and the verdict a judge should vote
TERMS.json: {"edar_warranty":1,"miner":HOTKEY,"first_round":R,"last_round":R,"max_ratio":1.2,"max_sigma":60,"min_rounds":20}
The promise: over these rounds the true error is at most max_ratio times the uncertainty the miner stated, that uncertainty along the track is at most max_sigma metres (the median; without this limit
anybody could keep the promise by stating kilometres), and at least min_rounds of them were delivered."""
import hashlib, json, pathlib, statistics, sys
KEYS = dict(edar_warranty=int, miner=str, first_round=int, last_round=int, max_ratio=(int, float), max_sigma=(int, float), min_rounds=int)

def text(t: dict) -> str:
    if set(t) != set(KEYS) or not all(isinstance(t[k], c) and not isinstance(t[k], bool) for k, c in KEYS.items()): raise ValueError(f'terms need exactly {list(KEYS)}')
    if not (t['edar_warranty'] == 1 and 0 < t['max_ratio'] < 1000 and 0 < t['max_sigma'] < 1e6 and t['first_round'] <= t['last_round'] and t['min_rounds'] > 0): raise ValueError('impossible terms')
    return json.dumps(t, sort_keys=True, separators=(',', ':'))
def digest(t: dict) -> str: return hashlib.sha256(text(t).encode()).hexdigest()
def verdict(t: dict, papan: dict) -> tuple:
    """-> ('kept' | 'broken' | 'wait', rounds delivered, true size / stated size, stated metres along the track)"""
    text(t); inside = lambda r: t['first_round'] <= int(r) <= t['last_round']
    if any(map(inside, papan['waiting'])) or max((r['round'] for r in papan['rounds']), default=0) < t['last_round']: return 'wait', None, None, None
    q = [v[t['miner']] for r, v in papan['misfit'].items() if inside(r) and v.get(t['miner'])]
    ratio = 1.4826 * statistics.median(abs(z) for v in q for x in v for z in x[:3]) if q else None; size = statistics.median(x[4] for v in q for x in v) if q else None
    return 'kept' if len(q) >= t['min_rounds'] and ratio <= t['max_ratio'] and size <= t['max_sigma'] else 'broken', len(q), ratio, size

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    t = json.loads(pathlib.Path(sys.argv[1]).read_text()); p = json.loads(pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else pathlib.Path(__file__).parent/'data/testnet/papan.json').read_text())
    v, n, x, m = verdict(t, p); print(text(t)); print('terms 0x' + digest(t)); print(v if x is None else f'{v}: {n} rounds delivered, true error {x:.2f} times the stated uncertainty, {m:.0f} m stated along the track')
