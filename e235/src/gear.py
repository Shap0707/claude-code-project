"""Roof gear, pantograph, underfloor equipment, bogies, gangway, track."""
from car import *

# ================= roof =================
def aircon():
    """AU737 roof unit: broad arched housing, louvred shoulders; origin at roof centre"""
    m=MB(); L,W=4.05,2.16; z0,zs,z1=3.42,3.66,3.985; h=L/2
    arc=lambda t: (W/2*math.sin(t),zs+(z1-zs)*(math.cos(t)-math.cos(1.0))/(1-math.cos(1.0))) 
    k=[(W/2*math.sin(t)/math.sin(1.0),arc(t)[1]) for t in[1.0-2.0*i/18 for i in range(19)]]
    sec=[(W/2,z0)]+k+[(-W/2,z0)]
    m.prism(sec,'yz',-h,h,'ac',.022)
    for sg in(1,-1):                                          # end-face stiffening beads and bolts
        for z,w in((3.86,.52),(3.78,.66)): m.box((sg*(h+.002),0,z),(.010,w*2*.62,.012),'ac',.003)
        for i in range(-5,6): m.cyl((sg*(h-.002),i*.17,3.70),(sg*(h+.006),i*.17,3.70),.009,'steeld',6)
    top=lambda y: float(np.interp(y,[q[0] for q in k[::-1]],[q[1] for q in k[::-1]]))
    for s in(1,-1):
        for x0,x1 in((-1.93,-1.55),(-1.48,-.87),(-.79,-.17),(.02,.25),(1.66,1.95)):               # slotted vents in the vertical skirt
            c=(x0+x1)/2; n=max(2,round((x1-x0)/.082))
            for i in range(n):
                for j in(0,1): m.box((x0+(i+.5+(.18 if j else -.10))*(x1-x0)/n,s*(W/2+.0008),3.535+j*.052),((x1-x0)/n*.66,.006,.024),'black',.002)
        for ya,yb in((W/2-.050,W/2-.390),):                   # six slotted intakes along each shoulder of the condenser half
            for i in range(6):
                x0=-1.90+i*.310; n=8
                for j in range(n):
                    y0=ya+(yb-ya)*j/n; y1=y0+(yb-ya)/n*.72; q=[V((x0,s*y0,top(y0)+.0025)),V((x0+.245,s*y0,top(y0)+.0025)),V((x0+.245,s*y1,top(y1)+.0025)),V((x0,s*y1,top(y1)+.0025))]; m.part(); m.f(q if (q[1]-q[0]).cross(q[2]-q[0]).z>0 else q[::-1],'mesh')
        m.box((0,s*(W/2+.004),zs+.002),(L-.02,.012,.014),'ac',.003)
        for x in(-1.6,-.5,.55,1.55): m.box((x,s*(W/2+.03),3.46),(.16,.10,.05),'steeld',.006)
        for x in(.45,1.45): m.box((x,s*(W/2+.004),3.64),(.10,.012,.035),'steeld',.003)
    n=10; ys=[-.33+.66*i/n for i in range(n+1)]
    for y0,y1 in zip(ys,ys[1:]): m.part(); m.f([(-1.52,y0,top(y0)+.0022),(-.72,y0,top(y0)+.0022),(-.72,y1,top(y1)+.0022),(-1.52,y1,top(y1)+.0022)],'mesh')
    for i in range(1,8): x=-1.52+.1*i; m.tube([(x,y,top(y)+.008) for y in ys],.0055,'acd',4)
    for y in ys[1:-1]: m.cyl((-1.52,y,top(y)+.010),(-.72,y,top(y)+.010),.0055,'acd',4)
    for y in(-.36,.36): m.box((-1.12,y,top(y)+.003),(.90,.05,.010),'ac',.003)
    for x in(-1.545,-.695): m.tube([(x,y,top(y)+.004) for y in ys],.016,'ac',4)
    for sg in(-.24,.24):                                      # condenser fans under the guard
        m.part(); [m.f([(-1.12+sg*1.5,0,top(0)+.0024),(-1.12+sg*1.5+.19*math.cos(t),.19*math.sin(t),top(.1)+.0024),(-1.12+sg*1.5+.19*math.cos(t+.5),.19*math.sin(t+.5),top(.1)+.0024)],'acd') for t in np.arange(0,6.2,1.047)]
    m.part()
    for a_,b_ in zip(k,k[1:]): m.f([(.014,a_[0],a_[1]+.0018),(.030,a_[0],a_[1]+.0018),(.030,b_[0],b_[1]+.0018),(.014,b_[0],b_[1]+.0018)],'black')
    return m
def roofcommon(m,sp):
    ZR=3.62
    m.add(aircon(),Matrix.Translation((-.81,0,0))@Matrix.Rotation(math.pi if sp.flip else 0,4,'Z'))
    for y in((-.70,) if sp.kind=='M' else ()):                # conduit run
        for a,b in((-9.3,-2.95),(1.32,9.3 if not sp.cab else 8.4)):
            m.tube([(a,y,ZR+.012),(b,y,ZR+.012)],.016,'steeld',6)
            for x in np.arange(a+.3,b,1.1): m.box((x,y,ZR-.004),(.05,.10,.030),'steeld',.004)
    for x in(): m.lathe((x,0,ZR-.02),(0,0,1),[(.0,0),(.17,0),(.17,.05),(.13,.085),(0,.09)],'ac',20); m.box((x,0,ZR-.005),(.5,.5,.03),'ac',.006)   # exhaust
    for x in(-9.45,)+(() if sp.cab else(9.45,)): m.box((x,0,ZR-.03),(.10,1.9,.05),'steeld',.006)
def cone(m,x,y,mt='antg'):
    ZR=3.62-y*y/14; m.box((x,y,ZR+.012),(.44,.30,.022),'steeld',.005); m.lathe((x,y,ZR+.02),(0,0,1),[(0,0),(.105,0),(.105,.030),(.078,.036),(.072,.24),(.060,.262),(0,.268)],mt,24)
    for e in(-.17,.17): m.cyl((x+e,y,ZR+.02),(x+e,y,ZR+.035),.012,'steel',6)
def roofcab(m,d=0.):
    ZR=3.62; cone(m,8.68+d,.33); cone(m,5.60,.33)
    m.lathe((8.96+d,-.66,ZR-.05),(0,0,1),[(.055,0),(.055,.04),(.038,.05),(.038,.17),(.060,.175),(.060,.225),(.040,.235),(.030,.27),(.022,.30),(0,.305)],'steeld',14)      # signal flare
    m.tube([(8.50,.33,ZR+.022),(8.30,.36,ZR+.018),(5.9,.36,ZR+.018),(5.78,.33,ZR+.022)],.012,'rubber',6); m.tube([(9.0+d,.30,ZR+.02),(9.35+d*.6,.30,ZR+.01),(9.5+d*.5,.30,ZR-.03)],.012,'rubber',6)
def gps(x):
    """pair of white dome aerials side by side"""
    m=MB()
    for y in(-.56,.56): z=3.62-y*y/14; m.lathe((x,y,z-.004),(0,0,1),[(.125,0),(.125,.012),(.100,.020),(.078,.036),(.074,.055),(.058,.075),(.046,.24),(.030,.27),(0,.275)],'white',22); m.tube([(x,y,z+.012),(x+.20,y*.86,z+.010),(x+.26,y*.80,z-.004)],.009,'white',5)
    return m
PX=7.17                                                       # pantograph centre
def insul(m,x,y,z,h=.15,r=.05):
    n=4; p=[(0,0),(r*.7,0)]
    for i in range(n): a=h*(i+.15)/n; p+=[(r*.55,a),(r,a+h*.10),(r,a+h*.13),(r*.55,a+h*.21)]
    m.lathe((x,y,z),(0,0,1),p+[(r*.6,h),(0,h)],'insul',14)
def pantobase(m,x0,sg=1,spare=False):
    ZR=3.62; X=lambda x:x0+sg*x
    for x in(-.62,.72):
        for y in(-.52,.52): m.box((X(x),y,ZR+.005),(.20,.16,.05),'steeld',.006); insul(m,X(x),y,ZR+.03)
    z=ZR+.205
    for y in(-.52,.52): m.box((X(.05),y,z),(1.50,.06,.055),'panto',.006)
    for x in(-.62,.16,.72): m.box((X(x),0,z),(.07,1.06,.055),'panto',.006)
    m.cyl((X(-.05),-.30,z+.03),(X(-.05),.30,z+.03),.045,'panto',14); m.box((X(1.02),0,z+.06),(.07,.56,.42),'ac',.02); m.prism([(X(1.04),z-.15),(X(1.36),z-.15),(X(1.04),z+.18)],'xz',-.05,.05,'ac',.004)
    for y in(-.34,.34): m.box((X(-.05),y,z+.02),(.12,.05,.13),'panto',.01)
    for s in(1,-1):                                           # copper-braid shunts and hoses looping round the insulators
        m.hose([(X(-.42),s*.30,z+.05),(X(-.52),s*.50,z+.09),(X(-.44),s*.70,ZR+.10),(X(-.05),s*.76,ZR+.05),(X(.45),s*.70,ZR+.07),(X(.60),s*.52,z+.05)],.0145,'rubber',0,7)
        m.hose([(X(.92),s*.22,z+.02),(X(.80),s*.40,z+.13),(X(.60),s*.62,ZR+.19),(X(.62),s*.78,ZR+.08),(X(.86),s*.84,ZR+.045)],.012,'rubber',0,7)
        m.hose([(X(-.60),s*.10,z+.05),(X(-.78),s*.24,ZR+.17),(X(-.86),s*.44,ZR+.10),(X(-.76),s*.66,ZR+.045),(X(-.40),s*.80,ZR+.04)],.018,'rubber',0,8)
        for a in(-.05,.45): m.box((X(a),s*.755,ZR+.02),(.05,.06,.05),'steel',.004)
    m.box((X(.30),0,z+.035),(.32,.30,.09),'panto',.012); m.cyl((X(.30),-.20,z+.075),(X(.30),.20,z+.075),.028,'panto',12)
    for y in(-.20,.20): m.cyl((X(.08),y,z+.05),(X(1.0),y,z+.05),.040,'panto',12); m.tube([(X(.12)+(X(.94)-X(.12))*i/60,y+.050*math.cos(i*1.6),z+.05+.050*math.sin(i*1.6)) for i in range(61)],.008,'steel',4)
    m.box((X(-.40),.0,z+.05),(.26,.16,.10),'steeld',.01)
    for k,y in enumerate((.80,.89)):                          # thick power leads to the car end
        m.tube([(X(-.55),.42+.08*k,ZR+.10),(X(-.20),.56+.08*k,ZR+.17),(X(.10),y-.06,ZR+.16),(X(.35),y,ZR+.03),(X(.60),y,ZR+.02),(sg*9.55,y,ZR+.02),(sg*9.74,y,ZR-.02),(sg*9.81,y,ZR-.14),(sg*9.81,y,2.95)],.032,'rubber',9)
    for x in(.55,1.05,1.75,2.2): m.box((X(x),.845,ZR-.025),(.05,.22,.05),'steeld',.004); m.box((X(x),.845,ZR+.055),(.035,.17,.008),'steel',.002)
    for k in(0,1): m.tube([(X(-.9),-.86-.05*k,ZR+.0),(sg*9.56,-.86-.05*k,ZR+.0),(sg*9.72,-.86-.05*k,ZR-.04),(sg*(9.78+.03*k),-.86-.05*k,ZR-.16),(sg*(9.78+.03*k),-.86-.05*k,3.10)],.014,'galv',7)
    # walkway, HV cabling, arrester, fuse box
    for y in(-.86,.86):
        for k in range(3): m.box((X(0),y+(k-1)*.085,ZR+.012),(2.6,.055,.018),'steeld',.003)
        for x in np.linspace(-1.2,1.2,6): m.box((X(x),y,ZR-.008),(.05,.27,.024),'steeld',.003)
    m.tube([(X(-.62),.30,z+.02),(X(-.95),.32,z+.08),(X(-1.25),.40,ZR+.22),(X(-1.35),.40,ZR+.20)],.014,'copper',7)
    insul(m,X(-1.38),.40,ZR+.0,.20,.055); m.lathe((X(-1.38),.02,ZR),(0,0,1),[(0,0),(.09,0),(.09,.03),(.06,.04)]+[q for i in range(6) for q in((.055,.05+i*.045),(.085,.06+i*.045),(.055,.075+i*.045))]+[(.05,.34),(0,.35)],'insul',16)
    m.tube([(X(-1.38),.02,ZR+.35),(X(-1.38),.2,ZR+.31),(X(-1.38),.40,ZR+.21)],.010,'copper',6)
    m.box((X(-2.31),0,ZR+.015),(1.98,1.50,.11),'ac',.015)
    m.tube([(X(-1.38),.42,ZR+.20),(X(-1.45),.42,ZR+.15),(X(-1.50),.40,ZR+.07)],.014,'copper',6)
    if spare: m.lathe((X(-1.02),-.46,ZR-.005),(0,0,1),[(0,0),(.165,0),(.165,.022),(.148,.026),(.148,.285),(.156,.289),(.156,.318),(.140,.330),(0,.334)],'ac',30); m.box((X(-1.02),-.31,ZR+.16),(.10,.012,.12),'galv',.003)
A1,A2,PZ=1.42,1.70,3.855
def pantoarm():
    """three rigs, each at its own pivot; arms along +X at rest"""
    lo=MB(); lo.cyl((-.02,-.16,0),(-.02,.16,0),.062,'panto',14); lo.tube([(0,0,0),(.30,0,.010),(.7,0,.014),(A1,0,0)],.056,'pantol',14,r2=.036); lo.cyl((.02,0,0),(.24,0,.007),.066,'panto',14); lo.cyl((A1,-.13,0),(A1,.13,0),.042,'panto',12)
    lo.tube([(.05,.10,-.07),(A1-.02,.10,-.055)],.013,'steel',6); lo.box((.16,0,-.06),(.20,.07,.10),'panto',.01)
    up=MB(); up.cyl((0,-.17,0),(0,.17,0),.030,'panto',12)
    up.tube([(-.13,0,0),(0,0,0),(.55,0,.012),(A2-.02,0,0)],[.030,.036,.034,.024],'panto',14); up.cyl((A2,-.05,0),(A2,.05,0),.036,'panto',14)      # one tapered spar
    up.box((-.11,0,-.03),(.07,.05,.09),'panto',.01); up.tube([(-.11,.035,-.06),(A2-.06,.035,-.045)],.0095,'panto',7); up.box((A2-.05,.03,-.02),(.05,.03,.07),'panto',.006)                 # levelling rod
    up.hose([(.02,-.04,.03),(.10,-.075,.09),(-.08,-.08,.10),(-.12,-.05,.0)],.010,'rubber',0,6); up.cyl((A2,-.36,0),(A2,.36,0),.017,'panto',10)
    hd=MB()
    for x in(-.155,.155):
        hd.box((x,0,.085),(.045,1.06,.030),'panto',.004); hd.box((x,0,.107),(.038,1.02,.018),'strip',.003)
        for s in(1,-1): hd.tube([(x,s*.52,.09),(x,s*.66,.075),(x,s*.78,.02),(x,s*.86,-.09)],.013,'panto',7)
    for s in(1,-1):
        hd.box((0,s*.30,.045),(.36,.035,.03),'panto',.005); hd.box((0,s*.30,.0),(.08,.05,.09),'panto',.01); hd.tube([(-.155,s*.86,-.09),(.155,s*.86,-.09)],.010,'panto',6); hd.tube([(-.155,s*.60,.083),(.155,s*.60,.083)],.008,'panto',6); hd.tube([(-.155,s*.74,.044),(.155,s*.74,.044)],.008,'panto',6)
        for x in(-.155,.155): hd.cyl((x,s*.30,.04),(x,s*.30,.078),.022,'steel',10)
    return lo,up,hd
def pantopose(h):
    """height of head pivot above base pivot -> (alpha,beta): lower arm rises toward -X, upper arm back toward +X"""
    lo,hi=0.,math.radians(70)
    f=lambda a:(A1*math.sin(a)+A2*math.sin(math.acos(min(1,(A2-A1+A1*math.cos(a))/A2))))
    for _ in range(50):
        m=(lo+hi)/2
        if f(m)<h: lo=m
        else: hi=m
    return lo,math.acos(min(1,(A2-A1+A1*math.cos(lo))/A2))

# ================= underfloor =================
def ubox(m,x0,x1,s,z0=.30,kind='plain',lab=None,y0=.42,y1=1.27,n=None):
    """equipment case hung on side s"""
    x=(x0+x1)/2; w=x1-x0; y=s*(y0+y1)/2; d=y1-y0; z1=.90; h=z1-z0; zc=(z0+z1)/2; yo=s*y1
    m.box((x,y,zc),(w,d,h),'under',.018)
    for e in(x0+.10,x1-.10):
        m.box((e,y,.94),(.06,d-.04,.10),'under',.004); m.box((e,yo-s*.012,.905),(.085,.014,.085),'under',.003)
        for u in(-.022,.022): m.cyl((e+u,yo-s*.006,.922),(e+u,yo+s*.004,.922),.0085,'galv',6)
    if kind not in('dark',):
        for i in range(1+int(w>.5)+int(w>1.2)): q=x0+w*(.30+.36*i)%max(w-.12,.1); m.hose([(x0+q%w*.8+.06,yo-s*(.16+.05*i),z1-.02),(x0+q%w*.8+.07,yo-s*(.17+.05*i),.930),(x0+q%w*.8+.11,yo-s*(.24+.05*i),.957)],.0115+.003*(i%2),'rubber',0,7)
    def lever(cx,z=None,k=1):                                 # white lever handle on its boss
        z=z or z0+.075; m.cyl((cx,yo+s*.004,z),(cx,yo+s*.030,z),.030,'steeld',12); m.tube([(cx,yo+s*.034,z),(cx+.085*k,yo+s*.034,z-.006)],.0085,'white',6)
    if kind=='bolt':                                          # bolted cover with a braced inspection plate
        m.box((x,yo+s*.006,zc),(w-.03,.016,h-.03),'under',.004); m.box((x-w*.17,yo+s*.018,zc-.02),(w*.42,.012,h*.66),'under',.004)
        for a,b in((-1,1),(1,-1)): m.tube([(x-w*.17-w*.18,yo+s*.024,zc-.02+a*h*.29),(x-w*.17+w*.18,yo+s*.024,zc-.02+b*h*.29)],.008,'under',4)
        for i in range(int(w/.11)):
            for v in(z0+.045,z1-.05): m.cyl((x0+.06+(w-.12)*i/(int(w/.11)-1),yo+s*.012,v),(x0+.06+(w-.12)*i/(int(w/.11)-1),yo+s*.024,v),.0105,'galv',6)
        for i in range(4):
            for u in(x0+.04,x1-.04): m.cyl((u,yo+s*.012,z0+.12+i*(h-.24)/3),(u,yo+s*.024,z0+.12+i*(h-.24)/3),.0105,'galv',6)
        for u in(x-w*.30,x-w*.04): m.box((u,yo+s*.028,z0+.12),(.055,.018,.045),'white',.006)
        for i in range(6): m.box((x+w*.18+i*.05,yo+s*.020,z1-.13),(.035,.010,.016),'white',.002)
    if kind=='pan':                                           # doors with levers and a yellow caution plate
        n=max(1,round(w/.52))
        for i in range(n):
            a=x0+.02+(w-.04)*i/n; b=x0+.02+(w-.04)*(i+1)/n; c=(a+b)/2; m.box((c,yo+s*.006,zc),(b-a-.02,.018,h-.05),'under',.006); lever(a+.07,k=1); lever(b-.07,k=-1)
            for u in(a+.05,b-.05): m.box((u,yo+s*.020,z1-.07),(.05,.016,.03),'steeld',.004)
            decal(m,Side(lambda z:y1,s),'ylab',c,zc+.05,.115,off=-.0165,mir=s>0)
    if kind=='big':                                           # hinged doors, split across the middle, levers along the foot
        n=max(1,round(w/.62)); m.box((x,yo+s*.004,zc+.04),(w-.02,.012,.012),'steeld',.002)
        for i in range(n):
            a=x0+.012+(w-.024)*i/n; b=x0+.012+(w-.024)*(i+1)/n; c=(a+b)/2
            for v0,v1 in((z0+.02,zc+.03),(zc+.05,z1-.02)): m.box((c,yo+s*.006,(v0+v1)/2),(b-a-.014,.016,v1-v0),'under',.005)
            for u in(a+.08,b-.08): lever(u); m.box((u,yo+s*.019,zc+.04),(.035,.016,.060),'galv',.004)
            for u in(a+.06,b-.06): m.cyl((u-.03,yo+s*.020,z1-.035),(u+.03,yo+s*.020,z1-.035),.010,'galv',6)
    if kind=='lite':                                          # light-grey case with the louvred lid
        m.box((x,yo+s*.004,zc),(w+.01,.02,h+.004),'monit',.008); m.box((x,yo-s*.05,z1-.035),(w+.02,.16,.085),'monit',.008)
        for i in range(9): m.box((x-w*.36+w*.72*i/8,yo+s*.034,z1-.045),(.020,.006,.035),'black',.001)
        m.box((x,yo+s*.016,z0+.20),(.10,.006,.075),'white',.002); lever(x0+.09); lever(x1-.09,k=-1)
    if (kind=='plain' and z0<.29 and w>.55) or kind=='door':   # row of doors: bar handles at the split lines, latches along the foot
        n=n or max(1,round(w/.44)); m.box((x,yo+s*.008,z1-.045),(w-.01,.020,.075),'under',.004); m.box((x,yo+s*.004,z0+.018),(w-.01,.012,.030),'under',.003)
        for i in range(n):
            a=x0+.012+(w-.024)*i/n; b=x0+.012+(w-.024)*(i+1)/n; c=(a+b)/2; t=z1-.09; m.box((c,yo+s*.006,(z0+.038+t)/2),(b-a-.012,.016,t-z0-.038),'under',.005)
            for u,k in((a+.055,1),(b-.055,-1)):
                if kind=='door':
                    if (i%2==0)==(k<0): m.hose([(u,yo+s*.012,zc+.105),(u-.012*k,yo+s*.050,zc+.085),(u-.016*k,yo+s*.058,zc+.01),(u-.012*k,yo+s*.050,zc-.065),(u,yo+s*.012,zc-.085)],.0095,'black',0,7)
                else: m.cyl((u,yo+s*.010,zc+.050),(u,yo+s*.034,zc+.050),.0165,'pipe',14); m.cyl((u,yo+s*.034,zc+.050),(u,yo+s*.041,zc+.050),.0095,'galv',6); m.tube([(u,yo+s*.030,zc+.050),(u,yo+s*.033,zc-.020),(u,yo+s*.040,zc-.075)],[.0085,.0085,.0105],'pipe',8); m.box((u,yo+s*.018,zc-.048),(.030,.012,.016),'pipe',.003)
                m.box((u,yo+s*.020,z0+.044),(.050,.012,.034),'pipe',.003); m.cyl((u-.030,yo+s*.027,z0+.030),(u+.030,yo+s*.027,z0+.030),.0075,'pipe',8); [m.cyl((u+q,yo+s*.024,z0+.052),(u+q,yo+s*.031,z0+.052),.0065,'steeld',6) for q in(-.015,.015)]
            if kind=='door' and i in(1,2): m.box((a+.13,yo+s*.0155,zc+.03),(.075,.004,.095),'white',.001); m.box((a+.13,yo+s*.0180,zc+.052),(.055,.002,.022),'redlens',0)
    elif kind=='plain':
        n=n or max(1,round(w/.62))
        for i in range(n):
            a=x0+.03+(w-.06)*i/n; b=x0+.03+(w-.06)*(i+1)/n; c=(a+b)/2
            m.box((c,yo+s*.006,zc),(b-a-.024,.016,h-.07),'under',.006)
            m.box((c,yo+s*.019,zc+h*.30),(.09,.014,.030),'steeld',.004)
            for u in(a+.045,b-.045):
                for v in(z0+.075,z1-.075): m.cyl((u,yo+s*.012,v),(u,yo+s*.022,v),.011,'steeld',6)
    if kind=='fin':
        n=int((w-.16)/.022); m.box((x,yo+s*.004,zc),(w-.12,.01,h-.12),'black',.002)
        for i in range(n): m.box((x0+.08+(w-.16)*(i+.5)/n,yo+s*.045,zc),(.006,.085,h-.13),'alu',.001)
        for v in(z0+.05,z1-.05): m.box((x,yo+s*.05,v),(w-.08,.11,.022),'under',.004)
    if kind=='dark': m.box((x,yo+s*.004,zc),(w-.04,.010,h-.05),'black',.002)
    if kind=='grid':                                          # mesh cage in front of the cooler, standing out almost to the side of the body
        yf=y1+.155; zt,zb=.872,z0+.020; m.box((x,yo+s*.003,zc),(w-.10,.010,h-.10),'black',.002); n=int((w-.16)/.020); F=lambda y_,z:(s*y_,z)
        for i in range(n): m.box((x0+.08+(w-.16)*(i+.5)/n,yo+s*.018,zc),(.004,.030,h-.20),'alu',.001)
        pr=[(y1,zt),(yf,zt),(yf,zb+.13),(yf-.075,zb),(y1,zb)]
        for e in(-1,1):                                       # sides
            X=x+e*(w/2-.012); q=[(X,s*a,b) for a,b in pr]; q=q if (e>0)==(s>0) else q[::-1]; m.part(); m.f(q,'mesh'); m.f([(p[0]-e*.004,p[1],p[2]) for p in q[::-1]],'mesh')
            for (a,b),(c_,d_) in zip(pr,pr[1:]): m.tube([(X,s*a,b),(X,s*c_,d_)],.0085,'alu',6)
        for a,b in((zb+.13,zt-.125),(zt-.105,zt)):            # front: louvred panel, closed strip above
            m.box((x,s*(yf-.002),(a+b)/2),(w-.024,.004,b-a),'mesh' if b<zt-.01 else 'alu',0)
        m.box((x,s*(yf-.0375),zb+.065),(w-.024,.004,.004),'alu',0); q=[(x-w/2+.012,s*(yf-.075),zb),(x+w/2-.012,s*(yf-.075),zb),(x+w/2-.012,s*yf,zb+.13),(x-w/2+.012,s*yf,zb+.13)]; m.part(); m.f(q if s>0 else q[::-1],'mesh'); m.part(); m.f([(p[0],p[1]-s*.004,p[2]+.002) for p in (q[::-1] if s>0 else q)],'mesh')
        for z in(zt,zt-.115,zb+.13): m.box((x,s*(yf+.003),z),(w-.010,.016,.022),'alu',.003)
        for e in(-1,1): m.box((x+e*(w/2-.014),s*(yf+.003),(zb+.13+zt)/2),(.024,.016,zt-zb-.13),'alu',.003); m.box((x+e*w*.27,s*(yf+.004),(zb+.13+zt)/2-.05),(.016,.012,zt-zb-.27),'alu',.003); m.tube([(x+e*w*.36,s*(yf+.004),zc+.13),(x+e*w*.36,s*(yf+.030),zc+.12),(x+e*w*.36,s*(yf+.030),zc-.03),(x+e*w*.36,s*(yf+.004),zc-.04)],.0065,'alu',6)
        for i in range(9): m.box((x,s*(yf+.003),zb+.19+i*.028),(w*.50,.010,.005),'alu',.001)
        for e in(-1,1): m.box((x+e*(w/2-.04),s*(y1+.075),z1-.012),(.040,.15,.012),'alu',.002)
    if kind=='louv':
        n=int((h-.12)/.034); m.box((x,yo+s*.003,zc),(w-.10,.01,h-.10),'black',.002)
        for i in range(n): 
            z=z0+.07+i*.034; m.part(); q=[V((x0+.05,yo+s*.004,z+.026)),V((x1-.05,yo+s*.004,z+.026)),V((x1-.05,yo+s*.028,z)),V((x0+.05,yo+s*.028,z))]
            if s<0:q.reverse()
            q.reverse(); m.f(q,'under'); m.f(q[::-1],'under')
        for e in np.linspace(x0+.05,x1-.05,max(2,round(w/.5)+1)): m.box((e,yo+s*.016,zc),(.022,.032,h-.08),'under',.003)
    if lab:
        S=Side(lambda z:y1,s); decal(m,S,lab,x,zc+.02 if kind!='fin' else z0-.0,.042,off=-.032 if kind!='fin' else -.10,mir=s>0)
def tank(m,x,L,y,z,r):
    m.lathe((x-L/2,y,z),(1,0,0),[(0,0),(r*.55,.02),(r*.88,.07),(r,.13),(r,L-.13),(r*.88,L-.07),(r*.55,L-.02),(0,L)],'under',18)
    for e in(-L*.28,L*.28): m.lathe((x+e-.02,y,z),(1,0,0),[(r+.006,0),(r+.006,.04)],'steeld',18); m.box((x+e,y,z+r+(.93-z-r)/2),(.05,.06,.93-z-r),'under',.004)
    m.cyl((x-L/2-.03,y,z),(x-L/2+.03,y,z),.03,'steeld',8)
def hexbox(m,x0,x1,s,z0=.28,y0=.38,y1=1.24,mx=.5):
    """tapered blower case with a meshed inspection face (mx: mesh position along the case)"""
    m.prism([(x0,.92),(x0,.60),(x0+.20,z0),(x1-.20,z0),(x1,.60),(x1,.92)],'xz',min(s*y0,s*y1),max(s*y0,s*y1),'under',.012); w=x1-x0; c=x0+w*mx; yo=s*y1
    m.box((c,yo+s*.030,.60),(.62,.07,.62),'under',.012); m.box((c,yo+s*.066,.63),(.40,.006,.40),'mesh',.002)
    for i in range(9): m.box((c-.18+i*.045,yo+s*.070,.63),(.006,.005,.40),'castr',0)
    for i in range(9): m.box((c,yo+s*.071,.45+i*.045),(.40,.005,.006),'castr',0)
    for u in(-.26,.26):
        for v in(.34,.60,.86): m.cyl((c+u,yo+s*.064,v),(c+u,yo+s*.074,v),.010,'galv',6)
    m.box((c+.12,yo+s*.066,.36),(.11,.006,.05),'white',.002)
def coils(m,x0,x1,s):
    """stack of ribbed insulators in an open frame"""
    c=(x0+x1)/2; y=s*1.08
    for e in(x0,x1): m.box((e,y,.64),(.035,.05,.56),'under',.004)
    for i in range(6): m.lathe((c-.10,y,.42+i*.072),(1,0,0),[(0,0),(.030,0),(.052,.05),(.052,.15),(.030,.20),(0,.20)],'castr',12)
def underfloor(kind):
    m=MB(); B=lambda *a,**k: ubox(m,*a,**k)
    for y,r,z in((.30,.022,.90),(.24,.016,.90),(-.30,.026,.90),(-.22,.014,.88),(.16,.012,.89)): m.tube([(-9.2,y,z),(9.2,y,z)],r,'pipe',6)
    for x in np.arange(-9,9.1,.75): m.box((x,0,.915),(.04,.74,.03),'under',.003)
    if kind=='M':                                 # traction inverter car
        B(4.42,5.10,1,.55,'dark'); B(3.10,3.93,1,.30,'pan'); B(2.42,2.86,1,.30,'pan'); B(1.98,2.40,1,.30,'pan'); m.tube([(2.95,1.1,.80),(2.98,1.22,.70),(3.03,1.12,.55)],.024,'rubber',7)
        B(1.00,1.66,1,.40,'lite'); B(.02,.68,1,.40,'lite'); hexbox(m,-1.78,-.42,1,mx=.42); tank(m,-2.52,.92,1.0,.68,.165); B(-3.86,-3.34,1,.30,'pan'); coils(m,-4.30,-3.96,1); B(-5.35,-4.55,1,.45,'dark'); m.cyl((-4.95,1.1,.62),(-4.95,1.30,.62),.075,'under',18); B(-8.85,-8.42,1,.52,'plain',lab='l9')
        B(-4.52,-3.93,-1,.265,'plain'); B(-3.92,-2.62,-1,.265,'plain',n=3); B(-2.05,-1.75,-1,.50,'plain'); B(-1.40,-.66,-1,.46,'dark',y0=.3,y1=.95); B(-.58,-.19,-1,.265,'plain'); B(-.17,.44,-1,.265,'grid'); B(.47,1.12,-1,.265,'plain',lab='l1'); B(1.44,2.36,-1,.265,'plain',lab='l10'); B(-9.35,-8.90,-1,.52,'plain')
        for x in(-2.50,-2.18): m.box((x,-1.18,.80),(.035,.05,.24),'under',.004)
        for z in(.70,.80,.90): m.box((-2.34,-1.18,z),(.34,.05,.03),'under',.004)
        tank(m,4.0,1.3,-.62,.62,.17)
    elif kind=="M'":                              # compressor / battery car
        B(4.80,5.25,1,.36,'plain',y0=.8); B(2.30,3.78,1,.28,'bolt'); B(.45,1.72,1,.42,'dark'); m.box((1.2,1.29,.62),(.30,.03,.22),'under',.006); hexbox(m,-1.66,-.50,1,mx=.34); tank(m,-2.46,.92,1.0,.66,.17)
        B(-3.92,-3.22,1,.30,'pan'); coils(m,-4.36,-4.04,1); B(-5.12,-4.50,1,.42,'dark'); m.cyl((-4.82,1.1,.62),(-4.82,1.32,.62),.085,'under',18)
        B(-4.56,-2.81,-1,.265,'plain',n=4); B(-2.10,-1.80,-1,.50,'plain'); B(-.54,-.17,-1,.265,'plain'); B(-.17,.41,-1,.265,'grid'); B(.42,1.04,-1,.265,'plain',lab='l1'); B(1.55,2.15,-1,.55,'dark'); tank(m,2.85,1.35,-.95,.60,.22); B(3.65,4.65,-1,.42,'louv',lab='l4')
    elif kind=='Tc':
        B(4.80,5.42,1,.46,'dark'); B(4.26,4.78,1,.36,'plain',lab='wlab'); m.box((4.10,1.27,.56),(.30,.02,.62),'monit',.004); [m.box((4.10+(-.08 if i%2 else .06),1.284,.34+i*.085),(.10,.012,.05),'steeld',.004) for i in range(6)]; B(3.40,3.94,1,.36,'dark')
        B(-1.70,2.99,1,.265,'big',lab='l3'); decal(m,Side(lambda z:1.27,1),'ylab',-.15,.66,.10,off=-.018,mir=True); decal(m,Side(lambda z:1.27,1),'ylab',-.52,.66,.10,off=-.018,mir=True); B(-3.05,-2.10,1,.45,'dark'); B(-4.70,-3.12,1,.34,'plain')
        B(-5.12,-4.73,-1,.32,'dark'); B(-4.71,-3.90,-1,.32,'plain'); B(-3.32,-2.57,-1,.30,'plain'); B(-2.25,-1.18,-1,.265,'plain'); B(-1.17,.05,-1,.265,'plain',lab='l3'); B(.60,1.73,-1,.265,'plain',lab='l5'); B(1.75,3.20,-1,.265,'plain'); B(3.24,3.75,-1,.45,'dark'); B(3.80,4.70,-1,.55,'plain')
    elif kind=='Tm':                              # trailer with track-monitoring kit (car 4)
        B(-3.6,-2.2,1,.40,'door',lab='l6'); tank(m,-1.05,1.6,.98,.64,.19); B(1.24,1.80,1,.265,'plain')
        m.box((2.84,.90,.60),(.92,.72,.58),'monit',.014); m.box((2.84,1.275,.575),(.88,.03,.40),'monit',.006); m.box((2.84,1.27,.875),(.94,.06,.03),'monit',.004)          # track monitoring unit: light grey case
        for e in(-.22,.22):
            m.box((2.84+e,1.285,.80),(.36,.03,.11),'monit',.006); m.box((2.84+e,1.302,.80),(.30,.006,.018),'black',.001); m.box((2.84+e,1.300,.66),(.045,.03,.13),'monit',.004); m.box((2.84+e,1.300,.50),(.045,.03,.13),'monit',.004); m.cyl((2.84+e*1.6,1.288,.385),(2.84+e*1.6,1.312,.385),.035,'steeld',12); m.tube([(2.84+e*1.6,1.318,.385),(2.84+e*1.15,1.318,.375)],.011,'white',7)
        m.box((3.76,.98,.64),(.40,.44,.40),'monit',.012); m.box((3.76,1.205,.64),(.34,.014,.33),'monit',.005); m.box((3.76,.98,.88),(.46,.46,.05),'steeld',.006)
        m.box((4.60,1.0,.80),(.24,.10,.20),'monit',.006); m.box((4.60,1.0,.60),(.30,.28,.20),'black',.010); m.cyl((4.60,1.0,.50),(4.60,1.0,.36),.115,'white',22); m.cyl((4.60,1.0,.36),(4.60,1.0,.355),.09,'glassk',22); B(-1.0,.40,-1,.36,'door',n=4); tank(m,2.9,1.6,-.98,.64,.19); m.box((3.0,0,.42),(.7,1.9,.26),'under',.02)
        for y in(-.56,.56): m.cyl((3.0,y,.29),(3.0,y,.25),.09,'glassk',16)
    elif kind=='T7':                              # trailer with the auxiliary supply (car 7)
        B(4.78,5.12,1,.40,'plain',lab='wlab'); [m.box((x,1.12,.80),(.05,.06,.18),'under',.004) for x in(2.9,3.3,3.7)]; m.tube([(2.75,1.12,.72),(3.85,1.12,.72)],.020,'pipe',7); m.tube([(2.85,1.16,.66),(3.55,1.16,.66),(3.60,1.16,.80)],.014,'pipe',6)
        B(1.58,2.70,1,.30,'plain',lab='l4'); lv=B; B(-.12,1.55,1,.30,'dark')
        for k in range(3): m.box((.94-k*.40,1.285,.62),(.36,.03,.44),'galv',.008); [m.box((.94-k*.40,1.302,.45+i*.036),(.30,.006,.012),'black',.001) for i in range(10)]
        B(-1.14,-.15,1,.28,'pan'); decal(m,Side(lambda z:1.27,1),'siv',-.75,.42,.05,off=-.018,mir=True)
        for x in(-1.60,-3.28): m.box((x,1.12,.72),(.05,.06,.40),'under',.005)
        m.box((-2.44,1.12,.52),(1.72,.06,.05),'galv',.006); m.box((-2.62,1.06,.70),(.80,.36,.30),'monit',.012); m.box((-2.62,1.245,.70),(.74,.012,.24),'monit',.004); B(-3.50,-3.12,1,.36,'dark',y0=.8)
        B(-4.53,-2.62,-1,.265,'plain',n=3); m.cyl((-1.92,-1.08,.86),(-1.92,-1.08,.36),.15,'under',18); tank(m,-.30,.92,-1.0,.62,.20); B(2.50,3.40,-1,.62,'plain'); B(4.25,4.80,-1,.42,'plain')
    else:                                         # car 10: ex-E231 trailer
        B(4.76,5.24,1,.22,'plain',lab='wlab',y0=.75); m.tube([(5.35,1.15,.86),(5.6,1.12,.78),(4.4,1.12,.80)],.014,'pipe',6); tank(m,.30,1.24,1.0,.64,.20); B(-1.00,-.36,1,.42,'dark'); B(-2.62,-1.42,1,.42,'dark'); B(-3.36,-2.88,1,.30,'plain'); B(-3.92,-3.42,1,.36,'plain')
        B(-4.53,-2.62,-1,.265,'plain',n=3); m.cyl((-1.92,-1.08,.86),(-1.92,-1.08,.36),.15,'under',18); tank(m,-.30,.92,-1.0,.62,.20); B(2.50,3.40,-1,.62,'plain'); B(4.25,4.80,-1,.42,'plain')
    for s in(1,-1):                                # cable drops and cocks
        for x in(-4.95,4.95): m.box((x,s*1.12,.86),(.14,.12,.16),'under',.01); m.tube([(x,s*1.10,.80),(x+.1*np.sign(x),s*1.0,.68),(x+.5*np.sign(x),s*.86,.62)],.018,'rubber',7)
    return m

# ================= bogie =================
def wheelset(motor):
    m=MB(); r=.43; g=1.067
    m.cyl((0,-.98,0),(0,.98,0),.072,'cast',16)
    for s in(1,-1):
        y=s*(g/2+.0); T=lambda q:[(a,b) for a,b in q]
        pr=[(.10,-.055),(.11,-.050),(.33,-.018),(.365,-.030),(.372,-.030),(.455,-.020),(.459,-.008),(.448,.003),(.4335,.012),(.4305,.030),(.4285,.070),(.425,.095),(.420,.102),(.365,.102),(.350,.060),(.33,.046),(.13,.075),(.125,.095),(.075,.100)]
        mt=['cast']*7+['tread']*5+['castr']*6
        m.lathe((0,y,0),(0,s,0),pr,mt,40)
        m.lathe((0,y,0),(0,s,0),[(.36,.104),(.352,.104)],'castr',40)
        for k in range(12): a=k*math.pi/6; 
        if not motor: m.lathe((0,s*.33,0),(0,s,0),[(.10,-.055),(.355,-.055),(.355,-.008),(.12,-.008),(.12,.008),(.355,.008),(.355,.055),(.10,.055)],'disc',32)
    if motor: m.lathe((0,-.30,0),(0,1,0),[(.075,-.11),(.20,-.11),(.255,-.08),(.255,.08),(.20,.11),(.075,.11)],'cast',28)
    return m
def bogie(motor,lead=False):
    """DT80 (motor) / TR264: fish-belly side frame, spring housings over the axle boxes, axle-beam guidance"""
    m=MB(); wb=1.05; ya=.835; yo=ya+.10
    def sm(p,n=5):                                            # round a polyline (Catmull-Rom)
        r=[]
        for i in range(len(p)-1):
            p0,p1,p2,p3=[V((*p[max(0,min(len(p)-1,k))],0)) for k in(i-1,i,i+1,i+2)]
            for t in [j/n for j in range(n)]: q=.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3); r.append((q.x,q.y))
        return r+[tuple(p[-1])]
    up=sm([(-.95,.865),(-.72,.862),(-.52,.825),(-.30,.752),(-.16,.728),(0,.725),(.16,.728),(.30,.752),(.52,.825),(.72,.862),(.95,.865)]); lo=sm([(.95,.64),(.80,.632),(.64,.592),(.52,.525),(.38,.462),(.20,.418),(0,.408),(-.20,.418),(-.38,.462),(-.52,.525),(-.64,.592),(-.80,.632),(-.95,.64)])
    for s in(1,-1):
        Y=lambda d:s*(yo+d); m.prism(up+lo,'xz',s*(ya-.10),s*yo,'bog',.012); belly=[(x,z-.012) for x,z in lo]+[(x,z+.010) for x,z in lo[::-1]]; m.prism(belly,'xz',s*(ya-.115),s*(yo+.014),'bog',0)
        for e in(1,-1):
            x=e*wb; h=[(x-.175,.605),(x+.175,.605),(x+.175,.885),(x+.150,.905),(x-.150,.905),(x-.175,.885)]
            m.prism(h,'xz',s*(ya-.14),s*(yo+.045),'bog',.022); m.box((x,Y(.047),.755),(.29,.010,.24),'bog',.008); m.box((x+.0,Y(.062),.775),(.050,.034,.135),'bog',.008); m.box((x+.030,Y(.066),.775),(.030,.030,.080),'bog',.005)      # spring housing with lifting lug
            for z0,z1,r in((.588,.606,.125),(.570,.586,.118),(.552,.568,.125)): m.cyl((x,s*ya,z0),(x,s*ya,z1),r,'bog' if r>.12 else 'rubber',24)
            m.lathe((x,s*(ya-.13),.43),(0,s,0),[(0,0),(.135,0),(.142,.01),(.142,.235),(.130,.250),(.112,.252),(.108,.266),(.100,.270),(.092,.270),(.088,.300),(.080,.306),(0,.306)],'bog',32)         # axle box and end cap
            for k in range(3): c=math.radians(90+120*k); m.cyl((x+.052*math.cos(c),Y(.074),.43+.052*math.sin(c)),(x+.052*math.cos(c),Y(.092),.43+.052*math.sin(c)),.013,'steeld',6)
            m.box((x+.022,Y(.077),.425),(.018,.003,.036),'white',.001); m.box((x,Y(.076),.43),(.05,.006,.012),'black',.001)
            arm=[(x-e*.10,.532),(x-e*.20,.500),(x-e*.34,.487),(x-e*.50,.487),(x-e*.50,.372),(x-e*.34,.375),(x-e*.20,.352),(x-e*.08,.318)]; m.prism(arm,'xz',s*(ya-.045),s*(ya+.045),'bog',.014)     # axle beam
            px=e*.52; m.lathe((px,s*(ya-.09),.430),(0,s,0),[(0,0),(.076,0),(.080,.01),(.080,.175),(.070,.182),(0,.182)],'bog',22); m.box((px,Y(.0),.475),(.060,.030,.055),'black',.008)
            m.prism([(px-e*.17,.585),(px+e*.10,.600),(px+e*.10,.470),(px+e*.04,.400),(px-e*.06,.400),(px-e*.15,.470)],'xz',s*(ya+.050),s*(yo+.004),'bog',.010)
            xl=e*(wb+.235); m.box((e*(wb+.175),s*(ya+.02),.80),(.12,.03,.17),'bog',.006); m.box((xl,Y(.010),.575),(.052,.024,.53),'bog',.008)            # wheelset retaining link
            for z in(.80,.725): m.cyl((xl,Y(.018),z),(xl,Y(.040),z),.018,'steeld',6)
            m.cyl((xl,Y(-.10),.325),(xl,Y(.030),.325),.024,'bog',14); m.cyl((xl,Y(.028),.325),(xl,Y(.046),.325),.018,'steeld',6); m.tube([(xl,s*(ya-.02),.325),(x+e*.10,s*(ya-.02),.375)],.022,'bog',8)
            m.prism([(x+e*a,z) for a,z in((.075,.535),(.128,.535),(.250,.372),(.238,.292),(.130,.288),(.095,.36))],'xz',Y(.060),Y(.072),'bog',.003); m.box((x+e*.150,Y(.088),.475),(.062,.034,.072),'bogl',.006); m.tube([(x+e*.150,Y(.090),.44),(x+e*.155,Y(.100),.385),(x+e*.185,Y(.100),.352),(x+e*.225,Y(.085),.350)],.010,'castl',7)
            m.hose([(x+e*.225,Y(.075),.345),(x+e*.262,Y(.080),.270),(x+e*.335,Y(.080),.218),(x+e*.425,Y(.080),.262),(x+e*.480,Y(.075),.390),(x+e*.480,Y(.060),.600),(x+e*.448,Y(.045),.800),(x+e*.405,Y(.030),.935)],.0145,'hose',0,8)
            m.box((e*(wb-.60),s*.60,.50),(.20,.20,.22),'cast',.03); m.box((e*(wb-.465),s*.585,.43),(.055,.09,.30),'brake',.012)
        # centre casting: two round bosses and the square cover
        m.prism([(-.315,.500),(-.265,.462),(.265,.462),(.315,.500),(.330,.60),(.290,.690),(.262,.712),(-.262,.712),(-.290,.690),(-.330,.60)],'xz',s*(yo-.01),s*(yo+.060),'bogl',.018)
        for e in(1,-1): m.lathe((e*.225,Y(.055),.580),(0,s,0),[(0,0),(.105,0),(.105,.012),(.096,.022),(.088,.022),(.082,.014),(0,.014)],'bogl',30)
        m.box((0,Y(.068),.590),(.205,.030,.150),'bogl',.010); m.lathe((0,Y(.083),.590),(0,s,0),[(.048,-.012),(.048,.003),(.040,.004),(.036,-.006),(0,-.006)],'bogl',22)
        for a in(-.078,.078):
            for c in(-.052,.052): m.cyl((a,Y(.082),.59+c),(a,Y(.089),.59+c),.011,'steel',8)
        m.box((0,Y(.066),.735),(.036,.010,.13),'bogl',.002); m.cyl((0,s*ya,.392),(0,s*ya,.41),.032,'bogl',14); m.cyl((0,s*ya,.372),(0,s*ya,.392),.016,'steel',6)
        # height-valve channel and rod
        xb=s*.585
        for e in(-1,1): m.box((xb+e*.070,Y(.055),.47),(.010,.085,.36),'bog',.003)
        m.box((xb,Y(.018),.49),(.145,.010,.32),'bog',.003); m.cyl((xb,Y(.065),.335),(xb,Y(.065),.985),.009,'steeld',8); m.cyl((xb,Y(.065),.31),(xb,Y(.065),.36),.017,'steel',10); m.cyl((xb,Y(.065),.93),(xb,Y(.065),.965),.015,'steel',10)
        for z in(.625,.565): m.cyl((xb-.02,Y(.022),z),(xb-.02,Y(.040),z),.013,'yellow',6)
        sx=-s*.44; m.box((sx,Y(.003),.675),(.132,.006,.082),'steel',.001); decal(m,Side(lambda z:yo+.008,s),'dt80' if motor else 'tr264',sx,.675,.072,mir=s>0)
        # air spring
        m.cyl((0,s*ya,.715),(0,s*ya,.735),.205,'bogl',30); m.cyl((0,s*ya,.735),(0,s*ya,.790),.165,'rubber',28); m.lathe((0,s*ya,.785),(0,0,1),[(.17,0),(.27,.004),(.325,.026),(.350,.062),(.345,.098),(.315,.128),(.27,.140),(.20,.142)],'rubber',36)
        for r,z in((.3515,.838),(.349,.862),(.338,.892)): m.tube([(r*math.cos(c),s*ya+r*math.sin(c),z) for c in np.linspace(0,2*math.pi,37)[:-1]],.0022,'black',4,closed=True)
        m.cyl((0,s*ya,.925),(0,s*ya,.962),.345,'glassk',34); m.box((0,s*ya,.972),(.80,.62,.03),'under',.01)
        m.tube([(-.95,s*(ya-.02),.885),(-.7,s*(ya-.02),.890),(-.44,s*(ya-.02),.80),(-.36,s*(ya-.05),.78)],.011,'pipe',6)
    for x in(-.20,.20): m.cyl((x,-.86,.54),(x,.86,.54),.085,'bog',16)
    m.box((0,0,.55),(.56,.70,.16),'bog',.02); m.cyl((0,0,.60),(0,0,.98),.10,'cast',16); m.tube([(-.36,.16,.52),(.34,.16,.50)],.035,'bog',10)
    if motor:
        for e in(1,-1):
            x=e*.50; m.lathe((x,-.10,.49),(0,1,0),[(0,-.10),(.20,-.10),(.235,-.07),(.235,.38),(.20,.42),(0,.42)],'cast',24)
            for k in range(14): a=k*2*math.pi/14; m.box((x+.238*math.cos(a),.05,.49+.238*math.sin(a)),(.018,.36,.018),'cast',.003)
            m.lathe((e*.78,-.30,.45),(0,1,0),[(0,-.12),(.24,-.12),(.26,-.09),(.26,.09),(.24,.12),(0,.12)],'cast',22)
    if lead:
        x=1.60; m.box((1.30,0,.66),(.10,1.80,.10),'bog',.01)
        for s in(1,-1): m.box((1.20,s*ya,.66),(.38,.12,.09),'bog',.01); m.prism([(s*.42,.10),(s*.70,.10),(s*.72,.36),(s*.62,.64),(s*.50,.64)],'yz',x-.09,x-.07,'bog',.003); m.box((1.42,s*.56,.62),(.24,.10,.06),'bog',.006)
        m.box((1.45,0,.30),(.22,.50,.08),'cast',.015); m.box((1.38,0,.48),(.05,.30,.32),'bog',.006)
    else:
        for s in(1,-1): m.box((1.38,s*.56,.40),(.03,.10,.44),'bog',.004)
    return m
def gangway():
    """full gap between two cars, centred on x=0 (cars end at +-.25)"""
    m=MB(); n=9; P=lambda y,z,r: rrect(-y,y,FLOOR-.10,z,r,4)
    for i in range(n):
        x0=-.25+.5*i/n;x1=-.25+.5*(i+1)/n;xm=(x0+x1)/2; A=P(.52,3.12,.09);B=P(.60,3.20,.12); m.part()
        for a,b,x,xx in((A,B,x0,xm),(B,A,xm,x1)):
            for k in range(len(a)):
                j=(k+1)%len(a); q=[V((x,*a[k])),V((x,*a[j])),V((xx,*b[j])),V((xx,*b[k]))]; c=V((x,0,2.1)); m.out(q,'hood',c); 
        A2_=P(.50,3.10,.08); 
    for x in(-.24,.24): 
        m.part(); A=P(.62,3.22,.12);B=P(.49,3.09,.08)
        for k in range(len(A)): j=(k+1)%len(A); q=[(x,*A[k]),(x,*A[j]),(x,*B[j]),(x,*B[k])]; m.f(q,'steeld'); m.f(q[::-1],'steeld')
    m.box((0,0,FLOOR-.01),(.5,.86,.02),'steeld',.003)
    m.cyl((-1.1,0,.80),(1.1,0,.80),.075,'cast',14); m.box((0,0,.80),(.24,.30,.26),'cast',.03)
    for y,r in((.42,.030),(-.42,.026)): m.tube([(-.55+1.1*i/12,y,.80-.17*math.sin(math.pi*i/12)) for i in range(13)],r,'rubber',8)
    return m

# ================= track =================
def rail(m,L,y,z=0,x0=0):
    h=[(-.0325,0),(-.0255,-.006) if False else (-.0325,-.010),(-.031,-.040),(-.0085,-.050),(-.0085,-.135),(-.0725,-.160),(-.0725,-.174),(.0725,-.174),(.0725,-.160),(.0085,-.135),(.0085,-.050),(.031,-.040),(.0325,-.010),(.0325,0)]
    m.part(); h=[(-.024,.0)]+[(-.0325,-.006)]+h[2:-2]+[(.0325,-.006),(.024,.0)]
    for i in range(len(h)):
        a,b=h[i-1],h[i]; mt='railtop' if (i==0 or a[1]>-.007 and b[1]>-.007) else 'railside'
        m.f([(x0,y+a[0],z+a[1]),(x0+L,y+a[0],z+a[1]),(x0+L,y+b[0],z+b[1]),(x0,y+b[0],z+b[1])][::-1],mt)
def sleeper(m,x,z=-.174):
    s=[(-1.0,0),(-.72,0),(-.42,0),(-.30,-.02),(.30,-.02),(.42,0),(.72,0),(1.0,0),(1.0,-.17),(-1.0,-.17)]
    m.prism([(a*1.0,b+z) for a,b in s],'yz',x-.115,x+.115,'conc',.018)
    for y in(-.566,.566):
        m.box((x,y,z+.004),(.17,.18,.010),'rubber',.002)
        for e in(1,-1): m.box((x,y+e*.115,z+.020),(.10,.075,.034),'steeld',.006); m.cyl((x,y+e*.125,z+.03),(x,y+e*.125,z+.066),.013,'rust',6); m.box((x,y+e*.075,z+.028),(.07,.07,.010),'rust',.003)
def mast(m):
    """portal-less catenary mast, bracket reaching y=0; origin at track centre"""
    y=-3.1
    m.lathe((0,y,-.45),(0,0,1),[(0,0),(.30,0),(.30,.30),(0,.30)],'conc',20); m.lathe((0,y,-.2),(0,0,1),[(.17,0),(.13,8.4),(0,8.42)],'conc',24)
    for z in(5.45,6.75): m.lathe((0,y,z-.04),(0,0,1),[(.172,0),(.172,.08)],'steeld',20)
    m.tube([(0,y+.15,6.75),(0,-.15,6.45)],.03,'galv',8); m.tube([(0,y+.15,5.45),(0,-.55,6.50)],.026,'galv',8); m.tube([(0,y+.15,5.50),(0,.45,5.42)],.020,'galv',8)
    for z,e in((6.75,-.012),(5.45,.03)): m.lathe((0,y+.18,z),(0,1,e),[q for i in range(5) for q in((.022,i*.055),(.06,i*.055+.012),(.022,i*.055+.03))]+[(.022,.30)],'insul',12)
    m.tube([(0,.45,5.42),(0,.40,5.10),(0,.10,5.025)],.011,'galv',6)
    m.box((0,y+.0,7.6),(.10,1.4,.10),'galv',.01)
    for e in(-.55,.55): m.lathe((0,y+e,7.65),(0,0,1),[q for i in range(4) for q in((.03,i*.05),(.075,i*.05+.012),(.03,i*.05+.03))]+[(.03,.22),(0,.22)],'insul',12)
def wires(m,L,y=0):
    m.tube([(0,y,5.012),(L,y,5.012)],.0085,'copper',6)
    n=int(L/5)
    for a in range(0,int(L),50):
        pts=[(a+50*i/16,y,6.42-.62*4*(i/16)*(1-i/16)) for i in range(17)]; m.tube(pts,.010,'copper',6)
        for i in range(1,10): t=i/10; m.tube([(a+50*t,y,6.42-.62*4*t*(1-t)),(a+50*t,y,5.02)],.004,'copper',4)
    for e in(-3.65,-2.55): m.tube([(0,y+e,7.92),(L,y+e,7.92)],.012,'copper',6)
