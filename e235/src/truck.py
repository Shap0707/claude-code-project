"""Running gear DT80 / TR264 in full detail. Sizes were measured in the photograph of the DT80 (camera recovered from the wheels),
the ladder guard, the pivot bracket and the axle-end devices follow the side photographs of trains in service.
Every part that moves on its own is a mesh of its own. Bogie frame: x along the track, y across, z up from the rail head."""
from gear import *
AT=json.load(open(TEX+'gear_atlas.json')); WB,RW,YS=1.05,.43,1.02; PV=(.548,.43)
#        tile      colour (linear)       rough metal share of brake dust
GM=dict(frame=('paint',(.150,.160,.168),.50,0,.80), cast=('cast',(.138,.147,.155),.56,0,.82), dark=('cast',(.040,.041,.043),.60,0,.70), rubb=('rub',(.021,.021,.022),.60,0,.34), rubp=('paint',(.020,.020,.021),.66,0,.42), hose=('paint',(.026,.025,.025),.55,0,.45),
 dish=('paint',(.012,.012,.013),.24,0,.30), steel=('mach',(.56,.55,.53),.30,1,.10), zinc=('paint',(.40,.40,.39),.42,1,.40), bright=('paint',(.62,.63,.63),.34,1,.12), white=('paint',(.80,.80,.78),.45,0,.12), yel=('paint',(.80,.52,.03),.45,0,.15), shoe=('cast',(.120,.062,.040),.88,0,.55), disc=('mach',(.42,.40,.37),.34,1,.16),
 tread=('mach',(.62,.61,.60),.17,1,.0), wheel=('wheel',(.225,.200,.185),.60,0,.22), wheeli=('cast',(.075,.070,.066),.66,0,.60), axle=('cast',(.060,.060,.060),.55,0,.55), blur=('paint',(.40,.41,.41),.50,0,.30), brass=('paint',(.55,.36,.12),.35,1,.25), dec=('dec',(1,1,1),.42,0,.10), decp=('dec',(.17,.18,.19),.56,0,.70))
MIRY,MIRX=Matrix.Scale(-1,4,V((0,1,0))),Matrix.Scale(-1,4,V((1,0,0)))
def arc(cx,cz,r,a0,a1,n): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def rnd(poly,r,n=4):
    """round the corners of a polygon; r: one radius or one for each corner"""
    o=[]; N=len(poly)
    for i in range(N):
        a,b,c=V((*poly[i-1],0)),V((*poly[i],0)),V((*poly[(i+1)%N],0)); q=r[i] if isinstance(r,(list,tuple)) else r; e,f=(a-b),(c-b); q=min(q,e.length*.45,f.length*.45)
        if q<1e-4: o.append((b.x,b.y)); continue
        p0,p1=b+e.normalized()*q,b+f.normalized()*q
        for k in range(n+1): t=k/n; p=p0*(1-t)**2+b*2*t*(1-t)+p1*t*t; o.append((p.x,p.y))
    return o
def emit(m,F,mat,uv=None):
    """closed or nearly closed set of faces, turned outwards"""
    c=V((0,0,0)); k=0
    for q in F:
        for p in q: c+=V(p); k+=1
    c/=k; v=0.
    for q in F:
        p=[V(a)-c for a in q]
        for i in range(1,len(p)-1): v+=p[0].dot(p[i].cross(p[i+1]))
    m.part()
    for i,q in enumerate(F): u=uv[i] if uv else None; m.f(q if v>0 else q[::-1],mat if isinstance(mat,str) else mat[i],u if (v>0 or u is None) else u[::-1])
def loft(m,S,mat,caps=(1,1)):
    F=[]; n=len(S[0])
    for a,b in zip(S,S[1:]): F+=[[a[i],a[(i+1)%n],b[(i+1)%n],b[i]] for i in range(n)]
    if caps[0]: F.append(list(S[0])[::-1])
    if caps[1]: F.append(list(S[-1]))
    emit(m,F,mat)
def inset(poly,d):
    n=len(poly); r=[]; A=sum(poly[i-1][0]*poly[i][1]-poly[i][0]*poly[i-1][1] for i in range(n)); sg=1 if A>0 else -1
    for i in range(n):
        a,q,c=V(poly[i-1]).to_2d(),V(poly[i]).to_2d(),V(poly[(i+1)%n]).to_2d(); e=(q-a); f=(c-q); e=e.normalized() if e.length>1e-9 else f.normalized(); f=f.normalized() if f.length>1e-9 else e; n1=V((-e.y,e.x))*sg; n2=V((-f.y,f.x))*sg; r.append(tuple(q+(n1+n2)*d/max(.35,1+n1.dot(n2))))
    return r
def slab(m,poly,pl,lo,hi,mat,r=.008,k=3,both=False):
    """plate with a rounded edge at hi (and at lo)"""
    mp={'xz':lambda a,c,h:(a,h,c),'xy':lambda a,c,h:(a,c,h),'yz':lambda a,c,h:(h,a,c)}[pl]; sg=1 if hi>lo else -1; L=[]
    if both: L+=[(r*(1-math.sin(t)),lo+sg*r*(1-math.cos(t))) for t in[math.pi/2*i/k for i in range(k)]]
    else: L+=[(0,lo)]
    L+=[(r*(1-math.cos(t)),hi-sg*r*(1-math.sin(t))) for t in[math.pi/2*i/k for i in range(k+1)]]
    loft(m,[[mp(a,c,h) for a,c in (inset(poly,d) if d>1e-6 else poly)] for d,h in L],mat)
def ring(m,c,ax,R,r,mat,n=36,k=8,seed=None):
    """ring; with a seed it is a hand-laid weld bead"""
    ax=V(ax).normalized(); u=V((0,0,1)) if abs(ax.z)<.9 else V((1,0,0)); u=(u-ax*u.dot(ax)).normalized(); w=ax.cross(u); g=np.random.default_rng(seed or 0); n=n if seed is None else int(n*1.6); f=g.random(8)*6.283; A=np.arange(n)*2*math.pi/n; j=.5+(0 if seed is None else 1)*(.22*np.sin(3*A+f[0])+.16*np.sin(7*A+f[1])+.12*np.sin(17*A+f[2])); w2=1+(0 if seed is None else 1)*(.06*np.sin(23*A+f[3])+.05*np.sin(41*A+f[4])+.07*np.sin(5*A+f[5]))
    m.tube([V(c)+(u*math.cos(2*math.pi*i/n)+w*math.sin(2*math.pi*i/n))*(R+(j[i]-.5)*r*.30) for i in range(n)],[r*w2[i] for i in range(n)] if seed is not None else r,mat,k,closed=True)
def bead(m,pts,r,mat='frame',closed=False,seed=1,step=.014):
    P=[V(p) for p in pts]; P=P+[P[0]] if closed else P; D=[0.]
    for a,b in zip(P,P[1:]): D.append(D[-1]+(b-a).length)
    n=max(3,round(D[-1]/step)); g=np.random.default_rng(seed).random(2*n+4); g=(g[:-1]+g[1:])/2; o=[]; k=0
    for i in range(n if closed else n+1):
        d=D[-1]*i/n
        while k<len(D)-2 and D[k+1]<d: k+=1
        o.append(P[k].lerp(P[k+1],(d-D[k])/max(1e-9,D[k+1]-D[k])))
    m.tube(o,[r*(.82+.36*g[i]) for i in range(len(o))],mat,6,closed=closed)
def bolt(m,p,ax,af=.030,h=.0125,mat='zinc',w=True,mark=None,rot=0.):
    p=V(p); ax=V(ax).normalized(); r=af/2/math.cos(math.pi/6); u=V((0,0,1)) if abs(ax.z)<.9 else V((1,0,0)); u=(u-ax*u.dot(ax)).normalized(); u=Matrix.Rotation(rot,3,ax)@u
    if w: m.lathe(p,ax,[(0,0),(af*.66,0),(af*.66,.0028),(0,.0028)],mat,18); p=p+ax*.0028
    m.lathe(p,ax,[(r,0),(r,h*.82),(r*.86,h),(0,h)],mat,6,ref=u)
    if mark: q=ax.cross(u); a=p+ax*(h+.0004); m.part(); m.f([a-q*.0022,a+q*.0022,a+q*.0022+u*af*.62,a-q*.0022+u*af*.62] if (q*2).cross(u).dot(ax)>0 else [a-q*.0022+u*af*.62,a+q*.0022+u*af*.62,a+q*.0022,a-q*.0022],mark); b=a+u*af*.62
def pic(m,reg,a,b,c,d): m.part(); m.f([a,b,c,d],'dec:'+reg if not reg.startswith('em') else 'decp:'+reg,[(0,0),(1,0),(1,1),(0,1)])     # corners from the lower left, anticlockwise
class Pl:
    """flat drawing plane y = const for sheets with holes"""
    def __init__(s,y): s.y=y
    def pt(s,a,b,o): return (a,s.y-o,b)
    def nr(s,a,b): return V((0,1,0))
    def uv(s,a,b): return (a,b)
def smooth(X,Y,w=.055):
    g=np.linspace(-1.35,1.35,541); y=np.interp(abs(g),X,Y); k=max(1,int(w/.005)); ker=np.hanning(2*k+1); ker/=ker.sum(); y=np.convolve(np.pad(y,k,'edge'),ker,'valid'); return lambda x: float(np.interp(x,g,y))
ztop=smooth([0,.15,.25,.35,.45,.55,.65,.75,.88,1.3],[.708,.710,.727,.752,.780,.803,.819,.828,.830,.830]); zbot=smooth([0,.07,.134,.22,.305,.45,.55,.634,.70,.80,.86,.93,1.3],[.394,.395,.403,.421,.446,.508,.553,.588,.606,.620,.621,.617,.617],.04)

# ================= frame =================
def beam(m):
    Y0,Y1=.735,.950; S=[]
    for i in range(61):
        x=-.905+1.81*i/60; zt,zb=ztop(x),zbot(x); R=.026
        S.append([(x,Y1+.013,zb),(x,Y1+.013,zb+.011),(x,Y1,zb+.0125)]+[(x,Y1-R+R*math.cos(a),zt-R+R*math.sin(a)) for a in np.linspace(0,math.pi/2,6)]+[(x,Y0+R-R*math.sin(a),zt-R+R*math.cos(a)) for a in np.linspace(0,math.pi/2,4)]+[(x,Y0,zb+.0125),(x,Y0-.013,zb+.011),(x,Y0-.013,zb)])
    loft(m,S,'frame',(0,0)); bead(m,[(x,Y1+.0012,zbot(x)+.0135) for x in np.linspace(-.90,.90,60)],.0042,seed=3)
def corner(m):
    """one end of the side beam, drawn for +x +y"""
    x0,x1,F=.884,1.183,1.031
    plan=[(x0+.006,.70),(x0+.006,F)]+[(1.133+.05*math.sin(t),F-.05+.05*math.cos(t)) for t in np.linspace(0,math.pi/2,7)]+[(x1,.70)]; slab(m,plan,'xy',.630,.8735,'frame',.004,2)
    top=[(x0+.05,.70),(x0+.05,F+.011)]+[(1.133+.055*math.sin(t),F-.044+.055*math.cos(t)) for t in np.linspace(0,math.pi/2,7)]+[(x1+.005,.70)]; slab(m,top,'xy',.8735,.887,'frame',.004,2)
    o=[(x0,.613)]+arc(x0+.056,.831,.056,180,90,7)+[(1.133,.887)]; i=[(1.133,.859),*arc(x0+.056,.831,.028,90,180,5),(x0+.028,.613)]; slab(m,o+i,'xz',.722,F+.0115,'frame',.0035,2)
    bead(m,[(x0+.032,F+.001,z) for z in np.linspace(.632,.825,12)]+[(a,F+.001,b) for a,b in arc(x0+.056,.831,.0235,180,90,4)]+[(x,F+.001,.8545) for x in np.linspace(.96,1.128,10)],.0052,seed=5)
    slab(m,rnd([(x0+.004,.613),(x0+.022,.612),(.945,.621),(1.070,.625),(1.108,.637),(1.133,.640),(1.133,.670),(x0+.004,.670)],[0,.006,.02,.02,.012,0,0,0]),'xz',.985,F-.001,'frame',.003,2)
    m.box((.872,.9525,(zbot(.872)+.028+ztop(.872)-.03)/2),(.030,.012,ztop(.872)-zbot(.872)-.062),'frame',.004)                       # welded butt joint
    bead(m,[(.872,.958,z) for z in np.linspace(zbot(.872)+.035,ztop(.872)-.036,14)],.0085,seed=8,step=.011)
    slab(m,rnd(rect(1.014,1.056,.705,.841),.010),'xz',F-.004,F+.021,'cast',.004,2); bead(m,[(a,F+.001,b) for a,b in rnd(rect(1.012,1.058,.703,.843),.012)],.0050,'cast',True,11)      # H-shaped lifting lug
    slab(m,rnd(rect(1.036,1.082,.764,.804),.004),'xz',F+.015,F+.041,'cast',.003,2); slab(m,rnd(rect(1.066,1.093,.728,.828),.004),'xz',F+.016,F+.050,'cast',.004,2)
    slab(m,rnd(rect(x1-.012,1.304,.640,.866),[0,.012,.012,0]),'xz',.930,.944,'frame',.002,1); bead(m,[(x1+.002,.946,z) for z in np.linspace(.646,.86,16)],.005,seed=13)     # link of the wheelset lifting stop
    slab(m,rnd(rect(1.222,1.298,.672,.842),.008),'xz',.942,.983,'cast',.004,2); bead(m,[(a,.947,b) for a,b in rnd(rect(1.219,1.301,.669,.845),.010)],.0055,'cast',True,17)
    slab(m,rnd([(1.236,.832),(1.236,.40)],0)+arc(1.262,.345,.0325,170,370,12)+[(1.288,.40),(1.288,.832)],'xz',.982,1.005,'frame',.003,2)
    for z,q in((.766,.4),(.696,-.3)): bolt(m,(1.262,1.005,z),(0,1,0),.034,.0145,'zinc',mark='white',rot=q)
    m.lathe((1.263,.70,.345),(0,1,0),[(0,.02),(.0165,.02),(.0165,.06),(.0205,.06),(.0205,.27),(.017,.272),(.017,.282)],'rubp',18); m.lathe((1.263,1.005,.345),(0,1,0),[(.034,0),(.034,.005),(.031,.007),(.0215,.007),(.0215,.019),(.019,.022),(0,.022)],'zinc',22)
    m.lathe((WB,.845,.62),(0,0,1),[(.112,.0),(.122,.0),(.122,.05)],'frame',30)
    # foot of the axle-beam pivot, welded under the beam
    pc=rnd([(.622,.545),(.449,.476),(.472,.441),(.481,.413),(.531,.415),(.531,.470),(.574,.470),(.574,.417),(.621,.419),(.637,.473)],[.01,.01,.01,.004,.002,.004,.004,.002,.006,.02],3); slab(m,pc,'xz',.935,.964,'frame',.003,2); slab(m,[(.63,.56),(.44,.50),(.47,.42),(.63,.42)],'xz',.722,.742,'frame',.002,1)
    bead(m,[(.62,.962,.549),(.56,.962,.527),(.50,.962,.504),(.45,.962,.482)],.005,seed=19); m.box((.5525,.957,.4355),(.040,.052,.066),'cast',.006); m.box((.5525,.985,.4355),(.036,.008,.058),'cast',.003); m.lathe((.5525,.9893,.436),(0,1,0),[(0,.0),(.004,.0),(.004,.0012),(0,.0012)],'zinc',8)
    for a in(-.034,.034): bolt(m,(.5525+a,.958,.4015),(0,0,-1),.013,.007,'zinc',w=False)
    m.box((.5525,.958,.401),(.092,.018,.007),'zinc',.001)
    m.lathe((PV[0],.735,PV[1]),(0,1,0),[(.030,0),(.066,0),(.070,.004),(.070,.196),(.067,.200),(.030,.200)],'cast',28)
def centre(m):
    """outrigger that carries the air spring: the ends of the two cross tubes show in its face"""
    def outline(rb,xt,zt,a0,a1,sag):
        R=[(x,zt+sag*(1-(x/xt)**2)) for x in np.linspace(-xt,xt,11)]; Rr=arc(.223,.59,rb,a0,a1,15); L=[(-a,b) for a,b in Rr[::-1]]; z=Rr[-1][1]; return R+Rr+[(x,z) for x in np.linspace(Rr[-1][0],L[0][0],9)[1:-1]]+L
    A=outline(.128,.292,.722,46,-97,0); B=outline(.0875,.240,.725,58,-95,0); mix=lambda t:[(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t) for a,b in zip(A,B)]; S=[]
    for y,t,d in((.930,0,0),(.965,.06,0),(1.02,.32,0),(1.08,.62,0),(1.14,.90,0),(1.176,1,0),(1.186,1,.0035),(1.192,1,.011),(1.193,1,.020)): S.append([(a,y,b) for a,b in inset(mix(t),d)])
    loft(m,S,'cast',(0,1)); bead(m,[(a*1.004,.953,.59+(b-.59)*1.01) for a,b in A[9:]+A[:2]],.0085,'cast',True,23,.018)
    for e in(1,-1): c=(e*.223,1.193,.590); ring(m,c,(0,1,0),.0715,.0115,'cast',44,8,31+e); m.lathe(c,(0,1,0),[(.066,.004),(.0585,.0045),(.0565,.0015),(0,.0015)],'frame',40)
    cv=rnd([(-.055,.557),(-.041,.541),(.119,.539),(.134,.554),(.136,.640),(.122,.655),(-.041,.656),(-.055,.641)],.004,2); H=(.039,.5945); hole=arc(H[0],H[1],.0415,0,350,35)
    L=[(0,1.1900),(0,1.2135),(.0008,1.2150),(.0025,1.2160)]; Q=[[(a,h,b) for a,b in (inset(cv,d) if d else cv)] for d,h in L]; loft(m,Q,'cast',(1,0)); sheet(m,Pl(1.2160),inset(cv,.0025),[hole],0,'cast')
    m.lathe((H[0],1.2160,H[1]),(0,1,0),[(.0415,0),(.0402,-.0012),(.0380,-.0120),(.0350,-.0150),(0,-.0150)],'cast',34); bead(m,[(a,1.1935,b) for a,b in inset(cv,-.0035)],.0062,'cast',True,37)
    for a,b in((-.034,.635),(.110,.634),(-.034,.559),(.108,.558)): m.lathe((a,1.2160,b),(0,1,0),[(.0135,0),(.0125,.0012),(0,.0012)],'brass',18); m.box((a,1.2174,b),(.021,.0006,.0036),'dark',0)
    slab(m,rnd(rect(-.043,.050,.650,.702),.007),'xz',1.190,1.2075,'cast',.003,2); bead(m,[(-.0465,1.1935,.660),(-.0465,1.1935,.700),(-.040,1.1935,.7055),(.047,1.1935,.7055),(.0535,1.1935,.700),(.0535,1.1935,.664)],.006,'cast',False,41)      # strap that holds down the spring seat
    slab(m,[(-.031,.660),(.040,.660),(.040,.690),(.0195,.692),(.0195,.776),(-.0125,.776),(-.0125,.692),(-.031,.690)],'xz',1.2075,1.2135,'frame',.001,1)
    for a in(-.0165,.0265): bolt(m,(a,1.2135,.674),(0,1,0),.017,.009,'zinc',mark='white',rot=.3)
    m.lathe((.007,1.10,.505),(0,0,-1),[(.034,0),(.034,.014),(.030,.018),(.020,.020)],'cast',24); bolt(m,(.007,1.10,.487),(0,0,-1),.030,.024,'zinc',w=True)
    m.lathe((0,YS,.0),(0,0,1),[(.10,.700),(.180,.700),(.1815,.712),(.180,.723),(.167,.7245),(.167,.7345),(.161,.736),(.161,.7475),(.1645,.749),(.1645,.7575),(.158,.759),(.150,.760),(.150,.792),(0,.792)],['cast']*3+['frame']*2+['rubp']*3+['frame']*2+['rubp']*3,48)
    for e in(1,-1): m.box((e*.300,.86,ztop(.30)+.034),(.020,.034,.080),'dark',.003); m.box((e*.166,YS+.075,.742),(.020,.030,.012),'frame',.002)
def guard(m):
    """ladder-shaped guard of the levelling rod (trains in service) and the arm of its lower joint, on the side towards the car end"""
    slab(m,rnd(rect(.366,.584,.418,.690),.012),'xz',.950,.9575,'frame',.002,1); bead(m,[(a,.9515,b) for a,b in rnd(rect(.363,.587,.415,.693),.014)],.0055,'frame',True,43)
    for x in(.3745,.5745): slab(m,[(.957,.432),(1.085,.385),(1.186,.385),(1.186,.892),(1.150,.862),(1.150,.846),(1.156,.836),(1.112,.790),(1.112,.520),(1.050,.575),(.957,.655)],'yz',x-.0045,x+.0045,'frame',.001,1); bead(m,[(x+.006,.960,z) for z in np.linspace(.44,.65,14)],.004,'frame',False,47)
    for z in(.735,.400): m.box((.4745,1.182,z),(.192,.008,.026),'frame',.002)
    for z in(.652,.590): bolt(m,(.440,.9575,z),(0,1,0),.026,.014,'yel',w=False,rot=.2); m.lathe((.440,.9715,z),(0,1,0),[(.0075,0),(.0075,.006),(0,.006)],'zinc',12)
    slab(m,rnd([(.957,.520),(.957,.470),(1.085,.405),(1.135,.405),(1.135,.421),(1.098,.438),(.990,.520)],[0,0,.03,.004,.004,.03,.01]),'yz',.4655,.4845,'frame',.002,1)
def bracket(m):
    """forked bracket in front of the other beam pivot (trains in service)"""
    slab(m,rnd([(-.401,.436),(-.452,.496),(-.464,.492),(-.474,.452),(-.545,.432),(-.556,.440),(-.677,.440),(-.677,.311),(-.560,.309),(-.548,.318),(-.427,.324)],.004,2),'xz',1.036,1.044,'frame',.0015,1); m.box((-.581,1.040,.493),(.022,.007,.128),'frame',.001); m.box((-.5525,1.010,.380),(.060,.056,.040),'frame',.003); m.box((-.5525,1.010,.345),(.010,.056,.050),'frame',.002)
    for a in(-.018,.018): bolt(m,(-.5525+a,1.044,.380),(0,1,0),.016,.008,'zinc')
def brakeunit(m):
    """tread brake actuator beside one wheel, for +x +y"""
    slab(m,rnd([(.300,.560),(.300,.395),(.335,.352),(.440,.340),(.478,.372),(.486,.450),(.470,.545),(.420,.580)],.014),'xz',.560,.742,'dark',.008,2,True)
    m.lathe((.36,.62,.468),(1,0,0),[(0,0),(.070,0),(.076,.006),(.076,.125),(.066,.140),(.048,.146),(.048,.170),(.040,.174),(.030,.176)],'dark',26)
    for a in range(6): t=a*math.pi/3+.3; bolt(m,(.499,.62+.060*math.cos(t),.468+.060*math.sin(t)),(1,0,0),.013,.007,'zinc',w=False)
    slab(m,rnd([(.352,.36),(.352,.285),(.372,.262),(.402,.262),(.420,.290),(.420,.36)],.008),'xz',.655,.725,'dark',.006,2,True); slab(m,rnd([(.440,.400),(.466,.258),(.480,.246),(.496,.258),(.490,.400)],.006),'xz',.672,.690,'dark',.003,2,True)
    ring(m,(.481,.681,.246),(0,1,0),.0135,.0036,'zinc',20,6); m.cyl((.455,.66,.335),(.455,.705,.335),.013,'zinc',12); m.box((.318,.62,.565),(.07,.15,.05),'frame',.006)
    m.hose([(.40,.66,.578),(.41,.66,.640),(.36,.69,.700),(.30,.70,.735)],.0085,'hose',0,7)
def pipes(m):
    """air pipes, cables and clips along the inside of one beam"""
    zp=lambda x: ztop(x)+.012
    m.tube([(x,.765,zp(x)) for x in np.linspace(-.86,.86,36)],.0085,'zinc',8); m.tube([(x,.785+.004*math.sin(x*9),zp(x)+.003) for x in np.linspace(-.80,.80,34)],.0065,'hose',7)
    for x in(-.78,-.55,-.33,.33,.55,.78): m.box((x,.774,ztop(x)+.012),(.022,.052,.026),'zinc',.002); bolt(m,(x,.796,ztop(x)+.024),(0,0,1),.010,.006,'zinc',w=False)
    for e in(1,-1): m.hose([(e*.86,.765,zp(.86)),(e*.93,.765,.845),(e*.985,.75,.80),(e*1.0,.73,.70)],.0085,'hose',0,7)
    m.hose([(-.36,.70,.78),(-.42,.62,.85),(-.50,.56,.90),(-.52,.55,.965)],.0135,'hose',0,8); m.lathe((-.36,.70,.775),(0,0,1),[(0,0),(.016,0),(.016,.014),(.012,.018),(0,.018)],'zinc',6)
def middle(m,motor):
    for x in(-.223,.223): m.cyl((x,-.94,.590),(x,.94,.590),.0825,'frame',28,cap=False)
    m.box((0,0,.585),(.38,.70,.12),'frame',.014); m.box((0,.33,.60),(.40,.016,.19),'frame',.004); m.box((0,-.33,.60),(.40,.016,.19),'frame',.004)
    for e in(1,-1):
        m.box((e*.10,.0,.665),(.05,.60,.05),'frame',.006)
        for s in(1,-1): m.box((0,s*.315,.745),(.13,.045,.12),'rubp',.010); m.box((0,s*.342,.735),(.16,.018,.16),'frame',.004); m.box((e*.275,s*.62,.575),(.10,.22,.13),'frame',.010)
    m.tube([(-.375,.15,.512),(.345,.15,.500)],.034,'cast',16)                                                              # traction link
    for x,z in((-.375,.512),(.345,.500)): m.lathe((x,.105,z),(0,1,0),[(0,0),(.058,0),(.062,.006),(.062,.084),(.058,.090),(0,.090)],'cast',26); m.lathe((x,.096,z),(0,1,0),[(0,0),(.024,0),(.024,.108),(0,.108)],'zinc',14)
    m.box((-.375,.15,.585),(.09,.12,.09),'frame',.010)
    m.lathe((.145,.11,.715),(0,1,0),[(0,0),(.016,0),(.016,.03),(.033,.034),(.033,.24),(.028,.245),(.028,.40),(.014,.405),(.014,.45),(0,.45)],'dark',18); m.box((.145,.575,.70),(.05,.05,.11),'frame',.006)                # lateral damper
    if motor:
        for e in(1,-1):
            o=m.push(Matrix.Rotation(0 if e>0 else math.pi,4,'Z')); x,z=.652,.478
            m.lathe((x,-.255,z),(0,1,0),[(0,0),(.12,0),(.150,.010),(.196,.030),(.205,.045),(.205,.075),(.192,.080),(.192,.400),(.205,.405),(.205,.440),(.190,.460),(.130,.480),(.070,.486),(.070,.500),(0,.500)],'dark',40)
            for k in range(26):                                 # cooling ribs of the closed motor
                a=2*math.pi*k/26; c,s_=math.cos(a),math.sin(a); m.part(); p=lambda r,y,d:(x+c*r-s_*d,y,z+s_*r+c*d); q=[[p(.190,y,-.0035),p(.2065,y,-.002),p(.2065,y,.002),p(.190,y,.0035)] for y in(-.174,.146)]; emit(m,[[q[0][i],q[0][(i+1)%4],q[1][(i+1)%4],q[1][i]] for i in range(4)],'dark')
            for k in range(8): a=k*math.pi/4+.2; bolt(m,(x+.176*math.cos(a),.187,z+.176*math.sin(a)),(0,1,0),.017,.009,'zinc',w=False)
            m.box((.43,-.02,.60),(.14,.36,.10),'frame',.012); m.box((.40,-.02,.42),(.10,.28,.09),'frame',.010); m.box((x-.02,.06,.700),(.17,.16,.080),'dark',.010); m.box((x-.02,.06,.742),(.18,.17,.008),'dark',.002)
            for i in range(3): m.hose([(x-.10,.02+.04*i,.715),(x-.17,.02+.04*i,.735),(x-.21,.03+.045*i,.82),(x-.20,.04+.05*i,.965)],.0155,'hose',0,8)
            hull=[(a,b) for a,b in arc(WB,.43,.235,-100,100,20)]+[(a,b) for a,b in arc(x,z,.125,75,265,14)]; slab(m,hull,'xz',-.475,-.350,'dark',.016,3,True); [bolt(m,(WB+.21*math.cos(a),-.351,.43+.21*math.sin(a)),(0,1,0),.017,.010,'zinc',w=False) for a in np.linspace(-1.5,1.5,7)]
            m.box((.80,-.41,.655),(.05,.06,.12),'dark',.008); m.lathe((.80,-.41,.70),(0,0,1),[(0,0),(.028,0),(.028,.016),(.02,.02),(.02,.055),(0,.055)],'rubp',14); m.box((.55,-.41,.70),(.60,.05,.05),'frame',.006)
            m.lathe((WB,-.349,.43),(0,1,0),[(.075,0),(.110,0),(.110,.014),(.082,.018)],'dark',24); m.pop(o)
    else:
        for e in(1,-1):                                       # caliper of the axle disc
            for y in(-.075,.075): slab(m,rnd([(e*.34,.60),(e*.56,.555),(e*.80,.500),(e*.80,.455),(e*.56,.470),(e*.34,.51)],.015),'xz',y-.014,y+.014,'dark',.004,2,True); slab(m,rnd(rect(*sorted((e*.755,e*.850)),.33,.585),.02),'xz',*((.026,.052) if y>0 else (-.052,-.026)),'shoe',.004,1)
            m.lathe((e*.44,-.13,.54),(0,1,0),[(0,0),(.060,0),(.066,.006),(.066,.060),(.05,.066),(.022,.068),(.022,.20),(.05,.202),(.05,.25),(0,.25)],'dark',24); m.box((e*.34,0,.575),(.10,.26,.10),'frame',.010); m.hose([(e*.44,-.10,.60),(e*.42,-.12,.68),(e*.34,-.16,.72),(e*.26,-.20,.68)],.0085,'hose',0,7)
def half():
    """one side of the bogie frame with everything bolted to it (+y side); the other side is its mirror image"""
    m=MB(); beam(m); centre(m); guard(m); bracket(m); pipes(m)
    for e in(1,-1): p=m.push(Matrix.Identity(4) if e>0 else MIRX); corner(m); brakeunit(m); m.pop(p)
    return m
def mid(motor):
    """cross beams, motors or disc brakes, and the plates and lettering of both sides"""
    m=MB()
    for s in(1,-1):
        q=lambda x,z,d=0:(x,s*(.9515+d),z); l,r=(-.424,-.549) if s>0 else (-.549,-.424)                      # nameplates, never mirrored
        m.box((-.4865,s*.951,.6935),(.127,.0035,.083),'zinc',.0008); pic(m,'pl_dt80' if motor else 'pl_tr264',q(l,.6525,.0016),q(r,.6525,.0016),q(r,.7345,.0016),q(l,.7345,.0016)); [m.lathe((a,s*.9528,b),(0,s,0),[(.0032,0),(.0028,.0016),(0,.0022)],'bright',8) for a in(-.545,-.428) for b in(.6565,.7305)]
        l,r=(.378,.322) if s>0 else (.322,.378); m.box((.350,s*.951,.707),(.058,.003,.035),'zinc',.0006); pic(m,'pl_small',q(l,.691,.0013),q(r,.691,.0013),q(r,.723,.0013),q(l,.723,.0013)); m.lathe((.300,s*.950,.640),(0,s,0),[(.0065,0),(.0065,.0012),(.0045,.0012),(.0045,.0006),(.002,.0006),(.002,.0014),(0,.0014)],'white',14)
        for e,k in((1,'st_a'),(-1,'st_b')): a,b=(e*.375+.052,e*.375-.052) if s>0 else (e*.375-.052,e*.375+.052); g=lambda x,z:(x,s*.7425,z); pic(m,k,g(a,.366),g(b,.366),g(b,.398),g(a,.398))
        a,b=(.352,.302) if s>0 else (.302,.352); g=lambda x,z:(x,s*.7425,z); pic(m,'tag',g(a,.425),g(b,.425),g(b,.460),g(a,.460))
    middle(m,motor); return m
def lead(): m=MB(); leadgear(m); return m
def leadgear(m):
    """rail guards and pick-up coils in front of the leading axle"""
    m.box((1.330,0,.700),(.09,1.72,.09),'frame',.010)
    for s in(1,-1):
        m.box((1.255,s*.845,.720),(.17,.10,.09),'frame',.010); slab(m,rnd([(s*.44,.095),(s*.69,.095),(s*.71,.36),(s*.63,.66),(s*.49,.66)],[.01,.01,.05,.01,.01]),'yz',1.490,1.502,'frame',.002,1); m.box((1.430,s*.56,.650),(.13,.10,.07),'frame',.006)
        for a in(-.03,.03): bolt(m,(1.502,s*.56+a,.62),(1,0,0),.019,.010,'zinc'); bolt(m,(1.502,s*.56+a,.655),(1,0,0),.019,.010,'zinc')
        m.box((1.496,s*.565,.120),(.020,.21,.055),'rubp',.003)
    m.box((1.430,0,.255),(.22,.46,.075),'dark',.014); m.box((1.430,0,.300),(.18,.34,.020),'zinc',.003)
    for s in(1,-1): m.box((1.370,s*.15,.480),(.014,.05,.36),'frame',.003); m.box((1.390,s*.15,.312),(.06,.05,.010),'frame',.002)
    m.hose([(1.35,.10,.29),(1.33,.14,.42),(1.36,.18,.60),(1.30,.22,.80),(1.24,.25,.965)],.010,'hose',0,7)

# ================= parts that move =================
def axlebox(mir=False,sensor=False):
    """axle box with its beam, for the +x +y corner (mir: the mirrored casting); drawn in place, swings about the pivot PV"""
    m=MB(); o=m.push(MIRY if mir else Matrix.Identity(4)); X,Z=WB,.43
    full=rnd([(.930,.562),(1.165,.562),(1.183,.546),(1.234,.452),(1.262,.434),(1.262,.388),(1.196,.378),(1.172,.342),(1.110,.306),(1.050,.299),(.985,.311),(.940,.333),(.905,.350),(.873,.365),(.800,.388),(.720,.396),(.500,.402),(.500,.481),(.640,.481),(.835,.483),(.862,.490),(.884,.504),(.905,.526)],[.006,.006,.012,.02,.012,.008,.02,.02,.03,.03,.03,.03,.03,.04,.05,0,.004,.004,.03,.02,.02,.02,.02],3)
    core=rnd([(.950,.562),(1.165,.562),(1.183,.546),(1.234,.452),(1.262,.434),(1.262,.388),(1.196,.378),(1.172,.342),(1.050,.299),(.940,.333),(.873,.365),(.800,.388),(.720,.396),(.500,.402),(.500,.452),(.640,.452),(.835,.454),(.880,.468),(.915,.505)],[.006,.006,.012,.02,.012,.008,.02,.02,.04,.03,.03,.04,.05,0,.004,.004,.03,.03,.03],3)
    slab(m,full,'xz',.892,.930,'cast',.011,4); slab(m,core,'xz',.785,.895,'cast',.002,1); slab(m,full,'xz',.785,.745,'cast',.008,3)
    m.lathe((X,0,Z),(0,1,0),[(.090,.722),(.120,.722),(.1240,.728),(.1240,.900),(.1430,.9300),(.1345,.9345),(.1285,.9420),(.1268,.9480),(.1262,.9540),(.1240,.9565),(.1140,.9565),(.1118,.9545),(.1112,.9500),(.1112,.905),(.1030,.905)],['cast']*13+['dark'],64)       # bearing housing
    m.lathe((X,0,Z),(0,1,0),[(.1026,.905),(.1026,.9600),(.1000,.9645),(.0830,.9665),(.0800,.9640),(.0790,.9500)],'cast',60)                        # seal case, stands still
    for a,b in((.640,.840),): 
        t=[(a,.7862,.4555),(b,.7862,.4555),(b,.7862,.4800),(a,.7862,.4800)]
        m.part(); uv=[(0,0),(1,0),(1,1),(0,1)]; q=t if mir else [t[1],t[0],t[3],t[2]]; m.f(q[::-1] if mir else q,'decp:em_2' if mir else 'decp:em_1',uv[::-1] if mir else uv)
    m.box((X,.86,.3010),(.088,.120,.009),'cast',.002); m.box((X-.075,.83,.318),(.050,.075,.026),'cast',.004)
    # axle spring: lower seat, rubber layer, ring, sleeve that slides in the pocket of the frame
    m.lathe((X,YA_,0),(0,0,1),[(.05,.560),(.1165,.560),(.1175,.5625),(.1175,.5690),(.1160,.5715),(.1060,.5725),(.1045,.5745),(.1045,.5885),(.1060,.5900),(.1115,.5905),(.1125,.5925),(.1125,.5985),(.1110,.6005),(.1040,.6010),(.1040,.640),(.05,.640)],['steel']*5+['rubp']*4+['zinc']*4+['cast']*2,56)
    for a in(1.133,.957): m.box((a,.938,.5685),(.020,.016,.022),'zinc',.0025); m.box((a,.9475,.5600),(.014,.004,.024),'zinc',.001)
    m.lathe((PV[0],.742,PV[1]),(0,1,0),[(.020,0),(.0605,0),(.0635,.004),(.0635,.182),(.0605,.186),(.045,.186),(.045,.182),(.020,.182)],['cast']*5+['rubp']*2,30); m.cyl((PV[0],.735,PV[1]),(PV[0],.941,PV[1]),.0195,'zinc',12)
    m.pop(o)
    if sensor:                                                # pulse generator with its cable on the end cover
        o=m.push(MIRY if mir else Matrix.Identity(4)); m.lathe((X,0,Z),(0,1,0),[(.100,.950),(.128,.955),(.132,.960),(.132,.974),(.128,.979),(.106,.981),(.102,.985),(.102,1.046),(.106,1.048),(.106,1.056),(.102,1.058),(.102,1.108),(.099,1.116),(.092,1.120),(.030,1.1225),(0,1.1225)],'cast',60)
        for a in np.linspace(.35,5.93,6): bolt(m,(X+.1175*math.cos(a),.979,Z+.1175*math.sin(a)),(0,1,0),.017,.009)
        for a in np.linspace(.0,5.236,6): m.box((X+.104*math.cos(a+.3),1.083,Z+.104*math.sin(a+.3)),(.012,.046,.012),'cast',.003)
        for a in(.9,3.0,5.1): bolt(m,(X+.078*math.cos(a),1.1205,Z+.078*math.sin(a)),(0,1,0),.013,.007)
        slab(m,rnd([(X+.030,Z-.075),(X-.060,Z-.070),(X-.075,Z-.118),(X-.020,Z-.152),(X+.050,Z-.150),(X+.092,Z-.112),(X+.080,Z-.070)],.012),'xz',.9560,.9900,'cast',.003,2)
        for a,b in((-.045,-.088),(-.045,-.122),(.015,-.128),(.050,-.095)): bolt(m,(X+a,.9900,Z+b),(0,1,0),.011,.006,'dark')
        m.lathe((X+.070,.976,Z-.122),(.72,.10,-.62),[(0,0),(.017,0),(.017,.022),(.0125,.026),(.0125,.050),(0,.050)],'zinc',14)
        m.hose([(X+.095,.981,Z-.145),(X+.135,.995,Z-.190),(X+.185,1.010,Z-.228),(X+.240,1.020,Z-.190),(X+.262,1.025,Z-.050),(X+.255,1.030,Z+.150),(X+.235,1.035,Z+.330),(X+.200,1.020,.966)],.0125,'hose',0,9); m.pop(o)
    return m
YA_=.845
def wheel(m):
    """solid wheel on the +y side, flange back at .495; the outer face carries its own drawn skin"""
    n=84; tr=[(.4400,.4950),(.4480,.4965),(.4553,.5020),(.4580,.5085),(.4572,.5155),(.4530,.5215),(.4440,.5265),(.4380,.5295),(.4342,.5345),(.4322,.5410),(.4306,.5520),(.4300,.5600),(.4288,.5850),(.4272,.6050),(.4262,.6150),(.4235,.6195)]
    m.lathe((0,0,0),(0,1,0),tr,['wheeli']*3+['tread']*11+['wheeli'],n)
    face=[(.4235,.6195),(.4225,.6200),(.3625,.6200),(.3605,.6190),(.3540,.6080),(.3420,.5920),(.3270,.5790),(.3180,.5740),(.3140,.5745),(.2900,.5720),(.2500,.5665),(.2100,.5625),(.1700,.5625),(.1420,.5680),(.1240,.5790),(.1130,.5940),(.1085,.6040),(.1060,.6060),(.0760,.6065)]
    m.part()
    for (r0,h0),(r1,h1) in zip(face,face[1:]):
        for i in range(n):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; g=lambda r,t,h:(r*math.cos(t),h,r*math.sin(t)); m.f([g(r0,a,h0),g(r1,a,h1),g(r1,b,h1),g(r0,b,h0)],'wheel',[(i/n,r0),(i/n,r1),((i+1)/n,r1),((i+1)/n,r0)])
    m.lathe((0,0,0),(0,1,0),[(.0820,.4800),(.1050,.4800),(.1090,.4850),(.1130,.4950),(.1300,.5120),(.1600,.5270),(.2100,.5360),(.2700,.5400),(.3100,.5380),(.3400,.5260),(.3560,.5060),(.3620,.4955),(.4400,.4950)],'wheeli',n)
def endcap(m,y=0.):
    """what turns in the middle of the axle box: end cover, locking plate, three bolts"""
    m.lathe((0,y,0),(0,1,0),[(.0600,.930),(.0765,.930),(.0765,.9750),(.0752,.9820),(.0715,.9875),(.0660,.9900),(.0600,.9905),(.0588,.9895),(.0580,.9900),(.0575,.9945),(.0565,.9960),(.0262,.9960)],'cast',56)
    a0=[52,170,-68]; P=[(.0400*math.cos(math.radians(a)),.0400*math.sin(math.radians(a))) for a in a0]; tri=[]
    for i,a in enumerate(a0): tri+=[(P[i][0]+.0185*math.cos(math.radians(a+d)),P[i][1]+.0185*math.sin(math.radians(a+d))) for d in(-62,-30,0,30,62)]
    loop=inset(tri,.001); hole=arc(0,0,.0272,0,350,35); o=m.push(Matrix.Translation((0,y,0))); slab(m,tri,'xz',.9955,.9980,'zinc',.0008,1); m.box((0,.9979,0),(.0001,.0001,.0001),'zinc',0)
    m.lathe((0,.9980,0),(0,1,0),[(.0290,0),(.0288,.0016),(.0275,.0022),(.0258,.0018),(.0252,-.0008),(0,-.0008)],'cast',36); m.box((0,.9984,.0),(.0490,.0014,.0042),'dark',.0004)
    for (a,b),t in zip(P,a0): bolt(m,(a,.9980,b),(0,1,0),.0275,.0130,'bright',w=False,rot=math.radians(t)); m.box((a*1.36,1.0015,b*1.36),(.010,.007,.010),'zinc',.001)
    t=math.radians(-8); c=V((.0480*math.cos(t),.9968,.0480*math.sin(t))); u=V((math.cos(t+1.45),0,math.sin(t+1.45)))*.0115; w=V((math.cos(t-.12),0,math.sin(t-.12)))*.0075; q=[c-u-w,c+u-w,c+u+w,c-u+w]; n=(q[1]-q[0]).cross(q[2]-q[0]); m.part(); q=q if n.y>0 else q[::-1]; m.f(q,'dec:label',[(0,0),(1,0),(1,1),(0,1)] if n.y>0 else [(0,1),(1,1),(1,0),(0,0)]); m.pop(o)
def coup():
    """flexible coupling between motor and gear, seven turns for one of the wheel; axis = y through the origin"""
    m=MB(); m.lathe((0,-.345,0),(0,1,0),[(0,0),(.045,0),(.075,.006),(.080,.012),(.080,.040),(.060,.045),(.060,.055),(.080,.060),(.080,.085),(.045,.092),(0,.092)],'steel',36)
    for k in range(8): a=k*math.pi/4; c_,s_=math.cos(a),math.sin(a); bolt(m,(.0685*c_,-.305,.0685*s_),(0,1,0),.013,.007,'zinc',w=False); bolt(m,(.0685*c_,-.285,.0685*s_),(0,-1,0),.013,.007,'zinc',w=False)
    m.box((.079,-.319,0),(.004,.022,.012),'yel',.001); return m
def cap(): m=MB(); endcap(m); return m
def capb():
    """the end cover as the eye sees it at speed: the three bolts drawn out into a ring"""
    m=MB(); m.lathe((0,0,0),(0,1,0),[(.0600,.930),(.0765,.930),(.0765,.9750),(.0752,.9820),(.0715,.9875),(.0660,.9900),(.0600,.9905),(.0588,.9895),(.0580,.9900),(.0575,.9945),(.0565,.9960),(.0555,.9964)],'cast',56)
    m.lathe((0,0,0),(0,1,0),[(.0555,.9964),(.0535,.9985),(.0500,1.0030),(.0450,1.0048),(.0400,1.0052),(.0350,1.0045),(.0300,1.0015),(.0285,.9995)],'blur',56); m.lathe((0,0,0),(0,1,0),[(.0285,.9995),(.0258,.9985),(.0252,.9975),(0,.9975)],'cast',40); return m
def wheelset(motor):
    m=MB(); m.lathe((0,-.735,0),(0,1,0),[(.060,0),(.075,0),(.075,.12),(.0825,.125),(.0825,.245),(.0760,.25),(.0760,1.22),(.0825,1.225),(.0825,1.345),(.075,1.35),(.075,1.47),(.060,1.47)],'axle',36)
    for s in(1,-1):
        o=m.push(Matrix.Identity(4) if s>0 else Matrix.Rotation(math.pi,4,'X')@Matrix.Rotation(1.1,4,'Y')); wheel(m); m.pop(o)       # the far side is turned a little, no two ends look alike
    if motor: m.lathe((0,-.412,0),(0,1,0),[(.076,-.055),(.115,-.055),(.115,-.030),(.205,-.030),(.205,.030),(.115,.030),(.115,.055),(.076,.055)],'dark',48)
    else:
        m.lathe((0,0,0),(0,1,0),[(.076,-.090),(.110,-.090),(.125,-.040),(.175,-.012),(.180,-.012)],'dark',40); m.lathe((0,0,0),(0,1,0),[(.180,.012),(.175,.012),(.125,.040),(.110,.090),(.076,.090)],'dark',40)
        for sg in(1,-1): m.lathe((0,0,0),(0,sg,0),[(.172,.007),(.315,.007),(.315,.023),(.172,.023)],'disc',72)
        for k in range(36):
            a=k*math.pi/18; c,s_=math.cos(a),math.sin(a); p=lambda r,d,y:(c*r-s_*d,y,s_*r+c*d); emit(m,[[p(.18,-.003,.008),p(.31,-.003,.008),p(.31,-.003,-.008),p(.18,-.003,-.008)],[p(.18,.003,-.008),p(.31,.003,-.008),p(.31,.003,.008),p(.18,.003,.008)],[p(.31,-.003,.008),p(.31,.003,.008),p(.31,.003,-.008),p(.31,-.003,-.008)]],'disc')
        for k in range(10): a=k*math.pi/5; [bolt(m,(.150*math.cos(a),sg*.026,.150*math.sin(a)),(0,sg,0),.016,.010,'zinc') for sg in(1,-1)]
    return m
def airspring():
    """rolling-lobe bellows, foot at z=0 (seat), top at z=.128; stretched and sheared by the ride"""
    m=MB(); n=72; pr=[]
    k=[(.150,-.010),(.190,-.004),(.240,.004),(.285,.018),(.318,.040),(.338,.066),(.345,.090),(.342,.108),(.330,.122),(.312,.131),(.290,.134)]; P=[V((*q,0)) for q in k]
    for i in range(len(P)-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for j in range(3): t=j/3; pr.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    pr.append(P[-1]); L=[0.]
    for a,b in zip(pr,pr[1:]): L.append(L[-1]+(b-a).length)
    m.part(); U=2.1333
    for a in range(len(pr)-1):
        for i in range(n):
            t0,t1=2*math.pi*i/n,2*math.pi*(i+1)/n; g=lambda p,t:(p.x*math.cos(t),p.x*math.sin(t),p.y); m.f([g(pr[a],t0),g(pr[a],t1),g(pr[a+1],t1),g(pr[a+1],t0)],'rubb',[(i/n*U,L[a]*1.0),((i+1)/n*U,L[a]),((i+1)/n*U,L[a+1]),(i/n*U,L[a+1])])
    for z,r in((.050,.3292),(.090,.3462)): m.tube([(r*math.cos(t),r*math.sin(t),z) for t in np.linspace(0,2*math.pi,73)[:-1]],.0016,'rubp',5,closed=True)
    return m
def shoe():
    """cast brake shoe with its head for the wheel at +x, seen from the wheel centre; slides along +x when the brake is on"""
    m=MB(); A=np.radians(np.linspace(180-17,180+27,15)); y0,y1=.520,.606; ri,ro,rb=.4375,.4790,.4920
    sec=lambda r0,r1,yy0,yy1,A,mat: loft(m,[[(r0*math.cos(a),yy0,r0*math.sin(a)),(r1*math.cos(a),yy0,r1*math.sin(a)),(r1*math.cos(a),yy1,r1*math.sin(a)),(r0*math.cos(a),yy1,r0*math.sin(a))] for a in A],mat)
    sec(ri,ro,y0,y1,A[:7],'shoe'); sec(ri,ro,y0,y1,A[7:],'shoe'); sec(ri+.012,ro,y0,y1,A[6:8],'shoe'); sec(ro,rb,y0+.006,y1-.006,A,'dark')
    m.box((-.512,.563,-.020),(.046,.060,.150),'dark',.010); m.lathe((-.592,.563,.036),(1,0,0),[(0,0),(.0215,0),(.0215,.075),(0,.075)],'steel',18); m.lathe((-.512,.525,-.010),(0,1,0),[(0,0),(.015,0),(.015,.080),(0,.080)],'zinc',12); m.lathe((-.560,.563,.036),(1,0,0),[(0,0),(.034,0),(.037,.006),(.037,.018),(.030,.022)],'rubp',20)
    return m
def rod():
    """levelling rod, lower joint at the origin, upper end at z=.52"""
    m=MB(); m.lathe((0,0,.024),(0,0,1),[(0,0),(.0070,0),(.0070,.490),(0,.490)],'steel',14); m.lathe((0,-.012,0),(0,1,0),[(0,0),(.0105,0),(.0105,.026),(.008,.030),(0,.030)],'bright',16)
    m.lathe((0,-.0085,0),(0,1,0),[(.0105,0),(.0215,0),(.0232,.003),(.0232,.014),(.0215,.017),(.0105,.017)],'bright',28); m.tube([(0,0,.018),(0,0,.034),(0,0,.052)],[.0135,.0105,.0095],'bright',12); m.lathe((0,0,.050),(0,0,1),[(0,0),(.0135,0),(.0135,.014),(0,.014)],'zinc',6)
    m.lathe((0,0,.455),(0,0,1),[(0,0),(.0118,0),(.0118,.050),(0,.050)],'bright',16); m.lathe((0,0,.497),(0,0,1),[(0,0),(.013,0),(.015,.010),(.013,.022),(0,.022)],'zinc',14); return m
def cock():
    """air pipe with its shut-off cock below the floor near the car end (seen on every car in the side photographs)"""
    m=MB(); y=1.0
    for x,b in((1.433,.0),(1.745,.0)): m.lathe((x,y,0),(0,0,1),[(0,.575),(.024,.575),(.026,.580),(.026,.660),(.0185,.665),(.0185,.905),(.024,.908),(.024,.965)],'dark',16)
    m.tube([(1.433,y,.592),(1.470,y,.590),(1.590,y,.588),(1.700,y,.590),(1.745,y,.592)],.0195,'dark',12); m.lathe((1.545,y,.589),(1,0,0),[(0,0),(.028,0),(.031,.004),(.031,.066),(.028,.070),(0,.070)],'dark',6); m.lathe((1.580,y,.612),(0,0,1),[(0,0),(.012,0),(.012,.022),(0,.022)],'zinc',12)
    m.tube([(1.580,y,.630),(1.610,y+.004,.632),(1.690,y+.012,.622)],[.0075,.0075,.0095],'zinc',8); m.tube([(1.66,y,.576),(1.665,y,.520),(1.725,y,.405)],[.010,.010,.014],'dark',8); m.box((1.655,y,.555),(.05,.030,.034),'dark',.004)
    for x in(1.433,1.745): m.box((x,y,.930),(.075,.050,.010),'zinc',.002)
    return m
def top():
    """what hangs on the car body above one bogie: spring plates, centre pin, levelling arms, brackets"""
    m=MB()
    for s in(1,-1):
        m.lathe((0,s*YS,0),(0,0,1),[(0,.888),(.292,.888),(.315,.8905),(.345,.9010),(.374,.9130),(.3815,.9165),(.3830,.9200),(.3830,.9500),(.3800,.9560),(0,.9560)],'dish',80)
        for a in(-.262,.262): y=YS+math.sqrt(max(0,.383**2-a*a)); n=V((a,y-YS,0)).normalized(); m.lathe((a,s*y,.934),(n.x,s*n.y,0),[(0,.0),(.0075,.0),(.0075,.0016),(.0035,.0016),(.0035,.0004),(0,.0004)],'white',14)
        m.box((.475,s*1.115,.952),(.036,.070,.014),'zinc',.003); m.box((.42,s*1.075,.940),(.17,.012,.034),'dark',.003); m.box((.34,s*.98,.928),(.085,.090,.060),'dark',.006); [bolt(m,(.315+.05*i,s*1.0255,.930),(0,s,0),.012,.007) for i in(0,1)]
        slab(m,rnd([(.326,.965),(.326,.902),(.331,.897),(.343,.897),(.348,.902),(.348,.965)],0),'xz',s*1.352,s*1.356,'bright',.0008,1)
    m.lathe((0,0,0),(0,0,1),[(0,.545),(.060,.545),(.066,.552),(.066,.640),(.098,.700),(.110,.780),(.115,.930),(.180,.940),(.180,.965)],'cast',36); m.box((0,0,.955),(.90,.70,.020),'dark',.004)
    m.box((-.30,-.60,.940),(.16,.20,.05),'dark',.006); m.hose([(-.52,.55,.966),(-.62,.40,.945),(-.80,.30,.952),(-1.10,.28,.966)],.0135,'hose',0,8); m.hose([(-.52,-.55,.966),(-.66,-.42,.940),(-.95,-.36,.950),(-1.20,-.34,.966)],.0135,'hose',0,8)
    return m
