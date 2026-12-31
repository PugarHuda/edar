"""Prediksi orbit: gaya lengkap (gravitasi, Bulan/Matahari, pasut padat, relativitas, SRP, drag) + suai kuadrat terkecil
pada busur terakhir. Lintasan diselesaikan sekaligus (kolokasi Cowell simetris, sistem pita), linier terhadap parameter."""
import os,numpy as np
from scipy.linalg import solve_banded
from scipy.interpolate import CubicSpline
Z=dict(np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','tabel.npz')))
GM,RE,WE=3.986004415e14,6378136.46,7.292115146706979e-5
GMS,GML,CL=1.32712440018e20,4.902800066e12,299792458.
H=60.; J=5; DEG=80; BUSUR=2.0; MIN=200; HZ=2880  # menit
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
def _koef(L):
    C,S=Z['C'][:L+1,:L+1].copy(),Z['S'][:L+1,:L+1].copy(); return C,S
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
def pasut(r,b,gm):
    R=norm(r); D=norm(b); u=r/R; v=b/D; c=(u*v).sum(1,keepdims=True); o=0
    for n,k,P,dP in((2,.3019,1.5*c*c-.5,3*c),(3,.093,2.5*c**3-1.5*c,7.5*c*c-1.5)):
        o=o+k*gm/D*(RE/D)**n*(RE/R)**(n+1)/R*(-(n+1)*P*u+dP*(v-c*u))
    return o
class Model:
    def __init__(s,t):
        s.t=t; s.R=rot(t); d=t/86400+69.184/86400; s.sun,s.moon=SUN(d),MOON(d); s.K,s.B=operator(len(t)); s.C,s.S=_koef(DEG)
        s.siap()
    def siap(s): pass
    def kec(s,x): return np.gradient(x,H,axis=0,edge_order=2)
    def gaya(s,x):
        """percepatan tetap dan turunan terhadap parameter gaya (n,3,p)"""
        rb=np.einsum('nij,nj->ni',s.R,x); a=np.einsum('nji,nj->ni',s.R,grav(rb,s.C,s.S,2))
        R=norm(x); a+=-GM*x/R**3+ketiga(x,s.sun,GMS)+ketiga(x,s.moon,GML)+pasut(x,s.sun,GMS)+pasut(x,s.moon,GML)
        v=s.kec(x); a+=GM/CL**2/R**3*((4*GM/R-(v*v).sum(1,keepdims=True))*x+4*(x*v).sum(1,keepdims=True)*v)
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
PRIOR=np.array([5.,5.,1.,1.,1.,1.])  # simpangan baku (1e-8 m/s2)
from model import awal as _awal
def awal(t,x,T,m): return _awal(t,x,m)
def tebak(t,x,sat,T):
    import langit; B=langit.burns(t,x,np.zeros(len(t),int)); n=int((t>B[-1]+60).sum()) if B else len(t)  # hanya data sesudah mesin terakhir menyala
    if n<MIN: n=len(t)
    for b in(BUSUR,1.,.5):  # residu besar -> busur lebih pendek
        r=_tebak(t,x,T,min(n,int(b*1440)))
        if tebak.info['res']<1: break
    return r
def _tebak(t,x,T,m):
    g=t[-1]+60.*np.arange(-m+1,HZ+1); M=Model(g); xk=np.einsum('nji,nj->ni',M.R,awal(t,x,T,m)); obs=xk[:m].copy()
    for it in range(4):
        x0,D=M.selesai(xk); A=D[:m].reshape(3*m,-1); b=(obs-x0[:m]).ravel(); p=A.shape[1]
        # x(0),x(1) sbg parameter -> koordinat (posisi, kecepatan*H) agar terkondisi baik
        w=np.r_[np.zeros(6),1/PRIOR]; s=np.linalg.norm(A,axis=0); A=A/s
        q=np.linalg.lstsq(np.r_[A,np.diag(w/s)[6:]],np.r_[b,np.zeros(p-6)],rcond=1e-14)[0]/s
        xn=x0+D@q; dx=np.abs(xn-xk).max(); xk=xn
        if dx<.02: break
    tebak.info=dict(q=q,it=it,dx=dx,res=np.sqrt(((xk[:m]-obs)**2).sum(1).mean()),M=M,xk=xk)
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
