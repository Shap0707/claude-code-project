import json,sys
S='/tmp/claude-0/s/278336192835/scratchpad/osm7/'
m=json.load(open(S+'m.json'))['elements']; N={e['id']:e for e in m if e['type']=='node'}; W={e['id']:e for e in m if e['type']=='way'}
K=('building','building:part','highway','railway','public_transport','landuse','natural','man_made','leisure','amenity','barrier'); o=[]
gw=lambda w:[dict(lat=N[i]['lat'],lon=N[i]['lon']) for i in w['nodes'] if i in N]
for e in m:
    t=e.get('tags') or {}
    if not any(k in t for k in K): continue
    d=dict(type=e['type'],id=e['id'],tags=t)
    if e['type']=='node':
        if t.get('natural')=='tree' or 'railway' in t: o.append({**d,'lat':e['lat'],'lon':e['lon']})
    elif e['type']=='way':
        g=gw(e)
        if len(g)>1: o.append({**d,'nodes':[i for i in e['nodes'] if i in N],'geometry':g})
    else:
        mm=[]
        for x in e['members']:
            if x['type']=='way' and x['ref'] in W: mm.append(dict(type='way',ref=x['ref'],role=x['role'],geometry=gw(W[x['ref']])))
        if mm and any(k in t for k in ('building','building:part','railway','public_transport','leisure')): o.append({**d,'members':mm})
json.dump(dict(source='(c) OpenStreetMap contributors, ODbL',elements=o),open('/home/user/e235/data/yurakucho_shimbashi_osm.json','w'),ensure_ascii=False,separators=(',',':'))
import collections,os; print(len(o),os.path.getsize('/home/user/e235/data/yurakucho_shimbashi_osm.json')); print(collections.Counter(next(k for k in K if k in e['tags']) for e in o))
for e in o:
    t=e['tags']
    if 'building' in t and t.get('name') and e['type']!='node': print(t['name'],'h',t.get('height'),'lv',t.get('building:levels'),t.get('building'),end=' / ')
