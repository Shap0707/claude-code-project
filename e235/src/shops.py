"""The twelve arches. usage: shops.py [names] [--spp N] [--out raw.glb] [--check]   (textures: shop_tex.py first)
Layout and fittings follow photographs of the viaduct between Tokyo and Yurakucho; every shop is invented."""
from shopkit import *
X0,X1=PR,P-PR
def lining(s,y0,y1,z0,z1,m,g=.51): [s.wall(rc(y0,z0,y1,z1),lambda a,b,x=x:(x,a,b),m,g,to=(n,0,0)) for x,n in((X0+.012,1),(X1-.012,-1))]
def backwall(s,y,m,g=.51,z1=9): s.wall(OPEN.intersection(rc(0,ZF,P,z1)),FR(y),m,g,to=(0,-1,0))
def beam(s,z,y=.42,h=.16,d=.18,m=GNK):
    hw=math.sqrt(RA*RA-(z+h-CZ)**2) if z+h>HS else SP/2; s.bx(XM-hw,XM+hw,y,y+d,z,z+h,m,.004)
def exhaust(s,x,z,y=.5,z1=5.2,a=.32):
    """duct out of the lunette and up the brickwork"""
    s.bx(x-a/2,x+a/2,-.36,y+.05,z,z+.30,STD,.004); duct(s,x,-.22,z+.02,z1,a,.27); s.bx(x-a/2-.05,x+a/2+.05,-.42,-.03,z1,z1+.03,STD,.003); [s.bx(x-.03,x+.03,-.10,.02,q,q+.04,IRN,0) for q in(z+.9,z1-.25)]
def gas(s,x,y,z,n=2):
    for i in range(n): c=x+i*.33; s.lathe((c,y,z),(0,0,1),[(0,0),(.14,0),(.155,.04),(.155,1.0),(.13,1.10),(.05,1.16),(.05,1.2),(0,1.2)],GRY,16); s.lathe((c,y,z+1.12),(0,0,1),[(.10,0),(.10,.16),(.092,.16),(.092,0)],GRY,12); s.tube([(c,y,z+1.22),(c+.05,y+.06,z+1.30),(c+.05,.02 if y>-.4 else y+.1,z+1.34)],.010,ORG,5); s.cyl((c,y,z+1.19),(c,y,z+1.24),.025,GRY,8)
    s.tube([(x-.17,y-.12,z+.75),(x+(n-1)*.33+.17,y-.12,z+.75)],.007,STL,4); [s.tube([(q,y-.12,z+.75),(q,.02,z+.75)],.007,STL,4) for q in(x-.17,x+(n-1)*.33+.17)]
def barrel(s,x,y,z,r=.30,h=.86): s.lathe((x,y,z),(0,0,1),[(0,0),(r*.82,0),(r*.94,h*.2),(r,h*.5),(r*.94,h*.8),(r*.82,h),(0,h)],mt('woodl',(170,130,96)),20); [s.lathe((x,y,z+h*q),(0,0,1),[(r*k,0),(r*k,.035)],IRN,20) for q,k in((.05,.875),(.24,.975),(.70,.98),(.90,.885))]
def swing(s,x0,x1,z1,y,m,win=True,z0=ZF):
    """hinged door"""
    s.bx(x0,x1,y-.025,y+.025,z0,z1,m,.004); [s.bx(a,b,y-.05,y+.06,z0,z1+.05,GNK,.003) for a,b in((x0-.06,x0),(x1,x1+.06))]; s.bx(x0-.06,x1+.06,y-.05,y+.06,z1,z1+.06,GNK,.003); [s.bx(x0+.10,x1-.10,y-.034,y-.02,a,b,m,.004) for a,b in((z0+.12,z0+.78),)]
    if win: c=(x0+x1)/2; s.lathe((c,y-.026,z0+1.45),(0,-1,0),[(.16,0),(.19,0),(.19,.018),(.16,.018)],STL,20); s.lathe((c,y-.027,z0+1.45),(0,-1,0),[(0,0),(.16,.0)],mt('@bulb',(255,190,110),.2,0,1.6,3.),20)
    s.tube([(x1-.10,y-.03,z0+.90),(x1-.10,y-.085,z0+.92),(x1-.10,y-.085,z0+1.18),(x1-.10,y-.03,z0+1.20)],.011,mt('paint',(200,160,80),.25,.9),6)
def yaki():
    s=SM(11); masonry(s,mt('plaster',(196,180,160)),floor=FLOOR,back=None); apron(s); infill(s,.50,[(.90,9.30,ZF,2.66)],WD); beam(s,2.60,.44)
    fascia(s,2.75,7.45,3.02,3.96,.26,'f_yaki',spots=3,wall=.50); tinroof(s,.62,9.58,.0,2.92,1.30,.36); s.cyl((.7,-1.18,2.50),(9.5,-1.18,2.50),.018,IRN,6)
    [s.tube([(q,-1.18,2.50),(q,-1.18,2.57)],.008,IRN,4) for q in(.8,2.9,5.1,7.3,9.4)]
    for i,x in enumerate(np.linspace(1.35,8.85,7)): lantern(s,x,-1.18,1.94,('l_yaki','l_motsu')[i%2],top=2.50)
    exhaust(s,1.95,2.94); upright(s,.55,2.95,4.35,'u_yaki',.36); upright(s,9.66,2.95,4.25,'u_biru',.34); condenser(s,8.75,-.04,4.42,0); meters(s,9.52,1.15,n=2); cables(s,.6,9.6,-.0,5.10,4); downpipe(s,.12)
    with s.lay('in'):
        ceiling(s,.6,D0,2.98,mt('woodd',(210,190,170))); lining(s,.55,D0,ZF,3.0,mt('plaster',(206,182,146))); backwall(s,6.6,mt('plaster',(214,188,150)),z1=3.0)
        counter(s,1.02,5.30,.30,.92,ZF,1.02,GN,WD,.12,n=0); grill(s,1.25,2.75,1.00,1.52,ZF,.92); s.bx(1.2,2.8,.34,.36,ZF+1.02,ZF+1.42,GLD,0); hood(s,1.12,2.92,.86,1.66,2.10,.55,2.98)
        for i in range(7): tableware(s,3.0+i*.33,.52+.10*(i%2),ZF+1.02,i)
        s.bx(1.0,5.2,2.15,2.75,ZF,ZF+.84,STL,.005); [pot(s,3.3+.55*i,2.45,ZF+.84,.16,.22) for i in range(3)]; s.bx(1.3,2.7,2.2,2.7,ZF+.84,ZF+.88,GN,.004); [s.bx(1.5+.3*i,1.62+.3*i,2.3,2.55,ZF+.88,ZF+.93,mt('paint',(200,110,90),.5),.01) for i in range(4)]
        shelf(s,1.0,5.2,6.6,1.62,26); shelf(s,1.0,5.2,6.6,2.05,30); s.bx(5.43,6.47,5.88,6.6,ZF,1.9,STL,.01); s.pic('fridge',5.45,6.45,.20,1.85,5.873,1.3,3.); strips(s,'m_tan1',1.0,5.2,2.18,2.78,6.6); strips(s,'m_tan2',6.7,9.2,2.1,2.75,6.6); poster(s,'p_beer',7.0,1.1,.85,6.6); poster(s,'p_high',7.9,1.1,.85,6.6)
        for x,y in((7.0,1.9),(8.4,1.7),(7.1,3.7),(8.5,3.6),(7.0,5.3),(8.5,5.3)): ctable(s,x,y,ZF,.1*(x-7),YEL if x>8 else RED); [stool(s,x+a,y+b,ZF,.42) for a,b in((0,-.52),(0,.52))]
        for x in(1.7,3.4,5.0,6.8,8.5): pend(s,x,1.5 if x<5.5 else 2.0,2.18,2.98); pend(s,x,4.2,2.2,2.98)
        s.pic('clock',4.0,4.32,2.28,2.60,6.56,.0); s.bx(3.99,4.33,6.57,6.61,2.27,2.61,GNK,.004)
        [s.wall(rc(1.9,1.2,3.1,1.9),lambda a,b:(X1-.02,a,b),mt('@chalkp'),1.2,to=(-1,0,0)) for _ in ()]
    for x,y in((7.25,-1.75),(8.95,-1.70)): ctable(s,x,y,ZP,.05,YEL if x>8 else RED); [stool(s,x+a,y+b,ZP,.42) for a,b in((0,-.55),(-.62,.05),(.60,.0))]
    noren(s,5.55,9.15,2.60,.40,'n_yaki',.36,9); astand(s,5.55,-1.0,ZP,'c_osu',.25,1.05,.72)
    crate(s,.42,-.34,ZP,YEL); crate(s,.42,-.34,ZP+.31,RED); crate(s,.44,-.33,ZP+.62,YEL,.06); bin_(s,4.75,-.32,ZP,BLU); carton(s,4.2,-.25,ZP); s.bx(1.0,5.32,.24,.44,ZP,ZF+.99,mt('woodl',(196,150,110)),.004)
    return s
def soba():
    s=SM(12); masonry(s,mt('plaster',(204,206,200)),floor=FLOOR,back=None); apron(s); H=[(4.05,5.95,ZF,2.20),(1.35,3.45,1.05,2.12),(6.75,8.75,1.05,2.12)]; infill(s,.36,H,mt('plaster',(206,200,186)),(1.0,mt('wtile',(84,86,90))),reveal=WHT)
    fascia(s,2.45,7.75,2.42,3.42,.10,'f_soba',em=1.5,pw=2.6,spots=2,wall=.36,frame=GNK)
    sash(s,4.07,5.05,ZF,2.18,.42,STL,1,1,.045,.03,.30); sash(s,4.75,5.72,ZF,2.18,.46,STL,1,1,.045,.03,.30); [sash(s,a,a+1.06,1.05,2.12,.40,STL,1,2) for a in(1.35,2.39,6.75,7.75)]
    noren(s,4.12,5.88,2.24,.44,'n_soba',.27); s.bx(6.05,6.60,-.12,.37,ZP,1.72,WHT,.012); s.pic('ticket',6.07,6.58,.62,1.70,-.124,.9,1.4,.3)
    poster(s,'m_soba',3.75,1.02,.98,.35,.25); nobori(s,.55,-.85,ZP,'b_soba',2.35); astand(s,7.75,-.85,ZP,'m_soba',-.2,1.15,.80,0,STD); walllamp(s,.42,2.9); downpipe(s,.12)
    for z in(ZP,ZP+.74): condenser(s,9.74,-.05,z,None if z<.2 else 0)
    s.bx(9.30,10.14,-.37,-.02,ZP+.655,ZP+.70,IRN,.002); [s.bx(q-.02,q+.02,-.36,-.32,ZP,ZP+.70,IRN,0) for q in(9.32,10.12)]; condenser(s,8.85,-.04,4.36,0); meters(s,9.5,1.95,n=2,gas=True); cables(s,.5,9.7,0,5.06,3,2); exhaust(s,8.1,2.72,.36)
    guard(s,.7,4.3,-3.05,ZP); guard(s,6.1,9.6,-3.05,ZP)
    with s.lay('in'):
        ceiling(s,.45,D0,2.86,mt('plaster',(236,234,226))); lining(s,.45,5.6,ZF,2.9,WT); backwall(s,5.6,WT,z1=2.9)
        counter(s,1.0,3.9,.62,1.02,ZF,1.05,GN,WL,.12,n=5); counter(s,6.1,9.2,.62,1.02,ZF,1.05,GN,WL,.12,n=5); counter(s,1.3,8.8,2.45,3.05,ZF,1.05,GN,WL,.14,n=9,rail=True); s.bx(1.3,8.8,2.98,3.06,ZF+1.05,ZF+1.30,STL,.004)
        range_(s,1.4,4.2,4.5,5.3,ZF,.82,4); hood(s,1.3,4.3,4.4,5.5,1.95,.55,2.86); s.bx(4.4,8.7,4.8,5.5,ZF,ZF+.85,STL,.005); shelf(s,4.5,8.7,5.6,1.5,0,.25,STL); [s.lathe((4.7+.17*i,5.46,1.5),(0,0,1),[(0,0),(.04,0),(.075,.075),(.07,.075),(.036,.012),(0,.012)],(NVY,WHT)[i%2],12) for i in range(22)]; shelf(s,4.5,8.7,5.6,1.92,16,.22,STL)
        strips(s,'m_tan1',4.5,8.7,2.12,2.72,5.6); tubelamp(s,3.0,1.6,2.72,1.3,0,True,2.86); tubelamp(s,7.0,1.6,2.72,1.3,0,True,2.86); tubelamp(s,3.0,3.8,2.72,1.3,0,True,2.86); tubelamp(s,6.8,3.8,2.72,1.3,0,True,2.86)
    bin_(s,8.95,-.55,ZP,GRY,.17,.5); carton(s,8.5,-.22,ZP,.45,.32,.30); carton(s,8.52,-.22,ZP+.30,.40,.30,.24,.1); return s
def saka():
    s=SM(13); masonry(s,mt('plaster',(190,170,146)),floor=None,back=None); apron(s); H=[(3.85,6.35,ZF,2.16),(1.12,3.50,.92,2.05),(6.70,9.08,.92,2.05),(2.95,7.25,3.10,3.86)]; infill(s,.12,H,WD,reveal=GNK)
    fascia(s,3.45,6.75,2.30,2.96,-.12,'f_saka',spots=3,wall=.12,frame=GNK)
    for a,b in((3.87,4.72),(5.48,6.33)): sash(s,a,b,ZF,2.14,.18,GNK,3,4,.05,.035,.55,lat=.075)
    for a,b in((4.60,5.10),(5.06,5.60)): sash(s,a,b,ZF,2.14,.22,GNK,2,4,.05,.035,.55)
    [sash(s,a,a+1.19,.92,2.05,.18,GNK,3,3,.045,.035,0,lat=.066) for a in(1.12,2.31,6.70,7.89)]; [sash(s,2.95+i*1.075,4.025+i*1.075,3.10,3.86,.18,GNK,4,2,.04,.03) for i in range(4)]
    for x0,x1 in((1.05,3.6),(6.6,9.15)):                    # curved bamboo skirt against splashes
        n=int((x1-x0)/.062); [s.tube([(x0+.03+i*.062,.10,.86),(x0+.03+i*.062,-.06,.74),(x0+.03+i*.062,-.18,.48),(x0+.03+i*.062,-.24,ZP)],.013,mt('paint',(176,140,84),.5),5) for i in range(n)]; [s.bx(x0,x1,-y-.015,-y+.012,z-.012,z+.012,GNK,0) for y,z in((.20,.42),(.08,.72))]
    s.bx(.9,9.3,-.06,.14,2.19,2.27,GNK,.004)
    for x in(3.62,6.58): s.bx(x-.02,x+.02,-.42,.13,2.215,2.255,GNK,.002); lantern(s,x,-.36,1.42,'l_jizake',.19,.62,2.22,1.9,18,True)
    noren(s,4.0,6.2,2.14,.46,'n_sake',.02,6); upright(s,.55,2.55,4.35,'u_saka',.44); upright(s,9.66,2.55,4.15,'u_jizake',.40); astand(s,3.05,-.95,ZP,'c_osu',.3,1.1,.75); condenser(s,1.32,-.04,4.42,0); cables(s,.6,9.7,0,5.08,4,3); downpipe(s,.12); meters(s,9.5,1.1,n=1)
    for x in(1.35,1.95,7.3,8.8): plant(s,x,-.48,ZP,.15,.55,40)
    with s.lay('in'):
        s.wall(rc(X0,.1,X1,D0),lambda a,b:(a,b,ZF),FLOOR,.36,to=(0,0,1)); ceiling(s,.2,D0,2.62,WD); s.wall(rc(XM-3.6,.2,XM+3.6,2.6),lambda a,b:(a,b,2.70),WL,.6,to=(0,0,1)); backwall(s,2.6,mt('plaster',(236,206,150)),z1=9) if False else s.wall(OPEN.intersection(rc(0,2.68,P,9)),FR(2.6),mt('plaster',(238,208,152)),.4,to=(0,-1,0))
        [pend(s,x,1.3,3.55,top(x)+.01,1) for x in(3.6,5.1,6.6)]; lining(s,.2,D0,ZF,2.65,mt('plaster',(218,184,132))); backwall(s,6.4,mt('plaster',(218,184,132)),z1=2.65)
        counter(s,5.9,9.2,2.6,3.2,ZF,1.0,GN,WL,.14,n=8); [stool(s,6.2+i*.6,2.25,ZF,.62,GN) for i in range(5)]; shelf(s,5.9,9.2,6.4,1.45,20,.2,GND,True); shelf(s,5.9,9.2,6.4,2.0,20,.2,GND,True); s.bx(5.9,9.2,5.5,6.1,ZF,ZF+.86,STL,.005); pot(s,6.6,5.8,ZF+.86,.22,.24); pot(s,7.6,5.8,ZF+.86,.18,.2)
        for x,y in((1.8,1.3),(3.0,2.9),(1.8,4.4),(4.0,4.9)): table(s,x,y,ZF,1.1,.7,.70,GN,3); [stool(s,x+a,y+b,ZF,.44) for a,b in((-.3,-.6),(.3,-.6),(-.3,.6),(.3,.6))]
        strips(s,'m_tan2',1.2,5.2,1.95,2.45,6.4); [pend(s,x,y,2.02,2.62) for x in(1.9,4.0,6.6,8.4) for y in(1.6,4.3)]; poster(s,'p_beer',2.0,1.0,.8,6.4); poster(s,'p_event',3.0,1.0,.8,6.4)
    return s
def bar():
    s=SM(14); masonry(s,mt('plaster',(150,140,128)),floor=FLOOR,back=None); apron(s); H=[(1.55,2.50,ZF,2.22),(3.20,8.85,1.02,2.36)]; infill(s,.48,H,mt('plaster',(92,108,104)),(1.0,mt('woodd',(170,150,130))),reveal=GNK)
    swing(s,1.55,2.50,2.20,.50,TEAL); [sash(s,3.20+i*.942,4.142+i*.942,1.02,2.36,.52,GNK,2,3,.05,.04) for i in range(6)]; s.bx(3.12,8.93,.30,.50,.94,1.02,GNK,.006); fascia(s,4.0,8.0,2.58,3.38,.26,'f_bar',spots=3,wall=.48,frame=GNK)
    [walllamp(s,x,2.45,.48) for x in(1.22,2.85)]; upright(s,.55,2.6,4.0,'u_bar',.36); poster(s,'p_music',9.75,1.35,.85,-.006); s.bx(8.95,9.3,.2,.48,ZP,1.6,WD,.004); condenser(s,8.9,-.04,4.36,0); cables(s,.5,9.7,0,5.10,3,4); downpipe(s,.12); walllamp(s,9.75,2.95)
    for x in(4.4,6.6): barrel(s,x,-.62,ZP); tableware(s,x-.08,-.6,ZP+.86); [stool(s,x+a,-.75,ZP,.60,GNR,True) for a in(-.55,.55)]
    astand(s,2.95,-.75,ZP,'c_bar',-.25,1.05,.72); plant(s,8.55,-.25,ZP,.19,.95,80); plant(s,1.05,-.05,ZP,.17,.8,60); plant(s,3.55,.12,ZP,.14,.45,36)
    with s.lay('in'):
        ceiling(s,.6,D0,2.72,mt('woodd',(220,200,180))); lining(s,.6,5.2,ZF,2.75,mt('brick',(210,190,176))); backwall(s,5.2,mt('woodd',(230,200,170)),z1=2.75)
        counter(s,3.0,9.1,2.35,2.95,ZF,1.08,GNR,WD,.14,n=10); [stool(s,3.4+i*.72,1.95,ZF,.72,REDV,True) for i in range(8)]
        for z in(1.28,1.66,2.04): shelf(s,3.0,9.1,5.2,z,50,.22,GND); s.bx(3.0,9.1,5.16,5.185,z-.10,z-.07,mt('@bulb',(255,196,110),.4,0,3.,26.),0)
        s.bx(3.0,9.1,4.55,5.15,ZF,ZF+.90,GNK,.005); [tableware(s,3.4+i*.45,4.8,ZF+.90,i) for i in range(12)]; [pend(s,3.6+i*.95,2.6,2.02,2.72) for i in range(6)]; table(s,1.7,3.2,ZF,.6,.6,.72,GNK,2); chair(s,1.7,2.65,ZF,pi,GNK,REDV); chair(s,1.7,3.75,ZF,0,GNK,REDV); pend(s,1.8,3.2,1.95,2.72); pend(s,2.0,1.3,2.1,2.72)
        [poster(s,k,1.6+.62*i,1.35,.62,5.2) for i,k in enumerate(('p_music','p_event'))]; s.pic('clock',2.75,2.97,2.1,2.32,5.19); s.bx(2.74,2.98,5.195,5.21,2.09,2.33,GNK,0)
    return s
def kissa():
    s=SM(15); masonry(s,mt('plaster',(214,200,176)),floor=FLOOR,back=None); apron(s); H=[(1.45,3.75,.72,2.20),(4.05,6.35,.72,2.20),(7.72,8.78,ZF,2.22),(6.62,7.46,.95,1.85),(3.25,6.95,3.42,4.14)]; infill(s,.42,H,mt('plaster',(226,204,164)),(.70,mt('wtile',(134,78,54))),reveal=GND)
    [sash(s,a+i*1.15,a+(i+1)*1.15,.72,2.20,.47,GND,2,3,.05,.045) for a in(1.45,4.05) for i in(0,1)]; swing(s,7.72,8.78,2.20,.46,mt('grain',(150,84,60)),False); s.bx(7.95,8.55,.425,.44,1.05,1.95,GLD,0); s.bx(8.04,8.46,.411,.43,1.54,1.72,GNK,0); s.pic('kanban_s',8.05,8.45,1.55,1.71,.409,.2)
    awning(s,1.25,6.55,.42,2.50,.98,.40,[GRN,mt('paint',(238,232,214),.8)]); awning(s,7.55,8.95,.42,2.55,.75,.34,[GRN,mt('paint',(238,232,214),.8)]); fascia(s,3.45,6.75,2.62,3.28,.30,'f_kissa',spots=2,wall=.42,frame=GND)
    for i in range(8):                                       # coloured glass in the lunette
        for j in range(2): x=3.25+i*.4625; c=[(230,150,60),(90,160,110),(200,70,60),(240,210,130),(90,130,190)][(i*3+j*2)%5]; s.bx(x+.012,x+.45,.50,.51,3.42+j*.36+.012,3.42+j*.36+.348,mt('@bulb',c,.15,0,1.5,1.5),0)
    [s.bx(3.25+i*.4625-.012,3.25+i*.4625+.012,.47,.52,3.42,4.14,GNK,0) for i in range(9)]; [s.bx(3.25,6.95,.47,.52,z-.012,z+.012,GNK,0) for z in(3.43,3.78,4.13)]
    s.bx(6.60,7.48,.46,.86,.93,.97,GND,.003); s.bx(6.60,7.48,.84,.88,.93,1.87,mt('plaster',(240,226,196)),0); s.pic('sample',6.64,7.44,1.0,1.27,.80,.8,1.6); s.pic('sample',6.64,7.44,1.42,1.69,.80,.8,1.6); [s.bx(6.62,7.46,.50,.85,z,z+.012,GLS,0) for z in(.985,1.40)]; pane(s,6.62,7.46,.95,1.85,.45); s.bx(6.60,7.48,.53,.86,1.85,1.88,GND,0); s.bx(6.64,7.44,.6,.64,1.83,1.852,TUBE,0)
    for i in range(6): lp=(6.72+.128*i,.68,(1.0,1.42)[i%2]+.0); dishy(s,*lp,i)
    upright(s,.55,2.5,3.9,'u_kissa',.36); astand(s,7.3,-.85,ZP,'c_osu',.2,1.0,.66); [plant(s,x,.06,ZP,.17,h,56,fl=f) for x,h,f in((1.5,.6,None),(3.9,.7,[(230,80,90),(250,240,240)]),(6.5,.55,None),(9.1,1.15,None))]; bike(s,2.7,-.62,ZP,.06,mt('paint',(150,40,36),.35)); walllamp(s,9.75,2.8); walllamp(s,7.2,2.35,.42); downpipe(s,.12); cables(s,.5,9.7,0,5.12,2,5); condenser(s,8.95,-.04,4.40,0)
    with s.lay('in'):
        ceiling(s,.5,D0,2.80,mt('woodd',(240,210,180))); lining(s,.5,5.6,ZF,2.85,mt('plaster',(214,176,126))); [s.wall(rc(.5,ZF,5.6,1.05),lambda a,b,x=x:(x,a,b),mt('woodd',(230,200,170)),.51,to=(n,0,0)) for x,n in((X0+.025,1),(X1-.025,-1))]; backwall(s,5.6,mt('plaster',(214,176,126)),z1=2.85)
        for x,y in((1.85,1.35),(3.75,1.35),(5.65,1.35),(1.85,3.6),(3.75,3.6)):
            table(s,x,y,ZF,.66,.60,.70,GNR,1); [sofa(s,x+e*.64,y,ZF,e) for e in(-1,1)]; pend(s,x,y,1.92,2.80,1)
        counter(s,6.9,9.2,2.9,3.45,ZF,1.02,GNR,WD,.12,n=5); [stool(s,7.2+i*.62,2.55,ZF,.66,REDV,True) for i in range(3)]; shelf(s,6.4,9.2,5.6,1.45,24); shelf(s,6.4,9.2,5.6,1.85,0); [s.lathe((6.6+.21*i,5.48,1.85),(0,0,1),[(0,0),(.03,0),(.045,.07),(.040,.07),(.026,.01),(0,.01)],WHT,12) for i in range(12)]; s.bx(6.4,9.2,4.95,5.55,ZF,ZF+.88,GNK,.004); [siphon(s,7.0+.5*i,5.2,ZF+.88) for i in range(3)]; [pend(s,x,3.1,1.95,2.80) for x in(7.4,8.5)]; [poster(s,k,1.5+1.1*i,1.4,.75,5.6) for i,k in enumerate(('p_event','p_music','p_event'))]; s.pic('clock',5.4,5.72,1.7,2.02,5.585); s.bx(5.39,5.73,5.59,5.61,1.69,2.03,GNK,0)
    return s
def dishy(s,x,y,z,k):
    if k%3==2: s.lathe((x,y,z),(0,0,1),[(0,0),(.03,0),(.012,.02),(.012,.05),(.035,.12),(.038,.16),(0,.162)],mt('paint',(70,190,110),.1),10); s.lathe((x,y,z+.15),(0,0,1),[(.036,0),(.030,.03),(0,.045)],FOAM,8); s.lathe((x+.01,y,z+.19),(0,0,1),[(0,0),(.010,.006),(0,.016)],RED,6)
    else: s.lathe((x,y,z),(0,0,1),[(0,0),(.05,.004),(.062,.016),(.058,.016),(0,.010)],WHT,14); s.lathe((x,y,z+.010),(0,0,1),[(.045,0),(.036,.018),(.012,.028),(0,.029)],mt('paint',(206,110,44) if k%3 else (240,206,120),.5),10)
def sofa(s,x,y,z,e): s.bx(x-.24,x+.24,y-.55,y+.55,z+.10,z+.42,REDV,.03); s.bx(x+e*.18-.07,x+e*.18+.07,y-.55,y+.55,z+.10,z+1.0,REDV,.03); [s.bx(x+a*.18-.02,x+a*.18+.02,y+b*.48-.02,y+b*.48+.02,z,z+.11,GNK,0) for a in(-1,1) for b in(-1,1)]
def siphon(s,x,y,z): s.bx(x-.07,x+.07,y-.05,y+.05,z,z+.02,GNK,.002); s.cyl((x-.06,y,z),(x-.06,y,z+.34),.006,STL,6); s.lathe((x,y,z+.08),(0,0,1),[(0,0),(.04,.01),(.055,.05),(.04,.09),(.014,.12),(.014,.16),(.045,.17),(.045,.28),(0,.282)],mt('paint',(90,50,30),.05),12); s.tube([(x-.06,y,z+.20),(x-.012,y,z+.20)],.005,STL,4)
def chuka():
    s=SM(16); masonry(s,mt('plaster',(210,204,190)),floor=FLOOR,back=None); apron(s); H=[(1.15,4.35,.98,2.28),(4.75,6.65,ZF,2.24),(6.95,9.05,.98,2.28)]; infill(s,.40,H,mt('plaster',(214,206,190)),(.98,mt('wtile',(216,92,70))),reveal=WHT)
    fascia(s,2.25,7.95,2.46,3.56,.12,'f_chuka',em=1.3,pw=2.2,wall=.40,frame=RED); sash(s,4.77,5.72,ZF,2.22,.46,STL,1,1,.045,.03,.30); sash(s,5.45,6.40,ZF,2.22,.50,STL,1,1,.045,.03,.30); [sash(s,a,a+1.05,.98,2.28,.44,STL,1,1) for a in(1.17,2.22,3.27,6.97,7.98)]
    noren(s,4.85,6.55,2.30,.46,'n_ramen',.30,5); noren(s,1.2,4.3,2.30,.34,'n_ramen',.30,9); upright(s,.55,2.5,4.2,'u_ramen',.42); poster(s,'m_chuka',9.77,1.1,1.05,-.006); nobori(s,7.2,-.75,ZP,'b_gyoza',2.3); gas(s,9.02,-.17,ZP); exhaust(s,2.05,2.78,.40,5.35,.40); condenser(s,8.55,-.04,4.62,0)
    [crate(s,1.35,-.02+.0,ZP+.31*i,YEL,.03*i) for i in range(4)]; [crate(s,1.84,-.02,ZP+.31*i,RED,-.02*i) for i in range(3)]; bin_(s,2.45,-.05,ZP,BLU,.19); bin_(s,2.92,-.05,ZP,mt('paint',(120,150,60),.5),.17,.5); carton(s,3.45,-.05,ZP,.46,.34,.30); carton(s,3.45,-.05,ZP+.30,.40,.30,.22,.2); cables(s,.5,9.7,0,5.10,4,6); downpipe(s,.12); lantern(s,4.52,.02,1.60,'l_horu',.18,.5,2.42); s.bx(4.50,4.54,.0,.40,2.40,2.44,IRN,0); lantern(s,6.88,.02,1.60,'l_horu',.18,.5,2.42); s.bx(6.86,6.90,.0,.40,2.40,2.44,IRN,0); meters(s,9.52,2.45,n=1,gas=True)
    with s.lay('in'):
        ceiling(s,.5,D0,2.86,mt('plaster',(232,226,210))); lining(s,.5,5.4,ZF,2.9,WT); backwall(s,5.4,WT,z1=2.9)
        counter(s,1.2,8.6,2.2,2.7,ZF,1.0,RED,WL,.12,n=12); s.bx(1.2,8.6,2.66,2.92,ZF+1.0,ZF+1.22,WHT,.005); [stool(s,1.6+i*.74,1.78,ZF,.66,RED,True) for i in range(10)]
        range_(s,1.3,5.6,4.2,5.0,ZF,.84,0)
        for i in range(3): wok(s,1.95+i*1.05,4.6,ZF+.84)
        pot(s,5.05,4.6,ZF+.84,.24,.42); hood(s,1.2,5.7,4.0,5.3,1.98,.5,2.86); s.bx(5.8,8.8,4.55,5.3,ZF,ZF+.86,STL,.005); [pot(s,6.2+i*.5,4.9,ZF+.86,.15,.2) for i in range(3)]; s.pic('fridge',7.8,8.8,ZF+.95,2.1,5.30,1.1,2.4); s.bx(7.78,8.82,5.305,5.41,ZF+.9,2.14,STL,0)
        strips(s,'m_tan3',5.9,7.7,1.75,2.25,5.4); [tubelamp(s,x,y,2.74,1.3,0,True,2.86) for x in(2.4,5.1,7.8) for y in(1.3,3.5)]; s.bx(8.55,9.25,.9,1.0,2.15,2.60,BLK,.01); s.bx(8.88,8.92,.93,.97,2.58,2.86,IRN,0); s.pic('p_event',8.58,9.22,2.18,2.57,.895,.9,1.); s.pic('clock',6.6,6.92,2.38,2.70,5.38); s.bx(6.59,6.93,5.385,5.41,2.37,2.71,RED,0)
        [s.bx(1.18+a,1.20+a,.52,.95,1.12,1.13,GN,0) for a in()]
    return s
def wok(s,x,y,z): s.lathe((x,y,z),(0,0,1),[(.16,0),(.16,.05),(.12,.05)],IRN,14); s.lathe((x,y,z+.02),(0,0,1),[(0,0),(.10,.012),(.17,.05),(.215,.115),(.205,.115),(.16,.055),(.09,.022),(0,.014)],mt('paint',(50,48,46),.35,.7),20); s.tube([(x,y-.21,z+.13),(x,y-.36,z+.19),(x,y-.42,z+.20)],.013,GNK,6)
def ice(s,x0,x1,y0,y1):
    H=lambda x,y:.952+.150*(y-y0)/(y1-y0)+.010*math.sin(x*37+y*11)*math.sin(y*41-x*7)+.006*math.sin(x*83)*math.sin(y*71); s.wall(rc(x0,y0,x1,y1),lambda a,b:(a,b,H(a,b)),mt('paint',(232,242,248),.25),.045,to=(0,0,1)); s.bx(x0,x1,y0-.02,y0+.01,.92,.955,STL,0); s.bx(x0,x1,y1-.01,y1+.02,.92,1.10,STL,0); R=s.rg; sl=.150/(y1-y0)
    C=[((190,200,206),(60,88,116)),((214,96,84),(190,60,54)),((176,184,190),(84,96,104)),((206,196,170),(120,100,76)),((150,170,186),(44,70,104))]
    for i in range(13):
        x=x0+.20+i*.285; k=i%5; L=(.30,.36,.26,.34,.40)[k]
        for j in range(2 if L<.35 else 1): y=y0+.24+j*.40+(0 if L<.35 else .18); fish_(s,x+R.uniform(-.02,.02),y,H(x,y)+.004,pi/2+R.uniform(-.12,.12),L,*C[k],sl=sl)
        if i%2==0: y=y0+.045; s.bx(x-.055,x+.055,y,y+.004,H(x,y)-.01,H(x,y)+.110,WHT,0); s.pic(('tag_a','tag_b')[i//2%2],x-.052,x+.052,H(x,y)+.054,H(x,y)+.106,y-.002)
def kaisen():
    s=SM(17); masonry(s,mt('plaster',(204,206,204)),floor=FLOOR,back=None); apron(s); infill(s,.55,[(.90,9.30,ZF,2.62)],WL); beam(s,2.56,.46,.18,.2,WL); fascia(s,2.7,7.5,2.98,3.94,.30,'f_kaisen',spots=4,wall=.55,frame=WL)
    awning(s,.95,9.25,.50,2.86,1.55,.42,[mt('paint',(44,96,170),.8),mt('paint',(240,240,236),.8)],28)
    for x in(1.35,8.85): s.bx(x-.02,x+.02,-1.05,.52,2.60,2.64,WL,.002); lantern(s,x,-.62,1.30,'l_kaisen',.30,1.02,2.62,1.7,22,True)
    noren(s,5.4,8.3,2.58,.42,'n_sushi',.42,8); [bulbs(s,1.0,9.2,y,2.56,12,.10) for y in(.2,1.9,3.6)]
    s.bx(1.2,5.0,-.55,.35,ZP,.86,mt('woodl',(236,214,180)),.006); s.bx(1.2,5.0,-.60,.36,.86,.92,STL,.004); ice(s,1.22,4.98,-.57,.33); s.bx(1.2,5.0,-.60,-.57,.90,1.02,STL,.002); s.bx(1.2,5.0,.32,.36,.90,1.12,STL,.002); [s.bx(1.2+q,1.23+q,-.6,.36,.90,1.12,STL,.002) for q in(0,3.77)]
    s.bx(1.22,4.98,-.56,.32,.915,.935,FOAM,0)
    for i,(x,z) in enumerate(((.45,ZP),(.45,ZP+.25),(.47,ZP+.50),(5.35,ZP),(5.35,ZP+.25))): carton(s,x,-.30,z,.56,.36,.24,.03*i,FOAM)
    upright(s,.55,2.6,4.1,'u_sushi',.38); nobori(s,9.6,-.75,ZP,'b_kaki',2.35); astand(s,5.9,-1.35,ZP,'c_osu',.2,1.0,.70); condenser(s,8.85,-.04,4.40,0); condenser(s,1.30,-.04,4.40,0); cables(s,.5,9.7,0,5.08,3,7); downpipe(s,.12)
    for x,y in((7.1,-1.55),(8.7,-1.55)): ctable(s,x,y,ZP,.0,mt('paint',(60,110,190),.4)); [stool(s,x+a,y+b,ZP,.42) for a,b in((0,-.55),(-.60,.0),(.60,.05))]
    with s.lay('in'):
        ceiling(s,.6,D0,2.92,WL); lining(s,.6,6.4,ZF,2.95,WL); backwall(s,6.4,mt('plaster',(236,226,204)),z1=2.95)
        for i in range(2):                                   # fish tanks
            x=1.1+i*1.35; s.bx(x,x+1.25,1.6,2.3,ZF,.72,STL,.006); s.bx(x+.02,x+1.23,1.62,2.28,.72,1.30,mt('@bulb',(90,190,220),.05,0,.75,1.2),0); s.bx(x,x+1.25,1.6,2.3,1.30,1.36,STL,.004); [s.bx(x+a,x+a+.03,b,b+.03,.70,1.32,STL,0) for a in(0,1.22) for b in(1.6,2.27)]; s.pic('fish',x+.1,x+1.15,.76,1.22,1.612,.55,rough=.1,tint=(150,220,240))
        counter(s,4.3,9.1,3.1,3.7,ZF,1.0,mt('grain',(255,226,190)),WL,.12,n=9); [stool(s,4.6+i*.68,2.7,ZF,.62,mt('grain',(240,200,160))) for i in range(7)]; s.bx(4.4,9.0,3.62,3.9,ZF+1.0,ZF+1.26,mt('paint',(210,226,230),.08),.004); [s.pic('fish',4.45+i*1.13,5.55+i*1.13,ZF+1.03,ZF+1.22,3.612,.7,.8,.2) for i in range(4)]
        for x,y in((7.0,1.4),(8.4,1.4),(2.0,3.9),(2.0,5.2)): table(s,x,y,ZF,.8,.6,.68,WL,2); [stool(s,x,y+b,ZF,.42,WL) for b in(-.5,.5)]
        shelf(s,3.6,9.1,6.4,1.5,26,.22,WL,True); shelf(s,3.6,9.1,6.4,2.05,26,.22,WL,True); s.bx(3.6,9.1,5.5,6.1,ZF,ZF+.86,STL,.005); [pend(s,x,y,2.15,2.92) for x in(2.0,4.8,6.6,8.4) for y in(3.3,5.0)]; poster(s,'p_beer',1.6,1.2,.9,6.4); poster(s,'p_high',2.5,1.2,.9,6.4); strips(s,'m_tan2',1.1,3.4,2.2,2.8,6.4)
    return s
def curry():
    s=SM(18); masonry(s,mt('plaster',(222,214,196)),floor=mt('floor',(255,226,190)),back=None); apron(s); H=[(1.10,9.10,ZF,2.30)]; infill(s,.38,H,mt('plaster',(236,226,200)),reveal=WHT); fascia(s,2.35,7.85,2.44,3.54,.12,'f_curry',em=1.5,pw=2.6,wall=.38,frame=YEL)
    for i in range(6): sash(s,1.10+i*1.333,2.433+i*1.333,ZF,2.30,.44 if i!=3 else .49,STL,1,1,.055,.04,.12 if i in(2,3) else .45)
    s.bx(1.13,2.40,.406,.425,.73,2.02,WHT,0); s.bx(7.80,9.07,.406,.425,.73,2.02,WHT,0); s.pic('m_curry',1.32,2.22,.75,2.0,.403,1.1,1.6); s.pic('m_curry',7.95,8.85,.75,2.0,.403,1.1,1.6)
    awning(s,3.55,6.70,.38,2.44,.62,.26,[YEL,RED],12,.14); upright(s,.55,2.5,4.0,'u_pub',.38,em=.9); astand(s,3.3,-.9,ZP,'m_curry',.25,1.15,.80,0,STD); nobori(s,9.55,-.8,ZP,'b_lunch',2.3); plant(s,1.35,.02,ZP,.18,.85,70); plant(s,8.85,.02,ZP,.18,.85,70); walllamp(s,9.77,3.0); condenser(s,8.95,-.04,4.42,0); condenser(s,1.25,-.04,4.42,0); cables(s,.5,9.7,0,5.10,3,8); downpipe(s,.12); poster(s,'p_rec',9.77,1.2,.8,-.006); guard(s,.6,3.2,-3.05,ZP); guard(s,7.0,9.6,-3.05,ZP); bike(s,8.0,-.75,ZP,-.05,mt('paint',(70,130,80),.35)); bin_(s,.42,-.34,ZP,GRY,.18,.55)
    with s.lay('in'):
        ceiling(s,.45,D0,2.88,mt('plaster',(244,240,228))); lining(s,.45,6.4,ZF,2.9,mt('plaster',(244,214,140))); [s.wall(rc(.45,ZF,6.4,1.0),lambda a,b,x=x:(x,a,b),WL,.51,to=(n,0,0)) for x,n in((X0+.025,1),(X1-.025,-1))]; backwall(s,6.4,mt('plaster',(244,214,140)),z1=2.9)
        for x in(1.9,3.6,6.4,8.2):
            for y in(1.5,2.9): table(s,x,y,ZF,1.0,.6,.70,mt('paint',(236,226,206),.35),2); [chair(s,x+a,y+b,ZF,r,STL,ORG) for a in(-.25,.25) for b,r in((-.52,pi),(.52,0))]
        counter(s,1.2,7.0,4.2,4.8,ZF,1.02,mt('paint',(236,226,206),.35),mt('wtile',(236,150,60)),.12,n=9); range_(s,1.3,3.6,5.5,6.2,ZF,.84,3); hood(s,1.2,3.7,5.3,6.35,2.0,.5,2.88); s.bx(3.8,7.0,5.6,6.3,ZF,ZF+.86,STL,.005); shelf(s,3.9,7.0,6.4,1.6,0,.26,STL); [pot(s,4.1+i*.42,6.25,1.6,.12,.14) for i in range(7)]; [s.pic(k,x,x+.86,1.95,2.80,6.388,.9,1.4) for k,x in(('m_curry',4.0),('m_soba',4.95),('m_curry',5.9))]
        s.bx(7.3,8.5,5.5,6.3,ZF,2.0,STL,.01); s.pic('fridge',7.34,8.46,.25,1.95,5.492,1.3,3.); [tubelamp(s,x,y,2.76,1.3,0,False,2.88) for x in(2.4,5.1,7.8) for y in(1.4,3.4,5.0)]; s.bx(8.55,9.25,1.0,1.08,2.1,2.55,BLK,.01); s.bx(8.88,8.92,1.02,1.06,2.52,2.88,IRN,0); s.pic('p_music',8.58,9.22,2.13,2.52,.995,.9,1.)
    return s
def eki():
    s=SM(19); V_=mt('paint',(236,238,234),.55); masonry(s,V_,mt('wtile',(244,244,240)),floor=mt('tile3',(214,210,200),.32),back=None,depth=10.5); apron(s); SL=mt('paint',(30,31,33),.4,.4); reg=OPEN.intersection(rc(0,2.62,P,9)); s.wall(reg,FR(.24),SL,.4,to=(0,-1,0)); s.wall(reg,FR(.34),V_,.6,to=(0,1,0)); s.bx(X0+.02,X1-.02,.20,.38,2.56,2.66,SL,.004)
    for x in np.arange(1.2,9.1,.18): s.bx(x-.022,x+.022,.195,.245,2.64,min(4.5,top(x)-.02),SL,0)
    s.bx(2.95,7.25,.10,.24,2.86,3.80,SL,.008); s.pic('eki',2.99,7.21,2.88,3.78,.096,1.9,2.6,.3); s.bx(5.2,7.6,.55,.70,2.30,2.64,SL,.006); s.pic('eki_w',5.22,7.58,2.30,2.638,.546,1.5,1.8,.3); [s.bx(q-.015,q+.015,.6,.64,2.60,top(q)+.01,IRN,0) for q in(5.5,7.3)]
    [walllamp(s,x,3.05) for x in(.42,9.78)]; downpipe(s,.12); s.pic('plate_a',9.62,9.94,1.7,1.83,-.008); s.bx(9.61,9.95,-.007,.012,1.69,1.84,BLU,0); cables(s,.5,9.7,0,5.12,2,9)
    Y=np.arange(-3.0,3.0,.3); [s.sign('tact_d' if k==0 or k==len(Y)-1 else 'tact_l',(6.0,y,ZF+.004),(6.3,y,ZF+.004),(6.3,y+.3,ZF+.004),(6.0,y+.3,ZF+.004),rough=.7) if y>-.1 else s.sign('tact_l' if k else 'tact_d',(6.0,y,ZP+.004),(6.3,y,ZP+.004),(6.3,y+.3,ZP+.004),(6.0,y+.3,ZP+.004),rough=.7) for k,y in enumerate(Y)]
    with s.lay('in'):
        backwall(s,10.4,V_); s.wall(rc(X0,10.38,X1,10.39),lambda a,b:(a,b,ZF),V_,.6,to=(0,0,1)); s.pic('mosaic',2.6,7.6,1.0,3.3,10.36,0,rough=.25); s.bx(2.5,7.7,10.365,10.41,.9,3.4,STL,.006)
        for i in range(6): x=3.05+i*.82; s.bx(x-.10,x+.10,3.3,5.0,ZF,1.12,STL,.03); s.bx(x-.085,x+.085,3.34,4.96,1.12,1.14,mt('paint',(40,44,48),.25),.006); s.pic('gate',x-.085,x+.085,.72,1.08,3.294,.9,1.); s.sign('gate',(x-.08,3.42,1.144),(x+.08,3.42,1.144),(x+.08,3.72,1.144),(x-.08,3.72,1.144),.9); s.bx(x-.06,x+.06,3.285,3.30,.55,.66,mt('@bulb',(90,230,130),.3,0,2.2,3.),0)
        for i in range(5): x=3.46+i*.82; [s.bx(x+e*.17-.13,x+e*.17+.13,4.10,4.13,.52,1.0,mt('paint',(60,170,96),.4),.006) for e in(-1,1)]
        for x0,x1 in((.92,2.93),(7.27,9.28)): [s.bx(x0,x1,4.0,4.04,z,z+.04,STL,.002) for z in(.35,.62,1.05)]; [s.bx(q-.02,q+.02,4.0,4.04,ZF,1.09,STL,.002) for q in np.linspace(x0+.05,x1-.05,5)]
        with s.at(X0+.03,.9,0,pi/2):                         # ticket machines in the left wall
            s.bx(0,2.2,-.03,.10,ZF,2.3,mt('paint',(226,228,226),.4),.01); s.pic('map',.35,1.85,1.60,2.24,-.036,.8,1.);
            for i in range(3): s.bx(.12+i*.70,.68+i*.70,-.10,.0,.75,1.50,mt('paint',(60,66,70),.4),.01); s.pic('ticket',.16+i*.70,.64+i*.70,.95,1.46,-.105,.8,1.,.3)
        for y in np.arange(1.2,10,1.75):
            for x in(2.7,5.1,7.5): z=top(x)-.03; s.lathe((x,y,z),(0,0,-1),[(0,.03),(.085,.03),(.10,.02),(.10,-.03)],[mt('@white',(244,248,255),.4,0,6.,0.),WHT,WHT],16)
        for x in(3.4,6.8):
            for y in np.arange(.9,10.2,1.45): z=top(x)-.05; s.bx(x-.09,x+.09,y-.62,y+.62,z-.03,z+.09,WHT,.003); s.bx(x-.06,x+.06,y-.60,y+.60,z-.038,z-.028,mt('@white',(244,248,255),.4,0,6.,26.),0)
        [poster(s,k,2.0+i*.0,1.25,1.0,10.38,.4) for i,k in enumerate(('p_event',))]; poster(s,'p_event',8.3,1.25,1.0,10.38,.3)
        with s.at(X1-.03,3.0,0,-pi/2): [poster(s,k,-.6+.95*i,1.2,1.05,-.0) for i,k in enumerate(('p_music','p_event'))]
        s.bx(7.9,8.7,5.4,6.6,ZF,1.3,mt('paint',(214,218,220),.35),.01); s.bx(7.95,8.65,5.36,5.40,1.3,2.2,GLD,0); s.bx(7.9,8.7,5.34,6.6,2.2,2.30,WHT,.005); [s.bx(q-.02,q+.02,5.36,5.40,1.28,2.24,STL,0) for q in(7.92,8.68)]; [s.bx(q-.02,q+.02,6.54,6.58,1.28,2.24,STL,0) for q in(7.92,8.68)]
    return s
def toori():
    s=SM(20); DP=13.; masonry(s,mt('plaster',(232,226,206)),mt('plaster',(212,206,190)),floor=PAVE,back=None,depth=DP,vg=.51); apron(s); s.pic('exit',4.7,5.5,3.62,4.02,.30,1.5,2.); s.bx(4.68,5.52,.302,.42,3.60,4.04,WHT,.004); s.tube([(5.1,.36,4.02),(5.1,.36,4.60)],.012,IRN,5)
    downpipe(s,.12); walllamp(s,.42,2.9); walllamp(s,9.78,2.9); poster(s,'p_no',9.76,1.2,.75,-.006); cables(s,.5,9.7,0,5.10,5,10); condenser(s,8.9,-.04,4.42,0)
    for i,(x,c) in enumerate(((7.4,(60,90,130)),(8.05,(150,150,150)),(8.7,(40,40,44)))): bike(s,x,1.0,ZF,pi/2+.03*i,mt('paint',c,.35),i!=1)
    bin_(s,9.0,2.4,ZF,BLU)
    with s.lay('in'):
        backwall(s,DP-.05,mt('plaster',(120,112,104))); s.pic('tenant',4.0,6.2,1.7,2.8,DP-.12,1.5,3.); s.bx(3.96,6.24,DP-.115,DP-.04,1.66,2.84,IRN,.004); s.bx(3.2,7.0,DP-.10,DP-.04,ZF,1.5,mt('woodd'),.004)
        for y in(1.6,4.2,6.8,9.4,12.0): s.tube([(3.4,y,top(3.4)-.0),(3.4,y,3.55)],.010,IRN,4); s.tube([(6.8,y,top(6.8)),(6.8,y,3.55)],.010,IRN,4); s.tube([(3.4,y,3.55),(6.8,y,3.55)],.016,IRN,5); tubelamp(s,5.1,y,3.44,1.4,0,False,3.56)
        with s.at(X0+.02,1.2,0,pi/2):                        # small bar along the left wall of the passage, seen as one walks in
            s.wall(rc(0,ZF,4.8,2.5)-rc(1.9,ZF,2.9,2.05)-rc(.3,.95,1.6,1.9)-rc(3.2,.95,4.5,1.9),FR(-.30),mt('woodd',(220,190,170)),.4,to=(0,-1,0)); s.bx(-.02,4.82,-.34,.0,2.48,2.60,GNK,.004); [s.bx(a,a+.03,-.30,.0,ZF,2.5,GNK,0) for a in(-.02,4.79)]; swing(s,1.9,2.9,2.05,-.28,RED); [(sash(s,a,a+.65,.95,1.9,-.29,GNK,2,3,.04,.03),s.bx(a-.02,a+.67,-.274,-.262,.93,1.92,mt('@shoji',(255,226,170),.8,0,1.5,3.),0)) for a in(.3,.95,3.2,3.85)]
            [s.bx(a+.29,a+.33,-.36+.0,-.02,2.56,2.60,GNK,0) for a in()]; [lantern(s,x,-.52,1.92,k,.15,.38,2.42) for x,k in((.35,'l_sake'),(1.25,'l_oden'),(3.35,'l_sake'),(4.4,'l_oden'))]; s.bx(.1,4.7,-.56,-.48,2.41,2.45,GNK,0); [s.bx(q-.015,q+.015,-.52,-.28,2.41,2.45,GNK,0) for q in(.15,2.4,4.65)]
        astand(s,2.0,.6,ZF,'c_bar',.5,1.0,.66); [stool(s,2.1,y,ZF,.44) for y in(3.2,4.9)]; ctable(s,2.05,4.05,ZF,0,RED)
        with s.at(X1-.02,6.4,0,-pi/2): [poster(s,k,-3.1+.75*i,1.15+.1*(i%2),.9,-.02) for i,k in enumerate(('p_event','p_music','p_beer','p_event','p_rec','p_high'))]; s.bx(-3.6,1.4,-.012,.012,1.0,2.25,mt('woodl',(190,170,150)),0)
        [crate(s,9.05,6.4+.5*i,ZF+.31*j,(YEL,RED)[(i+j)%2],pi/2) for i in range(3) for j in range(3-i)]; pipe(s,[(8.74,.2,2.9),(8.74,DP-.1,2.9)],.045); pipe(s,[(1.42,.2,2.9),(1.42,DP-.1,2.9)],.032)
        [(s.bx(8.68,8.86,y-.015,y+.015,2.85,2.95,IRN,0),s.bx(1.36,1.50,y-.015,y+.015,2.86,2.94,IRN,0)) for y in np.arange(.8,12.8,1.5)]
    return s
def kura():
    s=SM(21); masonry(s,PLAS,floor=None,back=None,depth=1.2); apron(s); infill(s,.30,[],mt('plaster',(186,182,170)),(.9,mt('conc',(196,192,184))))
    shutter(s,1.25,4.35,ZF+.05,2.45,.27,GRY); shutter(s,4.85,6.65,ZF+.05,2.45,.27,mt('paint',(126,140,132),.5)); s.bx(2.39,3.21,.236,.262,1.34,1.68,WHT,0); s.pic('kanban_j',2.4,3.2,1.35,1.67,.234); poster(s,'p_no',5.75,1.3,.62,.255); poster(s,'p_rec',4.60,1.25,.55,.295)
    s.bx(2.15,4.40,.05,.32,2.83,3.28,mt('paint',(170,66,54),.8),.006); s.pic('f_bar',2.18,4.37,2.85,3.26,.046,0,tint=(150,146,140))
    vending(s,7.35,.02,ZP,'vend_w'); vending(s,8.40,.02,ZP,'vend_r'); s.bx(6.84,8.92,.02,.30,ZP,.6,CONC,.004); tubelamp(s,7.9,-.05,2.52,1.3); [s.bx(q-.015,q+.015,-.07,.32,2.555,2.585,IRN,0) for q in(7.5,8.3)]; s.lamp((7.9,-.1,2.5),(.95,.97,1),1.1)
    bin_(s,9.12,-.30,ZP,mt('paint',(60,130,70),.5),.17,.66); bin_(s,9.52,-.30,ZP,BLU,.17,.66)
    for i,x in enumerate((1.2,2.1,8.2,9.05)): condenser(s,x,-.04 if x in(1.2,9.05) else -.04,4.42 if x in(1.2,9.05) else 4.98-.0,0) if x in(1.2,9.05) else None
    [condenser(s,x,.26,3.46 if 3<x<7.5 else 2.7,.30) for x in(4.6,5.5,6.4)]; exhaust(s,3.45,3.42,.30,5.3,.36); pipe(s,[(7.6,-.04,5.1),(7.6,-.04,4.75),(7.6,.2,4.3),(7.6,.26,3.9),(7.6,.26,2.7)],.04); meters(s,9.5,1.4,n=2); meters(s,.40,1.25,n=1,gas=True); cables(s,.5,9.7,0,5.10,5,12); cables(s,1.6,8.6,.30,2.60,3,13); downpipe(s,.12)
    [carton(s,.55+.02*i,-.32,ZP+.27*i,.48,.34,.27,.08*i) for i in range(3)]; carton(s,1.15,-.25,ZP,.40,.40,.34,.3); [crate(s,1.72,.0,ZP+.31*i,(RED,YEL,BLU)[i],.04*i) for i in range(3)]; bike(s,3.1,-.45,ZP,.03,mt('paint',(120,124,126),.4)); bike(s,5.2,-.50,ZP,pi-.05,mt('paint',(170,60,50),.4)); cone_(s,6.55,-.55,ZP); cone_(s,4.2,-.75,ZP); s.tube([(4.2,-.75,ZP+.62),(5.4,-.72,ZP+.56),(6.55,-.55,ZP+.62)],.016,mt('paint',(230,190,40),.5),6); s.bx(4.85,4.95,.24,.32,1.9,2.2,IVR,.004); walllamp(s,.42,2.95); upright(s,9.75,2.75,4.0,'u_oden',.32,em=.0)
    guard(s,.7,3.2,-3.05,ZP); return s
def ko():
    s=SM(22); masonry(s,mt('plaster',(214,208,196)),floor=FLOOR,back=None); apron(s); H=[(1.10,2.05,ZF,2.15),(2.25,4.75,.92,2.15),(5.35,9.15,ZF,2.35)]; infill(s,.40,H,mt('plaster',(222,216,202)),reveal=WHT); s.bx(4.92,5.18,.36,3.6,ZF,3.0,mt('plaster',(222,216,202)),.004)
    fascia(s,1.55,4.85,2.32,2.98,.20,'f_kutsu',em=1.5,pw=2.6,wall=.40,frame=WHT); fascia(s,5.35,8.30,2.52,3.11,.20,'f_hana',em=1.5,pw=2.6,wall=.40,frame=GRN); awning(s,5.25,9.05,.40,2.50,1.05,.42,[mt('paint',(232,150,170),.8),mt('paint',(246,242,236),.8)],14); counter(s,2.25,4.75,.12,.62,ZF,.92,GN,mt('paint',(36,82,160),.5),.10); swing(s,1.12,2.03,2.13,.46,mt('paint',(60,100,160),.45),False); s.bx(1.3,1.85,.42,.435,1.15,1.95,GLD,0)
    for i in range(9): shoe(s,2.42+.27*i,.36,ZF+.92,i)
    for j in range(3):                                       # stepped stand with buckets of flowers
        s.bx(5.45,9.05,-.95+.42*j,-.53+.42*j,ZP,ZP+.04+.22*j,mt('woodl',(214,186,150)),.004)
        for i in range(9): x=5.68+.39*i; bucket(s,x,-.74+.42*j,ZP+.04+.22*j,(i*2+j*3)%6)
    plant(s,9.62,-.40,ZP,.20,1.2,90); plant(s,5.2,-1.25,ZP,.16,.7,60,fl=[(250,190,60),(250,250,246)]); walllamp(s,.42,2.9); walllamp(s,9.77,2.9); condenser(s,1.25,-.04,4.42,0); cables(s,.5,9.7,0,5.10,3,14); downpipe(s,.12); poster(s,'p_event',9.77,1.35,.8,-.006); nobori(s,.55,-.8,ZP,'b_eigyo',2.25); meters(s,.55,1.0,n=1)
    with s.lay('in'):
        ceiling(s,.5,3.6,2.92,mt('plaster',(244,242,236))); lining(s,.5,3.6,ZF,2.95,mt('plaster',(236,230,214))); backwall(s,3.6,mt('plaster',(236,230,214)),z1=2.95)
        s.bx(2.2,4.8,3.5,3.59,1.0,2.7,mt('woodl',(220,200,170)),.003)                # board with keys
        for i in range(22):
            for j in range(9): x,z=2.32+i*.112,1.1+j*.17; s.cyl((x,3.505,z+.05),(x,3.47,z+.055),.004,STL,4); s.lathe((x,3.484,z+.025),(0,-1,0),[(0,0),(.018,0),(.018,.004),(0,.004)],STL if (i+j)%4 else mt('paint',(214,174,80),.3,.9),8); s.bx(x-.005,x+.005,3.480,3.484,z-.045,z+.012,STL if (i+j)%4 else mt('paint',(214,174,80),.3,.9),0)
        s.bx(1.1,4.8,2.5,3.1,ZF,ZF+.86,STD,.006); s.bx(1.5,2.2,2.6,3.05,ZF+.86,ZF+1.35,GRN,.02); s.lathe((1.6,2.55,ZF+1.15),(0,-1,0),[(0,0),(.14,0),(.14,.06),(0,.06)],STD,16); s.cyl((1.6,2.62,ZF+1.15),(1.6,2.5,ZF+1.15),.03,IRN,8); [shoe(s,2.5+.27*i,2.8,ZF+.86,i+3) for i in range(8)]; [shelf(s,1.0,2.15,3.6,z,0,.24,WHT) for z in(1.7,2.1)]; [shoe(s,1.15+.26*i,3.47,z,i+2) for i in range(4) for z in(1.7,2.1)]
        tubelamp(s,3.0,1.6,2.78,1.3,0,True,2.92); tubelamp(s,3.0,2.9,2.78,1.3,0,True,2.92); [tubelamp(s,x,y,2.78,1.3,0,False,2.92) for x in(6.2,8.2) for y in(1.7,2.9)]; bulbs(s,5.45,9.05,.10,2.42,7,.05); [pend(s,x,.95,2.06,2.92) for x in(6.3,7.25,8.2)]; pend(s,3.5,.9,2.0,2.92); s.bx(5.3,9.2,2.9,3.55,ZF,ZF+.80,WL,.005); [bucket(s,5.6+.42*i,3.2,ZF+.80,i%6) for i in range(9)]; [bucket(s,5.6+.42*i,1.9,ZF,(i+2)%6) for i in range(9)]; [poster(s,'p_event',6.0,1.75,.7,3.6)]; table(s,7.3,2.45,ZF,1.4,.5,.78,WL,0)
    return s
BRN_=mt('paint',(92,66,54),.55); BRD=mt('paint',(64,45,37),.6); CEM=mt('conc',(196,184,168)); CEM2=mt('plaster',(206,196,182))
def louv(s,x0,x1,z0,y,z1=9.):
    """dark brown upright slats that close the arch between x0 and x1, from z0 up to the vault"""
    s.wall(OPEN.intersection(rc(x0,z0,x1,z1)),FR(y+.05),BRD,.4,to=(0,-1,0)); s.wall(OPEN.intersection(rc(x0,z0,x1,z1)),FR(y+.10),BRD,.5,to=(0,1,0))
    for q in np.arange(x0+.09,x1-.03,.145):
        t=min(z1,top(q)-.02 if abs(q-XM)<SP/2 else HS)
        if t-z0>.15: s.bx(q-.038,q+.038,y-.012,y+.052,z0+.005,t,BRN_,0)
    [s.bx(max(x0,X0+.01),min(x1,X1-.01),y-.02,y+.052,q,q+.05,BRN_,0) for q in((z0+.01,) if z0>1 else (ZF,2.1)) if q<z1]
def sb_wall(s,floor,depth,back=None): masonry(s,CEM2,CEM2,face=CEM,floor=floor,back=back,depth=depth); apron(s)
def sbin(k='sb_h'):
    """gate of the station: slats on both sides, green board over the way in, ticket gates behind"""
    s=SM(31); V_=mt('paint',(236,238,234),.55); sb_wall(s,mt('tile3',(196,192,184),.32),10.5); A,B=2.85,7.35
    louv(s,X0,A,ZF,.16); louv(s,B,X1,ZF,.16); louv(s,A,B,3.72,.16); [s.bx(q-.07,q+.07,.10,.34,ZF,3.72,BRD,.006) for q in(A,B)]; s.bx(A-.07,B+.07,.10,.34,2.88,3.74,BRD,.006); s.bx(A+.10,B-.10,-.02,.12,2.98,3.60,mt('paint',(22,106,60),.45),.008); s.pic(k,A+.14,B-.14,3.02,3.56,-.026,1.1,2.2,.3)
    s.pic('sb_x',1.22,2.55,2.12,2.50,.128,1.0,1.4,.3); s.bx(1.20,2.57,.13,.15,2.10,2.52,BLK,.002); [poster(s,q,x,1.0,.95,.142) for q,x in(('p_event',7.95),('p_music',8.75))]; poster(s,"p_no",1.55,.95,.8,.142); [walllamp(s,x,2.55) for x in(.42,9.78)]; downpipe(s,.12); cables(s,.5,9.7,0,5.12,2,9)
    Y=np.arange(-3.0,3.0,.3); [s.sign('tact_d' if k==0 or k==len(Y)-1 else 'tact_l',(5.0,y,(ZF if y>-.1 else ZP)+.004),(5.3,y,(ZF if y>-.1 else ZP)+.004),(5.3,y+.3,(ZF if y>-.1 else ZP)+.004),(5.0,y+.3,(ZF if y>-.1 else ZP)+.004),rough=.7) for k,y in enumerate(Y)]
    with s.lay('in'):
        backwall(s,10.4,V_); s.pic('mosaic',2.6,7.6,1.0,3.0,10.36,0,rough=.25); s.bx(2.5,7.7,10.365,10.41,.9,3.1,STL,.006)
        for i in range(6): x=3.05+i*.82; s.bx(x-.10,x+.10,4.3,6.0,ZF,1.12,STL,.03); s.bx(x-.085,x+.085,4.34,5.96,1.12,1.14,mt('paint',(40,44,48),.25),.006); s.pic('gate',x-.085,x+.085,.72,1.08,4.294,.9,1.); s.bx(x-.06,x+.06,4.285,4.30,.55,.66,mt('@bulb',(90,230,130),.3,0,2.2,3.),0)
        for i in range(5): x=3.46+i*.82; [s.bx(x+e*.17-.13,x+e*.17+.13,5.10,5.13,.52,1.0,mt('paint',(60,170,96),.4),.006) for e in(-1,1)]
        for x0,x1 in((.92,2.93),(7.27,9.28)): [s.bx(x0,x1,5.0,5.04,z,z+.04,STL,.002) for z in(.35,.62,1.05)]; [s.bx(q-.02,q+.02,5.0,5.04,ZF,1.09,STL,.002) for q in np.linspace(x0+.05,x1-.05,5)]
        with s.at(X0+.03,1.6,0,pi/2):
            s.bx(0,2.2,-.03,.10,ZF,2.3,mt('paint',(226,228,226),.4),.01); s.pic('map',.35,1.85,1.60,2.24,-.036,.8,1.)
            for i in range(3): s.bx(.12+i*.70,.68+i*.70,-.10,.0,.75,1.50,mt('paint',(60,66,70),.4),.01); s.pic('ticket',.16+i*.70,.64+i*.70,.95,1.46,-.105,.8,1.,.3)
        for y in np.arange(1.2,10,1.75):
            for x in(2.7,5.1,7.5): z=top(x)-.03; s.lathe((x,y,z),(0,0,-1),[(0,.03),(.085,.03),(.10,.02),(.10,-.03)],[mt('@white',(244,248,255),.4,0,6.,0.),WHT,WHT],16)
        for x in(3.4,6.8):
            for y in np.arange(.9,10.2,1.45): z=top(x)-.05; s.bx(x-.09,x+.09,y-.62,y+.62,z-.03,z+.09,WHT,.003); s.bx(x-.06,x+.06,y-.60,y+.60,z-.038,z-.028,mt('@white',(244,248,255),.4,0,6.,26.),0)
    return s
def sbka(): return sbin('sb_k')
def sbpan():
    """arch closed with slats, a steel door and a case for posters"""
    s=SM(32); sb_wall(s,PAVE,.5); louv(s,X0,X1,ZF,.16); s.bx(7.0,8.1,.10,.18,ZF,2.18,mt('paint',(116,112,106),.5),.006); s.bx(7.92,7.98,.06,.10,1.02,1.10,STL,.002); s.cyl((7.95,.07,1.06),(7.95,.045,1.06),.02,STL,10)
    s.bx(2.4,5.3,.08,.15,.95,2.12,STD,.006); [poster(s,k,2.95+i*.92,1.03,1.02,.075) for i,k in enumerate(('p_event','p_rec','p_music'))]; s.bx(4.1,6.1,.10,.15,2.62,3.0,BLK,.004); s.pic('sb_x',4.35,5.85,2.63,2.99,.094,.9,1.4,.3)
    [walllamp(s,x,2.55) for x in(.42,9.78)]; downpipe(s,.12); cables(s,.5,9.7,0,5.12,3,4); condenser(s,8.9,-.04,4.42,0); return s
def sbshop():
    """shop inside the arch behind full glass in black frames, warm light"""
    s=SM(33); sb_wall(s,FLOOR,D0); F=BLK; s.bx(X0,X1,.30,.46,2.52,2.62,F,.004); [s.bx(q-.03,q+.03,.34,.42,ZF,2.56,F,.002) for q in(X0+.03,X1-.03)]
    for a,b in((.89,2.6),(2.6,4.2),(6.0,7.6),(7.6,9.31)): sash(s,a,b,ZF,2.54,.38,F,1,1,.05,.05)
    s.bx(4.2,6.0,.36,.40,2.42,2.54,F,.002); reg=OPEN.intersection(rc(0,2.62,P,9)); s.wall(reg,FR(.38),BLK,.4,to=(0,-1,0)); s.wall(reg,FR(.44),WHT,.6,to=(0,1,0)); s.bx(3.0,7.2,.16,.38,2.86,3.98,mt('paint',(26,26,28),.4),.01); s.pic('sb_x',3.05,7.15,2.88,3.96,.154,1.2,2.6,.3)
    [walllamp(s,x,2.55) for x in(.42,9.78)]; downpipe(s,.12); cables(s,.5,9.7,0,5.12,3,6); [plant(s,x,.02,ZP,.17,h,56,fl=None) for x,h in((1.3,.7),(8.9,.6))]; astand(s,6.7,-.7,ZP,'c_osu',.15,1.0,.66)
    with s.lay('in'):
        W_=mt('plaster',(232,220,198)); ceiling(s,.5,D0,2.86,mt('woodl',(236,214,184))); lining(s,.5,5.8,ZF,2.9,W_); backwall(s,5.8,W_,z1=2.9)
        for z in(.55,.95,1.35,1.75): shelf(s,1.1,4.4,5.8,z,26,d=.32); shelf(s,5.8,9.1,5.8,z,26,d=.32)
        for x0,x1,y in((1.3,3.6,2.2),(6.6,8.9,2.2),(3.4,6.8,4.1)):
            s.bx(x0,x1,y-.45,y+.45,ZF,.86,mt('woodl',(214,180,138)),.006); s.bx(x0-.03,x1+.03,y-.48,y+.48,.86,.90,GN,.004); s.pic('sb_m',x0+.3,x1-.3,.36,.78,y-.4545,.5,.5)
            for i in range(int((x1-x0)/.27)): c=[(236,214,170),(196,90,60),(120,150,80),(240,236,226),(150,96,60)][(i*3+int(x0))%5]; s.bx(x0+.06+i*.27,x0+.27+i*.27,y-.38,y-.10,.90,.96+.03*(i%3),mt('paint',c,.6),.006); s.bx(x0+.08+i*.27,x0+.25+i*.27,y+.05,y+.34,.90,.98+.02*(i%2),mt('paint',(c[2],c[0],c[1]),.6),.006)
        for x in(1.9,3.5,5.1,6.7,8.3):
            for y in(1.3,3.1): pend(s,x,y,2.15,2.86,1)
        for i,k in enumerate(('p_event','p_rec')): poster(s,k,4.75+.75*i,1.2,.95,5.8,.3)
    return s
def shoe(s,x,y,z,k):
    c=[(40,28,22),(16,16,17),(120,72,40),(170,30,40),(60,40,30),(230,226,216)][k%6]; m=mt('paint',c,.22)
    for e in(-.045,.045): s.bx(x+e-.036,x+e+.036,y-.13,y+.13,z,z+.018,BLK,.004); s.bx(x+e-.033,x+e+.033,y-.125,y+.0,z+.014,z+.060,m,.022); s.bx(x+e-.033,x+e+.033,y-.02,y+.125,z+.014,z+.105,m,.018); s.bx(x+e-.021,x+e+.021,y+.03,y+.11,z+.100,z+.108,mt('paint',(190,160,120),.7),0)
def flower(s,c,ax,col,kind):
    """kind 0 daisy, 1 rose, 2 tulip"""
    u=ax.orthogonal().normalized(); w=ax.cross(u); D=lambda a:u*math.cos(a)+w*math.sin(a); q=lambda k:mt('paint',tuple(int(min(255,v*k)) for v in col),.75)
    if kind==0:
        for i in range(9): a=i*.698; s.f([c,c+D(a-.26)*.030+ax*.004,c+D(a)*.044+ax*.002,c+D(a+.26)*.030+ax*.004],q(1 if i%2 else .88)); s.f([c-ax*.001,c+D(a+.26)*.030+ax*.003,c+D(a)*.044+ax*.001,c+D(a-.26)*.030+ax*.003],q(.7))
        s.lathe(c-ax*.002,ax,[(.013,0),(.011,.009),(0,.012)],mt('paint',(236,190,50),.8),6)
    elif kind==1:
        for r,h,n,f,o in((.036,.012,6,1.,0),(.027,.022,5,.90,.4),(.017,.028,4,.78,.9)):
            for i in range(n): a=i*2*pi/n+o; b=pi/n*1.25; p=[c+D(a-b)*r*.45,c+D(a+b)*r*.45,c+D(a+b*.8)*r+ax*h*.8,c+D(a)*r*1.12+ax*h,c+D(a-b*.8)*r+ax*h*.8]; s.f(p,q(f)); s.f(p[::-1],q(f*.8))
    else:
        for i in range(6): a=i*1.047; b=.62; p=[c+D(a)*.006,c+D(a+b)*.022+ax*.018,c+D(a)*.019+ax*.050,c+D(a-b)*.022+ax*.018]; s.f(p,q(1 if i%2 else .85)); s.f(p[::-1],q(.75))
def fish_(s,x,y,z,rz,L=.30,col=(170,180,190),back=(70,96,120),sl=0):
    """whole fish lying on its side"""
    n=10; R=[(.0,.03),(.05,.10),(.14,.165),(.30,.21),(.48,.20),(.66,.14),(.80,.075),(.88,.045)]; m=mt('paint',col,.16); d=mt('paint',back,.18)
    with s.at(x,y,z,rz):
        s.part(); ring=lambda t,r:[(t*L-.5*L,math.cos(a)*r*L,sl*(t-.5)*L+max(0,.42*r*L*(1+math.sin(a)))) for a in[i*2*pi/n for i in range(n)]]; P_=[ring(*q) for q in R]
        for A,B in zip(P_,P_[1:]):
            for i in range(n): j=(i+1)%n; s.f([A[i],A[j],B[j],B[i]],d if A[i][1]>.09*L or A[j][1]>.09*L else m)
        s.f(P_[0][::-1],m); s.f(P_[-1],m); t=(R[-1][0]-.5)*L; h=.03*L+sl*t
        for e in(1,-1): q=[(t-.01,0,h),(t+.13*L,e*.16*L,h),(t+.09*L,0,h)]; q=q if e<0 else q[::-1]; s.f(q,d); s.f(q[::-1],d)
        s.lathe((-.40*L,.035*L,.42*.13*L*1.9-sl*.4*L),(0,0,1),[(0,0),(.017*L,.001),(0,.004)],BLK,6)
def bucket(s,x,y,z,k):
    s.lathe((x,y,z),(0,0,1),[(0,0),(.085,0),(.115,.24),(.120,.245),(.110,.23),(0,.20)],(STL,mt('paint',(90,130,110),.5),WHT)[k%3],12); R=s.rg; col=[((236,70,90),(250,120,130)),((250,250,246),(250,240,190)),((250,190,60),(246,140,40)),((200,120,210),(170,90,190)),((250,170,190),(240,110,150)),((90,110,210),(150,160,240))][k]; s.part()
    for i in range(9): a=i*2.4; q=.03+.075*math.sqrt(i/9); t=V((x+math.cos(a)*q*1.25,y+math.sin(a)*q*1.25,z+.40+.10*R.random())); s.tube([(x+math.cos(a)*q*.4,y+math.sin(a)*q*.4,z+.18),t],.004,mt('paint',(70,130,60),.7),3); flower(s,t,V((math.cos(a)*.45,math.sin(a)*.45,1)).normalized(),col[i%2],k%3)
    for i in range(7): a=i*.9+.4; b=V((x+math.cos(a)*.02,y+math.sin(a)*.02,z+.22)); t=V((x+math.cos(a)*.14,y+math.sin(a)*.14,z+.34+.05*(i%3))); u=V((-math.sin(a),math.cos(a),0))*.022; m=mt('paint',(66,120,56),.6); c=b.lerp(t,.6); s.f([b,c+u,t,c-u],m); s.f([b,c-u,t,c+u],m)
NVY=mt('paint',(34,50,96),.2)
ALL=dict(yaki=yaki,soba=soba,saka=saka,bar=bar,kissa=kissa,chuka=chuka,kaisen=kaisen,curry=curry,eki=eki,toori=toori,kura=kura,ko=ko,sbin=sbin,sbka=sbka,sbpan=sbpan,sbshop=sbshop)
from shops_front import mise_a,mise_b,mise_c,mise_d
ALL.update(mise_a=mise_a,mise_b=mise_b,mise_c=mise_c,mise_d=mise_d)
if __name__=='__main__':
    import time,pickle
    a=sys.argv[1:]; opt=lambda k,d:a[a.index(k)+1] if k in a else d; names=[q for q in a if q in ALL] or list(ALL); spp=int(opt('--spp','160')); D=opt('--dir',ROOT+'/out/shops'); os.makedirs(D,exist_ok=True)
    for n in names:
        t=time.time(); s=ALL[n](); tri=sum(len(f[0])-2 for f in s.FA); fl=floating(s) if '--check' in a else []; print(n,'parts',s.pid,'tris',tri,'lamps',len(s.glow),'hanging in the air:',len(fl)); [print('   ',f) for f in fl[:14]]
        if '--nobake' in a: continue
        bake(s,spp); pickle.dump(dict(FA=[(  [tuple(v) for v in q],uv,m,l,p,c) for q,uv,m,l,p,c in s.FA],CN=[[tuple(v) for v in c] for c in s.CN],L=s.L,glow=s.glow,ROAD=s.ROAD,MT=MT),open(f'{D}/{n}.pkl','wb')); print('   baked in %.0f s'%(time.time()-t),flush=True)
