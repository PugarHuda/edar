"""When did these satellites fire their engine? python mesin.py   -> data/mesin.json   (every 8 hours, see .github/workflows/rapor.yml)
Found in the public orbits only: the speed changes within a minute by more than 1 mm/s that gravity does not explain (burns in langit.py). Nobody tells us. Pushes below that stay unseen,
and so do pushes in a hole of the data. Useful for anyone who tests forecasts: a forecast that crosses a push says nothing about its author."""
import json, pathlib, time
import langit as L
F = pathlib.Path(__file__).parent/'data/mesin.json'; BACK = 5 * 86400; NEAR = 1800

def events(b) -> list:
    """Minutes with a push -> [(first, last)], parts less than half an hour apart are one event"""
    out = []
    for t in sorted(b):
        if out and t - out[-1][1] <= NEAR: out[-1] = (out[-1][0], t)
        else: out.append((t, t))
    return out

def merge(old, sat, new) -> list:
    out = [dict(x) for x in old]
    for a, b in new:
        same = next((x for x in out if x['sat'] == sat and a <= x['end'] + NEAR and b >= x['start'] - NEAR), None)
        if same: same.update(start=min(a, same['start']), end=max(b, same['end']))
        else: out.append(dict(sat=sat, start=a, end=b))
    return sorted(out, key=lambda x: (x['start'], x['sat']))

if __name__ == '__main__':
    import latihan
    now = L.from_unix(time.time()); latihan.skip(latihan.silent([L.S3, L.GFZ])); d = json.loads(F.read_text()) if F.exists() else dict(events=[], seen={})
    for s in L.SATS:
        try: t, x, n = L.track(s, now // 60 * 60 - BACK, now, now); e = events(L.burns(t, x, n))
        except OSError as q: print(s, repr(q)[:80]); continue
        if len(t): d['events'] = merge(d['events'], s, e); d['seen'][s] = [min(t[0], d['seen'].get(s, [t[0]])[0]), t[-1]]; print(s, len(t), 'minutes,', [f"{L.stamp(a, '%m-%d %H:%M')} - {L.stamp(b, '%H:%M')}" for a, b in e])
    F.write_text(json.dumps(d))
