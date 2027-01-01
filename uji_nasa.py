"""Our collision chance against NASA's, on 53 real collision warnings; and what a wrong uncertainty would have done to them.
python uji_nasa.py   (downloads the warnings from NASA, about 20 s; log in bukti-cara.txt)
The warnings (CDM files with the full uncertainty of both objects) are the test set of NASA's Conjunction Assessment Risk Analysis team (CARA),
github.com/nasa/CARA_Analysis_Tools. NASA chose them to test methods, hard cases included, so the shares below say nothing about how often this happens in general."""
import io, re, sys, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import tabrakan
URL = 'https://raw.githubusercontent.com/nasa/CARA_Analysis_Tools/4d1d54e69f8c425084c6b9dba0ff76ed9201badd/DataFiles/PcTestCaseCDMs/'; LIMIT = 1e-4

def get(name):
    with urllib.request.urlopen(urllib.request.Request(URL + name, headers={'User-Agent': 'edar'}), timeout=40) as r: return r.read(8 << 20)

def sheet(b) -> list:
    """Rows of the first sheet of an .xlsx as {column letter: text}, without another library."""
    z = zipfile.ZipFile(io.BytesIO(b)); txt = lambda s: ''.join(re.findall(r'<t[^>]*>([^<]*)</t>', s)); S = [txt(x) for x in re.findall(r'<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode(), re.S)]; out = []
    for r in re.findall(r'<row .*?</row>', z.read('xl/worksheets/sheet1.xml').decode(), re.S):
        out.append({c: S[int(v)] if 't="s"' in a else v for c, a, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)>\s*<v>([^<]*)</v>', r)})
    return out

def warning(text):
    """(miss vector, relative velocity, covariance) in metres, inertial, from a CDM"""
    o = []
    for p in text.split('OBJECT  ')[1:]:
        v = {k: float(x) for k, x in re.findall(r'^(\w+) *= *([-+\d.eE]+) *(?:\[|$)', p, re.M) if k in ('X', 'Y', 'Z', 'X_DOT', 'Y_DOT', 'Z_DOT', 'CR_R', 'CT_R', 'CT_T', 'CN_R', 'CN_T', 'CN_N')}
        s = 1e3 * np.array([v[k] for k in ('X', 'Y', 'Z', 'X_DOT', 'Y_DOT', 'Z_DOT')]); F = tabrakan.frame(s[None])[0]; C = np.array([[v['CR_R'], v['CT_R'], v['CN_R']], [v['CT_R'], v['CT_T'], v['CN_T']], [v['CN_R'], v['CN_T'], v['CN_N']]]); o.append((s, F.T @ C @ F))
    (a, A), (b, B) = o; return b[:3] - a[:3], b[3:] - a[3:], A + B

if __name__ == '__main__':
    R = sheet(get('CARA_PcMethod_Test_Conjunctions.xlsx')); h = {v: k for k, v in R[0].items()}; R = R[1:]; col = lambda r, n: r[h[n]]
    with ThreadPoolExecutor(8) as ex: W = [warning(b.decode()) for b in ex.map(lambda r: get(col(r, 'Conjunction_ID') + '.cdm'), R)]
    size = [float(col(r, 'HBR_m')) for r in R]; nasa = np.array([float(col(r, 'Pc2D')) for r in R]); P = lambda k: np.array([tabrakan.chance(d, v, C * k * k, s) for (d, v, C), s in zip(W, size)]); us = P(1)
    q = np.abs(us - nasa) / np.maximum(nasa, 1e-300); big = nasa > 1e-7; print(len(R), 'real warnings.', big.sum(), 'with a chance above 1 in 10 million: largest difference', f'{100 * q[big].max():.2f}%, median {100 * np.median(q[big]):.4f}%')
    print('same side of the limit of 1 in 10,000 as NASA:', int(((us > LIMIT) == (nasa > LIMIT)).sum()), 'of', len(R)); high = us > LIMIT
    print('\nstated / real uncertainty   of', high.sum(), 'above the limit, gone   of', (~high).sum(), 'below the limit, now above')
    for k in (1 / 3, 1 / 2, 2, 3): p = P(k); print(f'{k:12.2f} {int((high & (p <= LIMIT)).sum()):30d} {int((~high & (p > LIMIT)).sum()):32d}')
    sys.exit(int(q[big].max() > .02))
