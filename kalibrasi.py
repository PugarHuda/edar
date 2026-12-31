"""Backtest under real publication times: starter model, better model and the official GFZ prediction. -> data/kalibrasi.jsonl"""
import json,sys,warnings,numpy as np
from concurrent.futures import ProcessPoolExecutor as P
import hasil, langit as L,ramal,model,model_awal
warnings.filterwarnings('ignore')
def rtn(y,p):
    r,v=y[:3],y[3:]+np.cross(L.W,y[:3]); R=r/np.linalg.norm(r); N=np.cross(r,v); N/=np.linalg.norm(N); return (np.array([R,np.cross(N,R),N])@(p-r)).round(3).tolist()
def satu(a):
    sat,t0=a; now=t0-600; o=dict(sat=sat,t0=t0)
    try:
        y=L.truth(sat,t0,ramal.TARGETS,t0+3*86400); o['burn']=[v is None for v in y]
        for n,m in(('awal',model_awal),('serius',model)):
            p,o['umur']=ramal.positions(sat,now,t0,m); o[n]=[None if v is None else rtn(v,q) for v,q in zip(y,p)]
        if sat in L.DIR: o['berkas'],p=hasil.newest(sat,now)[1],np.array(hasil.official(sat,now,t0)); o['resmi']=[None if v is None else rtn(v,q) for v,q in zip(y,p)]
    except Exception as e: o['galat']=repr(e)[:200]
    return o
if __name__=='__main__':
    # `buta`: blind test. Models, REF and sigmas were frozen before anything from this period was scored.
    PICK=[a for a in sys.argv if a in L.SATS] or L.SATS; buta='buta' in sys.argv; A=[(s,L.sec('20261202T030000' if buta else '20261116T030000')+43200*i) for i in range(38 if buta else 32) for s in L.SATS if s in PICK]
    with P(2 if len(PICK)==1 else 4) as ex,open('data/buta.jsonl' if buta else 'data/kalibrasi.jsonl','w') as f:
        for r in ex.map(satu,A): f.write(json.dumps(r)+'\n'); f.flush()
