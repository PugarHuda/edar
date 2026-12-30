"""Demo page: python halaman.py -> halaman.html (one file, works offline). Reads data/tabrakan.json and data/buta.jsonl."""
import json, pathlib
import numpy as np
from nilai import HOURS
D = pathlib.Path(__file__).parent
R = [json.loads(l) for l in open(D/'data/buta.jsonl')]
def med(n, g, i): e = [np.linalg.norm(r[n][i]) for r in R if r['sat'][:2] == g and n in r and r[n][i]]; return round(float(np.median(e)), 1) if e else None
def wins(g): both = [(np.linalg.norm(a), np.linalg.norm(b)) for r in R if 'resmi' in r and r['sat'][:2] == g for a, b in zip(r['serius'], r['resmi']) if a and b]; return [int(sum(a < b for a, b in both)), len(both)]
data = dict(scan=json.loads((D/'data/tabrakan.json').read_text()), hours=HOURS, error={g: {n: [med(n, g, i) for i in range(5)] for n in ('serius', 'awal', 'resmi')} for g in ('GF', 'S1', 'TS')}, wins={g: wins(g) for g in ('GF', 'TS')})
(D/'halaman.html').write_text((D/'data/halaman.tpl').read_text(encoding='utf-8').replace('/*DATA*/null', json.dumps(data).replace('</', '<\\/')), encoding='utf-8'); print(D/'halaman.html', data['wins'], data['error']['GF'])
