"""Edar's rules. No chain, no network: forecasts and true positions go in, pay comes out.

A forecast gives, for every satellite and lead time, a position and how sure the miner is of it (sigma radial, along,
across), and if it likes how much the errors up and along the track belong together (a correlation). Two lanes look at the same forecast:
  posisi  how close the position is
  yakin   how honest the sigmas are: log score of the true position. Collision warnings live or die by this number.
Both are measured against REF, the typical error of the free starter model, in nats (0.69 = error halved)."""
import json, math
from dataclasses import dataclass, field

SATS = ['S1C', 'S1D', 'GF1', 'GF2', 'TSX']
HOURS = [1, 3, 6, 12, 24]
LANES = ['posisi', 'yakin']
MAX_BYTES = 16384
CLIP = {'posisi': (-2., 3.), 'yakin': (-2., 3.)}   # one lucky or terrible moment cannot decide a round
MISS = .25                                          # a missed round counts as this much worse than the yardstick; see absen.py
WINDOW = 28                                         # rounds that count (two weeks at two a day)
MIN_N = 6                                           # rounds needed at least
# Student t for n = 2, 3, ... 28 rounds at 1 - 0.01/7. A lead may be proven over any number of newest rounds, from MIN_N up to all: several chances to be
# lucky. Split by 7 they stay under 1% together (0.97% at 28 rounds); see hoki.py
T99 = dict(enumerate([222.815, 18.668, 9.042, 6.52, 5.436, 4.848, 4.483, 4.235, 4.056, 3.922, 3.817, 3.733, 3.664, 3.607,
                      3.559, 3.517, 3.481, 3.45, 3.422, 3.398, 3.376, 3.356, 3.338, 3.322, 3.307, 3.293, 3.281], 2))
FULL = math.log(2)                                  # proven improvement that earns the whole emission
TAKE = .1                                           # proven lead (10% less error) that takes over the whole share of the best
# REF[sat][hour] = one-sigma error of the starter model in metres (radial, along, across); see kalibrasi.py
REF = json.load(open(__file__.replace('nilai.py', 'data/ref.json')))

def pack(r: int, hotkey: str, sat: dict) -> bytes:
    return json.dumps({'edar': 1, 'round': r, 'hotkey': hotkey, 'sat': sat}, separators=(',', ':')).encode()

def unpack(b: bytes, r: int, hotkey: str):
    """The forecast {sat: [[x, y, z, s_radial, s_along, s_across(, correlation radial-along)] per hour]} or None. The bytes come from a stranger."""
    try:
        if len(b) > MAX_BYTES: return None
        d = json.loads(b)
        if d['edar'] != 1 or d['round'] != r or d['hotkey'] != hotkey: return None   # a copied file names its real author
        out = {}
        for s in SATS:
            if s not in d['sat']: continue
            v = [[float(x) for x in row] for row in d['sat'][s]]
            if len(v) != len(HOURS) or any(len(x) not in (6, 7) or not all(map(math.isfinite, x)) or max(map(abs, x)) > 1e8 or min(x[3:6]) < .01 or abs(sum(x[6:])) > .99 for x in v): return None
            out[s] = v
        return out or None
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError, OverflowError): return None

def rtn(state, p) -> list:
    """Error of p along the radial, along-track and cross-track directions of the true state (Earth-fixed)."""
    r, w = state[:3], 7.292115e-5; v = [state[3] - w * r[1], state[4] + w * r[0], state[5]]; d = [a - b for a, b in zip(p, r)]
    cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    unit = lambda a: [x / math.sqrt(sum(y * y for y in a)) for x in a]
    R = unit(r); C = unit(cross(r, v)); A = cross(C, R); return [sum(x * y for x, y in zip(d, a)) for a in (R, A, C)]

def item(e, sig, ref) -> dict:
    size = lambda a: math.sqrt(sum(x * x for x in a)) + .1                              # 0.1 m: accuracy of the truth
    pos = math.log(size(ref) / size(e) / 1.4826)                                        # REF is a sigma; the median error is that much smaller
    # half of the misfit is what an honest sigma costs on average, so REF used as sigma scores about 0
    c = sig[3] if len(sig) > 3 else 0.; x, y, z = (a / s for a, s in zip(e, sig)); miss = min((x * x - 2 * c * x * y + y * y) / (1 - c * c) + z * z, 3e6)
    yak = (sum(math.log(b / s) for s, b in zip(sig, ref)) + 1.5 - .5 * miss - .5 * math.log(1 - c * c)) / 3
    return {l: min(max(v, CLIP[l][0]), CLIP[l][1]) for l, v in zip(LANES, (pos, yak))}

def score(forecast, truth: dict, free=None):
    """{lane: score} of one round. truth[sat][i] = state or None (no data, or the engine ran). None = nothing to judge. A file that cannot be read has nothing in it.
    free: the forecast of the free model. A satellite that is left out counts like a missed round: MISS worse than the free model on that satellite, so
    handing in the free model is always better. Where the free model had no data either, nobody is judged."""
    items = [(s, i) for s in SATS for i in range(len(HOURS)) if truth[s][i] is not None and (free is None or s in free)]
    if not items: return None
    one = lambda f, s, i: item(rtn(truth[s][i], f[s][i][:3]), f[s][i][3:], REF[s][i])
    def out(s):                                         # rounded, because computers differ by about 1e-7
        q = [one(free, s, i) for x, i in items if x == s] if free else [dict.fromkeys(LANES, 0.)]; return {l: round(sum(x[l] for x in q) / len(q), 3) - MISS for l in LANES}
    low = {s: out(s) for s in {s for s, _ in items} - set(forecast or {})}
    q = [low[s] if s in low else one(forecast, s, i) for s, i in items]
    return {l: round(sum(x[l] for x in q) / len(q), 6) for l in LANES}

@dataclass
class Board:
    since: dict = field(default_factory=dict)       # hotkey -> [first round, block of registration and lottery ticket]; seniority
    rounds: list = field(default_factory=list)      # [round, {hotkey: [score per lane]}, [yardstick per lane]], oldest first

    def add(self, r: int, scores: dict, tickets: dict, owner=None, base=None):
        """scores: {hotkey: {lane: x}} of everybody who handed in a valid forecast. An empty round still counts as a miss.
        base {lane: x}: what the free starter model scored, the yardstick on days that are easier than REF; every validator computes
        it itself. Simulations let a player `owner` hand it in instead. Miners
        have to beat both, so a bad yardstick cannot lower the bar, and a missing one means REF (score 0)."""
        base = base or scores.get(owner); base = [base[l] for l in LANES] if base else [0.] * len(LANES); scores = {h: s for h, s in scores.items() if h != owner}
        self.rounds = (self.rounds + [[r, {h: [s[l] for l in LANES] for h, s in sorted(scores.items())}, base]])[-WINDOW:]
        for h in scores: self.since.setdefault(h, [r, tickets[h]])
        seen = {h for _, s, _ in self.rounds for h in s}; self.since = {h: v for h, v in sorted(self.since.items()) if h in seen}

    def lead(self, h: str, best, k: int) -> float:
        """How much better h is than `best` (None: than REF and than the yardstick, the
        smaller of the two): the part that is certain at 99%, over the newest rounds since h joined, as many of them as suit h best.
        So nobody gains by starting the same forecast again on a better day: the older account has all the choices of the younger one."""
        # anybody can hand in the free model, so a miss a little below it opens no new door, and one power cut does not wipe out two weeks of proof
        val = lambda h, s, b: s[h][k] if h in s else b[k] - MISS
        def sure(bar):
            d = [val(h, s, b) - bar(s, b) for r, s, b in self.rounds if r >= self.since[h][0]]
            def low(d): n = len(d); m = sum(d) / n; return m - T99[n] * math.sqrt(sum((x - m)**2 for x in d) / (n - 1) / n)
            return max((low(d[i:]) for i in range(len(d) - MIN_N + 1)), default=0.)
        return sure(lambda s, b: val(best, s, b)) if best else min(sure(lambda s, b: 0.), sure(lambda s, b: b[k]))

    def ladder(self, lane: str) -> list:
        """[(hotkey, proven gain)]. In order of seniority everybody is compared with the best so far (at first: the yardstick). Only
        the certain part of an improvement counts, so luck and copies earn nothing."""
        k = LANES.index(lane); best = None; out = []
        for h in sorted(self.since, key=lambda h: (*self.since[h], h)):
            if (g := self.lead(h, best, k)) > .01: out.append((h, g)); best = h
        return out

    def pay(self, lane: str) -> dict:
        """Shares of the emission; what is missing to 1 is burned. The best proven lead over the yardstick fills the pot, so weak miners
        ahead in the queue cannot shrink it. Half of the pot goes to every proven step in proportion, half to the best miner
        of today. That half moves over gradually: a newcomer has it in full once it is TAKE better. Who was not there in the newest round is not paid."""
        L = self.ladder(lane); t = sum(g for _, g in L); pot = min(1., max((self.lead(h, None, LANES.index(lane)) for h, _ in L), default=0.) / FULL); best = {}
        for h, g in L: f = min(1., g / TAKE) if best else 1.; best = {k: x * (1 - f) for k, x in best.items()}; best[h] = f
        return {h: float(pot * (g / t + best[h]) / 2) for h, g in L if h in self.rounds[-1][1]}
