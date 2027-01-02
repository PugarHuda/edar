// The pay rules of Edar once more, in another language, so that a mistake in one program shows in the other. Used by ronde.html; nilai.py is what the validators run.
// Test: python test_skor.py
const SATS = ['S1C', 'S1D', 'GF1', 'GF2', 'TSX'], LANES = ['posisi', 'yakin'], MISS = .25, WINDOW = 28, MIN_N = 6, FULL = Math.log(2), TAKE = .1, LOW = -2, HIGH = 3
const T99 = [222.815, 18.668, 9.042, 6.52, 5.436, 4.848, 4.483, 4.235, 4.056, 3.922, 3.817, 3.733, 3.664, 3.607, 3.559, 3.517, 3.481, 3.45, 3.422, 3.398, 3.376, 3.356, 3.338, 3.322, 3.307, 3.293, 3.281] // after n = 2, 3, ... rounds
const REF = {S1C: [[0.085, 1.045, 0.117], [0.08, 1.417, 0.17], [0.099, 1.953, 0.185], [0.139, 5.638, 0.141], [0.261, 12.725, 0.554]], S1D: [[0.085, 1.045, 0.117], [0.08, 1.417, 0.17], [0.099, 1.953, 0.185], [0.139, 5.638, 0.141], [0.261, 12.725, 0.554]], GF1: [[0.437, 8.555, 0.256], [0.517, 15.131, 0.383], [0.608, 24.424, 0.375], [1.029, 52.814, 0.355], [2.083, 161.574, 0.676]], GF2: [[0.437, 8.555, 0.256], [0.517, 15.131, 0.383], [0.608, 24.424, 0.375], [1.029, 52.814, 0.355], [2.083, 161.574, 0.676]], TSX: [[0.222, 2.635, 0.179], [0.375, 5.297, 0.236], [0.34, 9.601, 0.437], [0.574, 26.504, 0.52], [1.236, 83.063, 0.313]]}
const sum = a => a.reduce((x, y) => x + y, 0), lanes = f => Object.fromEntries(LANES.map(l => [l, f(l)])), round = (x, n) => Number(x.toFixed(n))
const X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], one = a => a.map(x => x / Math.hypot(...a))

function unpack(text, r, hotkey) { // {sat: rows} or null; the text comes from a stranger
  try {
    if (new TextEncoder().encode(text).length > 16384) return null
    const d = JSON.parse(text); if (d.edar !== 1 || d.round !== r || d.hotkey !== hotkey) return null
    const out = {}
    for (const s of SATS) {
      const v = d.sat[s]; if (v === undefined) continue
      const ok = x => Array.isArray(x) && (x.length === 6 || x.length === 7) && x.every(y => typeof y === 'number' && Math.abs(y) <= 1e8) && Math.min(...x.slice(3, 6)) >= .01 && Math.abs(x[6] || 0) <= .99
      if (!Array.isArray(v) || v.length !== 5 || !v.every(ok)) return null
      out[s] = v
    }
    return Object.keys(out).length ? out : null
  } catch { return null }
}
function error(state, p) { // up, along, across, seen from the true state
  const r = state.slice(0, 3), w = 7.292115e-5, v = [state[3] - w * r[1], state[4] + w * r[0], state[5]], U = one(r), C = one(X(r, v)), A = X(C, U)
  return [U, A, C].map(a => sum(a.map((x, i) => x * (p[i] - r[i]))))
}
function item(e, sig, ref) {
  const size = a => Math.hypot(...a) + .1, c = sig[3] || 0, [x, y, z] = e.map((a, i) => a / sig[i]), miss = Math.min((x * x - 2 * c * x * y + y * y) / (1 - c * c) + z * z, 3e6), clip = v => Math.min(Math.max(v, LOW), HIGH)
  return { posisi: clip(Math.log(size(ref) / size(e) / 1.4826)), yakin: clip((sum(ref.map((b, i) => Math.log(b / sig[i]))) + 1.5 - .5 * miss - .5 * Math.log(1 - c * c)) / 3) }
}
function score(f, truth, free) { // {lane: score} or null when there is nothing to judge
  const all = SATS.flatMap(s => truth[s].map((x, i) => [s, i, x])).filter(([s, , x]) => x && (!free || free[s])); if (!all.length) return null
  const of = (g, [s, i, x]) => item(error(x, g[s][i]), g[s][i].slice(3), REF[s][i]), low = {}
  for (const s of new Set(all.map(a => a[0]))) { const q = free ? all.filter(a => a[0] === s).map(a => of(free, a)) : null; low[s] = lanes(l => (q ? round(sum(q.map(x => x[l])) / q.length, 3) : 0) - MISS) }
  const q = all.map(a => f && f[a[0]] ? of(f, a) : low[a[0]]); return lanes(l => round(sum(q.map(x => x[l])) / q.length, 6))
}
function pay(since, rounds) { // {lane: {hotkey: share}}; since: hotkey -> [first round, place]; rounds: [round, {hotkey: scores}, yardstick]
  rounds = rounds.slice(-WINDOW)
  return Object.fromEntries(LANES.map((l, k) => {
    const val = (h, [, s, b]) => h in s ? s[h][k] : b[k] - MISS
    const lead = (h, best) => { const sure = bar => { let d = rounds.filter(q => q[0] >= since[h][0]).map(q => val(h, q) - bar(q)), top = d.length < MIN_N ? 0 : -Infinity
      for (; d.length >= MIN_N; d = d.slice(1)) { const n = d.length, m = sum(d) / n; top = Math.max(top, m - T99[n - 2] * Math.sqrt(sum(d.map(x => (x - m) ** 2)) / (n - 1) / n)) } return top }
      return best ? sure(q => val(best, q)) : Math.min(sure(() => 0), sure(q => q[2][k])) }
    const cmp = (a, b) => a < b ? -1 : a > b ? 1 : 0, line = Object.keys(since).sort((a, b) => since[a][0] - since[b][0] || cmp(since[a][1], since[b][1]) || cmp(a, b)), L = []; let best = null
    for (const h of line) { const g = lead(h, best); if (g > .01) { L.push([h, g]); best = h } }
    const t = sum(L.map(x => x[1])), pot = Math.min(1, Math.max(0, ...L.map(([h]) => lead(h, null))) / FULL), top = {}
    for (const [h, g] of L) { const f = Object.keys(top).length ? Math.min(1, g / TAKE) : 1; for (const o in top) top[o] *= 1 - f; top[h] = f }
    return [l, Object.fromEntries(L.filter(([h]) => rounds.length && h in rounds[rounds.length - 1][1]).map(([h, g]) => [h, pot * (g / t + top[h]) / 2]))]
  }))
}
if (typeof module !== 'undefined') module.exports = { unpack, error, item, score, pay, SATS, LANES }
