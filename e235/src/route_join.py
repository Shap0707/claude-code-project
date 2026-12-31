"""Second part of the line, Yurakucho -> Shimbashi, put behind the first one: web/route.json keeps every number and every index it had north of x=900.
first:  XB=2060 OUT=work/full.json python route.py        then: python route_join.py work/base.json work/full.json"""
import json,sys,os,math
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import affinity
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=json.load(open(sys.argv[1])); B=json.load(open(sys.argv[2])); CUT=880
P2=lambda f:np.array(f,float).reshape(-1,2); G=A['G']
rnd=np.random.default_rng(11)
def proj(m,step,q):
    d=np.hypot(*(m-q).T); i=int(d.argmin()); best=None
    for k in(i-1,i):
        if 0<=k<len(m)-1: a,b=m[k],m[k+1]; t=float(np.clip((q-a)@(b-a)/((b-a)@(b-a)),0,1)); e=np.hypot(*(a+(b-a)*t-q)); best=min(best,(e,(k+t)*step)) if best else (e,(k+t)*step)
    return best
def at(m,step,s): i=int(s/step); t=s/step-i; return m[i]*(1-t)+m[i+1]*t
ma,mb=P2(A['main']),P2(B['main']); o=dict(A); o['main'],o['step']=B['main'],B['step']
for k in('sT','sY'): e,s=proj(mb,B['step'],at(ma,A['step'],A[k])); o[k]=round(s,3); print(k,A[k],'->',o[k],'off by %.4f m'%e)
# ---------- tracks keep their numbers; each runs on to the south
assert [p['k'] for p in A['paths']]==[p['k'] for p in B['paths']]
o['paths']=B['paths']; worst=0
for a,b in zip(A['paths'],B['paths']):
    p,q=P2(a['p']),P2(b['p']); p=p[p[:,0]<860]
    if len(p): u,v=q[:-1],q[1:]; d=v-u; t=np.clip(((p[:,None]-u)*d).sum(2)/((d*d).sum(1)+1e-9),0,1); worst=max(worst,np.hypot(*np.moveaxis(p[:,None]-u-d*t[...,None],2,0)).min(1).max())
print('tracks: greatest change north of the join %.3f m'%worst)
# ---------- platforms, slabs, openings, portals
o['plat']=A['plat']+[q for q in B['plat'] if q['st']=='S']
mx=lambda r:max(r[::2]); mn=lambda r:min(r[::2])
o['slab']=[s for s in A['slab'] if mx(s['p'][0])<CUT+.05]+[s for s in B['slab'] if mn(s['p'][0])>CUT-.05]
o['gap']=A['gap']+[g for g in B['gap'] if mn(g[0])>900]; o['portal']=[p for p in A['portal'] if p['o'][0]<CUT]+[p for p in B['portal'] if p['o'][0]>=CUT]
# ---------- walls: the old ones keep their place in the list, cut where the new ones begin
def clip(p,x0,x1):
    if len(p)<4: return []
    g=LineString(P2(p)).intersection(box(x0,-2000,x1,2000)); g=[q for q in(g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='LineString' and q.length>.05]
    from shapely.ops import linemerge
    if len(g)>1: h=linemerge(g); g=list(h.geoms) if hasattr(h,'geoms') else [h]
    return [[round(v,2) for c in q.coords for v in c] for q in g]
W=[]; extra=[]
for w in A['wall']: q=clip(w['p'],-5000,CUT); W.append(dict(w,p=q[0] if q else [])); extra+=[dict(w,p=r) for r in q[1:]]
new=[dict(w,p=r) for w in B['wall'] if w['k']!='chuo' for r in clip(w['p'],CUT,5000)]
o['wall']=W+extra+new; print('walls',len(A['wall']),'kept,',len(new),'new; first new index',len(W)+len(extra))
# ---------- buildings
deck=unary_union([Polygon(P2(s['p'][0])).buffer(.05) for s in o['slab'] if s['k']<2]); line=LineString(mb)
keep=[]; old=[(Polygon(P2(b['p'][0])),b) for b in A['b']]; cen={(round(q.centroid.x),round(q.centroid.y)) for q,_ in old}; from shapely.strtree import STRtree; T=STRtree([q for q,_ in old])
KK={1375153697,1375153696,1375153695}; NSB=24013305; STA=181032491; SKIP={STA,665702986,1434671685,665702987,275929292,149380577,1554347835}; LOW={}
for b in A['b']:                                              # the arcade under the expressway is two storeys high, not a block
    q=Polygon(P2(b['p'][0])); 
    if abs(q.centroid.x-963)<40 and abs(q.centroid.y-75)<6 and q.length>200: print('arcade in the first part was',b['h'],b['k']); b.update(h=10.6,k='kka',n='kk')
sta=None; full=json.load(open(R+'/data/yurakucho_shimbashi_osm.json'))['elements']
for b in B['b']:
    q=Polygon(P2(b['p'][0])); c=q.centroid; i=b.pop('i',0)
    if c.x<CUT-60 or i in SKIP: continue
    if c.x<1021 and ((round(c.x),round(c.y)) in cen or any(old[j][0].intersection(q).area>.3*q.area for j in T.query(q))): continue
    d=line.distance(q)
    if b['h']<45 and d>230: continue
    if b['b']>0 and b['h']<40: continue
    if i in KK: b.update(h=10.6,k='kka',n='kk')
    if i==NSB:
        b.update(h=17.2,k='ami'); t=q.buffer(-1.5,join_style=2); tw=affinity.translate(affinity.scale(q.minimum_rotated_rectangle,.62,.60),6,-3).intersection(t); keep.append(dict(p=[[round(v,2) for c in tw.exterior.coords[:-1] for v in c]],h=43,b=17.2,k='mirror',t=.35,n='tower'))
    if b['h']>=95: b['k']={0:'glass',1:'fin',2:'ribbon',3:'glass'}[int(rnd.integers(4))] if b['k'] in('fin','stone','punch') else b['k']
    keep.append(b)
o['b']=A['b']+keep; print('buildings',len(A['b']),'+',len(keep))
# ---------- streets, trees
key=lambda r:(round(r['w'],1),tuple(r['p'][:4]),len(r['p'])); have={key(r) for r in A['road']}; nr=[r for r in B['road'] if key(r) not in have and max(r['p'][::2])>820 and line.distance(LineString(P2(r['p'])))<260]; o['road']=A['road']+nr
ta=P2(A['tree']); tb=P2(B['tree']); tn=[t for t in tb if (np.hypot(*(ta-t).T).min()>2.5) and line.distance(Point(t))<200]; o['tree']=A['tree']+[round(float(v),1) for t in tn for v in t]; print('roads +',len(nr),'trees +',len(tn))
# ---------- Shimbashi: the stop, and the big roof over the three islands
S={q['r']:q for q in o['plat'] if q['st']=='S'}; p4=P2(S['3;4']['a']) if 0 else np.array(S['3;4']['a']).reshape(-1,3); s0,s1=[proj(mb,B['step'],p4[i,:2])[1] for i in(0,-1)]; o['sS']=round((s0+s1)/2,3); print('Shimbashi: platform from %.1f to %.1f, stop at %.1f, %.0f m after Yurakucho'%(s0,s1,o['sS'],o['sS']-o['sY']))
en=lambda p,LA=35.6780,LO=139.7655:np.array([(p['lon']-LO)*111320*math.cos(math.radians(LA)),(p['lat']-LA)*110940]); T5=np.array((100.3,359.9)); Y3=np.array((-220.7,-339.2)); U=(Y3-T5)/np.linalg.norm(Y3-T5); V=np.array((U[1],-U[0])); C0=(T5+Y3)/2; f=lambda p:(lambda d:(float(d@U),float(d@V)))(en(p)-C0)
e=next(e for e in full if e['id']==STA); q=Polygon([f(p) for p in e['geometry']]).buffer(0); east=q.difference(deck.buffer(.15)); east=[g for g in(east.geoms if hasattr(east,'geoms') else [east]) if g.area>60]; o['sta']=[[round(v,2) for c in g.simplify(.4).exterior.coords[:-1] for v in c] for g in east]; print('station buildings outside the viaduct',[(round(g.area),[round(v) for v in g.bounds]) for g in east])
json.dump(o,open(R+'/web/route.json','w'),separators=(',',':'),ensure_ascii=False); print('bytes',os.path.getsize(R+'/web/route.json'))
