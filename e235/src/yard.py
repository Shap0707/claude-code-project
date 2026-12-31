"""Track, overhead line and platform equipment, piece by piece. Shapes follow the photographs taken at Tokyo Station (tracks 4 and 5),
Yurakucho, Osaki and Shinagawa. Each part is a mesh of its own and is placed many times by the viewer.
Track parts: x along the track, y across (left of travel +), z up from the rail head. Platform parts: z = 0 is the floor, +y the side facing people."""
from truck import *
import random,sys
from ballast import rock,PAL
AT=json.load(open(TEX+'yard_atlas.json')); GM.clear()
#        tile      colour (linear)       rough metal share of dust
GM.update(tconc=('conc',(.350,.300,.262),.92,0,.50), tcast=('cast',(.120,.085,.066),.70,0,.60), clip=('cast',(.060,.046,.040),.52,0,.50), pad=('cast',(.030,.029,.028),.72,0,.50), insu=('paint',(.26,.24,.20),.5,0,.55),
 rweb=('cast',(.215,.098,.054),.82,0,.16), rhead=('cast',(.070,.048,.038),.50,0,.10), rtop=('mach',(.66,.655,.64),.15,1,0), redge=('mach',(.30,.235,.19),.34,1,0), weld=('cast',(.130,.066,.042),.85,0,.20),
 white=('paint',(.80,.80,.77),.5,0,.20), coily=('paint',(.76,.44,.035),.50,0,.32), trof=('conc',(.43,.40,.36),.93,0,.34), black=('paint',(.020,.020,.021),.55,0,.25), cable=('cast',(.030,.029,.029),.60,0,.35), galv=('paint',(.42,.43,.43),.44,1,.16), silver=('hair',(.60,.61,.61),.34,1,.12), copper=('paint',(.42,.20,.10),.45,1,.25), porc=('paint',(.115,.040,.024),.18,0,.12), brown=('paint',(.115,.070,.050),.6,0,.35),
 pdw=('paint',(.70,.705,.70),.36,0,.05), pdg=('paint',(.195,.479,.042),.40,0,.04), pds=('paint',(.018,.40,.72),.40,0,.04), seam=('paint',(.055,.055,.057),.7,0,0), alu=('hair',(.64,.65,.65),.30,1,.05), sus=('hair',(.60,.60,.595),.22,1,.04), glassd=('paint',(.010,.012,.014),.08,0,0), lensr=('paint',(.55,.10,.05),.25,0,0), lensw=('paint',(.70,.70,.66),.25,0,0),
 cream=('paint',(.60,.555,.455),.50,0,.22), lgrey=('paint',(.50,.51,.50),.50,0,.16), hgrey=('paint',(.26,.275,.28),.50,0,.16), dgrey=('paint',(.075,.080,.085),.55,0,.10), dgreen=('paint',(.045,.200,.085),.45,0,.12), yel=('paint',(.80,.52,.03),.45,0,.10), red=('paint',(.60,.022,.018),.40,0,.08), blue=('paint',(.025,.115,.36),.40,0,.08), glow=('glow',(1,1,1),.03,0,0), seat=('paint',(.030,.130,.225),.38,0,.08), wood=('paint',(.30,.165,.075),.55,0,.10), rubb=('cast',(.022,.022,.022),.8,0,.15),
 dec=('dec',(1,1,1),.42,0,.03), decm=('dec',(1,1,1),.42,0,.25), lit=('dec',(1,1,1),.03,0,0), stepc=('conc',(.42,.41,.39),.9,0,.25), terra=('floorT',(.62,.60,.56),.75,0,.1), cap=('paint',(.72,.73,.73),.4,0,0))
for i,(c,_) in enumerate(PAL): GM['st%d'%i]=('cast',tuple(min(.6,v*1.28) for v in c),.93,0,.22)
GM.update(gpan=('paint',(.030,.040,.045),.10,0,.02),grn=('glow',(.10,1.6,.22),.03,0,0),plate=('paint',(.070,.074,.078),.45,0,.03),chk=('cast',(.075,.078,.080),.45,1,.30),dark=('paint',(.012,.013,.014),.5,0,.05),teal=('paint',(.0,.24,.42),.35,0,.05),pg=('paint',(.195,.500,.050),.42,0,.10),pw=('paint',(.80,.81,.795),.42,0,.10),tread=('cast',(.050,.051,.053),.45,1,.10),hr=('paint',(.010,.010,.011),.32,0,.05),pan=('paint',(.62,.63,.62),.38,0,.10),brn=('paint',(.120,.075,.055),.6,0,.3))
CC=[(.50,.02,.025),(.03,.22,.09),(.74,.76,.76),(.04,.12,.40),(.78,.28,.02),(.16,.07,.035),(.25,.48,.09),(.72,.52,.06)]
for i,c in enumerate(CC): GM['can%d'%i]=('paint',c,.22,0,0)
GM.update(crm=('paint',(.62,.60,.53),.50,0,.16),whp=('paint',(.60,.61,.59),.48,0,.14),steel=('paint',(.043,.041,.039),.62,0,.12),steer=('paint',(.066,.065,.058),.62,0,.14),orng=('paint',(.80,.245,.012),.5,0,.14),bige=('paint',(.50,.425,.315),.48,0,.14),pvc=('paint',(.085,.088,.092),.40,0,.10))
def decal(m,name,c,u,v,w,h,mat='dec'):
    """flat label: middle c, u to the right and v up as the reader sees it"""
    c,u,v=V(c),V(u).normalized(),V(v).normalized(); m.part(); m.f([c-u*w/2-v*h/2,c+u*w/2-v*h/2,c+u*w/2+v*h/2,c-u*w/2+v*h/2],mat+':'+name,[(0,0),(1,0),(1,1),(0,1)])
def smooth(P,n=6,closed=False):
    P=[V(p) for p in P]; N=len(P); o=[]
    for i in range(N if closed else N-1):
        a,b,c,d=(P[(i+k)%N] if closed else P[max(0,min(N-1,i+k))] for k in(-1,0,1,2))
        for j in range(n): t=j/n; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o if closed else o+[P[-1]]
def bolt(m,c,ax,r,mat='galv',w=True):
    c,ax=V(c),V(ax).normalized()
    if w: m.cyl(c,c+ax*r*.28,r*1.75,mat,12)
    m.cyl(c+ax*r*.28,c+ax*r*1.45,r,mat,6); m.cyl(c+ax*r*1.4,c+ax*r*2.2,r*.52,mat,8)
# ---------- track ----------
RY,ZS=.566,-.183                                          # middle of the rail, top of the sleeper under it
def stones(m,L,rnd):
    """L: (x, y, z of the lowest point, radius)"""
    W=[w for _,w in PAL]
    for x,y,z,r in L:
        bm=rock(rnd,1); q=Matrix.Rotation(rnd.uniform(0,6.3),3,'Z')@Matrix.Rotation(rnd.uniform(-.7,.7),3,'X'); mt='st%d'%rnd.choices(range(len(PAL)),W)[0]; P=[q@v.co*r for v in bm.verts]; lo=min(p.z for p in P); m.part()
        for f in bm.faces: m.f([(P[v.index].x+x,P[v.index].y+y,P[v.index].z-lo+z) for v in f.verts],mt)
        bm.free()
def tie():
    m=MB(); S=[]                                          # pre-stressed concrete sleeper, lower and narrower in the middle
    for y,wt,zt in((-1.0,.168,-.190),(-.988,.182,ZS),(-.76,.186,ZS),(-.40,.186,ZS),(-.27,.166,ZS-.016),(0,.160,ZS-.019),(.27,.166,ZS-.016),(.40,.186,ZS),(.76,.186,ZS),(.988,.182,ZS),(1.0,.168,-.190)): h=wt/2; S.append([(-h-.026,y,-.30),(-h-.026+.012,y,-.24),(-h,y,zt-.012),(-h+.010,y,zt),(h-.010,y,zt),(h,y,zt-.012),(h+.014,y,-.24),(h+.026,y,-.30)])
    loft(m,S,'tconc')
    for sd in(1,-1):
        m.box((0,sd*RY,ZS+.0045),(.168,.150,.009),'pad',.002); m.prism([(sd*RY+a,b) for a,b in((-.115,ZS-.001),(.115,ZS-.001),(.108,ZS+.004),(-.108,ZS+.004))],'yz',-.088,.088,'tconc')
        for e in(1,-1):
            R=T_(0,sd*RY,0)@(Matrix.Identity(4) if e>0 else Matrix.Rotation(math.pi,4,'Z')); o=MB(); ed=.0725     # one fastening, outside of the rail foot towards +y
            o.prism([(-.040,ed+.010),(.040,ed+.010),(.046,ed+.034),(.040,ed+.066),(-.040,ed+.066),(-.046,ed+.034)],'xy',ZS,ZS+.013,'tcast',.003)                      # shoulder cast into the concrete
            o.prism([(ed+.012,ZS+.01),(ed+.060,ZS+.01),(ed+.056,ZS+.040),(ed+.046,ZS+.051),(ed+.026,ZS+.051),(ed+.016,ZS+.040)],'yz',-.027,.027,'tcast',.004); o.box((0,ed+.062,ZS+.018),(.050,.020,.012),'tcast',.003)
            o.box((0,ed-.012,ZS+.0285),(.074,.034,.009),'insu',.003); o.box((0,ed+.0055,ZS+.020),(.074,.009,.024),'insu',.003)
            C=[(-.050,.036,.032),(-.02,.036,.032),(.040,.036,.032),(.058,.034,.034),(.072,.022,.042),(.075,.004,.050),(.066,-.010,.048),(.046,-.017,.0425),(.018,-.016,.0425),(-.002,-.010,.050),(-.020,.005,.064),(-.031,.024,.073),(-.034,.043,.070),(-.026,.060,.054),(-.008,.070,.035),(.014,.071,.0225),(.034,.069,.0215)]
            o.tube([(x,ed+w,ZS+z) for x,w,z in smooth(C,3)],.0092,'clip',8); m.add(o,R)
    return m
def rub():
    """loose stones along the edges of one sleeper"""
    m=MB(); rn=random.Random(11); L=[]
    for _ in range(150):
        y=rn.uniform(-1.24,1.24); x=rn.choice((1,-1))*rn.uniform(.088,.150); r=rn.uniform(.013,.026)
        if min(abs(y-RY),abs(y+RY))<.105 and abs(x)<.2: continue
        L.append((x,y,rn.uniform(-.236,-.214)-r*.3,r))
    for _ in range(34): L.append((rn.uniform(-.14,.14),rn.choice((1,-1))*rn.uniform(1.0,1.16),rn.uniform(-.232,-.205),rn.uniform(.014,.028)))
    for _ in range(11):
        y=rn.choice((rn.uniform(-.96,-.78),rn.uniform(.78,.97),rn.uniform(-.34,.34))); r=rn.uniform(.007,.017); L.append((rn.uniform(-.07,.07),y,(ZS if abs(y)>.4 else ZS-.018)-.002,r))
    stones(m,L,rn); return m
T_=lambda *q: Matrix.Translation(q)
HEAD=[(-.0325,-.030),(-.0325,-.0140),(-.0312,-.0072),(-.0270,-.0026),(-.0195,-.0008),(-.0100,0),(.0120,0),(.0195,-.0008),(.0270,-.0026),(.0312,-.0072),(.0325,-.0140),(.0325,-.030)]
def rails(L=1.8,cut=0):
    """both rails of one length; the running band is polished, the edges keep a brown film"""
    m=MB(); foot=[(.0325,-.030),(.0290,-.0365),(.0140,-.0435),(.0092,-.0520),(.0078,-.0800),(.0085,-.1180),(.0130,-.1330),(.0240,-.1420),(.0700,-.1575),(.0725,-.1600),(.0725,-.1720),(.0700,-.1735)]
    P=HEAD+foot[1:]+[(-a,b) for a,b in foot[::-1]]; X=[-L/2+L*i/6 for i in range(7)]
    for sd in(1,-1):
        m.part()
        for i in range(len(P)):
            a,b=P[i-1],P[i]
            if a[1]<-.173 and b[1]<-.173: continue
            y=(a[0]+b[0])/2; z=(a[1]+b[1])/2; g=y*-sd             # g>0: gauge side
            mt=('rtop' if -.0205<g<.0300 else 'redge') if z>-.0060 else 'rhead' if z>-.036 else 'rweb'
            q=[(a[0]*1.,a[1]),(b[0],b[1])]
            for x0,x1 in zip(X,X[1:]): m.f([(x0,sd*RY+a[0],a[1]),(x1,sd*RY+a[0],a[1]),(x1,sd*RY+b[0],b[1]),(x0,sd*RY+b[0],b[1])][::-1],mt)
    return m
def weldp():
    m=MB()
    for sd in(1,-1):
        for e in(1,-1):
            Q=[(e*.0078,-.050),(e*.0175,-.060),(e*.0185,-.115),(e*.026,-.134),(e*.076,-.153),(e*.079,-.171)]; S=[[(x,sd*RY+a*(1 if k else .92)-(0 if k else e*.004),b) for a,b in Q] for x,k in((-.022,0),(-.014,1),(.014,1),(.022,0))]; m.part()
            for A,B in zip(S,S[1:]):
                for i in range(len(Q)-1): f=[A[i],B[i],B[i+1],A[i+1]]; m.f(f if e<0 else f[::-1],'weld')
        m.box((.16,sd*(RY+.0095),-.085),(.030,.002,.050),'white',.0005)
    return m
def joint():
    """insulated joint: fishplates, six bolts, end post"""
    m=MB()
    for sd in(1,-1):
        for e in(1,-1):
            Y=sd*RY; m.prism([(Y+e*a,b) for a,b in((.0090,-.047),(.0280,-.040),(.0300,-.050),(.0230,-.070),(.0210,-.112),(.0300,-.130),(.0440,-.140),(.0440,-.148),(.0120,-.137))],'yz',-.31,.31,'tcast',.003)
            for i in range(6): x=-.255+i*.102; bolt(m,(x,Y+e*.0215,-.090),(0,e,0),.0135,'tcast')
        m.box((0,sd*RY,-.018),(.006,.066,.037),'black',.0005); m.box((0,sd*RY,-.165),(.006,.146,.012),'black',.0005)
    return m
def coil():
    """transponder in the middle of the track on two steel straps"""
    m=MB(); m.box((0,0,-.128),(.46,.29,.056),'coily',.014); m.box((0,0,-.098),(.40,.23,.010),'coily',.004); decal(m,'coil',(0,0,-.0925),(0,-1,0),(1,0,0),.15,.085,'decm')
    for x in(-.17,.17):
        m.box((x,0,-.163),(.05,.42,.012),'galv',.002)
        for y in(-.18,.18): bolt(m,(x,y,-.157),(0,0,1),.010); m.cyl((x*.9,y*.62,-.100),(x*.9,y*.62,-.094),.011,'galv',10)
    for x in(-.17,.17): m.box((x,0,-.178),(.05,.40,.018),'galv',.002)
    m.tube(smooth([(-.225,-.06,-.135),(-.29,-.10,-.150),(-.31,-.25,-.170),(-.30,-.45,-.190),(-.30,-.62,-.195),(-.30,-.95,-.200),(-.27,-1.35,-.205),(-.25,-1.70,-.200)],6),.011,'cable',8); return m
def bond():
    """impedance bond with its cables to the rails"""
    m=MB(); m.box((0,0,-.135),(.62,.78,.17),'black',.02); m.box((0,0,-.045),(.66,.82,.022),'black',.006)
    for x in(-.29,.29):
        for y in(-.36,-.12,.12,.36): bolt(m,(x,y,-.034),(0,0,1),.010,'galv')
    for y in(-.18,0,.18): m.box((0,y,-.030),(.50,.020,.016),'black',.004)
    for e in(1,-1):
        for x in(-.16,.16): m.cyl((x,e*.39,-.11),(x,e*.43,-.11),.030,'galv',14); m.tube(smooth([(x,e*.42,-.11),(x*1.2,e*.47,-.105),(x*1.6,e*.515,-.085)],5),.017,'cable',8); m.box((x*1.6,e*.545,-.085),(.045,.030,.036),'copper',.004)
    return m
def trough():
    """one metre of concrete cable trough with two lids"""
    m=MB()
    for e in(1,-1): m.box((0,e*.152,-.140),(.996,.052,.200),'trof',.006)
    for x,a,dy in((-.25,.004,.004),(.25,-.006,-.003)):
        o=MB(); o.prism([(-.247,-.176),(.247,-.176),(.247,.176),(-.247,.176)],'xy',-.022,.018,'trof',.007)
        for e in(1,-1): o.box((e*.2465,0,.0),(.004,.070,.030),'seam',.0005)
        m.add(o,T_(x,dy,-.020)@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(a*.8,4,'X'))
    return m
def post(ch):
    """hectometre post"""
    m=MB(); m.prism([(-.055,-.30),(.055,-.30),(.055,.40),(.030,.44),(-.030,.44),(-.055,.40)],'yz',-.045,.045,'white',.006); m.box((0,0,-.13),(.092,.112,.30),'black',.004)
    for e in(1,-1): decal(m,'k'+ch,(e*.0456,0,.27),(0,e,0),(0,0,1),.095,.136,'decm')
    return m
def cabinet():
    """relay case beside the track"""
    m=MB(); m.box((0,0,-.06),(.86,.52,.36),'trof',.012)
    for y in(-.20,.20): m.box((0,y,.135),(.74,.05,.05),'galv',.004)
    m.box((0,0,.74),(.78,.44,1.16),'silver',.008); m.prism([(-.27,1.325),(.27,1.325),(.25,1.352),(-.25,1.352)],'yz',-.43,.43,'silver',.004)
    for e in(1,-1):
        for x in(-.193,.193): m.box((x,e*.2215,.74),(.366,.008,1.09),'silver',.003); [m.box((x-.13+.026*k,e*.2265,1.17),(.012,.004,.11),'seam',.001) for k in range(11)]
        m.box((.030,e*.236,.76),(.020,.020,.17),'alu',.004); m.cyl((.030,e*.225,.70),(.030,e*.240,.70),.016,'alu',12)
        for z in(.30,.74,1.18): m.box((-.374,e*.231,z),(.018,.014,.075),'galv',.002); m.box((.374,e*.231,z),(.018,.014,.075),'galv',.002)
        decal(m,'cabl',(-.19,e*.2262,.88),(e*-1 if e>0 else 1,0,0),(0,0,1),.19,.106,'decm')
    for x in(-.26,-.17,.20): m.tube(smooth([(x,-.12,.16),(x,-.12,.02),(x,-.20,-.10),(x+.03,-.42,-.18)],5),.021,'cable',8)
    return m
def stake(): m=MB(); m.box((0,0,-.05),(.075,.075,.55),'wood',.006); m.box((0,0,.19),(.080,.080,.075),'white',.004); return m
# ---------- overhead line ----------
def shed(m,p,d,n,r=.068,mat='porc'):
    p,d=V(p),V(d).normalized(); pr=[(0,0),(.026,0),(.026,.05)]
    for i in range(n): z=.055+i*.046; pr+=[(.030,z),(r,z+.013),(r-.004,z+.019),(.031,z+.030)]
    z=.055+n*.046; m.lathe(p,d,pr+[(.026,z+.006),(.026,z+.05),(0,z+.05)],['galv']*3+[mat]*(4*n)+['galv']*3,14); return z+.05
def cat():
    """drop post under the portal with its hinged bracket; y = 0 is the wire, the post stands at y = 1.7"""
    m=MB(); Y=1.7; m.cyl((0,Y,5.02),(0,Y,7.15),.057,'galv',18); m.cyl((0,Y,5.0),(0,Y,5.02),.060,'galv',18); m.box((0,Y,7.14),(.30,.30,.018),'galv',.003)
    for q in((1,0),(-1,0),(0,1),(0,-1)): m.prism([(.055,6.93),(.140,7.13),(.055,7.13)],'xz',-.005,.005,'galv') if 0 else m.add(gus(),T_(0,Y,7.03)@Matrix.Rotation(math.atan2(q[1],q[0]),4,'Z'))
    for x in(-.12,.12):
        for y in(-.12,.12): bolt(m,(x,Y+y,7.131),(0,0,-1),.012)
    for z in(6.62,5.40): m.lathe((0,Y,z-.045),(0,0,1),[(.058,0),(.070,.004),(.070,.086),(.058,.09)],'galv',18); m.box((0,Y-.085,z),(.05,.06,.07),'galv',.006); m.cyl((-.035,Y-.105,z),(.035,Y-.105,z),.012,'galv',10)
    a,b=V((0,Y-.115,6.62)),V((0,0,6.455)); d=(b-a).normalized(); l=shed(m,a,d,6); m.cyl(a+d*l,b-d*.10,.0215,'galv',12)
    c=V((0,Y-.115,5.40)); d2=(b-c).normalized(); l=shed(m,c,d2,6); m.cyl(c+d2*l,b,.0245,'galv',12)
    m.box((0,0,6.45),(.055,.12,.10),'galv',.010); m.cyl((-.075,0,6.375),(.075,0,6.375),.020,'copper',10); m.box((0,0,6.40),(.10,.030,.045),'galv',.006)
    p=c+d2*.86; q=V((0,-.30,5.435)); m.cyl(p,q,.0165,'galv',10); m.box(p,(.05,.075,.075),'galv',.010); m.tube([p+(q-p)*.55,p+(q-p)*.55+V((0,.02,.33)),b-V((0,-.32,.03))],.005,'galv',6)
    m.box(q,(.045,.06,.05),'galv',.006); m.tube(smooth([q+V((0,.01,-.02)),q+V((0,.10,-.12)),(0,-.10,5.16),(0,-.02,5.075),(0,0,5.045)],5),.0085,'galv',8); m.box((0,0,5.030),(.060,.022,.032),'copper',.004); bolt(m,(0,.011,5.036),(0,1,0),.006,'copper'); return m
def gus(): m=MB(); m.prism([(.055,-.10),(.140,.10),(.055,.10)],'xz',-.005,.005,'galv',.001); return m
def feeder():
    """post insulator for the feeders on top of a portal"""
    m=MB(); m.box((0,0,.05),(.20,.09,.10),'galv',.008); pr=[(0,0),(.035,0),(.035,.03)]
    for i in range(6): z=.04+i*.052; pr+=[(.040,z),(.088,z+.014),(.084,z+.021),(.041,z+.036)]
    m.lathe((0,0,.10),(0,0,1),pr+[(.034,.36),(.034,.40),(0,.40)],['galv']*3+['porc']*24+['galv']*3,16); m.box((0,0,.515),(.10,.05,.035),'galv',.006); m.cyl((-.10,0,.545),(.10,0,.545),.016,'cable',10); return m
# ---------- platform doors ----------
def casing(L,cl='pdg',end=0):
    m=MB(); h=L/2; m.prism([(-.140,.022),(.140,.022),(.140,1.190),(.072,1.288),(-.100,1.300),(-.140,1.272)],'yz',-h,h,'pdw',.007)
    m.box((0,0,.013),(L-.04,.23,.024),'dgrey',.002)
    for x in(-h+.12,h-.12): [m.cyl((x,y,0),(x,y,.02),.026,'galv',12) for y in(-.10,.10)]
    m.box((0,.1405,1.112),(L-.004,.003,.074),cl,.0005); m.box((0,.1405,1.166),(L-.004,.003,.010),cl,.0005)
    n=max(2,round(L/.95)); X=[-h+L*i/n for i in range(1,n)]
    for x in X:
        m.box((x,.1398,.60),(.004,.003,1.15),'seam',.0003); m.box((x,-.1398,.60),(.004,.003,1.15),'seam',.0003); m.box((x,-.014,1.2946),(.004,.176,.003),'seam',.0003)
        for e in(-.036,.036): m.cyl((x+e,.1415,1.112),(x+e,.1465,1.112),.0135,'galv',14); m.box((x+e,.1467,1.112),(.004,.002,.015),'seam',.0003)
    for e in(1,-1):                                       # the leaf slides out of these ends
        if end==e: continue
        m.box((e*h,-.030,.62),(.006,.062,1.10),'seam',.0005); m.box((e*(h+.002),-.030+.045,.62),(.010,.010,1.10),'rubb',.002); m.box((e*(h+.002),-.030-.045,.62),(.010,.010,1.10),'rubb',.002)
        m.box((e*(h+.001),.085,.60),(.005,.022,.86),'glassd',.001); m.lathe((e*(h-.17),-.02,1.290),(0,0,1),[(.046,0),(.046,.012),(.040,.016)],'alu',20); m.lathe((e*(h-.17),-.02,1.304),(0,0,1),[(.040,0),(.036,.014),(.020,.024),(0,.027)],'lensw',20)
        m.box((e*(h-.055),.1405,.72),(.012,.003,.80),'seam',.0005)
        if e<0 and L>1.: m.box((-h+.235,.1405,.955),(.304,.003,.182),'plate',.0008); decal(m,'pict4',(-h+.235,.1412,.796),(-1,0,0),(0,0,1),.304,.136)
    a=X[len(X)//2]-L/n/2 if n>2 else 0.                   # track side: service door, hinges, notice
    m.box((a,-.1425,.66),(min(.70,L/n-.06),.006,1.02),'pdw',.003)
    for z in(.28,.66,1.04): m.box((a-min(.70,L/n-.06)/2+.012,-.149,z),(.030,.012,.080),'galv',.003)
    m.box((a+min(.70,L/n-.06)/2-.07,-.150,.70),(.030,.014,.13),'alu',.004); decal(m,'warnr',(a,-.1462,.93),(1,0,0),(0,0,1),.125,.150)
    if L>2.4: o=a+L/n*(1 if a<=0 else -1); m.prism([(o-.10,.42),(o+.10,.42),(o+.10,.90),(o-.02,.90),(o-.10,.78)],'xz',-.205,-.140,'pdw',.008); m.box((o+.03,-.212,.60),(.05,.018,.20),'alu',.004)
    return m
def leaf(s=1):
    """one door leaf, 1.0 m; it meets its partner at s*x"""
    m=MB()
    for x,w in((-.47,.06),(.452,.070)): m.box((s*x,0,.62),(w,.036,1.10),'pdw',.004)
    m.box((0,0,1.112),(.99,.040,.112),'pdw',.005); m.box((0,0,.118),(.99,.040,.110),'pdw',.005); m.box((s*.494,0,.62),(.014,.030,1.08),'rubb',.003); m.box((0,0,.052),(.96,.022,.022),'alu',.003)
    for z in(1.050,.180): m.box((0,0,z),(.86,.026,.016),'rubb',.002)
    for x in(-.432,.410): m.box((s*x,0,.615),(.016,.026,.86),'rubb',.002)
    decal(m,'kake',(-s*.18,.0072,.93),(-1,0,0),(0,0,1),.30,.104); return m
def endpost(cl='pdg'):
    """crew's cabinet at the end of the doors, roof-shaped top"""
    m=MB(); m.prism([(-.15,.01),(.15,.01),(.15,1.20),(0,1.31),(-.15,1.20)],'yz',-.17,.17,'pdw',.006); m.box((0,.1515,1.06),(.20,.004,.20),cl,.001)
    for x in(-.045,.045): m.cyl((x,.153,1.06),(x,.160,1.06),.020,'galv',16); m.box((x,.1605,1.06),(.005,.002,.024),'seam',.0003)
    m.box((0,.1505,.50),(.24,.003,.70),'pdw',.001); m.box((.10,.156,.52),(.014,.012,.10),'alu',.003); return m
# ---------- canopy ----------
def ibeam(m,a,b,h,w,t,mat,h1=None,up=(0,0,1)):
    """I section between two points; h: depth at a, h1 at b"""
    a,b=V(a),V(b); d=(b-a).normalized(); s=d.cross(V(up)).normalized(); u=s.cross(d); h1=h1 or h
    for k in(1,-1): S=[[p+s*x+u*(k*q/2-(t*k if z else 0)) for x,z in((-w/2,0),(w/2,0),(w/2,1),(-w/2,1))] for p,q in((a,h),(b,h1))]; loft(m,S,mat)
    S=[[p+s*x+u*z for x,z in((-t*.4,-q/2),(t*.4,-q/2),(t*.4,q/2),(-t*.4,q/2))] for p,q in((a,h),(b,h1))]; loft(m,S,mat)
CB,GB=2.62,3.02                                          # column head: knees start here, underside of the girder along the platform
def knee(m,ax,s,a0,r,z0,z1,w,t,mat,za=None,zb=None):
    """curved gusset with a flange along its lower edge; ax: 0 along x, 1 along y; s: direction"""
    N=9; A=[(a0+r*(1-math.cos(k/N*math.pi/2)),z0+(z1-z0)*math.sin(k/N*math.pi/2)) for k in range(N+1)]; P=lambda u,z,v: (s*u,v,z) if ax==0 else (v,s*u,z)
    m.prism([(s*u,z) for u,z in A]+[(s*(a0+r),zb or z1+.02),(s*(a0-.02),za or z1+.02)],'xz' if ax==0 else 'yz',-t/2,t/2,mat); L=[[P(u-(0 if d else .0),z,v) for u,z,v in((A[k][0],A[k][1],-w/2),(A[k][0],A[k][1],w/2),(A[k][0]-.009,A[k][1]+.009,w/2),(A[k][0]-.009,A[k][1]+.009,-w/2))] for k in range(N+1) for d in(0,)]
    c=V(P(a0+r*.3,z1,0)); m.part()
    for F,G in zip(L,L[1:]):
        for q in range(4):
            f=[F[q],F[(q+1)%4],G[(q+1)%4],G[q]]; n=(V(f[1])-V(f[0])).cross(V(f[3])-V(f[0])); k=sum((V(x) for x in F+G),V((0,0,0)))/8; o=sum((V(x) for x in f),V((0,0,0)))/4-k; m.f(f if n.dot(o)>0 else f[::-1],mat)
def colA(pipe=1):
    """column of the canopies at Tokyo: boxed channels, spreading head. +y looks towards the track"""
    m=MB(); m.box((0,0,1.52),(.236,.246,3.02),'cream',.010); [m.box((0,e*.129,1.52),(.264,.013,3.02),'cream',.002) for e in(1,-1)]; m.box((0,0,.18),(.276,.284,.36),'dgrey',.007); m.box((.03,0,.006),(.74,.60,.012),'chk',.002)
    m.box((0,0,CB),(.285,.292,.030),'cream',.004)
    for s in(1,-1): knee(m,0,s,.118,.56,CB+.02,GB,.17,.012,'cream')
    knee(m,1,-1,.128,.66,CB+.02,3.44,.13,.012,'cream',3.32,3.62); knee(m,1,1,.128,.46,CB+.02,3.28,.13,.012,'cream',3.30,3.46)
    for z in(CB+.10,CB+.20):
        for e in(1,-1): [bolt(m,(x,e*.1355,z),(0,e,0),.009,'cream',False) for x in(-.08,.08)]
    if pipe:
        m.tube(smooth([(.215,.02,.02),(.215,.02,1.4),(.215,.02,2.55),(.205,.06,2.80),(.15,.16,3.02),(.10,.19,3.30)],4),.050,'cream',14); [m.lathe((.215,.02,z),(0,0,1),[(.051,0),(.058,.004),(.058,.030),(.051,.034)],'cream',14) for z in(.30,1.25,2.2)]
    return m
# ---------- Yurakucho: measured on the photographs of platforms 1-2 and 3-4 (2021 and later: steel painted dark, white sheets) ----------
YG,YT=2.98,2.62                                          # platform 3-4: underside of the girder over the columns, start of the spreading head
def strut(m,a,b,w,t,mat):
    """flat bar between two points of the plane across x, w wide along x"""
    a,b=V(a),V(b); d=(b-a).normalized(); n=d.cross(V((1,0,0))); loft(m,[[q+V((x,0,0))+n*z for x,z in((-w/2,-t/2),(w/2,-t/2),(w/2,t/2),(-w/2,t/2))] for q in(a,b)],mat)
def plinth(m,w,d,h=.15): m.box((0,0,h/2),(w,d,h),'orng',.022)
def colN():
    """column of platform 3-4: welded box with edge plates on a yellow-orange block, head spreading four ways; +y looks towards the track"""
    m=MB(); plinth(m,.46,.42); m.box((0,0,1.55),(.232,.242,2.84),'steel',.006); [m.box((0,e*.127,1.55),(.268,.012,2.84),'steel',.002) for e in(1,-1)]; m.box((0,0,.17),(.40,.36,.022),'steel',.003); [bolt(m,(x,y,.181),(0,0,1),.012,'steel',False) for x in(-.165,.165) for y in(-.145,.145)]
    for e in(1,-1):
        m.prism([(e*.11,YT),(e*.43,YG-.02),(e*.43,YG+.01),(e*.11,YG+.01)],'xz',-.118,-.106,'steel'); m.prism([(e*.11,YT),(e*.43,YG-.02),(e*.43,YG+.01),(e*.11,YG+.01)],'xz',.106,.118,'steel'); g=[(e*.112,YT-.02),(e*.44,YG-.03),(e*.44,YG-.018),(e*.112,YT-.006)]; m.prism(g,'xz',-.134,.134,'steel')
        z=3.10 if e>0 else 3.14; strut(m,(0,e*.12,YT+.02),(0,e*.52,z),.16,.012,'steel'); m.prism([(e*.12,YT+.02),(e*.52,z),(e*.52,z+.05),(e*.12,3.10)],'yz',-.006,.006,'steel')
    m.box((0,0,2.96),(.27,.27,.05),'steel',.003)
    m.cyl((.19,.02,.02),(.19,.02,2.60),.045,'pvc',14); m.tube(smooth([(.19,.02,2.58),(.19,.05,2.78),(.17,.14,2.96),(.12,.17,3.22)],4),.045,'pvc',12); [m.lathe((.19,.02,z),(0,0,1),[(.046,0),(.054,.004),(.054,.030),(.046,.034)],'pvc',14) for z in(.35,1.3,2.2)]
    return m
RB,RT,RP=2.70,3.64,.105                                   # platform 1-2: lower and upper chord of the riveted girder, half width of its posts
def rivets(m,P,n,r=.0095,mt='steer'): [m.lathe(p,n,[(r,0),(r*.8,.005),(0,.007)],mt,6) for p in P]
def colR():
    """column of platform 1-2: riveted from channels and lacing, down pipe beside it"""
    m=MB(); plinth(m,.40,.44); [m.box((e*.085,0,1.45),(.014,.170,2.62),'steer',.002) for e in(1,-1)]; [m.box((e*.062,f*.080,1.45),(.050,.012,2.62),'steer',.002) for e in(1,-1) for f in(1,-1)]
    for f in(1,-1):
        for k in range(13): z=.42+k*.17; a,b=(-.070,.070) if k%2 else (.070,-.070); m.prism([(a-.016,z),(a+.016,z),(b+.016,z+.17),(b-.016,z+.17)],'xz',f*.0895-.003,f*.0895+.003,'steer'); rivets(m,[(a,f*.0925,z+.004)],(0,f,0))
        m.box((0,f*.089,.30),(.18,.008,.24),'steer',.001); m.box((0,f*.089,2.62),(.18,.008,.20),'steer',.001); rivets(m,[(x,f*.093,z) for x in(-.065,.065) for z in(.21,.27,.33,.39,2.55,2.62,2.69)],(0,f,0))
    m.box((0,0,.165),(.30,.30,.022),'steer',.003)
    for e in(1,-1): m.prism([(e*.09,2.42),(e*.34,RB),(e*.09,RB)],'xz',-.006,.006,'steer'); m.prism([(e*.088,2.42),(e*.352,RB-.004),(e*.352,RB+.008),(e*.088,2.434)],'xz',-.05,.05,'steer')
    m.cyl((0,.165,.02),(0,.165,2.22),.053,'pvc',14); [m.lathe((0,.165,z),(0,0,1),[(.054,0),(.062,.004),(.062,.034),(.054,.038)],'pvc',14) for z in(.30,1.20,2.12)]; m.tube(smooth([(0,.165,2.20),(0,.20,2.36),(0,.42,2.50),(0,1.20,2.64),(0,1.98,2.78),(0,2.14,2.90),(0,2.17,3.20)],5),.050,'pvc',12)
    return m
def arcm(m,s,y0,z0,y1,z1,w=.115,d=.085,N=10):
    """curved bracket from a post up to the rafter: quarter of an ellipse with flanges on both edges"""
    C=[(y0+(y1-y0)*(1-math.cos(k/N*math.pi/2)),z0+(z1-z0)*math.sin(k/N*math.pi/2)) for k in range(N+1)]; T=[(math.sin(k/N*math.pi/2)*(y1-y0),math.cos(k/N*math.pi/2)*(z1-z0)) for k in range(N+1)]; S=[]
    for (y,z),(ty,tz) in zip(C,T): l=math.hypot(ty,tz); S.append((y,z,-tz/l,ty/l))
    for o,h,ww in((-d/2,.010,w),(0,d-.01,.010),(d/2,.010,w)): loft(m,[[(x,s*(y+ny*(o+q)),z+nz*(o+q)) for x,q in((-ww/2,-h/2),(ww/2,-h/2),(ww/2,h/2),(-ww/2,h/2))][::(1 if s<0 else -1)] for y,z,ny,nz in S],'steer')
def pst():
    """post of the riveted girder with the curved brackets to both rafters; +y looks towards the track"""
    m=MB(); [m.box((e*.080,0,3.22),(.012,.165,1.02),'steer',.002) for e in(1,-1)]; [m.box((e*.055,f*.078,3.22),(.045,.012,1.02),'steer',.002) for e in(1,-1) for f in(1,-1)]
    for f in(1,-1): m.box((0,f*.0875,2.86),(.36,.009,.26),'steer',.001); m.box((0,f*.0875,3.52),(.34,.009,.26),'steer',.001); rivets(m,[(x,f*.092,z) for x in(-.14,-.07,.07,.14) for z in(2.77,2.85,2.94,3.43,3.51,3.60)],(0,f,0))
    arcm(m,-1,.10,2.90,.88,3.90); arcm(m,1,.10,2.86,.66,3.44); m.prism([(-.09,3.50),(-.42,3.74),(-.42,3.90),(.42,3.62),(.42,3.50),(.09,3.30)],'yz',-.006,.006,'steer')
    return m
def trs():
    """riveted girder along the platform, half a bay of 3.6 m: two chords of angles, crossed web bars with plates"""
    m=MB(); L=3.6
    for z,k in((RB,1),(RT,-1)):
        m.box((0,0,z+k*.006),(L,.20,.012),'steer',.001); [m.box((0,e*.012,z+k*.052),(L,.010,.080),'steer',.001) for e in(1,-1)]; m.box((0,0,z+k*.0),(L,.006,.006),'steer',0)
    top,bot=RT-.05,RB+.05; N=[(-L/2,top),(-.90,bot),(0,top),(.90,bot),(L/2,top)]
    for i,((a,za),(b,zb)) in enumerate(zip(N,N[1:])):
        d=V((b-a,0,zb-za)).normalized(); n=V((-d.z,0,d.x)); h=.045 if i in(0,3) else .032
        for e in((1,-1) if i in(0,3) else (1,)): loft(m,[[V((x,e*.026,z))+n*u+V((0,v,0)) for u,v in((-h,-.007),(h,-.007),(h,.007),(-h,.007))] for x,z in((a,za),(b,zb))],'steer'); loft(m,[[V((x,e*.026,z))+n*u+V((0,v,0)) for u,v in((h-.010,0),(h,0),(h,e*.055),(h-.010,e*.055))][::e] for x,z in((a,za),(b,zb))],'steer')
    for x,z,k in((-.90,RB+.012,1),(.90,RB+.012,1),(0,RT-.012,-1)): m.prism([(x-.20,z),(x+.20,z),(x+.10,z+k*.19),(x-.10,z+k*.19)],'xz',-.007,.007,'steer'); [rivets(m,[(x+u,e*.0075,z+k*v) for u,v in((-.13,.05),(-.05,.05),(.05,.05),(.13,.05),(-.06,.13),(.06,.13))],(0,e,0)) for e in(1,-1)]
    rivets(m,[(-L/2+.15*i+.075,e*.017,RB+.062) for i in range(24) for e in(1,-1)],(0,1,0),.007) if 0 else None
    return m
def gpl():
    """plate where the rafters meet"""
    m=MB(); m.prism([(-.24,-.27),(.24,-.27),(.24,.07),(0,.14),(-.24,.07)],'yz',-.008,.008,'steer'); [rivets(m,[(e*.008,y,z) for y in(-.20,-.12,.12,.20) for z in(-.23,-.17,.0,.05)]+[(e*.008,y,-.23) for y in(-.04,.04)],(e,0,0)) for e in(1,-1)]; return m
def ltray():
    """rail for wires under the edge of the roof with one light bar and a small projector, 2.6 m"""
    m=MB(); L=2.6; m.box((0,0,.055),(L,.11,.012),'bige',.002); [m.box((0,e*.052,.028),(L,.006,.060),'bige',.001) for e in(1,-1)]
    for x in(-.95,.95): m.cyl((x,0,.06),(x,0,.74),.0065,'steel',6); m.box((x,0,.066),(.05,.17,.014),'steel',.001)
    m.box((-.25,0,-.020),(1.30,.070,.050),'white',.008); m.prism([(-.040,-.048),(.040,-.048),(.030,-.066),(-.030,-.066)],'yz',-.88,.38,'glow'); [m.box((x,0,-.045),(.022,.082,.046),'white',.005) for x in(-.89,.39)]
    m.box((.86,0,.130),(.17,.10,.12),'steel',.010); m.box((.86,.052,.130),(.13,.006,.085),'glassd',.002); m.tube(smooth([(.76,0,.13),(.70,.02,.16),(.66,0,.09),(.60,0,.066)],4),.008,'cable',6)
    return m
def lbar():
    """single light bar at the ridge"""
    m=MB(); m.box((0,0,0),(1.30,.070,.050),'white',.008); m.prism([(-.040,-.028),(.040,-.028),(.030,-.046),(-.030,-.046)],'yz',-.63,.63,'glow'); [m.box((x,0,-.025),(.022,.082,.046),'white',.005) for x in(-.64,.64)]; [m.box((x,0,.10),(.03,.03,.16),'steel',.002) for x in(-.42,.42)]; return m
def duc():
    """covered cable duct on hangers beside the columns, half a bay of 3.6 m, water pipe behind"""
    m=MB(); L=3.6; m.box((0,0,.050),(L,.235,.100),'bige',.006); m.box((0,0,.104),(L,.250,.010),'bige',.002)
    for x in(-1.62,-.70,.22,1.14): m.box((x,0,-.012),(.030,.315,.020),'bige',.002); [m.cyl((x,e*.142,-.03),(x,e*.142,.125),.006,'galv',6) for e in(1,-1)]
    for x in(-1.2,.6): m.box((x,.04,-.040),(.040,.62,.030),'galv',.002); [m.cyl((x,y,-.06),(x,y,.50),.0055,'galv',6) for y in(-.24,.32)]
    m.cyl((-L/2,.26,.030),(L/2,.26,.030),.030,'pvc',10); return m
def beamv(m,y0,z0,h0,y1,z1,h1,w,t,mat):
    """I beam across the platform with upright ends, so that it can be stretched in y"""
    for k in(1,-1):
        S=[[(x,y,z+k*h/2-(k*t if q else 0)) for x,q in((-w/2,0),(w/2,0),(w/2,1),(-w/2,1))] for y,z,h in((y0,z0,h0),(y1,z1,h1))]; loft(m,S,mat)
    loft(m,[[(x,y,z+q*h/2) for x,q in((-t*.45,-1),(t*.45,-1),(t*.45,1),(-t*.45,1))] for y,z,h in((y0,z0,h0),(y1,z1,h1))],mat)
VZ,RZ_,EZ=3.36,4.52,4.10                                  # valley over the columns, ridge, outer edge (centre lines of the rafters)
def ladder():
    """cable rack under the roof, 2.5 m"""
    m=MB(); [m.box((0,e*.17,.030),(2.50,.006,.070),'galv',.001) for e in(1,-1)]; [m.box((-1.125+i*.25,0,.010),(.034,.336,.016),'galv',.001) for i in range(10)]
    for y,r in((-.125,.019),(-.082,.014),(-.045,.022),(.004,.017),(.046,.012),(.082,.020),(.128,.015)): m.tube([(-1.25+2.5*i/6,y+.004*math.sin(i*2.1+y*60),.019+r) for i in range(7)],r,'cable',7)
    for x in(-.95,.95):
        for e in(1,-1): m.cyl((x,e*.182,-.02),(x,e*.182,.62),.0055,'galv',6)
        m.box((x,0,-.012),(.041,.44,.021),'galv',.001)
    return m
def boxes():
    """junction boxes, coils of cable and pipes hung at the ridge"""
    m=MB(); m.box((0,0,.42),(.05,.05,.90),'galv',.003); m.box((0,0,-.03),(1.10,.05,.05),'galv',.003)
    for x,w,d,h,mt in((-.36,.34,.17,.42,'lgrey'),(.10,.24,.20,.34,'dgrey'),(.45,.26,.15,.30,'lgrey')):
        m.box((x,.11,.06),(w,d,h),mt,.010); m.box((x,.11+d/2+.003,.06),(w-.05,.006,h-.06),mt,.002); m.cyl((x+w*.36,.11+d/2+.004,.06),(x+w*.36,.11+d/2+.014,.06),.010,'galv',10)
        for k in range(5): a=x-w*.36+w*.18*k; m.cyl((a,.11,.06-h/2-.03),(a,.11,.06-h/2+.004),.013,'cable',8); m.tube(smooth([(a,.11,.05-h/2),(a+.02,.11,-.02-h/2-.05*(k%3)),(a*.7+.06,.06,-.10-h/2+.04*(k%2)),(a*.5+.05,-.02,.04),(a*.35,-.05,.35)],4),.0075,'cable',6)
    for z in range(10): m.box((.10,.215,-.09+z*.030),(.20,.012,.010),'dgrey',.001)
    for k in range(3): m.tube(smooth([(-.62+.02*k+.13*math.cos(a*math.pi/6),-.06-.012*k,.02+.13*math.sin(a*math.pi/6)) for a in range(12)],2,True),.0070,'cable',6,True)
    return m
def pillar(k):
    """green pillar with the line number"""
    m=MB(); w=.80; m.box((0,0,.34),(w,w,.64),'pg',.010); m.box((0,0,.020),(w+.03,w+.03,.04),'dgrey',.004); m.box((0,0,1.29),(w-.004,w-.004,1.30),'pw',.004); m.box((0,0,3.16),(w,w,2.44),'pg',.010)
    for z in(.658,1.942): m.box((0,0,z),(w+.004,w+.004,.012),'lgrey',.001)
    for u,n in(((-1,0,0),(0,1,0)),((1,0,0),(0,-1,0)),((0,1,0),(1,0,0)),((0,-1,0),(-1,0,0))): decal(m,k,V(n)*(w/2-.0008)+V((0,0,1.30)),u,(0,0,1),.745,1.276)
    return m
def nameboard(a,b,bars=True):
    """station name, lit from within, hung on three black bars with punched angles at the top. a: face towards +y, b: towards -y"""
    m=MB(); w,h=2.62,.727; m.box((0,0,.03),(w+.13,.150,h+.20),'dark',.008)
    for e,n in((1,a),(-1,b)):
        decal(m,n,(0,e*.0762,0),(-e,0,0),(0,0,1),w,h,'lit')
        for z,t in((h/2+.075,.026),(-h/2-.032,.020)): m.box((0,e*.077,z),(w+.12,.010,t),'dark',.002)
        for x in(-w/2-.03,w/2+.03): m.box((x,e*.077,0),(.022,.010,h+.08),'dark',.002)
        m.box((e*(w/2-.17),e*.0765,h/2+.045),(.27,.003,.034),'dgrey',.0005)
    if not bars: return m
    for x in(-1.20,.02,1.20):
        m.box((x,.052,.98),(.040,.006,1.24),'dark',.001); m.box((x-.017,.035,.98),(.006,.034,1.24),'dark',.001)
        m.box((x+.030,.050,1.52),(.045,.005,.30),'galv',.001); m.box((x+.052,.02,1.52),(.005,.060,.30),'galv',.001); [m.cyl((x+.030,.0525,1.42+k*.05),(x+.030,.0555,1.42+k*.05),.008,'dark',8) for k in range(5)]
        m.prism([(-.02,1.55),(-.05,1.60),(-.42,1.50),(-.40,1.44)],'yz',x+.005,x+.011,'galv',.001) if x!=.02 else None; bolt(m,(x+.03,.054,1.46),(0,1,0),.007,'galv')
    m.tube(smooth([(1.05,.0,.50),(1.06,.02,.80),(1.12,.0,1.10),(1.05,.03,1.52)],4),.007,'cable',6); return m
def bdboard(n):
    """departure board: line, destination, light dots; the same on both faces"""
    m=MB(); w,h=1.86,.651; m.box((0,0,0),(.17,w+.05,h+.05),'dark',.008); [m.cyl((0,y,h/2),(0,y,h/2+.85),.016,'dark',10) for y in(-.62,.62)]; [decal(m,n,(e*.0862,0,0),(0,e,0),(0,0,1),w,h,'lit') for e in(1,-1)]
    for e in(1,-1): m.box((e*.090,0,h/2+.012),(.022,w+.04,.018),'dark',.002)
    m.tube(smooth([(0,.62,h/2),(.03,.66,h/2+.25),(.02,.63,h/2+.60)],4),.009,'cable',6); return m
def hdboard(n):
    m=MB(); w,h=1.455,.268; m.box((0,0,0),(.085,w+.03,h+.03),'dark',.006); [m.cyl((0,y,h/2),(0,y,h/2+.95),.012,'dark',10) for y in(-.42,.42)]; [decal(m,n,(e*.0434,0,0),(0,e,0),(0,0,1),w,h,'lit') for e in(1,-1)]; return m
def exitboard(n,w,h):
    m=MB(); m.box((0,0,.01),(.13,w+.06,h+.09),'dark',.008); [m.box((0,y,h/2+.03+l/2),(.034,.034,l),'dark',.003) for y,l in(((-w*.42,.80),(0,1.62),(w*.42,.80)) if w>2 else ((-w*.34,.78),(w*.34,.78)))]; [decal(m,n,(e*.0660,0,0),(0,e,0),(0,0,1),w,h,'lit') for e in(1,-1)]; return m
def lcab():
    """steel case on a column with its small light, sign for parents above"""
    m=MB(); m.box((-.20,0,1.52),(.115,.225,1.16),'sus',.006); m.box((-.2595,0,1.40),(.004,.200,.86),'sus',.001); m.box((-.2575,0,.915),(.010,.205,.040),'grn',.002); m.box((-.20,0,2.14),(.120,.235,.085),'sus',.003); decal(m,'child',(-.2584,0,1.955),(0,-1,0),(0,0,1),.185,.303); m.cyl((-.258,.085,1.60),(-.264,.085,1.60),.010,'dark',10); return m
def emgA(w=.1395):
    """collar with the red and white band, push button, sign standing out over the platform edge"""
    m=MB(); L=2*w-.011
    for u,n,k in(((0,-1,0),(-1,0,0),2*w),((0,1,0),(1,0,0),2*w),((-1,0,0),(0,1,0),2*w),((1,0,0),(0,-1,0),2*w)): m.part(); decal(m,'stopb',V(n)*w+V((0,0,2.33)),u,(0,0,1),k,.402,'decm')
    m.box((0,w+.052,1.36),(.150,.10,.21),'yel',.010); m.cyl((0,w+.102,1.375),(0,w+.112,1.375),.040,'red',20); m.lathe((0,w+.110,1.375),(0,1,0),[(.027,0),(.027,.011),(.020,.016),(0,.017)],'red',18); m.box((0,w+.103,1.285),(.115,.004,.026),'pw',.0005)
    m.box((0,w+.155,2.22),(.012,.245,.480),'pw',.002); [decal(m,'emg',(s*.0068,w+.155,2.22),(0,s,0),(0,0,1),.235,.465) for s in(1,-1)]; [m.box((0,w+.02,z),(.026,.05,.024),'galv',.002) for z in(2.08,2.36)]; return m
def yst(): m=MB(); m.box((0,-.1375,1.45),(.142,.004,1.30),'yel',.0005); decal(m,'ystr',(0,-.1400,1.45),(1,0,0),(0,0,1),.136,1.28); return m
def lamp():
    """light with two bare tubes in a white tray"""
    m=MB(); m.prism([(-.105,.075),(-.035,.115),(.035,.115),(.105,.075),(.100,.070),(.034,.098),(-.034,.098),(-.100,.070)],'yz',-.63,.63,'white'); m.box((0,0,.125),(1.10,.07,.030),'white',.003)
    for y in(-.052,.052):
        m.cyl((-.585,y,.055),(.585,y,.055),.0145,'glow',12,cap=False)
        for x in(-.605,.605): m.box((x,y,.062),(.040,.036,.052),'white',.006)
    for x in(-.40,.40): m.cyl((x,0,.135),(x,0,.40),.006,'galv',8)
    return m
def duct():
    """cable tray hung under the canopy, one bay"""
    m=MB(); m.box((0,0,0),(2.50,.20,.006),'galv',.001)
    for e in(1,-1): m.box((0,e*.10,.025),(2.50,.005,.055),'galv',.001)
    for y,r in((-.06,.018),(-.02,.013),(.02,.020),(.062,.011)): m.tube([(-1.25+2.5*i/8,y,.006+r+.004*math.sin(i*1.7+y*40)) for i in range(9)],r,'cable',7)
    for x in(-.85,.85): [m.cyl((x,e*.11,0),(x,e*.11,.34),.005,'galv',6) for e in(1,-1)]
    return m
def speaker(): m=MB(); m.box((0,0,-.10),(.26,.17,.20),'lgrey',.014); m.cyl((0,0,0),(0,0,.24),.012,'galv',10); [decal(m,'grille',(0,e*.0855,-.10),(-e,0,0),(0,0,1),.20,.15) for e in(1,-1)]; return m
def camera():
    m=MB(); m.cyl((0,0,0),(0,0,.22),.014,'galv',10); m.box((0,0,-.02),(.07,.07,.045),'white',.008); o=MB(); o.box((0,0,0),(.24,.085,.085),'white',.012); o.box((.02,0,.050),(.27,.100,.010),'white',.003); o.cyl((.12,0,0),(.128,0,0),.032,'glassd',18); m.add(o,T_(.05,0,-.09)@Matrix.Rotation(.28,4,'Y')); return m
def hang(m,X,z0,z1): [m.cyl((x,0,z0),(x,0,z1),.011,'galv',10) for x in X]
def bd2(a,b):
    """departure board of Yurakucho; a: picture on the +x face, b: on the other"""
    m=MB(); w,h=1.66,.596; m.box((0,0,0),(.19,w+.05,h+.05),'dark',.008)
    for n,e in((a,1),(b,-1)): decal(m,n,(e*.0962,0,0),(0,e,0),(0,0,1),w,h,'lit'); m.box((e*.100,0,h/2+.012),(.022,w+.04,.018),'dark',.002)
    return m
def lb(a,b):
    """lit board with number, colour of the line and destination"""
    m=MB(); w,h=.97,.57; m.box((0,0,0),(.12,w+.03,h+.03),'dark',.008); [decal(m,n,(e*.0612,0,0),(0,e,0),(0,0,1),w,h,'lit') for n,e in((a,1),(b,-1))]
    return m
def tw(a,b):
    m=MB(); w,h=3.30,.295; m.box((0,0,0),(.15,w+.05,h+.05),'dark',.008); [decal(m,n,(e*.0762,0,0),(0,e,0),(0,0,1),w,h,'lit') for n,e in((a,1),(b,-1))]; return m
def eb(n,w,h):
    m=MB(); m.box((0,0,0),(.17,w+.06,h+.06),'dark',.008); [decal(m,n,(e*.0862,0,0),(0,e,0),(0,0,1),w,h,'lit') for e in(1,-1)]; return m
def ynm(y=.1375): m=MB(); m.box((0,-y,1.72),(.155,.010,.93),'pw',.001); decal(m,'ynm',(0,-y-.0056,1.72),(1,0,0),(0,0,1),.145,.918); return m
def clock():
    m=MB(); m.box((0,0,-.33),(.62,.15,.62),'dgrey',.030); hang(m,(-.20,.20),-.02,1.15); h,k=14+31/60,31
    for e in(1,-1):
        decal(m,'clock',(0,e*.0755,-.33),(-e,0,0),(0,0,1),.555,.555,'lit')
        for a,l,w in((h/12*2*math.pi,.135,.020),(k/60*2*math.pi,.200,.013)): d=V((-e*math.sin(a),0,math.cos(a))); s=V((-d.z,0,d.x)); c=V((0,e*.0785,-.33)); m.part(); q=[c-d*.035-s*w/2,c+d*l-s*w*.35,c+d*l+s*w*.35,c-d*.035+s*w/2]; m.f(q if e<0 else q[::-1],'seam')
        m.cyl((0,e*.0755,-.33),(0,e*.082,-.33),.013,'seam',12)
    return m
# ---------- on the platform ----------
def vend(k):
    """drinks machine with its display of bottles"""
    m=MB(); rn=random.Random(k); body='pw'; W_,D_,H_=1.02,.70,1.83; f=D_/2
    yb=f-.186; ym=(yb-D_/2)/2; m.box((0,ym,H_/2+.03),(W_,yb+D_/2,H_-.06),body,.014); m.box((0,(yb+f-.06)/2,.46),(W_,f-.06-yb,.76),body,.004); m.box((0,(yb+f-.06)/2,1.75),(W_,f-.06-yb,.10),body,.004); [m.box((e*(W_/2-.012),(yb+f-.06)/2,1.27),(.024,f-.06-yb,.88),body,.002) for e in(1,-1)]; m.box((0,f-.10,1.692),(W_-.12,.05,.014),'glow',.002) if 'glow' in GM else 0; m.box((0,0,.03),(W_-.06,D_-.10,.06),'dgrey',.004); m.box((0,f-.045,H_-.075),(W_-.01,.05,.13),body,.006); decal(m,'vtop%d'%k,(-.0,f-.0190,H_-.075),(-1,0,0),(0,0,1),.62,.125,'lit')
    m.box((0,f-.045,.78),(W_-.01,.05,.13),'lgrey',.004)
    for x in(-W_/2+.025,W_/2-.025): m.box((x,f-.045,1.27),(.05,.05,.88),body,.006)
    m.box((0,f-.055,.42),(W_-.01,.05,.62),body,.008); decal(m,'vfront',(0,f-.0298,.42),(-1,0,0),(0,0,1),W_-.03,.600); m.box((0,f-.18,1.27),(W_-.08,.004,.88),'white',0)
    for r,z in enumerate((.87,1.155,1.44)):
        m.box((0,f-.115,z-.012),(W_-.10,.125,.018),'lgrey',.002); decal(m,'vbtn',(0,f-.050,z-.030),(-1,0,0),(0,0,1),W_-.11,.050,'lit')
        for i in range(10):
            c=rn.randrange(8); x=-.405+i*.090; t=rn.random()<.5; hh=.205 if t else .120; rr=.0315 if t else .0330; y=f-.125
            m.lathe((x,y,z),(0,0,1),[(rr*.92,0),(rr,.006),(rr,hh*.62 if t else hh-.006),(rr*(.45 if t else .9),hh*.86 if t else hh),(.013 if t else 0,hh*.90 if t else hh)]+([(.013,hh*.90),(.014,hh),(0,hh)] if t else []),'can%d'%c,10,ref=(0,1,0))
            m.part(); P=[]; w=5
            for j in range(w+1): a=math.radians(-58+116*j/w); P.append((x-(rr+.0007)*math.sin(a),y+(rr+.0007)*math.cos(a)))
            z0,z1=z+.022,z+(hh*.56 if t else hh-.022); v=AT['can%d'%c]
            for j in range(w): m.f([(*P[j],z0),(*P[j+1],z0),(*P[j+1],z1),(*P[j],z1)],'dec:can%d'%c,[(j/w,0),((j+1)/w,0),((j+1)/w,1),(j/w,1)])
    decal(m,'vpan',(-W_/2+.17,f-.0282,.475),(-1,0,0),(0,0,1),.24,.44); m.box((.16,f-.031,.26),(.50,.012,.17),'dgrey',.006); m.box((.16,f-.022,.275),(.46,.010,.13),'glassd',.004); m.cyl((.16,f-.02,.205),(.16,f-.012,.205),.012,'alu',12)
    m.box((W_/2-.035,f-.026,.60),(.022,.016,.10),'alu',.003); m.box((0,f-.030,.105),(W_-.06,.006,.035),'dgrey',.001); return m
def bins():
    m=MB()
    for i in range(3):
        x=(1-i)*.44; m.box((x,0,.50),(.425,.40,.92),'sus',.010); m.box((x,0,.020),(.38,.36,.04),'dgrey',.004); m.prism([(-.20,.96),(.20,.96),(.20,.985),(-.20,1.03)],'yz',x-.2125,x+.2125,'sus',.004); m.box((x,.201,.42),(.395,.004,.62),'sus',.002); m.box((x+.17,.206,.45),(.012,.010,.09),'alu',.002)
        decal(m,'bin%d'%i,(x,.2010,.665) if 0 else (x,.2036,.60),(-1,0,0),(0,0,1),.34,.215)
        if i<2: m.lathe((x,.1995,.835),(0,1,0),[(.076,0),(.076,.006),(.062,.006)],'alu',24); m.cyl((x,.197,.835),(x,.2015,.835),.062,'seam',24)
        else: m.box((x,.201,.835),(.31,.006,.105),'alu',.004); m.box((x,.2035,.835),(.28,.004,.078),'seam',.001)
    return m
def bench(mat='seat'):
    """four shells on a beam, set side-on to the train as they are now"""
    m=MB(); m.box((0,-.02,.355),(2.05,.07,.05),'hgrey',.006)
    for x in(-.72,.72): m.box((x,-.02,.18),(.055,.055,.33),'hgrey',.006); m.box((x,-.02,.010),(.07,.46,.020),'hgrey',.005); [bolt(m,(x,y,.020),(0,0,1),.010) for y in(-.20,.16)]
    prof=[(.235,.402),(.205,.425),(.10,.408),(-.02,.392),(-.13,.396),(-.185,.430),(-.215,.52),(-.245,.68),(-.262,.80),(-.268,.835)]; P=[V((0,a,b)) for a,b in prof]; P=smooth(P,2)
    for i in range(4):
        x0=-.765+i*.51; m.part(); N=8; G=[]
        for p in P: G.append([(x0+(j/N-.5)*.455,p.y+.016*(2*abs(j/N-.5))**3*(1 if p.z>.5 else 0),p.z+.030*(2*abs(j/N-.5))**4*(1 if p.z<.5 else 0)) for j in range(N+1)])
        th=.011
        for a,b in zip(G,G[1:]):
            d=(V(b[4])-V(a[4])).normalized(); n=V((0,-d.z,d.y))*-1; n=n if n.z>0 or n.y>.3 else -n
            for j in range(N):
                q=[a[j],a[j+1],b[j+1],b[j]]; k=(V(q[1])-V(q[0])).cross(V(q[3])-V(q[0])); q=q if k.dot(n)>0 else q[::-1]; m.f(q,mat); m.f([tuple(V(p)-n*th) for p in q[::-1]],mat)
        for s in(0,N):
            for a,b in zip(G,G[1:]):
                d=(V(b[4])-V(a[4])).normalized(); n=V((0,-d.z,d.y))*-1; n=n if n.z>0 or n.y>.3 else -n; q=[a[s],b[s],tuple(V(b[s])-n*th),tuple(V(a[s])-n*th)]; k=(V(q[1])-V(q[0])).cross(V(q[3])-V(q[0])); m.f(q if k.x*(1 if s else -1)>0 else q[::-1],mat)
        for y,z in((.05,.375),(-.10,.375)): m.box((x0,y,z),(.16,.035,.020),'hgrey',.003)
    for i in range(5): x=-1.02+i*.51; m.tube(smooth([(x,.16,.36),(x,.17,.50),(x,.13,.585),(x,-.02,.592),(x,-.13,.585)],4),.013,'alu',8)
    return m
def panel(a,b):
    """free-standing frame with a poster on each half, lit from inside"""
    m=MB(); m.box((0,0,1.22),(2.10,.14,1.62),'alu',.010); [m.box((x,0,.21),(.07,.10,.42),'alu',.006) for x in(-.92,.92)]; [m.box((x,0,.010),(.16,.36,.020),'hgrey',.003) for x in(-.92,.92)]
    for e in(1,-1):
        for i,n in enumerate((a,b) if e>0 else (b,a)): x=(-.505 if i else .505)*e; decal(m,n,(x,e*.0708,1.22),(-e,0,0),(0,0,1),.97,1.455,'lit')
        m.box((0,e*.0705,1.22),(.030,.003,1.50),'alu',.001)
    return m
def info():
    """timetable and route map"""
    m=MB(); m.box((0,0,1.36),(2.02,.09,1.12),'dgrey',.008); [m.cyl((x,0,0),(x,0,1.96),.030,'alu',14) for x in(-1.04,1.04)]; [m.box((x,0,.008),(.18,.30,.016),'hgrey',.003) for x in(-1.04,1.04)]
    for e in(1,-1): decal(m,'time',(e*.645,e*.0457,1.36),(-e,0,0),(0,0,1),.70,.99,'lit'); decal(m,'map',(e*-.355,e*.0457,1.36),(-e,0,0),(0,0,1),1.24,.876,'lit')
    return m
def ext():
    m=MB(); m.box((0,0,.42),(.30,.22,.84),'red',.012); m.box((0,.111,.46),(.26,.006,.70),'red',.003); decal(m,'fire',(0,.1148,.60),(-1,0,0),(0,0,1),.20,.20); m.box((.09,.118,.38),(.020,.012,.08),'alu',.002); m.box((0,0,.01),(.32,.24,.02),'dgrey',.002); return m
def aed(): m=MB(); m.box((0,0,1.06),(.42,.24,.52),'white',.014); m.box((0,.122,1.06),(.36,.006,.44),'glassd',.004); decal(m,'aed',(0,.1258,1.06),(-1,0,0),(0,0,1),.26,.26,'lit'); m.box((0,0,.40),(.14,.12,.80),'lgrey',.008); m.box((0,0,.012),(.36,.28,.024),'hgrey',.003); m.lathe((0,0,1.32),(0,0,1),[(.03,0),(.03,.05),(.018,.07),(0,.075)],'lensr',14); return m
def fence():
    """end of the platform: steel tube railing, 2 m, notice"""
    m=MB(); m.tube([(-1.0,0,1.05),(1.0,0,1.05)],.030,'sus',14); m.tube([(-1.0,0,.16),(1.0,0,.16)],.017,'sus',10)
    for x in(-.99,0,.99): m.cyl((x,0,0),(x,0,1.05),.024,'sus',12); m.lathe((x,0,0),(0,0,1),[(.055,0),(.055,.008),(.026,.012)],'sus',16)
    for i in range(16): x=-.93+i*.124; m.cyl((x,0,.16),(x,0,1.05),.0095,'sus',8)
    m.box((0,.034,.72),(.62,.008,.42),'white',.002); decal(m,'noent',(0,.0386,.72),(-1,0,0),(0,0,1),.60,.408); m.box((0,-.034,.72),(.62,.008,.42),'white',.002); decal(m,'noent',(0,-.0386,.72),(1,0,0),(0,0,1),.60,.408); return m
def monitor():
    """screens for the crew"""
    m=MB(); m.cyl((0,0,0),(0,0,2.5),.040,'galv',14); m.box((0,0,.01),(.24,.24,.02),'galv',.003); m.box((0,.05,2.12),(1.02,.26,.46),'dgrey',.010); [decal(m,'itv',(x,.1808,2.12),(-1,0,0),(0,0,1),.47,.38,'lit') for x in(-.25,.25)]; m.prism([(.18,2.35),(.42,2.30),(.42,2.315),(.18,2.365)],'yz',-.52,.52,'dgrey'); return m
SW,SL,SN,EW=2.36,6.60,21,1.30                              # stair well: clear width, length of the hole, steps; width of the escalator beside it
def wall(m,a,b,z0,z1,t,mat,cop='sus',n=0):
    """panelled wall between two points of the plan with a steel coping"""
    a,b=V((*a,0)),V((*b,0)); L=(b-a).length; M=Matrix.Translation((a+b)/2)@Matrix.Rotation(math.atan2(b.y-a.y,b.x-a.x),4,'Z'); o=MB(); o.box((0,0,(z0+z1)/2),(L,t,z1-z0),mat,.004); o.box((0,0,z1+.035),(L+.02,t+.06,.075),cop,.014); n=n or max(1,round(L/.95))
    for i in range(1,n): x=-L/2+L*i/n; [o.box((x,e*(t/2+.0002),(max(z0,0)+z1)/2),(.005,.0016,z1-max(z0,0)-.01),'seam',.0002) for e in(1,-1)]
    for e in(1,-1): o.box((0,e*(t/2+.004),.05),(L,.008,.10),'dgrey',.001)
    m.add(o,M)
def stairend(m,a,b,x,zf):
    """foot of a stair well: wall down to the ceiling of the passage, and the start of the passage behind it"""
    zc,d=-1.44,2.6; m.f([(x,a,zc),(x,b,zc),(x,b,0),(x,a,0)],'pan'); m.f([(x,a,zc),(x-d,a,zc),(x-d,b,zc),(x,b,zc)][::-1],'pan'); m.f([(x-d,a,zf),(x-d,b,zf),(x-d,b,zc),(x-d,a,zc)],'pan'); m.f([(x-d,a,zf),(x+.6,a,zf),(x+.6,b,zf),(x-d,b,zf)],'stepc')
    m.f([(x-d,b,zf),(x,b,zf),(x,b,zc),(x-d,b,zc)],'pan'); m.f([(x-d,a,zf),(x,a,zf),(x,a,zc),(x-d,a,zc)][::-1],'pan'); m.box((x-.9,(a+b)/2,zc-.02),(.10,min(1.2,b-a-.2),.035),'glow',.004)
def stair(esc):
    """stairs down from the platform, beginning at +x and falling towards -x; with esc an escalator runs beside them (-y)"""
    m=MB(); h,tr,T=.165,.29,.12; x0=SL/2-.10; m.f([(-SL/2,-SW/2-(EW/2+T if esc else 0),-SN*.165-.01),(SL/2,-SW/2-(EW/2+T if esc else 0),-SN*.165-.01),(SL/2,SW/2+(EW/2 if esc else 0),-SN*.165-.01),(-SL/2,SW/2+(EW/2 if esc else 0),-SN*.165-.01)],'stepc'); Y0=EW/2 if esc else 0; zb=-SN*h-.3; T=.12; ya,yb=Y0-SW/2,Y0+SW/2
    for i in range(SN): x=x0-i*tr; z=-i*h; m.box((x-tr/2,Y0,z-h/2),(tr+.012,SW,h),'stepc',.004); m.box((x-tr+.024,Y0,z+.0012),(.030,SW-.02,.004),'pw',.0004)
    for k in range(5): m.box((x0+.10,Y0+(-.4+k*.2)*SW,.003),(.18,.02,.004),'pw',.0003) if 0 else None
    for y in((ya-T/2,yb+T/2)): wall(m,(-SL/2,y),(SL/2,y),0,1.02,T,'pan'); m.f([(-SL/2,y+(T/2 if y<Y0 else -T/2),zb),(SL/2,y+(T/2 if y<Y0 else -T/2),zb),(SL/2,y+(T/2 if y<Y0 else -T/2),0),(-SL/2,y+(T/2 if y<Y0 else -T/2),0)][::(1 if y>Y0 else -1)],'pan')
    yl=(-SW/2-EW/2-T if esc else -SW/2-T); wall(m,(-SL/2-T/2,yb+T),(-SL/2-T/2,yl),0,1.02,T,'pan'); stairend(m,ya,yb,-SL/2,-SN*h); [decal(m,n,(-SL/2+.004,Y0+u,-.66),(0,1,0),(0,0,1),.80,1.18,'lit') for n,u in(('ps1',-.62),('ps4',.62))]
    decal(m,'smoke',(-SL/2+.0012,Y0,.56),(0,-1,0),(0,0,1),1.7,.63,'lit'); decal(m,'smoke',(-SL/2-T-.0012,Y0,.56),(0,-1,0),(0,0,1),1.7,.63) if 0 else decal(m,'smoke',(-SL/2-T-.0012,Y0,.56),(0,-1,0),(0,0,1),1.7,.63)
    for e in(1,-1):                                       # handrails, two heights, on brackets
        y=Y0+e*(SW/2-.075); a,b=V((x0+.02,y,.80)),V((x0-SN*tr,y,.80-SN*h)); 
        for dz in(0,-.18): m.tube(smooth([a+V((.12,e*.06,dz)),a+V((.10,0,dz)),a+V((0,0,dz))],3)+[b+V((0,0,dz))],.0185,'sus',10)
        for k in range(7): p=a.lerp(b,(k+.3)/7); [m.tube([p+V((0,0,dz-.018)),p+V((0,0,dz-.055)),p+V((0,e*.075,dz-.055))],.007,'sus',6) for dz in(0,-.18)]
    for y in((yb+T/2,) if esc else (yb+T/2,ya-T/2)):       # steel barrier beside the first step
        X=SL/2+.12; m.tube(smooth([(X,y,.02),(X,y,.94),(X+.07,y,1.02),(X+.55,y,1.02),(X+.62,y,.94),(X+.62,y,.02)],4),.024,'sus',12); m.tube([(X,y,.52),(X+.62,y,.52)],.016,'sus',10); m.tube([(X+.31,y,.02),(X+.31,y,1.02)],.016,'sus',10); [m.lathe((x,y,0),(0,0,1),[(.050,0),(.050,.008),(.026,.012)],'sus',14) for x in(X,X+.31,X+.62)]
    decal(m,'stp',(SL/2-.62,yb+T+.0012,.60),(-1,0,0),(0,0,1),.74,.174); decal(m,'stp',(SL/2-.62,ya-T-.0012 if not esc else yl-.0012,.60),(1,0,0),(0,0,1),.74,.174) if not esc else None
    if esc:
        yc=ya-T-EW/2+.02; g=math.radians(30); W_=.80; xt=SL/2-1.15   # top landing, then 30 degrees down
        path=lambda dz,o=0.: [(SL/2+.28,dz),(xt+.35,dz),(xt+.05,dz-.02),(xt-.20,dz-.09),(xt-.20-4.9,dz-.09-4.9*math.tan(g))]
        m.box((SL/2-.30,yc,-.006),(1.30,1.06,.014),'sus',.002); [m.box((SL/2-.90+.012*k,yc,.0025),(.004,W_-.04,.004),'tread',0) for k in range(6)]; m.box((SL/2-.955,yc,.002),(.05,W_,.006),'yel',.001)
        for i in range(15):
            x=xt+.22-i*.40; z=0 if i==0 else -.03 if i==1 else -.10-(i-2)*.231; m.box((x-.20,yc,z-.11),(.404,W_,.215),'tread',.004); m.box((x-.392,yc,z+.0015),(.020,W_,.003),'yel',0); [m.box((x-.20,yc+e*(W_/2-.012),z+.0015),(.39,.022,.003),'yel',0) for e in(1,-1)]; [m.box((x-.20,yc-.36+k*.045,z+.003),(.385,.012,.006),'tread',0) for k in range(17)] if i<9 else None
        for e in(1,-1):
            y=yc+e*(W_/2+.075); R=.40; top=[(SL/2+.36-R*(1-math.cos(a)) if 0 else SL/2+.02+R*math.sin(a),.50+R*math.cos(a)) for a in [math.pi*k/12 for k in range(13)]]; low=[(q[0],q[1]) for q in path(.90)]; H=low[::-1][:-1]+[(SL/2+.02-.01,.90)]+top[1:]; m.tube([(x,y,z) for x,z in smooth_(H)],.036,'hr',12)
            B=[(q[0],q[1]) for q in path(.86)][::-1][:-1]+[(SL/2+.02,.86)]+[(SL/2+.02+(R-.045)*math.sin(a),.50+(R-.045)*math.cos(a)) for a in [math.pi*k/10 for k in range(1,11)]]; F_=[(SL/2+.02,.14),(xt+.35,.14),(xt+.05,.12),(xt-.20,.05),(xt-5.1,.05-4.9*math.tan(g))]
            m.prism([(x,z) for x,z in B]+F_[0:],'xz',y-.007,y+.007,'gpan'); K=[(SL/2+.30,.13),(xt+.35,.13),(xt+.05,.11),(xt-.20,.04),(xt-5.1,.04-4.9*math.tan(g))]
            m.prism(K+[(x,z-.22) for x,z in K[::-1]],'xz',min(y-e*.055,y+e*.095),max(y-e*.055,y+e*.095),'sus',.004)
        wall(m,(-SL/2,yl+T/2),(SL/2-.55,yl+T/2),0,1.02,T,'pan'); m.f([(-SL/2,yl+T,zb),(SL/2,yl+T,zb),(SL/2,yl+T,0),(-SL/2,yl+T,0)][::-1],'pan'); stairend(m,yl+T,ya-T,-SL/2,-SN*h); m.f([(-SL/2,ya-T,zb),(SL/2,ya-T,zb),(SL/2,ya-T,0),(-SL/2,ya-T,0)],'pan')
    return m
def smooth_(P):
    q=smooth([(x,0,z) for x,z in P],3); return [(v.x,v.z) for v in q]
def lift():
    """lift tower in dark glass with steel doors, lettering over the door (+x)"""
    m=MB(); w,d,h=2.1,2.0,3.55; m.box((0,0,.22),(w+.03,d+.03,.44),'pan',.008)
    for x in(-w/2,w/2):
        for y in(-d/2,d/2): m.box((x,y,h/2),(.11,.11,h),'dgrey',.006)
    for z in(.47,1.55,2.55,h-.06):
        for y in(-d/2,d/2): m.box((0,y,z),(w,.07,.07),'dgrey',.004)
        for x in(-w/2,w/2): m.box((x,0,z),(.07,d,.07),'dgrey',.004) if z!=1.55 or x<0 else None
    for y in(-d/2,d/2): m.box((0,y,h/2+.2),(w-.10,.012,h-.5),'glassd',0)
    m.box((-w/2,0,h/2+.2),(.012,d-.10,h-.5),'glassd',0); m.box((w/2-.01,0,2.9),(.012,d-.10,1.2),'glassd',0); [m.box((w/2-.01,e*.76,1.3),(.012,.40,2.2),'glassd',0) for e in(1,-1)]
    m.box((w/2,0,1.07),(.060,1.16,2.14),'sus',.006); [m.box((w/2+.032,e*.232,1.06),(.010,.455,2.06),'sus',.003) for e in(1,-1)]; [m.box((w/2+.0385,e*.20,1.38),(.004,.13,.62),'glassd',.001) for e in(1,-1)]; m.box((w/2+.034,0,1.06),(.008,.006,2.06),'seam',0); m.box((w/2+.02,0,2.33),(.05,1.30,.30),'dark',.005); decal(m,'elev',(w/2+.0465,0,2.33),(0,1,0),(0,0,1),.52,.27,'lit')
    m.box((w/2+.045,.72,1.05),(.030,.13,.30),'alu',.005); [m.cyl((w/2+.060,.72,1.09-.07*k),(w/2+.066,.72,1.09-.07*k),.018,'lensw',14) for k in(0,1)]; m.box((w/2+.35,0,.002),(.60,1.2,.004),'chk',.001); return m
def edgeb():
    """under the platform edge: steel post, bracket and pipes, 2.5 m; y 0 is the edge, the platform lies towards -y"""
    m=MB(); ibeam(m,(-1.0,-.55,-1.36),(-1.0,-.55,-.22),.15,.15,.010,'brn',up=(0,1,0)); ibeam(m,(-1.0,-1.1,-.30),(-1.0,-.04,-.30),.14,.10,.009,'brn'); m.box((-1.0,-.55,-1.35),(.26,.26,.02),'brn',.002)
    for y,z,r,k in((-.36,-.52,.045,'galv'),(-.36,-.64,.028,'cable'),(-.36,-.72,.028,'cable'),(-.36,-.80,.034,'galv')): m.cyl((-1.25,y,z),(1.25,y,z),r,k,12); m.box((-1.0,y-.05,z-r-.012),(.05,.20,.014),'galv',.001)
    return m
# ---------- Shimbashi: hall of tubes over tracks 1 to 6, measured on the photographs ----------
def recol(m,a,b):
    """the same part in another paint"""
    m.mats=[b if q==a else q for q in m.mats]; return m
HG,HB=7.05,5.75                                           # underside of the main girders over the floor, foot of the brackets
def colS(k=None,ks=None):
    """round column of the hall, 680 mm, with four sloping brackets; its foot boxed in, bands in the colours of the lines"""
    m=MB(); r=.34; m.cyl((0,0,0),(0,0,HG-.02),r,'crm',40); m.lathe((0,0,0),(0,0,1),[(r+.10,0),(r+.10,.05),(r+.02,.07)],'crm',32)
    for z in(HB-.45,HG-.10): m.lathe((0,0,z),(0,0,1),[(r,0),(r+.055,.006),(r+.055,.034),(r,.040)],'crm',36)
    m.box((0,0,HG+.0),(1.02,1.02,.036),'crm',.004)
    for a in range(4):
        c,s_=[(1,0),(0,1),(-1,0),(0,-1)][a]; A=(c*r*.9,s_*r*.9,HB); B=(c*2.35,s_*2.35,HG-.12); ibeam(m,A,B,.22,.16,.012,'crm') ; w=.5
        m.prism([(r*.95,HB-.42),(r+.42,HB+.10),(r+.42,HB+.26),(r*.95,HB+.10)],'xz',-.007,.007,'crm') if a%2==0 and c>0 else m.prism([(-r*.95,HB-.42),(-r-.42,HB+.10),(-r-.42,HB+.26),(-r*.95,HB+.10)],'xz',-.007,.007,'crm') if a%2==0 else m.prism([(s_*r*.95,HB-.42),(s_*(r+.42),HB+.10),(s_*(r+.42),HB+.26),(s_*r*.95,HB+.10)],'yz',-.007,.007,'crm')
        for u in(2.05,2.35,2.65):
            for e in(-.075,.075): bolt(m,(c*(u-.1)-s_*e,s_*(u-.1)+c*e,HG-.19-.0*u),(0,0,-1),.012,'crm',False)
    m.cyl((r+.05,.12,.0),(r+.05,.12,HG-.3),.038,'crm',12); m.cyl((-r-.03,-.14,2.6),(-r-.03,-.14,HG-.3),.022,'galv',8)
    if k:
        w=.52; m.box((0,0,1.32),(2*w,2*w,2.54),'pw',.012); m.box((0,0,2.615),(2*w+.03,2*w+.03,.05),'lgrey',.008); m.box((0,0,.06),(2*w+.012,2*w+.012,.12),'dgrey',.004)
        for u,n,q in(((0,-1,0),(-1,0,0),k),((0,1,0),(1,0,0),k),((-1,0,0),(0,1,0),ks),((1,0,0),(0,-1,0),ks)): m.part(); decal(m,q,V(n)*(w+.0012)+V((0,0,1.33)),u,(0,0,1),1.012,2.50)
    return m
def trm():
    """one field of the space frame, 3.083 by 3 m, 1.9 m deep: lower grid, upper grid half a field aside, four slanting tubes, balls where they meet"""
    m=MB(); a,b,h=18.5/6,3.,1.9; n=8
    m.cyl((-a/2,-b/2,0),(a/2,-b/2,0),.051,'whp',n); m.cyl((-a/2,-b/2,0),(-a/2,b/2,0),.051,'whp',n); m.cyl((0,0,h),(a,0,h),.051,'whp',n); m.cyl((0,0,h),(0,b,h),.051,'whp',n)
    for x in(-1,1):
        for y in(-1,1): m.cyl((x*a/2,y*b/2,0),(0,0,h),.038,'whp',n)
    for c in((-a/2,-b/2,0),(0,0,h)): m.lathe((c[0],c[1],c[2]-.10),(0,0,1),[(0,0),(.06,.018),(.095,.06),(.10,.10),(.095,.14),(.06,.182),(0,.20)],'whp',12)
    return m
def trk():
    """rack over the edge of the platform in the hall: two rails, wires, a row of light bars under it, 3.08 m; rods go up to the tubes"""
    m=MB(); L=18.5/6; [m.box((0,e*.17,.05),(L,.040,.085),'galv',.003) for e in(1,-1)]; [m.box((-L/2+.2+i*.44,0,.02),(.034,.34,.018),'galv',.001) for i in range(7)]
    for y,r in((-.12,.020),(-.075,.015),(-.03,.024),(.02,.016),(.07,.021),(.12,.014)): m.tube([(-L/2+L*i/6,y+.004*math.sin(i*2.1+y*60),.03+r) for i in range(7)],r,'cable',6)
    m.box((-.12,.02,-.10),(1.30,.070,.055),'white',.008); m.prism([(-.020,-.130),(.060,-.130),(.050,-.150),(-.010,-.150)],'yz',-.75,.51,'glow'); [m.box((x,.02,-.125),(.022,.084,.050),'white',.005) for x in(-.76,.52)]; [m.box((x,.02,-.045),(.03,.03,.09),'galv',.001) for x in(-.5,.26)]
    for x in(-1.2,): [m.cyl((x,e*.215,.0),(x,e*.215,3.78),.0085,'galv',6) for e in(1,-1)]; m.box((x,0,-.004),(.041,.50,.030),'galv',.002)
    return m
def itvS(a,b):
    """four screens for the crew under a white hood, on a post from the roof"""
    m=MB(); w=1.96; m.cyl((0,0,.30),(0,0,4.66),.070,'whp',16); m.box((0,0,.40),(1.30,.34,.06),'whp',.008); m.box((0,0,.30),(w+.06,.56,.05),'whp',.010); [m.prism([(-.28,.28),(.28,.28),(.20,-.20),(-.02,-.20)],'yz',e*(w/2+.012)-.012,e*(w/2+.012)+.012,'whp') for e in(1,-1)]
    m.prism([(-.26,.27),(.18,.27),(.12,-.19),(-.06,-.19)],'yz',-w/2,w/2,'dgrey')
    for i in range(4):
        x=-.725+i*.483; u=V((-1,0,0)); v=V((0,.06,.46)).normalized(); decal(m,'cam%d'%((a+i)%6),(x,.153,.03),u,v,.44,.417,'lit')
    [m.tube([(e*.5,0,.42),(e*.75,.0,2.2)],.006,'galv',6) for e in(1,-1)]; return m
def dia(): m=MB(); m.box((0,0,.60),(.03,.03,1.2),'galv',.003); m.push(Matrix.Rotation(0,4,'Z')) if 0 else None; m.prism([(0,-.29),(.29,0),(0,.29),(-.29,0)],'xz',-.008,.008,'yel'); m.f([(0,.0088,-.29),(-.29,.0088,0),(0,.0088,.29),(.29,.0088,0)][::-1],'dec:dia',[(.5,0),(0,.5),(.5,1),(1,.5)][::-1]) if 0 else None; [decal(m,'dia',(0,e*.0090,0),(-e,0,0),(0,0,1),.40,.40) for e in(1,-1)]; return m
def bdw(a,b):
    """long departure board of the Tokaido line; a on the +x face"""
    m=MB(); w,h=2.52,.756; m.box((0,0,0),(.20,w+.05,h+.05),'dark',.008)
    for n,e in((a,1),(b,-1)): decal(m,n,(e*.1012,0,0),(0,e,0),(0,0,1),w,h,'lit'); m.box((e*.105,0,h/2+.012),(.022,w+.04,.018),'dark',.002)
    return m
def exs(k,a,b):
    """row of lit boards over the stairs, small ones beside it for the way straight on"""
    m=eb(k,5.00,.36)
    for y,n1,n2 in((2.5+.62,b+'R',b+'L'),(-2.5-.62,b+'L',b+'R')): m.box((0,y,.0),(.14,1.10,.40),'dark',.008); [decal(m,n,(e*.0712,y,0),(0,e,0),(0,0,1),1.05,.358,'lit') for n,e in((n1,1),(n2,-1))]
    return m
def clockS():
    """green lit clock between the boards"""
    m=MB(); m.box((0,0,0),(.13,.74,.74),'dgrey',.014); h,k=14+31/60,31
    for e in(1,-1):
        decal(m,'clockg',(e*.0662,0,0),(0,e,0),(0,0,1),.70,.70,'lit')
        for a,l,w in((h/12*2*math.pi,.165,.026),(k/60*2*math.pi,.250,.016)): d=V((0,e*math.sin(a),math.cos(a))); s=V((0,d.z,-d.y)); c=V((e*.0690,0,0)); m.part(); q=[c-d*.04-s*w/2,c+d*l-s*w*.35,c+d*l+s*w*.35,c-d*.04+s*w/2]; m.out(q,'pw',(0,0,0))
    return m
def ynS(y=.100): m=MB(); m.box((0,-y,1.72),(.155,.010,.93),'pw',.001); decal(m,'ynS',(0,-y-.0056,1.72),(1,0,0),(0,0,1),.145,.918); return m
def hutS():
    """room of steel panels on the platform with an air conditioner"""
    m=MB(); w,d,h=3.4,1.9,2.55; m.box((0,0,h/2),(w,d,h),'pan',.010); m.box((0,0,h+.03),(w+.12,d+.12,.06),'lgrey',.008); m.box((0,0,.05),(w+.01,d+.01,.10),'dgrey',.003)
    for e in(1,-1):
        for i in range(1,4): m.box((-w/2+w*i/4,e*(d/2+.0004),h/2),(.006,.002,h-.02),'seam',0)
        m.box((.42,e*(d/2+.012),1.02),(.80,.024,2.00),'lgrey',.004); m.cyl((.72,e*(d/2+.024),1.0),(.72,e*(d/2+.075),1.0),.018,'sus',10); m.box((-.85,e*(d/2+.004),1.55),(.90,.010,.80),'pw',.002); decal(m,'map' if e>0 else 'time',(-.85,e*(d/2+.0102),1.55),(-e,0,0),(0,0,1),.80 if e>0 else .50,.565 if e>0 else .70)
    m.box((-.9,.2,h+.36),(.82,.34,.58),'pan',.012); m.lathe((-.98,.372,h+.36),(0,1,0),[(.23,0),(.23,.012),(.20,.014),(.05,.020),(0,.020)],'dgrey',24); return m
CL=[2.90,3.14,3.86,2.18,1.545]                            # casings between the doors of an E235 train
PARTS=dict(tie=tie,rub=rub,rails=rails,weldp=weldp,joint=joint,coil=coil,bond=bond,trough=trough,cabinet=cabinet,stake=stake,kL=lambda:post('L'),cat=cat,feeder=feeder)
for i in range(10): PARTS['k%d'%i]=(lambda i=i:post(str(i)))
TRACK=set(PARTS)
for i,l in enumerate(CL): PARTS['pc%d'%i]=(lambda l=l:casing(l)); PARTS['ps%d'%i]=(lambda l=l:casing(l,'pds'))
PARTS.update(leaf=leaf,leafR=lambda:leaf(-1),pe=endpost,pes=lambda:endpost('pds'),colA=colA,ladder=ladder,boxes=boxes,lamp=lamp,speaker=speaker,camera=camera,clock=clock,lcab=lcab,emgA=emgA,yst=yst,edgeb=edgeb,
 vend0=lambda:vend(0),vend1=lambda:vend(1),bins=bins,bench=bench,ad0=lambda:panel('ps0','ps2'),ad1=lambda:panel('ps1','ps4'),ad2=lambda:panel('ps3','ps5'),info=info,ext=ext,aed=aed,fence=fence,monitor=monitor,stair=lambda:stair(0),stairE=lambda:stair(1),lift=lift,exT=lambda:exitboard('exT',4.05,.430),exY1=lambda:eb('exY1',5.40,.502),exY2=lambda:eb('exY2',3.10,.605),tw12=lambda:tw('tw12a','tw12b'),tw34=lambda:tw('tw34a','tw34b'),ynm=ynm,ynr=lambda:ynm(.098),emgR=lambda:emgA(.100),lbar=lbar,colN=colN,colR=colR,pst=pst,trs=trs,gpl=gpl,ltray=ltray,duc=duc,elv=lambda:exitboard('elev',.80,.415),
 nT56=lambda:nameboard('nmT6','nmT5'),nT34=lambda:nameboard('nmT4','nmT3'),nY34=lambda:nameboard('nmY4','nmY3',False),nY12=lambda:nameboard('nmY2','nmY1',False),pil4=lambda:pillar('plT4'),pil5=lambda:pillar('plT5'))
for k,a,b in(('Y1','L','R'),('Y2','R','L'),('Y3','L','R'),('Y4','R','L')): PARTS['bd'+k]=(lambda k=k,a=a,b=b:bd2('bd'+k+a,'bd'+k+b)); PARTS['lb'+k]=(lambda k=k,a=a,b=b:lb('lb'+k+a,'lb'+k+b))
for k in('T3','T4','T5','T6'): PARTS['bd'+k]=(lambda k=k:bdboard('bd'+k)); PARTS['hd'+k]=(lambda k=k:hdboard('hd'+k))
for k,a,b in(('S3','R','L'),('S4','L','R'),('S5','R','L'),('S6','L','R')): PARTS['bd'+k]=(lambda k=k,a=a,b=b:bd2('bd'+k+a,'bd'+k+b)); PARTS['lb'+k]=(lambda k=k,a=a,b=b:lb('lb'+k+a,'lb'+k+b))
for k,a,b in(('S1','R','L'),('S2','L','R')): PARTS['bd'+k]=(lambda k=k,a=a,b=b:bdw('bd'+k+a,'bd'+k+b))
PARTS.update(colS=lambda:colS('wrS','wrSs'),colO=lambda:colS('wrO','wrOs'),trm=trm,trk=trk,itvS=lambda:itvS(0,2),dia=dia,exS1=lambda:exs('exS1','','exS3'),exS2=lambda:exs('exS2','','exS4'),clockS=clockS,ynS=ynS,hutS=hutS,colRC=lambda:recol(recol(recol(colR(),'steer','crm'),'orng','crm'),'pvc','crm'),pstC=lambda:recol(pst(),'steer','crm'),trsC=lambda:recol(trs(),'steer','crm'),gplC=lambda:recol(gpl(),'steer','crm'),
 nS34=lambda:nameboard('nmS3','nmS4',False),nS56=lambda:nameboard('nmS5','nmS6',False),nS12=lambda:nameboard('nmS1','nmS2',False),twS34=lambda:tw('twS34b','twS34a'),twS56=lambda:tw('twS56b','twS56a'))
del PARTS['rails']
if __name__=='__main__':
    n=0
    for k in sys.argv[1:] or PARTS: q=PARTS[k](); t=sum(len(f)-2 for f in q.F); n+=t; print(k,t,end='  ')
    print('\nall',n)
