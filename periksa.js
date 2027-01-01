// Is the uncertainty in an orbit file honest? Used by periksa.html; nothing leaves the browser. Test: node test_periksa.js
const T = s => { const m = /^(\d{4})-(?:(\d\d)-(\d\d)|(\d{3}))T(\d\d):(\d\d):(\d\d(?:\.\d+)?)Z?$/.exec(s); if (!m) return NaN
  return (m[4] ? Date.UTC(+m[1], 0, +m[4]) : Date.UTC(+m[1], m[2] - 1, +m[3])) / 1000 + m[5] * 3600 + m[6] * 60 + +m[7] }
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
const unit = a => { const n = Math.sqrt(dot(a, a)); return a.map(x => x / n) }
const median = a => { const s = [...a].sort((x, y) => x - y), n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2 }

function parse(name, text) { // -> [{name, id, frame, time, x: [[t, km x6]], cov: [[t, 3x3 km², frame]], later}]
  const L = text.split(/\r?\n/).map(l => l.trim()); return /^CCSDS_OEM_VERS/m.test(text) ? oem(name, L) : meme(name, L)
}
function oem(name, L) {
  const out = []; let g = null, meta = false, cov = null, e = NaN, f = null, rows = []
  for (const l of L) {
    if (!l || l.startsWith('COMMENT')) continue
    if (l === 'META_START') { g = { name, x: [], cov: [] }; out.push(g); meta = true; continue }
    if (l === 'META_STOP') { meta = false; continue }
    if (l === 'COVARIANCE_START') { cov = true; f = g.frame; rows = []; continue }
    if (l === 'COVARIANCE_STOP') { cov = false; continue }
    const kv = /^(\w+)\s*=\s*(.*)$/.exec(l)
    if (kv && meta) { const k = { OBJECT_ID: 'id', REF_FRAME: 'frame', TIME_SYSTEM: 'time', START_TIME: 'start' }[kv[1]]; if (k) g[k] = kv[2].trim(); continue }
    if (kv && cov) { if (kv[1] === 'EPOCH') { e = T(kv[2].trim()); f = g.frame; rows = [] } else if (kv[1] === 'COV_REF_FRAME') f = kv[2].trim(); continue }
    const w = l.split(/\s+/)
    if (cov) { rows.push(w.map(Number)); if (rows.length === 3) { const [a, b, c] = rows; g.cov.push([e, [[a[0], b[0], c[0]], [b[0], b[1], c[1]], [c[0], c[1], c[2]]], f]) } }
    else if (g && w.length >= 7 && !isNaN(T(w[0]))) g.x.push([T(w[0]), ...w.slice(1, 7).map(Number)])
  }
  if (!out.some(s => s.x.length)) throw Error(`${name}: no positions with velocity found`)
  return out.filter(s => s.x.length).map(s => ({ ...s, t0: T(s.start || '') || s.x[0][0] }))
}
function meme(name, L) { // the files Starlink publishes: a state, then the lower triangle of the covariance (radial, along, across)
  const g = { name, id: (/_(\d{5,6})_/.exec(name) || [])[1] || name, frame: 'MEME', time: 'UTC', x: [], cov: [], later: true }
  for (let i = 0; i + 3 < L.length; i++) {
    const w = L[i].split(/\s+/), m = /^(\d{4})(\d{3})(\d\d)(\d\d)(\d\d\.\d+)$/.exec(w[0]); if (!m || w.length !== 7) continue
    const c = L.slice(i + 1, i + 4).join(' ').split(/\s+/).map(Number), t = T(`${m[1]}-${m[2]}T${m[3]}:${m[4]}:${m[5]}`); if (c.length !== 21) continue
    g.x.push([t, ...w.slice(1).map(Number)]); g.cov.push([t, [[c[0], c[1], c[3]], [c[1], c[2], c[4]], [c[3], c[4], c[5]]], 'RTN'])
  }
  if (!g.x.length) throw Error(`${name}: not a CCSDS OEM text file and not a Starlink ephemeris`)
  return [{ ...g, t0: g.x[0][0] }]
}
function at(x, t, n = 8) { // Lagrange through the n nearest points; null outside the data or in a hole
  if (x.length < n || t < x[0][0] || t > x[x.length - 1][0]) return null
  let lo = 0, hi = x.length - 1; while (hi - lo > 1) { const m = lo + hi >> 1; x[m][0] <= t ? lo = m : hi = m }
  const a = Math.max(0, Math.min(x.length - n, lo - n / 2 + 1)), p = x.slice(a, a + n); if (p[n - 1][0] - p[0][0] > 3600 || x[hi][0] - x[lo][0] > 600) return null
  return [1, 2, 3, 4, 5, 6].map(k => p.reduce((s, q, i) => s + q[k] * p.reduce((l, r, j) => j === i ? l : l * (t - r[0]) / (q[0] - r[0]), 1), 0))
}
const FIXED = /^(ITRF|WGS|EFG|ECEF|GTOD|TDR|GRC)/i
function rtn(s, frame) { const r = s.slice(0, 3), v = s.slice(3), w = 7.292115e-5; if (FIXED.test(frame)) { v[0] -= w * r[1]; v[1] += w * r[0] }
  const R = unit(r), C = unit(cross(r, v)); return [R, cross(C, R), C] }
function compare(F, G) { // -> {rows: [{h, e, s, file}], notes}; F: forecasts, G: what really happened
  const rows = [], notes = new Set(), axes = [0, 1, 2]
  for (const f of F) {
    if (!f.cov.length) { notes.add(`${f.name} states no uncertainty, so it was left out.`); continue }
    const same = G.filter(g => g.id === f.id && g.name !== f.name); if (!same.length) { notes.add(`No reference for ${f.name} (object ${f.id}).`); continue }
    const fit = same.filter(g => g.frame === f.frame && g.time === f.time); if (!fit.length) { notes.add(`${f.name}: the reference uses another frame or time system (${same[0].frame}, ${same[0].time} instead of ${f.frame}, ${f.time}).`); continue }
    for (const [t, P, cf] of f.cov) {
      const cand = fit.filter(g => g.x[0][0] > f.x[0][0] || !g.later).filter(g => !g.later || t - g.x[0][0] < 3600) // a newer forecast is only a reference at its start
      let y = null; for (const g of cand) if (y = at(g.x, t)) break
      const p = at(f.x, t); if (!y || !p) continue
      const A = rtn(y, f.frame), d = axes.map(i => p[i] - y[i]); let M
      if (/^(RTN|RSW|QSW|UVW|RIC)/i.test(cf)) M = P
      else if (cf === f.frame) M = A.map(a => A.map(b => dot(a, P.map(r => dot(r, b)))))
      else { notes.add(`${f.name}: covariance frame ${cf} is not supported.`); break }
      const v = axes.map(i => M[i][i]), e = A.map(a => dot(a, d)); if (!v.every(q => q > 0)) { notes.add(`${f.name}: skipped a covariance that is zero or negative.`); continue }
      rows.push({ h: (t - f.t0) / 3600, e: e.map(x => x * 1000), s: v.map(q => Math.sqrt(q) * 1000), d2: weigh(M, e), file: f.name })
    }
  }
  return { rows, notes: [...notes] }
}
function weigh(M, e) { // squared distance of the error in units of its whole covariance; null if that is not a covariance
  const c = [cross(M[1], M[2]), cross(M[2], M[0]), cross(M[0], M[1])], det = dot(M[0], c[0]), q = det > 0 && M[0][0] * M[1][1] > M[0][1] ** 2 ? dot(e, c.map(r => dot(r, e))) / det : null; return q >= 0 ? q : null
}
const erf = x => { let t = x, s = x; for (let n = 1; n < 200 && Math.abs(t) > 1e-17 * Math.abs(s); n++) { t *= -x * x / n; s += t / (2 * n + 1) } return x > 5 ? 1 : 2 / Math.sqrt(Math.PI) * s }
const chi3 = x => erf(Math.sqrt(x / 2)) - Math.sqrt(2 * x / Math.PI) * Math.exp(-x / 2)
function cvm(d) { const n = d.length, w = [...d].sort((a, b) => a - b).reduce((s, x, i) => s + (chi3(x) - (2 * i + 1) / (2 * n)) ** 2, 1 / (12 * n)); return (w - .4 / n + .6 / n ** 2) * (1 + 1 / n) }
function nasa(d) { // the test of NASA's conjunction assessment handbook, as in realisme.py: share of samples of 50 that fit at 1%
  if (d.length < 20) return null; let seed = 7; const u = () => (seed = seed * 16807 % 2147483647) / 2147483647, q = d.length <= 50 ? [d] : Array.from({ length: 400 }, () => Array.from({ length: 50 }, () => d[Math.floor(u() * d.length)]))
  return { n: d.length, scale: Math.sqrt(d.reduce((a, b) => a + b) / d.length / 3), passes: q.filter(x => cvm(x) < .743).length / q.length }
}
const BINS = [[0, 2], [2, 6], [6, 12], [12, 24.01], [24.01, 72], [72, 1e9]]
function summary(rows) { // ratio = true size of the error / stated size. Every file counts once per bin, however many rows it has.
  return BINS.map(([a, b]) => { const q = rows.filter(r => r.h >= a && r.h < b); if (!q.length) return null
    const by = {}; for (const r of q) (by[r.file] ??= []).push(r)
    const per = f => median(Object.values(by).map(rs => median(rs.map(f))))
    return { from: a, to: b, files: Object.keys(by).length, points: q.length, miss: per(r => Math.sqrt(dot(r.e, r.e))), sigma: [0, 1, 2].map(k => per(r => r.s[k])), ratio: [0, 1, 2].map(k => 1.4826 * per(r => Math.abs(r.e[k] / r.s[k]))), nasa: nasa(Object.values(by).map(rs => rs[rs.length >> 1].d2).filter(x => x != null)) } }).filter(Boolean)
}
function cost(rows, { size = 20, other = 20, limit = 1e-4, fix = [1, 1, 1] } = {}) { // -> {moves per real hit, share of the hits missed}; as in keputusan.py
  // Another satellite, known to `other` metres, crosses from every side, equally likely at every distance. Every file counts the same.
  let seed = 7; const u = () => (seed = seed * 16807 % 2147483647) / 2147483647, by = {}; for (const r of rows) (by[r.file] ??= []).push(r)
  let moves = 0, missed = 0
  for (const q of Object.values(by)) for (const r of q) for (let k = 0; k < 4; k++) {
    const c = Math.cos(k * Math.PI / 4), z = Math.sin(k * Math.PI / 4), s = r.s.map((x, i) => (x * fix[i]) ** 2), w = 1 / q.length / 4
    const v = [s[0], c * c * s[1] + z * z * s[2]].map(x => x + other ** 2 + size ** 2 / 4), e = [r.e[0], c * r.e[1] + z * r.e[2]], S = Math.sqrt(v[0] * v[1]), edge = Math.max(0, 2 * Math.log(size ** 2 / (2 * S * limit)))
    moves += w * S * edge / size ** 2
    for (let j = 0; j < 25; j++) { // passes that would really hit
      const a = size * Math.sqrt(u()), b = 2 * Math.PI * u(), n = other * Math.sqrt(-2 * Math.log(u())), m = 2 * Math.PI * u()
      missed += w / 25 * ((a * Math.cos(b) - e[0] + n * Math.cos(m)) ** 2 / v[0] + (a * Math.sin(b) - e[1] + n * Math.sin(m)) ** 2 / v[1] >= edge) }
  }
  const n = Object.keys(by).length; return { moves: moves / n, missed: Math.min(1, +(missed / n).toFixed(9)) }
}
function repair(name, text, B) { // the same file with every covariance widened by the factors of summary(), per direction; correlations stay, and it stays a covariance
  // Never narrower: on Starlink a factor below 1 did not last. Narrowed that way, up to 53% of the next forecasts missed by more than three sigmas (besok.py)
  // A miss along the track belongs to a speed error up and down, and the other way round, so the speeds get those factors. ponytail: the factor jumps between two rows of the table, interpolate if that ever hurts
  const segs = parse(name, text), eol = /\r\n/.test(text) ? '\r\n' : '\n', L = text.split(/\r?\n/), ax = [0, 1, 2], files = Math.min(...B.map(b => b.files)); let n = 0
  const factor = h => B.reduce((a, b) => { const d = x => Math.max(0, x.from - h, h - x.to); return d(b) < d(a) || h >= b.from && h < b.to ? b : a }).ratio.map(x => Math.max(1, x))
  if (B.every(b => b.ratio.every(x => x <= 1))) throw Error(`${name}: in no direction was the uncertainty too narrow, so the file stays as it is`)
  const put = (I, g, t, cf) => { // I: the lines with the numbers of one covariance
    const v = I.flatMap(i => L[i].trim().split(/\s+/).map(Number)); if (v.length !== 21 || !v.every(isFinite)) throw Error(`${name}: a covariance does not have 21 numbers`)
    const f = factor((t - g.t0) / 3600), q = [f, [f[1], f[0], f[2]]]; let M
    if (/^(RTN|RSW|QSW|UVW|RIC)/i.test(cf)) M = q.map(d => ax.map(i => ax.map(j => i === j ? d[i] : 0)))
    else { const s = cf === g.frame && at(g.x, t); if (!s) throw Error(`${name}: cannot turn a covariance in frame ${cf}`); const A = rtn(s, g.frame); M = q.map(d => ax.map(i => ax.map(j => ax.reduce((z, k) => z + A[k][i] * d[k] * A[k][j], 0)))) }
    const C = (i, j) => i < j ? C(j, i) : v[i * (i + 1) / 2 + j], m = (i, k) => (i < 3) === (k < 3) ? M[+(i > 2)][i % 3][k % 3] : 0, six = [0, 1, 2, 3, 4, 5]
    const w = six.flatMap(i => six.slice(0, i + 1).map(j => six.reduce((z, k) => z + six.reduce((y, l) => y + m(i, k) * C(k, l) * m(j, l), 0), 0))); let a = 0
    for (const i of I) { const c = L[i].trim().split(/\s+/).length; L[i] = w.slice(a, a += c).map(x => x.toExponential(10)).join(' ') } n++
  }
  if (segs[0].later) for (let i = 0; i + 3 < L.length; i++) { const w = L[i].trim().split(/\s+/); if (w.length === 7 && /^\d{13}\./.test(w[0])) { const g = segs[0]; put([i + 1, i + 2, i + 3], g, g.x[n][0], 'RTN'); i += 3 } }
  else { let k = -1, on = false, e, cf, I = [], seg = null; const used = segs.slice()
    for (let i = 0; i < L.length; i++) { const l = L[i].trim(), kv = /^(\w+)\s*=\s*(.*)$/.exec(l)
      if (l === 'COVARIANCE_START') { on = true; seg = used[k]; cf = seg?.frame; I = []; L[i] += `${eol}COMMENT Uncertainty widened with pugarhuda.github.io/edar/periksa.html, factors measured on ${files} or more files` }
      else if (l === 'COVARIANCE_STOP') on = false
      else if (l === 'META_START') k++
      else if (!on || !l || l.startsWith('COMMENT')) continue
      else if (kv) { if (kv[1] === 'EPOCH') { e = T(kv[2].trim()); cf = seg.frame; I = [] } else if (kv[1] === 'COV_REF_FRAME') cf = kv[2].trim() }
      else { I.push(i); if (I.length === 6) { put(I, seg, e, cf); I = [] } } } }
  if (!n) throw Error(`${name} states no uncertainty, so there is nothing to repair.`)
  return L.join(eol)
}
function badge(b, day) { // SVG for the operator's own site. It names the worst direction, and that the owner did the check. '' if there are too few files to say anything
    if (b.files < 20) return ''; const w = b.ratio.reduce((x, y) => Math.abs(Math.log(y)) > Math.abs(Math.log(x)) ? y : x), a = `True orbit error: ${w.toFixed(2)} times the stated one`, c = `worst direction, ${b.from} to ${Math.round(b.to)} h ahead, ${b.files} files, ${day}, checked by its owner with Edar`
    return `<svg xmlns="http://www.w3.org/2000/svg" width="560" height="64" viewBox="0 0 560 64" role="img" aria-label="${a}; ${c}" style="max-width:560px;font-family:Segoe UI,Helvetica,Arial,sans-serif"><rect width="560" height="64" rx="4" fill="#10253a"/><text x="18" y="28" style="font-size:19px;font-weight:600;fill:#fff">${a}</text><text x="18" y="49" style="font-size:13px;fill:#c4d3df">${c}</text></svg>` }
if (typeof module !== 'undefined') module.exports = { T, cvm, weigh, nasa, parse, at, rtn, compare, summary, cost, repair, badge, BINS }
