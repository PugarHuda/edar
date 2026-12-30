"""Which score for honesty? Log score (used) against CRPS (as in Synth, SN50) on the November and December errors: python banding_skor.py
t: how clearly a miner with the same forecast but sigma times 0.33, 0.5, 2 or 3 falls behind. Below 0: lying pays."""
import json, math, numpy as np
from statistics import NormalDist
Phi=NormalDist().cdf; phi=lambda z:math.exp(-z*z/2)/math.sqrt(2*math.pi)
ref=json.load(open('data/ref.json')); sg=json.load(open('data/sigma_model.json')); C=lambda x,s:s*(x/s*(2*Phi(x/s)-1)+2*phi(x/s)-1/math.sqrt(math.pi))
clip=lambda v:min(max(v,-2.),3.)
def log(e,s,b): return clip(sum(math.log(y/x)+.5-.5*min(d*d/x/x,1e6) for d,x,y in zip(e,s,b))/3)
def crps(e,s,b): return clip(sum(1-C(d,x)/(y/math.sqrt(math.pi)) for d,x,y in zip(e,s,b))/3)     # 0 on average for an honest REF
def lcrps(e,s,b): return clip(-sum(math.log((C(d,x)+.02*y)/(y/math.sqrt(math.pi))) for d,x,y in zip(e,s,b))/3)
for name,f in (('Nov','data/kalibrasi.jsonl'),('Dec blind','data/buta.jsonl')):
    R=[json.loads(l) for l in open(f)]; T=sorted({r['t0'] for r in R}); print('==',name,len(T),'rounds')
    def series(fn,k,sig,m=1): return np.array([np.mean(v) if (v:=[fn(r[k][i],[m*x for x in sig[r['sat']][i]],ref[r['sat']][i]) for r in R if r['t0']==t and k in r for i in range(5) if r[k][i]]) else np.nan for t in T])
    for fnn,fn in (('log (now)',log),('CRPS',crps),('log CRPS',lcrps)):
        a=series(fn,'awal',ref); m=series(fn,'serius',sg); ok=~np.isnan(a)&~np.isnan(m); a,m=a[ok],m[ok]
        def t(d): return d.mean()/(d.std(ddof=1)/math.sqrt(len(d)))
        lead=lambda n:min((d:=m[:n]-a[:n]).mean()-2.33*d.std(ddof=1)/math.sqrt(n),(e:=m[:n]).mean()-2.33*e.std(ddof=1)/math.sqrt(n))
        first=next((n for n in range(6,min(28,len(m))+1) if lead(n)>.01),None)
        pen=[f'x{k}: t={t(m-series(fn,"serius",sg,k)[ok]):.1f}' for k in (.33,.5,2,3)]
        print(f'{fnn:10} model {m.mean():.2f} free {a.mean():.2f} | better model proven after {first} rounds, lead at 28: {lead(min(28,len(m))):.2f} | dishonest sigma is caught, {pen}')
