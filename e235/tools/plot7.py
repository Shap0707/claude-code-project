import json,sys
from PIL import Image,ImageDraw,ImageFont
D=json.load(open(sys.argv[1])); x0,x1,z0,z1=map(float,sys.argv[3:7]); k=float(sys.argv[7]); im=Image.new('RGB',(int((x1-x0)*k),int((z1-z0)*k)),'#e9e6df'); d=ImageDraw.Draw(im)
T=lambda p:[((p[i]-x0)*k,(p[i+1]-z0)*k) for i in range(0,len(p),2)]
for r in D['road']: d.line(T(r['p']),fill='#ffffff' if r['k'] else '#f6f3cf',width=max(1,int(r['w']*k)))
for b in D['b']: d.polygon(T(b['p'][0]),fill={'brick':'#c88','glass':'#9bc','fin':'#abc','stone':'#cba'}.get(b['k'],'#bbb'),outline='#777')
for s in D['slab']: d.polygon(T(s['p'][0]),fill=['#c9b8a0','#9fb0b8','#aaa'][s['k']])
for g in D['gap']: d.polygon(T(g[0]),fill='#f2d64b')
for q in D['plat']:
    d.polygon(T(q['p']),fill='#6c8',outline='#063')
    c=T(q['p']); d.text((sum(a for a,_ in c)/len(c),sum(b for _,b in c)/len(c)),q['st']+q['r'],fill='#000')
col=dict(y='#0a0',i='#5c0',k='#07f',t='#f70',s='#00a',c='#e30',j='#555',u='#339')
for i,p in enumerate(D['paths']): 
    d.line(T(p['p']),fill=col[p['k']],width=1); q=[v for v in T(p['p']) if 0<v[0]<im.width]
    if q: d.text(q[len(q)//2],f"{i}{p['k']}",fill='#000')
d.line(T(D['main']),fill='#0a0',width=2)
wc=dict(sideW='#a00',sideE='#a0a',sideS='#00f',bridgeW='#f00',bridgeE='#f0f',bridgeS='#08f',rust='#840',abut='#000')
for w in D['wall']: d.line(T(w['p']),fill=wc.get(w['k'],'#999'),width=1)
for x in range(int(x0//50*50),int(x1),50): d.line([((x-x0)*k,0),((x-x0)*k,6)],fill='#000'); d.text(((x-x0)*k+2,0),str(x),fill='#000')
for z in range(int(z0//50*50),int(z1),50): d.text((0,(z-z0)*k),str(z),fill='#000')
im.save(sys.argv[2])
