"""The other trains between Tokyo and Yurakucho: E233-1000 (a), E233-3000 (b), E231-1000 (c), their double-deck green car (g)
and the N700S (s). Shapes were measured in the photographs handed over by the user; proportions come from known sizes in them
(door opening 1300, car pitch 20 m / 25 m). Body axes: x forward, y left, z up from the rail head."""
from car import *
import gear as GE
FA=json.load(open(TEX+'fleet_atlas.json')); AT=FA['at']; TI=['paint','hair','cast','mesh']; AR=1.
#        tile      colour (linear)     rough metal; rough 0 = lit from inside the car
S_=(.60,.60,.595)
GM=dict(steel=('hair',(.80,.80,.795),.47,1),steelm=('hair',(.70,.70,.695),.50,1),steelb=('hair',(.80,.80,.795),.30,1),steeld=('hair',(.34,.34,.34),.42,1),roof=('paint',(.180,.181,.184),.66,0),roofs=('paint',(.235,.226,.216),.70,0),rooft=('paint',(.50,.435,.36),.60,0),grip=('paint',(.16,.165,.17),.85,0),
 sky=('paint',(.004,.315,.60),.36,0),orange=('paint',(.86,.205,.012),.36,0),green=('paint',(.006,.300,.075),.36,0),doorg=('paint',(.006,.285,.085),.34,0),fw=('paint',(.80,.81,.815),.22,0),fs=('paint',(.60,.61,.62),.30,0),fgrey=('paint',(.43,.425,.41),.30,0),bg=('paint',(.0045,.005,.0055),.07,0),black=('paint',(.010,.010,.011),.45,0),rubber=('paint',(.016,.016,.017),.60,0),capb=('paint',(.020,.020,.028),.30,0),
 white=('paint',(.82,.83,.825),.20,0),navy=('paint',(.006,.022,.115),.24,0),skg=('paint',(.300,.285,.262),.38,0),skd=('paint',(.150,.118,.082),.62,0),skl=('paint',(.46,.45,.43),.34,0),skgd=('paint',(.092,.096,.104),.26,0),frm=('paint',(.070,.072,.077),.42,0),scr=('paint',(.150,.152,.156),.22,0),scri=('paint',(.105,.095,.088),.5,0),hyel=('paint',(.72,.47,.03),.45,0),rooft2=('paint',(.255,.205,.165),.60,0),wsg=('paint',(.016,.020,.023),.045,0),hlg=('paint',(.150,.160,.170),.06,0),hoodw=('paint',(.62,.575,.47),.65,0),seam=('paint',(.10,.10,.105),.6,0),seamw=('paint',(.38,.385,.39),.5,0),
 ac=('paint',(.62,.63,.63),.42,0),acd=('paint',(.12,.12,.125),.5,0),mesh=('mesh',(.42,.43,.43),.5,0),antg=('paint',(.27,.28,.29),.5,0),panto=('paint',(.17,.175,.18),.42,1),pantol=('paint',(.20,.205,.21),.40,1),strip=('paint',(.10,.085,.07),.35,1),insul=('paint',(.62,.61,.57),.25,0),copper=('paint',(.42,.20,.10),.45,1),galv=('paint',(.42,.43,.43),.44,1),galvd=('paint',(.20,.205,.21),.5,1),
 castl=('cast',(.085,.085,.088),.55,0),cast=('cast',(.040,.040,.042),.62,0),cplr=('cast',(.150,.128,.114),.52,0),under=('cast',(.052,.053,.055),.7,0),ubox=('paint',(.085,.087,.092),.55,0),hose=('paint',(.018,.018,.018),.6,0),hood=('paint',(.055,.055,.058),.75,0),skirt=('paint',(.74,.75,.755),.30,0),skirtd=('paint',(.030,.034,.042),.35,0),chrome=('paint',(.70,.70,.70),.14,1),lens=('paint',(.30,.31,.32),.06,0),lensd=('paint',(.022,.008,.008),.08,0),sgn=('paint',(.0085,.0110,.0110),.62,0),bog=('cast',(.150,.148,.143),.55,0),bogl=('cast',(.250,.248,.240),.48,0),ubx=('paint',(.118,.109,.096),.52,0),ubd=('paint',(.052,.049,.045),.6,0),cool=('paint',(.225,.233,.240),.42,0),coolm=('mesh',(.21,.215,.22),.5,0),acg=('paint',(.215,.209,.203),.48,0),acgd=('paint',(.030,.030,.030),.7,0),acgm=('mesh',(.13,.125,.12),.6,0),arr=('paint',(.40,.41,.42),.42,0),yellow=('paint',(.75,.47,.03),.5,0),dec=('dec',(1,1,1),.42,0),
 # seen through the windows: brightness is painted in
 iw=('paint',(.50,.49,.46),0,0),ic=('paint',(.62,.61,.58),0,0),iws=('paint',(.53,.48,.40),0,0),ics=('paint',(.64,.59,.50),0,0),isv=('paint',(.040,.115,.29),0,0),isw=('paint',(.34,.32,.29),0,0),ifl=('paint',(.13,.13,.135),0,0),lamp=('paint',(1,1,.96),0,0),pink=('paint',(.42,.40,.36),0,0),isb=('paint',(.016,.075,.23),0,0),isr=('paint',(.20,.035,.03),0,0),isn=('paint',(.05,.085,.17),0,0),ipole=('paint',(.42,.42,.42),0,0),irack=('paint',(.30,.30,.30),0,0),idk=('paint',(.030,.032,.034),0,0),idg=('paint',(.20,.225,.225),0,0),idl=('paint',(.42,.44,.43),0,0),idb=('paint',(.010,.040,.16),0,0),iscr=('paint',(.05,.30,.34),0,0),dhl=('paint',(1,1,1),0,0),dtl=('paint',(1,.012,.010),0,0))
TY=dict(a=dict(top=(3.045,3.205),low=(1.42,1.79),sp=None,c0='sky',c1='sky',ct='sky',db=True,ww=1.86,wz=(1.935,2.905),wr=.10,seat='isb',crew='steelm'),
        b=dict(top=(3.045,3.205),low=(1.42,1.79),sp=1.655,c0='green',c1='orange',ct='green',db=True,ww=1.86,wz=(1.935,2.905),wr=.10,seat='isn',crew='steelm'),
        c=dict(top=(3.050,3.185),low=(1.41,1.80),sp=1.665,c0='green',c1='orange',ct='green',db=False,ww=1.92,wz=(1.905,2.88),wr=.14,seat='isn',crew='doorg'))
def quad4(m,a,b,c,d,mat,uv=None): m.part(); m.f([a,b,c,d],mat,uv)
def pic(m,name,P,mat='dec'):
    """picture on four corners: lower left, lower right, upper right, upper left as the reader sees them"""
    m.part(); m.f(P,mat+':'+name,[(0,0),(1,0),(1,1),(0,1)])
def picside(m,name,S,x,z,w,h,off=-.004,n=1):
    r=-1 if S.s>0 else 1
    for i in range(n): a,b=x-r*w/2+r*w*i/n,x-r*w/2+r*w*(i+1)/n; m.part(); m.f([S.pt(a,z-h/2,off),S.pt(b,z-h/2,off),S.pt(b,z+h/2,off),S.pt(a,z+h/2,off)],'dec:'+name,[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)])
def picface(m,name,F,y,z,w,h,off=-.004,n=8):
    for i in range(n): a,b=y-w/2+w*i/n,y-w/2+w*(i+1)/n; m.part(); m.f([F.pt(a,z-h/2,off),F.pt(b,z-h/2,off),F.pt(b,z+h/2,off),F.pt(a,z+h/2,off)],'dec:'+name,[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)])
ZE=3.265                                                        # top of the upright side, where the rain gutter runs
def roofc(ribs=True):
    """half roof curve of the other commuter trains: the shoulder is a little lower and rounder than that of the E235 (telephoto views from the front)"""
    c=roofline(False,ribs)
    return bez((prof(ZE),ZE),(1.440,3.400),(1.330,3.465),(1.10,3.62-1.21/14),10)+c[11:]
# ---------------- cab fronts ----------------
class Face:
    """front surface x(y,z): leaning, bowed in plan and rolled over at the outline of the body"""
    def __init__(s,z0,x0,lean,bow,R,extra=lambda y,z:0.,zs=()):
        h=[(prof(z),z) for z in[z0]+sorted([z for z in ZS if z0+.02<z<ZC-.02 and all(abs(z-q)>.035 for q in zs)]+list(zs))]+roofc(False); s.H=h; s.O=h+[(-y,z) for y,z in h[-2::-1]]; s.a=np.array(s.O[:-1]); s.b=np.array(s.O[1:]); s.d=s.b-s.a; n=np.stack([s.d[:,1],-s.d[:,0]],1); n/=np.hypot(*n.T)[:,None]; v=np.vstack([n[:1],n[:-1]+n[1:],n[-1:]]); s.vn=v/np.hypot(*v.T)[:,None]; s.x0,s.lean,s.bow,s.R,s.ex=x0,lean,bow,R,extra
    def near(s,y,z):
        p=np.array((y,z)); t=np.clip(((p-s.a)*s.d).sum(1)/(s.d*s.d).sum(1),0,1); D=np.hypot(*(p-s.a-s.d*t[:,None]).T); i=int(D.argmin()); n=s.vn[i]*(1-t[i])+s.vn[i+1]*t[i]; return float(D[i]),n/np.hypot(*n)
    def base(s,y,z): return s.x0-s.lean(z)-s.bow*y*y+s.ex(y,z)
    def f(s,y,z): d=min(s.R,s.near(y,z)[0]); return s.base(y,z)-(s.R-math.sqrt(max(0,s.R**2-(s.R-d)**2)))
    def pt(s,y,z,o): return (s.f(y,z)-o,y,z)
    def nr(s,y,z,e=.004):
        d,n=s.near(y,z); k=max(0,min(1,(s.R-d)/s.R)); c=math.sqrt(1-k*k); g=s.base; b=V((1,-(g(y+e,z)-g(y-e,z))/(2*e),-(g(y,z+e)-g(y,z-e))/(2*e))).normalized(); return V((b.x*c,b.y*c+n[0]*k,b.z*c+n[1]*k)).normalized()
    def uv(s,y,z): return (y,z)
    def inner(s,d): 
        """the outline moved in by d"""
        return [(y-n[0]*d,z-n[1]*d) for (y,z),n in zip(s.O,s.vn)]
class Face2(Face):
    """upright front as measured on the E233: practically flat in plan, the sides turned in on a quarter ellipse, the top rolled over to the roof"""
    def __init__(s,z0,x0,lean,bow,extra): super().__init__(z0,x0,lean,bow,.30,extra); s.hz=[q[1] for q in s.H]; s.hy=[q[0] for q in s.H]
    def rA(s,y,z):
        y=abs(y); t=max(0.,min(1.,(z-1.41)/1.90)); h=float(np.interp(z,s.hz,s.hy)); u=max(0.,1-(h-y)/(.335-.215*t)); w=max(0.,min(1.,(z-3.38)/.10)); v=w*max(0.,1-(float(np.interp(y,s.hy[::-1],s.hz[::-1]))-z)/.13); q=u*u+v*v; return math.sqrt(q),((.40-.12*t)*u*u+.25*v*v)/(q+1e-9)
    def f(s,y,z): r,A=s.rA(y,z); return s.base(y,z)-A*(1-math.sqrt(1-min(1.,r)**2))
    def nr(s,y,z,e=.003):
        g=s.base; r,A=s.rA(y,z); k=min(r,.995); c=A*k/math.sqrt(1-k*k); dy=-(g(y+e,z)-g(y-e,z))/(2*e)+c*(s.rA(y+e,z)[0]-s.rA(y-e,z)[0])/(2*e); dz=-(g(y,z+e)-g(y,z-e))/(2*e)+c*(s.rA(y,z+e)[0]-s.rA(y,z-e)[0])/(2*e); a=V((1,dy,dz)).normalized(); d,n=s.near(y,z); w=max(0.,1-d/.012); b=V((max(a.x*.5,.04),n[0],n[1])).normalized(); return (a*(1-w)+b*w).normalized()
def regions(m,F,outer,lines,holes,mat):
    P=[];E=[]
    for L in[outer]+holes: k=len(P); P+=[V(p) for p in L]; E+=[(k+i,k+(i+1)%len(L)) for i in range(len(L))]
    for L in lines: k=len(P); P+=[V(p) for p in L]; E+=[(k+i,k+i+1) for i in range(len(L)-1)]
    r=delaunay_2d_cdt(P,E,[],0,1e-5); vs=np.array([tuple(v) for v in r[0]]); C=np.array([vs[list(t)].mean(0) for t in r[2]]); ok=inpoly(C,outer)
    for h in holes: ok&=~inpoly(C,h)
    X=[V(F.pt(a,b,0)) for a,b in vs]; N=[F.nr(a,b) for a,b in vs]; m.part()
    for t,c,k in zip(r[2],C,ok):
        if not k: continue
        t=list(t)
        if (X[t[1]]-X[t[0]]).cross(X[t[2]]-X[t[0]]).dot(N[t[0]]+N[t[1]]+N[t[2]])<0: t.reverse()
        m.f([X[i] for i in t],mat(*c),[tuple(vs[i]) for i in t],[N[i] for i in t])
YS33=lambda z:min(1.138+(z-1.41)*.1079,1.347-max(0.,z-3.36)*.35)      # inner edge of the white pillars of the E233
GA33=lambda y:3.503-.1065*y*y                                   # upper edge of the glass of the E233
DX=.135                                                         # the front of the E233 stands this much further forward than that of the E231
def lip33(y,z): return .050*math.exp(-((z-1.160)/.038)**2)*max(0,min(1,(1.42-abs(y))/.16))-max(0,1.110-z)*.25
F33=Face2(.93,9.935,lambda z:.086*max(0,z-1.75)**1.7+.03*max(0,1.41-z),.008,lip33)
def lip31(y,z): return .030*math.exp(-((z-1.10)/.035)**2)*max(0,min(1,(1.36-abs(y))/.1))-max(0,1.06-z)*.45
F31=Face(.93,9.80,lambda z:.030*max(0,z-1.5)+.030*max(0,z-2.6)**2,.028,.13,lip31,zs=(1.505,1.67,1.81))
def notch(F,w0,w1,z1): z0=F.H[0][1]; return F.O+[(-w0,z0),(-w1,z1),(w1,z1),(w0,z0)]
def hor(F,z,y=1.6):                                             # level line across the front
    o=np.array(F.O); w=min(y,float(np.interp(z,[q[1] for q in F.H],[q[0] for q in F.H])))-.002; return [(-w+2*w*i/16,z) for i in range(17)]
def screen33(): z=np.linspace(2.36,3.13,6); r=[(YS33(q)-.055,q) for q in z]; return r+[(-y,q) for y,q in r[::-1]]
def rrpoly(P,r,n=5):
    P=[tuple(p) for p in P]; o=[]
    for i in range(len(P)):
        a,b,c=V(P[i-1]),V(P[i]),V(P[(i+1)%len(P)]); q=r[i] if isinstance(r,(list,tuple)) else r; u,v=(a-b),(c-b); q=min(q,u.length*.48,v.length*.48)
        if q<1e-4: o.append(tuple(b)); continue
        p0,p1=b+u.normalized()*q,b+v.normalized()*q; o+=[tuple(p0*(1-t)**2+b*2*t*(1-t)+p1*t*t) for t in[k/n for k in range(n+1)]]
    return o
def mask31():
    arc=[(y,z) for y,z in F31.inner(.110) if z>3.30 and abs(y)<1.30]; return rrpoly([(1.305,1.895),(1.325,3.18)]+arc+[(-1.325,3.18),(-1.305,1.895)],[.25,.05]+[0]*len(arc)+[.05,.25])
def band31(d=0): return rrpoly([(1.225-d,1.174+d),(1.285-d,1.450-d),(-1.285+d,1.450-d),(-1.225+d,1.174+d)],.060)
def cabfront(m,g,ty):
    E=ty!='c'; F=F33 if E else F31; rings=[F.inner(d) for d in((.003,.010,.022,.040,.065,.10,.15,.21,.28) if E else(.008,.022,.045,.08,.13))]; lines=[r for r in rings]
    if E:
        T=TY[ty]; W=screen33(); lo,hi=T['low'][0]-.01,1.78; sp=T['sp']
        def mat(y,z):
            a=abs(y)
            if z<1.06 and 1.21<a<1.365: return 'galv'
            if 1.140<z<1.158 and a<1.33: return 'fw'
            if z<lo: return 'fgrey'
            if a>YS33(z): return 'fw' if z<3.432 else 'capb'
            if z<hi: return T['c1'] if sp and z>sp else T['c0']
            return 'bg' if z<GA33(y) else 'capb'
        for s in(1,-1): lines.append([(s*YS33(z),z) for z in np.linspace(lo,3.50,22)]); lines.append([(s*q,3.432) for q in np.linspace(1.24,1.345,6)]); lines.append([(s*1.21,.94),(s*1.21,1.06),(s*1.365,1.06),(s*1.365,.94)])
        lines+=[hor(F,z) for z in[.965,1.0,1.03,1.06,1.075,1.09,1.105,1.118,1.13,1.14,1.15,1.16,1.17,1.185,1.2,1.225,1.25,1.3,1.35,lo,hi]+([sp] if sp else [])+[1.9,2.09,2.25,3.2]]+[[(y,GA33(y)) for y in np.linspace(-1.34,1.34,27)]]; regions(m,F,notch(F,.45,.38,1.065),lines,[W],mat)
        regions(g,F,W,[hor(F,z,1.2) for z in(2.6,2.85)],[],lambda y,z:'glass'); rim(m,F,W,0,.04,'black')
        q=[(-.09,1.080),(.09,1.080),(.09,1.095),(-.09,1.095)]; sheet(m,F,q,off=-.002,mat='black')
        q=rrpoly([(-.793,3.178),(.793,3.178),(.793,3.416),(-.793,3.416)],.012); sheet(m,F,q,off=-.007,mat='sgn',xs=[k*.1 for k in range(-7,8)],zs=(3.22,3.284,3.35))
        # ledge under the wipers, wipers, lamp glasses, sign surround
        m.tube([F.pt(-YS33(2.09)+.03+(2*YS33(2.09)-.06)*i/24,2.09,.002) for i in range(25)],.009,'black',6)
        for p,q,h in((.02,.62,2.33),(.55,1.22,2.31)):
            A=(p,2.115); m.cyl(F.pt(*A,.02),F.pt(*A,-.030),.022,'black',10); B=(p-.42,h+.045); m.tube([F.pt(A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,-.030-.012*math.sin(math.pi*t)) for t in(0,.25,.5,.75,1)],.009,'black',6); C=(p-.78,h+.055); D=(p-.10,h-.015); m.tube([F.pt(C[0]+(D[0]-C[0])*t,C[1]+(D[1]-C[1])*t,-.014) for t in(0,.25,.5,.75,1)],.0075,'black',5)
        m.tube([F.pt(1.0+(.20)*t,2.12+.62*t,-.022) for t in(0,.25,.5,.75,1)],.008,'black',6)
        for s in(1,-1): c=F.pt(s*.955,3.316,0); n=F.nr(s*.955,3.316); m.lathe(V(c)-n*.012,n,[(.068,0),(.068,.016),(.057,.017)],'black',22); m.lathe(V(c)-n*.004,n,[(.057,.004),(.03,.013),(0,.016)],'lens',20)
    else:
        M=mask31(); Bd=band31()
        def mat(y,z):
            p=np.array([[y,z]])
            if inpoly(p,M)[0] or inpoly(p,Bd)[0]: return 'bg'
            if 1.505<z<1.67: return 'green'
            if 1.67<z<1.81: return 'orange'
            return 'fs'
        W=rrpoly([(1.24,2.355),(1.265,3.12),(-1.265,3.12),(-1.24,2.355)],.05); lines+=[M+M[:1],Bd+Bd[:1]]+[hor(F,z) for z in(1.0,1.06,1.08,1.10,1.12,1.14,1.505,1.67,1.81,2.09,3.2,3.35,3.45)]; regions(m,F,notch(F,.50,.42,1.02),lines,[W],mat); regions(g,F,W,[hor(F,z,1.2) for z in(2.6,2.85)],[],lambda y,z:'glass'); rim(m,F,W,0,.04,'black')
        for s in(1,-1): a=[(s*.64,1.205),(s*1.165,1.205),(s*1.175,1.420),(s*.64,1.420)]; a=a if s>0 else a[::-1]; sheet(m,F,a,off=-.002,mat='lensd',xs=(s*.9,)); [m.tube([F.pt(s*x,1.205,-.003),F.pt(s*x,1.420,-.003)],.005,'black',4) for x in(.64,.90,1.17)]
        q=rrpoly([(-.420,3.172),(.420,3.172),(.420,3.448),(-.420,3.448)],.010); sheet(m,F,q,off=-.007,mat='sgn',xs=[k*.1 for k in range(-4,5)],zs=(3.24,3.31,3.38)); q=[(-1.22,1.064),(1.22,1.064),(1.22,1.077),(-1.22,1.077)]; sheet(m,F,q,off=-.002,mat='seam',xs=[k*.1 for k in range(-12,13)])
        for p,h in((.21,2.17),(.97,2.17)):
            A=(p,2.06); m.cyl(F.pt(*A,.02),F.pt(*A,-.030),.020,'black',10); B=(p-.36,h+.09); m.tube([F.pt(A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,-.028) for t in(0,.33,.66,1)],.009,'black',6); C=(p-.66,h+.115); D=(p-.10,h+.03); m.tube([F.pt(C[0]+(D[0]-C[0])*t,C[1]+(D[1]-C[1])*t,-.013) for t in(0,.33,.66,1)],.0075,'black',5)
        for s in(1,-1): c=F.pt(s*.905,3.298,0); n=F.nr(s*.905,3.298); m.lathe(V(c)-n*.010,n,[(.052,0),(.052,.014),(.044,.015)],'black',18); m.lathe(V(c)-n*.004,n,[(.044,.004),(.026,.012),(0,.015)],'lens',18)
    # steel behind the glass, the dark bay under the floor, coupler, guard
    d=DX if E else 0; m.box((9.10+d/2,0,1.02),(.80+d,2.5,.06),'under',.01); m.box((9.05+d,0,.86),(.30,2.1,.30),'under',.01); coupler(m,9.61 if E else 9.50,1)
    for s in(1,-1): m.box((9.42+d,s*.50,.86),(.07,.15,.34),'castl',.01); m.lathe((9.458+d,s*.50,.84),(1,0,0),[(0,0),(.036,0),(.042,-.004)],'black',12); m.tube([(9.40+d,s*.93,.98),(9.46+d,s*.95,.80),(9.36+d,s*.92,.62)],.022,'rubber',8); m.tube([(9.40+d,s*.80,.98),(9.45+d,s*.81,.78),(9.36+d,s*.78,.60)],.017,'rubber',8); m.box((9.30+d,s*1.18,.80),(.09,.09,.40),'galvd',.008)
    m.prism([(-.62,.55),(.62,.55),(.62,.63),(.42,.63),(.42,.72),(-.42,.72),(-.42,.63),(-.62,.63)],'yz',9.40+d,9.46+d,'castl',.01)
    if not E: m.box((9.66,0,.555),(.40,.47,.225),'skg',.05); m.box((9.60,0,.70),(.22,.30,.08),'castl',.01); m.box((9.862,0,.555),(.012,.40,.150),'seam',.01) # electric coupler below the main one
    guard33(m) if E else guard31(m)
class Plan:
    """plate standing on a line in plan: a = distance along the line from the middle, b = height; leans out towards the foot"""
    def __init__(s,P,lean=.10): s.P=[V((*p,0)) for p in P]; s.L=[0.]; s.k=lean; [s.L.append(s.L[-1]+(b-a).length) for a,b in zip(s.P,s.P[1:])]
    def at(s,a):
        sg=-1 if a<0 else 1; a=min(abs(a),s.L[-1]-1e-6); i=max(0,min(len(s.L)-2,int(np.searchsorted(s.L,a,side='right'))-1)); t=(a-s.L[i])/(s.L[i+1]-s.L[i]); p=s.P[i].lerp(s.P[i+1],t); d=(s.P[i+1]-s.P[i]).normalized(); return V((p.x,sg*p.y,0)),V((-d.y*-1,sg*-d.x,0)).normalized() if False else V((d.y,-sg*d.x,0)).normalized()
    def pt(s,a,b,o): p,n=s.at(a); q=p-n*(o+s.k*(b-.62)); return (q.x,q.y,b)
    def nr(s,a,b): n=s.at(a)[1]; return V((n.x,n.y,s.k)).normalized()
    def uv(s,a,b): return (a,b)
def plate(m,S,poly,mat,t=.016,xs=()):
    sheet(m,S,poly,mat=mat,xs=xs); sheet(m,S,poly,off=t,mat='skirtd' if mat=='skirtd' else 'galvd',xs=xs,inv=True); rim(m,S,poly,0,t,mat,outw=True)
def densify(P,st=.12):
    o=[]
    for a,b in zip(P,P[1:]+P[:1]): n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/st)); o+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    return o
def guard33(m):
    """white wings with a slanting inner edge, a dark plate low down between them, two slots on the left side only"""
    P=Plan([(10.0,0),(9.90,.42),(9.81,.75),(9.71,1.07),(9.62,1.22),(9.50,1.295),(9.36,1.30),(8.98,1.30)],.02); L=P.L[-1]; cu=[P.L[i] for i in range(1,8)]
    for s in(1,-1):
        top=[(1.60,.655),(1.585,.545),(1.36,.540),(1.33,.655)] if s>0 else [(1.60,.655),(1.585,.545),(1.36,.540),(1.33,.655),(1.10,.655),(1.10,.612),(.935,.612),(.935,.655)]
        q=[(.375,.185),(1.08,.185),(1.15,.215),(1.33,.375),(1.42,.400),(L-.16,.425),(L,.675)]+top+[(.775,.655),(.375,.325)]; q=densify([(s*a,b) for a,b in q]); plate(m,P,q if s>0 else q[::-1],'skirt',xs=[s*c for c in cu])
        q=densify([(0,.185),(s*.60,.185),(s*.60,.480),(0,.480)]); S2=Plan([(9.985,0),(9.885,.42),(9.795,.75)],.02); plate(m,S2,q if s>0 else q[::-1],'skirtd',.02)
    for z in(.505,.565): c=rrpoly([(.80,z-.013),(1.02,z-.013),(1.02,z+.013),(.80,z+.013)],.012,3); sheet(m,P,c,off=-.0015,mat='black',xs=cu)
    m.tube([S2.pt(0,z,-.0015) for z in(.187,.33,.478)],.004,'black',4)
def guard31(m):
    """one folded plate with a crease in the middle and a shallow notch below the coupler"""
    P=Plan([(9.86,0),(9.76,.62),(9.68,1.06),(9.62,1.22),(9.53,1.29),(9.40,1.31),(8.95,1.31)],.07); L=P.L[-1]; cu=[P.L[i] for i in range(1,6)]
    q=[(0,.140),(1.07,.148),(1.30,.325),(L,.40),(L,.495),(1.50,.505),(.545,.505),(.355,.300),(0,.300)]
    for s in(1,-1): w=densify([(s*a,b) for a,b in q]); plate(m,P,w if s>0 else w[::-1],'skirt',xs=[s*c for c in cu]); m.tube([P.pt(s*a,b,-.001) for a,b in((.355,.299),(.355,.22),(.355,.145))],.0025,'seam',4)
def lamps(kind,red):
    """lamps that are switched on"""
    m=MB(); mt='dtl' if red else 'dhl'
    if kind=='3':
        for s in(1,-1):
            if red: sheet(m,F33,rect(*sorted((s*.675,s*.765)),3.225,3.375),off=-.0065,mat=mt)
            else: c=F33.pt(s*.955,3.316,0); n=F33.nr(s*.955,3.316); m.lathe(V(c)+n*.008,n,[(.052,0),(.030,.010),(0,.013)],mt,20)
    else:
        for s in(1,-1):
            if red: sheet(m,F31,rect(*sorted((s*.93,s*1.14)),1.235,1.395),off=-.0055,mat=mt)
            else: c=F31.pt(s*.905,3.298,0); n=F31.nr(s*.905,3.298); m.lathe(V(c)+n*.006,n,[(.041,0),(.025,.010),(0,.013)],mt,18)
    return m
# ---------------- commuter bodies ----------------
def bands(T,x,z):
    if T['top'][0]<z<T['top'][1]: return T['ct']
    if T['low'][0]<z<T['low'][1]: return T['c1'] if T['sp'] and z>T['sp'] else T['c0']
def commuter(ty,cab):
    T=TY[ty]; sp=Spec('Tc' if cab else 'M'); sp.flip=False; m,g=MB(),MB(); E=ty!='c'; hz=0.
    if cab and E: sp.crew=8.10; sp.cabw=(9.04,.71,2.425,2.970)
    F=F33 if E else F31; ZB_=sorted({.985,1.03,1.10,1.22,1.34,*T['low'],*([T['sp']] if T['sp'] else []),1.58,1.86,1.94,2.35,2.7,2.86,2.98,*T['top'],3.235}); wz0,wz1=T['wz']; zc=ZE; XWh=9.42 if E else 9.40
    lamp=[(sp.doors[0]+sp.doors[1])/2,(sp.doors[2]+sp.doors[3])/2]
    for sd in(1,-1):
        S=Side(prof,sd); wins=[(x,T['ww'] if w>1 else w,w>1) for x,w,_ in sp.wins]; holes=[rrect(x-w/2,x+w/2,wz0,wz1,T['wr']+(.05 if w<1 else 0)) for x,w,_ in wins]+[rr2(rect(x-DW/2,x+DW/2,DZ0,DZ1),.09,ZB_) for x in sp.doors]; cx,cw=sp.crew,sp.cw/2
        if cab: wx,ww,w0,w1=sp.cabw; cwh=rrect(wx-ww/2,wx+ww/2,w0,w1,.10); holes+=[rect(cx-cw,cx+cw,DZ0-.005,3.004),cwh]
        if cab: zf=[.985]+[z for z in ZB_ if .99<z<zc-.01]+[zc]; outer=[(sp.x0,.985)]+[(F.f(prof(z),z),z) for z in zf]+[(sp.x0,zc)]
        else: outer=rect(sp.x0,sp.x1,.985,zc)
        def mat(x,z):
            if cab and x>XWh:
                if E: return 'fw' if z>1.41 else 'steel'
                return ('green' if 1.505<z<1.67 else 'orange' if 1.67<z<1.81 else 'fs') if 1.4<z<1.9 else 'fs'
            if T['top'][0]<z<T['top'][1] and any(abs(x-c)<.12 for c in lamp): return 'steel'
            if T['top'][0]<z<T['top'][1] and abs(x)<.30: return 'black'
            return bands(T,x,z) or 'steel'
        zz=ZB_+([1.505,1.81] if cab and not E else [])+([1.41] if cab and E else []); xs=[(c+e*.12,*T['top']) for c in lamp for e in(-1,1)]+[(e*.30,*T['top']) for e in(-1,1)]+([(XWh,.985,zc),9.0,9.2] if cab else []); sheet(m,S,outer,holes,0,mat,zz,xs)
        # raised frames of the doors, step plates, slits in the pillars
        for x in sp.doors:
            o=rr2(rect(x-DW/2,x+DW/2,DZ0,DZ1),.09,ZB_); f=rr2(rect(x-.705,x+.705,1.02,3.035),.06,ZB_); ring_(m,S,f,o,-.007,'steelb'); rim(m,S,f,-.007,.001,'steelb',outw=True); rim(m,S,o,-.007,.095,'galv')
            m.box((x,sd*(prof(1.07)+.006),1.075),(1.40,.016,.105),'steelb',.005); m.box((x,sd*(prof(DZ0)-.030),DZ0-.012),(1.30,.10,.022),'steeld',.004); m.box((x,sd*(prof(DZ0)+.010),DZ0-.010),(1.30,.014,.018),'yellow',.002)
            if ty!='a': picside(m,'btn',S,x+sd*-.80,1.98,.075,.150,-.0015)
        for x,w,wide in wins:
            r=T['wr']+(.05 if w<1 else 0); A=rrect(x-w/2,x+w/2,wz0,wz1,r); f=rrect(x-w/2-.020,x+w/2+.020,wz0-.020,wz1+.020,r+.02); ring_(m,S,f,A,-.0035,'steelb'); rim(m,S,f,-.0035,.001,'steelb',outw=True); rim(m,S,A,-.0035,.014,'black'); B=rrect(x-w/2+.022,x+w/2-.022,wz0+.022,wz1-.022,r-.02); ring_(m,S,A,B,.012,'black'); rim(m,S,B,.012,.10,'black'); sheet(g,S,B,off=.016,mat='glass',zs=(2.7,))
            for q in((x+sd*.30,) if wide and E else (x+sd*.62,x-sd*.42) if wide else ()): sheet(m,S,rect(q-.030,q+.030,wz0+.02,wz1-.02),off=.008,mat='black',zs=(2.7,))
        for x in lamp: m.box((x,sd*(prof(3.125+hz)+.008),3.125+hz),(.21,.030,.165),'steel',.012); m.box((x,sd*(prof(3.125+hz)+.016),3.125+hz),(.16,.020,.115),'galv',.008)
        m.box((.62,sd*(prof(3.12+hz)+.008),3.12+hz),(.055,.022,.10),'lensd',.010); m.lathe((-.55,sd*(prof(3.12+hz)-.002),3.12+hz),(0,sd,0),[(0,.018),(.024,.014),(.034,0)],'black',14)
        # joints, drip rail, sill
        for x in sp.doors:
            for e in(-1,1): vseam(m,S,x+e*.715,1.0,3.03)
        L=[(d-.72,d+.72) for d in sp.doors]+([(cx-cw-.05,cx+cw+.05)] if cab else []); hseam(m,S,1.86,sp.x0,sp.x1,L); x1=sp.x1 if not cab else 9.42 if E else 9.12; m.box(((sp.x0+x1)/2,sd*(prof(3.225)+(.006 if E else .004)),3.245 if E else 3.228),(x1-sp.x0-.01,.034 if E else .016,.040 if E else .012),'roofs' if E else 'steelb',.004); m.box(((sp.x0+x1)/2,sd*(prof(.99)-.04),.968),(x1-sp.x0-.02,.085,.040),'steeld',.005)
        for k in range(38 if not cab else 36): x=-9.60+k*.515; m.box((x,sd*(prof(.992)-.004),1.004),(.012,.012,.012),'steelb',.003)
        hatch(m,S,sd*4.30 if not cab else -sd*4.30 if sd>0 else -4.30,1.20,.24,.25)
        if cab: crew(m,g,S,sp,T); vseam(m,S,XWh,1.0,3.25)
        if cab: B=rrect(wx-ww/2+.022,wx+ww/2-.022,w0+.022,w1-.022,.08); rim(m,S,cwh,0,.012,'black'); ring_(m,S,cwh,B,.012,'black'); rim(m,S,B,.012,.08,'black'); sheet(g,S,B,off=.016,mat='glass',zs=(2.7,2.86)); sheet(m,S,rect(wx+.05,wx+.078,w0+.02,w1-.02),off=.010,mat='black',zs=(2.7,2.86))
    roof(m,sp,cab,F,E); ac33(m,-.81)
    if cab: GE.roofcab(m,DX) if E else (GE.cone(m,8.3,.40),GE.cone(m,8.75,-.62))
    for sg in((-1,) if cab else(-1,1)): endwall_(m,g,sp,sg)
    x1=9.2 if cab else sp.x1; m.box(((sp.x0+x1)/2,0,1.02),(x1-sp.x0-.03,2.70,.07),'under',.01); [m.box((k*.82,0,.965),(.07,2.56,.06),'under',.004) for k in range(-11,12)]
    if cab: cabfront(m,g,ty)
    saloon(m,sp,T,cab,F); return m,g
def ring_(m,S,A,B,o,mat): 
    """flat border between two loops with a different number of corners"""
    sheet(m,S,A,[B],o,mat)
def vseam(m,S,x,z0,z1):
    zz=[z0]+[z for z in(1.5,2.1,2.7,3.0) if z0+.01<z<z1-.01]+[z1]
    for a,b in zip(zz,zz[1:]): sheet(m,S,rect(x-.0018,x+.0018,a,b),off=-.0008,mat='seam')
def hseam(m,S,z,x0,x1,skip,mat='seam'):
    c=x0+.01
    for a,b in sorted(skip)+[(x1-.01,x1)]:
        if a>c: sheet(m,S,rect(c,a,z-.0018,z+.0018),off=-.0008,mat=mat)
        c=max(c,b)
def hatch(m,S,x,z,w,h):
    m.box((x,S.s*(prof(z)-.001),z),(w,.008,h),'steel',.003); m.box((x,S.s*(prof(z)+.0035),z-.05),(.030,.003,.030),'black',.001); m.box((x,S.s*(prof(z+.09)+.0035),z+.09),(.05,.003,.012),'seam',.001)
def crew(m,g,S,sp,T):
    cx,cw=sp.crew,sp.cw/2; s=S.s; top=3.004; lw=.262; o=rect(cx-cw,cx+cw,DZ0-.005,top); fr=rect(cx-.367,cx+.367,1.012,3.045); zs=ZS+list(T['low'])+([T['sp']] if T['sp'] else []); sheet(m,S,fr,[o],-.005,'steelb',zs); rim(m,S,rect2(fr,ZS),-.005,.001,'steelb',outw=True); rim(m,S,o,-.005,.090,'steeld'); m.box((cx,s*(prof(1.07)+.012),1.066),(.736,.030,.105),'steelb',.005)
    for e in(-1,1):
        a,b=sorted((cx+e*lw,cx+e*(cw+.001))); sheet(m,S,rect(a,b,DZ0,top),off=.075,mat='steeld',zs=ZS); x=cx+e*.292; y=lambda z:s*(prof(z)-.014); m.tube([(x,y(1.31)-s*.055,1.312),(x,y(1.31)-s*.008,1.318),(x,y(1.6),1.60),(x,y(1.94),1.94),(x,y(2.52),2.515),(x,y(2.54)-s*.055,2.540)],.012,'chrome',8)
    w=rrect(cx-.185,cx+.185,2.07,2.89,.045); A=rect(cx-lw,cx+lw,DZ0+.006,top-.008); grn=T['crew']=='doorg'; f=(lambda x,z:'doorg' if z>1.32 else 'steelm') if grn else (lambda x,z:bands(T,x,z) if T['low'][0]<z<T['low'][1] else 'steelm'); sheet(m,S,A,[w],.045,f,zs+[1.32]); rim(m,S,rect2(A,ZS),.045,.092,'steeld',outw=True); B=rrect(cx-.170,cx+.170,2.085,2.875,.036); ring(m,S,w,B,.042,.042,'steelb'); rim(m,S,B,.042,.09,'black'); sheet(g,S,B,off=.052,mat='glass',zs=(2.7,)); sheet(m,S,A,[w],.092,'pink',ZS,inv=True)
    hx=cx-.212; m.box((hx,s*(prof(1.87)-.040),1.875),(.042,.014,.135),'steelb',.005); m.tube([(hx,s*(prof(1.89)-.036),1.892),(hx,s*(prof(1.89)-.006),1.892),(hx+.10,s*(prof(1.89)-.004),1.890)],.0095,'chrome',8); sheet(m,S,rect(cx-.13,cx+.13,1.155,1.275),off=.0425,mat='galv'); [m.box((cx,s*(prof(1.21)-.038),1.180+i*.034),(.22,.012,.014),'black',.002) for i in range(3)]
    for e in(-1,1): x=cx+e*.158; m.tube([(x,s*1.36,.96),(x,s*1.36,.36)],.011,'galvd',6)
    for z in(.36,.62): m.box((cx,s*1.35,z),(.34,.06,.016),'galvd',.003)
def roof(m,sp,cab,F,E):
    c=roofc(); full=[(y,z) for y,z in c]+[(-y,z) for y,z in c[-2::-1]]; topz=lambda y:3.62-y*y/14; XR=8.95 if cab else sp.x1; st=[(sp.x0,0),(sp.x0+.16,0),(sp.x0+.19,1)]
    for b0,b1 in((-6.42,-6.12),(-3.30,-2.70),(1.10,1.70),(4.35,4.60)): st+=[(b0,1),(b0+.03,0),(b1-.03,0),(b1,1)]
    st+=[(XR-.19,1),(XR-.16,0),(XR,0)]; plain=roofc(False); base=plain+[(-y,z) for y,z in plain[-2::-1]]; ns=[]
    def strips(full,xa,xb,fa,fb,mt):
        ns=[]
        for i in range(len(full)): a=full[max(0,i-1)]; b=full[min(len(full)-1,i+1)]; d=V((0,b[0]-a[0],b[1]-a[1])).normalized(); v=V((0,d.z,-d.y)); ns.append(v if v.z>-1e-6 else -v)
        m.part()
        for i in range(len(full)-1):
            (ya,za),(yb,zb)=full[i],full[i+1]; g=lambda y,z,f:z if abs(y)>.90 else topz(y)+(z-topz(y))*f; x0=xa(i),xa(i+1); x1=xb(i),xb(i+1); q=[(x0[0],ya,g(ya,za,fa)),(x1[0],ya,g(ya,za,fb)),(x1[1],yb,g(yb,zb,fb)),(x0[1],yb,g(yb,zb,fa))]; n=(V(q[1])-V(q[0])).cross(V(q[2])-V(q[0])); rev=n.z<0
            nn=None
            if abs(ya)>=1.095 or abs(yb)>=1.095: nn=[ns[i],ns[i],ns[i+1],ns[i+1]]
            if rev: q.reverse(); nn=nn and nn[::-1]
            m.f(q,mt(ya,yb),None,nn)
    rf=lambda ya,yb:'roof' if min(abs(ya),abs(yb))<1.05 else 'roofs'
    for (x0,f0),(x1,f1) in zip(st,st[1:]): strips(full,lambda i:x0,lambda i:x1,f0,f1,rf)
    if cab:
        e=[F.f(y,z) for y,z in base]; k=.30; XM_=[min(q-.003,9.42) if E else max(XR,q-k) for q in e]; strips(base,lambda i:XR,lambda i:XM_[i],0,0,rf); strips(base,lambda i:XM_[i],lambda i:e[i],0,0,(lambda a,b:'capb' if min(abs(a),abs(b))<1.335 else 'fw') if E else (lambda a,b:'fs'))
    for sg in((-1,) if cab else(-1,1)):
        for s in(1,-1): x=sg*9.62; m.tube([(x-.09,s*1.20,topz(1.2)-.01),(x-.09,s*1.20,topz(1.2)+.035),(x+.09,s*1.20,topz(1.2)+.035),(x+.09,s*1.20,topz(1.2)-.01)],.008,'galv',6)
def endwall_(m,g,sp,sg):
    x=sg*XE; E=End(x,sg); c=roofc(False); half=[(prof(z),z) for z in ZS if z<ZC-.06]+c; out=half+[(-y,z) for y,z in half[::-1] if y>1e-6]; o=rrect(-.47,.47,FLOOR,3.05,.05); sheet(m,E,out,[o],0,'steel'); rim(m,E,o,0,.12,'steeld'); d=rect(-.45,.45,FLOOR+.01,3.03); w=rrect(-.30,.30,FLOOR+.30,FLOOR+1.80,.075); sheet(m,E,d,[w],.09,'steel'); sheet(g,E,w,off=.095,mat='glass'); sheet(m,E,d,[w],.13,'pink',inv=True)
    ends(m,sg,x)
def ends(m,sg,x):
    for s in(1,-1):
        for z0,z1 in((1.33,1.95),(1.95,2.40)):
            q=[V((x+sg*.03,s*(prof(z0)-.045),z0)),V((x+sg*.185,s*(prof(z0)-.055),z0)),V((x+sg*.185,s*(prof(z1)-.055),z1)),V((x+sg*.03,s*(prof(z1)-.045),z1))]; m.part(); m.f(q,'galvd'); m.f(q[::-1],'galvd')
        for i in range(7): m.box((x+sg*.045,s*1.02,1.30+i*.27),(.022,.30,.022),'steel',.003); m.box((x+sg*.022,s*.90,1.30+i*.27),(.044,.02,.02),'steel',.003); m.box((x+sg*.022,s*1.14,1.30+i*.27),(.044,.02,.02),'steel',.003)
        m.tube([(x-sg*.35,s*1.02,.95),(x-sg*.30,s*1.02,.62),(x-sg*.05,s*1.02,.50),(x+sg*.12,s*1.02,.34),(x+sg*.26,s*1.02,.30)],.030,'hose',7); m.tube([(x-sg*.45,s*.84,.95),(x-sg*.40,s*.84,.66),(x-sg*.05,s*.84,.58),(x+sg*.14,s*.84,.44),(x+sg*.26,s*.84,.40)],.020,'hose',6)
def leaf(ty):
    """front leaf of a doorway on the left side, middle of the doorway at x=0"""
    T=TY[ty]; m,g=MB(),MB(); S=Side(prof,1); a,b=.002,.648; c=(a+b)/2+.012; E=ty!='c'; hw,r=(.200,.035) if E else(.185,.090); w=rrect(c-hw,c+hw,1.918,2.878,r); o=rect(a,b,DZ0+.006,DZ1-.004); zs=ZS+list(T['low'])+([T['sp']] if T['sp'] else [])
    sheet(m,S,o,[w],.042,(lambda x,z:bands(T,x,z) if T['low'][0]<z<T['low'][1] else 'steelm') if T['db'] else 'steelm',zs); w1=rrect(c-hw+.012,c+hw-.012,1.930,2.866,r-.01); ring(m,S,w,w1,.040,.040,'black'); rim(m,S,w1,.040,.073,'black'); sheet(g,S,w1,off=.044,mat='glass',zs=(1.94,2.7)); sheet(m,S,o,[w1],.074,'pink',ZS,inv=True); rim(m,S,rect2(o,ZS),.042,.074,'steeld',outw=True); q=rect(.0025,.019,DZ0+.006,DZ1-.004); sheet(m,S,q,off=.0392,mat='rubber',zs=ZS); rim(m,S,rect2(q,ZS),.0392,.074,'rubber',outw=True); picside(m,'stick',S,c+.02,2.33,.115,.15,.0425); sheet(m,S,rrect(.075,.100,1.245,1.33,.012),off=.0405,mat='black'); return m,g
def saloon(m,sp,T,cab,F):
    """what the windows show: walls with their openings, floor, lamps, long seats, screens, racks, poles; a cab at the front"""
    xb=7.62 if cab else sp.x1-.10; xa=sp.x0+.10; P=lambda z:prof(z)-.115; wz0,wz1=T['wz']
    for sd in(1,-1):
        S=Side(prof,sd); holes=[rrect(x-w/2-.01,x+w/2+.01,wz0-.01,wz1+.01,.05) for x,w,_ in[(x,T['ww'] if w>1 else w,0) for x,w,_ in sp.wins]]+[rect(x-DW/2,x+DW/2,DZ0,DZ1) for x in sp.doors]; sheet(m,S,rect(xa,xb,DZ0,3.22),holes,.115,'iw',(1.95,2.7),inv=True)
        for d0,d1 in zip([xa-.2]+[d+.76 for d in sp.doors],[d-.76 for d in sp.doors]+[xb+.2]):
            if d1-d0<.7: continue
            x,L=(d0+d1)/2,d1-d0
            if d0<xa: x,L=(xa+d1)/2,d1-xa
            if d1>xb: x,L=(d0+xb)/2,xb-d0
            if L<.5: continue
            y=sd*P(1.6); m.box((x,y-sd*.27,DZ0+.40),(L-.06,.50,.12),T['seat'],.03); m.box((x,y-sd*.05,DZ0+.66),(L-.06,.09,.46),T['seat'],.03); m.box((x,y-sd*.22,DZ0+.16),(L-.08,.36,.30),'idg',.01); m.box((x,y-sd*.16,DZ0+1.72),(L-.04,.32,.025),'irack',.004)
            for e in(-1,1):
                xs_=x+e*(L/2-.02); m.box((xs_,y-sd*.27,DZ0+.95),(.03,.50,1.0),'iw',.008); m.tube([(xs_,y-sd*.50,DZ0),(xs_,y-sd*.50,3.20)],.017,'ipole',6)
        for y in(.52,): m.tube([(xa+.3,sd*y,2.98),(xb-.3,sd*y,2.98)],.014,'ipole',5)
        n=int((xb-xa)/.62)
        for i in range(n): x=xa+.35+i*.62; m.box((x,sd*.52,2.90),(.022,.012,.12),'ic',0); m.box((x,sd*.52,2.80),(.020,.10,.075),'ic',.008)
    m.part(); m.f([(xa,-1.37,DZ0+.002),(xb,-1.37,DZ0+.002),(xb,1.37,DZ0+.002),(xa,1.37,DZ0+.002)],'ifl'); m.f([(xa,1.37,3.23),(xb,1.37,3.23),(xb,-1.37,3.23),(xa,-1.37,3.23)],'ic')
    for y in(-.62,.62): m.box(((xa+xb)/2,y,3.215),(xb-xa-.5,.13,.03),'lamp',.004)
    for x,sg in((xa+.012,1),)+(() if cab else((xb-.012,-1),)): sheet(m,End(x,sg),rect(-1.36,1.36,DZ0,3.22),[rrect(-.42,.42,DZ0+.01,3.0,.03)],0,'iw')
    if cab:
        o=rrect(-1.10,-.45,DZ0+.95,2.95,.05),rrect(-.33,.33,DZ0+.95,2.95,.05),rrect(.45,1.10,DZ0+.95,2.95,.05); sheet(m,End(7.62,-1),rect(-1.37,1.37,DZ0,3.22),o,0,'iw'); sheet(m,End(7.66,1),rect(-1.37,1.37,DZ0,3.22),o,0,'idg'); [rim(m,End(7.66,1),q,0,.04,'idk') for q in o]
        for u,v in((-1.10,-.45),(-.33,.33),(.45,1.10)): e=End(7.655,1); f=rrect(u-.045,v+.045,DZ0+.905,2.995,.085); sheet(m,e,f,[rrect(u,v,DZ0+.95,2.95,.05)],0,'idl')
        k0=len(m.V); m.box((8.95,-.72,3.02),(.55,.55,.26),'idg',.02); m.box((8.98,-.10,3.06),(.50,.50,.20),'idl',.02); m.box((9.02,.62,3.00),(.45,.42,.26),'idl',.02); m.box((8.30,1.05,2.72),(.32,.30,.55),'idl',.02); m.box((8.20,-1.12,2.65),(.40,.24,.70),'idg',.02); m.box((9.23,.05,3.115),(.05,2.0,.10),'idb',.004); m.box((9.23,.05,3.055),(.03,2.0,.02),'idl',.002)
        m.part(); m.f([(7.66,-1.37,DZ0+.003),(9.40,-1.30,DZ0+.003),(9.40,1.30,DZ0+.003),(7.66,1.37,DZ0+.003)],'idk'); m.f([(7.66,1.37,3.2),(9.25,1.30,3.2),(9.25,-1.30,3.2),(7.66,-1.37,3.2)],'idg')
        for s in(1,-1): S=Side(prof,s); wx,ww,w0,w1=sp.cabw; sheet(m,S,rect(7.66,9.33 if not isinstance(F,Face2) else 9.50,DZ0,3.2),[rect(sp.crew-.30,sp.crew+.30,DZ0,3.0),rect(wx-ww/2,wx+ww/2,w0,w1)],.115,'idg',(2.0,2.7),inv=True)
        m.prism([(8.72,2.02),(8.86,2.24),(9.02,2.42),(9.30,2.36),(9.42,2.30),(9.42,1.3),(8.95,1.3),(8.95,1.9)],'xz',-.35,1.18,'idk',.02); m.box((9.12,-.80,1.78),(.60,.86,1.05),'idk',.03); m.prism([(8.84,2.255),(8.99,2.425),(8.975,2.44),(8.825,2.27)],'xz',.15,.85,'iscr'); m.box((8.30,.46,1.72),(.42,.46,.12),'idg',.04); m.box((8.12,.46,2.08),(.10,.44,.62),'idg',.04); m.box((8.30,.46,1.42),(.12,.12,.5),'idk',.02)
        if isinstance(F,Face2): m.V[k0:]=[V((v[0]+.15*max(0.,min(1.,(v[0]-8.6)/.12)),v[1],v[2])) for v in m.V[k0:]]
def head33():
    """collector head of the PS33: two strips, each with its own pair of bent horns"""
    m=MB()
    for x in(-.155,.155):
        m.box((x,0,.085),(.045,1.06,.030),'galvd',.004); m.box((x,0,.107),(.038,1.02,.018),'strip',.003)
        for s in(1,-1): m.tube(soft([(x,s*.50,.085),(x,s*.66,.075),(x,s*.79,.025),(x,s*.90,-.115)],(0,3),.06,False),.013,'galv',7)
    for s in(1,-1):
        m.box((0,s*.30,.045),(.36,.035,.03),'panto',.005); m.box((0,s*.30,.0),(.08,.05,.09),'panto',.01); [m.cyl((x,s*.30,.04),(x,s*.30,.078),.022,'steel',10) for x in(-.155,.155)]
    return m
def pantograph():
    """PS33 on its two base plates: four white insulators, long spring drum, lowering gear, round arrester at the car end, cables in clamps"""
    m=MB(); X=GE.PX; Z=3.62; tz=lambda y:Z-y*y/14
    for s in(1,-1):
        y=s*.62; m.prism([(-.83,-.035),(-.83,.045),(-.79,.062),(.79,.062),(.83,.045),(.83,-.035)],'xz',y-.19,y+.19,'roofs',.006); o=m.F[-1] and 0
    m.V=[V((v[0]+X,v[1],v[2]+tz(.62))) for v in m.V]; z=tz(.62)+.062
    for x in(X-.62,X+.62):
        for s in(1,-1):
            y=s*.62; m.prism([(x+a,y+b) for a,b in((-.10,-.06),(-.06,-.10),(.06,-.10),(.10,-.06),(.10,.06),(.06,.10),(-.06,.10),(-.10,.06))],'xy',z,z+.026,'galvd',.004); [m.cyl((x+a*.072,y+b*.072,z+.02),(x+a*.072,y+b*.072,z+.050),.016,'galv',6) for a in(-1,1) for b in(-1,1)]
            m.lathe((x,y,z+.02),(0,0,1),[(.052,0),(.052,.055),(.040,.058),(.040,.066),(.072,.074),(.076,.086),(.066,.100),(.040,.104),(.040,.116),(.072,.124),(.076,.136),(.066,.150),(.040,.154),(.040,.164),(.066,.172),(.070,.183),(.058,.196),(.036,.198),(.036,.222),(.026,.236),(0,.238)],['rubber']*2+['insul']*15+['rubber']*4,18)
            d=-1 if x>X else 1; m.part(); q=[(x-.03,y,z+.225),(x+.03,y,z+.225),(x+d*.20+.03,y-s*.26,z+.150),(x+d*.20-.03,y-s*.26,z+.150)]; m.f(q,'galv'); m.f(q[::-1],'galv')
    zb=z+.115
    for s in(1,-1): m.box((X,s*.30,zb),(1.52,.055,.075),'panto',.006)
    for x in(-.70,-.18,.40,.72): m.box((X+x,0,zb),(.07,.64,.060),'panto',.006)
    m.cyl((X-.40,-.03,zb+.055),(X+.30,-.03,zb+.055),.092,'arr',20); m.cyl((X+.30,-.03,zb+.055),(X+.335,-.03,zb+.055),.078,'galvd',18); m.cyl((X+.335,-.03,zb+.055),(X+.52,-.03,zb+.055),.018,'steel',8); m.box((X+.50,-.03,zb+.045),(.10,.20,.12),'panto',.01); m.cyl((X-.62,-.03,zb+.055),(X-.40,-.03,zb+.055),.030,'panto',10)
    m.box((X-.35,.20,zb+.06),(.22,.13,.12),'panto',.012); m.cyl((X-.25,.20,zb+.07),(X+.30,.20,zb+.07),.017,'panto',8); m.box((X-.62,.10,zb+.09),(.20,.30,.09),'panto',.012); [m.lathe((X-.62+a,b,zb+.03),(0,0,1),[(.03,0),(.045,.01),(.045,.03),(.03,.04),(.045,.05),(.045,.07),(0,.075)],'insul',12) for a,b in((-.16,.24),(-.16,-.22))]
    m.box((X-.20,-.63,z+.045),(.17,.13,.09),'arr',.008); m.hose([(X-.20,-.70,z+.04),(X-.26,-.84,z+.02),(X-.10,-.92,z-.03),(X+.10,-.955,z-.05)],.010,'rubber',0,6)
    for x in(-.52,.10): [m.tube([(X+x-.03,s*.33,zb),(X+x-.03,s*.33,zb+.16),(X+x+.03,s*.33,zb+.16),(X+x+.03,s*.33,zb)],.006,'galv',5) for s in(1,-1)]
    xa=X+1.05; m.box((xa,.30,tz(.3)+.025),(.46,.44,.03),'galvd',.005); m.lathe((xa,.30,tz(.3)+.035),(0,0,1),[(0,0),(.150,0),(.150,.03),(.168,.035),(.168,.345),(.160,.355),(0,.358)],'arr',28); m.box((xa+.17,.24,tz(.3)+.10),(.03,.05,.09),'galvd',.005)
    m.hose([(xa+.17,.30,tz(.3)+.07),(xa+.34,.30,tz(.3)+.05),(xa+.52,.20,tz(.3)+.03),(xa+.62,-.10,tz(0)+.03),(xa+.70,-.50,tz(.5)+.035),(xa+.92,-.86,tz(.9)+.04)],.018,'rubber',0,7)
    for s in(1,-1):                                             # cables along the roof edge, bent down at the car end
        for dy in(0,.055):
            y=s*(.93+dy); w=[(X-.75,y-s*.10,tz(.9)+.055),(X-.62,y,tz(.93)+.045),(X+.6,y,tz(.93)+.045),(X+1.2,y,tz(.93)+.045),(9.52,y,tz(.93)+.045),(9.68,y,tz(.93)+.020),(9.75,y,tz(.93)-.07),(9.76,y,3.30)]; m.tube(w,.0185,'galvd' if dy else 'hose',7)
        for x in np.arange(X-.45,9.5,.42): m.box((x,s*.957,tz(.95)+.016),(.045,.17,.030),'galvd',.004); m.box((x,s*.957,tz(.95)+.066),(.035,.125,.010),'galvd',.003)
    m.hose([(X-.62,.70,z+.22),(X-.70,.80,z+.16),(X-.74,.86,z+.05),(X-.70,.92,z-.02)],.013,'rubber',0,6)
    lo,up,hd=GE.pantoarm(); hd=head33(); h=5.012-.116-GE.PZ; a,b=GE.pantopose(h); T=Matrix.Translation; R=lambda q:Matrix.Rotation(q,4,'Y'); Q=Matrix.Rotation(math.pi,4,'Z'); L=T((X-.05,0,GE.PZ))@Q; A1,A2=GE.A1,GE.A2; e=(-A1*math.cos(a),0,A1*math.sin(a)); m.add(lo,L@R(a)@Q); m.add(up,L@T(e)@R(-b)); m.add(hd,L@T((e[0]+A2*math.cos(b),0,e[2]+A2*math.sin(b)))); return m
def ac33(m,x0,L=4.2,W=1.06,H=.40):
    """cooling unit of the E233 and E231: smooth hipped half, grilles and slots in the other half"""
    Z=3.62; tz=lambda y:Z-y*y/14; hw=[(1.,0.),(1.,.36),(.975,.52),(.90,.70),(.74,.855),(.50,.955),(.25,.99),(0,1.)]; sec=hw+[(-a,b) for a,b in hw[-2::-1]]; st=[(0,.0,.93),(.02,.42,.955),(.20,.60,.97),(.55,.82,.985),(.95,.96,1),(1.30,1,1),(2.4,1,1),(3.4,.985,1),(3.85,.93,1),(4.12,.78,.99),(L,.52,.97)]
    P=[[V((x0-L/2+x,W*w*a,tz(W*w*a)-.012+H*(b*k if b>.36 else b*min(1,k*1.2)))) for a,b in sec] for x,k,w in st]
    for A,B in zip(P,P[1:]):
        m.part()
        for i in range(len(sec)-1): q=[A[i],B[i],B[i+1],A[i+1]]; n=(q[1]-q[0]).cross(q[3]-q[0]); c=sum(q,V())/4-V((q[0].x,0,3.3)); m.f(q if n.dot(V((0,c.y,c.z)))>0 else q[::-1],'acg')
    for A,s in((P[0],-1),(P[-1],1)): m.part(); q=A+[V((A[0].x,A[-1].y,A[-1].z-.05)),V((A[0].x,A[0].y,A[0].z-.05))]; n=(q[4]-q[0]).cross(q[9]-q[0]); m.f(q if n.x*s>0 else q[::-1],'acg')
    top=lambda x,y,o=0.:V((x,y,tz(y)-.012+H*float(np.interp(abs(y)/W,[a for a,b in hw[::-1]],[b for a,b in hw[::-1]]))*float(np.interp(x-x0+L/2,[q[0] for q in st],[q[1] for q in st]))+o))
    for s in(1,-1):
        for a,b in((1.42,1.78),(1.86,2.32),(2.40,2.86),(2.96,3.16),(3.88,4.10)):     # slots in the upright skirt
            n=max(2,round((b-a)/.060))
            for i in range(n):
                for j in range(3): m.box((x0-L/2+a+(i+.5)*(b-a)/n,s*(W+.0005),tz(W)+.030+j*.034),((b-a)/n*.70,.006,.020),'acgd',.001)
        m.tube([(x0-L/2+.10,s*(W+.004),tz(W)-.005),(x0+L/2-.05,s*(W+.004),tz(W)-.005)],.012,'acg',5); [m.box((x0-L/2+x,s*(W+.035),tz(W)-.015),(.14,.09,.03),'galvd',.004) for x in(.35,1.6,2.9,3.95)]
        for x in(3.30,3.42,3.66): m.cyl((x0-L/2+x,s*W,tz(W)+.07),(x0-L/2+x,s*(W+.012),tz(W)+.07),.011,'galvd',6)
        for x in(.35,.62): m.tube([top(x0-L/2+x,s*W*q,.001) for q in(.93,.8,.6,.4,.2,0)],.003,'acgd',4)
    for u,v in((1.36,1.86),(1.92,2.42),(2.48,2.98)):            # grilles on the crown
        ys=np.linspace(-.80,.80,11); m.part(); [m.f([top(x0-L/2+u,a,.003),top(x0-L/2+v,a,.003),top(x0-L/2+v,b,.003),top(x0-L/2+u,b,.003)],'acgm') for a,b in zip(ys,ys[1:])]; [m.tube([top(x0-L/2+x,y,.008) for y in ys],.009,'acg',4) for x in(u,(u+v)/2,v)]; [m.tube([top(x0-L/2+u,y,.008),top(x0-L/2+v,y,.008)],.007,'acg',4) for y in(-.80,-.4,0,.4,.80)]
def roofbox():
    """flat dark box near the end of the cars of the E233, with its two cables"""
    m=MB(); z=3.62; m.box((0,0,z+.06),(.62,.62,.08),'castl',.01)
    def ring4(a,b,h): return [(-a,-b*.7,h),(-a*.8,-b,h),(a*.8,-b,h),(a,-b*.7,h),(a,b*.7,h),(a*.8,b,h),(-a*.8,b,h),(-a,b*.7,h)]
    R=[ring4(.42,.40,z+.10),ring4(.47,.44,z+.135),ring4(.47,.44,z+.160),ring4(.34,.32,z+.245)]; m.part()
    for A,B in zip(R,R[1:]): [m.f([A[i],A[(i+1)%8],B[(i+1)%8],B[i]],'capb') for i in range(8)]
    m.f(R[-1],'capb'); m.f(R[0][::-1],'capb')
    for s in(1,-1): m.hose([(.42,s*.16,z+.13),(.58,s*.17,z+.16),(.78,s*.20,z+.10),(.92,s*.24,z+.05),(1.10,s*.27,z+.07),(1.28,s*.29,z-.02),(1.38,s*.30,z-.16)],.016,'rubber',0,7)
    m.box((.86,0,z+.03),(.10,.70,.05),'castl',.006); return m
def bogie33(motor):
    """side frames of the DT71 / TR255 and DT61 / TR246 family: gull-wing beam, box ends over the axle springs, arms to the axle boxes, air springs"""
    m=MB(); W=1.05
    for x in(-.245,.245): m.cyl((x,-1.0,.63),(x,1.0,.63),.080,'bog',16)
    for s in(1,-1):
        span=lambda a,b:tuple(sorted((s*a,s*b)))
        P=[(-1.215,.850),(-.880,.850),(-.800,.822),(-.62,.782),(.62,.782),(.800,.822),(.880,.850),(1.215,.850),(1.215,.640),(.880,.625),(.735,.600),(.52,.492),(.30,.455),(-.30,.455),(-.52,.492),(-.735,.600),(-.880,.625),(-1.215,.640)]; m.prism(P,'xz',*span(.94,1.095),'bog',.010); m.box((0,s*1.0175,.7815),(1.26,.20,.018),'bog',.004)
        m.prism([(-.70,.585),(-.50,.478),(-.30,.440),(.30,.440),(.50,.478),(.70,.585),(.70,.600),(.50,.494),(.30,.456),(-.30,.456),(-.50,.494),(-.70,.600)],'xz',*span(.915,1.120),'bog',.003)
        for e in(-1,1):
            x=e*W; m.box((x,s*1.02,.742),(.350,.262,.236),'bog',.022); m.box((x,s*1.156,.745),(.034,.026,.115),'bog',.006); m.box((x,s*1.02,.864),(.24,.18,.014),'bogl',.004)
            m.lathe((x,s*1.02,.540),(0,0,1),[(.105,0),(.108,.012),(.092,.018),(.104,.030),(.104,.040),(.090,.046),(.102,.058),(.102,.068),(.112,.074),(.112,.090)],['rubber']*7+['bog']*2,20); m.box((x,s*1.02,.532),(.225,.200,.024),'bogl',.006)
            m.lathe((x,s*.885,.43),(0,s,0),[(0,0),(.112,0),(.120,.012),(.120,.080),(.112,.094),(.100,.100),(.0785,.100),(.0775,.060)],'bogl',28); [m.cyl((x+.099*math.cos(a),s*.980,.43+.099*math.sin(a)),(x+.099*math.cos(a),s*.996,.43+.099*math.sin(a)),.010,'galv',6) for a in(.6,2.2,3.7,5.3)]
            m.prism([(x-e*.07,.520),(x-e*.20,.492),(e*.60,.462),(e*.545,.425),(e*.545,.385),(e*.60,.365),(x-e*.20,.372),(x-e*.07,.345)],'xz',*span(.955,1.065),'bogl',.010)
            for y in(.930,1.078): m.prism([(e*.70,.505),(e*.42,.470),(e*.465,.375),(e*.50,.350),(e*.60,.350),(e*.645,.385)],'xz',*span(y,y+.016),'bog',.003)
            m.cyl((e*.560,s*.925,.415),(e*.560,s*1.108,.415),.026,'galv',10); m.box((e*1.225,s*1.06,.640),(.016,.11,.23),'bog',.004); m.box((e*1.200,s*1.06,.535),(.06,.09,.016),'bog',.003)
            m.lathe((e*.245,s*1.093,.630),(0,s,0),[(.094,0),(.094,.016),(.086,.022),(.078,.020),(.074,.008),(0,.008)],'bogl',26)
        m.box((0,s*1.06,.672),(.262,.150,.250),'bog',.014); [m.box((x,s*1.142,.655),(.036,.030,.170),'bog',.006) for x in(-.062,.062)]; m.box((0,s*1.06,.800),(.300,.20,.020),'bog',.004)
        m.lathe((0,s*1.0,.805),(0,0,1),[(0,0),(.150,0),(.165,.012),(.150,.030),(.148,.048),(.200,.058),(.285,.066),(.325,.088),(.332,.112),(.318,.136),(.270,.150),(.180,.154),(.180,.166),(0,.166)],['bog']*2+['rubber']*8+['castl']*3,30)
        x=s*.53; m.cyl((x,s*1.142,.955),(x,s*1.142,.44),.0075,'galv',6); m.box((x,s*1.118,.500),(.135,.014,.330),'bog',.004); [m.box((x+q*.060,s*1.130,.500),(.014,.036,.330),'bog',.003) for q in(-1,1)]; m.box((x,s*1.125,.335),(.140,.05,.014),'galv',.003)
        x=-s*.42; m.box((x,s*1.100,.690),(.115,.006,.070),'galv',.002); m.tube([(-.80,s*.905,.80),(-.3,s*.90,.745),(.3,s*.90,.745),(.80,s*.905,.80)],.014,'hose',6)
        if not motor: [m.box((e*.62,s*.80,.47),(.24,.16,.20),'bog',.02) for e in(-1,1)]
    return m
def under33(kind,old):
    """boxes under the floor after the side views of every car type. V: inverter, S: auxiliary supply, T: trailer, C: cab car; old: E231"""
    m=MB()
    def box(x0,x1,s,z0=.285,z1=.90,n=2,y=1.30,dep=.95,h=True,mt='ubx'):
        w=x1-x0; c=(x0+x1)/2; m.box((c,s*(y-dep/2),(z0+z1)/2),(w,dep,z1-z0),mt,.008); [m.box((q,s*(y-.18),(z1+.98)/2),(.06,.10,.98-z1),'ubd',.003) for q in(x0+.10,x1-.10)]; m.box((c,s*(y+.002),z1-.018),(w-.01,.012,.022),mt,.003)
        for i in range(n):
            a=x0+w*i/n; b=x0+w*(i+1)/n; m.box(((a+b)/2,s*(y+.003),(z0+z1)/2-.010),(b-a-.030,.010,z1-z0-.075),mt,.004)
            if h: [m.box((q,s*(y+.022),(z0+z1)/2+.02),(.022,.028,.13),'ubd',.004) for q in((a+.075,b-.075) if b-a>.38 else ((a+b)/2,))]; [m.cyl((q,s*(y+.006),z0+.075),(q,s*(y+.026),z0+.075),.022,'galvd',10) for q in((a+.12,b-.12) if b-a>.38 else ())]; [m.box((q,s*(y+.014),z1-.050),(.030,.020,.055),'ubd',.003) for q in((a+.10,b-.10) if b-a>.38 else ())]
    def cooler(x0,x1,s,z0=.33,z1=.86,cap=True):
        """mesh basket that stands out from the box, its foot slanting back"""
        a,b=1.30,1.398; zc=z0+.17; m.prism([(s*(a-.02),z0),(s*(a+.012),z0),(s*b,zc),(s*b,z1),(s*(a-.02),z1)],'yz',x0,x1,'cool',.004); n=2 if x1-x0<.95 else 4; L=lambda y0,z0_,y1,z1_,u,v,o:[(u,s*(y0+o[0]),z0_+o[1]),(v,s*(y0+o[0]),z0_+o[1]),(v,s*(y1+o[0]),z1_+o[1]),(u,s*(y1+o[0]),z1_+o[1])]
        for i in range(n):
            u=x0+.035+(x1-x0-.07)*i/n+.012; v=x0+.035+(x1-x0-.07)*(i+1)/n-.012
            for (y0,za),(y1,zb),o in(((b,zc+.02),(b,(zc+z1)/2-.018),(.0015,0)),((b,(zc+z1)/2+.018),(b,z1-.030),(.0015,0)),((a+.022,z0+.022),(b-.014,zc-.020),(.0015,-.001))):
                q=L(y0,za,y1,zb,u,v,o); k=(V(q[1])-V(q[0])).cross(V(q[2])-V(q[0])); m.part(); m.f(q if k.y*s>0 else q[::-1],'coolm')
        for x in((x0+.10,x1-.10) if cap else ()): m.box((x,s*(b+.012),(zc+z1)/2),(.020,.022,.11),'ubd',.004)
        for e,x in((-1,x0),(1,x1)): q=[(x+e*.0015,s*(a+.012),z0+.10),(x+e*.0015,s*(b-.018),zc+.02),(x+e*.0015,s*(b-.018),z1-.03),(x+e*.0015,s*(a+.012),z1-.03)]; k=(V(q[1])-V(q[0])).cross(V(q[2])-V(q[0])); m.part(); m.f(q if k.x*e>0 else q[::-1],'coolm')
    def label(name,x,s,z,w,h,y=1.3095): m.part(); d=1 if s<0 else -1; m.f([(x-d*w/2,s*y,z-h/2),(x+d*w/2,s*y,z-h/2),(x+d*w/2,s*y,z+h/2),(x-d*w/2,s*y,z+h/2)],'dec:'+name,[(0,0),(1,0),(1,1),(0,1)])
    def tank(x0,x1,s,r=.205,z=.665,y=1.02):
        m.lathe((x0,s*y,z),(1,0,0),[(0,0),(r*.55,.02),(r*.9,.07),(r,.13),(r,x1-x0-.13),(r*.9,x1-x0-.07),(r*.55,x1-x0-.02),(0,x1-x0)],'ubx',22); [(m.tube([(x,s*(y+r+.006)*1.0,z),(x,s*(y+r*.7),z+r*.72),(x,s*y,z+r+.006),(x,s*(y-r*.7),z+r*.72)],.012,'ubd',5),m.box((x,s*y,(z+r+.98)/2),(.05,.22,.98-z-r),'ubd',.004)) for x in(x0+.30,x1-.30)]; m.cyl(((x0+x1)/2,s*y,z-r-.02),((x0+x1)/2,s*y,z-r+.01),.03,'galvd',8); m.tube([((x0+x1)/2,s*y,z-r-.02),((x0+x1)/2+.10,s*(y+.10),z-r-.05),((x0+x1)/2+.10,s*(y+.22),z-r-.03)],.010,'galvd',6)
    for s in(1,-1):
        if kind!='C':
            box(-5.20,-3.57,s,n=3) if s<0 or kind!='T' else (box(-5.1,-4.0,s,n=2),tank(-3.75,-2.55,s,.15,.70)); box(-3.22,-2.76,s,.50,.86,1,1.26,.60)
        if kind=='V':
            if old: box(-1.60,1.42,s,n=1,h=False); cooler(-1.52,-.72,s); cooler(.54,1.34,s); m.box((-.09,s*1.303,.585),(1.06,.018,.555),'ubx',.004); [m.box((q,s*1.322,.62),(.024,.028,.13),'ubd',.004) for q in(-.52,.34)]; [m.cyl((q,s*1.31,.375),(q,s*1.330,.375),.032,'galv',12) for q in(-.50,-.09,.32)]; label('vvvf',-.09,s,.690,.20,.066,1.3135); label('kik',.14,s,.60,.17,.115,1.3135); box(2.55,3.75,s)
            else: box(-1.98,2.0,s,n=1,h=False); cooler(-1.25,-.60,s); cooler(.97,1.62,s); [(m.box((q,s*1.303,.60),(.70,.018,.56),'ubx',.004),[m.box((q+e*.27,s*1.322,.62),(.024,.028,.13),'ubd',.004) for e in(-1,1)],[m.cyl((q+e*.18,s*1.31,.375),(q+e*.18,s*1.330,.375),.032,'galv',12) for e in(-1,1)]) for q in(-.19,.56)]; label('vvvf',-.19,s,.64,.17,.058,1.3135); label('kik',.56,s,.63,.14,.095,1.3135); box(2.85,3.95,s,.27,.94)
        elif kind=='S':
            if old: box(-2.0,1.05,s,n=1,h=False); cooler(-1.42,-.80,s,cap=False); cooler(-.78,-.16,s,cap=False); m.box((.42,s*1.303,.585),(.80,.018,.555),'ubx',.004); label('siv',.42,s,.66,.18,.075,1.3135); label('kik',.42,s,.53,.16,.108,1.3135); [m.box((.42+e*.31,s*1.322,.62),(.024,.028,.13),'ubd',.004) for e in(-1,1)]; box(1.75,3.10,s,.30,.92,2); label('cpu',2.09,s,.76,.44,.062,1.3105)
            else: box(-2.18,1.77,s,n=1,h=False); cooler(-.06,1.06,s,cap=False); [m.box((q,s*1.303,.585),(w,.018,.555),'ubx',.004) for q,w in((-1.75,.72),(-.62,.90),(1.42,.62))]; label('siv',-.62,s,.66,.20,.083,1.3135); label('kik',-.62,s,.54,.13,.088,1.3135); [m.box((q,s*1.322,.62),(.024,.028,.13),'ubd',.004) for q in(-.98,-.26,1.18,1.66)]; tank(1.92,3.62,s)
        elif kind=='T':
            if s<0: box(-2.01,-1.07,s,.70,.90,2,1.22,.40,False); box(-1.01,.02,s,.70,.90,2,1.22,.40,False); tank(2.20,3.66,s)
            else: box(-2.15,-.25,s,n=3); box(1.10,2.10,s,.42,.88,2); m.box((2.9,s*1.05,.70),(.5,.4,.3),'ubx',.01)
        else:
            box(-4.98,-4.36,s,n=1); tank(-4.10,-3.05,s,.18,.68); box(-2.55,-.02,s,n=5) if s<0 else box(-2.45,-.75,s,n=3); box(.92,3.62,s,n=4) if s<0 else (box(.6,1.9,s,n=2),box(2.35,3.5,s,.40,.88,2)); box(4.02,4.42,s,.55,.88,1,1.18,.4)
        # pipes along the sill and cable trunk
        m.tube([(-5.4,s*1.12,.925),(5.4,s*1.12,.925)],.018,'ubd',6); m.tube([(-5.4,s*1.06,.930),(4.6,s*1.06,.930)],.013,'galvd',6); [m.box((x,s*1.09,.945),(.035,.16,.035),'ubd',.003) for x in np.arange(-5.0,5.1,1.25)]
    m.box((0,0,.90),(9.6,.42,.09),'under',.008); m.box((-.2,0,.62),(6.2,.7,.40),'under',.02); return m
def posed(m,x,z,h,flip):
    """single arm raised to the wire: elbow towards the car end when flipped"""
    lo,up,hd=GE.pantoarm(); a,b=GE.pantopose(h); T=Matrix.Translation; R=lambda t:Matrix.Rotation(t,4,'Y'); Z=Matrix.Rotation(math.pi,4,'Z'); L=T((x,0,z))@(Z if flip else I4); A1,A2=GE.A1,GE.A2; e=(-A1*math.cos(a),0,A1*math.sin(a)); m.add(lo,L@R(a)@Z); m.add(up,L@T(e)@R(-b)); m.add(hd,L@T((e[0]+A2*math.cos(b),0,e[2]+A2*math.sin(b))))
I4=Matrix.Identity(4)
# ---------------- sections that curve into the roof: b runs along the surface ----------------
class Arc:
    arc7=False
    def __init__(s,P,z0,side,n=8):
        """P: half section from the foot upwards (y,z); b equals z at height z0"""
        Q=[V((*p,0)) for p in P]; o=[]
        for i in range(len(Q)-1):
            a,b,c,d=(Q[max(0,min(len(Q)-1,i+k))] for k in(-1,0,1,2)); o+=[.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for t in[j/n for j in range(n)]]
        o.append(Q[-1]); s.Y=np.array([q.x for q in o]); s.Z=np.array([q.y for q in o]); L=np.r_[0,np.cumsum(np.hypot(np.diff(s.Y),np.diff(s.Z)))]; s.B=L-np.interp(z0,s.Z,L)+z0; s.s=side; s.top=float(s.B[-1])
    def yz(s,b): return float(np.interp(b,s.B,s.Y)),float(np.interp(b,s.B,s.Z))
    def bz(s,z): return float(np.interp(z,s.Z,s.B))
    def by(s,y): 
        """b of the point of the upper part that lies y from the middle"""
        k=int(np.argmax(s.Y)); return float(np.interp(-y,-s.Y[k:],s.B[k:]))
    def n2(s,b): a,c=s.yz(b-.012),s.yz(b+.012); d=V((c[0]-a[0],c[1]-a[1],0)).normalized(); return d.y,-d.x
    def pt(s,a,b,o): y,z=s.yz(b); n=s.n2(b); return (a,s.s*(y-n[0]*o),z-n[1]*o)
    def nr(s,a,b): n=s.n2(b); return V((0,s.s*n[0],n[1]))
    def uv(s,a,b): return (a,b)
# section of the double-deck cars, solved from two side photographs taken from different places: upright to 3.2 m, a tight shoulder,
# a slanting panel above the rain rail, then the ribbed roof (4.07 m high) that is nearly flat in the middle
GP=[(1.345,.30),(1.388,.60),(1.420,.92),(1.447,1.22),(1.466,1.52),(1.475,1.82),(1.475,2.12),(1.468,2.44),(1.460,2.75),(1.452,3.02),(1.443,3.165),(1.428,3.272),(1.402,3.362),(1.365,3.432),(1.318,3.492),(1.265,3.548),(1.205,3.603),(1.150,3.648),(1.090,3.695),(1.035,3.740),(.980,3.784),(.924,3.825),(.866,3.862),(.807,3.896),(.747,3.927),(.686,3.955),(.620,3.978),(.550,3.997),(.400,4.026),(.200,4.045),(0,4.05)]
GDA,GDB=5.85,5.70                                               # doorway at the end with three windows, at the end with two
def double(car=4):
    """car 4: three windows ahead, two and a slit behind; car 5: two windows ahead, three behind"""
    m,g=MB(),MB(); LX=5.24; dw=.81; YR=1.205; U=[(-3.80,.70),(-2.37,1.66),(-.48,1.66),(1.43,1.66),(3.32,1.66)]; DP,DM=(GDA,GDB) if car==4 else (GDB,GDA); A_=1 if car==4 else -1
    EA=[(6.98,.815),(7.93,.815),(8.89,.815)]; EB=[(6.96,.765),(7.925,.765)]; fl=lambda L,k:[(k*x,w) for x,w in L]; EW=fl(EA,A_)+fl(EB,-A_); slit=[(-9.10,.36)] if car==4 else []; LP=(6.97,-6.97); door=lambda x:abs(x-DP)<.45 or abs(x+DM)<.45
    for sd in(1,-1):
        S=Arc(GP,1.7,sd); bt=S.by(YR); ob=S.bz; low=U[1:] if sd>0 else U; bs=-7.85*sd
        hu=[rrect(x-w/2,x+w/2,ob(2.700),ob(3.515),.075) for x,w in U]; hl=[rrect(x-w/2,x+w/2,ob(1.020),ob(1.852),.065) for x,w in low]; he=[rrect(x-w/2,x+w/2,1.940,ob(2.880),.095) for x,w in EW]; hs=[rrect(x-w/2,x+w/2,1.970,2.625,.09) for x,w in slit]; dr=[rrect(x-dw/2,x+dw/2,DZ0,2.985,.08) for x in(DP,-DM)]
        def mat(x,b):
            z=S.yz(b)[1]
            if abs(x)<LX+.02:
                if z<.89: return 'skgd'
                return 'green' if 1.961<z<2.378 else 'orange' if 2.378<z<2.583 else 'steelm'
            if 3.048<z<3.204: return 'steel' if min(abs(x-c) for c in LP)<.16 else 'green'
            if door(x): return 'steel'
            return 'green' if 1.425<z<1.669 else 'orange' if 1.669<z<1.795 else 'steel'
        out=[(-XE,.985),(-LX,.985),(-LX,.30),(LX,.30),(LX,.985),(XE,.985),(XE,bt),(-XE,bt)]; zb=[.60,.89,1.02,1.20,1.425,1.669,1.795,1.961,2.20,2.378,2.583]+[ob(z) for z in(2.80,2.95,3.048,3.204,3.26,3.31,3.36,3.40,3.44,3.48,3.52,3.56)]
        xs=[(e*(LX+.02),.985,bt) for e in(-1,1)]+[(c+f*.45,.985,3.045) for c in(DP,-DM) for f in(-1,1)]+[(c+f*.16,3.048,3.204) for c in LP for f in(-1,1)]; sheet(m,S,out,hu+hl+he+hs+dr,0,mat,zb,xs)
        for k,(L,r) in enumerate(((hu,.075),(hl,.065),(he,.095),(hs,.09))):
            for h in L:
                x0,x1=min(p[0] for p in h),max(p[0] for p in h); b0,b1=min(p[1] for p in h),max(p[1] for p in h); e=.030 if k in(2,3) else .014; f=rrect(x0-e,x1+e,b0-e,b1+e,r+e); zz=[b0+(b1-b0)*i/9 for i in range(1,9)] if k==0 else (); up=lambda q:densify(q,.10) if k==0 else q; f,h=up(f),up(h); fm='steelb' if k==3 else 'frm'
                sheet(m,S,f,[h],-.004,fm,zz); rim(m,S,f,-.004,.001,fm,outw=True); rim(m,S,h,-.004,.010,'black'); i_=up(rrect(x0+.016,x1-.016,b0+.016,b1-.016,r-.016)); sheet(m,S,h,[i_],.008,'black',zz); rim(m,S,i_,.008,.09,'black'); sheet(g,S,i_,off=.011,mat='glass',zs=zz)
                if k==0: sheet(m,S,rect(x0+.05,x1-.05,b1-.075,b1-.020),off=.0095,mat='galvd',zs=(b1-.045,))
        for h,x in zip(dr,(DP,-DM)):
            o=1 if x>0 else -1; f=rrect(x-.45,x+.45,1.02,3.045,.05); sheet(m,S,f,[h],-.007,'steelb',(1.8,2.4,2.7,2.9)); rim(m,S,f,-.007,.001,'steelb',outw=True); rim(m,S,h,-.007,.10,'galv'); m.box((x,sd*(S.yz(1.05)[0]+.004),1.050),(.93,.020,.155),'steelb',.005); m.box((x,sd*(S.yz(1.12)[0]-.022),DZ0-.012),(.81,.10,.022),'steeld',.004); picside(m,'btn',S,x+o*.505,2.11,.075,.15,-.0015)
            for q in(x-.47,x+.47): sheet(m,S,rect(q-.0018,q+.0018,1.0,3.045),off=-.0008,mat='seam',zs=(1.5,2.2,2.7,2.9))
        for x in LP: m.box((x,sd*(S.yz(3.08)[0]+.006),3.080),(.235,.034,.185),'steel',.014); m.box((x,sd*(S.yz(3.08)[0]+.016),3.080),(.175,.020,.125),'galv',.008); q=x+(.32 if x>0 else -.32); m.lathe((q,sd*(S.yz(3.06)[0]-.002),3.06),(0,sd,0),[(0,.018),(.024,.014),(.034,0)],'black',14)
        sheet(m,S,rect(bs-.275,bs+.275,ob(3.025),ob(3.169)),off=-.0022,mat='black',zs=(ob(3.08),ob(3.13)))
        for a,b,L in((LX,XE,DP),(-XE,-LX,-DM)): sk=[(L-.47,L+.47)]; hseam(m,S,1.805,a,b,sk); hseam(m,S,3.005,a,b,sk)
        for z in(1.955,2.600): hseam(m,S,ob(z),-LX,LX,[])
        for x in(LX,-LX): zz=[ob(z) for z in(3.05,3.16,3.26,3.34,3.41,3.48,3.56)]; [sheet(m,S,rect(x-.0018,x+.0018,a,b),off=-.0008,mat='seam') for a,b in zip([ob(2.61)]+zz,zz+[bt-.004])]
        fr=lambda x,z,w,h:[sheet(m,S,q,off=-.0010,mat='seam') for q in(rect(x-w/2,x+w/2,z-h/2,z-h/2+.004),rect(x-w/2,x+w/2,z+h/2-.004,z+h/2),rect(x-w/2,x-w/2+.004,z-h/2,z+h/2),rect(x+w/2-.004,x+w/2,z-h/2,z+h/2))]
        for x in(4.93,-4.93): fr(x,1.237,.36,.185); [m.box((x+a*.155,sd*(S.yz(1.237)[0]+.0015),1.237+b*.07),(.018,.006,.012),'black',.001) for a in(-1,1) for b in(-1,1)]
        for x in(8.02,-8.02): fr(x,1.285,.23,.215); m.box((x,sd*(S.yz(1.23)[0]+.001),1.235),(.030,.004,.030),'black',.001)
        # rain rail along the roof edge
        z=GP[16][1]; m.box((0,sd*(YR-.004),z+.012),(2*XE-.02,.012,.056),'steelb',.002); m.box((0,sd*(YR-.030),z+.001),(2*XE-.02,.050,.010),'galv',.002)
        for sg in(1,-1):
            m.box((sg*(XE+LX)/2+0,sd*1.40,.968),(XE-LX-.02,.085,.04),'steeld',.005); m.prism([(sg*LX,.985),(sg*(LX+.16),.985),(sg*(LX+.10),.50),(sg*(LX-.02),.30)],'xz',min(sd*.2,sd*1.33),max(sd*.2,sd*1.33),'cast',.02)
        # saloon: lower and upper deck, vestibules
        sheet(m,S,rect(-LX+.05,LX-.05,.62,2.22),[rrect(x-w/2-.01,x+w/2+.01,ob(1.010),ob(1.862),.05) for x,w in low],.12,'iw',(1.0,1.6),inv=True); sheet(m,S,rect(-LX+.05,LX-.05,2.34,bt+.2),[densify(rrect(x-w/2-.01,x+w/2+.01,ob(2.690),ob(3.525),.05)) for x,w in U],.12,'iw',[2.5+.12*i for i in range(14)],inv=True)
        for a,b,L in((LX+.05,XE-.1,DP),(-XE+.1,-LX-.05,-DM)): sheet(m,S,rect(a,b,DZ0,3.3),[rrect(x-w/2-.01,x+w/2+.01,1.930,2.892,.06) for x,w in EW if x*L>0]+[rrect(x-w/2-.01,x+w/2+.01,1.960,2.635,.06) for x,w in slit if x*L>0]+[rect(L-dw/2,L+dw/2,DZ0,2.985)],.12,'iw',(1.6,2.7,3.0),inv=True)
        for i in range(10):
            x=-4.27+i*.95
            for z in(.62,2.34): m.box((x,sd*.78,z+.42),(.48,.92,.12),'isr' if z<2 else 'isb',.03); m.prism([(x-.30,z+.42),(x-.18,z+.42),(x-.30,z+1.16),(x-.42,z+1.13)],'xz',min(sd*.33,sd*1.23),max(sd*.33,sd*1.23),'isr' if z<2 else 'isb',.02)
        for x in(6.9,7.86,8.82): x*=A_; m.box((x,sd*.80,DZ0+.42),(.48,.92,.12),'isb',.03); m.box((x-.26,sd*.80,DZ0+.80),(.12,.92,.72),'isb',.03)
    for z,a,b,w,c in((.62,-LX+.03,LX-.03,1.28,'ifl'),(2.34,-LX+.03,LX-.03,1.34,'ifl'),(DZ0,LX,XE-.1,1.34,'ifl'),(DZ0,-XE+.1,-LX,1.34,'ifl')): m.part(); m.f([(a,-w,z),(b,-w,z),(b,w,z),(a,w,z)],c)
    for z,a,b,w in((2.24,-LX+.03,LX-.03,1.34),(3.635,-LX+.03,LX-.03,1.00),(3.22,LX,XE-.1,1.30),(3.22,-XE+.1,-LX,1.30)): m.part(); m.f([(a,w,z),(b,w,z),(b,-w,z),(a,-w,z)],'ic'); [m.box(((a+b)/2,y,z-.012),(b-a-.5,.10,.024),'lamp',.004) for y in((-.60,.60) if z>3.5 else (-1.0,1.0))]
    for x in(LX,-LX): sheet(m,End(x,1),rect(-1.30,1.30,.6,3.6),[rect(-.35,.35,DZ0,3.0)],0,'iw'); sheet(m,End(x,-1),rect(-1.30,1.30,.6,3.6),[rect(-.35,.35,DZ0,3.0)],0,'iw')
    # roof: broad ribs with narrow grooves between two bulkheads; a lower deck with the housings of the coolers over both ends
    A=Arc(GP,1.7,1); zt=lambda y:A.yz(A.by(max(0,y)))[1]; XB=6.20; YD,ZD=1.18,3.595; N=18; y1=1.105; half=[(YR-.006,zt(YR-.006)),(1.155,zt(1.155)),(y1+.012,zt(y1+.012))]
    for i in range(N,0,-1): y=(i-.5)*y1/N; p=y1/N/2; half+=[(y+p-.004,zt(y+p-.004)),(y+p-.009,zt(y+p-.009)+.012),(y-p+.009,zt(y-p+.009)+.012),(y-p+.004,zt(y-p+.004))]
    full=half+[(-y,z) for y,z in half[::-1]]; m.part()
    for (ya,za),(yb,zb) in zip(full,full[1:]): m.out([(-XB,ya,za),(XB,ya,za),(XB,yb,zb),(-XB,yb,zb)],'roofs' if min(abs(ya),abs(yb))>y1 else 'acgd' if abs(ya-yb)<.0085 else 'roof',(0,0,2))
    sec=lambda k:[(y,zt(abs(y))+k) for y in np.linspace(-YD,YD,33)]
    for sg in(1,-1):
        m.part(); q=[(sg*XB,y,z) for y,z in sec(.014)]+[(sg*XB,YD,ZD-.03),(sg*XB,-YD,ZD-.03)]; m.f(q if sg<0 else q[::-1],'acgd'); m.prism(sec(.022)+sec(-.05)[::-1],'yz',*sorted((sg*(XB-.05),sg*(XB+.012))),'roof',.004)
        m.part(); a,b=sorted((sg*(XB-.02),sg*XE)); m.f([(a,-YR,ZD),(b,-YR,ZD),(b,YR,ZD),(a,YR,ZD)],'roofs')
        hs_=[(1.070,ZD-.01),(1.070,3.748),(1.052,3.770),(.866,3.862),(.747,3.922),(.620,3.970),(.480,4.002),(.300,4.026),(0,4.038)]; hf=hs_+[(-y,z) for y,z in hs_[-2::-1]]; ht=lambda y:float(np.interp(abs(y),[p[0] for p in hs_[::-1][:-2]],[p[1] for p in hs_[::-1][:-2]])); m.prism(hf,'yz',*sorted((sg*6.62,sg*9.42)),'acg',.010)
        mz=lambda x0,x1,y0,y1_:[quad4(m,V((x0,u,ht(u)+.003)),V((x1,u,ht(u)+.003)),V((x1,v,ht(v)+.003)),V((x0,v,ht(v)+.003)),'acgm') for u,v in zip(np.linspace(y0,y1_,6),np.linspace(y0,y1_,6)[1:])]
        for a,b in((6.90,7.95),(8.10,9.20)): a,b=sorted((sg*a,sg*b)); [mz(a,b,*sorted((s*.20,s*.88))) for s in(1,-1)]
        for x in(7.27,8.43): m.tube([(sg*x,y,z+.001) for y,z in hf],.004,'acgd',4)
        for s in(1,-1):
            for i in range(7):
                for j in range(3): m.box((sg*(8.52+i*.088+(j%2)*.03),s*1.0705,3.653+j*.034),(.066,.006,.020),'acgd',.001)
            for x in(6.70,7.20,7.75,8.36,9.34): m.lathe((sg*x,s*1.070,3.628),(0,s,0),[(.016,0),(.016,.008),(0,.010)],'galv',8)
            m.box((sg*6.60,s*1.02,3.665),(.03,.07,.05),'galvd',.004)
        x=sg*XE; E=End(x,sg); A0=Arc(GP,1.7,1); half=[A0.yz(b) for b in[.985,1.2,1.7,2.2,2.6,2.9]+[A0.bz(z) for z in(3.02,3.165,3.23,3.29,3.34,3.39,3.44,3.49,3.54,3.575)]]+[(YR,GP[16][1]),(YD,ZD),(0,ZD)]; ou=half+[(-y,z) for y,z in half[::-1] if y>1e-6]; o=rrect(-.47,.47,FLOOR,3.05,.05); sheet(m,E,ou,[o],0,'steel'); rim(m,E,o,0,.12,'steeld'); sheet(m,E,rect(-.47,.47,FLOOR,3.05),[],.10,'pink'); sheet(m,E,rect(-1.3,1.3,DZ0,3.3),[],.112,'iw',inv=True); ends(m,sg,x)
    for a,b in((-XE,-LX),(LX,XE)): m.box(((a+b)/2,0,1.02),(b-a-.03,2.70,.07),'under',.01); [m.box((x,0,.965),(.07,2.56,.06),'under',.004) for x in np.arange(a+.3,b,.82)]
    m.box((0,0,.33),(2*LX-.04,2.66,.06),'skgd',.01); return m,g
def gleaf():
    """single leaf of the green car, left side, closed at x=0"""
    m,g=MB(),MB(); S=Arc(GP,1.7,1); h=.405; w=rrect(-.15,.15,1.955,2.880,.09); o=rect(-h,h,DZ0+.006,2.978); zs=[1.425,1.669,1.795,2.3,2.62,2.8]; sheet(m,S,o,[w],.045,lambda x,b:'green' if 1.425<b<1.669 else 'orange' if 1.669<b<1.795 else 'steelm',zs); w1=rrect(-.138,.138,1.967,2.868,.08); ring(m,S,w,w1,.043,.043,'black'); rim(m,S,w1,.043,.075,'black'); sheet(g,S,w1,off=.047,mat='glass',zs=(2.62,)); sheet(m,S,o,[w1],.078,'pink',zs,inv=True); rim(m,S,densify(o,.3),.045,.078,'steeld',outw=True); return m,g
# ---------------- N700S ----------------
import nose as NZ
SP=NZ.SP; SEND,STIP=12.25,NZ.TIP; XN=STIP-NZ.Surf.D; NZ0,NZ1=2.08,2.63; GL=.86  # XN: where the nose begins; GL: foot of the white paint
L0,L1,L2,L3=1.635,1.710,1.795,2.010                             # thin and broad blue line
# windows and doorways as measured in the side views. sc: leading car, sm: even cars, so: odd cars (longer end with the emblem), sg: green cars
LAY=dict(sc=dict(w=[4.13-1.015*k for k in range(13)],d=[-9.325,5.73]),sm=dict(w=[9.614-1.012*k for k in range(20)],d=[-11.71,11.71]),so=dict(w=[9.58-1.022*k for k in range(18)],d=[-9.09,11.71]),sg=dict(w=[9.28-1.16*k for k in range(17)],d=[-11.71,11.71],ww=.64))
DHW=.36
_sheet=sheet
def rows(S):
    """heights at which every piece on this rounded side is folded: with the same folds everywhere, thin pieces never dip into the skin"""
    if not hasattr(S,'zb'):
        q=[float(b) for b in S.B if b>S.bz(.24)]; o=[S.bz(.24)]; i=0
        while i<len(q)-1:
            j=i+1
            while j<len(q)-1:
                a,c=S.yz(o[-1]),S.yz(q[j+1]); L=math.hypot(c[0]-a[0],c[1]-a[1]); e=max(abs((c[0]-a[0])*(S.yz(b)[1]-a[1])-(c[1]-a[1])*(S.yz(b)[0]-a[0]))/L for b in q[i:j+1])
                if e>.0007: break
                j+=1
            o.append(q[j]); i=j
        o=sorted([b for b in o if S.yz(b)[1]>.80 or b==o[0]]+[S.bz(z) for z in(.275,.31,.35,.40,.445,.49,.54,.60,.66,.72,.762)])
        S.zb=[b for b in o if min(abs(b-l) for l in(L0,L1,L2,L3,S.bz(GL),S.by(1.33)))>.004]
    return S.zb
def sheet(m,S,outer,holes=(),off=0,mat='steel',zs=(),xs=(),uv=None,inv=False,smooth=True): _sheet(m,S,outer,holes,off,mat,sorted({*zs,*rows(S)}) if isinstance(S,Arc) and S.arc7 else zs,xs,uv,inv,smooth)
def arcside(m,name,S,x,z,w,h,off=-.003,n=1):
    """picture on the rounded side, folded with it"""
    r=-1 if S.s>0 else 1; k=max(2,math.ceil(h/.035)); m.part()
    for i in range(n):
        for j in range(k): a,b=x-r*w/2+r*w*i/n,x-r*w/2+r*w*(i+1)/n; c,d=z-h/2+h*j/k,z-h/2+h*(j+1)/k; m.f([S.pt(a,c,off),S.pt(b,c,off),S.pt(b,d,off),S.pt(a,d,off)],'dec:'+name,[(i/n,j/k),((i+1)/n,j/k),((i+1)/n,(j+1)/k),(i/n,(j+1)/k)])
def soft(P,corners=(),st=.05,closed=True):
    """smooth line through the points; the named ones stay corners"""
    n=len(P); o=[]; g=lambda i:P[i%n] if closed else P[max(0,min(n-1,i))]
    for i in range(n if closed else n-1):
        b,c=g(i),g(i+1); a=g(i-1) if i%n not in corners else tuple(2*u-v for u,v in zip(b,c)); d=g(i+2) if (i+1)%n not in corners else tuple(2*u-v for u,v in zip(c,b)); k=max(1,round(math.dist(b,c)/st)); o+=[tuple(.5*(2*q+(s-w)*u+(2*w-5*q+4*s-v)*u*u+(3*q-w-3*s+v)*u**3) for w,q,s,v in zip(a,b,c,d)) for u in[j/k for j in range(k)]]
    return o if closed else o+[P[-1]]
def smat(S,b):
    y,z=S.yz(b)
    if z<GL and b<1.5: return 'skg'
    if b<2.4 and (L0<b<L1 or L2<b<L3): return 'navy'
    return 'rooft' if y<1.33 and z>3 else 'white'
TZ,TD=(.20,.24,.27,.30,.35,.40,.45,.50,.56,.62,.67,.76,.84),(.02,.07,.105,.123,.115,.105,.092,.075,.048,.026,.012,.003,0.)
def tuck(q,lead):
    """the covers under the floor turn in further than the first outline had it: read from the upright edges in a photograph whose camera was solved. On the leading car the full cover of the nose begins at x = 7.9"""
    for i,v in enumerate(q.V):
        if v[2]<.84 and abs(v[1])>1.25: w=1.; q.V[i]=V((v[0],v[1]-math.copysign(float(np.interp(v[2],TZ,TD))*w,v[1]),v[2]))
HOOK=[(-.022,.675),(.022,.675),(.055,.730),(.085,.800),(.085,.898),(.070,.910),(-.070,.910),(-.085,.898),(-.085,.800),(-.055,.730)]
def tucknose(q,n0,N):
    """foot of the nose: as far as x = 8.0 it follows the covers of the straight body, then stands out as the flat upright cover of the front bogie"""
    SY=lambda z:float(np.interp(z,TA.Z[:TK],TA.Y[:TK])); TA=Arc(SP,1.7,1); TK=int(np.argmax(TA.Y)); memo={}
    for i in range(n0,len(q.V)):
        x,y,z=q.V[i]
        if not(.17<z<.86 and abs(y)>.9 and 6.2<x<12.6): continue
        d=STIP-x; k=(round(x,3),round(z,3))
        if k not in memo: P=N.P(d,N.byZ(d,z)); memo[k]=float(abs(P.y))
        o=memo[k]; f=ss(.86,.80,z); a=(SY(max(z,.205))-float(np.interp(z,TZ,TD))-o)*f if z>.215 else 0; b=max(0,float(np.interp(x,[8,10.4,11.2,11.8,12.3],[1.615,1.615,1.585,1.55,1.40]))-o)*ss(.195,.235,z)*ss(12.55,12.2,x); w=ss(7.985,8.015,x); q.V[i]=V((x,y+math.copysign(a*(1-w)+b*w,y),z))
def ksink(x): return max(0.,min(1.,(x+SEND)/(XN+SEND)))
def shin(kind):
    m,g=MB(),MB(); lead=kind=='sc'; Y=LAY[kind]; NW=Y.get('ww',.52); x0=-SEND; x1=XN if lead else SEND; wins=Y['w']; ds=[x for x in Y['d'] if x<x1]; dz0,dz1=1.29,3.04; Sx=(min(wins)-.62,max(wins)+.62 if not lead else x1-.25)
    for sd in(1,-1):
        S=Arc(SP,1.7,sd); S.arc7=True; bb=S.bz(.24); hw=[rrect(x-NW/2,x+NW/2,NZ0,NZ1,.19) for x in wins]; hd=[rrect(x-DHW,x+DHW,dz0,S.bz(dz1),.09) for x in ds]; bl=sorted({S.bz(GL),L0,L1,L2,L3,S.by(1.33),.4,.9,1.2,2.2,2.36,2.5,2.75,2.9,3.05,*[S.bz(3.2)+.1*i for i in range(4)],*[S.by(y) for y in(1.1,.95,.75,.5,.25)]}); bg=[-8.75]+([] if lead else [8.75]); foot=[(x0,bb)]
        for q in bg:                                            # opening before the bogie: upright towards the end of the car, slanting towards the middle
            c=[(q-1.13,bb),(q-1.13,S.bz(.435)),(q-1.10,S.bz(.462)),(q+1.10,S.bz(.462)),(q+1.18,S.bz(.445)),(q+1.72,bb)]; foot+=c if q<0 else [(2*q-x,b) for x,b in c[::-1]]
        # ducts of the equipment (broad ones over the whole height, a short one beside them) and the long gap under the edge of the body
        DU=[(x-.56,x+.56,.262,.752) for x in((-5.35,4.24) if lead else(-4.65,4.40))]+[(x-.28,x+.28,.43,.69) for x in(((-3.31,) if sd>0 else(2.20,)) if lead else((2.36,) if sd>0 else(-2.61,)))]; SL=(-8.02,XN-.02 if lead else 8.02); hs=[rrect(a,b,S.bz(c),S.bz(d),.025) for a,b,c,d in DU]; gp=rect(*SL,S.bz(.777),S.bz(.846))
        for (a,b,c,d),h in zip(DU,hs):
            rim(m,S,h,0,.075,'skd'); sheet(m,S,h,off=.070,mat='skd'); [sheet(m,S,rect(x-.016,x+.016,S.bz(c+.012),S.bz(d-.004)),off=-.016,mat='skl') for x in(a-.018,b+.018)]
            for x in(a-.018,b+.018): rim(m,S,rect(x-.016,x+.016,S.bz(c+.012),S.bz(d-.004)),-.016,0,'skl',outw=True)
        rim(m,S,gp,0,.09,'cast'); sheet(m,S,gp,off=.085,mat='black'); sheet(m,S,rect(*SL,S.bz(.765),S.bz(.777)),off=-.008,mat='skl'); n_=int((SL[1]-SL[0])/.115)
        for i in range(n_): x=SL[0]+.06+i*.115; sheet(m,S,rect(x-.010,x+.010,S.bz(.779),S.bz(.844)),off=.030,mat='galvd') if i%9 else sheet(m,S,rect(x-.022,x+.022,S.bz(.779),S.bz(.844)),off=.012,mat='skl')
        hd=hd+hs+[gp]
        sheet(m,S,foot+[(x1,bb),(x1,S.top),(x0,S.top)],hw+hd,0,lambda x,b:smat(S,b),bl)
        for h in hw:
            c=sum(p[0] for p in h)/len(h); rim(m,S,h,0,.010,'black'); i=rrect(c-NW/2+.014,c+NW/2-.014,NZ0+.014,NZ1-.014,.176); ring(m,S,h,i,.008,.008,'black'); rim(m,S,i,.008,.11,'black'); sheet(g,S,i,off=.012,mat='glass',zs=(2.3,2.42))
        for x in ds:
            h=rrect(x-DHW,x+DHW,dz0,S.bz(dz1),.09); rim(m,S,h,0,.10,'galv'); f=rrect(x-DHW-.014,x+DHW+.014,dz0-.014,S.bz(dz1)+.014,.10); sheet(m,S,f,[h],-.0012,'seam',(1.8,2.3,2.7,2.9)); m.box((x,sd*1.660,dz0-.052),(.62,.05,.070),'black',.004); [m.box((x,sd*1.664,dz0-.052+k*.022),(.60,.05,.007),'steeld',0) for k in(-1,1)]; q=S.bz(3.075); sheet(m,S,rect(x-.42,x+.42,q,q+.012),off=-.006,mat='seamw')
        # belly panels: joints, louvres of the equipment under the floor, small lids
        for x in [q+e*1.75 for q in bg for e in(-1,1)]+[k*1.24 for k in range(-5,6 if not lead else 4)]+([] if lead else [11.4]): any(a-.06<x<b+.06 for a,b,_,_ in DU) or sheet(m,S,rect(x-.003,x+.003,bb+.02,S.bz(.762)),off=-.0012,mat='seam',zs=(.4,.55,.7))
        clear=lambda x,w=.08:all(x+w<a-.05 or x-w>b+.05 for a,b,_,_ in DU) and all(abs(x-q)>1.8 for q in bg)
        for x in [k*.62+.31 for k in range(-13,11 if lead else 13)]:   # latches: a flat plate over a slot, in pairs
            if clear(x): [(sheet(m,S,rect(x+e*.055-.020,x+e*.055+.020,S.bz(.655),S.bz(.672)),off=-.0035,mat='skl'),sheet(m,S,rect(x+e*.055-.003,x+e*.055+.003,S.bz(.36),S.bz(.650)),off=-.0012,mat='seam')) for e in(-1,1)]; sheet(m,S,rect(x-.030,x+.030,S.bz(.300),S.bz(.309)),off=-.0012,mat='seam')
        for x in [k*.31+.12 for k in range(-25,21 if lead else 25)]:
            if clear(x,.04): [sheet(m,S,rect(x+e*.022-.003,x+e*.022+.003,S.bz(.700),S.bz(.742)),off=-.0012,mat='seam') for e in(-1,1)]
        for q in bg:                   # bracket on the edge of the body over the middle of each bogie, with its slot in the white side
            sheet(m,S,rect(q-.045,q+.045,S.bz(GL)-.004,S.bz(.985)),off=-.0018,mat='black'); o=[(q+a,S.bz(b)) for a,b in HOOK]
            sheet(m,S,o,off=-.050,mat='white'); rim(m,S,o,-.050,.004,'white',outw=True)
        for a,b in((SL[0]-.62,SL[0]),)+(() if lead else((SL[1],SL[1]+.62),)): sheet(m,S,rect(a,b,S.bz(.826),S.bz(GL)-.002),off=-.0015,mat='black')
        for e in((-1,) if lead else(-1,1)):                     # black block between the cars at the foot of the hood, and the little plates below it
            a,b=sorted((e*(SEND-.075),e*(SEND+.002))); sheet(m,S,rect(a,b,S.bz(.700),S.bz(.985)),off=-.004,mat='black'); a,b=sorted((e*(SEND-.10),e*(SEND+.03))); o=rect(a,b,S.bz(.684),S.bz(.700)); sheet(m,S,o,off=-.012,mat='galvd'); rim(m,S,o,-.012,.01,'galvd',outw=True)
        m.cyl((-13.36,sd*1.36,.79),(-12.10,sd*1.36,.79),.070,'galv',14); m.cyl((-12.95,sd*1.36,.79),(-12.10,sd*1.36,.79),.082,'fgrey',14); [m.box((x,sd*1.36,.79),(.16,.13,.19),'galvd',.02) for x in(-13.38,-11.98)]
        hseam(m,S,S.bz(GL),x0,x1,[],'seamw'); hseam(m,S,S.bz(3.12),x0,x1,[(d-.46,d+.46) for d in ds],'seamw')
        for e in((-1,) if lead else(-1,1)):                     # edge of the car with its row of screws
            x=e*(SEND-.045); sheet(m,S,rect(x-.0025,x+.0025,S.bz(.95),S.bz(3.35)),off=-.0012,mat='seamw',zs=(1.5,2.0,2.5,2.9,3.1)); [sheet(m,S,rect(x+e*.022-.006,x+e*.022+.006,S.bz(1.0+.205*i)-.006,S.bz(1.0+.205*i)+.006),off=-.0015,mat='seam') for i in range(12)]
        # stripes that border the panels on the roof
        ya,yb=S.by(.66),S.by(.44); xb=4.0 if lead else SEND-1.1; sheet(m,S,rect(x0+1.1,xb,ya,yb),off=-.003,mat='rooft2',zs=(S.by(.55),)); xs=(xb,) if lead else (x0+1.1,xb)
        for x in xs: sheet(m,S,rect(x-.20,x+.20,yb+.0005,S.top),off=-.003,mat='rooft2',zs=(S.by(.25),))
        # saloon
        sheet(m,S,rect(*Sx,1.30,S.bz(3.05)),[rrect(x-NW/2-.01,x+NW/2+.01,NZ0-.01,NZ1+.01,.15) for x in wins],.14,'iws',(1.8,2.3,2.7,2.9),inv=True)
        for x in [w-.10 for w in wins]:                         # one row to a window: the backs stand before the pillars between the windows
            a,b=((.30,1.48) if sd>0 or kind=='sg' else (.62,1.48)); q=2
            m.box((x,sd*(a+b)/2,1.74),(.50,b-a,.13),'isv',0)
            for k in range(q):                                  # each seat: back with a rounded top, pale shell with its table behind it
                y0=a+(b-a)*k/q+.012; y1=a+(b-a)*(k+1)/q-.012; lo,hi=min(sd*y0,sd*y1),max(sd*y0,sd*y1)
                m.prism([(x-.33,1.72),(x-.20,1.72),(x-.38,2.47),(x-.42,2.495),(x-.475,2.46)],'xz',lo,hi,'isv',0)
            lo,hi=min(sd*(a+.03),sd*(b-.03)),max(sd*(a+.03),sd*(b-.03)); m.prism([(x-.352,1.62),(x-.334,1.62),(x-.470,2.37),(x-.490,2.37)],'xz',lo,hi,'isw',0); m.prism([(x-.452,2.00),(x-.424,2.00),(x-.466,2.26),(x-.494,2.26)],'xz',lo+.05,hi-.05,'iws',0)
        m.box(((Sx[0]+Sx[1])/2,sd*1.18,3.02),(Sx[1]-Sx[0]-.1,.55,.05),'irack',.01)
        for sg in((-1,) if lead else(-1,1)):                    # cream hood over the gap, laid in blocks one above the other
            H=Arc([(y*.988,z-.012) for y,z in SP],1.7,sd); H.arc7=True; a,b=sorted((sg*SEND,sg*(SEND+.249))); q=[.92+.262*i for i in range(9)]+[H.by(1.28),H.by(.70),H.top]
            for u,v in zip(q,q[1:]): sheet(m,H,rect(a,b,u+.005,v-.005 if v<H.top else v),off=-.006,mat='hoodw',zs=[w for w in bl if u+.02<w<v-.02]); sheet(m,H,rect(a,b,v-.0055,min(v+.0055,H.top)),off=.012,mat='seam')
            sheet(m,H,rect(a,b,.70,.985),off=-.010,mat='black',zs=(.86,)); [sheet(m,H,rect(a,b,H.bz(.24),.70),off=.10,mat='cast')]; [sheet(m,H,rect(sg*(SEND+.124)-.05,sg*(SEND+.124)+.05,q,q+.012),off=-.016,mat='galvd') for q in(.76,.84,.92)]
    c=(x0+x1)/2; m.part(); m.f([(x0,-1.54,1.30),(x1,-1.54,1.30),(x1,1.54,1.30),(x0,1.54,1.30)],'ifl'); m.f([(x0,1.42,3.10),(x1,1.42,3.10),(x1,-1.42,3.10),(x0,-1.42,3.10)],'ics')
    for y in(-.42,.42): m.box((c,y,3.08),(x1-x0-3.2,.12,.03),'lamp',.004)
    for x in(Sx if not lead else (Sx[0],x1-.05)):
        for sg in(1,-1): sheet(m,End(x,sg),rect(-1.52,1.52,1.3,3.10),[rect(-.36,.36,1.3,3.03)],0,'iws')
    for x in((-SEND+.12,) if lead else(-SEND+.12,SEND-.12)): sheet(m,End(x,1 if x<0 else -1),rect(-1.52,1.52,1.3,3.10),[],0,'iws')
    if lead:                                                    # the aerial fin near the rear end
        m.prism([(-10.25,3.55),(-10.38,3.70),(-10.52,3.80),(-10.70,3.83),(-11.02,3.835),(-10.92,3.79),(-10.82,3.70),(-10.78,3.55)],'xz',-.16,.16,'rooft',.03)
    for a,b in((-7.12,7.12 if not lead else x1+.1),(-SEND+.1,-10.38))+(() if lead else((10.38,SEND-.1),)): m.box(((a+b)/2,0,.60),(b-a,2.44,.66),'cast',.02)
    m.box((c,0,1.10),(x1-x0-.1,3.0,.30),'under',.01)
    for q in(m,g): tuck(q,lead)
    if lead:
        for q in(m,g): q.V=[V((v[0],v[1],v[2]-float(NZ.sink(v[2]))*ksink(v[0]))) for v in q.V]
        n0=(len(m.V),len(g.V)); nose(m,g); N_=Nose(1); [tucknose(q,n,N_) for q,n in((m,n0[0]),(g,n0[1]))]
    return m,g
def ss(a,b,x): t=max(0.,min(1.,(x-a)/(b-a))); return t*t*(3-2*t)
class Nose:
    """long nose of the leading car: the surface of nose.py for one side; a = -d, b = K x angle about a point inside"""
    D=NZ.Surf.D; K=1.6; S=None
    def __init__(s,side):
        if Nose.S is None: A=Arc(SP,1.7,1); NZ.Surf.BODY=[(float(y),float(z)-float(NZ.sink(z))) for y,z in zip(A.Y,A.Z)]; Nose.S=NZ.Surf()
        s.s=side; s.c={}
    def z0(s,d): return float(s.S.z0(d))
    def r(s,d,th):
        k=(round(d,5),round(th,5))
        if k not in s.c: s.c[k]=float(s.S.r(d,th))
        return s.c[k]
    def P(s,d,th): d=max(0.,min(s.D,d)); r=s.r(d,th); return V((STIP-d,s.s*r*math.cos(th),s.z0(d)+r*math.sin(th)))
    def nrd(s,d,th):
        e=.012; a=s.P(min(s.D,d+e),th)-s.P(max(0,d-e),th); b=s.P(d,min(math.pi/2,th+e))-s.P(d,max(-math.pi/2,th-e)); n=a.cross(b)
        if n.length<1e-12: return V((1,0,0))
        n.normalize(); o=s.P(d,th)-V((STIP-d-.3,0,s.z0(d))); return n if n.dot(o)>0 else -n
    def pt(s,a,b,o): p=s.P(-a,b/s.K); return tuple(p-s.nrd(-a,b/s.K)*o) if o else tuple(p)
    def nr(s,a,b): return s.nrd(-a,b/s.K)
    def uv(s,a,b): return (a,b)
    def byY(s,d,y):
        """angle where the upper surface is y from the middle"""
        T=np.linspace(math.pi/2,.12,240); Y=s.S.r(d,T)*np.cos(T); i=int(np.argmax(Y>=y)) if (Y>=y).any() else 239
        return float(T[i-1]+(T[i]-T[i-1])*(y-Y[i-1])/(Y[i]-Y[i-1])) if i else math.pi/2
    def byZ(s,d,z):
        T=np.linspace(-1.45,1.5,300); Z=s.z0(d)+s.S.r(d,T)*np.sin(T); i=int(np.argmax(Z>=z)) if (Z>=z).any() else 299
        return float(T[i-1]+(T[i]-T[i-1])*(z-Z[i-1])/(Z[i]-Z[i-1])) if i else -1.45
    def by3(s,d,y,z): return math.atan2(z-s.z0(d),y)
class Lead:
    """side of the leading car, body and nose alike, by height; shift: moves the origin along the car"""
    def __init__(s,sd,shift=0.): s.N=Nose(sd); s.A=Arc(SP,1.7,sd); s.s=sd; s.x=shift
    def bz(s,z): return z
    def pt(s,a,b,o):
        x=a+s.x
        if x>XN: d=STIP-x; t=s.N.byZ(d,b); p=s.N.P(d,t)-s.N.nrd(d,t)*o
        else: p=V(s.A.pt(x,s.A.bz(b+float(NZ.sink(b))*ksink(x)),o)); p.z-=float(NZ.sink(p.z))*ksink(x)
        return (p.x-s.x,p.y,p.z)
    def nr(s,a,b):
        x=a+s.x
        if x>XN: d=STIP-x; return s.N.nrd(d,s.N.byZ(d,b))
        return s.A.nr(x,s.A.bz(b))
    def uv(s,a,b): return (a,b)
GZ=NZ.curve([0,.06,.2,.6,1.2,2,4,7,10],[.915,.950,.965,.957,.945,.930,.905,.875,GL])                 # foot of the white paint along the nose
# outlines on the nose, (d, half width) unless noted
FR=[(3.965,0),(4.005,.225),(4.20,.445),(4.50,.603),(5.00,.710),(5.55,.783),(5.98,.822),(6.17,.812),(6.29,.742),(6.15,.650),(5.89,.570),(5.52,.516),(5.30,.487),(5.17,.455),(5.03,.32),(4.965,.20),(4.945,0)]
WC=[(4.02,0),(4.06,.22),(4.255,.450),(4.55,.452),(4.85,.446),(5.115,.430),(4.955,.20),(4.92,0)]
WS_=[(4.49,.580),(4.95,.688),(5.55,.765),(5.99,.795),(6.125,.738),(5.965,.626),(5.64,.556),(5.20,.540),(4.76,.548)]
HL=[(1.49,1.232),(1.45,1.165),(1.38,1.040),(1.30,.935),(1.13,.898),(.96,.890),(.765,.906),(.585,.933),(.580,.950),(.697,1.033),(.87,1.135),(1.05,1.203),(1.21,1.228),(1.36,1.240)]
B1=[(3.86,1.975),(5.05,2.060),(6.55,2.180),(7.27,2.252),(7.86,2.178),(8.52,2.083),(7.80,2.066),(7.02,2.045),(5.92,2.022),(4.90,2.003)]    # (d, height)
B2=[(10.,L3),(8.95,L3),(7.32,2.016),(7.62,1.915),(8.26,L2),(10.,L2)]; B3=[(10.,L1),(8.56,L1),(8.78,L0),(10.,L0)]
J1=[(.37,0,1.60),(.385,.34,1.54),(.41,.55,1.478),(.449,.775,1.424),(.527,.978,1.376),(.55,1.10,1.30),(.54,1.18,1.20),(.514,1.205,1.10),(.476,1.216,.98),(.53,1.22,.80),(.70,1.20,.58)]; J2=[(.10,0,1.28),(.113,.314,1.245),(.137,.634,1.20),(.166,.831,1.154),(.20,.952,1.09),(.222,1.022,1.015),(.219,1.036,.958),(.24,1.03,.83),(.33,.98,.66)]
CD,DD=8.15,9.12                                                  # crew door and passenger door
def nose(m,g):
    ds=[0,.004,.015,.035,.07,.12,.19,.28,.40,.55,.72,.92,1.15,1.4,1.7,2.05,2.4,2.8,3.2,3.6,4.0,4.4,4.8,5.2,5.6,6,6.4,6.8,7.2,7.6,8,8.4,8.8,9.2,9.6,10.]; ds=sorted(ds+[(a+b)/2 for a,b in zip(ds,ds[1:]) if b-a>.24]+[STIP-8.02,STIP-7.98]); D=Nose.D
    for sd in(1,-1):
        N=Nose(sd); K=N.K; yy=lambda P,s=.08:[(-d,N.byY(d,y)*K) for d,y in densify(P,s)]; zz=lambda P,s=.12:[(-d,N.byZ(d,z)*K) for d,z in densify(P,s)]; G=lambda d:float(GZ(d)); arr=lambda P:np.array(P)
        fr,wc,ws,hl=yy(soft(FR+[],(0,len(FR)-1))),yy(soft(WC,(0,2,5,7))),yy(soft(WS_,(0,8))),yy(soft(HL)); b1,b2,b3=zz(soft(B1,(0,5),.12)),zz(B2),zz(B3); gl=[(-d,N.byZ(d,G(d))*K) for d in ds[1:]]; rl=[(-d,N.byY(d,y)*K) for d,y in((10.,1.34),(9.2,1.34),(8.62,1.30),(8.30,1.16),(8.16,.90),(8.08,.50))]+[(-8.05,math.pi/2*K)]; rt=rl+[(-D,math.pi/2*K)]; inn=lambda L,c:inpoly(np.array([c]),L)[0]
        def mat(a,b):
            c=(a,b)
            if -6.4<a<-3.8 and inn(fr,c): return 'wsg' if inn(wc,c) or inn(ws,c) else 'frm'
            if -1.6<a<-.5 and inn(hl,c): return 'hlg'
            if a<-3.8 and (inn(b1,c) or inn(b2,c) or inn(b3,c)): return 'navy'
            p=N.P(-a,b/K)
            if p.z<G(-a): return 'skg'
            return 'rooft' if a<-8 and inn(rt,c) else 'white'
        ar=lambda d,z:(-d,N.byZ(d,z)*K); out=[(-D,-1.40*K),(-6.87,-1.40*K)]+[ar(d,z) for d,z in((6.85,.318),(6.4,.320),(5.9,.324),(5.4,.330),(4.9,.336),(4.55,.340),(4.36,.330),(4.20,.305),(4.05,.265),(3.92,.225))]+[(-3.80,-math.pi/2*K),(-.0002,-math.pi/2*K),(-.0002,math.pi/2*K),(-D,math.pi/2*K)]
        pd=[(DD-DHW,1.29),(DD+DHW,1.29),(DD+DHW,3.02),(DD-DHW,3.02)]; pdl=zz(rrpoly(pd,.09)); hole=[pdl]
        regions(m,N,out,[q+q[:1] for q in(fr,wc,ws,hl,b1,b2,b3)]+[gl,rl]+[[(-d,q*K) for q in np.linspace(-1.5707,math.pi/2,40)] for d in ds[1:-1]]+[[(-d,q*K) for d in ds] for q in sorted([*np.linspace(-1.2,-.74,8),*np.linspace(-.70,-.10,18),*np.linspace(-.05,1.47,25)])],hole,mat)
        m.part(); tip=[N.P(.0002,t) for t in np.linspace(-math.pi/2,math.pi/2,25)]; c=V((STIP+.0004,0,G(0)))
        for a,b in zip(tip,tip[1:]): m.f([tuple(c),tuple(a),tuple(b)] if sd>0 else [tuple(c),tuple(b),tuple(a)],'skg' if (a.z+b.z)/2<G(0) else 'white')
        line=lambda L,r=.0030,mt='seam',h=.0008:m.tube([N.P(d,t)+N.nrd(d,t)*h for d,t in L],r,mt,4); cl=lambda P,s=.12,**k:line([(-a,b/K) for a,b in (lambda q:q+q[:1])(zz(P,s))],**k)
        for q in(wc,ws): line([(-a,b/K) for a,b in q]+([(-q[0][0],q[0][1]/K)] if q is ws else []),.004,'black',.001)
        line([(-a,b/K) for a,b in hl+hl[:1]],.0035,'black')
        rim(m,N,pdl,0,.09,'galv'); cl(rrpoly([(DD-DHW-.014,1.276),(DD+DHW+.014,1.276),(DD+DHW+.014,3.034),(DD-DHW-.014,3.034)],.10),r=.006,mt='seam')
        # headlamps: two round lamps in one bowl
        for d,y in((1.36,1.170),(1.25,1.035)): t=N.byY(d,y); c=N.P(d,t); n=N.nrd(d,t); m.lathe(c-n*.002,n,[(.070,.001),(.067,.006),(.058,.006),(.050,.002),(.040,.004),(0,.006)],['chrome','galvd','chrome','lens','lens'],20)
        for J in(J1,J2): line([(d,N.by3(d,y,z)) for (d,y,z) in [(a[0]+(b[0]-a[0])*k/4,a[1]+(b[1]-a[1])*k/4,a[2]+(b[2]-a[2])*k/4) for a,b in zip(J,J[1:]) for k in range(4)]+[J[-1]]],.0026)
        # small square opening in the foot, the plate over the bogie, the white cover, joints of the foot
        for a in(.50,): t=-math.asin(min(1,.40/float(N.r(.55,-.75)))); q=[(-(.40+u*.10),(t+v*.055)*K) for u,v in((0,-1),(1,-1),(1,1),(0,1))]; t0=math.atan2(-.41,a); q=[(-(.36+.05*u),(t0+.050*v)*K) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]; sheet(m,N,q,off=-.0015,mat='black')
        line([(d,N.byZ(d,z)) for d,z in densify([(2.62,.30),(2.95,.36),(3.30,.47),(3.68,.61),(4.10,.71),(4.60,.735),(7.55,.735)],.2)][:-1],.004); line([(d,N.byZ(d,G(d)-.012)) for d in np.linspace(2.2,9.98,40)],.003); [line([(d,t) for t in np.linspace(N.byZ(d,.40 if d>4.8 else .30),N.byZ(d,G(d)-.02),7)],.003) for d in(4.95,5.75,7.60)]; line([(6.85,t) for t in np.linspace(N.byZ(6.85,.325),N.byZ(6.85,.76),9)],.007,'black',.0)
        o=zz([(6.10-.045,.862),(6.10+.045,.862),(6.10+.045,.996),(6.10-.045,.996)],.1); sheet(m,N,o,off=-.0018,mat='black'); o=zz([(6.10-a,b+.012) for a,b in HOOK[::-1]],.1); sheet(m,N,o,off=-.045,mat='white'); rim(m,N,o,-.045,0,'white',outw=True)
        # crew door: rubber frame round at the top, pale inner frame, narrow window; hand rails in their slots
        q=rrpoly([(CD-.29,1.30),(CD+.29,1.30),(CD+.29,2.93),(CD-.29,2.93)],[.05,.05,.24,.24]); cl(q,r=.007,mt='seamw'); cl(rrpoly([(CD-.265,1.325),(CD+.265,1.325),(CD+.265,2.905),(CD-.265,2.905)],[.04,.04,.22,.22]),r=.003)
        q=zz(rrpoly([(CD-.185,2.155),(CD+.185,2.155),(CD+.185,2.875),(CD-.185,2.875)],[.09,.09,.18,.18]),.08); w=zz(rrpoly([(CD-.130,2.215),(CD+.130,2.215),(CD+.130,2.825),(CD-.130,2.825)],[.04,.04,.128,.128]),.08); sheet(m,N,q,off=-.004,mat='white'); rim(m,N,q,-.004,.001,'seamw',outw=True); sheet(m,N,w,off=-.0065,mat='bg'); q=zz([(CD-.24,1.262),(CD+.24,1.262),(CD+.24,1.290),(CD-.24,1.290)]); sheet(m,N,q,off=-.012,mat='steeld'); q=zz(rrpoly([(CD+.10,1.86),(CD+.20,1.86),(CD+.20,1.96),(CD+.10,1.96)],.01),.05); sheet(m,N,q,off=-.0015,mat='galv')
        for e in(7.735,8.60):
            q=zz([(e-.045,1.44),(e+.045,1.44),(e+.045,2.56),(e-.045,2.56)]); sheet(m,N,q,off=-.0012,mat='seamw'); q=zz([(e-.030,1.455),(e+.030,1.455),(e+.030,2.545),(e-.030,2.545)]); sheet(m,N,q,off=-.002,mat='black'); w=[N.P(e,N.byZ(e,z))+N.nrd(e,N.byZ(e,z))*.010 for z in np.linspace(1.47,2.53,10)]; m.tube(w,.012,'galv',6)
    N=Nose(-1); q=lambda d,y,h:(lambda t:N.P(d,t)+N.nrd(d,t)*h)(N.byY(d,y))          # wiper: two arms and an upright blade on the driver's side
    m.cyl(q(3.93,.02,-.01),q(3.93,.02,.055),.034,'black',12); m.box(tuple(q(3.90,.02,.012)),(.10,.16,.02),'black',.008)
    for o in(0,.05): m.tube([q(3.94+o,.03+o*.4,.055),q(4.14+o,.14,.060),q(4.38+o*1.6,.27,.050),q(4.58+o*2.2,.372,.035)],.009,'black',6)
    m.tube([q(d,.372,.016) for d in(4.40,4.55,4.70,4.85,4.97)],.0095,'black',5); m.cyl(q(4.55,.372,.02),q(4.72,.372,.02),.016,'black',8)
    m.box((5.4,0,.60),(2.9,2.6,.60),'cast',.02); m.box((8.0,0,1.10),(7.0,2.6,.24),'under',.01); m.prism([(10.9,.36),(12.9,.44),(12.7,.80),(10.9,.80)],'xz',-1.0,1.0,'cast',.02)
def slamps(red):
    m=MB()
    for sd in(1,-1):
        N=Nose(sd)
        for d,y in((1.36,1.170),(1.25,1.035)): t=N.byY(d,y); c=N.P(d,t); n=N.nrd(d,t); m.lathe(c+n*.007,n,[(.050 if not red else .036,0),(.030,.006),(0,.008)],'dtl' if red else 'dhl',18)
        if red: q=[(-d,N.byY(d,y)*N.K) for d,y in densify(soft([(1.44,1.205),(1.36,1.075),(1.27,.965),(1.10,.920),(.94,.910),(.77,.923),(.61,.945),(.72,1.033),(.88,1.125),(1.06,1.190),(1.22,1.215)]),.06)]; X=sorted({p[0] for p in q}); Z=[p[1] for p in q]; _sheet(m,N,q,off=-.004,mat='dtl',xs=[X[0]+(X[-1]-X[0])*k/12 for k in range(1,12)],zs=[min(Z)+(max(Z)-min(Z))*k/8 for k in range(1,8)])
    return m
def sleaf(S=None):
    m,g=MB(),MB(); S=S or Arc(SP,1.7,1); S.arc7=True; a=DHW-.008; o=rrect(-a,a,1.30,S.bz(3.03),.085); w=rrect(-.185,.185,2.42,3.00-.02,.13); zs=[L0,L1,L2,L3,2.3,2.55,2.75,2.9]; sheet(m,S,o,[w],.010,lambda x,b:'navy' if L0<b<L1 or L2<b<L3 else 'white',zs); rim(m,S,w,.010,.05,'black'); sheet(g,S,w,off=.016,mat='glass',zs=(2.55,2.75)); sheet(m,S,o,[w],.055,'iw',zs,inv=True); rim(m,S,o,.010,.055,'rubber',outw=True); return m,g
def spanto():
    """pantograph of the N700S (cars 5 and 12) between its two rounded screens, with the long smooth hoods before and behind it"""
    m=MB(); zr=lambda y:float(np.interp(-abs(y),-RS.Y[RK:],RS.Z[RK:])); RS=Arc(SP,1.7,1); RK=int(np.argmax(RS.Y))
    top=soft([(-2.62,3.40),(-2.15,3.62),(-1.45,4.02),(-.95,4.22),(-.45,4.285),(.20,4.29),(.95,4.24),(1.55,4.05),(2.05,3.70),(2.42,3.40)],(0,9),.10,False)
    for sd in(1,-1):
        f=lambda x,z,o:(x,sd*(1.265-.10*(z-3.4)/.9+o),z)
        for o,mt,s in((.022,'scr',1),(-.022,'scri',-1)):
            q=[f(x,z,o) for x,z in top]; lo=[f(x,3.38,o) for x,z in top]; m.part()
            for i in range(len(q)-1):
                k=[lo[i],lo[i+1],q[i+1],q[i]]; n=(V(k[1])-V(k[0])).cross(V(k[2])-V(k[0])); m.f(k if n.y*sd*s>0 else k[::-1],mt)
        m.part(); m.tube([f(x,z,0) for x,z in top],.026,'scr',8)
        for x in(-1.7,-.8,.1,1.0,1.75): m.box((x,sd*1.20,3.72),(.05,.06,.62),'steeld',.006)
    for a,b,pk in((-7.0,-2.35,-2.75),(7.2,2.25,2.70)):          # hoods: they rise slowly from the roof and end in a rounded face towards the pantograph
        N=26; X=[a+(b-a)*(i/N) for i in range(N+1)]; R=[]
        for x in X:
            u=(x-a)/(b-a); h=.50*ss(0,.90,u)*(1-.55*max(0,(u-.93)/.07)**2); w=.74+.10*ss(0,.6,u); L=[]
            for j in range(13): y=-w+2*w*j/12; e=abs(y)/w; L.append((x,y,zr(y)-.01+(h+.012)*(1-e**3.6)))
            R.append(L)
        m.part()
        for P,Q in zip(R,R[1:]):
            for j in range(12): k=[P[j],Q[j],Q[j+1],P[j+1]]; n=(V(k[1])-V(k[0])).cross(V(k[2])-V(k[0])); m.f(k if n.z>0 else k[::-1],'rooft2')
        m.part(); E=R[-1]; k=E+[(E[0][0],E[-1][1],zr(E[-1][1])-.02),(E[0][0],E[0][1],zr(E[0][1])-.02)]; n=(V(k[4])-V(k[0])).cross(V(k[8])-V(k[0])); m.f(k if n.x*(-1 if b>0 else 1)>0 else k[::-1],'rooft2')
        x=a+(b-a)*.80; i=round(.80*N); m.tube([tuple((c+d)/2 for c,d in zip(p,q)) for p,q in zip(R[i],R[i+1])],.005,'seam',4)  # between two rows of corners, so that no corner lies inside the tube and turns dark
    m.box((0,0,3.60),(4.5,1.75,.05),'rooft2',.015)
    for x in(-.9,.7):
        for y in(-.42,.42): GE.insul(m,x,y,3.62,.32,.090)
    m.box((-.1,0,3.97),(1.95,.20,.10),'white',.035); m.box((-.9,0,3.96),(.16,1.02,.08),'white',.03); m.box((.7,0,3.96),(.16,1.02,.08),'white',.03); m.box((.45,0,4.02),(.62,.34,.12),'castl',.05)
    # single arm with its thick joint, plain head bar with striped horns
    zt=5.012-.02; q=[(.50,4.06),(-.78,4.42)]; m.cyl((q[0][0],0,q[0][1]),(q[1][0],0,q[1][1]),.065,'castl',12,r1=.050); m.cyl((.38,.10,4.02),(-.62,.10,4.30),.016,'steeld',8); m.lathe((q[1][0],-.11,q[1][1]),(0,1,0),[(0,0),(.085,.005),(.095,.03),(.095,.19),(.085,.215),(0,.22)],'castl',18); m.cyl((q[1][0],0,q[1][1]),(.46,0,zt-.20),.050,'castl',12,r1=.034); m.cyl((-.70,.07,4.40),(.40,.07,zt-.24),.011,'steeld',6)
    m.lathe((.47,0,zt-.235),(0,0,1),[(0,0),(.055,.01),(.085,.06),(.080,.13),(.045,.175),(0,.18)],'castl',16); m.box((.47,0,zt-.022),(.30,1.05,.044),'castl',.012); [m.box((.47+e*.07,0,zt+.004),(.050,1.03,.012),'steeld',.002) for e in(-1,1)]
    for s in(1,-1):
        h=soft([(.47,s*.52,zt-.02),(.47,s*.68,zt-.035),(.47,s*.82,zt-.10),(.47,s*.93,zt-.215)],(0,3),.045,False); 
        for i,(a,b) in enumerate(zip(h,h[1:])): m.cyl(a,b,.013,'hyel' if i%2 else 'black',7)
    return m
def sbogie():
    """bogie of the N700S: wheelbase 2.5 m, frame outside the wheels, axle boxes on level arms, motors between the wheels"""
    m=MB()
    for s in(1,-1):
        y=s*1.02; m.prism([(-1.05,.46),(-.62,.40),(.62,.40),(1.05,.46),(1.05,.62),(.70,.66),(-.70,.66),(-1.05,.62)],'xz',y-.08,y+.08,'castl',.02)
        for e in(1,-1):
            x=e*1.25; m.lathe((x,y-s*.10,.43),(0,s,0),[(0,0),(.155,0),(.165,.02),(.165,.18),(.14,.215),(.075,.225),(.07,.245),(0,.245)],'castl',18); m.box((x-e*.42,y,.45),(.62,.10,.13),'castl',.03); m.tube([(x+.10*math.cos(i*.7)*1.0,y+.10*math.sin(i*.7),.60+i*.0045) for i in range(46)],.017,'galvd',5); m.box((x,y,.84),(.30,.24,.05),'castl',.015); m.cyl((x-e*.30,y+s*.13,.40),(x-e*.30,y+s*.13,.80),.036,'galvd',9); m.box((x+e*.20,s*.745,.55),(.10,.13,.26),'cast',.02)
        m.lathe((0,s*.98,.66),(0,0,1),[(0,0),(.25,0),(.29,.05),(.29,.11),(.25,.17),(.22,.24),(0,.24)],'rubber',20); m.cyl((-.95,s*1.24,.62),(.35,s*1.24,.62),.045,'galv',10); m.cyl((-.10,s*1.24,.62),(.35,s*1.24,.62),.056,'galvd',10)
    for x in(-.30,.30): m.cyl((x,-1.0,.53),(x,1.0,.53),.095,'castl',14)
    for e in(1,-1): m.cyl((e*.72,-.34*e-.27,.50),(e*.72,-.34*e+.37,.50),.235,'cast',18); m.box((e*.80,e*.40,.47),(.55,.20,.44),'castl',.05)
    m.box((0,0,.70),(.5,.42,.34),'cast',.04); return m
def swheel():
    m=MB(); R_=.43
    for s in(1,-1): m.lathe((0,s*.69,0),(0,s,0),[(.10,-.03),(.30,.02),(.345,-.012),(.440,-.012),(R_+.028,.004),(R_+.026,.020),(R_+.004,.034),(R_,.060),(R_-.003,.112),(R_-.012,.122),(.355,.120),(.335,.090),(.13,.085),(.115,.105),(0,.105)],['cast','cast','steel','steel','steel','steel','steel','steel','steel','cast','cast','cast','cast','cast'],40)
    m.cyl((0,-.70,0),(0,.70,0),.095,'castl',18)
    for y in(-.30,.30): m.lathe((0,y,0),(0,1,0),[(.10,-.055),(.34,-.055),(.34,-.03),(.18,-.02),(.18,.02),(.34,.03),(.34,.055),(.10,.055)],'steeld',30)
    for k in range(6): a=k*math.pi/3; [m.cyl((.215*math.cos(a),s*.772,.215*math.sin(a)),(.215*math.cos(a),s*.786,.215*math.sin(a)),.020,'galvd',7) for s in(1,-1)]
    return m
# ---------------- letters and signs, each kind a part of its own so that one body serves every car ----------------
def tag(fn): m=MB(); fn(m); return m
def both(name,x,z,w,h,Sf=lambda sd:Side(prof,sd),n=1,off=-.004,only=(1,-1),mir=False):
    def f(m):
        for sd in only: picside(m,name,Sf(sd),x*(sd if mir else 1),z,w,h,off,n)
    return f
def front(ty):
    F=F33 if ty!='c' else F31
    def f(m):
        if ty!='c': picface(m,'jr',F,1.069,1.859,.195,.119,-.003); picface(m,'ejrc',F,.538,1.826,.765,.0716,-.003)
        else: picface(m,'jr',F,1.09,1.580,.235,.143,-.003)
    return f
def SS(sd): S=Arc(SP,1.7,sd); S.arc7=True; return S
def shinkansen():
    F=lambda k:(lambda sd:Lead(sd)) if k=='sc' else SS; r={}; no={'sc':[-8.675,5.10],'sm':[-11.11,11.11],'so':[-8.43,11.11],'sg':[-11.11,11.11]}
    big=lambda name,x,z,w,h,k,n=1:(lambda m:[arcside(m,name,F(k)(sd),x,F(k)(sd).bz(z),w,h,-.003,n) for sd in(1,-1)])
    for k,X in no.items():
        W=LAY[k]['w']; lo,hi=W[-1]-.03,W[0]+.03; r['sB'+k[1]]=lambda m,k=k,X=X:[arcside(m,'noN',F(k)(sd),x,F(k)(sd).bz(2.965),.255,.270,-.003) for sd in(1,-1) for x in X]; r['sX'+k[1]]=lambda m,k=k,X=X:[arcside(m,'nosm',F(k)(sd),x,F(k)(sd).bz(2.735),.185,.185,-.003) for sd in(1,-1) for x in X]
        r['sL'+k[1]]=big('ledN',lo,2.975,.765,.227,k); r['sl'+k[1]]=big('ledR',hi,2.985,.36,.116,k); r['sR'+k[1]]=big('ser',lo-.07,1.36,.54,.070,k); r['sJ'+k[1]]=big('jrc',lo+.19,1.362,.20,.122,k)
    # the other end of the train: large sign beside the nose
    k='sc'; W=LAY[k]['w']; r['sLb']=big('ledN',W[0]+.03,2.975,.765,.227,k); r['slb']=big('ledR',W[-1]-.03,2.985,.36,.116,k); r['sRb']=big('ser',W[0]+.03-.07,1.36,.54,.070,k); r['sJb']=big('jrc',W[0]+.03+.19,1.362,.20,.122,k)
    r['sGc']=big('n7s',-10.73,2.605,1.64,.79,'sc',2); r['sGo']=big('n7s',-10.62,2.605,1.64,.79,'so',2); return r
TAGS=dict(tF3=tag(lambda m:picface(m,'ledF',F33,0,3.297,.95,.2375,-.0105,10)),tK3=tag(lambda m:picface(m,'run',F33,-.915,2.207,.40,.126,-.004,4)),tWa=tag(front('a')),tWb=tag(front('b')),tF1=tag(lambda m:picface(m,'ledG',F31,0,3.310,.80,.244,-.0105,8)),tK1=tag(lambda m:picface(m,'run',F31,-.915,2.235,.42,.132,-.004,4)),tWc=tag(front('c')),
 tU3=tag(lambda m:picface(m,'set',F33,-1.057,2.41,.21,.092,-.003,3)),tU1=tag(lambda m:picface(m,'set',F31,-1.06,2.440,.20,.0875,-.003,3)),
 tS=tag(both('ledS',0,3.125,.54,.122,off=-.003)),tR=tag(both('ser',.02,1.195,.80,.1025,off=-.0025)),tWj=tag(both('jr',-4.87,1.60,.30,.183,off=-.0025)),tN=tag(both('noC',-8.47,2.74,.115,.115,off=-.003)),
 gS=tag(both('ledS',-7.85,3.097,.50,.113,lambda sd:Arc(GP,1.7,sd),off=-.0045,mir=True)),gR=tag(both('ser',7.06,1.236,.78,.10,lambda sd:Arc(GP,1.7,sd),off=-.0025,mir=True)),gN=tag(lambda m:[both('noC',x,2.940,.115,.115,lambda sd:Arc(GP,1.7,sd),off=-.003)(m) for x in(5.21,-5.21)]),
 gC=tag(lambda m:[both('clov',x,2.820,.30,.42,lambda sd:Arc(GP,1.7,sd),off=-.003)(m) for x in(4.90,-4.90)]),
 # Shinkansen: car number and no-smoking mark by each doorway, large sign at the Tokyo end, small one at the other, number of the car under the large sign
 **{k:tag(f) for k,f in shinkansen().items()})
def once(f):
    r=[]
    def g():
        if not r: r.append(f())
        return r[0]
    return g
PARTS={}
for k,f in dict(am=lambda:commuter('a',False),ac=lambda:commuter('a',True),bm=lambda:commuter('b',False),bc=lambda:commuter('b',True),cm=lambda:commuter('c',False),cc=lambda:commuter('c',True),al=lambda:leaf('a'),bl=lambda:leaf('b'),cl=lambda:leaf('c'),gm=double,gn=lambda:double(5),gl=gleaf,sm=lambda:shin('sm'),so=lambda:shin('so'),sg=lambda:shin('sg'),sc=lambda:shin('sc'),sl=sleaf,sf=lambda:sleaf(Lead(1,5.73))).items():
    o=once(f); PARTS[k]=lambda o=o:o()[0]; PARTS[k+'_']=lambda o=o:o()[1]
PARTS.update(bfM=lambda:bogie33(True),bfT=lambda:bogie33(False),rfb=roofbox,**{'u'+k+('o' if o else 'n'):(lambda k=k,o=o:under33(k,o)) for k in 'VSTC' for o in(0,1)},sbg=sbogie,swh=swheel,pan=pantograph,gan=GE.gangway,spa=spanto,h3=lambda:lamps('3',False),t3=lambda:lamps('3',True),h1=lambda:lamps('1',False),t1=lambda:lamps('1',True),hs=lambda:slamps(False),ts=lambda:slamps(True)); PARTS.update({k:(lambda v=v:v) for k,v in TAGS.items()})
