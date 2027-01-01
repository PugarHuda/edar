// Run: node test_periksa.js
const assert = require('assert'), P = require('./periksa.js'), fs = require('fs'); let seed = 1; const u = () => (seed = seed * 16807 % 2147483647) / 2147483647, g = () => Math.sqrt(-2 * Math.log(u())) * Math.cos(2 * Math.PI * u())
assert.equal(P.T('2026-12-23T08:15:00'), P.T('2026-357T08:15:00')); assert(isNaN(P.T('x')))
const n = 1.1e-3, orb = t => { const a = n * t, i = 1.2, r = 6870, c = Math.cos(a), s = Math.sin(a); return [r * c, r * s * Math.cos(i), r * s * Math.sin(i), -r * n * s, r * n * c * Math.cos(i), r * n * c * Math.sin(i)] }
const iso = t => new Date(Date.UTC(2026, 11, 23) + t * 1000).toISOString().slice(0, 19)
function file(id, off, cov, frame = 'GCRF', cf = 'RTN') { // off: [radial, along, across] in metres; cov: 3x3 in km²
  let o = `CCSDS_OEM_VERS = 2.0\nMETA_START\nOBJECT_ID = ${id}\nREF_FRAME = ${frame}\nTIME_SYSTEM = UTC\nMETA_STOP\n`
  for (let t = 0; t <= 5400; t += 60) { const s = orb(t), A = P.rtn(s, 'GCRF'); o += iso(t) + ' ' + s.map((x, i) => (i < 3 ? x + A.reduce((q, a, k) => q + a[i] * off[k] / 1000, 0) : x).toFixed(9)).join(' ') + '\n' }
  if (cov) { const c = cov(P.rtn(orb(3630), 'GCRF')); o += `COVARIANCE_START\nEPOCH = ${iso(3630)}\nCOV_REF_FRAME = ${cf}\n${c[0][0]}\n${c[1][0]} ${c[1][1]}\n${c[2][0]} ${c[2][1]} ${c[2][2]}\n0 0 0 1\n0 0 0 0 1\n0 0 0 0 0 1\nCOVARIANCE_STOP\n` } return o }
const S = [5, 80, 3], diag = () => S.map((s, i) => S.map((_, j) => i === j ? (s / 1000) ** 2 : 0)), truth = P.parse('truth', file('A', [0, 0, 0]))
// known error, covariance between the grid points; also when it is given along x, y, z instead of along the orbit
const turned = A => [0, 1, 2].map(i => [0, 1, 2].map(j => A.reduce((q, a, k) => q + a[i] * a[j] * (S[k] / 1000) ** 2, 0)))
for (const [c, f] of [[diag, 'RTN'], [turned, 'GCRF']]) { const r = P.compare(P.parse('f', file('A', [1, -20, 7], c, 'GCRF', f)), truth).rows; assert.equal(r.length, 1); [1, -20, 7].forEach((x, k) => { assert(Math.abs(r[0].e[k] - x) < .01, r[0].e); assert(Math.abs(r[0].s[k] - S[k]) < .01) }) }
// sigma along track 4 times too wide, across 2 times too narrow
const F = []; for (let i = 0; i < 300; i++) F.push(...P.parse('f' + i, file('A', [5 * g(), 20 * g(), 6 * g()], diag))); const s = P.summary(P.compare(F, truth).rows)[0]; assert.equal(s.files, 300); [1, .25, 2].forEach((x, k) => assert(Math.abs(s.ratio[k] / x - 1) < .2, s.ratio))
// what cannot be judged is said, not guessed
assert(/another frame/.test(P.compare(P.parse('f', file('A', S, diag, 'ITRF2020')), truth).notes[0])); assert(/No reference/.test(P.compare(P.parse('f', file('B', S, diag)), truth).notes[0])); assert(/no uncertainty/.test(P.compare(P.parse('f', file('A', S)), truth).notes[0])); assert(/not supported/.test(P.compare(P.parse('f', file('A', S, diag, 'GCRF', 'TNW')), truth).notes[0])); assert.throws(() => P.parse('x', 'hello'))
assert.equal(P.compare(P.parse('f', file('A', S, diag).replace('META_STOP', 'START_TIME = 2026-12-22T22:00:00\nMETA_STOP')), truth).rows[0].h, 3 + 30 / 3600)   // hours count from START_TIME
// what a wrong sigma costs: the same numbers as the formula in biaya_salah.py (true size 100 m, bukti-biaya.txt)
const Q = k => Array.from({ length: 1500 }, (_, i) => ({ file: 'f' + i, e: [100 * g(), 100 * g(), 100 * g()], s: [100 * k, 100 * k, 100 * k] })), W = k => P.cost(Q(k), { other: 0 }), H = W(1)
assert(Math.abs(W(1 / 3).missed - .435) < .03, W(1 / 3)); assert(H.missed < .015, H); assert(Math.abs(W(3).moves / H.moves - 5.3) < .3, [W(3), H])
assert(Math.abs(P.cost(Q(1 / 3), { other: 0, fix: [3, 3, 3] }).moves / H.moves - 1) < .01)
assert.deepEqual(P.cost(Q(300), { other: 0 }), { moves: 0, missed: 1 })                    // so unsure that no pass ever looks dangerous
// the badge names the worst of the three directions, says who checked, and does not exist for a handful of files
const row = (files, ...ratio) => ({ from: 6, to: 12, files, ratio }), B = P.badge(row(24, 1.1, .4, 1.05), '2026-12-31'); assert(B.includes('0.40 times') && B.includes('24 files') && B.includes('checked by its owner') && B.includes('2026-12-31'), B)
assert(P.badge(row(24, 1.1, 1.3, 2.8), 'x').includes('2.80 times')); assert.equal(P.badge(row(19, 1, 1, 1), 'x'), ''); assert(!/<script|onload/.test(B))
// repair: the file is widened where it was too narrow and never narrowed, in the frame of the orbit and in that of the file; correlations and velocity stay a covariance
{ const C6 = [[25, 200, 1, .1, .2, 0], [200, 6400, 2, .3, .1, 0], [1, 2, 9, 0, 0, .1], [.1, .3, 0, .04, .001, 0], [.2, .1, 0, .001, .01, 0], [0, 0, .1, 0, 0, .02]].map(r => r.map(x => x / 1e6)), b = [{ from: 0, to: 2, files: 30, ratio: [1, 1, 1] }, { from: 2, to: 6, files: 40, ratio: [.5, 3, 2] }]
  const low = C => C.map((r, i) => r.slice(0, i + 1).map(x => x.toExponential(12)).join(' ')).join('\n'), A = P.rtn(orb(3630), 'GCRF'), t6 = C => C.map((_, i) => C.map((_, j) => { let s = 0; for (let k = 0; k < 6; k++) for (let l = 0; l < 6; l++) if ((i < 3) === (k < 3) && (j < 3) === (l < 3)) s += A[k % 3][i % 3] * C[k][l] * A[l % 3][j % 3]; return s }))
  const mk = (C, cf) => file('A', [1, 2, 3], diag).replace(/COV_REF_FRAME[^]*?COVARIANCE_STOP/, `COV_REF_FRAME = ${cf}\n${low(C)}\nCOVARIANCE_STOP`).replace('META_STOP', 'START_TIME = 2026-12-22T22:00:00\nMETA_STOP')
  const nums = t => t.slice(t.indexOf('COV_REF_FRAME')).split('\n').slice(1, 7).join(' ').split(' ').map(Number), D = [1, 3, 2, 3, 1, 2], want = C6.map((r, i) => r.map((x, j) => x * D[i] * D[j])), lo = C => C.flatMap((r, i) => r.slice(0, i + 1))
  for (const [a, w] of [[mk(C6, 'RTN'), want], [mk(t6(C6), 'GCRF'), t6(want)]]) { const r = P.repair('f', a, b); nums(r).forEach((x, i) => assert(Math.abs(x - lo(w)[i]) < 1e-7, [i, x, lo(w)[i]].join())); assert(r.includes('COMMENT Uncertainty widened')); const s0 = P.compare(P.parse('f', a), truth).rows[0].s, s1 = P.compare(P.parse('f', r), truth).rows[0].s;[1, 3, 2].forEach((f, i) => assert(Math.abs(s1[i] / s0[i] - f) < 1e-5, [f, s1[i] / s0[i]].join())) }
  assert.throws(() => P.repair('f', file('A', S), b), /no uncertainty/); assert.throws(() => P.repair('f', mk(C6, 'TNW'), b), /frame TNW/); assert.throws(() => P.repair('f', mk(C6, 'RTN'), [{ ...b[1], ratio: [.5, .9, 1] }]), /stays as it is/) // never narrower
  const meme = ['created:x', '', '', 'UVW', ...[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].flatMap(i => { const s = orb(60 * i), v = lo(C6).map(x => x.toExponential(10)); return ['202635722' + String(i).padStart(2, '0') + '00.000 ' + s.map(x => x.toFixed(9)).join(' '), v.slice(0, 7).join(' '), v.slice(7, 14).join(' '), v.slice(14).join(' ')] })].join('\n')
  const r = P.repair('MEME_12345_X.txt', meme, [{ ...b[1], from: 0 }]), q = P.parse('MEME_12345_X.txt', r)[0]; assert.equal(q.cov.length, 10); assert(Math.abs(q.cov[9][1][1][1] - want[1][1]) < 1e-12 && Math.abs(q.cov[0][1][0][1] - want[0][1]) < 1e-12); assert.equal(r.split('\n').length, meme.split('\n').length) }
// NASA's test: the same numbers as realisme.py, which is checked against scipy; the whole covariance counts, also its correlation
assert(Math.abs(P.cvm([.2, 1, 2.5, 3, 7]) - -0.01591900410016169) < 1e-9); { const M = [[4, -6, 0], [-6, 25, 0], [0, 0, 9]]; assert(Math.abs(P.weigh(M, [1, 7, -2]) - 5.210069444444445) < 1e-12); assert.equal(P.weigh([[1, 2, 0], [2, 1, 0], [0, 0, 1]], [1, 1, 1]), null) }
const Z = k => Array.from({ length: 600 }, () => (k * g()) ** 2 + (k * g()) ** 2 + (k * g()) ** 2); for (const k of [.4, 1, 2]) { const q = P.nasa(Z(k)); assert(Math.abs(q.scale / k - 1) < .06 && (q.passes > .5) === (k === 1), JSON.stringify([k, q])) } assert.equal(P.nasa([1, 2]), null)
assert(s.nasa.n === 300 && s.nasa.passes < .5, JSON.stringify(s.nasa))
console.log('ok')
