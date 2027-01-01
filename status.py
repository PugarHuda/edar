"""Can the sources of our truth be reached? python status.py -> data/testnet/status.json, one line per change, shown on status.html. Called every hour by our own node."""
import json, pathlib, sys, time, urllib.request
import langit as L
F = pathlib.Path(__file__).parent/'data/testnet/status.json'; URL = dict(esa=L.S3, gfz=L.GFZ)
def up(url) -> bool:
    for i in range(2):                                   # one hiccup is no outage
        try: urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'edar'}), timeout=20).close(); return True
        except OSError: time.sleep(5 * (1 - i))
    return False
def note(log: list, now: str, state: dict) -> list:
    """log: [[time, source, up]], oldest first"""
    last = {s: u for _, s, u in log}; return log + [[now, s, u] for s, u in state.items() if last.get(s) is not u]
if __name__ == '__main__':
    a = json.loads(F.read_text()) if F.exists() else []; b = note(a, time.strftime('%Y-%m-%d %H:%M', time.gmtime()), {s: up(u) for s, u in URL.items()})
    if b != a: F.write_text(json.dumps(b))
    print({s: u for _, s, u in b})
