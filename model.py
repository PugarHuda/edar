"""Prediksi orbit: gaya lengkap (gravitasi, Bulan/Matahari, pasut padat, relativitas, SRP, drag) + suai kuadrat terkecil
pada busur terakhir. Lintasan diselesaikan sekaligus (kolokasi Cowell simetris, sistem pita), linier terhadap parameter."""
import os,numpy as np
from scipy.linalg import solve_banded
from scipy.interpolate import CubicSpline
Z=dict(np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','tabel.npz')))
Z2=dict(np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','tabel2.npz'))); 
GM,RE,WE=3.986004415e14,6378136.46,7.292115146706979e-5
GMS,GML,CL=1.32712440018e20,4.902800066e12,299792458.
H=60.; J=5; DEG=80; HZ=2880  # menit ke depan
_e=Z['eop']; _u=_e[:,3].copy(); EOP=CubicSpline(_e[:,0],np.c_[_e[:,1:3],_u]); XYS=CubicSpline(Z['h'],Z['xys']); SUN=CubicSpline(Z['h'],Z['sun']); MOON=CubicSpline(Z['h'],Z['moon'])
def rot(t):
    """R(t): GCRS -> ITRF"""
    d=t/86400; px,py,du=EOP(d).T; X,Y,s=XYS(d).T
    tu=61041.0-51544.5+d+du/86400; era=2*np.pi*((0.7790572732640+0.00273781191135448*tu+tu%1)%1)
    a=1/(1+np.sqrt(1-X*X-Y*Y)); o=np.zeros_like(X)
    M=np.array([[1-a*X*X,-a*X*Y,-X],[-a*X*Y,1-a*Y*Y,-Y],[X,Y,1-a*(X*X+Y*Y)]])  # Q^T
    c,sn=np.cos(era-s),np.sin(era-s); R=np.array([[c,sn,o],[-sn,c,o],[o,o,o+1]])
    k=np.pi/648000; px=px*k; py=py*k; W=np.array([[o+1,o,px],[o,o+1,-py],[-px,py,o+1]])
    return np.einsum('ijn,jkn,kln->nil',W,R,M)
def doodson(t):
    """argumen tau,s,h,p,N',ps (rad)"""
    d=t/86400; T=(61041.0-51544.5+d+69.184/86400)/36525; k=np.pi/180
    l=134.96340251+477198.8675605*T; lp=357.52910918+35999.0502911*T; F=93.27209062+483202.0174577*T
    Dd=297.85019547+445267.1114469*T; O=125.04455501-1934.1362619*T; S=F+O
    tu=61041.0-51544.5+d+EOP(d)[:,2]/86400; era=360*((0.7790572732640+0.00273781191135448*tu+tu%1)%1); g=era+(4612.156534*T+1.3915817*T*T)/3600
    return k*np.stack([g+180-S,S,S-Dd,S-l,-O,S-Dd-lp],1)
def _koef(L,t=None,s=None):
    """koefisien; dg waktu: medan pada epos + pasut padat (IERS 2010), pasut kutub, pasut laut FES2004 sbg larik (n,)"""
    if t is None: return Z['C'][:L+1,:L+1].copy(),Z['S'][:L+1,:L+1].copy()
    e=Z2['ep']; q=(np.mean(t)/86400-e[0])/(e[1]-e[0]); i=int(np.clip(q,0,len(e)-2)); q-=i
    C,S=[((1-q)*Z2[k][i,:L+1,:L+1]+q*Z2[k][i+1,:L+1,:L+1]).astype(object) for k in 'CS']
    def tambah(n,m,c,s): C[n,m]=C[n,m]+c; S[n,m]=S[n,m]+s
    for b,gm in((s.sun,GMS),(s.moon,GML)):
        r=np.einsum('nij,nj->ni',s.R,b); D=np.linalg.norm(r,axis=1); u=r[:,2]/D; c=np.sqrt(1-u*u); em=(r[:,0]-1j*r[:,1])/D/c
        P={(2,0):np.sqrt(5)*(1.5*u*u-.5),(2,1):np.sqrt(15)*u*c,(2,2):np.sqrt(15)/2*c*c,(3,0):np.sqrt(7)*(2.5*u**3-1.5*u),
           (3,1):np.sqrt(7/6)*1.5*c*(5*u*u-1),(3,2):np.sqrt(7/60)*15*u*c*c,(3,3):np.sqrt(7/360)*15*c**3}
        K={(2,0):.3019,(2,1):.2983-.00144j,(2,2):.30102-.0013j,(3,0):.093,(3,1):.093,(3,2):.093,(3,3):.094}
        for (n,m),p in P.items():
            z=K[n,m]/(2*n+1)*gm/GM*(RE/D)**(n+1)*p*em**m; tambah(n,m,z.real,-z.imag)
        for m,k in((0,-.00089),(1,-.0008),(2,-.00057)):
            z=k/5*gm/GM*(RE/D)**3*P[2,m]*em**m; tambah(4,m,z.real,-z.imag)
    A=doodson(t); k0,k1=Z2['k0'],Z2['k1']
    th=A@k1[:,:6].T; tambah(2,1,1e-12*(np.sin(th)@k1[:,6]+np.cos(th)@k1[:,7]),1e-12*(np.cos(th)@k1[:,6]-np.sin(th)@k1[:,7]))
    th=A@k0[:,:6].T; tambah(2,0,1e-12*(np.cos(th)@k0[:,6]-np.sin(th)@k0[:,7]),0.)
    d=t/86400; px,py,_=EOP(d).T; y=26+d/365.25; m1=px-(55+1.677*y)/1e3; m2=-(py-(320.5+3.46*y)/1e3)
    tambah(2,1,-1.333e-9*(m1+.0115*m2)-2.1778e-10*(m1-.01724*m2),-1.333e-9*(m2-.0115*m1)-1.7232e-10*(m2-.03365*m1))
    if LAUT:
        th=A@Z2['fes_d'].T; co,si=np.cos(th),np.sin(th); f=Z2['fes']
        for n in range(2,LAUT+1):
            for m in range(n+1):
                cp,sp,cm,sm=f[:,:,n,m].T; tambah(n,m,co@(cp+cm)+si@(sp+sm),co@(sp-sm)-si@(cp-cm))
    return C,S
LAUT=30
def grav(r,C,S,mulai=2):
    """percepatan harmonik bola ternormalisasi (Cunningham, V/W ternormalisasi) untuk banyak titik; r (n,3) ITRF"""
    L=len(C)-1; x,y,z=r.T; q=RE/(x*x+y*y+z*z); x0,y0,z0,r0=x*q,y*q,z*q,RE*q
    ax=np.zeros_like(x); ay=ax.copy(); az=ax.copy(); N=L+1
    def kol(m,Vm,Wm):
        V=[None]*(N+2); W=[None]*(N+2); V[m],W[m]=Vm,Wm
        for n in range(m+1,N+1):
            a=np.sqrt((2*n+1)*(2*n-1)/((n-m)*(n+m))); V[n]=a*z0*V[n-1]; W[n]=a*z0*W[n-1]
            if n>m+1:
                b=np.sqrt((2*n+1)*(n+m-1)*(n-m-1)/((2*n-3)*(n+m)*(n-m)))*r0; V[n]-=b*V[n-2]; W[n]-=b*W[n-2]
        return V,W
    Vm=np.sqrt(RE*q); Wm=np.zeros_like(Vm); A=kol(0,Vm,Wm); P=None
    for m in range(L+1):
        f=np.sqrt((2*m+3)/(2*m+2)*(2 if m==0 else 1)); Vn=f*(x0*Vm-y0*Wm); Wn=f*(x0*Wm+y0*Vm); B=kol(m+1,Vn,Wn)
        for n in range(max(m,mulai),L+1):
            c,s=C[n,m],S[n,m]; g=np.sqrt((2*n+1)/(2*n+3))
            V1,W1=B[0][n+1],B[1][n+1]
            if m==0:
                k=g*np.sqrt((n+1)*(n+2)/2)*c; ax-=k*V1; ay-=k*W1
            else:
                k=.5*g*np.sqrt((n+m+1)*(n+m+2)); ax-=k*(c*V1+s*W1); ay-=k*(c*W1-s*V1)
                k=.5*g*np.sqrt((n-m+1)*(n-m+2)*(2 if m==1 else 1)); V0,W0=P[0][n+1],P[1][n+1]
                ax+=k*(c*V0+s*W0); ay+=k*(-c*W0+s*V0)
            k=g*np.sqrt((n-m+1)*(n+m+1)); az-=k*(c*A[0][n+1]+s*A[1][n+1])
        P,A=A,B; Vm,Wm=Vn,Wn
    return np.stack([ax,ay,az],1)*(GM/RE**2)
def _beta(o):
    k=np.arange(len(o)); return np.linalg.solve(np.array(o,float)[None]**k[:,None],(1+(-1.)**k)/((k+1)*(k+2)))
def operator(n):
    """indeks & bobot kuadratur beda-kedua untuk simpul 1..n-2"""
    i=np.arange(1,n-1); s=np.clip(i-J,0,n-2*J-1); K=s[:,None]+np.arange(2*J+1); B=np.empty(K.shape); c={}
    for a in range(len(i)):
        w=i[a]-s[a]
        if w not in c: c[w]=_beta(np.arange(2*J+1)-w)
        B[a]=c[w]
    return K,B
norm=lambda a:np.linalg.norm(a,axis=1,keepdims=True)
def ketiga(r,b,gm):
    d=b-r; return gm*(d/norm(d)**3-b/norm(b)**3)
class Model:
    def __init__(s,t):
        s.t=t; s.R=rot(t); d=t/86400+69.184/86400; s.sun,s.moon=SUN(d),MOON(d); s.K,s.B=operator(len(t)); s.C,s.S=_koef(DEG,t,s)
        s.siap()
    def siap(s): pass
    def kec(s,x): return np.gradient(x,H,axis=0,edge_order=2)
    def gaya(s,x):
        """percepatan tetap dan turunan terhadap parameter gaya (n,3,p)"""
        a,F=s.gaya_xv(x,s.kec(x)); h=getattr(s,'h',None)
        return a,F if h is None else np.concatenate([F[:,:,:1]*h[:,None,:],F[:,:,1:]],2)
    def gaya_xv(s,x,v):
        rb=np.einsum('nij,nj->ni',s.R,x); a=np.einsum('nji,nj->ni',s.R,grav(rb,s.C,s.S,2))
        R=norm(x); a+=-GM*x/R**3+ketiga(x,s.sun,GMS)+ketiga(x,s.moon,GML)
        a+=GM/CL**2/R**3*((4*GM/R-(v*v).sum(1,keepdims=True))*x+4*(x*v).sum(1,keepdims=True)*v)
        return a,s.param(x,v,rb)
    def param(s,x,v,rb):
        er=x/norm(x); W=np.cross(x,v); W/=norm(W); T=np.cross(W,er); w=np.array([0,0,WE]); vr=v-np.cross(w,x)
        h=norm(rb)-6378137.*(1-1/298.257*(er[:,2:]**2)); rho=np.exp(-(h-700e3)/9e4)
        S=s.sun-x; es=S/norm(S); c=(x*es).sum(1,keepdims=True); sh=~((c<0)&(norm(x-c*es)<RE))
        nd=np.cross([0,0,1.],W); nd/=norm(nd); cu=(er*nd).sum(1,keepdims=True); su=(er*np.cross(W,nd)).sum(1,keepdims=True)
        # drag, SRP, 1-cpr sepanjang lintasan & tegak lurus bidang; skala 1e-8 m/s2
        return 1e-8*np.stack([-rho*vr*norm(vr)/5.6e7,-1.0*sh*es,T*cu,T*su,W*cu,W*su],2)
    def selesai(s,xk,extra=None):
        """linierkan di xk: kembalikan x0 (n,3) & turunan (n,3,6+p)"""
        n=len(xk); a,F=s.gaya(xk); p=F.shape[2]; R=norm(xk)[:,:,None]; u=xk[:,:,None]
        G=-GM/R**3*np.eye(3)+3*GM/R**5*u*u.transpose(0,2,1)
        z=xk[:,2,None,None]; ez=np.array([[0],[0],[1.]]); uT=u.transpose(0,2,1)  # gradien J2
        G+=-1.5*1.08262668e-3*GM*RE**2/R**5*((1-5*z*z/R**2)*np.eye(3)+(35*z*z/R**4-5/R**2)*u*uT-10*z/R**2*(u*ez.T+ez*uT)+2*ez*ez.T)
        rhs=np.zeros((n,3,7+p)); h2=H*H
        Q=np.concatenate([a[:,:,None],F],2); BQ=np.zeros((n-2,3,1+p))
        for j in range(2*J+1): BQ+=s.B[:,j,None,None]*Q[s.K[:,j]]
        rhs[2:,:,0]=h2*BQ[:,:,0]-((xk[2:]-xk[1:-1])-(xk[1:-1]-xk[:-2])); rhs[2:,:,7:]=h2*BQ[:,:,1:]
        if extra is not None: rhs=np.concatenate([rhs,extra],2)
        rhs[0,:,1:4]=rhs[1,:,1:4]=np.eye(3); rhs[1,:,4:7]=np.eye(3)  # posisi awal, selisih awal (kecepatan*H)
        # baris (i+1) = persamaan simpul i: pita bawah 3*(2J), atas 3*(2J)
        kl=ku=3*2*J+2; Ab=np.zeros((kl+ku+1,3*n)); f=np.arange(3)
        for q in range(2): Ab[ku,3*q+f]=1
        i=np.arange(1,n-1)
        for o,w in((1,1.),(0,-2.),(-1,1.)):
            for c in f: r_=3*(i+1)+c; k_=3*(i+o)+c; Ab[ku+r_-k_,k_]+=w
        for j in range(2*J+1):
            for c in f:
                for e in f: r_=3*(i+1)+c; k_=3*s.K[:,j]+e; Ab[ku+r_-k_,k_]-=h2*s.B[:,j]*G[s.K[:,j],c,e]
        y=solve_banded((kl,ku),Ab,rhs.reshape(3*n,-1),overwrite_ab=True,overwrite_b=True,check_finite=False).reshape(n,3,-1)
        return xk+y[:,:,0],y[:,:,1:]
BUSUR=3.; LANGKAH=180  # hari; menit antar simpul drag
SIG=1.                  # m, galat amatan efektif (berkorelasi)
MU,SMU=.65,.3; SD,TAU=.12,10.; SDM,LM=.1,4.  # drag (1e-8 m/s2): rata-rata, simpangannya, Gauss-Markov + Matern-3/2 (hari)
EMP0=np.array([7.,0,0,0,0]); EMPS=np.array([1.,1,1,1,1])
def _bobot(o): return np.linalg.solve(np.asarray(o,float)[None]**np.arange(len(o))[:,None],1/np.arange(1.,len(o)+1))
SV=np.array([1e-4,2e-5,6e-5])  # m/s, ketelitian loncatan kecepatan terukur (radial, sepanjang, silang)
def awal(t,x,m):
    """tebakan awal di ITRF: data + rambatan J2 (RK4 20 detik) untuk masa depan"""
    def f(y):
        r=y[:3]; v=y[3:]; R=np.sqrt(r@r); k=1.5*1.08262668e-3*GM*RE**2/R**5; z=5*r[2]**2/R**2
        a=-GM*r/R**3-k*r*np.array([1-z,1-z,3-z]); a[0]+=WE*WE*r[0]+2*WE*v[1]; a[1]+=WE*WE*r[1]-2*WE*v[0]; return np.concatenate([v,a])
    y=x[-1].copy(); h=20.; o=[]
    for i in range(HZ*3):
        a=f(y); b=f(y+h/2*a); c=f(y+h/2*b); d=f(y+h*c); y=y+h/6*(a+2*b+2*c+d)
        if i%3==2: o.append(y[:3])
    return np.r_[x[-m:,:3],o]
def manuver(M,X,V,m):
    """loncatan kecepatan dari selisih kecepatan terukur vs integral gaya: [(indeks selang, bobot, basis RTN (3,3), dv RTN)]"""
    a,F=M.gaya_xv(X,V); a=a+F[:,:,0]*MU+F[:,:,1]*EMP0[0]; n=np.arange(m-1); I=np.zeros((m-1,3))
    def isi(j,o): I[j]=sum(b*a[j+q] for q,b in zip(o,_bobot(o)))
    isi(n[J:-J],np.arange(-J,J+2))
    for q in range(J): isi(n[q:q+1],np.arange(6)-min(q,2)); isi(n[-1-q:][:1],np.arange(6)-4+min(q,2))  # tepi: 6 titik satu sisi
    r=V[1:m]-V[:m-1]-H*I; X=X[:m-1]; V=V[:m-1]; er=X/norm(X); W=np.cross(X,V); W/=norm(W); E=np.stack([er,np.cross(W,er),W],2)
    z=np.einsum('ni,nik->nk',r,E); j=np.where((np.abs(z)>np.maximum(8*np.median(np.abs(z),0),2e-4)).any(1))[0]
    if len(j)==0: return []
    return [(n[g[0]:g[-1]+1],np.linalg.norm(z[g[0]:g[-1]+1],axis=1),E[g[0]],z[g[0]:g[-1]+1].sum(0)) for g in np.split(j,np.where(np.diff(j)>5)[0]+1)]
def hat(n,step):
    i=np.arange(n)[:,None]-n+HZ+1; k=np.arange(-int(np.ceil((n-HZ-1)/step)),HZ//step+1)*step; return np.maximum(0,1-np.abs(i-k)/step),k/1440.
def kov(k): h=np.abs(k[:,None]-k); u=3**.5*h/LM; return SMU**2+SD**2*np.exp(-h/TAU)+SDM**2*(1+u)*np.exp(-u)
def tebak(t,x,sat,T):
    c=np.where(np.diff(t)!=60)[0]; m=min(int(BUSUR*1440),len(t)-1-c[-1] if len(c) else len(t)); n=m+HZ  # hanya ekor tanpa celah
    g=t[-1]+60.*np.arange(-m+1,HZ+1); M=Model(g); w=np.array([0,0,WE])
    xk=np.einsum('nji,nj->ni',M.R,awal(t,x,m)); obs=xk[:m].copy(); V=np.einsum('nji,nj->ni',M.R[:m],x[-m:,3:]+np.cross(w,x[-m:,:3]))
    man=manuver(M,xk,np.r_[V,M.kec(xk)[m:]],m)
    if sat[:2]!='S1': man=[q for q in man if np.linalg.norm(q[3])>1e-3]  # derau kecepatan GFZ 0,2-0,6 mm/s
    ex=np.zeros((n,3,6*len(man)))
    for k,(i,b,E,_) in enumerate(man):
        b=b/b.sum(); f=np.arange(3)
        for q,c in zip(i,b):  # selang q..q+1: baris (simpul+1); loncatan kecepatan di tengah & loncatan posisi
            for e in f:
                ex[q+1,:,6*k+e]+=c*H/2*E[:,e]; ex[q+1,:,6*k+3+e]+=c*E[:,e]
                if q+2<n: ex[q+2,:,6*k+e]+=c*H/2*E[:,e]; ex[q+2,:,6*k+3+e]-=c*E[:,e]
    h,kn=hat(n,LANGKAH); M.h=h; nd=len(kn)
    mu=np.r_[np.zeros(6),np.full(nd,MU),EMP0,*[np.r_[j[3],0,0,0] for j in man]]; Ck=kov(kn); P=np.zeros((len(mu),)*2); a=slice(6,6+nd)
    P[a,a]=np.linalg.inv(Ck+1e-6*np.eye(nd)); d=np.arange(6+nd,len(mu)); P[d,d]=np.r_[1/EMPS**2,*[1/np.r_[SV,np.full(3,.02+20*np.linalg.norm(j[3]))]**2 for j in man]]
    for it in range(4):
        x0,D=M.selesai(xk,ex if len(man) else None); A=D[:m].reshape(3*m,-1); b=(obs-x0[:m]).ravel()
        N=A.T@A/SIG**2+P; r=A.T@b/SIG**2+P@mu; s=1/np.sqrt(np.diag(N)); q=s*np.linalg.solve(N*s[:,None]*s,s*r)
        xn=x0+D@q; dx=np.abs(xn-xk).max(); xk=xn
        if dx<.05: break
    tebak.info=dict(q=q,it=it,dx=dx,res=np.sqrt(((xk[:m]-obs)**2).sum(1).mean()),drag=q[a],kn=kn,emp=q[6+nd:11+nd],man=man)
    return np.einsum('nij,nj->ni',M.R,xk)[m:]
if __name__=='__main__':  # periksa: gradien numerik potensial derajat rendah & satu ronde
    C,S=_koef(4); r=np.array([[4e6,3e6,5e6]]); from math import atan2
    def U(r):
        R=np.linalg.norm(r); s=r[2]/R; l=atan2(r[1],r[0]); c2=1-s*s
        P={(2,0):np.sqrt(5)*(1.5*s*s-.5),(2,1):np.sqrt(15)*s*np.sqrt(c2),(2,2):np.sqrt(15)/2*c2,(3,1):np.sqrt(7/6)*1.5*np.sqrt(c2)*(5*s*s-1)}
        return GM/R*sum((RE/R)**n*p*(C[n,m]*np.cos(m*l)+S[n,m]*np.sin(m*l)) for (n,m),p in P.items())
    C2,S2=C*0,S*0
    for k in((2,0),(2,1),(2,2),(3,1)): C2[k],S2[k]=C[k],S[k]
    num=[(U(r[0]+d)-U(r[0]-d))/20 for d in 10*np.eye(3)]; assert np.allclose(num,grav(r,C2,S2)[0],atol=1e-8); print('ok grav')
