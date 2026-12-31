"""Ground floor of the building on the other side of the lane: department-store fronts, all invented. Frame as in shopkit: x along the front, the street at -y, the building's wall is y = 0, floor at ZF."""
from shopkit import *
ZB=4.30; BRZ=mt('paint',(74,66,58),.34,.75); MAR=mt('tile3',(206,196,178),.38); LED=mt('@white',(244,248,255),.4,0,6.,22.); LEDW=mt('@white',(255,236,206),.4,0,6.,22.); FL=mt('tile3',(232,228,220),.22); CEI=mt('paint',(244,244,240),.7); ZS=.15   # threshold slab along the front
def shellwall(s,holes,sign,depth=5.6,canopy=True,sk=None):
    """stone-clad front with openings, canopy with downlights, lit sign, floor, ceiling and side walls of the room behind"""
    H=[rc(a,c,b,d) for a,b,c,d in holes]; s.wall(rc(0,0,P,ZB)-unary_union(H),FR(0),MAR,.51,to=(0,-1,0)); s.wall(rc(0,ZF,P,3.4)-unary_union(H),FR(.14),CEI,1.02,to=(0,1,0))
    for a,b,c,d in holes:
        s.pid+=1
        for q in([(a,0,c),(a,0,d),(a,.14,d),(a,.14,c)],[(b,0,d),(b,0,c),(b,.14,c),(b,.14,d)],[(a,0,d),(b,0,d),(b,.14,d),(a,.14,d)],[(b,0,c),(a,0,c),(a,.14,c),(b,.14,c)]): s.f(q,BRZ)
    s.bx(0,P,-.95,.0,-.05,ZS,mt('tile3',(170,164,154),.6),.004); s.bx(0,P,-.03,.01,0,.30,mt('stone',(150,146,142),.4),.004); s.bx(0,P,-.05,.01,ZB-.10,ZB,BRZ,.004)
    if canopy:
        s.bx(-.0,P,-1.02,.0,3.06,3.24,BRZ,.006); s.bx(0,P,-1.025,-1.015,3.09,3.20,mt('@white',(255,240,214),.4,0,2.6,6.),0); [(s.lathe((x,-.55,3.061),(0,0,-1),[(0,.004),(.055,.004),(.07,.006),(.07,-.01)],[LEDW,WHT,WHT],12),s.lamp((x,-.55,3.0),(1,.92,.80),.5)) for x in np.arange(.85,P,1.7)]
    if sign: x0,x1,z0,z1=sign[1:]; s.bx(x0-.03,x1+.03,-.20,.0,z0-.03,z1+.03,BRZ,.004); s.pic(sign[0],x0,x1,z0,z1,-.204,1.5,2.4,.3)
    s.wall(rc(0,-.02,P,depth),lambda a,b:(a,b,ZF),FL,.51,to=(0,0,1)); s.wall(rc(0,.12,P,depth),lambda a,b:(a,b,3.12),CEI,.68,to=(0,0,-1)); s.wall(rc(0,ZF,P,3.2),FR(depth),CEI,.68,to=(0,-1,0))
    for x,n in((.02,1),(P-.02,-1)): s.wall(rc(.12,ZF,depth,3.2),lambda a,b:(x,a,b),CEI,.68,to=(n,0,0))
    for x in np.arange(1.3,P,1.9):
        for y in np.arange(.9,depth,1.5): s.bx(x-.62,x+.62,y-.11,y+.11,3.085,3.118,WHT,0); s.bx(x-.60,x+.60,y-.09,y+.09,3.080,3.087,LED,0)
def glazing(s,x0,x1,z0,z1,y,n):
    w=(x1-x0)/n; [s.bx(x0+i*w-.022,x0+i*w+.022,y-.03,y+.03,z0,z1,BRZ,.002) for i in range(n+1)]; [s.bx(x0,x1,y-.03,y+.03,z-.025,z+.025,BRZ,.002) for z in(z0+.025,z1-.025)]
    for i in range(n): pane(s,x0+i*w+.022,x0+(i+1)*w-.022,z0+.05,z1-.05,y)
def gondola(s,x,y0,y1,k,h=1.55):
    """free-standing shelf unit, seen from its ends and its long sides"""
    s.bx(x-.36,x+.36,y0,y1,ZF,ZF+.14,DGR,.004); s.bx(x-.02,x+.02,y0,y1,ZF+.1,ZF+h,WHT,.002); s.bx(x-.36,x+.36,y0,y0+.03,ZF+.1,ZF+h,WHT,.003); s.pic(k,x-.33,x+.33,ZF+.2,ZF+h-.04,y0-.004,0,rough=.6)
    L=y1-y0; m=max(1,round(L/1.2))
    for i in range(m):
        a,b=y0+.03+L*i/m,y0+.03+(L-.03)*(i+1)/m
        for e in(-1,1): q=[(x+e*.16,b if e<0 else a,ZF+.18),(x+e*.16,a if e<0 else b,ZF+.18),(x+e*.16,a if e<0 else b,ZF+h-.05),(x+e*.16,b if e<0 else a,ZF+h-.05)]; s.sign(k,*q,0,rough=.6)
        for z in(.18,.62,1.06): [s.bx(x+min(e*.02,e*.34),x+max(e*.02,e*.34),a,b,ZF+z-.02,ZF+z,WHT,0) for e in(-1,1)]
def tv(s,x,y,z,w=1.1,k='w_tv',em=1.6):
    h=w*.58; s.bx(x-w/2,x+w/2,y-.02,y+.02,z,z+h,BLK,.006); u=SIGN[k]; s.sign(k,(x-w/2+.02,y-.0215,z+.02),(x+w/2-.02,y-.0215,z+.02),(x+w/2-.02,y-.0215,z+h-.02),(x-w/2+.02,y-.0215,z+h-.02),em,2.,.2); s.bx(x-.05,x+.05,y-.02,y+.03,z-.10,z+.03,DGR,0); s.bx(x-.20,x+.20,y-.10,y+.10,z-.11,z-.095,DGR,.003)
def camera(s,x,y,z,k=0):
    b=mt('paint',((28,28,30),(200,200,204),(70,40,34))[k%3],.35); s.bx(x-.065,x+.065,y-.03,y+.03,z,z+.085,b,.008); s.bx(x-.022,x+.022,y-.026,y+.02,z+.08,z+.105,b,.006); s.lathe((x,y-.028,z+.042),(0,-1,0),[(.038,0),(.038,.05),(.034,.055),(.026,.055),(.022,.040),(0,.038)],[BLK,BLK,STL,BLK,mt('paint',(30,40,80),.08)],16)
def plinth(s,x,y,h,w=.5,m=None): s.bx(x-w/2,x+w/2,y-w/2,y+w/2,ZF,ZF+h,m or WHT,.006)
def mise_a():
    """three show windows"""
    s=SM(41); W=[(.55,3.45,.55,2.95),(3.75,6.45,.55,2.95),(6.75,9.65,.55,2.95)]; shellwall(s,W,('f_kaden',3.05,7.15,3.32,4.22))
    with s.lay('in'):
        for i,(a,b,c,d) in enumerate(W):
            glazing(s,a,b,c,d,.05,2); s.bx(a,b,.14,1.30,ZF,.55,WHT,.004); s.bx(a,b,1.28,1.34,.5,3.1,mt('paint',((236,234,228),(60,66,80),(120,40,50))[i],.7),0); [s.bx(q-.02,q+.02,.14,1.3,.5,3.1,WHT,0) for q in(a+.02,b-.02)]
        for x,k in((1.25,'w_cam'),(2.75,'w_head')): h=1.75; w=h*SIGN[k][4]; s.bx(x-w/2-.03,x+w/2+.03,1.20,1.28,.92,.92+h+.06,WHT,.004); s.pic(k,x-w/2,x+w/2,.95,.95+h,1.196,1.3,4.)
        for i,x in enumerate((.85,1.30,1.75,2.25,2.70,3.15)): h=.12+.10*(i%3); s.bx(x-.13,x+.13,.42,.68,.55,.55+h,WHT,.004); camera(s,x,.55,.55+h,i)
        tv(s,4.45,.95,.80,1.15); tv(s,5.72,.95,1.45,1.15,'w_watch'); tv(s,5.72,.62,.70,.85,'w_cam'); s.bx(5.2,6.3,.70,1.2,.55,1.34,WHT,.006); s.bx(3.85,5.1,.6,1.25,.55,.69,WHT,.006)
        for x,k in((7.45,'w_watch'),(8.95,'w_tv')): h=1.75; w=h*SIGN[k][4]; s.bx(x-w/2-.03,x+w/2+.03,1.20,1.28,.92,.92+h+.06,WHT,.004); s.pic(k,x-w/2,x+w/2,.95,.95+h,1.196,1.3,4.)
        for i,x in enumerate((7.0,7.5,8.0,8.5,9.0,9.4)):
            h=.16+.08*(i%2); s.cyl((x,.55,.55),(x,.55,.55+h),.075,mt('paint',(40,38,40),.5),14); s.lathe((x,.55,.55+h),(0,0,1),[(.0,0),(.030,0),(.030,.055),(.0,.055)],GND,10); s.lathe((x,.55,.55+h+.075),(0,-1,.35),[(0,-.006),(.024,-.006),(.024,.006),(.020,.008),(0,.007)],[STL,STL,STL,mt('paint',(24,34,70),.1)],16)
    s.pic('sale',.10,.48,1.5,1.69,-.004); s.bx(.09,.49,-.003,.01,1.49,1.70,WHT,0); s.bx(9.72,10.12,-.012,.01,1.18,1.60,BRZ,.002); s.pic('floors',9.73,10.11,1.20,1.58,-.0135,.5)
    return s
def mise_b():
    """entrance with automatic doors, the shop behind"""
    s=SM(42); W=[(.55,2.45,.55,2.95),(2.85,7.35,ZF,2.75),(7.75,9.65,.55,2.95)]; shellwall(s,W,('f_kaden',2.95,7.25,3.32,4.24))
    s.wall(rc(3.0,-1.1,7.2,-.03),lambda a,b:(a,b,ZF+.012),mt('floor',(120,120,124),.95),.45,to=(0,0,1)); s.bx(3.0,7.2,-1.11,-.02,ZF-.02,ZF+.010,DGR,.002)
    with s.lay('in'):
        glazing(s,2.85,3.95,ZF,2.75,.05,1); glazing(s,6.25,7.35,ZF,2.75,.05,1); glazing(s,2.90,4.00,ZF,2.55,.10,1); glazing(s,6.20,7.30,ZF,2.55,.10,1); s.bx(2.85,7.35,.0,.14,2.55,2.75,BRZ,.003); s.bx(5.0,5.2,-.03,.02,2.60,2.70,BLK,.004)
        for a,b,c,d in(W[0],W[2]): glazing(s,a,b,c,d,.05,1); s.bx(a,b,.14,.95,ZF,.55,WHT,.004); s.bx(a,b,.93,.98,.5,3.1,mt('paint',(236,234,228),.7),0)
        for x,k in((1.5,'w_tv'),(8.7,'w_cam')): h=1.9; w=h*SIGN[k][4]; s.bx(x-w/2-.03,x+w/2+.03,.84,.93,.75,.75+h+.06,WHT,.004); s.pic(k,x-w/2,x+w/2,.78,.78+h,.836,1.4,5.)
        [gondola(s,x,2.0,5.0,k) for x,k in((1.5,'goods1'),(3.3,'goods1'),(6.9,'goods3'),(8.7,'goods3'))]; s.pic('goods2',2.2,8.0,1.0,2.75,5.58,1.1,1.6); s.bx(2.15,8.05,5.585,5.60,.95,2.8,BLK,0)
        s.bx(4.3,5.9,3.0,3.8,ZF,ZF+.92,mt('paint',(206,30,38),.5),.01); [camera(s,4.55+.36*i,3.2,ZF+.92,i) for i in range(4)]; s.bx(4.4,5.8,3.5,3.54,ZF+.92,ZF+1.5,WHT,.004); s.pic('sale',4.42,5.78,ZF+.98,ZF+1.48,3.496,0)
        for x in(4.1,6.1): s.bx(x-.12,x+.12,1.5,1.62,2.3,2.75,WHT,.004); s.pic('sale',x-.42,x+.42,2.38,2.80,1.49,.4); s.bx(x-.43,x+.43,1.495,1.51,2.37,2.81,WHT,0); [s.tube([(x+e*.36,1.5,2.8),(x+e*.36,1.5,3.12)],.003,STL,3) for e in(-1,1)]
    s.bx(9.72,10.12,-.012,.01,1.18,1.60,BRZ,.002); s.pic('floors',9.73,10.11,1.20,1.58,-.0135,.5); bin_(s,.32,-.24,ZS,STL,.13,.62)
    return s
def mise_c():
    """chemist, open to the street with bargain racks outside"""
    s=SM(43); shellwall(s,[(.55,6.95,ZF,2.80),(7.35,9.65,.75,2.80)],('f_drug',1.6,6.0,3.30,4.26)); s.bx(.55,6.95,.0,.16,2.62,2.82,WHT,.004); [s.bx(a,b,.12,.18,ZF,2.64,STL,.003) for a,b in((.55,.62),(6.88,6.95))]
    for i,x in enumerate((1.25,2.65,4.9,6.2)):                 # racks on the pavement under the canopy
        s.bx(x-.45,x+.45,-.62,-.12,ZS,ZS+.17,STL,.004); [s.bx(x+e*.44-.012,x+e*.44+.012,-.14,-.11,ZS+.1,ZS+1.55,STL,0) for e in(-1,1)]
        for j in range(3): z=ZS+.42+.38*j; d=.42-.09*j; s.bx(x-.44,x+.44,-.12-d,-.12,z,z+.015,WHT,.002); s.sign('goods3',(x-.43,-.14-d*.62,z+.018),(x+.43,-.14-d*.62,z+.018),(x+.43,-.14-d*.62,z+.30),(x-.43,-.14-d*.62,z+.30),0,rough=.5); s.bx(x-.43,x+.43,-.13-d*.62,-.125,z+.015,z+.295,mt('paint',(214,226,220),.6),0); s.bx(x-.44,x+.44,-.128-d,-.12-d,z-.03,z+.02,mt('paint',(250,214,40),.5),0)
        s.pic('sale',x-.36,x+.36,ZS+1.47,ZS+1.83,-.135,.2); s.bx(x-.45,x+.45,-.13,-.115,ZS+1.42,ZS+1.86,WHT,0)
    with s.lay('in'):
        [gondola(s,x,1.2,4.6,'goods3') for x in(1.4,3.0,5.9,7.4,8.9)]; s.pic('goods3',.3,5.0,1.0,2.7,5.58,.7,.9); s.pic('goods3',5.1,9.9,1.0,2.7,5.58,.7,.9); s.bx(.2,10.,5.585,5.60,.9,2.8,WHT,0); s.bx(3.9,5.2,3.4,4.0,ZF,ZF+.95,WHT,.01); s.bx(4.35,4.75,3.5,3.8,ZF+.95,ZF+1.25,DGR,.01)
        glazing(s,7.35,9.65,.75,2.80,.05,2); s.bx(7.35,9.65,.14,.80,ZF,.75,WHT,.004)
        for x,k in((7.95,'w_head'),(9.05,'w_watch')): h=1.5; w=h*SIGN[k][4]; s.bx(x-w/2-.02,x+w/2+.02,.60,.66,.95,.95+h+.04,WHT,.003); s.pic(k,x-w/2,x+w/2,.97,.97+h,.596,1.2,3.); s.bx(x-.2,x+.2,.55,.75,.75,.97,WHT,.003)
    return s
def mise_d():
    """coffee shop with a counter along the window"""
    s=SM(44); W=[(.55,6.85,.80,2.95),(7.35,9.45,ZF,2.75)]; shellwall(s,W,None); s.bx(2.2,4.6,-.16,.0,3.36,4.20,BLK,.006); s.pic('f_cafe2',2.35,4.45,3.40,4.16,-.164,1.2,2.); lampc=mt('paint',(60,40,28),.5)
    with s.lay('in'):
        glazing(s,.55,6.85,.80,2.95,.05,4); glazing(s,7.35,8.40,ZF,2.75,.05,1); glazing(s,8.40,9.45,ZF,2.75,.05,1); [s.tube([(q,.03,ZF+.85),(q,-.05,ZF+.87),(q,-.05,ZF+1.25),(q,.03,ZF+1.27)],.011,STL,6) for q in(8.385,8.415)]
        s.wall(rc(0,ZF,P,3.2),FR(5.55),mt('woodd',(206,176,150)),.51,to=(0,-1,0)); s.bx(.6,6.8,.20,.62,1.02,1.07,GN,.006); [s.bx(q-.03,q+.03,.3,.55,ZF,1.02,BLK,0) for q in(.9,3.7,6.5)]; [stool(s,1.1+.72*i,.95,ZF,.72,lampc,True) for i in range(8)]; [tableware(s,1.2+.72*i,.40,1.07,i) for i in range(0,8,2)]; [pend(s,1.3+1.05*i,.62,2.18,3.12) for i in range(6)]
        counter(s,2.6,9.3,4.0,4.7,ZF,1.02,GN,WD,.10); s.bx(3.0,3.9,4.3,4.65,ZF+1.02,ZF+1.45,STL,.02); s.bx(3.1,3.8,4.25,4.31,ZF+1.08,ZF+1.20,BLK,.004); s.bx(5.2,6.8,4.05,4.55,ZF+1.02,ZF+1.42,mt('paint',(230,226,214),.2),.006); s.pic('sample',5.25,6.75,ZF+1.05,ZF+1.39,4.045,.9,1.4); [shelf(s,2.7,9.2,5.55,z,30,.22,GND) for z in(1.45,1.90)]; [pend(s,3.2+1.4*i,4.3,2.25,3.12) for i in range(5)]
        [(table(s,x,2.5,ZF,.62,.62,.72,GN,2),chair(s,x,1.95,ZF,pi,GND,GNR),chair(s,x,3.05,ZF,0,GND,GNR)) for x in(1.4,3.2,5.0,6.8)]; s.bx(2.6,9.3,5.45,5.56,2.35,2.95,BLK,.004); s.pic('c_bar',3.0,3.9,2.37,2.93,5.445,.8); s.pic('chalkp',4.4,6.0,2.37,2.93,5.445,.5); s.pic('m_curry',6.6,7.3,2.37,2.93,5.445,.6)
    plant(s,.35,-.30,ZS,.18,.95,70); plant(s,9.80,-.30,ZS,.18,.95,70); astand(s,7.05,-.60,ZS,'c_bar',.15,1.0,.62)
    return s
