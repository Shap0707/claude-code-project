import json,math,numpy as np
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
R='/home/user/e235'; A=json.load(open(R+'/data/tokyo_yurakucho_osm.json'))['elements']; B=json.load(open(R+'/data/yurakucho_shimbashi_osm.json'))['elements']
LA,LO=35.6780,139.7655; en=lambda p:np.array([(p['lon']-LO)*111320*math.cos(math.radians(LA)),(p['lat']-LA)*110940])
T5=np.array((100.3,359.9)); Y3=np.array((-220.7,-339.2)); U=(Y3-T5)/np.linalg.norm(Y3-T5); W=np.array((U[1],-U[0])); C=(T5+Y3)/2; f=lambda p:(lambda d:(float(d@U),float(d@W)))(en(p)-C)
D=json.load(open(S:='/tmp/claude-0/s/278336192835/scratchpad/osm7/full.json')); dk=unary_union([Polygon(list(zip(s['p'][0][::2],s['p'][0][1::2]))).buffer(.05) for s in D['slab'] if s['k']<2])
seen=set()
for e in A+B:
    t=e.get('tags',{})
    if e['type']=='way' and 'highway' in t and e['id'] not in seen:
        seen.add(e['id']); g=LineString([f(p) for p in e['geometry']]); i=g.intersection(dk)
        if i.length>4 and i.centroid.x>420: print(round(i.centroid.x),round(i.centroid.y),'len',round(i.length),t['highway'],{k:v for k,v in t.items() if k in('name','layer','tunnel','lanes','covered','width','bridge','indoor','level','oneway')})
