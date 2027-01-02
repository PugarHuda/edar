"""Alarm: are the testnet nodes still at work?  python hidup.py    Runs on GitHub, because a computer that is off cannot say so. A red run sends the owner a mail.
Every 12 hours a round starts, and our node publishes it within about an hour. Red if the newest published round is too old, or if nobody handed in a forecast for it."""
import json, pathlib, sys, time
DRAND, GRACE = 1692803367, 20                            # as in tabrakan.py, written out so that the alarm needs no packages
ROUND, LATE = 12 * 3600, 3 * 3600                        # seconds between two starts; patience with the publisher, which works once an hour

def check(papan: dict, now: float) -> list:
    """What is wrong, in words. papan: data/testnet/papan.json; now: unix seconds"""
    r = max([*papan['waiting'], *(x['round'] for x in papan['rounds'])], default=0); age = now - (DRAND + 3 * (r + GRACE)); out = []
    if age > ROUND + LATE: out.append(f'the newest published round is {r}, {age / 3600:.0f} hours old: no node has published since')
    if papan['entries'].get(str(r)) == 0: out.append(f'nobody handed in a forecast for round {r}')
    return out

if __name__ == '__main__':
    bad = check(json.loads((pathlib.Path(__file__).parent/'data/testnet/papan.json').read_text()), time.time()); print('\n'.join(bad) or 'the nodes are at work'); sys.exit(bool(bad))
