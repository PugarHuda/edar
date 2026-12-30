"""The GPS report card against another judge: orbits of ESA instead of the IGS, five days. python gps_esa.py   (log in bukti-gps.txt)"""
import gzip,datetime as dt; import gps as G,langit as L,numpy as np
from concurrent.futures import ThreadPoolExecutor
g=lambda u:G.sp3(gzip.decompress(L.get(u)).decode())
def one(d):
    w=lambda x:(x-dt.datetime(1980,1,6)).days//7; n=d+dt.timedelta(1)
    F=g(f'{G.URL}{w(d)}/IGS0OPSULT_{d:%Y%j}0000_02D_15M_ORB.SP3.gz'); I=g(f'{G.URL}{w(n)}/IGS0OPSRAP_{n:%Y%j}0000_01D_15M_ORB.SP3.gz'); E=g(f'http://navigation-office.esa.int/products/gnss-products/{w(n)}/ESA0OPSRAP_{n:%Y%j}0000_01D_05M_ORB.SP3.gz')
    k=[k for k in I if k in E]; return d.date(),'IGS',[x[5] for x in G.judge(F,I)],'ESA',[x[5] for x in G.judge(F,E)],'IGS-ESA apart mm',round(float(np.median([np.linalg.norm(I[a][0]-E[a][0]) for a in k])),1)
with ThreadPoolExecutor(3) as ex: print(*ex.map(one,[dt.datetime(2026,12,x) for x in (18,21,24,26,27)]),sep='\n')
