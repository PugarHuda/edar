"""Rebuilds data/tabel.npz and data/tabel2.npz (gravity, Earth rotation, Sun, Moon, tides). Needs pyerfa.
Put these public files in data/unduh/ first:
  g.gfc        EIGEN-6C4                    http://icgem.gfz-potsdam.de/tom_longtime
  grgs.gfc     EIGEN-GRGS.RL04.MEAN-FIELD   same page
  finals.all   finals2000A.all              https://datacenter.iers.org/data/9/finals2000A.all
  fes.dat      fes2004_Cnm-Snm.dat          https://iers-conventions.obspm.fr/content/chapter6/additional_info/tidemodels/
  t65a.txt, t65b.txt  IERS 2010 tables 6.5a and 6.5b, as in the Orekit sources (assets/org/orekit/IERS-conventions/2010)
The time span is set below: ep, h and the limits of E are days since 2026-01-01."""
import numpy as np, erfa, os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data'); L=120
C=np.zeros((L+1,L+1)); S=C.copy()
for l in open(D+'/unduh/g.gfc',encoding='latin1'):
    p=l.split()
    if len(p)>4 and p[0]=='gfc':
        n,m=int(p[1]),int(p[2])
        if n>L: continue
        C[n,m],S[n,m]=[float(q.replace('D','e').replace('d','e')) for q in p[3:5]]
C[0,0]=1; M0=61041.  # MJD 2026-01-01
E=[]
for l in open(D+'/unduh/finals.all'):
    try: E.append((float(l[7:15])-M0,float(l[18:27]),float(l[37:46]),float(l[58:68])))
    except ValueError: pass
E=np.array(E); E=E[(E[:,0]>=-5)&(E[:,0]<430)]
h=np.arange(-2,425,.125); tt=h+(37+32.184)/86400
J=2400000.5+M0
X,Y,s=erfa.xys06a(J,tt); m=erfa.moon98(J,tt); pb=erfa.epv00(J,tt)[0]
AU=149597870700.; b=erfa.bp06(J,tt)
moon=m['p']*AU  # moon98 sudah GCRS
np.savez_compressed(D+'/tabel.npz',C=C,S=S,eop=E,h=h,xys=np.c_[X,Y,s],sun=-pb['p']*AU,moon=moon)
print(E[[0,-1]],len(h),moon[0],pb['p'][0],C[2,0],C[2,1],S[2,1])
# ---- tabel2.npz (serius.py): medan berubah waktu EIGEN-GRGS.RL04 + pasut laut FES2004 + koreksi pasut padat IERS 2010
import datetime as dt
U=D+'/unduh/'; ep=np.arange(270.,426,15)  # hari sejak 2026-01-01
Cg=np.zeros((len(ep),L+1,L+1)); Sg=Cg.copy(); yr=(ep+(dt.date(2026,1,1)-dt.date(2019,2,14)).days-.7)/365.25
for l in open(U+'grgs.gfc',encoding='latin1'):
    p=l.split()
    if len(p)<5 or p[0] not in('gfc','gfct','trnd','acos','asin'): continue
    if p[0]!='gfc' and not any(q.startswith('2050') for q in p): continue
    n,m=int(p[1]),int(p[2])
    if n>L: continue
    f=1 if p[0] in('gfc','gfct') else yr*0+yr if p[0]=='trnd' else None
    if f is None:
        w=2*np.pi*(ep+(dt.date(2026,1,1)-dt.date(1950,1,1)).days)/365.25/float(p[-1]); f=np.cos(w) if p[0]=='acos' else np.sin(w)
    Cg[:,n,m]+=float(p[3])*f; Sg[:,n,m]+=float(p[4])*f
Cg[:,0,0]=1; print('nol',[(n,m) for n in range(2,L+1) for m in range(n+1) if Cg[0,n,m]==0][:5],Cg[0,2,0],Cg[0,2,1],Sg[0,2,1],Cg[0,3,0])
doo=lambda s:[int(c)-(5 if i else 0) for i,c in enumerate(s.replace(',','').replace('.','').zfill(6))]
LT=40; nama=[];F=[]
for l in open(U+'fes.dat'):
    p=l.split()
    if len(p)!=8 or '.' not in p[0] or not p[0][0].isdigit(): continue
    n,m=int(p[2]),int(p[3])
    if p[0] not in nama: nama.append(p[0]); F.append(np.zeros((4,LT+1,LT+1)))
    if n<=LT: F[nama.index(p[0])][:,n,m]=[float(q)*1e-12 for q in p[4:]]
import re
def tab(f,k):  # nomor Doodson + (ip,op)
    o=[]
    for l in open(U+f,encoding='utf8'):
        q=re.search(r'(\d{2,3},\d{3})',l)
        if q: v=l.split(); o.append(doo(q[1])+k(v))
    return np.array(o,float)
A=tab('t65a.txt',lambda v:[float(v[-2]),float(v[-1])]); A=A[A[:,0]==1]
B=tab('t65b.txt',lambda v:[float(v[-3]),float(v[-1])])
np.savez_compressed(D+'/tabel2.npz',ep=ep,C=Cg,S=Sg,fes_d=np.array([doo(n) for n in nama]),fes=np.array(F),k1=A,k0=B)
print(nama,[doo(n) for n in nama][:3],A[A[:,6]>400],B[:3],len(A),len(B))
