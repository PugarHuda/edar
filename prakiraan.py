"""Would a forecast of the storm make the stated uncertainty more honest than the storm that is already there?  python prakiraan.py   (seconds; log in bukti-prakiraan.txt)
Today the miner widens its sigma by the strongest ap of the last 24 hours (jujur.py). Here NOAA's 3-day forecast of Kp, as it was issued then (two a day, NOAA SWPC archive
at NCEI, data/ap_ramalan.json), is added for the hours up to each lead time. Same rule, same 15, nothing fitted. Score of the honesty mechanism, higher is better.
none: no storm rule | seen: the rule in use | noaa: with the forecast | known: as if the coming ap were known. First without, then with learned sigmas."""
import json
import numpy as np
import jujur as J, langit as L, nilai as N
AP=[0,2,3,4,5,6,7,9,12,15,18,22,27,32,39,48,56,67,80,94,111,132,154,179,207,236,300,400]
k2a=lambda k: AP[round(k*3)]
obs=[(L.sec(d+'T000000')+10800*(i+1),v) for d,x in json.load(open('data/ap.json')).items() for i,v in enumerate(x) if v>=0]
F=sorted((L.sec(k),[(L.sec(d+'T000000')+10800*(i+1),k2a(v)) for i,v in enumerate(q)]) for k,(d,q) in json.load(open('data/ap_ramalan.json')).items())
def known(now):
    o=[(e,v) for e,v in obs if e<=now]; f=[q for t,q in F if t<=now and t>now-86400]; last=max([e for e,_ in o],default=0)
    return o+[(e,v) for e,v in (f[-1] if f else []) if e>last]
def fac(ap,t,h): return max(1.,max((v for e,v in ap if t-86400<e<t+h*3600+10800),default=0.)/15)
def score(D,mode,learn,lanes=False):
    SG = json.load(open('data/sigma_model.json')); H=[dict(sat=r['sat'],t0=r['t0'],e=r['serius']) for r in D if r.get('serius')]; out=[]
    for t in sorted({h['t0'] for h in H}):
        now=t-1800; past=[h for h in H if learn and h['t0']<=t-32*3600]
        if mode=='none': S=J.sigmas(past,now,SG)
        elif mode=='seen': S=J.sigmas(past,now,SG,ap=obs)
        else:
            ap=known(now) if mode=='noaa' else obs
            P=[{**h,'e':[x and [x[0]/(f:=fac(obs,h['t0'],N.HOURS[i])),x[1]/f,x[2]] for i,x in enumerate(h['e'])]} for h in past]
            S=J.sigmas(P,now,SG); S={s:[[g[0]*(f:=fac(ap,t,N.HOURS[i])),g[1]*f,g[2]] for i,g in enumerate(v)] for s,v in S.items()}
        z=[N.item(h['e'][i],S[h['sat']][i],N.REF[h['sat']][i])['yakin'] for h in H if h['t0']==t for i in range(5) if h['e'][i]]
        if z: out.append(np.mean(z))
    return np.mean(out)
rd=lambda f:[json.loads(l) for l in open(f'data/{f}.jsonl')]; R=rd('badai')
print(f"{'':12}"+''.join(f'{m + ' +' * l:>9}' for l in (0,1) for m in('none','seen','noaa','known')))
for n,D in(('Jan, storm',[r for r in R if r['t0']<60*86400]),('Jul, storm',[r for r in R if r['t0']>60*86400]),('Nov, calm',rd('kalibrasi')),('Dec, calm',rd('buta'))):
    print(f'{n:12}'+''.join(f'{score(D,m,l):9.3f}' for l in(0,1) for m in('none','seen','noaa','known')))
