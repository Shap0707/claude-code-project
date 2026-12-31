"""Tokyo -> Yurakucho, outer loop: track alignment, platforms, buildings and streets from OpenStreetMap -> web/route.json
frame: x along the line of the two stops, z to the right of it (west), y up, rail level of the Yamanote line = 0, street = G"""
import json,math,re,os,sys
import numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union,polygonize,linemerge
from shapely import affinity
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); E=json.load(open(R+'/data/tokyo_yurakucho_osm.json'))['elements']; TR=json.load(open(R+'/data/tokyo_yurakucho_trees.json'))['elements']
# with XB=... the run goes on to Shimbashi: more map, written to a file of its own that route_join.py puts behind the first part
EXT=int(os.environ.get('XB',0)); OUT=os.environ.get('OUT',R+'/web/route.json')
if EXT:
    have={(e['type'],e['id']) for e in E}; X=json.load(open(R+'/data/yurakucho_shimbashi_osm.json'))['elements']; E+=[e for e in X if (e['type'],e['id']) not in have and e.get('tags',{}).get('natural')!='tree']; TR=[e for e in X if e['type']=='node' and e['tags'].get('natural')=='tree']
LA,LO=35.6780,139.7655; en=lambda p:np.array([(p['lon']-LO)*111320*math.cos(math.radians(LA)),(p['lat']-LA)*110940])
T5=np.array((100.3,359.9)); Y3=np.array((-220.7,-339.2)); G=-6.8                      # stop positions on tracks 5 and 3
U=(Y3-T5)/np.linalg.norm(Y3-T5); W=np.array((U[1],-U[0])); C=(T5+Y3)/2
f=lambda p:(lambda d:(float(d@U),float(d@W)))(en(p)-C)
num=lambda s:float(re.findall(r'[\d.]+',s)[0]) if s and re.findall(r'[\d.]+',s) else None
lay=lambda t:int((t.get('layer') or '0').split(';')[0])
# ---------- tracks ----------
rails=[e for e in E if e['type']=='way' and e.get('tags',{}).get('railway')=='rail' and lay(e['tags'])>=0]
def chain(ws):
    ws=[(e['nodes'][:],[f(p) for p in e['geometry']]) for e in ws]; out=[]
    while ws:
        n,g=ws.pop(0); go=True
        while go:
            go=False
            for w in ws:
                a,b=w
                if a[0]==n[-1]: n=n+a[1:]; g=g+b[1:]
                elif a[-1]==n[-1]: n=n+a[::-1][1:]; g=g+b[::-1][1:]
                elif a[-1]==n[0]: n=a[:-1]+n; g=b[:-1]+g
                elif a[0]==n[0]: n=a[::-1][:-1]+n; g=b[::-1][:-1]+g
                else: continue
                ws.remove(w); go=True; break
        out.append(g if g[0][0]<g[-1][0] else g[::-1])
    return out
def resamp(g,st):
    g=np.array(g); d=np.r_[0,np.cumsum(np.hypot(*np.diff(g,axis=0).T))]; k=np.r_[True,np.diff(d)>1e-6]; g,d=g[k],d[k]; n=max(1,round(d[-1]/st)); s=np.linspace(0,d[-1],n+1); return np.c_[np.interp(s,d,g[:,0]),np.interp(s,d,g[:,1])]
def smooth(p,sig):
    k=min(int(sig*3),len(p)-1)
    if k<2: return p
    w=np.exp(-.5*(np.arange(-k,k+1)/sig)**2); w/=w.sum(); a=2*p[0]-p[k:0:-1]; b=2*p[-1]-p[-2:-k-2:-1]; q=np.r_[a,p,b]; return np.c_[np.convolve(q[:,0],w,'valid'),np.convolve(q[:,1],w,'valid')]
XA,XB=-900,EXT or 900
def clip(p): m=(p[:,0]>XA)&(p[:,0]<XB); return p[m]
P=[]; name=lambda e:e['tags'].get('name','')
for nm,k in (('山手線','y'),('京浜東北線','k'),('東海道本線','t'),('東北本線','t'),('東海道新幹線','s'),('東北新幹線','s'),('中央本線','c')):
    for g in chain([e for e in rails if name(e)==nm and e['tags'].get('usage')=='main']): P.append([k,clip(smooth(resamp(g,2),9 if k in 'yk' else 7))])
for e in rails:
    if e['tags'].get('usage')!='main' or name(e) in('JR東北本線',): 
        q=clip(smooth(resamp([f(p) for p in e['geometry']],2),4)); len(q)>3 and P.append(['j',q])
P=[p for p in P if len(p[1])>3]
main=min((p for p in P if p[0]=='y'),key=lambda p:np.min(np.hypot(*(p[1]-np.array(f({'lon':LO+T5[0]/(111320*math.cos(math.radians(LA))),'lat':LA+T5[1]/110940}))).T))); P.remove(main)
M=resamp(main[1],2.0); main[1]=M; ds=np.r_[0,np.cumsum(np.hypot(*np.diff(M,axis=0).T))]; at=lambda q:float(ds[np.argmin(np.hypot(*(M-q).T))])
def stop(e): d=e-C; return at(np.array((d@U,d@W)))
sT,sY=stop(T5),stop(Y3)-14;                                    # the mapped platform at Yurakucho ends 14 m before the nose would, so the train stops that much earlier
sS=at(np.array((1435.,0.))) if EXT else 0
inner=min((p for p in P if p[0]=='y'),key=lambda p:abs(np.median(p[1][:,1])-np.median(M[:,1]))); inner[0]='i'
# the map is a few decimetres noisy: keep neighbouring main tracks at least 3.8 m from ours
def lateral(q):
    i=int(np.argmin(np.hypot(*(M-q).T))); i=min(max(i,1),len(M)-2); t=M[i+1]-M[i-1]; t/=np.linalg.norm(t); return float((q-M[i])@np.array((-t[1],t[0]))),np.array((-t[1],t[0]))
for p in P:
    if p[0] not in 'ikt': continue
    d=[lateral(q) for q in p[1]]; add=np.array([max(0,3.8-abs(a))*np.sign(a) if abs(a)>2.2 else 0 for a,_ in d])
    if np.abs(add).max()>0: k=np.exp(-.5*(np.arange(-20,21)/8)**2); k/=k.sum(); wide=np.array([add[max(0,i-12):i+13][np.argmax(np.abs(add[max(0,i-12):i+13]))] for i in range(len(add))]); add=np.convolve(np.pad(wide,20,'edge'),k,'valid'); p[1]=np.array([q+n*v for q,(a,n),v in zip(p[1],d,add)])
print('stops',sT,sY,'distance',sY-sT,'path',ds[-1])
L=LineString(M); 
# ---------- platforms ----------
def polys(e):
    if e['type']=='way':
        g=[f(p) for p in e['geometry']]; return [Polygon(g)] if len(g)>3 and e['nodes'][0]==e['nodes'][-1] else []
    o=[LineString([f(p) for p in m['geometry']]) for m in e.get('members',[]) if m.get('role') in('outer','outline','') and len(m.get('geometry') or [])>1]; i=[LineString([f(p) for p in m['geometry']]) for m in e.get('members',[]) if m.get('role')=='inner' and len(m.get('geometry') or [])>1]
    a=unary_union(list(polygonize(unary_union(o)))) if o else Polygon(); b=unary_union(list(polygonize(unary_union(i)))) if i else Polygon(); q=a.difference(b); return list(q.geoms) if hasattr(q,'geoms') else [q]
allr=[LineString(M)]+[LineString(p[1]) for p in P]; near=unary_union([l.buffer(1.60,cap_style=2) for p,l in zip([main]+P,allr) if p[0]!='c']); nc=unary_union([l.buffer(1.60) for p,l in zip([main]+P,allr) if p[0]=='c'])
def heading(s): i=int(np.clip(np.searchsorted(ds,s),1,len(M)-2)); d=M[i+1]-M[i-1]; return d/np.linalg.norm(d)
def slices(pg):
    """centre line and half width of a platform, every 5 m"""
    x0,_,x1,_=pg.bounds; s0,s1=at(np.array((x0,pg.centroid.y))),at(np.array((x1,pg.centroid.y))); r=[]; ax=pg.minimum_rotated_rectangle.exterior.coords; a,b=max(zip(ax,ax[1:]),key=lambda q:math.dist(*q)); h=np.array(b)-np.array(a); h/=np.linalg.norm(h); h=h if h[0]>0 else -h; n=np.array((-h[1],h[0])); c=np.array(pg.centroid.coords[0]); t=[(np.array(p)-c)@h for p in pg.exterior.coords]
    for u in np.arange(min(t)+1.5,max(t)-1,5.):
        o=c+h*u; q=pg.intersection(LineString([o-n*30,o+n*30])); q=max(q.geoms,key=lambda g:g.length) if hasattr(q,'geoms') and len(q.geoms) else q
        if q.is_empty or q.length<1.5: continue
        m=np.array(q.interpolate(.5,normalized=True).coords[0]); r.append((round(m[0],2),round(m[1],2),round(q.length/2,2)))
    return r
ring0=lambda q:[[round(v,2) for c in r.coords[:-1] for v in c] for r in [q.exterior]+list(q.interiors)]
plat=[]; PU=[]
for e in E:
    t=e.get('tags',{}); 
    if not(t.get('railway')=='platform' or t.get('public_transport')=='platform') or lay(t)<0: continue
    ref=t.get('ref','')
    if '京葉' in ref or '総武' in ref or e['id'] in(663031656,12200185,211240833,275929293,473362762,548908723): continue
    if ref=='1;2' and e['type']=='way' and lay(t)<1: continue
    ch=ref=='1;2' and e['type']=='relation'
    for q in polys(e):
        q=q.buffer(.9 if not ch else .4,join_style=2).difference(nc if ch else near).buffer(-.05).buffer(.05); q=max(q.geoms,key=lambda g:g.area) if hasattr(q,'geoms') else q
        if q.area<200: continue
        if ref in('5;6','3;4','1;2') and not ch:                                             # an 11-car train is 220 m long: the platform has to reach past both ends of it
            s_=sT if q.centroid.x<0 else sY if q.centroid.x<900 else sS; sl=slices(q)
            for e_,(cx_,cz_,hw_) in((-1,sl[0]),(1,sl[-1])):
                s0_,lt=at(np.array((cx_,cz_))),lateral(np.array((cx_,cz_)))[0]; s1_=s_+e_*115
                if (s1_-s0_)*e_>0:
                    c_=[M[int(np.clip(v/2,0,len(M)-1))]+lateral(M[int(np.clip(v/2,0,len(M)-1))])[1]*lt for v in np.arange(s0_-e_*6,s1_+e_*.1,e_*2.)]; q=q.union(LineString(c_).buffer(max(hw_,2.6)+.6,cap_style=2))
            q=q.difference(near).buffer(-.05).buffer(.05); q=max(q.geoms,key=lambda g:g.area) if hasattr(q,'geoms') else q
        q=q.simplify(.05); PU.append((q,ch)); st='S' if q.centroid.x>900 else 'Y' if q.centroid.x>0 else 'T'; band=q.buffer(-.80).difference(q.buffer(-1.10)); cope=q.difference(q.buffer(-.32)); plat.append(dict(yb=[ring0(g) for g in (band.geoms if hasattr(band,'geoms') else [band])],wb=[ring0(g) for g in (cope.geoms if hasattr(cope,'geoms') else [cope])],r=ref,st=st,y=7.6 if ch else 0,sh=ref in('14;15','16;17','18;19','20;21','22;23'),p=[round(v,2) for c in q.exterior.coords[:-1] for v in c],a=[v for s in slices(q) for v in s])); print('platform',st,ref,'len %.0f'%(q.bounds[2]-q.bounds[0]),'width',max(s[2] for s in slices(q))*2)
# ---------- viaducts: 0 = Yamanote ... Tokaido, 1 = Shinkansen (climbs to 1.9 m above the others towards Yurakucho), 2 = Chuo ----------
from shapely.geometry.polygon import orient
SREF=('14;15','16;17','18;19','20;21','22;23'); alls=[main]+P; S_=unary_union([l for p,l in zip(alls,allr) if p[0]=='s']); K_=unary_union([l for p,l in zip(alls,allr) if p[0] in 'yikt'])
for p,l in zip(alls,allr):
    if p[0]=='j' and l.distance(S_)<l.distance(K_)+.3 and l.interpolate(.5,normalized=True).distance(S_)<l.interpolate(.5,normalized=True).distance(K_): p[0]='u'
own=lambda ks:[l.buffer(2.75,cap_style=2) for p,l in zip(alls,allr) if p[0] in ks]; ls=lambda g:[q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon']
full=lambda g:unary_union([Polygon(q.exterior,[i for i in q.interiors if Polygon(i).area>4000]) for q in ls(g)])
deck1=full(unary_union(own('yikjt')+[q for (q,c),d in zip(PU,plat) if not c and d['r'] not in SREF]).buffer(3.4).buffer(-3.2)).simplify(.12); deck2=full(unary_union(own('su')+[q for (q,c),d in zip(PU,plat) if d['r'] in SREF]).buffer(3.4).buffer(-3.2)).difference(deck1.buffer(.02)).simplify(.12); deck2=unary_union([q for q in ls(deck2) if q.area>200])
chuo=full(unary_union([l.buffer(2.6,cap_style=2) for p,l in zip(alls,allr) if p[0]=='c']+[q for q,c in PU if c]).buffer(1.5).buffer(-1.5)).simplify(.12); deck=unary_union([deck1,deck2]).buffer(.05)
ring=lambda q:[[round(v,2) for c in r.coords[:-1] for v in c] for r in [q.exterior]+list(q.interiors)]
def slabs(g,k): return [dict(k=k,p=ring(q)) for x in range(XA-40,XB+40,20) for q in ls(g.intersection(box(x,-900,x+20,900))) if q.area>.4]
slab=slabs(deck1,0)+slabs(deck2,1)+slabs(chuo,2)
WD=dict(primary=20,secondary=18,tertiary=12,residential=7,unclassified=8,service=4.5,pedestrian=9,trunk=22,primary_link=6,secondary_link=6,living_street=6)
cross=[]; UNDER=('外堀通り','烏森通り') if EXT else ()                                # mapped as tunnels, in fact streets under the bridges
for e in E:
    t=e.get('tags',{}); k=t.get('highway')
    if e['type']=='way' and k in('primary','secondary','tertiary','trunk','unclassified','residential') and lay(t)<=0 and (t.get('tunnel')in(None,'building_passage') or EXT and t.get('name') in UNDER):
        g=LineString([f(p) for p in e['geometry']]); n=num(t.get('lanes')); w=(n*3.2+7 if n else WD[k]+4)
        if g.intersection(deck).length>4: cross.append(g.buffer(w/2,cap_style=2))
gap=unary_union(cross).buffer(3).buffer(-3).intersection(deck) if cross else Polygon(); gap=unary_union([q for q in ls(gap) if q.area>80 and (q.bounds[2]-q.bounds[0])<130]); print('street openings',[(round(q.centroid.x),round(q.area)) for q in ls(gap)])
# wall runs: [kind, points]; the viaduct lies to the left of the direction of the points
walls=[]
def runs(line,kind):
    for g in (line.geoms if hasattr(line,'geoms') else [line]):
        if g.geom_type=='LineString' and g.length>.3: g=g.segmentize(12); walls.append(dict(k=kind,p=[round(v,2) for c in g.coords for v in c]))
def edge(g,k,other):
    for q in ls(g):
        q=orient(q); 
        for r in [q.exterior]+list(q.interiors):
            L=LineString(r.coords); near=other.buffer(.25); shared=L.intersection(near); free=L.difference(near); op=gap.buffer(.3)
            if k==1: runs(linemerge(shared) if shared.geom_type=='MultiLineString' else shared,'rust')
            br=free.intersection(op); so=free.difference(op)
            for h,kk in((br,'bridge'),(so,'side')):
                h=linemerge(h) if h.geom_type=='MultiLineString' else h
                for g1 in (h.geoms if hasattr(h,'geoms') else [h]):
                    if g1.geom_type!='LineString' or g1.length<.3: continue
                    m=g1.interpolate(.5,normalized=True); runs(g1,kk+('S' if k else 'W' if lateral(np.array(m.coords[0]))[0]>0 else 'E'))
edge(deck1,0,deck2); edge(deck2,1,deck1)
for q in ls(gap):
    b=LineString(orient(q).exterior.coords).difference(deck.boundary.buffer(.4)); runs(linemerge(b) if b.geom_type=='MultiLineString' else b,'abut')
for q in ls(chuo): 
    q=orient(q); runs(LineString(q.exterior.coords),'chuo')
# lattice portals of the overhead line, every 45-50 m
portal=[]; pl=unary_union([q for q,c in PU if not c]); lines=unary_union([l for p,l in zip(alls,allr) if p[0]!='c'])
for s0 in np.arange(24,ds[-1]-10,48.):
    i=int(s0/2); o=M[i]; t=M[min(i+1,len(M)-1)]-M[i-1]; t/=np.linalg.norm(t); n=np.array((-t[1],t[0]))
    for g,k in((deck1,0),(deck2,1)):
        c=g.buffer(-.55).intersection(LineString([o-n*160,o+n*160]))
        for c in (c.geoms if hasattr(c,'geoms') else [c]):
            if c.geom_type!='LineString' or c.length<6: continue
            a_,b_=[(np.array(v)-o)@n for v in c.coords[:1]+c.coords[-1:]]; a_,b_=sorted((a_,b_)); cols=[]
            free=[v for v in np.arange(a_,b_+.01,.25) if lines.distance(Point(*(o+n*v)))>2.05 and (not pl.contains(Point(*(o+n*v))) or pl.boundary.distance(Point(*(o+n*v)))>2.6)]
            if len(free)<2: continue
            cols=[free[0]]
            while free[-1]-cols[-1]>27: 
                q=[v for v in free if cols[-1]+12<v<=cols[-1]+27]; 
                if not q: q=[v for v in free if v>cols[-1]+12]
                cols.append(q[-1] if q[-1]<free[-1]-3 or True else free[-1])
                if cols[-1]>=free[-1]-.1: break
            if free[-1]-cols[-1]>3: cols.append(free[-1])
            if len(cols)>1: portal.append(dict(k=k,o=[round(float(v),2) for v in o],n=[round(float(v),4) for v in n],c=[round(float(v),2) for v in cols]))
print('portals',len(portal),'max span',max(b-a for q in portal for a,b in zip(q['c'],q['c'][1:])))
# ---------- buildings ----------
corr=LineString([p for p in M if True]); st_=allr and unary_union(allr)
H=dict([('ガラス棟',25),('東京駅丸の内駅舎',19),('新東京ビル',34),('グランルーフ',21),('東京交通会館',52),('読売会館',38),('SusHi Tech Square',11)])
rnd=np.random.default_rng(5); B=[]; big=[]; parts=[]; seen=0
for e in E:
    t=e.get('tags',{})
    if 'building' in t or 'building:part' in t:
        if lay(t)<0 or t.get('building') in('construction',): continue
        nm=t.get('name',''); h=H.get(nm) or num(t.get('height')); lv=num(t.get('building:levels'))
        for q in polys(e):
            if not q.is_valid: q=q.buffer(0)
            for q in ls(q):
                if q.is_empty or q.area<14: continue
                (parts if 'building:part' in t else big).append([q,h,lv,nm,{**t,'_i':e['id']} if EXT else t,num(t.get('min_height')) or 0])
pu=unary_union([p[0] for p in parts if p[1]]); D2=deck.buffer(-1.0)
for src,isp in((big,0),(parts,1)):
    for q,h,lv,nm,t,mn in src:
        if isp and not h: continue
        if not isp and nm!='ガラス棟' and q.intersection(pu).area>.55*q.area: continue
        d=corr.distance(q); 
        if d>(430 if (h or 0)<80 else 620) or q.centroid.x<XA-80 or q.centroid.x>XB+120: continue
        a=q.area; est=not h
        if not h: h=lv*3.75+1.5 if lv else (3.2 if a<40 else 24+10*rnd.random() if a<150 else 30+8*rnd.random() if a<900 else 33)
        if q.intersection(D2).area>.15*a:
            if nm=='東京駅丸の内駅舎': pass
            else:
                q=q.difference(deck.buffer(.5)); q=max(ls(q),key=lambda g:g.area) if not q.is_empty else q
                if q.is_empty or q.area<20: continue
        if t.get('building')=='roof' and nm!='グランルーフ': continue
        gl='glass' in t.get('building:material','')
        k='grey' if nm=='ガラス棟' else 'brick' if '駅舎' in nm else 'roof' if nm=='グランルーフ' else 'glass' if gl or h>=100 and rnd.random()<.35 else 'fin' if h>=60 and rnd.random()<.75 else 'stone' if h>=60 else 'ribbon' if a>900 and rnd.random()<.6 else 'punch' if a>420 else 'shop' if rnd.random()<.55 else 'tile'
        k={'JPタワー':'fin','グラントウキョウサウスタワー':'glass','グラントウキョウノースタワー':'glass','有楽町イトシア':'metal','イトシアプラザ':'glass','読売会館':'rib','東京交通会館':'kotsu','東京国際フォーラム':'metal','東京ビルディング':'glass','有楽町マリオン':'mirror','丸の内ビルディング':'stone','新丸の内ビルディング':'stone'}.get(nm,k)
        c=q.centroid
        if isp and 60<c.x<300 and -60<c.y<200 and h>30:                                     # Tokyo International Forum: lens-shaped glass hall, four halls in light grey
            k='hall' if c.y<0 and a>900 else 'metal'
            if k=='hall': h=57.5
        q=q.simplify(.35 if k not in('hall','grey') else .12); 
        if nm=='グランルーフ': mn=17.5; h=21
        if q.is_empty or q.geom_type!='Polygon': continue
        if k=='brick':
            h=14.6; dm=[g for g in ls(q.buffer(-11.5)) if g.area>4]; dome=[[round(g.centroid.x,1),round(g.centroid.y,1)] for g in sorted(dm,key=lambda g:-g.area)[:6]]; print('station cores',dome,[round(g.area) for g in dm])
            for i,(o_,z0,z1) in enumerate(((1.0,14.6,16.4),(2.0,16.4,18.0),(3.4,18.0,19.4),(5.2,19.4,20.4))):
                for g in ls(q.buffer(-o_).simplify(.3)): g.area>8 and B.append(dict(p=ring(g),h=z1,b=z0,k='slate',t=.5))
        B.append(dict(p=ring(q),h=round(h,1),b=round(mn,1),k=k,t=round(float(rnd.random()),3),**({'i':t['_i']} if EXT else {}),**({'n':nm} if nm in('ガラス棟','東京駅丸の内駅舎','東京交通会館','読売会館','グランルーフ') else {}))); seen+=est
# ---------- streets, trees ----------
rd=[]
for e in E:
    t=e.get('tags',{}); k=t.get('highway')
    if e['type']!='way' or k not in WD or lay(t)>1 or (lay(t)<0 or t.get('tunnel')) and t.get('name') not in UNDER or t.get('area')=='yes' or t.get('indoor'): continue
    g=LineString([f(p) for p in e['geometry']]).simplify(.4); 
    if corr.distance(g)>420: continue
    n=num(t.get('lanes')); one=t.get('oneway')=='yes'; w=(n*3.2+1 if n else WD[k]*(.55 if one else 1)); rd.append(dict(w=round(w,1),k=0 if k in('service','pedestrian','living_street') else 1,l=lay(t),p=[round(v,1) for c in g.coords for v in c]))
tree=[round(v,1) for e in TR if e['type']=='node' for v in f(e) ]
sys.path.insert(0,R+'/src')
# door centres of cars 1..11 relative to the middle of the train (+ = towards car 1), from the car model
dm=[-7.41,-2.47,2.47,7.41]; dr=[]
for n in range(1,12):
    x=(6-n)*20; d=[-7.41,-2.47,2.47,6.055] if n in(1,11) else [-6.686,-2.47,2.47,7.41] if n==10 else dm; dr+=[round(x+(v if n<11 else -v),3) for v in d]
fl=lambda p,s=1:[round(float(v),3) for q in p[::s] for v in q]
i0=max(0,int((sT-420)/2)); M2=M[i0:]; off=ds[i0]
o=dict(G=G,dome=dome,sT=round(sT-off,3),sY=round(sY-off,3),main=fl(M2),step=round(float(ds[-1]/(len(M)-1)),7),paths=[dict(k=k,p=fl(p,2) if len(p)%2 else fl(np.r_[p[::2],p[-1:]])) for k,p in P],plat=plat,slab=slab,wall=walls,gap=[ring(q) for q in ls(gap)],portal=portal,b=B,road=rd,tree=tree,doors=sorted(dr))
json.dump(o,open(OUT,'w'),separators=(',',':'),ensure_ascii=False); print('buildings',len(B),'height estimated',seen,'roads',len(rd),'trees',len(tree)//2,'paths',[(p['k'],len(p['p'])//2) for p in o['paths'] if p['k']!='j'],'bytes',os.path.getsize(OUT))
# clearances
for p,l in zip(P,allr[1:]):
    if p[0] in 'ik': 
        d=[l.distance(Point(m)) for m in M[::5] if abs(m[0])<620]; print('gap to',p[0],'min %.2f max %.2f'%(min(d),max(d)))
if '-v' in sys.argv:
    for q in plat:
        if q['r'] in('5;6','3;4','1;2'): a=q['a']; v=[(round(at(np.array((a[i],a[i+1])))),a[i+2]) for i in range(0,len(a),3)]; print(q['st'],q['r'],'stop',round(sT if q['st']=='T' else sY),'slices',v[:7],'...',v[-9:])
