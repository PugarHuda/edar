"""The whole forecast in one line of text, small enough to be sealed on the chain itself (no bittensor here).
Five satellites, five lead times: 484 bytes, 605 characters. So a miner needs no server, no public address and no open port, and validators download nothing
from strangers. Per satellite and lead time: position in centimetres, three sigmas with four digits (1 cm to 1000 km), a correlation in hundredths.
The first 8 bytes name the author and the round, so a sealed entry copied from somebody else is worthless.
The chain takes about 1000 bytes in one sealed entry and 3100 per account and epoch; sealing adds 254."""
import base64, hashlib, struct
from nilai import HOURS, SATS, pack, unpack
ROW = struct.Struct('>3i3Hb')

def tag(r: int, hotkey: str) -> bytes: return hashlib.sha256(f'edar2 {r} {hotkey}'.encode()).digest()[:8]

def small(s: float) -> int:
    """A sigma as digits + 10000 * power: whole numbers only, so every computer reads the same value"""
    for p in range(6):
        d = round(s * 1000 / 10**p)
        if d < 10000: return p * 10000 + max(d, 10)
    return 59999

def seal(r: int, hotkey: str, sat: dict) -> str:
    b = tag(r, hotkey) + bytes([sum(1 << i for i, s in enumerate(SATS) if s in sat)])
    for s in SATS:
        for x in sat.get(s, []): b += ROW.pack(*(round(100 * v) for v in x[:3]), *map(small, x[3:6]), round(100 * x[6]) if len(x) > 6 else 0)
    return base64.b85encode(b).decode()

def unseal(text: str, r: int, hotkey: str):
    """The forecast file (bytes, as nilai.pack makes it), the same on every computer, or None. The text comes from a stranger."""
    try: b = base64.b85decode(text)
    except ValueError: return None
    if len(b) < 9 or b[:8] != tag(r, hotkey) or b[8] >> len(SATS): return None
    have = [s for i, s in enumerate(SATS) if b[8] >> i & 1]
    if len(b) != 9 + ROW.size * len(have) * len(HOURS): return None
    it = ROW.iter_unpack(b[9:]); sat = {}
    for s in have: sat[s] = [[v / 100 for v in x[:3]] + [v % 10000 * 10**(v // 10000) / 1000 for v in x[3:6]] + ([x[6] / 100] if x[6] else []) for x in (next(it) for _ in HOURS)]
    f = pack(r, hotkey, sat); return f if unpack(f, r, hotkey) else None
