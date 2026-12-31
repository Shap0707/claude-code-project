import json,math,numpy as np
from shapely.geometry import LineString,Polygon,Point
R='/home/user/e235'; A=json.load(open(R+'/data/tokyo_yurakucho_osm.json'))['elements']; B=json.load(open(R+'/data/yurakucho_shimbashi_osm.json'))['elements']
LA,LO=35.6780,139.7655; en=lambda p:np.array([(p['lon']-LO)*111320*math.cos(math.radians(LA)),(p['lat']-LA)*110940])
T5=np.array((100.3,359.9)); Y3=np.array((-220.7,-339.2)); U=(Y3-T5)/np.linalg.norm(Y3-T5); W=np.array((U[1],-U[0])); C=(T5+Y3)/2; f=lambda p:(lambda d:(float(d@U),float(d@W)))(en(p)-C)
D=json.load(open('/tmp/claude-0/s/278336192835/scratchpad/osm7/full.json')); m=np.array(D['main']).reshape(-1,2); L=LineString(m); seen=set(); O=[]
for e in A+B:
    t=e.get('tags',{})
    if (e['type'],e['id']) in seen or not('building' in t or 'building:part' in t or t.get('leisure') or t.get('amenity') in('fountain','bench') or t.get('landuse')): continue
    seen.add((e['type'],e['id'])); g=e.get('geometry') or [p for x in e.get('members',[]) if x.get('role')!='inner' for p in (x.get('geometry') or [])]
    if len(g)<3: continue
    q=np.array([f(p) for p in g]); c=q.mean(0); d=L.distance(LineString(q)); 
    if 880<c[0]<1800 and (d<75 or 'height' in t and d<350): O.append((round(c[0]),round(c[1]),round(d),e['type'][0],e['id'],[round(v) for v in (*q.min(0),*q.max(0))],{k:v for k,v in t.items() if k in('name','height','building:levels','building','building:part','leisure','landuse','layer','min_height','building:material','roof:shape')}))
for o in sorted(O): print(*o)
