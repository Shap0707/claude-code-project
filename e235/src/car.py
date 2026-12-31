"""E235-0 car bodies, doors, interior, cab front. Metres; X forward, Z up, rail head z=0."""
from lib import *
FLOOR=1.13; ZC=3.31; HW=1.475; XE=9.75; X0=9.785; XM=9.42   # floor, cantrail, half width, body end, cab face, mask joint
R=.16
def prof(z):
    if z<1.95: t=min(1,(1.95-z)/.97); return HW-.072*t**1.55
    return HW-.012*max(0,(z-2.7)/.46)**2
prof10=lambda z: prof(z)
def bez(p0,p1,p2,p3,n): 
    r=[]
    for i in range(n+1): t=i/n;a=1-t; r.append(tuple(a**3*p0[k]+3*a*a*t*p1[k]+3*a*t*t*p2[k]+t**3*p3[k] for k in(0,1)))
    return r
def roofline(old=False,ribs=True):
    """half roof curve from cantrail to centre line [(y,z)]"""
    zc=3.27 if old else ZC; y0=prof(zc); H=3.62; Rr=7.0; ye=1.10
    top=lambda y: H-y*y/(2*Rr)
    c=bez((y0,zc),(y0-(.004 if old else .022),zc+(.145 if not old else .24)),(ye+(.21 if not old else .26),top(ye)-(.036 if not old else .055)),(ye,top(ye)),10)
    if ribs:
        p=.072; k=12
        for i in range(k,0,-1):
            y=i*p-.036
            for dy,h in((.0315,0),(.0245,.013),(-.0245,.013),(-.0315,0)): c.append((y+dy,top(y+dy)+h))
    else: c+=[(ye*(1-i/6),top(ye*(1-i/6))) for i in range(1,6)]
    c.append((0,top(0))); return c
ZS=[.985,1.0,1.10,1.22,1.34,1.46,1.58,1.70,1.82,1.94,2.7,2.86,2.98,3.08,3.20]
DZ0,DZ1,DW=FLOOR+.005,2.985,1.30

def rect2(q,zs):
    """rectangle with extra points up both sides so rims follow the tumblehome"""
    (a0,b0),(a1,_),(_,b1),_=q; z=[v for v in zs if b0+1e-4<v<b1-1e-4]
    return [(a0,b0),(a1,b0)]+[(a1,v) for v in z]+[(a1,b1),(a0,b1)]+[(a0,v) for v in z[::-1]]

class Spec:
    def __init__(s,kind,old=False):
        s.kind=kind; s.old=old; s.cab=kind=='Tc'
        s.doors=[-7.41,-2.47,2.47,6.055 if s.cab else 7.41]   # lead car: short bay behind the cab, from photo resection
        if old: s.doors[0]=-6.686
        s.x0=-XE; s.x1=XM if s.cab else XE
        d=s.doors; s.wins=[]                       # (centre,width,split)
        for a,b in zip(d,d[1:]): s.wins.append(((a+b)/2,2.02,True) if b-a>4 else ((a+b)/2+.02,.71,False))
        s.wins.insert(0,(-9.19,.70,False) if not old else (-8.47,.71,False))
        if old: s.wins[1]=(-4.56,1.35,False); s.wins.insert(0,(-9.28,.48,False))       # two small windows, narrow first bay
        if not s.cab: s.wins.append((9.19,.70,False))
        s.zc=3.27 if old else ZC
        s.crew=8.071; s.cw=.64; s.cabw=(8.965,.79,2.387,3.004); s.zp=3.045     # crew door, cab side window, lower edge of the over-door panel
WZ0,WZ1=1.917,2.882
def rr2(q,r,zs,n=4):
    """rounded rectangle with extra points up both sides"""
    (a0,b0),(a1,_),(_,b1),_=q; z=[v for v in zs if b0+r+.01<v<b1-r-.01]; A=lambda cx,cz,t:[(cx+r*math.cos(math.radians(t+90*i/n)),cz+r*math.sin(math.radians(t+90*i/n))) for i in range(n+1)]
    return A(a0+r,b0+r,180)+A(a1-r,b0+r,270)+[(a1,v) for v in z]+A(a1-r,b1-r,0)+A(a0+r,b1-r,90)+[(a0,v) for v in z[::-1]]

def shell(sp):
    m=MB(); zc=sp.zc; zs=[z for z in ZS if z<zc-.02]
    for sd in(1,-1):
        S=Side(prof,sd); lt=sd>0      # lt: +x is on the viewer's left
        holes=[rrect(x-w/2,x+w/2,WZ0,WZ1,.165) for x,w,_ in sp.wins]+[rr2(rect(x-DW/2,x+DW/2,DZ0,DZ1),.10,ZS) for x in sp.doors]
        cx=sp.crew; cw=sp.cw/2
        if sp.cab: wx,ww,w0,w1=sp.cabw; cwh=rrect(wx-ww/2,wx+ww/2,w0,w1,.085); holes+=[rrect(cx-cw,cx+cw,DZ0-.005,3.004,.012),cwh]
        xs=[]
        for x in sp.doors: xs+=[(x-.70,DZ1-.02,zc),(x+.70,DZ1-.02,zc)]
        def mat(x,z):
            if z>DZ1+.012:
                for d in sp.doors:
                    if abs(x-d)<.70: return 'door'
            return 'steel'
        def uv(x,z):
            if z>DZ1+.012:
                for d in sp.doors:
                    if abs(x-d)<.70: return ((x-d)/1.44+.5,(z-1.10)/2.16)
            return (x,z)
        def uvm(x,z): return (x,z)
        # uv must follow the face, so split: steel sheet then header sheets
        zp=sp.zp; hd=[rect(x-.70,x+.70,zp,zc) for x in sp.doors]
        def fin(x,z):
            if z<1.815 or z>3.03 or any(abs(x-d)<.708 for d in sp.doors): return 'steel'
            return 'steelm'
        sheet(m,S,rect(sp.x0,sp.x1,.985,zc),holes+hd,0,fin,zs+[1.815,3.03],xs=[(x+e*.708,1.815,3.03) for x in sp.doors for e in(-1,1)])
        for x in sp.doors:
            sheet(m,S,rect(x-.70,x+.70,zp,zc),off=-.0008,mat='door',zs=zs,uv=lambda a,z,x=x:((a-x)/1.44+.5,min(.998,(z-1.10)/2.22)))
            o=rr2(rect(x-DW/2,x+DW/2,DZ0,DZ1),.10,ZS); rim(m,S,o,0,.10,'galv')
            # drip rail, sill plate, side pillars' seams, pinch strip
            m.box((x,sd*(prof(1.07)+.002),1.068),(1.40,.012,.115),'steel',.004)
            m.box((x,sd*(prof(DZ0)-.030),DZ0-.012),(1.30,.10,.022),'steeld',.004)
            m.box((x,sd*(prof(DZ0)+.006),DZ0-.012),(1.30,.012,.020),'yellow',.002)
            for e in(-1,1):
                a=x+e*(DW/2-.004); q=rect(a-.004,a+.004,DZ0,DZ1); sheet(m,S,q,off=.032,mat='galv',zs=ZS); rim(m,S,rect2(q,ZS),.032,.10,'steeld',outw=True)
            for e in(-1,1): seam(m,S,x+e*.708,1.0,3.02)
        for i,(x,w,split) in enumerate(sp.wins):
            A=rrect(x-w/2,x+w/2,WZ0,WZ1,.165); B=rrect(x-w/2+.022,x+w/2-.022,WZ0+.022,WZ1-.022,.143)
            fr=rrect(x-w/2-.034,x+w/2+.034,WZ0-.034,WZ1+.034,.199); ring(m,S,fr,A,-.0035,-.0035,'steel'); rim(m,S,fr,-.0035,.001,'steel',outw=True)          # polished window surround
            rim(m,S,A,-.0035,.012,'black'); ring(m,S,A,B,.012,.016,'black'); rim(m,S,B,.016,.10,'black')
            sheet(m,S,B,off=.020,mat='glass',zs=(2.7,)); 
            if split:
                q=x+sd*.26; sheet(m,S,rect(q-.032,q+.032,WZ0+.02,WZ1-.02),off=.010,mat='black',zs=(2.7,)); a,b=(q-sd*.05,x-sd*(w/2-.09)); sheet(m,S,rect(min(a,b),max(a,b),WZ1-.066,WZ1-.040),off=.014,mat='steeld')
        # belt seams
        seam(m,S,None,0,0,zh=1.815,x0=sp.x0,x1=sp.x1,skip=[(d-.75,d+.75) for d in sp.doors]+([(cx-cw-.04,cx+cw+.04)] if sp.cab else []))
        m.box(((sp.x0+sp.x1)/2,sd*(prof(3.03)+.004),3.030),(sp.x1-sp.x0-.01,.012,.010),'steel',.003)     # drip rail
        for x in((sp.doors[0]+sp.doors[1])/2+1.62,(sp.doors[2]+sp.doors[3])/2-1.48): pass
        # door-side lamps and cocks
        zb=3.145
        for x in((sp.doors[0]+sp.doors[1])/2,(sp.doors[2]+sp.doors[3])/2):        # lamp housings over the outer bays
            m.box((x,sd*(prof(zb)+.010),zb),(.235,.034,.180),'steel',.014); m.box((x,sd*(prof(zb)+.018),zb),(.185,.022,.130),'galv',.010)
        m.lathe((-.70,sd*(prof(3.09)-.002),3.09),(0,sd,0),[(0,.020),(.026,.018),(.036,.008),(.040,0)],'steeld',14); m.box((.70,sd*(prof(3.12)+.008),3.12),(.065,.026,.115),'steel',.012)
        if sp.cab:                      # fixed cab side window
            B=rrect(wx-ww/2+.022,wx+ww/2-.022,w0+.022,w1-.022,.066); rim(m,S,cwh,0,.012,'black'); ring(m,S,cwh,B,.012,.016,'black'); rim(m,S,B,.016,.08,'black'); sheet(m,S,B,off=.020,mat='glass',zs=(2.7,2.86)); sheet(m,S,rect(wx-.013,wx+.013,w0+.02,w1-.02),off=.013,mat='black',zs=(2.7,2.86)); [sheet(m,S,rect(wx+(.013 if k else -ww/2+.022),wx+(ww/2-.022 if k else -.013),z-.008,z+.008),off=.016,mat='black') for k in(0,1) for z in(w0+.030,w1-.030)]
        for x in((sp.doors[0]+sp.doors[1])/2-.88,)+(() if sp.cab else((sp.doors[2]+sp.doors[3])/2-.90,)):        # door cock covers
            m.box((x,sd*(prof(1.30)-.001),1.30),(.21,.008,.25),'steel',.003); m.cyl((x,sd*(prof(1.24)+.001),1.235),(x,sd*(prof(1.24)+.006),1.235),.013,'black',10); m.box((x,sd*(prof(1.2)+.003),1.20),(.06,.004,.016),'black',.001); m.cyl((x-.02,sd*(prof(2.96)-.002),2.955),(x-.02,sd*(prof(2.96)+.004),2.955),.011,'black',8)
        # side LED sign
        xl=sp.doors[1]+2.47; zl=3.025 if not sp.old else 2.985
        zl=min(zl,zc-.07)
        A=rrect(xl-.52,xl+.52,zl-.098,zl+.098,.02); 
        # decals
        return_=None
        if sp.old:                      # exposed gutter of the ex-E231 trailer
            m.box(((sp.x0+sp.x1)/2,sd*(prof(zc)+.012),zc+.018),(sp.x1-sp.x0,.040,.045),'steel',.008)
            m.box(((sp.x0+sp.x1)/2,sd*(prof(zc)+.024),zc+.043),(sp.x1-sp.x0,.012,.012),'steel',.003)
        if sp.cab: crewdoor(m,S,sp)
        # side sill
        m.box(((sp.x0+sp.x1)/2,sd*(prof(.99)-.04),.968),(sp.x1-sp.x0-.02,.085,.040),'steeld',.005)
        for k in range(-9,10): m.box((k*.98,sd*(prof(.99)-.03),.945),(.10,.05,.014),'steeld',.002)
        # destination sign above the first window bay
        xl=0.; zl=3.138; hh=.062
        A=rrect(xl-.285,xl+.285,zl-hh-.011,zl+hh+.011,.020)
        sheet(m,S,A,off=-.004,mat='black'); rim(m,S,A,-.004,0,'black',outw=True)
        picture(m,S,xl-.27,xl+.27,zl-hh+.008,zl+hh-.008,'led_side',-.0055,mir=lt)
    # ---- roof ----
    c=roofline(sp.old); full=[(y,z) for y,z in c]+[(-y,z) for y,z in c[-2::-1]]; ns=[]
    for i,(y,z) in enumerate(full):
        a=full[max(0,i-1)];b=full[min(len(full)-1,i+1)]; d=V((0,b[0]-a[0],b[1]-a[1])).normalized(); ns.append(V((0,d.z,-d.y)))
    st=[(sp.x0,0),(sp.x0+.16,0),(sp.x0+.19,1)]                    # (x, groove height factor)
    for b0,b1 in((-6.42,-6.12),(-3.30,-2.70),(1.10,1.70),(4.35,4.60)): st+=[(b0,1),(b0+.03,0),(b1-.03,0),(b1,1)]
    st+=[(sp.x1-(.55 if sp.cab else .19),1),(sp.x1-(.52 if sp.cab else .16),0),(sp.x1,0)]; topz=lambda y:3.62-y*y/14
    for (x0,f0),(x1,f1) in zip(st,st[1:]):
        m.part()
        for i in range(len(full)-1):
            (ya,za),(yb,zb)=full[i],full[i+1]; mt='roof' if min(abs(ya),abs(yb))<1.12 else 'steel'; g=lambda y,z,f:z if abs(y)>.90 else topz(y)+(z-topz(y))*f
            q=[(x0,ya,g(ya,za,f0)),(x1,ya,g(ya,za,f1)),(x1,yb,g(yb,zb,f1)),(x0,yb,g(yb,zb,f0))]
            n=(V(q[1])-V(q[0])).cross(V(q[2])-V(q[0]))
            if n.z<0: q.reverse()
            nn=None
            if abs(ya)>=1.095 or abs(yb)>=1.095:
                NA,NB=[v if v.z>0 or abs(v.z)<1e-3 else -v for v in(ns[i],ns[i+1])]
                NA=V((0,math.copysign(abs(NA.y),ya),abs(NA.z)));NB=V((0,math.copysign(abs(NB.y),yb),abs(NB.z)))
                nn=[NA if abs(p[1]-ya)<1e-9 else NB for p in q]
            m.f(q,mt,[(p[0],p[1]) for p in q],nn)
    for sd in(1,-1):
        top=lambda y:3.62-y*y/14; m.part(); q=[V((sp.x0+.15,sd*.945,top(.945)+.0025)),V((sp.x1-(.6 if sp.cab else .10),sd*.945,top(.945)+.0025)),V((sp.x1-(.6 if sp.cab else .10),sd*1.045,top(1.045)+.0025)),V((sp.x0+.15,sd*1.045,top(1.045)+.0025))]; m.f(q if sd>0 else q[::-1],'grip')
        m.prism([(sd*1.06,3.52),(sd*1.06,3.572),(sd*1.285,3.566),(sd*1.30,3.545),(sd*1.24,3.49)],'yz',-3.61,1.74,'grip',.004)            # step beside the cooler
    # ---- ends ----
    for sg in((-1,) if sp.cab else(-1,1)): endwall(m,sp,sg)
    # underframe / floor pan
    m.box(((sp.x0+sp.x1)/2,0,1.02),(sp.x1-sp.x0-.03,2.70,.07),'under',.01)
    for k in range(-11,12): m.box((k*.82,0,.965),(.07,2.56,.06),'under',.004)
    for y in(-.62,.62): m.box(((sp.x0+sp.x1)/2,y,.955),(sp.x1-sp.x0-.6,.10,.09),'under',.006)
    return m

def seam(m,S,x,z0,z1,zh=None,x0=0,x1=0,skip=()):
    if zh is None:
        zz=[z0]+[z for z in ZS if z0+.01<z<z1-.01]+[z1]
        for a,b in zip(zz,zz[1:]): sheet(m,S,rect(x-.0014,x+.0014,a,b),off=-.0006,mat='seam')
        return
    cur=x0+.01; sk=sorted(skip)+[(x1-.01,x1)]
    for a,b in sk:
        if a>cur: sheet(m,S,rect(cur,a,zh-.0014,zh+.0014),off=-.0006,mat='seam')
        cur=max(cur,b)

def crewdoor(m,S,sp):
    """recessed service door between two grab-rail slots, on a raised frame plate with a step (true side view of car 11)"""
    cx,cw=sp.crew,sp.cw/2; s=S.s; T=3.004; lw=.262; o=rrect(cx-cw,cx+cw,DZ0-.005,T,.012); fr=rect(cx-.367,cx+.367,1.012,3.056)
    sheet(m,S,fr,[rect(cx-cw,cx+cw,DZ0-.005,T)],-.004,'steelm',ZS); rim(m,S,rect2(fr,ZS),-.004,.001,'steel',outw=True)
    rim(m,S,o,-.004,.090,'steeld'); m.box((cx,s*(prof(3.056)+.012),3.058),(.752,.026,.012),'steel',.003); m.box((cx,s*(prof(1.07)+.012),1.066),(.736,.030,.112),'steel',.005); m.box((cx,s*(prof(1.13)-.03),1.126),(.64,.10,.016),'steeld',.003)
    for e in(-1,1):
        a,b=sorted((cx+e*lw,cx+e*(cw+.001))); sheet(m,S,rect(a,b,DZ0,T),off=.075,mat='steeld',zs=ZS); sheet(m,S,rect(cx+e*lw-.004,cx+e*lw+.004,DZ0,T),off=.050,mat='black',zs=ZS)
        x=cx+e*.289; y=lambda z:s*(prof(z)-.016); m.tube([(x,y(1.31)-s*.055,1.312),(x,y(1.31)-s*.010,1.318),(x,y(1.33),1.340),(x,y(1.6),1.60),(x,y(1.94),1.94),(x,y(2.52),2.515),(x,y(2.54)-s*.010,2.535),(x,y(2.54)-s*.055,2.540)],.0115,'chrome',10)
        for z in(1.32,2.53): m.box((x,s*(prof(z)-.070),z),(.045,.012,.05),'steeld',.003)
    w=rrect(cx-.187,cx+.187,2.081,2.903,.045); A=rect(cx-lw,cx+lw,DZ0+.006,T-.008); sheet(m,S,A,[w],.045,'steelm',ZS); rim(m,S,rect2(A,ZS),.045,.092,'steeld',outw=True)
    B=rrect(cx-.172,cx+.172,2.096,2.888,.036); ring(m,S,w,B,.042,.042,'white'); rim(m,S,w,.042,.045,'white',outw=True); rim(m,S,B,.042,.052,'black'); sheet(m,S,B,off=.052,mat='glass',zs=(2.7,)); rim(m,S,B,.052,.09,'black'); sheet(m,S,A,[w],.092,'cabg',ZS,inv=True)
    sheet(m,S,rect(cx-.165,cx+.165,2.768,2.868),off=.0505,mat='black',zs=(2.8,2.84)); decal(m,S,'set',cx,2.815,.050,off=.0490,mir=s>0)
    h=-1; hx=cx+h*.212; m.box((hx,s*(prof(1.87)-.040),1.875),(.042,.014,.135),'white',.005); m.cyl((hx,s*(prof(1.89)-.036),1.892),(hx,s*(prof(1.89)-.004),1.892),.012,'white',10); m.tube([(hx,s*(prof(1.89)-.006),1.892),(hx-h*.10,s*(prof(1.89)-.004),1.890)],.0095,'white',8); m.cyl((hx,s*(prof(1.84)-.033),1.835),(hx,s*(prof(1.84)-.030),1.835),.008,'black',8)
    m.box((hx,s*(prof(1.39)-.041),1.395),(.026,.010,.045),'white',.004); m.cyl((hx,s*(prof(1.39)-.036),1.395),(hx,s*(prof(1.39)-.034),1.395),.006,'black',8)
    m.box((cx,s*(prof(2.03)-.0445),2.030),(.022,.002,.040),'white',0); m.box((cx,s*(prof(1.90)-.0445),1.905),(.014,.002,.032),'green',0)
    sheet(m,S,rect(cx-.135,cx+.135,1.152,1.276),off=.0425,mat='galv'); sheet(m,S,rect(cx-.120,cx+.120,1.166,1.262),off=.0418,mat='black')
    for i in range(3): m.box((cx,s*(prof(1.21)-.036),1.184+i*.030),(.236,.016,.012),'galv',.002)
    for e in(-1,1):                    # hanging ladder below the door
        x=cx+e*.158; m.tube([(x,s*1.36,.96),(x,s*1.36,.352),(x,s*1.30,.345)],.011,'galv',7); [m.cyl((x,s*1.335,z),(x,s*1.385,z),.012,'galv',6) for z in(.92,.85)]
    m.cyl((cx-.158,s*1.36,.733),(cx+.158,s*1.36,.733),.010,'galv',7); m.box((cx,s*1.335,.350),(.33,.075,.016),'galv',.003)
    def dot(x,z,r_=.0085):
        q=[S.pt(x+r_*math.cos(i*math.pi/3),z+r_*math.sin(i*math.pi/3),-.0048 if abs(x-cx)<.37 else -.0007) for i in range(6)]; m.part(); q=[V(p) for p in q]
        if (q[1]-q[0]).cross(q[2]-q[0]).y*s<0: q.reverse()
        m.f(q,'galv')
    for e in(-1,1):                    # spot welds down the frame and along the sill
        for i in range(31): dot(cx+e*.352,1.17+i*.0605,.006)
    for j,z in enumerate((.998,1.034,1.070)):
        for i in range(18-(j==1)): dot(sp.x1-.045-i*.052-(.026 if j==1 else 0),z)
    seam(m,S,sp.x1-.004,1.0,3.2); seam(m,S,sp.x1-.007,1.0,3.2)

def endwall(m,sp,sg):
    x=sg*XE; E=End(x,sg); c=roofline(sp.old,False); half=[(prof(z),z) for z in ZS if z<sp.zc-.01]+c
    out=half+[(-y,z) for y,z in half[::-1] if y>1e-6]
    g=rrect(-.47,.47,FLOOR,3.05,.05); sheet(m,E,out,[g],0,'steel'); rim(m,E,g,0,.12,'steeld')
    # end door with window
    d=rect(-.45,.45,FLOOR+.01,3.03); w=rrect(-.30,.30,FLOOR+.30,FLOOR+1.80,.075); sheet(m,E,d,[w],.09,'steel'); sheet(m,E,w,off=.095,mat='glass'); sheet(m,E,d,[w],.13,'pink',inv=True); rim(m,E,w,.09,.13,'black')
    # bare end pillar and the light fall-guard plate between cars
    for s in(1,-1):
        for z0,z1 in((1.02,1.95),(1.95,3.20)):
            y0,y1=s*(prof(z0)-.03),s*(prof(z1)-.03); q=[V((x,y0,z0)),V((x+sg*.055,y0,z0)),V((x+sg*.055,y1,z1)),V((x,y1,z1))]; m.part(); m.f(q,'steeld'); m.f([p-V((0,s*.02,0)) for p in q[::-1]],'steeld')
        for z0,z1 in((1.33,1.95),(1.95,2.40)):
            q=[V((x+sg*.05,s*(prof(z0)-.045),z0)),V((x+sg*.185,s*(prof(z0)-.055),z0)),V((x+sg*.185,s*(prof(z1)-.055),z1)),V((x+sg*.05,s*(prof(z1)-.045),z1))]; m.part(); m.f(q,'guard'); m.f(q[::-1],'guard'); m.f([p-V((0,s*.02,0)) for p in q],'guard'); m.f([p-V((0,s*.02,0)) for p in q[::-1]],'guard')
        for z in(1.42,1.85,2.30): m.box((x+sg*.04,s*(prof(z)-.075),z),(.08,.05,.05),'steeld',.004)
        for i in range(8): m.box((x+sg*.045,s*1.02,1.30+i*.27),(.022,.30,.022),'steel',.003); 
        for i in range(8):
            for e in(-.15,.15): m.box((x+sg*.022,s*1.02+e,1.30+i*.27),(.044,.022,.022),'steel',.003)
    for y,z in((.75,1.22),(-.75,1.22),(.62,1.16)): m.box((x+sg*.05,y,z),(.10,.16,.18),'under',.01)
    # jumper hoses: from the elbow under this car across the gap, up to the plug under the neighbour (its mirror image comes back)
    Y=-sg*1.06; X=lambda a:sg*a
    m.tube([(X(9.30),Y,.93),(X(9.30),Y,.56),(X(9.32),Y,.51),(X(9.37),Y,.50),(X(9.61),Y,.50)],.031,'hose',10); m.cyl((X(9.41),Y,.50),(X(9.47),Y,.50),.044,'hose',12); m.cyl((X(9.55),Y,.50),(X(9.62),Y,.50),.043,'hose',12); m.tube([(X(9.20),Y+sg*.03,.93),(X(9.20),Y+sg*.03,.62),(X(9.24),Y+sg*.03,.56),(X(9.52),Y+sg*.03,.445)],.016,'hose',8)
    m.hose([(X(9.60),Y,.50),(X(9.70),Y,.465),(X(9.80),Y,.335),(X(9.91),Y,.215),(X(10.04),Y,.178),(X(10.135),Y,.260),(X(10.180),Y,.430),(X(10.198),Y,.62),(X(10.215),Y,.80)],.035,'hose')
    m.hose([(X(9.50),Y+sg*.03,.450),(X(9.62),Y-sg*.02,.40),(X(9.76),Y-sg*.055,.22),(X(9.92),Y-sg*.06,.125),(X(10.06),Y-sg*.06,.125),(X(10.17),Y-sg*.06,.24),(X(10.225),Y-sg*.05,.48),(X(10.245),Y-sg*.035,.78)],.0125,'hose',0,7)
    m.cyl((X(9.985),Y-sg*.060,.121),(X(10.045),Y-sg*.060,.124),.017,'steeld',8)
    Y=-Y; m.prism([(X(9.77),.83),(X(9.83),.82),(X(9.815),.98),(X(9.755),.98)],'xz',Y-.055,Y+.055,'hose',.008); m.cyl((X(9.787),Y,.76),(X(9.80),Y,.86),.044,'hose',12); m.box((X(9.76),Y,.955),(.13,.16,.045),'hose',.006)
    m.box((X(9.30),Y,.605),(.70,.10,.095),'hose',.008); m.box((X(9.30),Y+sg*.052,.605),(.66,.006,.055),'hose',.002); [m.box((X(a),Y-sg*.02,.78),(.05,.06,.30),'under',.005) for a in(9.05,9.55)]
    m.tube([(X(8.62),Y,.93),(X(8.62),Y,.63),(X(8.60),Y,.60),(X(8.50),Y,.60),(X(8.48),Y,.63),(X(8.48),Y,.93)],.017,'hose',8); m.cyl((X(8.60),Y,.60),(X(8.50),Y,.60),.027,'hose',10); m.cyl((X(8.62),Y,.66),(X(8.62),Y,.72),.027,'hose',10); m.cyl((X(8.62),Y,.55),(X(8.62),Y,.60),.012,'hose',7)
    # end marker lamp / rain pipe
    for s in(1,-1): m.tube([(x+sg*.03,s*1.30,3.10),(x+sg*.03,s*1.31,1.05)],.02,'steel',8)

# ================= doors (two sliding groups) =================
def doors(sp):
    """four groups: rear and front leaves of the left (+y) side, then of the right side"""
    G=[]
    for sd,g in((1,-1),(1,1),(-1,-1),(-1,1)):
        m=MB()
        for sd in(sd,):
            S=Side(prof,sd)
            for x in sp.doors:
                a,b=(x-.648,x-.002) if g<0 else (x+.002,x+.648); c=(a+b)/2
                c+=g*.012; w=rrect(c-.200,c+.200,1.918,2.878,.030); o=rect(a,b,DZ0+.006,DZ1-.004)
                sheet(m,S,o,[w],.042,'door',ZS,uv=lambda p,z,x=x:((p-x)/1.44+.5,(z-1.10)/2.22))
                w1=rrect(c-.190,c+.190,1.928,2.868,.022); rim(m,S,w,.042,.047,'black'); ring(m,S,w,w1,.047,.049,'black'); wo=rrect(c-.207,c+.207,1.911,2.885,.037); ring(m,S,wo,w,.0408,.0408,'alu'); rim(m,S,wo,.0408,.042,'alu',outw=True)
                sheet(m,S,w1,off=.050,mat='glass',zs=(1.94,2.7)); rim(m,S,w1,.049,.073,'black')
                sheet(m,S,o,[w1],.074,'doorin',ZS,inv=True,uv=lambda p,z,x=x:((p-x)/1.44+.5,z/.2)); rim(m,S,rect2(o,ZS),.042,.074,'steeld',outw=True)
                e=b if g<0 else a; sg=1 if g<0 else -1       # rubber edge + finger pull
                q=rect(min(e,e-sg*.016)+.0005*sg,max(e,e-sg*.016)+.0005*sg,DZ0+.006,DZ1-.004); sheet(m,S,q,off=.0395,mat='rubber',zs=ZS); rim(m,S,rect2(q,ZS),.0395,.074,'rubber',outw=True)
                p=c-sg*.235 if False else e-sg*.085
                q=rrect(p-.013,p+.013,1.245,1.325,.012)
                if g<0: sheet(m,S,rrect(p-.021,p+.021,1.236,1.334,.020),off=.0412,mat='chrome'); sheet(m,S,q,off=.0406,mat='black')
        G.append(m)
    return G

# ================= interior =================
def ccw(P): return P if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]))>0 else P[::-1]
def rounded(c,rr):
    P=[]
    for i in range(len(c)):
        p0,p1,p2=V(c[i-1]),V(c[i]),V(c[(i+1)%len(c)]); d0,d2=p0-p1,p2-p1; r=min(rr,d0.length*.45,d2.length*.45); q0,q2=p1+d0.normalized()*r,p1+d2.normalized()*r; P+=[tuple((q0*(1-t)**2)+(p1*2*t*(1-t))+(q2*t*t)) for t in(0,.33,.67,1)]
    return P
def screen(m,x,sd,sg,solid,wall):
    """seat-end screen: faceted moulding with a frosted window (solid panel on the ex-E231 trailer)"""
    c=[(1.372,.52),(1.14,.245),(.885,.262),(.842,.42),(.958,1.03),(1.175,1.245),(1.372,1.265)]; w=[(1.275,.66),(1.12,.50),(.955,.505),(.925,.62),(1.012,.985),(1.185,1.150),(1.275,1.158)]
    P=ccw([(sd*y,FLOOR+z) for y,z in rounded(c,.055)]); Q=ccw([(sd*y,FLOOR+z) for y,z in rounded(w,.045)]); t=.026
    for k in(1,-1): sheet(m,End(x+k*t,k),P,[] if solid else [Q],0,wall)
    E=End(x,1); rim(m,E,P,-t,t,wall,outw=True)
    if not solid:
        rim(m,E,Q,-t,t,wall); sheet(m,E,Q,off=0,mat='frost'); 
    else:
        m.box((x+sg*.029,sd*1.10,FLOOR+.70),(.014,.28,.24),wall,.006)
        for i in range(6):
            for j in(0,1): m.cyl((x+sg*.034,sd*(1.0+i*.04),FLOOR+.665+j*.07),(x+sg*.0365,sd*(1.0+i*.04),FLOOR+.665+j*.07),.007,'steeld',6)
def interior(sp):
    m=MB(); xa=-XE+.12; xb=7.68 if sp.cab else XE-.12; L=xb-xa; xm=(xa+xb)/2; FT=lambda x,y:(x/1.2,.5-y/2.76)
    m.part(); q=[(xa,-1.38,FLOOR),(xb,-1.38,FLOOR),(xb,1.38,FLOOR),(xa,1.38,FLOOR)]; m.f(q,'floor',[FT(p[0],p[1]) for p in q])
    cl=[(1.375,2.96),(1.33,3.10),(1.14,3.255),(.86,3.33),(.70,3.345),(.70,3.385),(.0,3.40)]; cl+=[(-y,z) for y,z in cl[-2::-1]]; m.part()
    for (ya,za),(yb,zb) in zip(cl,cl[1:]): m.f([(xa,ya,za),(xa,yb,zb),(xb,yb,zb),(xb,ya,za)],'ceil')
    for y in(-.50,.50): m.box((xm,y,3.375),(L-.4,.20,.022),'ceil',.004); m.part(); m.f([(xa+.2,y+.075,3.362),(xb-.2,y+.075,3.362),(xb-.2,y-.075,3.362),(xa+.2,y-.075,3.362)],'lamp')
    m.box((xm,0,3.385),(L-.4,.42,.02),'steeld',.004)
    for i in range(-4,5): m.box((xm,i*.045,3.372),(L-.5,.012,.012),'black',.001)                  # line-flow diffuser
    for sd in(1,-1):                                                                               # punched return grilles
        for x in np.arange(xa+1.2,xb-1,2.47):
            for i in range(5): m.box((x,sd*(.90+i*.034),3.318-i*.011),(.74,.012,.006),'black',.001)
    SG=lambda z:1.352-(z-2.96)*.60                                                                 # slope of the signage panels
    for sd in(1,-1):
        S=Side(prof,sd); S2=Side(SG,sd); wins=[w for w in sp.wins if xa<w[0]<xb]
        hw=[rrect(x-w/2+.022,x+w/2-.022,WZ0+.022,WZ1-.022,.143) for x,w,_ in wins]; ho=[rect(x-DW/2,x+DW/2,FLOOR+.002,DZ1) for x in sp.doors]
        d=sp.doors; prz=[(xa,d[0]-DW/2)]+([(d[3]+DW/2,xb)] if not sp.cab else [])      # both car ends; the -x end has the free space on the -y side
        def wm(x,z): return 'pink' if any(p0<x<p1 for p0,p1 in prz) else 'inwall'
        sheet(m,S,rect(xa,xb,FLOOR,2.97),hw+ho,.10,wm,(1.5,1.94,2.7),xs=[d[0]-DW/2-.001]+([] if sp.cab else [d[3]+DW/2+.001]),inv=True)
        for x in d:                                         # yellow threshold + housing with twin LCD over the door
            m.part(); q=[(x-.60,sd*1.38,FLOOR+.003),(x+.60,sd*1.38,FLOOR+.003),(x+.60,sd*1.02,FLOOR+.003),(x-.60,sd*1.02,FLOOR+.003)]; m.f(q if sd<0 else q[::-1],'yellow')
            for i in range(10): m.box((x-.54+i*.12,sd*1.20,FLOOR+.005),(.08,.28,.006),'yellow',.002)
            m.prism([(sd*1.36,2.97),(sd*1.13,2.985),(sd*1.09,3.245),(sd*1.20,3.30),(sd*1.36,3.30)],'yz',x-.70,x+.70,'inwall',.012)
            S3=Side(lambda z:1.13-(z-2.985)*.154,sd)
            for k in(0,1):
                xx=x+(-.27+.54*k)*sd; u=k/3; sheet(m,S3,rect(xx-.25,xx+.25,3.0,3.24),off=.006,mat='black',inv=True); picture(m,S3,xx-.205,xx+.205,3.005,3.235,'lcd',.009,(u,.5,u+1/3,1),mir=sd<0,inv=True)
            for e in(-1,1): m.tube([(x+e*.70,sd*1.335,FLOOR+.52),(x+e*.72,sd*1.275,FLOOR+.56),(x+e*.72,sd*1.275,FLOOR+1.62),(x+e*.70,sd*1.335,FLOOR+1.66)],.014,'chrome',7)
        bays=[(a+DW/2,b-DW/2,7 if b-a>4.7 else 6 if b-a>4 else 4) for a,b in zip(d,d[1:])]; bays.insert(0,(xa,d[0]-DW/2,4 if sp.old else 3)); bays.append((d[-1]+DW/2,xb,3 if not sp.cab else 0))
        for a,b,n in bays:
            if not n: continue
            endL=a==xa; endR=b==xb; pri=endL or endR; free=endL and sd<0
            if free: continue
            pm='yellow' if pri else 'chrome'; s1,s2=('seatk','seatr') if pri else('seatg','seat'); a1=a+(.02 if endL else .16); b1=b-(.02 if endR else .16); w=(b1-a1)/n
            for i in range(n):                              # bucket seats: grey pan, green back
                x=a1+w*(i+.5); pan=[(.06,.270),(.47,.262),(.500,.290),(.492,.335),(.42,.352),(.13,.330),(.06,.345)]; bk=[(.10,.345),(.085,.42),(.070,.80),(.045,.865),(.0,.865),(.0,.33),(.09,.33)]
                m.prism([(sd*(1.35-p),FLOOR+q) for p,q in pan],'yz',x-w/2+.003,x+w/2-.003,s1,.012); m.prism([(sd*(1.35-p),FLOOR+q) for p,q in bk],'yz',x-w/2+.002,x+w/2-.002,s2,.010)
                if pri:
                    u0,v0,u1,v1,_=ATLAS['seatp']; Y=lambda z:sd*(1.35-(.0735-(z-.70)*.036)-.004); q=[(x-sd*.10,Y(.70),FLOOR+.70),(x+sd*.10,Y(.70),FLOOR+.70),(x+sd*.10,Y(.775),FLOOR+.775),(x-sd*.10,Y(.775),FLOOR+.775)]; m.part(); m.f(q,'decal',[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
            m.box(((a1+b1)/2,sd*1.14,FLOOR+.245),(b1-a1,.38,.035),'steeld',.006); m.prism([(sd*1.36,FLOOR+.03),(sd*1.24,FLOOR+.03),(sd*1.08,FLOOR+.235),(sd*1.36,FLOOR+.235)],'yz',a1,b1,'inwall',.006)
            for e,x in((endL,a1-.045),(endR,b1+.045)):       # big sculpted seat-end screen
                if e: continue
                sg=1 if x>(a1+b1)/2 else -1; screen(m,x,sd,sg,sp.old,'pink' if pri else 'inwall')
                pole(m,x+(-sg)*.10,sd,pm)
            for k in((1/3,2/3) if n>4 else ()): pole(m,a1+(b1-a1)*k,sd)
            rk=[(1.36,1.675),(1.02,1.690),(.955,1.735),(.965,1.750),(1.03,1.712),(1.36,1.695)]              # white shelf with upturned lip
            m.prism([(sd*y,FLOOR+z) for y,z in rk],'yz',a+.05 if not endL else a,b-.05 if not endR else b,'inwall',.003); m.tube([(a1,sd*.955,FLOOR+1.752),(b1,sd*.955,FLOOR+1.752)],.012,'chrome',6)
            for x in(a1-.02,(a1+b1)/2,b1+.02): m.prism([(sd*1.36,FLOOR+1.55),(sd*1.20,FLOOR+1.60),(sd*1.03,FLOOR+1.655),(sd*.93,FLOOR+1.715)]+([(sd*.862,FLOOR+1.865),(sd*.900,FLOOR+1.875)] if x!=(a1+b1)/2 else [])+[(sd*.972,FLOOR+1.752),(sd*1.05,FLOOR+1.715),(sd*1.36,FLOOR+1.70)],'yz',x-.012,x+.012,'pink' if pri else 'inwall',.003)
            if n>4:                                         # triple digital signage
                xc=(a1+b1)/2; sheet(m,S2,rrect(xc-.80,xc+.80,2.975,3.265,.03),off=.004,mat='inwall',inv=True)
                for k in range(3): xx=xc+(k-1)*.52*sd; u=(k+(1 if sd>0 else 0))%3; sheet(m,S2,rrect(xx-.25,xx+.25,2.985,3.255,.012),off=.010,mat='black',inv=True); picture(m,S2,xx-.236,xx+.236,2.992,3.248,'lcd',.013,(u/3,.5,(u+1)/3,1),mir=sd<0,inv=True)
            sm='strapo' if pri else 'strap'
            if pri:                                         # red floor, second yellow pole by the bulkhead
                e=a if endL else b; pole(m,e+(.30 if endL else -.30),sd,pm)
            m.tube([(a1-.1*(not endL),sd*.80,FLOOR+1.90),(b1+.1*(not endR),sd*.80,FLOOR+1.90)],.014,'chrome',6); k=int((b1-a1)/.26)
            for i in range(k): strap(m,a1+(b1-a1)*(i+.5)/k,sd*.80,FLOOR+1.90,sm)
            for x in(a1,b1): m.tube([(x,sd*.80,FLOOR+1.90),(x,sd*.80,3.335)],.012,'chrome',6)
            if n>4:                                         # window-side poster frames
                for e in(-1,1):
                    x=(a1+b1)/2+e*1.40; k=0 if e<0 else 1; 
                    if abs(x-(a1 if e<0 else b1))>.2: picture(m,S,x-.17,x+.17,2.28,2.74,'poster',.104,(k*.5,.0,k*.5+.5,.5),mir=sd<0,inv=True)
    for x in d:                                             # cross bars in the vestibules
        m.tube([(x,-.80,FLOOR+1.90),(x,.80,FLOOR+1.90)],.014,'chrome',6)
        for y in(-.45,-.15,.15,.45): strap(m,x,y,FLOOR+1.90,'strap',True)
        for y in(-.8,.8): m.tube([(x-.72,y,FLOOR+1.90),(x+.72,y,FLOOR+1.90)],.014,'chrome',6)
    for i,x in enumerate((d[0]+1.65,d[1]+1.65,d[1]+3.3,d[2]+1.65,d[2]+3.3)):                       # hanging posters
        for sg in(1,-1):
            E=End(x+sg*.002,sg); k=(i+(sg>0))%4; u,v=(k%2)*.5,(1-k//2)*.5; picture(m,E,-.46,.46,2.985,3.305,'poster',0,(u,v,u+.5,v+.5),mir=sg<0)
        m.box((x,0,3.315),(.02,.96,.018),'steeld',.003)
    for p0,p1 in prz:                                       # priority area: red floor with lettering
        p0+=.03*(p0==xa); m.part(); q=[(p0,-1.38,FLOOR+.0025),(p1,-1.38,FLOOR+.0025),(p1,1.38,FLOOR+.0025),(p0,1.38,FLOOR+.0025)]; m.f(q,'redfl'); u0,v0,u1,v1,ar=ATLAS['floorp']; c=(p0+p1)/2+(.18 if p0>0 else -.18)*-1
        for yc in((.42,) if p0<0 else(-.42,.42)):             # lettering faces the seat: baseline along the car
            h=.34; w=h*ar; k=1 if yc>0 else -1; at=lambda a_,b_:(c-k*a_,yc-k*b_,FLOOR+.004); q=[at(-w/2,-h/2),at(w/2,-h/2),at(w/2,h/2),at(-w/2,h/2)]; uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
            if (V(q[1])-V(q[0])).cross(V(q[2])-V(q[0])).z<0: q.reverse();uv.reverse()
            m.part(); m.f(q,'decal',uv)
        e,s_=(xa,1) if p0<0 else(xb,-1)
        E=End(e,s_)
        for y in(-.92,.92): m.box((e+s_*.010,y,2.47),(.020,.52,.33),'steel',.006); k=int(y>0); picture(m,E,y-.24,y+.24,2.325,2.615,'poster',-.022,(k*.5,.0,k*.5+.5,.5),mir=s_<0)      # framed posters
        m.box((e+s_*.05,0,3.135),(.10,.60,.24),'pink',.02); m.box((e+s_*.102,0,3.135),(.006,.44,.20),'black',.002); picture(m,E,-.205,.205,3.045,3.225,'lcd',-.107,(1/3,.5,2/3,1),mir=s_<0)                     # LCD over the gangway door
        for y in(-.40,): m.box((e+s_*.04,y,3.13),(.08,.14,.15),'inwall',.012)
        decal(m,E,'sos',-1.0,2.86,.10,mir=s_<0)
        if p0<0:                                            # free space: pink floor with pictograms, two-stage rails, heater, wall pad, extinguisher
            m.part(); y1=-.20; q=[(p0,-1.38,FLOOR+.0032),(p1,-1.38,FLOOR+.0032),(p1,y1,FLOOR+.0032),(p0,y1,FLOOR+.0032)]; m.f(q,'pinkfl'); u0,v0,u1,v1,ar=ATLAS['fwheel']
            for nm,xc,h in(('fpram',p0+.40,.34),('fwheel',p0+.86,.40)):
                u0,v0,u1,v1,ar=ATLAS[nm]; w=h*ar; q=[(xc+h/2,-.80+w/2),(xc-h/2,-.80+w/2),(xc-h/2,-.80-w/2),(xc+h/2,-.80-w/2)]; m.part(); q=[(x,y,FLOOR+.0048) for x,y in q]; uv=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)]
                if (V(q[1])-V(q[0])).cross(V(q[2])-V(q[0])).z<0: q.reverse();uv.reverse()
                m.f(q,'decal',uv)
            for z,o in((1.06,.085),(.86,.10)): m.tube([(p0+.10,-1.345,FLOOR+z),(p0+.12,-1.345+o,FLOOR+z),(p1-.16,-1.345+o,FLOOR+z-.10*(z<1)),(p1-.14,-1.345,FLOOR+z-.10*(z<1))],.016,'chrome',8)
            m.box((p0+.42,-1.335,FLOOR+.52),(.62,.07,.42),'pink',.012)
            for i in range(12): m.box((p0+.18+i*.044,-1.299,FLOOR+.62),(.014,.004,.10),'black',.001)
            m.box((e+s_*.02,-1.00,FLOOR+.86),(.04,.34,.20),'cabd',.03); m.box((e+s_*.008,-.62,FLOOR+.55),(.016,.24,.86),'pink',.004); m.box((e+s_*.018,-.52,FLOOR+.55),(.006,.022,.86),'redlens',.001); decal(m,E,'sos',-.62,FLOOR+.90,.04,off=-.018,mir=s_<0); m.box((e+s_*.006,-.62,FLOOR+.76),(.024,.05,.05),'black',.002)
            for k in range(4): strap(m,p0+.30+k*.27,-.80,FLOOR+1.90,'strap')
            m.tube([(p0,-.80,FLOOR+1.90),(p1+.1,-.80,FLOOR+1.90)],.014,'chrome',6)
        m.box((e+s_*.004,0,FLOOR+.075),(.008,2.66,.15),'steeld',.001)                                             # stainless kick plate
    for x,sg in((xa,1),(xb,-1)):                            # bulkheads
        E=End(x,sg); g=rect(-.45,.45,FLOOR+.001,3.03); o=[(1.36,FLOOR),(1.36,2.96)]+[(y,z) for y,z in cl[1:-1]]+[(-1.36,2.96),(-1.36,FLOOR)]
        if sp.cab and x==xb:
            h=[rrect(-1.17,-.78,1.62,2.83,.04),rrect(-.64,.13,2.00,2.84,.06),rrect(.40,1.10,2.00,2.84,.05)]
            sheet(m,E,o,h,0,'inwall'); sheet(m,E,o,h,.03,'cabg',inv=True)
            for q in h: rim(m,E,q,0,.03,'steel'); sheet(m,E,q,off=.015,mat='glassp')
            for y0,y1,z0,z1 in((-1.235,-.715,FLOOR,2.90),(-1.19,-.76,1.60,2.85),(-.66,.15,1.98,2.86)): ring(m,E,rect(y0,y1,z0,z1),rect(y0+.022,y1-.022,z0+.022,z1-.022),.034,.036,'steel',inv=True)
            sheet(m,E,h[2],off=.026,mat='blind',inv=True); sheet(m,E,h[2],off=.012,mat='blind')
        else: sheet(m,E,o,[g],0,'pink'); m.box((x+sg*.006,.47,2.05),(.014,.022,1.95),'steeld',.003); m.box((x+sg*.006,-.47,2.05),(.014,.022,1.95),'black',.003)
    return m
def pole(m,x,sd,mt='chrome'):
    """bowed stanchion: from the seat front out over the aisle, up to the ceiling"""
    p=[(.862,.27),(.80,.45),(.745,.75),(.735,1.05),(.77,1.35),(.85,1.58),(.92,1.70),(.94,1.86),(.94,2.19)]; m.tube([(x,sd*y,FLOOR+z) for y,z in p],.0165,mt,8)
def strap(m,x,y,z,mt='strap',cross=False):
    """hanging strap: moulded sleeve on the pipe, flat belt, round-cornered triangle (as photographed)"""
    t=lambda a,b,c:(x+(a if cross else b),y+(b if cross else a),z+c)      # the triangle hangs square to its pipe
    bx=lambda c,d,b:m.box(t(0,0,c),(d[0],d[1],d[2]) if cross else (d[1],d[0],d[2]),mt,b)
    bx(-.004,(.040,.044,.048),.010); bx(-.074,(.008,.028,.100),.002); bx(-.150,(.022,.032,.066),.006)
    c=rounded([(0,-.176),(-.070,-.290),(.070,-.290)],.030); m.tube([t(a,0,h) for a,h in c],.0112,mt,6,closed=True)

# ================= cab front =================
def xf(z): return X0+.087*min(1,max(0,(1.62-z)/.42))**3.3
RO=.018; ZB=.945
# the green rim: one outer loop, and the opening is that loop moved in by a constant width (measured on a head-on photo of set 04)
RIM=.068; RISE=.006; COL=.045; O_=dict(hw=1.476,z0=1.120,z1=3.650,rt=.40,rb=.56,crown=.018)
WSZ=(2.205,3.150); DIV=3.215; WSW=1.335; CRZ=1.372
def loopO(d=0,n=14):
    """rim loop moved inwards by d; rounded corners keep their centres, so the width stays the same all round"""
    hw,z0,z1,rt,rb=O_['hw']-d,O_['z0']+d,O_['z1']-d,O_['rt']-d,O_['rb']-d; p=[]
    for cx,cz,r,t in((hw,z0,rb,-90),(hw,z1,rt,0),(-hw,z1,rt,90),(-hw,z0,rb,180)):
        cx-=math.copysign(r,cx); cz=cz+r if t in(-90,180) else cz-r
        for i in range(n+1): u=math.radians(t+90*i/n); y,z=cx+r*math.cos(u),cz+r*math.sin(u); p.append((y,z-(O_['crown']*(y/1.07)**2 if z>2.5 else 0)))
        if t==0: p+=[(y,z1-O_['crown']*(y/1.07)**2) for y in [(hw-rt)*(1-i/6) for i in range(1,12)]]
    return p
def _outline():
    """silhouette of the green front: the rim loop, and below its lower corners the narrower apron"""
    zc=O_['z0']+O_['rb']; low=[(O_['hw']-.090*((zc-z)/(zc-ZB))**1.15,z) for z in [ZB]+[z for z in ZS if ZB+.02<z<zc-.02]+[zc]]
    top=[q for q in loopO(0) if q[0]>=-1e-9 and q[1]>2.5]; return low+[(O_['hw'],z) for z in ZS if zc+.03<z<top[0][1]-.02]+top
_br=roofline(False,False); BODY=[(prof(z),z) for z in(3.0,3.1,3.2)]+_br     # section of the stainless body behind it
HALF=_outline(); OUT=HALF+[(-y,z) for y,z in HALF[-2::-1]]; _oa=np.array(OUT[:-1]); _ob=np.array(OUT[1:])
_od=_ob-_oa; _on=np.stack([_od[:,1],-_od[:,0]],1)/np.hypot(*_od.T)[:,None]; _vn=np.vstack([_on[:1],(_on[:-1]+_on[1:]),_on[-1:]]); _vn/=np.hypot(*_vn.T)[:,None]
def near(y,z):
    """distance to the outline and the smoothed outline normal there"""
    p=np.array((y,z)); t=np.clip(((p-_oa)*_od).sum(1)/(_od*_od).sum(1),0,1); D=np.hypot(*(p-_oa-_od*t[:,None]).T); i=int(D.argmin()); n=_vn[i]*(1-t[i])+_vn[i+1]*t[i]; return float(D[i]),n/np.hypot(*n)
def dout(y,z): return near(y,z)[0]
def srr(y,z,hw,z0,z1,rt,rb):
    r=rt if z>(z0+z1)/2 else rb; c=(z0+z1)/2; qx=abs(y)-(hw-r); qz=abs(z-c)-((z1-z0)/2-r); return math.hypot(max(qx,0),max(qz,0))+min(max(qx,qz),0)-r
def xface(y,z):
    """outer skin: flat rim with rolled edge, chin swept back below the smile line"""
    d=min(RO,dout(y,z)); x=xf(z)-(RO-math.sqrt(max(0,RO*RO-(RO-d)**2)))
    return x-chin(y,z)
def chin(y,z):
    if z>=O_['z0']+O_['rb']: return 0
    d=max(0,srr(y,z,O_['hw'],O_['z0'],3.7,.42,O_['rb'])); d=math.sqrt(d*d+.012**2)-.012; h=.02
    return .35*d+.85*(-h*math.log(math.exp(-d/h)+math.exp(-.15/h))+h*math.log(1+math.exp(-.15/h)))
def nface(y,z,e=.004):
    d,n=near(y,z); k=max(0,min(1,(RO-d)/RO)); c=math.sqrt(1-k*k); g=lambda a,b:xf(b)-chin(a,b)
    b=V((1,-(g(y+e,z)-g(y-e,z))/(2*e),-(g(y,z+e)-g(y,z-e))/(2*e))).normalized(); return V((b.x*c,b.y*c+n[0]*k,b.z*c+n[1]*k)).normalized()
class Skin:
    def __init__(s,f): s.f=f
    def pt(s,a,b,o): return (s.f(a,b)-o,a,b)
    def nr(s,a,b,e=.003):
        g=s.f; return V((1,-(g(a+e,b)-g(a-e,b))/(2*e),-(g(a,b+e)-g(a,b-e))/(2*e))).normalized()
    def uv(s,a,b): return ((a+1.5)/3,(b-.75)/3)
def lip(y,z):                                                   # recessed panel, with the scooped lower lip
    x=xf(z)-.026
    if z<CRZ: t=min(1,max(0,(CRZ-z)/(CRZ-O_['z0']-RIM))); x-=.052*(1-t)**1.3*min(1,max(0,(1.285-abs(y))/.12))
    return x
SK=Skin(xface); SK.nr=nface; F=Skin(lambda y,z:xf(z)-.026); FL=Skin(lip)
def loopA(d=0): return loopO(RIM+d)
def clipz(L,z,up):
    r=[]
    for i in range(len(L)):
        a,b=L[i-1],L[i]; ia=(a[1]>=z)==up; ib=(b[1]>=z)==up
        if ia!=ib: t=(z-a[1])/(b[1]-a[1]); r.append((a[0]+(b[0]-a[0])*t,z))
        if ib: r.append(b)
    return r
def cabfront():
    m=MB()
    # rolled edge back to the stainless side
    m.part(); pn=[(y,z) for y,z in OUT]
    for i in range(len(pn)-1):
        q=[]; nn=[]
        bk=lambda y,z:(math.copysign(prof(z),y),z) if z<3.0 else (y,z+RISE*min(1,(z-3.0)/.4))
        for (y,z),x in((pn[i],None),(pn[i+1],None),(bk(*pn[i+1]),XM),(bk(*pn[i]),XM)):
            k=min(range(len(pn)),key=lambda j:abs(pn[j][0]-y)+abs(pn[j][1]-z)); a,b=pn[max(0,k-1)],pn[min(len(pn)-1,k+1)]; n=V((0,b[1]-a[1],-(b[0]-a[0]))).normalized()
            q.append(V((xface(y,z) if x is None else x,y,z))); nn.append(n)
        if (q[1]-q[0]).cross(q[2]-q[0]).dot(nn[0])<0: q.reverse();nn.reverse()
        m.f(q,'fgreen',None,nn)
    fr=[(y,z+RISE*min(1,(z-3.0)/.4)) for y,z in [(O_['hw'],3.0)]+[q for q in HALF if q[1]>=3.0]]      # the mask stands above the roof, with a grey collar behind it
    def along(P,t):
        L=[0]; [L.append(L[-1]+math.dist(P[i],P[i+1])) for i in range(len(P)-1)]; w=t*L[-1]; i=min(len(P)-2,max(0,next((k for k in range(len(L)) if L[k]>=w-1e-9),1)-1)); u=(w-L[i])/max(1e-9,L[i+1]-L[i]); return tuple(P[i][k]+(P[i+1][k]-P[i][k])*min(1,max(0,u)) for k in(0,1))
    for sd in(1,-1):
        m.part()
        for i in range(24):
            a0,a1,b1,b0=along(fr,i/24),along(fr,(i+1)/24),along(BODY,(i+1)/24),along(BODY,i/24)
            q=[V((XM-COL,sd*y,z)) for y,z in(a0,a1,b1,b0)]
            if (q[1]-q[0]).cross(q[2]-q[0]).x>0: q.reverse()
            m.f(q,'galvd')
            q=[V((XM,sd*a0[0],a0[1])),V((XM,sd*a1[0],a1[1])),V((XM-COL,sd*a1[0],a1[1])),V((XM-COL,sd*a0[0],a0[1]))]
            if (q[1]-q[0]).cross(q[2]-q[0]).dot(V((0,q[0].y,max(.2,q[0].z-3.0)*3)))<0: q.reverse()
            m.f(q,'galvd')
    notch=[(-.385,ZB),(-.335,1.095),(.335,1.095),(.385,ZB)]
    outer=notch+OUT[:]; A=loopA(); ins=[]
    # constraint rings following the rolled edge
    P=[]
    for d in(.0015,.004,.0085,.0135,.019):
        L=[]
        for i,(y,z) in enumerate(HALF):
            a,b=HALF[max(0,i-1)],HALF[min(len(HALF)-1,i+1)]; t=V((b[0]-a[0],b[1]-a[1])).normalized(); L.append((y-t.y*d,(z+t.x*d) if i else ZB))
        L[-1]=(0,HALF[-1][1]-d); P.append(L+[(-y,z) for y,z in L[-2::-1]])
    HI=lambda z:np.interp(z,[q[1] for q in HALF if q[1]<2.5],[q[0] for q in HALF if q[1]<2.5]); zc=O_['z0']+O_['rb']
    for r in(-.010,0,.005,.014,.03,.06,.10,.14,.20):            # rim crease, then rings down the swept-back apron
        L=[(0,O_['z0']-r),(.33,O_['z0']-r),(.62,O_['z0']-r)]+[(O_['hw']-O_['rb']+(O_['rb']+r)*math.cos(u),zc+(O_['rb']+r)*math.sin(u)) for u in [math.radians(-90+88*i/22) for i in range(23)]]
        L=[q for q in L if q[1]>ZB+.004 and q[0]<HI(q[1])-(.030 if r else .004) and not(abs(q[0])<.39 and q[1]<1.10)]
        if len(L)>1: P+=[L,[(-y,z) for y,z in L]]
    csheet(m,SK,outer,[A],P,'fgreen'); rimx(m,A,SK,FL,'fgreen')
    nb=[(-.385,ZB),(-.335,1.095),(.335,1.095),(.385,ZB)]
    for (a,b) in zip(nb,nb[1:]): q=[V(SK.pt(*a,0)),V(SK.pt(*b,0)),V((X0-.45,b[0],b[1])),V((X0-.45,a[0],a[1]))]; m.part(); m.f(q,'under'); m.f(q[::-1],'under')
    m.box((X0+.001-.004,0,1.160),(.012,.17,.018),'black',.003)
    # inner panel: black glass + halftone, then the lip
    up=clipz(A,CRZ,True); lo=clipz(A,CRZ,False); ws=rrect(-WSW,WSW,*WSZ,.035,3)
    sheet(m,F,up,[ws],0,'front',(1.5,1.75,2.0,2.4,2.7,3.0,3.3)); csheet(m,FL,lo,[],[[(-1.31,z),(1.31,z)] for z in(1.365,1.345,1.31,1.27,1.235)]+[[(s*1.20,1.25),(s*1.20,CRZ-.002)] for s in(1,-1)],'fgreen')
    q=[(-1.30,CRZ),(1.30,CRZ)]; m.part(); n=24
    for i in range(n):
        y0,y1=-1.33+2.66*i/n,-1.33+2.66*(i+1)/n; m.f([(xf(CRZ)-.026,y0,CRZ),(xf(CRZ)-.026,y1,CRZ),(lip(y1,CRZ-1e-4),y1,CRZ-.001),(lip(y0,CRZ-1e-4),y0,CRZ-.001)][::-1],'fgreen')
    # windshield
    gz=(2.4,2.7,3.0); w2=rrect(-WSW+.014,WSW-.014,WSZ[0]+.014,WSZ[1]-.014,.026,3); ring(m,F,ws,w2,0,.004,'rubber'); sheet(m,F,w2,off=.004,mat='glassf',zs=gz); rim(m,F,w2,.004,.05,'black')
    w3=rrect(-WSW+.09,WSW-.09,WSZ[0]+.05,WSZ[1]-.045,.05,3); ring(m,F,w2,w3,.010,.012,'black') ; ring(m,F,w2,w3,.018,.018,'black',inv=True)
    # divider between sign band and windshield
    k=[(-1.402+2.804*i/16) for i in range(17)]; m.tube([(xf(DIV)-.026+.004,y,DIV) for y in k],.016,'galv',8)
    # lamps
    for sd in(1,-1):
        y=sd*.940; z=3.378; x=xf(z)-.026
        sheet(m,F,rrect(y-.060,y+.060,z-.068,z+.066,.010,2),off=-.0012,mat='chromed')
        for i in range(4):
            for j in range(5): m.box((x+.0035,y-.0405+i*.027,z-.052+j*.026),(.004,.0225,.0215),'headl' if j>1 else 'galv',.003)
    # wipers
    for (y0,z0),(y1,z1),(ya,za),(yb,zb) in(((.193,2.092),(-.370,2.283),(-.735,2.312),(-.205,2.296)),((.807,2.092),(.370,2.283),(-.130,2.314),(.410,2.298)),((.907,2.092),(1.100,2.420),(1.285,2.725),(1.010,2.262))):
        xx=lambda z:xf(z)-.026
        m.cyl((xx(z0),y0,z0),(xx(z0)+.050,y0,z0),.021,'steeld',12); m.cyl((xx(z0)+.048,y0,z0),(xx(z0)+.056,y0,z0),.011,'chrome',8)
        m.tube([(xx(z0)+.040,y0,z0),(xx((z0+z1)/2)+.052,(y0+y1)/2,(z0+z1)/2),(xx(z1)+.034,y1,z1)],.0072,'black',6); m.tube([(xx(z0)+.036,y0+.02,z0+.018),(xx(z1)+.030,y1+.02,z1+.012)],.0042,'black',5)
        m.tube([(xx(za)+.012,ya,za),(xx(zb)+.012,yb,zb)],.0065,'rubber',5); m.box((xx(z1)+.022,y1,z1),(.022,.05,.026),'black',.005)
    m.cyl((xf(2.092)-.026,.40,2.092),(xf(2.092)-.008,.40,2.092),.020,'steeld',10)
    m.box((xf(2.022)-.022,0,2.022),(.016,1.97,.020),'black',.005)                                    # ledge under the wipers
    z=WSZ[0]-.022; m.box((xf(z)-.022,0,z),(.014,2.66,.020),'wsill',.004)
    for a_,b_ in(((-1.398,2.142),(1.398,2.142)),((1.400,2.142),(1.338,2.190)),((-1.400,2.142),(-1.338,2.190)),((1.400,3.196),(1.338,3.152)),((-1.400,3.196),(-1.338,3.152)),((1.338,2.19),(1.338,3.152)),((-1.338,2.19),(-1.338,3.152))):   # mitred window frame
        m.tube([(xf(z)-.026+.001,y,z) for y,z in(a_,b_)],.0038,'wsill',5)
    m.box((xf(2.53)-.075,-1.245,2.535),(.05,.165,.28),'white',.006); m.box((xf(2.53)-.048,-1.245,2.45),(.003,.07,.07),'steeld',.001)       # white device in the corner of the windscreen
    for y,z in((-.69,2.28),(-.59,2.28),(-.68,2.235)): m.box((xf(z)-.05,y,z),(.006,.034,.014),'white',.002)
    # behind the glass: run number, set number, sun blind
    picture(m,F,-1.165,-.725,2.996,3.106,'led_run',.030); sheet(m,F,rect(-1.18,-.71,2.985,3.117),off=.034,mat='black')
    decal(m,F,'set',-1.195,2.285,.072,off=.0165)
    sheet(m,F,rect(-.30,1.24,2.82,3.14),off=.10,mat='blind',zs=(2.95,)); m.tube([(xf(2.82)-.12,-.31,2.82),(xf(2.82)-.12,1.25,2.82)],.009,'steel',6)
    m.box((X0-.56,0,1.00),(.36,2.45,.05),'under',.01)
    skirt(m); coupler(m,9.42,1)
    return m
def frontsign(rear):
    m=MB(); picture(m,F,-.590,.590,3.362-.100,3.362+.103,'led_rear' if rear else 'led_front',-.0022); return m
def csheet(mb,mp,outer,holes,lines,mat):
    P=[];E=[]
    for L in[outer]+list(holes): k=len(P); P+=[V(p) for p in L]; E+=[(k+i,k+(i+1)%len(L)) for i in range(len(L))]
    for L in lines:
        if len(L)<2: continue
        k=len(P); P+=[V(p) for p in L]; E+=[(k+i,k+i+1) for i in range(len(L)-1)]
    r=delaunay_2d_cdt(P,E,[],0,1e-6); vs=np.array([tuple(v) for v in r[0]]); C=np.array([vs[list(t)].mean(0) for t in r[2]]); ok=inpoly(C,outer)
    for h in holes: ok&=~inpoly(C,h)
    X=[V(mp.pt(a,b,0)) for a,b in vs]; N=[mp.nr(a,b) for a,b in vs]; mb.part()
    for t,k in zip(r[2],ok):
        if not k: continue
        t=list(t); 
        if (X[t[1]]-X[t[0]]).cross(X[t[2]]-X[t[0]]).x<0: t.reverse()
        mb.f([X[i] for i in t],mat,[mp.uv(*vs[i]) for i in t],[N[i] for i in t])
def rimx(mb,L,ma,mc,mat):
    mb.part()
    for i in range(len(L)):
        a,b=L[i-1],L[i]; q=[V(ma.pt(*a,0)),V(ma.pt(*b,0)),V(mc.pt(*b,0)),V(mc.pt(*a,0))]; n=(q[1]-q[0]).cross(q[3]-q[0])
        if n.dot(V((0,0,2.3))-V((0,a[0],a[1])))<0: q.reverse()
        mb.f(q,mat)
class Flat:
    def __init__(s,y,sg): s.y=y; s.sg=sg
    def pt(s,a,b,o): return (a,s.y-s.sg*o,b)
    def nr(s,a,b): return V((0,s.sg,0))
    def uv(s,a,b): return (a,b)
def skirt(m):
    """obstacle deflector measured on the side view: V in plan, leaning out at the foot, lip folded back, wings with a pocket"""
    X=lambda y,z:9.886-.245*(z-.28)-.27*abs(y)/1.17
    def plate(P,out,mt='skirt',t=.012):
        P=[V(p) for p in P]; n=V((0,0,0))
        for i in range(len(P)): n+=(P[i-1]-P[0]).cross(P[i]-P[0])
        n.normalize(); 
        if n.dot(V(out))<0: P.reverse(); n=-n
        m.part(); m.f(P,mt); Q=[p-n*t for p in P]; m.f(Q[::-1],mt)
        for i in range(len(P)): m.f([P[i-1],Q[i-1],Q[i],P[i]],mt)
    for s in(1,-1):
        up=[(0,.28),(1.15,.28),(1.24,.36),(1.24,.685),(.68,.685),(.50,.50),(0,.50)]; plate([(X(y,z),s*y,z) for y,z in up],(1,0,0))
        lo=[((0,.28),0),((1.15,.28),0),((1.06,.17),.21),((0,.17),.21)]; plate([(X(*p)-d,s*p[0],p[1]) for p,d in lo],(1,0,-.4))
        # rolled corner
        c=[(X(1.24,z),1.24,z) for z in(.36,.685)]; N=5; R=[]
        for i in range(N+1): u=math.pi/2*i/N; R.append([(x-.085*(1-math.cos(u)),s*(y+.085*math.sin(u)),z) for x,y,z in c])
        m.part()
        for A,B in zip(R,R[1:]):
            q=[A[0],B[0],B[1],A[1]]; m.f(q if s>0 else q[::-1],'skirt')
        m.part()
        for A,B in zip(R,R[1:]):
            q=[(A[0][0]-.012,A[0][1]-s*.006,A[0][2]),(B[0][0]-.008,B[0][1]-s*.012,B[0][2]),(B[1][0]-.008,B[1][1]-s*.012,B[1][2]),(A[1][0]-.012,A[1][1]-s*.006,A[1][2])]; m.f(q[::-1] if s>0 else q,'skirt')
        xt,xb=R[-1][1][0],R[-1][0][0]; w=[(xb,.36),(xt,.685),(9.39,.685),(9.385,.55),(9.37,.534),(9.22,.534),(9.205,.55),(9.20,.685),(8.90,.685),(8.90,.62),(9.05,.405)]
        for sg in(1,-1): sheet(m,Flat(s*(1.325 if sg>0 else 1.313),s*sg),ccw(w),[],0,'skirt')
        rim(m,Flat(s*1.325,s),ccw(w),0,.012,'skirt',outw=True)
        plate([(xb,s*1.325,.36),(9.05,s*1.325,.405),(9.19,s*1.13,.19),(X(1.06,.28)-.20,s*1.06,.17)],(0,s,-1)); plate([(X(1.15,.28),s*1.15,.28),(X(1.24,.36),s*1.24,.36),(xb,s*1.325,.36),(X(1.06,.28)-.20,s*1.06,.17)],(.6,s,-1))
        # hangers seen between body and wing, and the cocks and hoses in the pocket
        for x,w_ in((9.545,.085),(9.065,.10)): m.box((x,s*1.23,.80),(w_,.10,.30),'galvd',.006)
        m.box((9.045,s*1.24,.925),(.17,.16,.055),'galvd',.008)
        for x,r_ in((9.42,.016),(9.375,.022),(9.305,.018),(9.17,.024),(9.12,.020)): m.cyl((x,s*1.17,.60),(x,s*1.17,.96),r_,'steeld',10); m.cyl((x,s*1.17,.80),(x,s*1.17,.86),r_*1.45,'galvd',8)
        m.cyl((9.40,s*1.19,.575),(9.19,s*1.19,.575),.022,'galvd',10); m.cyl((9.36,s*1.19,.575),(9.31,s*1.19,.575),.032,'galvd',8); m.cyl((9.30,s*1.21,.640),(9.19,s*1.21,.625),.020,'galvd',10); m.box((9.335,s*1.20,.66),(.07,.03,.022),'steeld',.004)
        m.box((X0-.33,s*.79,.82),(.055,.055,.36),'galvd',.006); m.box((X0-.33,s*.79,.945),(.09,.13,.03),'galvd',.006); m.box((X0-.42,s*1.02,.62),(.46,.05,.06),'under',.006)
        # lug plate with the slotted hole, and the hanging foot of the yoke
        m.prism([(s*.415,.945),(s*.585,.945),(s*.560,.88),(s*.560,.665),(s*.440,.665),(s*.440,.88)],'yz',X0-.265,X0-.225,'castl',.006); m.box((X0-.245,s*.50,.955),(.10,.23,.03),'castl',.006)
        m.lathe((X0-.224,s*.50,.795),(1,0,0),[(0,0),(.034,0),(.040,-.004)],'black',14); m.box((X0-.2235,s*.50,.795),(.003,.066,.075),'black',.001)
        for k in range(4): m.box((X0-.220,s*.50,.768+k*.018),(.006,.058,.006),'castl',.001)
    yk=[(.62,.555),(.62,.620),(.43,.620),(.43,.745),(.12,.752),(-.12,.752),(-.43,.745),(-.43,.620),(-.62,.620),(-.62,.555),(-.37,.555),(-.37,.675),(.37,.675),(.37,.555)]
    m.prism(yk,'yz',X0-.215,X0-.165,'castl',.010)
    m.tube([(X0-.36,-.98,.92),(X0-.32,-1.0,.74),(X0-.40,-.96,.60)],.022,'rubber',8); m.tube([(X0-.36,-1.10,.92),(X0-.33,-1.11,.72),(X0-.42,-1.07,.56)],.018,'rubber',8)
def coupler(m,x,sg):
    """tight-lock coupler, centre height .88: squared face plate, guide cone left, socket right"""
    z=.88; f=x+sg*.50
    m.cyl((x-sg*.55,0,z),(f-sg*.16,0,z),.075,'castl',14); m.box((f-sg*.17,0,z),(.27,.34,.24),'cplr',.03); m.box((f-sg*.055,0,z+.140),(.10,.12,.05),'castl',.012)
    P=[(-.215,-.125),(-.09,-.125),(-.06,-.165),(.06,-.165),(.09,-.125),(.215,-.125),(.215,.125),(.10,.125),(.07,.165),(-.07,.165),(-.10,.125),(-.215,.125)]
    m.prism([(y,z+h) for y,h in P],'yz',min(f-sg*.05,f),max(f-sg*.05,f),'cplr',.010)
    F=lambda d:f+sg*d
    m.box((F(.001),0,z),(.006,.27,.185),'black',.002); m.box((F(.004),0,z-.112),(.008,.27,.012),'castl',.002)
    c=[(-.125,-.070),(-.03,-.075),(.010,-.030),(.010,.040),(-.040,.075),(-.125,.060)]; cy=-.075; m.part(); R=[[(F(d),cy+(y-cy)*k,z-.004+(h+.004)*k) for y,h in c] for d,k in((0,1),(.085,.98),(.14,.84),(.180,.58),(.198,.30))]
    for A,B in zip(R,R[1:]):
        for i in range(len(c)): m.f([A[i-1],A[i],B[i],B[i-1]] if sg>0 else [A[i-1],B[i-1],B[i],A[i]],'castl')
    m.f(R[-1] if sg>0 else R[-1][::-1],'steel'); m.box((F(.045),-.075,z+.066),(.055,.075,.006),'black',.002)
    m.lathe((F(.002),.075,z),(sg,0,0),[(0,0),(.040,0),(.048,.006),(.054,0)],'black',16)
    for y in(-.185,.185): m.box((F(.003),y,z),(.008,.022,.12),'black',.002)
    for h in(.142,-.142): m.cyl((F(-.004),0,z+h),(F(.010),0,z+h),.020,'steeld',10); m.cyl((F(.008),0,z+h),(F(.012),0,z+h),.010,'black',8)
    m.tube([(f-sg*.05,.215,z+.02),(f-sg*.02,.255,z-.02),(f-sg*.02,.255,z-.11),(f-sg*.06,.20,z-.16)],.012,'castl',6)

def cab():
    """driver's cab after the interior photographs: slate hood with three screens, grey desk, blue moquette seats"""
    m=MB(); xb=7.70
    m.part(); m.f([(xb,-1.36,FLOOR+.02),(X0-.12,-1.36,FLOOR+.02),(X0-.12,1.36,FLOOR+.02),(xb,1.36,FLOOR+.02)],'cabfl')
    m.f([(xb,-1.36,3.30),(xb,1.36,3.30),(X0-.3,1.36,3.25),(X0-.3,-1.36,3.25)],'cabg')
    for sd in(1,-1):
        S=Side(prof,sd); cx=8.071; sheet(m,S,rect(xb,X0-.2,FLOOR,3.28),[rect(cx-.262,cx+.262,DZ0,2.99),rrect(8.965-.373,8.965+.373,2.409,2.982,.066)],.09,'cabg',(1.94,2.2,2.7),inv=True)
        sheet(m,S,rect(X0-.2,X0-.028,FLOOR,3.30),off=.0885,mat='cabt',zs=(1.94,2.2,2.7),inv=True)      # dark liner between the wall and the windscreen
        ring(m,S,rrect(8.965-.42,8.965+.42,2.36,3.025,.10),rrect(8.965-.367,8.965+.367,2.415,2.976,.062),.092,.098,'black',inv=True); m.box((8.98,sd*1.30,2.32),(.86,.05,.05),'cabg',.012)
        m.tube([(8.30,sd*1.00,3.16),(9.10,sd*.98,3.13)],.030,'lampc',10); m.box((8.70,sd*1.01,3.185),(.92,.13,.03),'white',.006)      # strip lights
        for z in(1.9,2.25): m.tube([(8.46,sd*1.36,z-.25),(8.46,sd*1.30,z-.22),(8.46,sd*1.30,z+.22),(8.46,sd*1.36,z+.25)],.013,'chrome',7)
    m.box((8.42,.62,FLOOR+.15),(1.36,1.42,.30),'cabfl',.01)          # raised driver's floor
    desk=[(9.64,1.13),(9.16,1.13),(9.14,1.98),(8.98,2.05),(8.98,2.125),(9.30,2.165),(9.64,2.165)]
    m.prism(desk,'xz',-.44,1.29,'desk',.012)
    m.prism([(9.29,2.15),(9.385,2.49),(9.42,2.52),(9.57,2.52),(9.585,2.40),(9.64,2.385),(9.64,2.15)],'xz',-.52,1.29,'cabt',.016)                                      # instrument hood
    m.prism([(9.64,1.13),(9.24,1.13),(9.24,2.00),(9.64,2.02)],'xz',-1.30,-.45,'desk',.012)       # low locker on the assistant's side
    for y0,y1 in((-1.27,-.88),(-.86,-.48)): m.box((9.236,(y0+y1)/2,1.60),(.012,y1-y0,.70),'desk',.005); m.cyl((9.23,y0+.05,1.62),(9.222,y0+.05,1.62),.014,'chrome',10)
    for k in(0,1):
        for i in range(3): m.box((9.132,-.10+(i-1)*.10,1.42+k*.24),(.012,.085,.010),'black',.001); m.box((9.132,-.10+(i-1)*.10,1.45+k*.24),(.012,.085,.010),'black',.001)
    m.box((9.142,.20,1.72),(.05,.22,.36),'cabd',.01); m.box((9.12,-.02,1.86),(.02,.20,.20),'black',.004)
    for i,c in enumerate(('green','green','black')): m.cyl((9.112,.03-i*.05,1.88),(9.098,.03-i*.05,1.88),.015,c,10)
    HX=lambda z:9.29+.095*(z-2.15)/.34
    def tilt(y0,y1,u0,v0,u1,v1,z0=2.205,z1=2.455):
        q=[V((HX(z0)-.012,y0-.02,z0-.015)),V((HX(z1)-.012,y0-.02,z1+.015)),V((HX(z1)-.012,y1+.02,z1+.015)),V((HX(z0)-.012,y1+.02,z0-.015))]; m.part(); n=(q[1]-q[0]).cross(q[2]-q[0]); q=q[::-1] if n.x>0 else q; m.f(q,'black')
        m.part(); m.f([(HX(z0)-.014,y1,z0),(HX(z0)-.014,y0,z0),(HX(z1)-.014,y0,z1),(HX(z1)-.014,y1,z1)],'lcd',[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    tilt(.78,1.12,0,0,1/3,.5); tilt(.36,.70,1/3,0,2/3,.5); tilt(-.42,-.12,2/3,0,1,.5)
    for y,z in((.735,2.40),(.735,2.32)): m.cyl((HX(z)-.012,y,z),(HX(z)-.026,y,z),.030,'black',18); m.cyl((HX(z)-.026,y,z),(HX(z)-.028,y,z),.024,'white',18)
    x=HX(2.34)-.012; m.box((x,.245,2.335),(.030,.15,.26),'cabd',.006); m.box((x-.016,.245,2.395),(.008,.105,.105),'redlens',.004); m.lathe((x-.020,.245,2.395),(-1,0,0),[(.045,0),(.045,.004),(.034,.005),(.030,.001),(.016,.001),(.014,.006),(0,.006)],'steeld',20)      # emergency radio alarm
    for dz in(.30,.255): m.cyl((x-.015,.29,2.33-.30+dz),(x-.030,.29,2.33-.30+dz),.014,'black',12)
    m.box((x,.10,2.32),(.026,.10,.24),'black',.004); m.box((x-.016,.10,2.35),(.006,.06,.018),'white',.001)
    for i in range(5):
        for j in range(4): m.cyl((HX(2.26+i*.028)-.001,-.04+j*.022,2.26+i*.028),(HX(2.26+i*.028)-.006,-.04+j*.022,2.26+i*.028),.007,'black',6)
    # desk top controls
    m.box((9.10,1.05,2.165),(.17,.13,.05),'cabd',.01); m.box((9.09,1.05,2.235),(.05,.05,.11),'steeld',.01); m.tube([(9.07,.97,2.30),(9.07,1.13,2.30)],.022,'black',10)      # left-hand one-handle controller
    m.box((9.12,.60,2.152),(.22,.40,.014),'cabd',.004); m.box((9.01,.60,2.10),(.05,.50,.10),'black',.02)
    m.box((9.13,.17,2.155),(.24,.34,.016),'steel',.004)
    for i,(c,h) in enumerate((('black',.05),('black',.05),('white',.045),('black',.06))): m.box((9.18,.30-i*.07,2.165),(.05,.045,.012),'black',.002); m.box((9.18,.30-i*.07,2.165+h/2),(.018,.024,h),c,.004)
    m.cyl((9.16,.03,2.16),(9.16,.03,2.225),.016,'black',10); m.cyl((9.16,.03,2.222),(9.16,.03,2.240),.028,'black',14); m.cyl((9.07,.03,2.162),(9.07,.03,2.180),.030,'chrome',16)
    m.box((9.10,-.10,2.18),(.13,.09,.05),'inwall',.014); m.prism([(9.02,2.205),(9.18,2.225),(9.18,2.260),(9.02,2.240)],'xz',-.125,-.070,'inwall',.010)              # handset
    m.tube([(9.03+.012*math.cos(i*1.4),-.10+.012*math.sin(i*1.4),2.19-.012*i) for i in range(34)],.0045,'black',5)
    m.box((9.600,1.06,2.31),(.09,.26,.06),'black',.004)
    # seats: driver and assistant
    for y,x,z in((.62,8.42,1.86),(-.62,8.05,1.62)):
        m.box((x,y,z),(.44,.48,.11),'seatb',.035); m.box((x-.23,y,z+.40),(.10,.48,.66),'seatb',.045); m.box((x-.285,y,z+.24),(.03,.44,.36),'desk',.02); m.cyl((x,y,1.18 if y<0 else 1.43),(x,y,z-.05),.055,'steeld',12)
        for e in(-.27,.27): m.box((x-.05,y+e,z+.17),(.30,.035,.04),'black',.012)
    # overhead: cooler duct, breaker boxes, hand lamp and flare
    m.prism([(-.40,3.27),(.40,3.27),(.28,3.10),(-.28,3.10)],'yz',7.80,9.05,'cabg',.01)
    for i in range(9): m.box((8.42,-.20+i*.05,3.098),(.90,.022,.006),'black',.001)
    m.box((9.36,0,3.18),(.10,2.5,.16),'cabg',.01); m.box((9.30,1.24,3.02),(.16,.16,.20),'white',.012); m.box((8.52,1.26,3.10),(.20,.10,.16),'white',.012)
    m.lathe((8.62,-1.24,3.12),(1,0,0),[(0,0),(.045,.01),(.050,.05),(.030,.07),(.030,.26),(0,.27)],'redlens',14); m.lathe((8.98,-1.24,3.12),(1,0,0),[(0,0),(.055,.01),(.055,.06),(.030,.09),(.030,.24),(0,.25)],'cabd',14)
    m.box((9.36,-1.25,2.60),(.13,.05,.20),'white',.01); m.box((9.42,-1.25,2.82),(.10,.05,.12),'cabd',.01)
    for y in(-.29,1.21): m.cyl((9.58,y,2.72),(9.58,y,3.10),.010,'steel',6)
    m.box((9.40,-.62,3.02),(.08,.52,.17),'black',.012); m.box((7.80,-.30,1.55),(.14,.60,.80),'cabg',.02); m.box((7.84,.30,1.75),(.20,.22,1.2),'cabg',.02)
    return m
