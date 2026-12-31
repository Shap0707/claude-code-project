"""Small mesh builder on top of bpy: welded parts, chamfers, lathes, tubes, CDT sheets with holes."""
import bpy, math, json, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX=ROOT+'/tex/'
ATLAS=json.load(open(TEX+'decals.json'))
V=Vector

class MB:
    def __init__(s): s.V=[];s.F=[];s.M=[];s.UV=[];s.N=[];s.k={};s.T=None;s.fl=False;s.mats=[];s.fs=set()
    def part(s): s.k={}; s.fs=set()
    def push(s,m): 
        o=(s.T,s.fl); s.T=m if s.T is None else s.T@m; s.fl=s.T.to_3x3().determinant()<0; return o
    def pop(s,o): s.T,s.fl=o
    def f(s,p,mat,uv=None,n=None):
        p=[V(q) for q in p]
        if uv is None:
            a=V((0,0,0))
            for i in range(len(p)): a+=p[i-1].cross(p[i])
            a=[abs(c) for c in a]
            uv=[(q.x,q.y) for q in p] if a[2]>=max(a[0],a[1]) else ([(q.x,q.z) for q in p] if a[1]>=a[0] else [(q.y,q.z) for q in p])
        if s.T is not None:
            p=[s.T@q for q in p]
            if n is not None: r=s.T.to_3x3(); n=[(r@V(q)).normalized() for q in n]
        idx=[]
        for q in p:
            k=(round(q.x,5),round(q.y,5),round(q.z,5)); i=s.k.get(k)
            if i is None: i=s.k[k]=len(s.V); s.V.append(k)
            idx.append(i)
        n=[(0,0,0)]*len(p) if n is None else [tuple(q) for q in n]; uv=list(uv)
        if s.fl: idx.reverse();n=n[::-1];uv.reverse()
        c=[i for j,i in enumerate(idx) if i not in idx[:j]]
        if len(c)<3: return
        if len(c)<len(idx):
            keep=[idx.index(i) for i in c]; idx=c; n=[n[j] for j in keep]; uv=[uv[j] for j in keep]
        fk=frozenset(idx)
        if fk in s.fs:                      # back side of a two-sided sheet: own vertices
            b=len(s.V); s.V+=[s.V[i] for i in idx]; idx=list(range(b,b+len(idx)))
        s.fs.add(fk); s.F.append(idx);s.N.append(n);s.UV.append(uv)
        if mat not in s.mats: s.mats.append(mat)
        s.M.append(s.mats.index(mat))
    def out(s,p,mat,c,uv=None):
        """face oriented away from point c"""
        p=[V(q) for q in p]; a=V((0,0,0)); m=V((0,0,0))
        for i in range(len(p)): a+=(p[i-1]-p[0]).cross(p[i]-p[0]); m+=p[i]
        if a.dot(m/len(p)-V(c))<0: p.reverse(); uv=uv[::-1] if uv else None
        s.f(p,mat,uv)
    def box(s,c,d,mat,b=0.004,top=None):
        s.part(); h=[q/2 for q in d]; b=min(b,min(h)*.49); c=V(c); P={}
        for i in(-1,1):
            for j in(-1,1):
                for k in(-1,1):
                    P[i,j,k,0]=c+V((i*h[0],j*(h[1]-b),k*(h[2]-b))); P[i,j,k,1]=c+V((i*(h[0]-b),j*h[1],k*(h[2]-b))); P[i,j,k,2]=c+V((i*(h[0]-b),j*(h[1]-b),k*h[2]))
        q=[(-1,-1),(1,-1),(1,1),(-1,1)]
        for i in(-1,1):
            s.out([P[i,a,e,0] for a,e in q],mat,c); s.out([P[a,i,e,1] for a,e in q],mat,c); s.out([P[a,e,i,2] for a,e in q],top if top and i>0 else mat,c)
        if b<=0: return
        for i in(-1,1):
            for j in(-1,1):
                s.out([P[i,j,-1,0],P[i,j,1,0],P[i,j,1,1],P[i,j,-1,1]],mat,c)
                s.out([P[i,-1,j,0],P[i,1,j,0],P[i,1,j,2],P[i,-1,j,2]],mat,c)
                s.out([P[-1,i,j,1],P[1,i,j,1],P[1,i,j,2],P[-1,i,j,2]],mat,c)
                for k in(-1,1): s.out([P[i,j,k,0],P[i,j,k,1],P[i,j,k,2]],mat,c)
    def lathe(s,p0,ax,prof,mat,n=20,ref=None,smooth=True):
        s.part(); p0=V(p0); ax=V(ax).normalized(); r=V(ref) if ref else (V((0,0,1)) if abs(ax.z)<.9 else V((1,0,0)))
        u=(r-ax*r.dot(ax)).normalized(); w=ax.cross(u)
        cs=[(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n+1)]
        g=lambda i,r_,h: p0+ax*h+(u*cs[i%n][0]+w*cs[i%n][1])*r_
        for a in range(len(prof)-1):
            (r0,h0),(r1,h1)=prof[a],prof[a+1]
            if abs(r0-r1)+abs(h0-h1)<1e-7: continue
            for i in range(n):
                q=[g(i,r0,h0),g(i+1,r0,h0),g(i+1,r1,h1),g(i,r1,h1)]
                s.f(q,mat if isinstance(mat,str) else mat[a],[(i/n,h0),((i+1)/n,h0),((i+1)/n,h1),(i/n,h1)])
    def cyl(s,p0,p1,r,mat,n=14,r1=None,b=0,cap=True):
        p0=V(p0);p1=V(p1);L=(p1-p0).length; r1=r if r1 is None else r1
        pr=([(0,0),(r-b,0)] if cap else [])+([(r,b),(r1,L-b)] if b or 1 else [])+([(r1-b,L),(0,L)] if cap else [])
        s.lathe(p0,p1-p0,pr,mat,n)
    def tube(s,pts,r,mat,n=8,closed=False,r2=None):
        s.part(); P=[V(p) for p in pts]; N=len(P); rings=[]; u=None
        for i in range(N):
            a=P[i-1] if i or closed else P[i]; b=P[(i+1)%N] if i<N-1 or closed else P[i]
            t=(b-a).normalized()
            if u is None: q=V((0,0,1)) if abs(t.z)<.9 else V((1,0,0)); u=(q-t*q.dot(t)).normalized()
            else: u=(u-t*u.dot(t)).normalized()
            w=t.cross(u); rr=r[i] if isinstance(r,list) else r+(r2-r)*i/(N-1) if r2 is not None else r
            rings.append([P[i]+(u*math.cos(2*math.pi*k/n)+w*math.sin(2*math.pi*k/n))*rr for k in range(n)])
        for i in range(N if closed else N-1):
            A,B=rings[i],rings[(i+1)%N]
            for k in range(n): s.f([A[k],A[(k+1)%n],B[(k+1)%n],B[k]],mat)
        if not closed: s.f(rings[0][::-1],mat); s.f(rings[-1],mat)
    def hose(s,ctl,r,mat,pitch=.028,n=8,rib=.0045):
        """hose along a smooth curve through the control points; ribbed when pitch>0"""
        C=[V(p) for p in ctl]; D=[]
        for i in range(len(C)-1):
            p0,p1,p2,p3=[C[max(0,min(len(C)-1,k))] for k in(i-1,i,i+1,i+2)]
            for j in range(24): t=j/24; D.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
        D.append(C[-1]); L=[0.]
        for a,b in zip(D,D[1:]): L.append(L[-1]+(b-a).length)
        st=pitch/4 if pitch else .042; N=max(2,round(L[-1]/st)); P=[]; q=[]; k=0
        for i in range(N+1):
            d=L[-1]*i/N
            while k<len(L)-2 and L[k+1]<d: k+=1
            P.append(D[k].lerp(D[k+1],(d-L[k])/max(1e-9,L[k+1]-L[k]))); q.append(r-(rib if pitch and i%4>1 else 0))
        s.tube(P,q,mat,n)
    def prism(s,poly,pl,lo,hi,mat,b=0,cap=None):
        """extrude polygon given in plane pl ('xz','xy','yz') from lo to hi along the third axis"""
        s.part(); A=sum(poly[i-1][0]*poly[i][1]-poly[i][0]*poly[i-1][1] for i in range(len(poly)))
        if A<0: poly=poly[::-1]
        m={'xz':lambda a,c,h:(a,h,c),'xy':lambda a,c,h:(a,c,h),'yz':lambda a,c,h:(h,a,c)}[pl]; fl=pl=='xz'
        g=lambda q:q[::-1] if fl else q
        def inset(d):
            r=[];n=len(poly)
            for i in range(n):
                a,q,c=V(poly[i-1]).to_2d(),V(poly[i]).to_2d(),V(poly[(i+1)%n]).to_2d()
                e=(q-a).normalized();f=(c-q).normalized(); n1=V((-e.y,e.x));n2=V((-f.y,f.x)); k=max(.35,1+n1.dot(n2)); r.append(tuple(q+(n1+n2)*d/k))
            return r
        I=inset(b) if b else poly; n=len(poly); lv=[(I,lo)]+([(poly,lo+b),(poly,hi-b)] if b else [])+[(I,hi)]
        s.f(g([m(a,c,hi) for a,c in I]),cap or mat); s.f(g([m(a,c,lo) for a,c in I][::-1]),cap or mat)
        for (P0,h0),(P1,h1) in zip(lv,lv[1:]):
            for i in range(n): j=(i+1)%n; s.f(g([m(*P0[i],h0),m(*P0[j],h0),m(*P1[j],h1),m(*P1[i],h1)]),mat)
    def add(s,o,M=None):
        r=M.to_3x3() if M else None; base=len(s.V); fl=M is not None and r.determinant()<0
        s.V+=[tuple(M@V(v)) for v in o.V] if M else o.V
        mp=[]
        for m in o.mats:
            if m not in s.mats: s.mats.append(m)
            mp.append(s.mats.index(m))
        for F,N,U,m in zip(o.F,o.N,o.UV,o.M):
            F=[i+base for i in F]; N=[tuple(r@V(n)) for n in N] if M else N
            if fl: F=F[::-1];N=N[::-1];U=U[::-1]
            s.F.append(F);s.N.append(N);s.UV.append(U);s.M.append(mp[m])
        s.k={}
    def mesh(s,name,mats,ang=38):
        me=bpy.data.meshes.new(name); me.from_pydata(s.V,[],s.F); 
        for m in s.mats: me.materials.append(mats[m])
        me.polygons.foreach_set('material_index',s.M)
        u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[c for f in s.UV for p in f for c in p])
        me.polygons.foreach_set('use_smooth',[True]*len(s.F)); me.set_sharp_from_angle(angle=math.radians(ang))
        if any(any(n) for f in s.N for n in f): me.normals_split_custom_set([n for f in s.N for n in f])
        me.update(); return me

# ---------------- loops & sheets ----------------
def rrect(a0,a1,b0,b1,r,n=5):
    p=[]
    for cx,cy,t in((a1-r,b0+r,-90),(a1-r,b1-r,0),(a0+r,b1-r,90),(a0+r,b0+r,180)):
        for i in range(n+1): t_=math.radians(t+90*i/n); p.append((cx+r*math.cos(t_),cy+r*math.sin(t_)))
    return p
def rect(a0,a1,b0,b1): return [(a0,b0),(a1,b0),(a1,b1),(a0,b1)]
def inpoly(P,L):
    x,y=P[:,0],P[:,1]; c=np.zeros(len(P),bool); L=np.asarray(L); a=L; b=np.roll(L,-1,0)
    for (x0,y0),(x1,y1) in zip(a,b):
        if y0==y1: continue
        c^=((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return c

class Side:
    """maps (x,z) to the body side: y = s*(profile(z)-off)"""
    def __init__(s,prof,side): s.p=prof; s.s=side
    def pt(s,a,b,o): return (a,s.s*(s.p(b)-o),b)
    def nr(s,a,b): d=(s.p(b+.004)-s.p(b-.004))/.008; return V((0,s.s,-d)).normalized()
    def uv(s,a,b): return (a,b)
class Front:
    """maps (y,z) to the cab front: x = xf(z)-off"""
    def __init__(s,xf): s.p=xf
    def pt(s,a,b,o): return (s.p(b)-o,a,b)
    def nr(s,a,b): d=(s.p(b+.004)-s.p(b-.004))/.008; return V((1,0,-d)).normalized()
    def uv(s,a,b): return ((a+1.5)/3,(b-.75)/3)
class End:
    def __init__(s,x,sg): s.x=x; s.sg=sg
    def pt(s,a,b,o): return (s.x-s.sg*o,a,b)
    def nr(s,a,b): return V((s.sg,0,0))
    def uv(s,a,b): return (a,b)

def sheet(mb,mp,outer,holes=(),off=0,mat='steel',zs=(),xs=(),uv=None,inv=False,smooth=True):
    P=[V(p) for p in outer]; E=[(i,(i+1)%len(outer)) for i in range(len(outer))]
    for h in holes: k=len(P); P+=[V(p) for p in h]; E+=[(k+i,k+(i+1)%len(h)) for i in range(len(h))]
    a0=min(p[0] for p in outer);a1=max(p[0] for p in outer);b0=min(p[1] for p in outer);b1=max(p[1] for p in outer)
    for z in zs:
        if b0+1e-4<z<b1-1e-4: k=len(P); P+=[V((a0,z)),V((a1,z))]; E.append((k,k+1))
    for x in xs:
        x,z0,z1=x if isinstance(x,tuple) else (x,b0,b1); k=len(P); P+=[V((x,z0)),V((x,z1))]; E.append((k,k+1))
    r=delaunay_2d_cdt(P,E,[],0,1e-6); vs=np.array([tuple(v) for v in r[0]]); T=[t for t in r[2]]
    C=np.array([vs[list(t)].mean(0) for t in T]); ok=inpoly(C,outer)
    for h in holes: ok&=~inpoly(C,h)
    mb.part(); uv=uv or mp.uv; sg=-1 if inv else 1
    for t,c,k in zip(T,C,ok):
        if not k: continue
        q=[vs[i] for i in t]; pts=[V(mp.pt(a,b,off)) for a,b in q]; nn=[mp.nr(a,b)*sg for a,b in q]
        if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(nn[0])<0: pts.reverse();nn.reverse();q=q[::-1]
        m=mat(c[0],c[1]) if callable(mat) else mat
        if m: mb.f(pts,m,[uv(a,b) for a,b in q],nn)
def rim(mb,mp,loop,o0,o1,mat,outw=False):
    mb.part(); n=len(loop); c=(sum(p[0] for p in loop)/n,sum(p[1] for p in loop)/n)
    for i in range(n):
        a,b=loop[i],loop[(i+1)%n]; q=[V(mp.pt(*a,o0)),V(mp.pt(*b,o0)),V(mp.pt(*b,o1)),V(mp.pt(*a,o1))]
        nn=(q[1]-q[0]).cross(q[3]-q[0]); d=V(mp.pt(*c,o0))-q[0]
        if (nn.dot(d)<0)!=outw: q.reverse()
        mb.f(q,mat)
def ring(mb,mp,A,B,oa,ob,mat,inv=False):
    mb.part(); n=len(A)
    for i in range(n):
        j=(i+1)%n; q=[V(mp.pt(*A[i],oa)),V(mp.pt(*A[j],oa)),V(mp.pt(*B[j],ob)),V(mp.pt(*B[i],ob))]
        nn=(q[1]-q[0]).cross(q[2]-q[0])
        if (nn.dot(mp.nr(*A[i]))<0)!=inv: q.reverse()
        mb.f(q,mat)
def decal(mb,mp,name,a,b,h,off=-.0015,mir=False,mat='decal'):
    """centre (a,b), height h; mir when +a runs to the viewer's left"""
    u0,v0,u1,v1,ar=ATLAS[name]; w=h*ar/2; h/=2
    if mir: u0,u1=u1,u0
    sheet(mb,mp,rect(a-w,a+w,b-h,b+h),off=off,mat=mat,uv=lambda x,z:(u0+(u1-u0)*(x-a+w)/(2*w),v0+(v1-v0)*(z-b+h)/(2*h)))
def picture(mb,mp,a0,a1,b0,b1,mat,off,uvr=(0,0,1,1),mir=False,inv=False):
    u0,v0,u1,v1=uvr
    if mir: u0,u1=u1,u0
    sheet(mb,mp,rect(a0,a1,b0,b1),off=off,mat=mat,inv=inv,uv=lambda x,z:(u0+(u1-u0)*(x-a0)/(a1-a0),v0+(v1-v0)*(z-b0)/(b1-b0)))
