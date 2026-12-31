"""Building kit for the shops under the brick viaduct: mesh with sheet textures, furniture and fittings, light bake, check for floating parts, GLB writer.
Module frame: x along the wall 0..P (left to right as seen from the street), y into the shop (the street is at -y), z up from the road surface. Metres."""
import sys,os,math,json,random,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
from contextlib import contextmanager
from shapely.geometry import Polygon,box as rc,LineString,Point
from shapely.ops import unary_union
from shapely.prepared import prep
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
AT=json.load(open(ROOT+'/src/shop_atlas.json')); TILE=AT['tile']; TILE['tile3']=dict(TILE['wtile'],W=6.); SIGN=AT['sign']; AVG=AT['avg']; MT={}; pi=math.pi
def mt(tex='paint',tint=(255,255,255),rough=None,metal=0,em=0,pw=None,swap=False,alpha=1.):
    """a surface: sheet texture ('@name' = a sign), tint (sRGB), shine, lamp (em: how bright it looks, pw: how much light it gives)"""
    k='|'.join(map(str,(tex,tint,rough,metal,em,pw,swap,alpha)))
    if k not in MT:
        t=TILE.get(tex); a=t['avg'] if t else AVG[tex[1:]]; c=tuple((v/255)**2.2 for v in tint); r=rough if rough is not None else (t['rough'] if t else .55)
        MT[k]=dict(tex=tex,tint=c,rough=max(.03,r),metal=metal or (t['metal'] if t and tint==(255,255,255) else 0),em=em,pw=em if pw is None else pw,swap=swap,avg=tuple(min(.92,x*y) for x,y in zip(a,c)),alpha=alpha)
    return k
def tuv(tex,ab,off,swap=False):
    t=TILE[tex]; W=t['W']; ab=[(b,a) for a,b in ab] if swap else ab; r=[]
    for i in(0,1):
        q=[(p[i]+off[i])/W for p in ab]; f=math.floor(min(q)+1e-6); q=[v-f for v in q]
        if max(q)>1+1e-6: m=min(q); q=[v-m for v in q]; m=max(q); q=[v/m for v in q] if m>1 else q
        r.append(q)
    u0,v0,du,dv=t['uv']; return [(u0+a*du,v0+b*dv) for a,b in zip(*r)]
def suv(name,uv): u0,v0,du,dv=SIGN[name][:4]; return [(u0+a*du,v0+b*dv) for a,b in uv]
fnormal=lambda q:sum(((q[i-1]-q[0]).cross(q[i]-q[0]) for i in range(len(q))),V((0,0,0)))
class SM(MB):
    def __init__(s,seed=1): super().__init__(); s.FA=[]; s.layer='shell'; s.pid=0; s.o2=(0,0); s.rg=random.Random(seed); s.long=0; s.glow=[]; s.free=set()
    def part(s): s.pid+=1; s.o2=(s.rg.random()*7,s.rg.random()*7)
    def f(s,p,mat,uv=None,e=None):
        q=[V(a) for a in p]; e=list(e) if e else None
        if s.T is not None: q=[s.T@a for a in q]
        uv=list(uv) if uv else None
        if s.fl: q=q[::-1]; uv=uv[::-1] if uv else None; e=e[::-1] if e else None
        k=[i for i in range(len(q)) if (q[i]-q[i-1]).length>2e-5]
        if len(k)<3: return
        q=[q[i] for i in k]; uv=[uv[i] for i in k] if uv else None; e=tuple(e[i] for i in k) if e else 1; m=MT[mat]; N=fnormal(q)
        if N.length<1e-9: return
        if m['tex'][0]=='@':
            if uv is None or max(max(map(abs,a)) for a in uv)>1.001: uv=[(.5,.5)]*len(q)
            uv=suv(m['tex'][1:],uv)
        else:
            a=[abs(c) for c in N]; ab=[(c.x,c.y) for c in q] if a[2]>=max(a[0],a[1]) else [(c.x,c.z) for c in q] if a[1]>=a[0] else [(c.y,c.z) for c in q]
            sw=m['swap']
            if m['tex']=='grain': sw^=(s.long==2 and a[2]<max(a[0],a[1])) or (s.long==1 and a[2]>=max(a[0],a[1]))
            uv=tuv(m['tex'],ab,s.o2,sw)
        s.FA.append((q,uv,mat,s.layer,s.pid,e))
    def raw(s,q,uv,mat):
        q=[V(a) for a in q]
        if s.T is not None: q=[s.T@a for a in q]
        if s.fl: q=q[::-1]; uv=uv[::-1]
        s.FA.append((q,uv,mat,s.layer,s.pid,1))
    def box(s,c,d,mat,b=0.003,top=None): s.long=max(range(3),key=lambda i:d[i]); super().box(c,d,mat,b,top); s.long=0
    def bx(s,x0,x1,y0,y1,z0,z1,mat,b=.003,top=None): s.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),abs(z1-z0)),mat,b,top)
    @contextmanager
    def at(s,x=0,y=0,z=0,rz=0,rx=0,ry=0): o=s.push(Matrix.Translation(V((x,y,z)))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(ry,4,'Y')); yield s; s.pop(o)
    @contextmanager
    def lay(s,l): o=s.layer; s.layer=l; yield s; s.layer=o
    def wall(s,reg,fr,mat,g=.255,to=None,off=(0,0),swap=False,keep=True):
        """flat or bent sheet of any outline (shapely, metres), cut into cells so that the baked light has somewhere to live; to: the side it is seen from"""
        s.pid+=1; m=MT[mat]; t=TILE[m['tex']]; W=t['W']; k=max(1,round(W/g)); g=W/k; pr=prep(reg); a0,b0,a1,b1=reg.bounds; u0,v0,du,dv=t['uv']; swap^=m['swap']
        for i in range(math.floor((a0+off[0])/g+1e-6),math.ceil((a1+off[0])/g-1e-6)):
            for j in range(math.floor((b0+off[1])/g+1e-6),math.ceil((b1+off[1])/g-1e-6)):
                c=rc(i*g-off[0],j*g-off[1],(i+1)*g-off[0],(j+1)*g-off[1]); q=c if pr.contains(c) else reg.intersection(c)
                for h in (q.geoms if hasattr(q,'geoms') else [q]):
                    if h.geom_type!='Polygon' or h.area<2e-5: continue
                    h=h.simplify(1e-4); R=[list(r.coords)[:-1] for r in [h.exterior]+list(h.interiors)]; L=[p for r in R for p in r]
                    if len(L)==4 and len(R)==1 and h.convex_hull.area-h.area<1e-7: T=[range(4)]
                    else: T=[t_ for t_ in tessellate_polygon([[V((*p,0)) for p in r] for r in R])]
                    for t_ in T:
                        ab=[L[n] for n in t_]; pts=[V(fr(*p)) for p in ab]; uv=[((a+off[0])/W-i//k,(b+off[1])/W-j//k) for a,b in ab]
                        if swap: uv=[(b,a) for a,b in uv]
                        N=fnormal(pts)
                        if N.length<1e-10: continue
                        if to is not None:
                            c_=sum(pts,V((0,0,0)))/len(pts); w=to(c_) if callable(to) else V(to)
                            if N.dot(w)<0: pts=pts[::-1]; uv=uv[::-1]
                        s.raw(pts,[(u0+a*du,v0+b*dv) for a,b in uv],mat)
    def sign(s,k,a,b,c,d,em=0,pw=None,rough=.5,tint=(255,255,255),back=False):
        m=mt('@'+k,tint,rough,0,em,pw); s.part(); s.f([a,b,c,d],m,[(0,0),(1,0),(1,1),(0,1)])
        if back: s.f([b,a,d,c],m,[(0,0),(1,0),(1,1),(0,1)])
    def pic(s,k,x0,x1,z0,z1,y,em=0,pw=None,rough=.5,tint=(255,255,255)): s.sign(k,(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),em,pw,rough,tint)
    def lamp(s,p,col=(1,.72,.42),size=.9): p=V(p); p=s.T@p if s.T is not None else p; s.glow.append([round(v,3) for v in p]+list(col)+[size])

# ================= common surfaces =================
BRICK=mt('brick'); STONE=mt('stone'); CONC=mt('conc'); PLAS=mt('plaster'); PAVE=mt('pave'); FLOOR=mt('floor'); WT=mt('wtile'); WD=mt('woodd'); WL=mt('woodl'); GN=mt('grain'); GND=mt('grain',(150,112,88)); GNK=mt('grain',(96,72,62)); GNR=mt('grain',(210,110,80)); CORR=mt('corr'); CORB=mt('corr',(176,120,92))
WHT=mt('paint',(238,238,234)); GRY=mt('paint',(150,152,150)); DGR=mt('paint',(74,76,76)); BLK=mt('paint',(30,30,31),.5); IVR=mt('paint',(226,220,202)); STL=mt('paint',(196,198,200),.32,.9); STD=mt('paint',(120,122,124),.42,.8); IRN=mt('paint',(62,60,58),.6,.5); PIPE=mt('paint',(168,166,158),.5); RED=mt('paint',(178,34,28),.4); REDV=mt('paint',(168,30,34),.35); GRN=mt('paint',(40,86,62),.5); TEAL=mt('paint',(36,92,92),.45); BLU=mt('paint',(36,82,160),.45); YEL=mt('paint',(238,186,34),.45); ORG=mt('paint',(222,104,30),.5); GIRD=mt('paint',(188,138,128),.6); BRN=mt('paint',(92,62,44),.6); GLS=mt('paint',(196,214,206),.05,alpha=.16); GLD=mt('paint',(60,70,66),.05,alpha=.45); RUB=mt('paint',(26,26,27),.8); CARD=mt('paint',(186,146,102),.9); FOAM=mt('paint',(244,246,246),.7); SKIN=mt('paint',(222,180,150),.7)
TUBE=mt('@white',(255,250,238),.4,0,9.,70.); TUBC=mt('@white',(238,246,255),.4,0,9.,70.); BULB=mt('@bulb',(255,214,150),.4,0,11.,900.); BULS=mt('@bulb',(255,206,140),.4,0,10.,420.); SPOT=mt('@white',(255,226,180),.4,0,11.,1500.); GLOW=mt('@bulb',(255,210,150),.6,0,3.4,3.4)
ZP,ZF=.12,.14                                              # pavement, shop floor
# ================= fittings =================
def lantern(s,x,y,z,k,r=.17,h=.44,top=None,em=2.1,n=16,cyl=False):
    """paper lantern, bottom at z, hung from `top`"""
    m=mt('@'+k,(255,255,255),.7,0,em,em*3.4); g=lambda a:.42+.85*math.exp(-((a-.46)/.27)**2); s.part(); R=[(r*.62,0),(r*.86,.10),(r*.98,.28),(r,.5),(r*.98,.72),(r*.86,.90),(r*.62,1)] if not cyl else [(r*.94,0),(r,.03),(r,.97),(r*.94,1)]
    if cyl: R=[(r*.94,0)]+[(r*(1 if i%2 else .985),i/14) for i in range(1,14)]+[(r*.94,1)]
    for (r0,a0),(r1,a1) in zip(R,R[1:]):
        for i in range(n):
            t0,t1=i/n*2*pi-pi,(i+1)/n*2*pi-pi; p=lambda q,t,a:(x+q*math.cos(t),y+q*math.sin(t),z+a*h); s.f([p(r0,t0,a0),p(r0,t1,a0),p(r1,t1,a1),p(r1,t0,a1)],m,[(i/n,a0),((i+1)/n,a0),((i+1)/n,a1),(i/n,a1)],(g(a0),g(a0),g(a1),g(a1)))
    for a,b in((z-.022,z+.004),(z+h-.004,z+h+.022)): s.cyl((x,y,a),(x,y,b),r*.66 if not cyl else r*.96,BLK,12)
    if top: s.tube([(x,y,z+h+.01),(x,y,top)],.006,BLK,4)
    s.lamp((x,y,z+h/2),(1,.36,.20) if 'jizake' not in k and 'kaisen' not in k and 'plain' not in k else (1,.78,.5),r*6)
def noren(s,x0,x1,z,drop,k,y,n=None,wave=.03,pole=True):
    """short curtain in strips on a pole"""
    if pole: s.cyl((x0-.08,y,z+.012),(x1+.08,y,z+.012),.013,GND,8); [s.bx(q-.012,q+.012,y-.02,y+.10,z-.004,z+.03,GND,.002) for q in(x0-.05,x1+.05)]
    n=n or max(2,round((x1-x0)/.38)); m=mt('@'+k,(255,255,255),.95); w=(x1-x0)/n; s.part()
    for i in range(n):
        a,b=x0+i*w+.006,x0+(i+1)*w-.006; ph=s.rg.random()*6; C=4; R=3
        g=lambda u,v:(a+(b-a)*u,y+wave*v*math.sin(ph+u*5.2)+.018*v*math.sin(ph*2+v*3),z-drop*v+.004*math.sin(u*7+ph)*v)
        for c in range(C):
            for r in range(R):
                q=[(c/C,(r+1)/R),((c+1)/C,(r+1)/R),((c+1)/C,r/R),(c/C,r/R)]; uv=[((i+u)/n,1-v) for u,v in q]; s.f([g(*t) for t in q],m,uv); s.f([g(*t) for t in q[::-1]],m,uv[::-1])
def fascia(s,x0,x1,z0,z1,y,k,d=.14,em=0,pw=None,frame=IRN,spots=0,wall=None):
    """sign board standing out from the wall by d (its face at y)"""
    s.bx(x0,x1,y,y+d,z0,z1,frame,.006); s.pic(k,x0+.02,x1-.02,z0+.02,z1-.02,y-.004,em,pw)
    if wall is not None and wall>y+d: [s.bx(q-.02,q+.02,y+d-.01,wall+.02,(z0+z1)/2-.02,(z0+z1)/2+.02,IRN,.002) for q in(x0+.3,x1-.3)]
    for i in range(spots):
        q=x0+(x1-x0)*(i+.5)/spots; spot(s,q,y+d*.5,z1-.01,y-.42)
def spot(s,x,y,z,yo,k=1,col=(1,.80,.55)):
    """swan-neck lamp above a sign, lighting it from yo in front"""
    s.tube([(x,y,z),(x,y-.02,z+.16),(x,(y+yo)/2,z+.23),(x,yo,z+.17)],.009,BLK,6)
    d=V((0,(y-yo)*.75,-.42)).normalized(); o=V((x,yo,z+.17)); s.lathe(o-d*.02,d,[(0,0),(.028,.0),(.034,.05),(.060,.12),(.056,.12),(.030,.055)],BLK,12); s.lathe(o+d*.055,d,[(0,0),(.030,.004),(.034,.03),(.020,.052),(0,.06)],SPOT if k else BULB,10); s.lamp(o+d*.09,col,.55)
def upright(s,x,z0,z1,k,w=.44,y=0,em=1.5,t=.13,pw=None):
    """box sign standing out from the wall at y, read from both sides"""
    a,b=y-.12-w,y-.12; s.bx(x-t/2,x+t/2,a-.012,b+.012,z0-.012,z1+.012,IRN,.004); e=t/2+.003
    s.sign(k,(x-e,b,z0),(x-e,a,z0),(x-e,a,z1),(x-e,b,z1),em,pw); s.sign(k,(x+e,a,z0),(x+e,b,z0),(x+e,b,z1),(x+e,a,z1),em,pw)
    for q in(z0+.12,z1-.12): s.bx(x-.016,x+.016,b,y+.03,q-.016,q+.016,IRN,.002)
    s.lamp((x,a,(z0+z1)/2),(1,.92,.78),.7)
def condenser(s,x,y,z,brk=None,w=.80,h=.60,d=.29):
    """outdoor unit, back at y (towards the wall), standing at height z; brk: wall it is bracketed to"""
    s.bx(x-w/2,x+w/2,y-d,y,z+.04,z+.04+h,IVR,.012); s.pic('grille',x-w/2+.01,x+w/2-.01,z+.05,z+.03+h,y-d-.003,rough=.6)
    for q in(-.27,.27): s.bx(x+q-.03,x+q+.03,y-d+.03,y-.03,z,z+.045,IRN,.002)
    if brk is not None:
        for q in(-.27,.27): s.bx(x+q-.02,x+q+.02,y-d,brk+.02,z-.035,z+.004,IRN,.002); s.tube([(x+q,y-d+.04,z-.02),(x+q,brk+.01,z-.30)],.014,IRN,5)
    s.tube([(x+w/2-.03,y-.06,z+.18),(x+w/2+.05,y-.04,z+.16),(x+w/2+.07,y-.02,z+.02),(x+w/2+.07,(brk if brk is not None else y)+.02,z-.10)],.021,IVR,7)
def pipe(s,pts,r=.03,m=None,clip=None):
    s.tube(pts,r,m or PIPE,8)
    if clip is not None:
        for a,b in zip(pts,pts[1:]):
            L=(V(b)-V(a)).length
            for i in range(1,int(L/.9)+1): p=V(a).lerp(V(b),i/(int(L/.9)+1)); s.bx(p.x-r-.012,p.x+r+.012,min(p.y,clip)-.004,clip+.012,p.z-.012,p.z+.012,IRN,.001)
def duct(s,x,y,z0,z1,a=.30,b=.26,m=None):
    m=m or STD; s.bx(x-a/2,x+a/2,y-b/2,y+b/2,z0,z1,m,.004)
    for q in np.arange(z0+.3,z1,.62): s.bx(x-a/2-.018,x+a/2+.018,y-b/2-.018,y+b/2+.018,q-.012,q+.012,m,.002)
def meters(s,x,z,y=0,n=2,gas=False):
    s.bx(x-.10,x+.24*n+.02,y-.03,y+.01,z-.05,z+.52,GND,.004)
    for i in range(n):
        c=x+.04+.24*i; s.bx(c-.08,c+.08,y-.15,y-.02,z+.08,z+.36,GRY,.02); s.pic('meterg' if gas else 'meter',c-.075,c+.075,z+.09,z+.35,y-.153,rough=.25); s.tube([(c,y-.05,z+.34),(c,y-.05,z+.9),(c+.05,y-.03,z+1.05)],.015,PIPE,6)
def poster(s,k,x,z,h,y,em=0,t=0): w=h*SIGN[k][4]; s.bx(x-w/2-.004,x+w/2+.004,y-.006,y+.012,z-.004,z+h+.004,WHT,0); s.pic(k,x-w/2,x+w/2,z,z+h,y-.0075,em)
def strips(s,k,x0,x1,z0,z1,y): s.bx(x0,x1,y-.008,y+.012,z0,z1,GND,0); s.pic(k,x0,x1,z0,z1,y-.0095,rough=.9)
# ================= furniture =================
def stool(s,x,y,z,h=.46,m=None,rnd=False):
    m=m or GN
    if rnd:
        s.lathe((x,y,z),(0,0,1),[(0,0),(.15,0),(.15,.012),(.03,.03)],STL,14); s.cyl((x,y,z+.02),(x,y,z+h-.05),.022,STL,8); s.lathe((x,y,z+h-.06),(0,0,1),[(0,0),(.145,0),(.165,.015),(.165,.05),(.14,.066),(0,.068)],[STL,STL,m,m,m],16); s.tube([(x+.13*math.cos(a),y+.13*math.sin(a),z+.20) for a in np.linspace(0,2*pi,13)[:-1]],.008,STL,5,closed=True); [s.tube([(x,y,z+.20),(x+.13*math.cos(a),y+.13*math.sin(a),z+.20)],.007,STL,4) for a in(0,2.09,4.19)]; return
    s.bx(x-.16,x+.16,y-.14,y+.14,z+h-.035,z+h,m,.006)
    for i in(-1,1):
        for j in(-1,1): s.bx(x+i*.13-.016,x+i*.13+.016,y+j*.11-.016,y+j*.11+.016,z,z+h-.03,m,.002)
        s.bx(x+i*.13-.010,x+i*.13+.010,y-.10,y+.10,z+.14,z+.17,m,0)
    s.bx(x-.125,x+.125,y-.010,y+.010,z+.142,z+.168,m,0)
def crate(s,x,y,z,c=None,rz=0,bott=True,w=.44,d=.36,h=.30):
    """beer crate"""
    c=c or RED
    with s.at(x,y,z,rz):
        s.bx(-w/2,w/2,-d/2,d/2,0,.02,c,0)
        for a in(-1,1):
            for z0,z1 in((.02,.10),(.215,h)): s.bx(-w/2,w/2,a*(d/2-.012)-.006,a*(d/2-.012)+.006,z0,z1,c,0); s.bx(a*(w/2-.012)-.006,a*(w/2-.012)+.006,-d/2,d/2,z0,z1,c,0)
            for q in(-1,-.33,.33,1): s.bx(q*(w/2-.02)-.012,q*(w/2-.02)+.012,a*(d/2-.012)-.008,a*(d/2-.012)+.008,.02,h,c,0)
            for q in(-.2,.6): s.bx(a*(w/2-.012)-.008,a*(w/2-.012)+.008,q*(d/2)-.012,q*(d/2)+.012,.02,h,c,0)
        if bott:
            for i in range(5):
                for j in range(4): X,Y=-w/2+.046+i*(w-.092)/4,-d/2+.05+j*(d-.1)/3; s.lathe((X,Y,.018),(0,0,1),[(.030,0),(.030,.17),(.012,.235),(.012,.275),(0,.276)],mt('paint',(70,40,16),.08),7)
def ctable(s,x,y,z,rz=0,col=None,n=2):
    """table made of crates and a board"""
    with s.at(x,y,z,rz):
        crate(s,0,0,0,col,0,False); crate(s,0,0,.30,col,0,False); s.bx(-.36,.36,-.28,.28,.60,.625,GN,.003); tableware(s,-.18,.02,.625); tableware(s,.16,-.08,.625,1)
def tableware(s,x,y,z,k=0):
    if k%3==0: s.lathe((x,y,z),(0,0,1),[(0,0),(.030,0),(.034,.10),(.036,.12),(.031,.12),(.028,.01),(0,.012)],mt('paint',(236,176,50),.06),10); s.lathe((x,y,z+.10),(0,0,1),[(0,0),(.033,0),(.037,.022),(.030,.034),(0,.036)],FOAM,10); s.tube([(x+.034,y,z+.025),(x+.062,y,z+.04),(x+.062,y,z+.085),(x+.034,y,z+.095)],.007,GLS,5)
    elif k%3==1: s.lathe((x,y,z),(0,0,1),[(0,0),(.045,0),(.085,.018),(.082,.020),(.04,.006),(0,.006)],WHT,14); [s.bx(x-.05,x+.05,y-.036+i*.024-.006,y-.036+i*.024+.006,z+.008,z+.024,mt('paint',(150,84,40),.4),.003) for i in range(4)]
    else: s.cyl((x,y,z),(x,y,z+.10),.026,mt('paint',(40,24,16),.15),9); s.cyl((x,y,z+.10),(x,y,z+.125),.012,RED,7); s.bx(x+.05,x+.13,y-.04,y+.04,z,z+.09,GND,.003); [s.tube([(x+.09+.012*i,y+.008*i,z+.08),(x+.09+.02*i,y+.012*i,z+.17)],.003,GN,4) for i in(-1,0,1)]
BOT=[((46,26,12),'lb_c'),((20,52,30),'lb_a'),((16,20,30),'lb_b'),((112,54,16),'lb_d'),((22,40,24),'lb_e'),((206,214,210),'lb_f'),((120,70,20),'lb_g'),((14,14,15),'lb_h'),((70,104,92),'lb_a')]
def bottle(s,x,y,z,k=0,big=False,sg=8):
    c,l=BOT[k%len(BOT)]; r,h=(.052,.40) if big else (.036,.29); m=mt('paint',c,.06); s.lathe((x,y,z),(0,0,1),[(r,0),(r,h*.60),(r*.40,h*.76),(r*.36,h*.96),(0,h*.965)],m,sg); s.cyl((x,y,z+h*.93),(x,y,z+h),r*.44,(RED,STL,YEL,BLK)[k%4],6)
    a=r*1.02; w=r*.78; s.part(); s.f([(x-w,y-a*.72,z+h*.10),(x+w,y-a*.72,z+h*.10),(x+w,y-a*.72,z+h*.50),(x-w,y-a*.72,z+h*.50)],mt('@'+l,(255,255,255),.6),[(0,0),(1,0),(1,1),(0,1)]); s.free.add(s.pid)
def shelf(s,x0,x1,y,z,n=None,d=.20,m=None,big=False,wall=None):
    """board against the wall at y (bottles stand on it)"""
    s.bx(x0,x1,y-d,y+.01,z-.022,z,m or GND,.002); n=n if n is not None else int((x1-x0)/(.13 if big else .092)); [s.bx(q-.012,q+.012,y-d+.02,y+.01,z-.13,z-.02,m or GND,0) for q in(x0+.10,x1-.10)]
    for i in range(n): bottle(s,x0+(x1-x0)*(i+.5)/n+s.rg.uniform(-.008,.008),y-d*.5+s.rg.uniform(-.02,.02),z,s.rg.randrange(9),big)
def counter(s,x0,x1,y0,y1,z,h=1.0,top=None,front=None,over=.10,n=0,rail=False):
    s.bx(x0,x1,y0+over,y1,z,z+h-.04,front or WL,.004); s.bx(x0-.02,x1+.02,y0,y1+.02,z+h-.045,z+h,top or GN,.006)
    if rail: s.tube([(x0,y0+over-.06,z+.16),(x1,y0+over-.06,z+.16)],.018,STL,7); [s.bx(q-.01,q+.01,y0+over-.07,y0+over+.01,z+.15,z+.17,STL,0) for q in np.arange(x0+.2,x1,.9)]
    for i in range(n): tableware(s,x0+(x1-x0)*(i+.5)/n+s.rg.uniform(-.1,.1),y0+.13+s.rg.uniform(0,.10),z+h,s.rg.randrange(3))
def table(s,x,y,z,w=.9,d=.7,h=.70,m=None,n=2,cloth=None):
    s.bx(x-w/2,x+w/2,y-d/2,y+d/2,z+h-.03,z+h,cloth or m or GN,.004)
    for i in(-1,1):
        for j in(-1,1): s.bx(x+i*(w/2-.05)-.02,x+i*(w/2-.05)+.02,y+j*(d/2-.05)-.02,y+j*(d/2-.05)+.02,z,z+h-.02,m or GN,.002)
    for i in range(n): tableware(s,x+(i-.5*(n-1))*.32,y+s.rg.uniform(-.12,.12),z+h,s.rg.randrange(3))
def chair(s,x,y,z,rz=0,m=None,seat=None):
    m=m or GND
    with s.at(x,y,z,rz):
        for i in(-1,1):
            for j,h in((-1,.42),(1,.86)): s.bx(i*.18-.016,i*.18+.016,j*.18-.016,j*.18+.016,0,h,m,.002)
        s.bx(-.20,.20,-.20,.20,.41,.45,seat or m,.008)
        for q in(.58,.70,.82): s.bx(-.18,.18,.17,.19,q-.02,q+.02,m,.002)
def pot(s,x,y,z,r=.17,h=.26,m=None): m=m or STL; s.lathe((x,y,z),(0,0,1),[(0,0),(r,0),(r,h),(r*1.05,h+.006),(r*.97,h+.012),(r*.95,h*.8),(0,h*.78)],m,18); [s.tube([(x+e*r,y-.05,z+h*.72),(x+e*(r+.045),y-.04,z+h*.74),(x+e*(r+.045),y+.04,z+h*.74),(x+e*r,y+.05,z+h*.72)],.008,m,5) for e in(-1,1)]
def range_(s,x0,x1,y0,y1,z,h=.80,pots=2):
    s.bx(x0,x1,y0,y1,z,z+h,STL,.006); s.bx(x0+.02,x1-.02,y0-.012,y0,z+.12,z+h-.18,STD,.003); [s.lathe((x0+(x1-x0)*(i+.5)/4,y0-.004,z+h-.09),(0,-1,0),[(.022,0),(.020,.025),(0,.026)],BLK,8) for i in range(4)]
    for i in range(pots): q=x0+(x1-x0)*(i+.5)/pots; s.lathe((q,(y0+y1)/2,z+h),(0,0,1),[(.13,0),(.13,.03),(.10,.03),(.10,0)],IRN,12); pot(s,q,(y0+y1)/2,z+h+.03,.15+.03*(i%2),.20+.10*(i%2))
def hood(s,x0,x1,y0,y1,z,h=.5,top=None,dx=None):
    """extractor hood; duct from it up to `top`"""
    s.part(); c=(x0+x1)/2; d=(y0+y1)/2; A=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; B=[(c-.22,d-.18),(c+.22,d-.18),(c+.22,d+.18),(c-.22,d+.18)]; s.bx(x0,x1,y0,y1,z,z+.09,STD,.004)
    s.part(); [s.f([(*A[i],z+.09),(*A[(i+1)%4],z+.09),(*B[(i+1)%4],z+h),(*B[i],z+h)],STD) for i in range(4)]; s.sign('hood',(x0+.03,y1-.03,z-.002),(x1-.03,y1-.03,z-.002),(x1-.03,y0+.03,z-.002),(x0+.03,y0+.03,z-.002),rough=.35)
    if top: duct(s,c,d,z+h-.02,top,.44,.36)
def grill(s,x0,x1,y0,y1,z,h=.86):
    """charcoal grill with skewers"""
    s.bx(x0,x1,y0,y1,z,z+h-.16,STD,.005);
    for a,b,c,d in((x0,x1,y0,y0+.05),(x0,x1,y1-.05,y1),(x0,x0+.05,y0,y1),(x1-.05,x1,y0,y1)): s.bx(a,b,c,d,z+h-.17,z+h,IRN,.004)
    s.wall(rc(x0+.05,y0+.05,x1-.05,y1-.05),lambda a,b:(a,b,z+h-.09+.010*math.sin(a*61)*math.sin(b*53)),mt('paint',(255,120,50),.9,0,1.9,9.),.09,to=(0,0,1)); n=int((x1-x0-.1)/.062)
    for i in range(n):
        q=x0+.08+(x1-x0-.16)*i/(n-1); s.tube([(q,y0-.05,z+h+.012),(q,y1-.03,z+h+.012)],.0026,GN,4); c=[(146,78,40),(182,120,62),(120,60,34),(196,150,90)][s.rg.randrange(4)]; [s.bx(q-.015,q+.015,y0+.05+j*.052,y0+.09+j*.052,z+h,z+h+.026,mt('paint',c,.4) if j%2 or s.rg.random()<.6 else mt('paint',(110,150,60),.6),.005) for j in range(4)]
def vending(s,x,y,z,k,w=.98,d=.70,h=1.83):
    c={'vend_r':RED,'vend_w':WHT,'vend_b':BLU}[k]; s.bx(x-w/2,x+w/2,y-d,y,z+.04,z+h,c,.012); [s.bx(x+q-.05,x+q+.05,y-d+.06,y-.06,z,z+.05,IRN,.002) for q in(-.38,.38)]; s.pic(k,x-w/2+.015,x+w/2-.015,z+.06,z+h-.02,y-d-.004,1.25,5.,.25); s.lamp((x,y-d-.05,z+1.25),(.9,.96,1),1.3)
def bike(s,x,y,z,rz=0,col=None,basket=True,lean=.0):
    col=col or mt('paint',(60,90,120),.35)
    with s.at(x,y,z,rz,lean):
        R=.33; A,B=(-.52,0,R),(.52,0,R)
        for c in(A,B):
            for r,t,m in((R-.017,.017,RUB),(R-.045,.008,STL)): s.tube([(c[0]+r*math.cos(a),0,c[2]+r*math.sin(a)) for a in np.linspace(0,2*pi,25)[:-1]],t,m,6,closed=True)
            s.cyl((c[0],-.045,c[2]),(c[0],.045,c[2]),.020,STL,8)
            for i in range(14): a=i*2*pi/14; s.tube([(c[0],(.02 if i%2 else -.02),c[2]),(c[0]+(R-.05)*math.cos(a),0,c[2]+(R-.05)*math.sin(a))],.0016,STL,3)
            g=[(c[0]+(R+.022)*math.cos(a),0,c[2]+(R+.022)*math.sin(a)) for a in np.linspace(.35 if c is A else .55,2.9 if c is A else 2.5,9)]; s.part(); [s.f([(p[0],-.026,p[2]),(q[0],-.026,q[2]),(q[0],.026,q[2]),(p[0],.026,p[2])],STL) for p,q in zip(g,g[1:])]; [s.tube([(c[0],e*.03,c[2]),(g[1 if c is A else -2][0],e*.026,g[1 if c is A else -2][2])],.004,STL,4) for e in(-1,1)]
        bb,sd,hd=(-.07,0,.29),(-.20,0,.76),(.34,0,.80); s.tube([bb,sd,(-.215,0,.83)],.016,col,8); s.tube([(.32,0,.72),(.12,0,.42),bb],.019,col,8); s.tube([(.32,0,.78),(.02,0,.50),(-.13,0,.50)],.014,col,7); s.tube([hd,(.365,0,.70)],.021,col,8)
        for e in(-1,1): s.tube([(.37,e*.012,.70),(.42,e*.045,.55),(.52,e*.045,R)],.011,col,6); s.tube([bb,(-.30,e*.04,.31),A],.010,col,6); s.tube([sd,(-.36,e*.045,.55),A],.009,col,6); s.tube([(.335,0,.98),(.30,e*.16,1.03),(.10,e*.27,1.0)],.011,STL,6); s.tube([(.17,e*.262,1.005),(.06,e*.272,.995)],.016,BLK,7)
        s.tube([hd,(.335,0,.99)],.012,STL,6); s.box((-.23,0,.855),(.25,.17,.06),BLK,.022); s.cyl((-.07,-.055,.29),(-.07,.058,.29),.019,STL,8); s.lathe((-.07,-.03,.29),(0,1,0),[(0,0),(.085,0),(.085,.008),(0,.008)],STL,16); s.tube([(-.07,-.05,.29),(-.02,-.06,.14)],.008,STL,5); s.box((-.02,-.10,.135),(.09,.07,.02),BLK,.004); s.tube([(-.07,.05,.29),(-.12,.06,.44)],.008,STL,5); s.box((-.12,.10,.445),(.09,.07,.02),BLK,.004)
        s.tube([(-.52,.05,.33),(-.42,.13,.012)],.008,STL,5); s.box((-.40,.03,.62),(.34,.13,.012),STL,.002); [s.tube([(-.50,e*.05,.62),(-.52,e*.05,.35)],.005,STL,4) for e in(-1,1)]
        if basket:
            for h in(.66,.74,.82,.90): w=.13+.05*(h-.66)/.24; s.tube([(.42,-w,h),(.70+.05*(h-.66)/.24,-w,h),(.70+.05*(h-.66)/.24,w,h),(.42,w,h)],.0035,STL,4,closed=True)
            for i in range(9): q=-.13+.0325*i; s.tube([(.42,q,.66),(.70,q,.66),(.75,q*1.35,.90)],.0028,STL,3)
            for i in range(7):
                for e in(-1,1): s.tube([(.44+.04*i,e*.13,.66),(.44+.05*i,e*.18,.90)],.0028,STL,3)
            s.tube([(.365,0,.74),(.44,0,.70)],.010,STL,5)
def bin_(s,x,y,z,c=None,r=.20,h=.56): c=c or BLU; s.lathe((x,y,z),(0,0,1),[(0,0),(r*.80,0),(r,h),(r*1.06,h),(r*1.06,h+.03),(r*.95,h+.07),(0,h+.08)],c,18); s.tube([(x-r*.4,y,z+h+.075),(x-r*.35,y,z+h+.115),(x+r*.35,y,z+h+.115),(x+r*.4,y,z+h+.075)],.012,c,6)
def cone_(s,x,y,z): s.bx(x-.17,x+.17,y-.17,y+.17,z,z+.03,ORG,.004); s.lathe((x,y,z+.03),(0,0,1),[(.13,0),(.098,.20),(.072,.36),(.03,.64),(0,.645)],[ORG,WHT,ORG,ORG],16)
def carton(s,x,y,z,w=.40,d=.30,h=.26,rz=0,m=None):
    with s.at(x,y,z,rz): s.bx(-w/2,w/2,-d/2,d/2,0,h,m or CARD,.003); s.bx(-w/2-.001,w/2+.001,-.025,.025,h-.001,h+.002,mt('paint',(214,196,150),.3),0)
def astand(s,x,y,z,k,rz=0,h=.95,w=.56,em=0,frame=None):
    fr=frame or GND; a=.17
    with s.at(x,y,z,rz):
        for e in(-1,1):
            q=[(-w/2,e*a*1.25,0.03),(w/2,e*a*1.25,.03),(w/2,e*.02,h),(-w/2,e*.02,h)]; q=q if e<0 else [q[1],q[0],q[3],q[2]]; s.part(); s.f(q,fr); s.f(q[::-1],fr); n=fnormal([V(v) for v in q]).normalized()*.004; m=.03; r=[V(v)+n for v in q]; c=sum(r,V((0,0,0)))/4; r=[v+(c-v)*.07 for v in r]; s.sign(k,*r,em); s.free.add(s.pid)
            for i in(-1,1): s.tube([(i*(w/2-.012),e*a*1.32,0),(i*(w/2-.012),e*.02,h+.01)],.014,fr,5)
        s.cyl((-w/2,0,h),(w/2,0,h),.016,fr,6)
def nobori(s,x,y,z,k,h=2.3,rz=0):
    with s.at(x,y,z,rz):
        s.lathe((0,0,0),(0,0,1),[(0,0),(.19,0),(.19,.05),(.15,.09),(.03,.10),(.03,.16),(0,.16)],mt('paint',(70,110,170),.5),16); s.cyl((0,0,.10),(0,0,h),.012,WHT,6); s.cyl((-.02,0,h-.03),(.56,0,h-.03),.008,WHT,6); s.part(); m=mt('@'+k,(255,255,255),.85); C,R=3,7; H=1.75
        g=lambda u,v:(.03+.50*u,.05*math.sin(u*3+v*4)*(1-v*.8),h-.05-H*(1-v))
        for c in range(C):
            for r in range(R): q=[(c/C,r/R),((c+1)/C,r/R),((c+1)/C,(r+1)/R),(c/C,(r+1)/R)]; p=[g(*t) for t in q]; s.f(p,m,q); s.f(p[::-1],m,q[::-1])
def plant(s,x,y,z,r=.16,h=.6,n=46,c=(70,112,48),pot_=None,fl=None):
    s.lathe((x,y,z),(0,0,1),[(0,0),(r*.72,0),(r,r*1.25),(r*1.08,r*1.25),(r*1.08,r*1.42),(r*.9,r*1.42),(r*.86,r*1.2),(0,r*1.2)],pot_ or mt('paint',(176,96,62),.8),14); s.part(); o=V((x,y,z+r*1.2)); R=s.rg
    for i in range(n):
        a=R.random()*6.28; q=R.random()**.6; tip=o+V((math.cos(a)*q*r*2.0,math.sin(a)*q*r*2.0,h*(.35+.65*R.random())*(1.1-.5*q))); u=V((-math.sin(a),math.cos(a),R.uniform(-.4,.4))).normalized()*.030*(1+R.random()); b=tip.lerp(o,.28); v=R.uniform(.6,1.35); m=mt('paint',tuple(int(min(255,k*(.7+.12*round(v*4)))) for k in c),.6); s.f([tip,b+u,b.lerp(o,.4),b-u],m); s.f([tip,b-u,b.lerp(o,.4),b+u],m)
        if i%6==0: s.tube([o,b],.004,mt('paint',(80,96,50),.8),3)
        if fl and i%2==0: s.lathe(tip,(0,0,1),[(0,0),(.022,.012),(.026,.022),(0,.018)],mt('paint',fl[R.randrange(len(fl))],.6),6)
def bulbs(s,x0,x1,y,z,n,sag=.10,y1=None,ends=None,m=None):
    y1=y if y1 is None else y1; g=lambda t:(x0+(x1-x0)*t,y+(y1-y)*t,z-sag*4*t*(1-t)); s.tube([g(i/16) for i in range(17)],.006,RUB,4)
    for i in range(n): p=g((i+.5)/n); s.cyl((p[0],p[1],p[2]-.055),(p[0],p[1],p[2]+.004),.013,BLK,6); s.lathe((p[0],p[1],p[2]-.125),(0,0,1),[(0,0),(.020,.008),(.030,.030),(.024,.055),(.012,.074)],m or BULS,8); s.lamp((p[0],p[1],p[2]-.09),(1,.74,.42),.34)
def pend(s,x,y,z,top,k=0,col=None):
    """hanging lamp, light source at z"""
    s.tube([(x,y,z+.10),(x,y,top)],.005,BLK,4)
    if k==0: s.lathe((x,y,z-.02),(0,0,1),[(.17,0),(.13,.055),(.045,.115),(.03,.15),(0,.152)],col or BLK,16); s.lathe((x,y,z-.018),(0,0,1),[(.166,0),(.126,.052),(.04,.110)],WHT,16); s.lathe((x,y,z-.035),(0,0,1),[(0,0),(.026,.012),(.032,.038),(.018,.075),(.016,.165)],BULB,10)
    else: s.lathe((x,y,z-.09),(0,0,1),[(0,0),(.05,.008),(.10,.05),(.11,.10),(.09,.16),(.04,.20),(0,.205)],mt('@bulb',(255,216,160),.4,0,4.5,60.),14); s.cyl((x,y,z+.10),(x,y,z+.14),.03,BLK,8)
    s.lamp((x,y,z),(1,.80,.52),.6)
def tubelamp(s,x,y,z,L=1.2,rz=0,cool=False,top=None):
    with s.at(x,y,z,rz): s.bx(-L/2,L/2,-.045,.045,.012,.05,WHT,.003); s.cyl((-L/2+.02,0,0),(L/2-.02,0,0),.014,TUBC if cool else TUBE,8); [s.bx(e*(L/2-.02)-.012,e*(L/2-.02)+.012,-.02,.02,-.016,.03,WHT,0) for e in(-1,1)]; [s.tube([(e*L*.36,0,.04),(e*L*.36,0,top-z)],.004,BLK,3) for e in(-1,1)] if top else None
def awning(s,x0,x1,y,z,d,drop,cols,n=None,val=.18,rib=True):
    """cloth roof from the wall at (y,z) out by d and down by drop, striped, with a scalloped edge"""
    n=n or max(4,round((x1-x0)/.30)); s.part(); w=(x1-x0)/n
    for i in range(n):
        a,b=x0+i*w,x0+(i+1)*w; m=cols[i%len(cols)]; g=lambda x,t:(x,y-d*t,z-drop*t-.02*math.sin(t*pi))
        for j in range(3): q=[g(a,(j+1)/3),g(b,(j+1)/3),g(b,j/3),g(a,j/3)]; s.f(q,m); s.f(q[::-1],m)
        e=(y-d,z-drop); q=[(a,e[0]-.004,e[1]-val*.72),((a+b)/2,e[0]-.012,e[1]-val),(b,e[0]-.004,e[1]-val*.72),(b,e[0],e[1]),(a,e[0],e[1])]; s.f(q,m); s.f(q[::-1],m)
    s.cyl((x0,y-d,z-drop-.012),(x1,y-d,z-drop-.012),.014,WHT,7)
    if rib: [(s.tube([(q,y+.01,z-.03),(q,y-d*.97,z-drop-.02)],.012,WHT,6),s.tube([(q,y+.01,z-drop-.35),(q,y-d*.62,z-drop*.62-.03)],.010,WHT,6)) for q in(x0+.03,x1-.03)]
def tinroof(s,x0,x1,y,z,d,drop,m=None):
    """corrugated sheet roof on angle iron"""
    m=m or CORB; s.wall(rc(x0,0,x1,d),lambda a,b:(a,y-b,z-drop*b/d),m,.34,to=(0,-.2,1)); s.wall(rc(x0,0,x1,d),lambda a,b:(a,y-b,z-drop*b/d-.012),m,.51,to=(0,0,-1)); s.bx(x0,x1,y-d-.012,y-d,z-drop-.17,z-drop+.006,m,.003)
    for q in np.linspace(x0+.12,x1-.12,max(2,round((x1-x0)/1.5)+1)): s.tube([(q,y+.02,z-.035),(q,y-d,z-drop-.035)],.018,IRN,4); s.tube([(q,y+.02,z-drop-.40),(q,y-d*.66,z-drop*.66-.045)],.014,IRN,4)
def shutter(s,x0,x1,z0,z1,y,m=None,g=.05):
    m=m or GRY; n=int((z1-z0)/g); s.part()
    for i in range(n): a=z0+i*g; q=[(0,0),(-.013,g*.30),(-.013,g*.62),(0,g)]; [s.f([(x0,y+q[j][0],a+q[j][1]),(x1,y+q[j][0],a+q[j][1]),(x1,y+q[j+1][0],a+q[j+1][1]),(x0,y+q[j+1][0],a+q[j+1][1])],m) for j in range(3)]
    s.bx(x0,x1,y-.022,y+.012,z0-.05,z0+.012,STD,.003); [s.bx(q-.035,q+.035,y-.045,y+.03,z0-.05,z1,STD,.003) for q in(x0,x1)]; s.bx(x0-.035,x1+.035,y-.06,y+.10,z1,z1+.30,STD,.006); s.bx((x0+x1)/2-.06,(x0+x1)/2+.06,y-.03,y-.01,z0+.10,z0+.13,BLK,.002)
def pane(s,x0,x1,z0,z1,y,m=None):
    with s.lay('glass'): s.part(); s.free.add(s.pid); s.f([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],m or GLS)
def sash(s,x0,x1,z0,z1,y,m=None,nx=2,nz=3,t=.045,d=.04,low=0,glass=True,lat=0):
    """sliding door or window leaf: frame, bars, glass, solid panel up to `low`"""
    m=m or GND; [s.bx(a,b,y-d/2,y+d/2,z0,z1,m,.002) for a,b in((x0,x0+t),(x1-t,x1))]; [s.bx(x0+t-.004,x1-t+.004,y-d/2+.002,y+d/2-.002,a,b,m,.002) for a,b in((z0,z0+t*1.3),(z1-t,z1))]
    if low: s.bx(x0+t-.004,x1-t+.004,y-.010,y+.010,z0+t,z0+low,m,.001); s.bx(x0+t-.004,x1-t+.004,y-d/2+.002,y+d/2-.002,z0+low-.02,z0+low+.02,m,.002)
    a0=z0+(low or t);
    for i in range(1,nx): q=x0+t+(x1-x0-2*t)*i/nx; s.bx(q-.010,q+.010,y-.012,y+.012,a0,z1-t+.003,m,0)
    for j in range(1,nz): q=a0+(z1-t-a0)*j/nz; s.bx(x0+t-.003,x1-t+.003,y-.012,y+.012,q-.010,q+.010,m,0)
    if lat: [s.bx(q-.007,q+.007,y-d/2-.012,y-d/2+.006,a0,z1-t,m,0) for q in np.arange(x0+t+lat/2,x1-t,lat)]
    if glass: pane(s,x0+t,x1-t,a0,z1-t,y)
def guard(s,x0,x1,y,z,m=None,n=None):
    """white guard pipe at the kerb"""
    m=m or WHT; n=n or max(1,round((x1-x0)/2.0)); w=(x1-x0)/n
    for i in range(n):
        a,b=x0+i*w+.09,x0+(i+1)*w-.09; r=.12; s.tube([(a,y,z-.02),(a,y,z+.80-r),(a+r*.3,y,z+.80-r*.3),(a+r,y,z+.80),(b-r,y,z+.80),(b-r*.3,y,z+.80-r*.3),(b,y,z+.80-r),(b,y,z-.02)],.030,m,8); s.tube([(a,y,z+.42),(b,y,z+.42)],.022,m,7); [s.lathe((q,y,z),(0,0,1),[(.06,0),(.055,.012),(.03,.014)],m,10) for q in(a,b)]
def walllamp(s,x,z,y=0,col=(1,.74,.42)):
    s.lathe((x,y+.01,z),(0,-1,0),[(0,0),(.07,0),(.07,.02),(0,.022)],IRN,12); s.tube([(x,y,z),(x,y-.14,z+.03),(x,y-.22,z+.10),(x,y-.24,z+.02)],.011,IRN,6); s.lathe((x,y-.24,z-.20),(0,0,1),[(0,0),(.05,.01),(.085,.08),(.092,.16),(.05,.20),(0,.205)],mt('@bulb',(255,200,130),.4,0,5.,60.),12); s.lathe((x,y-.24,z+.0),(0,0,1),[(.10,-.02),(.06,.03),(0,.045)],IRN,12); s.lamp((x,y-.24,z-.10),col,.8)
def cables(s,x0,x1,y,z,n=3,seed=1):
    r=random.Random(seed)
    for i in range(n): p=[(x0+(x1-x0)*t,y-.012*i-.006,z+.05*i+r.uniform(-.025,.02)-.03*math.sin(t*pi*4)**2) for t in np.linspace(0,1,13)]; s.tube(p,.009+.004*(i%2),(RUB,PIPE,BLK)[i%3],5)
    for q in np.arange(x0+.4,x1,.9): s.bx(q-.012,q+.012,y-.04,y+.012,z-.03,z+.05*n+.03,IRN,0)
# ================= masonry of the arch =================
P=10.2; PR=.85; HS=2.15; RI=2.45; SP=P-2*PR; RA=(SP*SP/4+RI*RI)/(2*RI); CZ=HS+RI-RA; XM=P/2; TH=math.asin(SP/2/RA); D0=7.6; ZT=6.18; RG=.52
arc=lambda r,n=33:[(XM+r*math.sin(t),CZ+r*math.cos(t)) for t in np.linspace(-TH,TH,n)]
OPEN=Polygon([(PR,0)]+arc(RA)+[(P-PR,0)]); top=lambda x,r=RA:CZ+math.sqrt(max(0,r*r-(x-XM)**2))
FR=lambda y:(lambda a,b:(a,y,b))
def masonry(s,vault=PLAS,side=None,face=BRICK,depth=D0,floor=FLOOR,back=PLAS,vg=.51):
    ringp=Polygon(arc(RA+RG)+arc(RA)[::-1]); s.wall(rc(0,.45,P,ZT)-OPEN-ringp,FR(0),face,to=(0,-1,0))
    L=RA*2*TH; R1=RA+RG/2; ang=lambda a:a/(R1*2*TH)*2*TH-TH; s.wall(rc(0,0,R1*2*TH,RG),lambda a,b:(XM+(RA+b)*math.sin(ang(a)),-.035,CZ+(RA+b)*math.cos(ang(a))),mt('brick',(206,202,200)),.255,to=(0,-1,0),swap=True)
    s.wall(rc(0,0,R1*2*TH,.05),lambda a,b:(XM+(RA+RG)*math.sin(ang(a)),-.035+b,CZ+(RA+RG)*math.cos(ang(a))),mt('brick',(200,190,182)),.4,to=lambda c:V((c.x-XM,0,c.z-CZ)))
    s.wall(rc(0,0,L,depth+.035),lambda a,b:(XM+RA*math.sin(a/RA-TH),b-.035,CZ+RA*math.cos(a/RA-TH)),vault,vg,to=lambda c:V((XM-c.x,0,CZ-c.z)))
    for x,n in((PR,1),(P-PR,-1)): s.wall(rc(0,0,depth,HS),lambda a,b:(x,a,b),side or vault,vg,to=(n,0,0))
    for a,b in((-.02,PR+.05),(P-PR-.05,P+.02)): s.bx(a,b,-.05,.5,HS-.24,HS,STONE,.012); s.bx(a,b-(.02 if a<1 else 0)+0,-.045,.3,0,.46,STONE,.012)
    s.bx(0,P,-.11,.02,5.50,5.70,mt('stone',(206,200,190)),.02); s.bx(0,P,-.06,.02,5.42,5.50,face,0)
    for i in range(42): q=.12+i*.2428; s.bx(q-.055,q+.055,-.085,.01,5.30,5.42,mt('brick',(210,200,190)),0)
    s.lathe((0,.02,4.70),(0,-1,0),[(.565,.0),(.565,.055),(.555,.078),(.52,.092),(.43,.084),(.41,.066),(.41,.018)],mt('conc',(172,180,168)),36)   # round ornament over the pier
    if floor: s.wall(rc(PR,-.02,P-PR,depth),lambda a,b:(a,b,ZF),floor,.36,to=(0,0,1)); s.bx(PR,P-PR,-.10,.04,.0,ZF-.004,STONE,.01)
    if back: s.wall(OPEN.intersection(rc(0,ZF,P,9)),FR(depth),back,.51,to=(0,-1,0))
    # edge of the deck: soffit and brackets of the steel gutter girder
    s.wall(rc(0,-1.14,P,.03),lambda a,b:(a,b,ZT-.004),mt('conc',(150,146,140)),.51,to=(0,0,-1))
    for i in range(6): q=.85+1.7*i; s.prism([(.02,5.34),(.02,6.17),(-1.12,6.17),(-1.12,6.02),(-.10,5.34)],'yz',q-.012,q+.012,GIRD); s.bx(q-.06,q+.06,-1.12,.02,ZT-.03,ZT-.008,GIRD,0); s.tube([(q,.0,5.33),(q,-.10,5.33),(q,-1.13,6.01)],.030,GIRD,4)
def apron(s,m=None,d=3.3,tact=True):
    """pavement in front, cut a little narrower at the kerb so that neighbours on the curve do not overlap"""
    k=.0125; s.wall(Polygon([(0,0),(0+k*d,-d),(P-k*d,-d),(P,0)]),lambda a,b:(a,b,ZP),m or PAVE,.30,to=(0,0,1))
def infill(s,y,holes,m,below=None,g=.255,t=.12,reveal=None):
    """wall closing the arch at depth y, with openings (x0,x1,z0,z1)"""
    reg=OPEN.intersection(rc(0,ZF,P,9)); H=[rc(a,c,b,d) for a,b,c,d in holes]; reg=reg-unary_union(H) if H else reg
    if below: z,m2=below; s.wall(reg.intersection(rc(0,0,P,z)),FR(y),m2,g,to=(0,-1,0)); s.wall(reg.intersection(rc(0,z,P,9)),FR(y),m,g,to=(0,-1,0))
    else: s.wall(reg,FR(y),m,g,to=(0,-1,0))
    s.wall(reg,FR(y+t),reveal or PLAS,.51,to=(0,1,0))
    for a,b,c,d in holes:
        s.pid+=1; rv=reveal or m
        for q in([(a,y,c),(a,y,d),(a,y+t,d),(a,y+t,c)],[(b,y,d),(b,y,c),(b,y+t,c),(b,y+t,d)],[(a,y,d),(b,y,d),(b,y+t,d),(a,y+t,d)],[(b,y,c),(a,y,c),(a,y+t,c),(b,y+t,c)]): s.f(q,rv)
def ceiling(s,y0,y1,z,m=WL,g=.51): x0,x1=PR,P-PR; dz=max(0,(z-CZ)); hw=math.sqrt(max(0,RA*RA-dz*dz)) if z>HS else SP/2; s.wall(rc(XM-hw,y0,XM+hw,y1),lambda a,b:(a,b,z),m,g,to=(0,0,-1)); s.wall(rc(XM-hw,y0,XM+hw,y1),lambda a,b:(a,b,z+.05),PLAS,1.02,to=(0,0,1))
def downpipe(s,x=.30,y=0): s.cyl((x,y-.075,.10),(x,y-.075,6.17),.052,PIPE,10); [s.bx(x-.07,x+.07,y-.135,y+.012,z-.015,z+.015,IRN,.002) for z in np.arange(.6,6,1.05)]; s.lathe((x,y-.075,2.6),(0,0,1),[(.060,0),(.060,.10)],PIPE,10)
# ================= bake, checks, export =================
def floating(s,base_z=(0.,.0)):
    """every part has to touch something that finally touches the masonry; returns the ones that hang in the air"""
    by={}
    for q,uv,m,l,p,_ in s.FA: by.setdefault(p,[]).append(q)
    K=[k for k in by if k not in s.free]; bb={}; tr={}
    for k in K:
        vs=[]; fs=[]
        for q in by[k]: fs.append(list(range(len(vs),len(vs)+len(q)))); vs+=q
        a=np.array([tuple(v) for v in vs]); bb[k]=(a.min(0),a.max(0)); tr[k]=(BVHTree.FromPolygons(vs,fs,all_triangles=False,epsilon=.004),a)
    par={k:k for k in K}
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    lo=np.array([bb[k][0] for k in K]); hi=np.array([bb[k][1] for k in K]); tol=.014
    for i,k in enumerate(K):
        c=np.where((lo[i]-tol<=hi).all(1)&(hi[i]+tol>=lo).all(1))[0]
        for j in c[c>i]:
            o=K[j]
            if find(k)==find(o): continue
            t=tr[k][0].overlap(tr[o][0])
            if not t:
                A,B=(k,o) if len(tr[k][1])<len(tr[o][1]) else (o,k); P_=tr[A][1]; P_=P_[((P_>=bb[B][0]-tol)&(P_<=bb[B][1]+tol)).all(1)]; t=any(tr[B][0].find_nearest(V(p),tol)[0] is not None for p in P_[:4000])
                if not t: P_=tr[B][1]; P_=P_[((P_>=bb[A][0]-tol)&(P_<=bb[A][1]+tol)).all(1)]; t=any(tr[A][0].find_nearest(V(p),tol)[0] is not None for p in P_[:4000])
            if t: par[find(k)]=find(o)
    big={}
    for k in K: big.setdefault(find(k),[]).append(k)
    g=sorted(big.values(),key=lambda v:-len(v)); return [[tuple(round(float(x),2) for x in np.concatenate([bb[k][0],bb[k][1]])) for k in v[:3]]+[len(v)] for v in g[1:]]
def corner_normals(FA,ang=40):
    """smooth where faces of the same part meet at less than ang"""
    ca=math.cos(math.radians(ang)); N=[fnormal(q).normalized() for q,*_ in FA]; D={}
    for i,(q,uv,m,l,p,_) in enumerate(FA):
        for v in q: D.setdefault((p,round(v.x,4),round(v.y,4),round(v.z,4)),[]).append(i)
    out=[]
    for i,(q,uv,m,l,p,_) in enumerate(FA):
        r=[]
        for v in q:
            a=V((0,0,0));
            for j in D[p,round(v.x,4),round(v.y,4),round(v.z,4)]:
                if N[j].dot(N[i])>ca: a+=N[j]
            r.append(a.normalized() if a.length>1e-6 else N[i])
        out.append(r)
    return N,out
RX,RY=37,9                                                 # street grid: 37 x .85 m along, 9 x .9 m across from the kerb
def bake(s,spp=192,extra=None):
    """light of the shop's own lamps and openness to the sky, one value per face corner"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4; sc.cycles.sample_clamp_indirect=6; sc.cycles.use_denoising=False; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('THREADS','4'))
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); w.light_settings.distance=4.5
    FA=s.FA; mats={}; vs=[]; fs=[]; mi=[]
    for q,uv,m,l,p,_ in FA:
        if l=='glass': continue
        fs.append(list(range(len(vs),len(vs)+len(q)))); vs+=[tuple(v) for v in q]; M=MT[m]; k=tuple(round(c,2) for c in M['avg'])+(M['pw'],)+tuple(round(c,3) for c in M['tint'] if M['pw']); mi.append(mats.setdefault(k,len(mats)))
    me=bpy.data.meshes.new('occ'); me.from_pydata(vs,[],fs); oc=bpy.data.objects.new('occ',me); sc.collection.objects.link(oc)
    for k in mats:
        m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial')
        if k[3]>0: e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*k[:3],1); e.inputs[1].default_value=k[3]; nt.links.new(e.outputs[0],o.inputs[0])
        else: d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*k[:3],1); nt.links.new(d.outputs[0],o.inputs[0])
        me.materials.append(m)
    me.polygons.foreach_set('material_index',mi); me.update()
    rv=[(-P+j*.85,-3.3-i*.9,.004) for i in range(RY) for j in range(RX)]; rf=[(i*RX+j,(i+1)*RX+j,(i+1)*RX+j+1,i*RX+j+1) for i in range(RY-1) for j in range(RX-1)]
    N,CN=corner_normals(FA); vs=[]; fs=[]; idx=[]
    for i,(q,uv,m,l,p,_) in enumerate(FA):                       # probes: faces drawn in a little and lifted off, so that no corner sits inside its neighbour
        if MT[m]['em']>0 or l=='glass': continue
        c=sum(q,V((0,0,0)))/len(q); n=N[i]; e=.003
        fs.append(list(range(len(vs),len(vs)+len(q)))); idx.append(i); vs+=[tuple(v+(c-v).normalized()*min(.04,(c-v).length*.22)+n*e) for v in q]
    nv=len(vs); pm=bpy.data.meshes.new('probe'); pm.from_pydata(vs+rv,[],fs+[tuple(nv+k for k in f) for f in rf]); pm.polygons.foreach_set('use_smooth',[True]*(len(fs)+len(rf))); pm.normals_split_custom_set([tuple(n) for i in idx for n in CN[i]]+[(0,0,1)]*(4*len(rf))); po=bpy.data.objects.new('probe',pm); sc.collection.objects.link(po)
    for a in('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow'): setattr(po,a,False)
    m=bpy.data.materials.new('white'); m.use_nodes=True; pm.materials.append(m); at=pm.color_attributes.new('b','FLOAT_COLOR','CORNER'); pm.color_attributes.active_color=at; bpy.context.view_layer.objects.active=po; po.select_set(True); sc.render.bake.target='VERTEX_COLORS'; res=[]
    for kind,n in(('DIFFUSE',spp),('AO',96)):
        sc.cycles.samples=n; bpy.ops.object.bake(type=kind,pass_filter={'DIRECT','INDIRECT'} if kind=='DIFFUSE' else set()) ; a=np.zeros(len(pm.loops)*4,np.float32); pm.color_attributes['b'].data.foreach_get('color',a); res.append(a.reshape(-1,4)[:,:3].copy())
    lamp,ao=res; ao=ao.mean(1); out=[None]*len(FA); k=0; acc={}; nl=sum(len(FA[i][0]) for i in idx); G=np.zeros((RY*RX,5))
    for f,q in enumerate(rf):
        for j,v in enumerate(q): G[v,:3]+=lamp[nl+4*f+j]; G[v,3]+=ao[nl+4*f+j]; G[v,4]+=1
    s.ROAD=(G[:,:4]/G[:,4:]).reshape(RY,RX,4)
    for f,i in enumerate(idx):
        n=len(FA[i][0]); out[i]=[(lamp[k+j],ao[k+j]) for j in range(n)]; k+=n
        for j,v in enumerate(FA[i][0]): a=acc.setdefault((FA[i][4],round(v.x,3),round(v.y,3),round(v.z,3),round(CN[i][j].x,1),round(CN[i][j].y,1),round(CN[i][j].z,1)),[np.zeros(3),0.,0]); a[0]+=np.minimum(out[i][j][0],30); a[1]+=out[i][j][1]; a[2]+=1
    for i in idx: out[i]=[(lambda a:(a[0]/a[2],a[1]/a[2]))(acc[FA[i][4],round(v.x,3),round(v.y,3),round(v.z,3),round(c.x,1),round(c.y,1),round(c.z,1)]) for v,c in zip(FA[i][0],CN[i])]
    for i,(q,uv,m,l,p,c) in enumerate(FA):
        if out[i] is None: e=MT[m]['em']; out[i]=[(np.array([e*k]*3 if e else [.25]*3,float),1.) for k in (c if isinstance(c,tuple) else [1]*len(q))]
    s.CN=CN; s.L=out; bpy.data.objects.remove(po); return out
LMAX=16.
def arrays(s,layer,seam=None):
    """vertex records of one layer: position (Y up), normal, uv, tint + shine code, lamp light + openness"""
    rec=[]; tri=[]
    for i,(q,uv,m,l,p,_) in enumerate(s.FA):
        if l!=layer: continue
        M=MT[m]; o=len(rec); t=M['tint']; r=M['rough']; rc_=.5*r if M['metal']>.5 else .5+.5*r; al=M['alpha']
        for v,(u,w),n,(L,ao) in zip(q,uv,s.CN[i],s.L[i]):
            if seam and not M['em']: L,ao=seam(v,n,L,ao)
            c=[round(255*math.sqrt(min(1,x))) for x in t]+[round(255*(al if layer=='glass' else rc_))]; e=[round(255*math.sqrt(min(1,max(0,x)/LMAX))) for x in L]+[round(255*min(1,max(0,ao)))]
            rec.append((round(v.x,4),round(v.z,4),round(-v.y,4),round(n.x*127),round(n.z*127),round(-n.y*127),0,u,w,*c,*e))
        for a in ([(0,j,j+1) for j in range(1,len(q)-1)] if len(q)<5 else tessellate_polygon([q])):
            a=list(a)
            if len(q)>4 and (q[a[1]]-q[a[0]]).cross(q[a[2]]-q[a[0]]).dot(fnormal(q))<0: a.reverse()
            tri.append([o+k for k in a])
    if not rec: return None
    R=np.array(rec,np.float64); u,inv=np.unique(R,axis=0,return_inverse=True); T=inv.reshape(-1)[np.array(tri)]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; return u,T
