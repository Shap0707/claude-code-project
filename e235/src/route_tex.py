"""textures of the Tokyo - Yurakucho section: facades (colour / roughness / lit windows), viaduct walls, track bed, station signs"""
import numpy as np,os,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O=R+'/web/route/'; F=R+'/fonts/'; os.makedirs(O,exist_ok=True); rng=np.random.default_rng(77)
def font(n,s,w):
    f=ImageFont.truetype(F+n,s); f.set_variation_by_axes([w]); return f
JP=lambda s,w=700:font('NotoSansJP.ttf',s,w); EN=lambda s,w=700:font('Arimo.ttf',s,min(w,700))
N=1024
def noise(a,s=1.,seed=0):
    r=np.random.default_rng(seed); x=np.zeros((N,N))
    for k,w in((8,.5),(32,.3),(256,.2)): g=r.random((k,k)); g=np.pad(g,((0,1),(0,1)),'wrap'); x+=w*np.asarray(Image.fromarray((g*255).astype('uint8')).resize((N,N),3)).astype(float)/255
    b=np.asarray(a).astype(float)*(1+s*(x[...,None]-.5)); return Image.fromarray(np.clip(b,0,255).astype('uint8'))
KIND={}
class Fac:
    def __init__(s,k,w,h,wall,rough=.85): s.k=k; s.w,s.h=w,h; s.c=Image.new('RGB',(N,N),wall); s.r=Image.new('L',(N,N),int(rough*255)); s.e=Image.new('RGB',(N,N),0); s.dc,s.dr,s.de=[ImageDraw.Draw(i) for i in(s.c,s.r,s.e)]
    def px(s,b): return [b[0]/s.w*N,N-b[3]/s.h*N,b[2]/s.w*N,N-b[1]/s.h*N]
    def box(s,x0,z0,x1,z1,c,r=None): 
        q=s.px((x0,z0,x1,z1)); s.dc.rectangle(q,fill=c)
        if r is not None: s.dr.rectangle(q,fill=int(r*255))
    def win(s,x0,z0,x1,z1,base=(52,66,80),var=26,lit=.42,blind=.35,frame=None):
        q=s.px((x0,z0,x1,z1)); v=rng.normal(0,var*.4); c=tuple(int(np.clip(b+v+rng.normal(0,3),8,235)) for b in base); s.dc.rectangle(q,fill=c); s.dr.rectangle(q,fill=22); h=q[3]-q[1]
        for i in range(6): a=1+.10*(5-i)/5; s.dc.rectangle([q[0],q[1]+h*i/6,q[2],q[1]+h*(i+1)/6],fill=tuple(int(min(255,t*a)) for t in c))
        if rng.random()<blind: d=rng.uniform(.15,.75); t=tuple(int(.45*t+.55*u) for t,u in zip(c,(186,186,178))); s.dc.rectangle([q[0],q[1],q[2],q[1]+h*d],fill=t); s.dr.rectangle([q[0],q[1],q[2],q[1]+h*d],fill=70)
        if rng.random()<lit: k=rng.uniform(.35,1); w=rng.choice(3,p=[.55,.3,.15]); t=((255,226,176),(226,236,255),(255,206,140))[w]; s.de.rectangle(q,fill=tuple(int(k*u) for u in t)); s.de.rectangle([q[0],q[1]+h*.78,q[2],q[3]],fill=tuple(int(k*.45*u) for u in t))
        if frame: s.dc.rectangle(q,outline=frame,width=3)
    def save(s,sc=.10):
        noise(s.c,sc,len(KIND)).resize((512,512),1).save(O+f'f_{s.k}.jpg',quality=80); s.r.resize((256,256),1).save(O+f'r_{s.k}.jpg',quality=70); s.e.filter(ImageFilter.GaussianBlur(1.2)).resize((256,256),1).save(O+f'e_{s.k}.jpg',quality=70); KIND[s.k]=[s.w,s.h]
f=Fac('glass',12,16,(150,160,168),.4)
for i in range(4):
    for j in range(8): f.win(j*1.5+.05,i*4+1.05,j*1.5+1.45,i*4+3.92,(82,112,138),34,.45,.25)
    for j in range(8): f.box(j*1.5+.05,i*4+.08,j*1.5+1.45,i*4+1.0,(96,116,132),.3)
    f.box(0,i*4+3.94,12,i*4+4.02,(196,202,206),.5)
f.save(.05)
f=Fac('stone',12,16,(196,188,174))
for i in range(4):
    for j in range(4): f.box(j*3+.42,i*4+.5,j*3+2.58,i*4+3.6,(120,114,104)); f.win(j*3+.50,i*4+.95,j*3+1.47,i*4+3.5); f.win(j*3+1.53,i*4+.95,j*3+2.50,i*4+3.5); f.box(j*3+.5,i*4+.52,j*3+2.5,i*4+.9,(150,146,138),.6); f.box(j*3+.06,i*4,j*3+.12,i*4+4,(170,162,150))
    f.box(0,i*4+3.72,12,i*4+3.78,(168,160,148))
f.save()
f=Fac('fin',12,16,(64,72,78),.35)                       # office towers of Marunouchi: dark glass behind light vertical fins
for i in range(4):
    for j in range(8): f.win(j*1.5+.02,i*4+1.0,j*1.5+1.48,i*4+3.7,(58,74,86),26,.5,.3); f.box(j*1.5+.02,i*4+.05,j*1.5+1.48,i*4+.95,(74,82,88),.4)
    f.box(0,i*4+3.72,12,i*4+3.82,(120,124,124),.6)
for j in range(8): f.box(j*1.5-.16,0,j*1.5+.16,16,(198,190,176),.7); f.box(j*1.5+.16,0,j*1.5+.24,16,(40,44,48),.7)
f.box(11.84,0,12,16,(198,190,176),.7)
f.save(.06)
f=Fac('ribbon',12,14.4,(178,176,168))
for i in range(4):
    for j in range(8): f.win(j*1.5+.03,i*3.6+1.05,j*1.5+1.47,i*3.6+2.95,(48,60,70),24,.5,.45)
    f.box(0,i*3.6+2.95,12,i*3.6+3.05,(120,120,116)); f.box(0,i*3.6+.98,12,i*3.6+1.05,(222,220,212))
    for j in range(4): f.box(j*3-.015,i*3.6-.6,j*3+.015,i*3.6+1,(150,148,140))
f.save()
f=Fac('punch',9.6,14.4,(168,152,134))
for i in range(4):
    for j in range(4): f.box(j*2.4+.36,i*3.6+.86,j*2.4+2.04,i*3.6+2.84,(110,100,90)); f.win(j*2.4+.42,i*3.6+.92,j*2.4+1.19,i*3.6+2.78); f.win(j*2.4+1.23,i*3.6+.92,j*2.4+1.98,i*3.6+2.78); f.box(j*2.4+.30,i*3.6+.78,j*2.4+2.10,i*3.6+.86,(196,184,168))
    for z in np.arange(0,3.6,.30): f.box(0,i*3.6+z,9.6,i*3.6+z+.02,(150,134,118))
f.save()
f=Fac('tile',7.2,12.8,(146,112,92))
for i in range(4):
    for z in np.arange(0,3.2,.2): f.box(0,i*3.2+z,7.2,i*3.2+z+.02,(126,96,78))
    for j in range(3): f.win(j*2.4+.3,i*3.2+.8,j*2.4+2.1,i*3.2+2.5,(44,54,62),24,.5,.5,(200,200,196))
    j=rng.integers(3); f.box(j*2.4+.5,i*3.2+.12,j*2.4+1.3,i*3.2+.68,(206,206,200)); f.box(0,i*3.2+3.0,7.2,i*3.2+3.12,(186,176,164))
f.save()
f=Fac('shop',7.2,12.8,(206,204,198)); cs=((190,48,44),(36,92,160),(236,186,40),(40,130,80),(240,240,236),(60,60,66))
for i in range(4):
    for j in range(2): f.win(j*3.2+.35,i*3.2+.55,j*3.2+3.15,i*3.2+2.65,(54,64,72),30,.6,.5,(120,120,120)); f.box(j*3.2+1.72,i*3.2+.55,j*3.2+1.78,i*3.2+2.65,(130,130,130))
    f.box(0,i*3.2+2.82,7.2,i*3.2+2.92,(170,168,160)); c=cs[rng.integers(6)]; f.box(6.72,i*3.2+.3,7.08,i*3.2+2.9,c,.4); q=f.px((6.72,i*3.2+.3,7.08,i*3.2+2.9)); f.de.rectangle(q,fill=tuple(int(.8*u) for u in c))
f.save()
f=Fac('metal',16,12,(172,172,168),.6)
for i in range(6):
    for j in range(8): v=int(rng.normal(0,5)); f.box(j*2+.02,i*2+.02,j*2+1.98,i*2+1.98,(174+v,173+v,168+v),.55)
for j in range(8): f.win(j*2+.05,8.2,j*2+1.95,9.8,(60,74,86),20,.6,.1)
f.save(.06)
f=Fac('mirror',12,12,(70,80,90),.2)
for i in range(6):
    for j in range(8): f.win(j*1.5+.03,i*2+.03,j*1.5+1.47,i*2+1.97,(98,124,146),30,.22,.05)
f.save(.04)
f=Fac('brick',8,10,(150,66,46))
for z in np.arange(0,10,.18): f.box(0,z,8,z+.02,(126,56,40))
for z in(0,.9,4.75,5.1,9.4,9.85): f.box(0,z,8,z+.2,(226,218,204))
for i in range(2):
    for j in range(2):
        x=j*4+2; z=i*5+1.3; f.box(x-1.05,z-.2,x+1.05,z+3.0,(230,224,212)); f.win(x-.75,z,x+.75,z+2.7,(58,62,64),14,.7,.3); f.box(x-.03,z,x+.03,z+2.7,(232,228,218)); f.box(x-.75,z+1.6,x+.75,z+1.66,(232,228,218))
        for e in(-1.9,1.55): f.box(x+e,z-.2,x+e+.35,z+3.1,(222,212,196))
f.save()
f=Fac('hall',8,8,(120,146,160),.15)
for i in range(4):
    for j in range(4): f.win(j*2+.03,i*2+.03,j*2+1.97,i*2+1.97,(116,148,164),26,.75,0); 
for i in range(5): f.box(0,i*2-.04,8,i*2+.04,(226,230,232),.4); f.box(i*2-.03,0,i*2+.03,8,(214,220,224),.4)
f.save(.04)
f=Fac('grey',8,8,(138,140,142),.6)                      # stone-clad wall of the Forum
for i in range(8):
    for j in range(4): v=int(rng.normal(0,4)); f.box(j*2+.02,i*1+.03,j*2+1.98,i*1+.98,(140+v,142+v,145+v),.6)
    f.box(0,i*1-.02,8,i*1+.03,(108,104,100),.8)
f.save(.08)
f=Fac('rib',8,8,(206,200,188),.7)                       # fine horizontal louvres
for z in np.arange(0,8,.4): f.box(0,z,8,z+.16,(146,140,130),.8); f.box(0,z+.16,8,z+.22,(228,223,212),.7)
f.save(.05)
f=Fac('kotsu',12,14.4,(224,224,220))
for i in range(4):
    for j in range(8): f.win(j*1.5+.02,i*3.6+1.3,j*1.5+1.48,i*3.6+3.3,(44,72,112),18,.5,.15)
    f.box(0,i*3.6+3.3,12,i*3.6+3.38,(170,172,172))
f.save()
f=Fac('slate',6,3.6,(84,88,94),.7)
for i in range(12):
    for j in range(12): v=int(rng.normal(0,6)); f.box(j*.5+(i%2)*.25+.01,i*.3+.02,j*.5+(i%2)*.25+.49,i*.3+.3,(84+v,88+v,95+v),.65)
f.save(.12)
# viaduct flanks, 7.8 m high: brick arches (west) and concrete frame (east)
f=Fac('arch',9,7.8,(134,72,54))
for z in np.arange(0,7.8,.16): f.box(0,z,9,z+.02,(112,60,46))
f.box(0,6.55,9,7.8,(158,152,142)); f.box(0,6.30,9,6.6,(176,168,156)); q=f.px((1.0,0,8.0,5.6)); g=f.px((1.0,-2.6,8.0,5.7)); f.dc.ellipse(f.px((.55,-1.5,8.45,6.05)),fill=(168,150,132)); f.dc.ellipse(f.px((1.0,-1.5,8.0,5.6)),fill=(34,32,32)); f.box(1.0,0,8.0,2.05,(34,32,32)); f.box(0,0,1.0,2.05,(134,72,54)); f.box(8,0,9,2.05,(134,72,54))
for j in range(4): f.win(1.25+j*1.66,.2,1.25+j*1.66+1.5,2.5,(70,64,56),20,.8,.2,(150,146,138))
f.box(1.0,2.6,8.0,3.2,(196,176,120)); f.de.rectangle(f.px((1.0,2.6,8.0,3.2)),fill=(220,190,120)); f.save(.18)
f=Fac('conc',10,7.8,(150,148,142))
f.box(0,6.2,10,7.8,(172,170,163)); f.box(0,6.12,10,6.2,(110,108,104)); f.box(1.1,0,8.9,5.2,(40,40,42)); 
for j in range(3): f.box(1.2+j*2.6,.1,1.2+j*2.6+2.4,2.9,tuple(int(v) for v in rng.integers(120,190,3)),.6); 
f.box(1.1,3.0,8.9,3.7,(206,204,196))
for x in np.arange(0,10,2.5): f.box(x,6.2,x+.03,7.8,(140,138,132))
f.save(.22)
json.dump(KIND,open(O+'kinds.json','w'))
# ---------- track bed 6 m x 3 m: ballast, sleepers, fastenings, rust along the rails ----------
W,H=2048,1024; b=Image.open(R+'/tex/ballast_col.jpg').convert('RGB'); px=W/6; t=b.resize((int(2*px)+1,int(2*px)+1),1); bed=Image.new('RGB',(W,H))
for i in range(4):
    for j in range(2): bed.paste(t,(round(i*2*px),round(j*2*px)))
a=np.asarray(bed).astype(float)*.92; Yc=np.abs((np.arange(H)+.5)/px-1.5); rust=np.exp(-((Yc-.566)/.17)**2)[:,None,None]*.42; a=a*(1-rust)+a*np.array([.92,.66,.50])*rust*1.02; fo=np.clip((Yc-1.15)/.35,0,1)[:,None,None]; bed=Image.fromarray(np.clip(a,0,255).astype('uint8'))
D=ImageDraw.Draw(bed); mk=Image.new('L',(W,H),0); dm=ImageDraw.Draw(mk); sl=Image.new('RGB',(W,H)); ds=ImageDraw.Draw(sl)
for i in range(10):
    x=(i*.6+.3)*px; w=.115*px; y0,y1=(1.5-1.0)*px,(1.5+1.0)*px; v=int(rng.normal(0,6)); dm.rectangle([x-w,y0,x+w,y1],fill=255); ds.rectangle([x-w,y0,x+w,y1],fill=(150+v,146+v,138+v)); ds.rectangle([x-w,y0,x-w+4,y1],fill=(176,172,164)); ds.rectangle([x+w-5,y0,x+w,y1],fill=(96,92,86))
    for e in(-1,1):
        y=(1.5+e*.566)*px; ds.rectangle([x-w,y-.24*px,x+w,y+.24*px],fill=(132+v,116+v,100+v)); ds.rectangle([x-.085*px,y-.09*px,x+.085*px,y+.09*px],fill=(58,48,42))
        for q in(-1,1): ds.rectangle([x-.05*px,y+q*.125*px-.05*px,x+.05*px,y+q*.125*px+.05*px],fill=(86,60,44)); ds.ellipse([x-7,y+q*.13*px-7,x+7,y+q*.13*px+7],fill=(122,92,70))
nz=np.asarray(Image.fromarray((rng.random((H//10,W//10))*255).astype('uint8')).resize((W,H),3)).astype(float); m=np.asarray(mk.filter(ImageFilter.GaussianBlur(5))).astype(float); m=np.clip((m-60-nz*.42)/22,0,1)[...,None]
s2=np.asarray(sl).astype(float)*(1+.10*(nz[...,None]/255-.5)); Image.fromarray((np.asarray(bed)*(1-m)+s2*m).astype('uint8')).resize((1536,768),1).save(O+'track.jpg',quality=82)
# ---------- signs ----------
A=Image.new('RGB',(2048,1400),(255,255,255)); D=ImageDraw.Draw(A); at={}; GR=(128,194,65)
def put(k,x,y,w,h): at[k]=[x/2048,1-(y+h)/1400,w/2048,h/1400,w/h]
def ctr(x,y,s,f,c): D.text((x,y),s,font=f,fill=c,anchor='mm')
def name(k,x,y,jp,kana,en,num,code,l,r):
    w,h=1000,330; D.rectangle([x,y,x+w,y+h],fill=(250,251,250)); D.rectangle([x,y+188,x+w,y+246],fill=GR); D.rectangle([x+w/2-29,y+188,x+w/2+29,y+246],fill=(60,120,40)); D.polygon([(x+w-70,y+188),(x+w,y+217),(x+w-70,y+246)],fill=(250,251,250)); D.polygon([(x+w-88,y+188),(x+w-18,y+217),(x+w-88,y+246)],fill=GR)
    ctr(x+w/2+20,y+78,jp,JP(112,800),(20,22,24)); ctr(x+w/2,y+160,kana+'   '+en,JP(34,600),(30,32,34)); D.rounded_rectangle([x+40,y+24,x+190,y+176],16,fill=(20,22,24)); ctr(x+115,y+46,code,EN(30,700),(255,255,255)); D.rounded_rectangle([x+50,y+66,x+180,y+168],10,outline=GR,width=11,fill=(255,255,255)); ctr(x+115,y+94,'JY',EN(38,700),(20,22,24)); ctr(x+115,y+138,num,EN(48,700),(20,22,24))
    D.text((x+30,y+258),l[0],font=JP(38,700),fill=(30,32,34)); D.text((x+30+D.textlength(l[0],font=JP(38,700))+14,y+272),l[1],font=EN(26,400),fill=(60,62,64)); t=D.textlength(r[0],font=JP(38,700)); u=D.textlength(r[1],font=EN(26,400)); D.text((x+w-30-t,y+258),r[0],font=JP(38,700),fill=(30,32,34)); D.text((x+w-44-t-u,y+272),r[1],font=EN(26,400),fill=(60,62,64)); put(k,x,y,w,h)
name('nT',10,10,'東京','とうきょう','Tokyo','01','TYO',('神田','Kanda'),('有楽町','Yūrakuchō')); name('nY',1030,10,'有楽町','ゆうらくちょう','Yūrakuchō','30','JY30'[:0],('東京','Tokyo'),('新橋','Shimbashi'))
name('iT',10,1040,'東京','とうきょう','Tokyo','01','TYO',('有楽町','Yūrakuchō'),('神田','Kanda')); name('iY',1030,1040,'有楽町','ゆうらくちょう','Yūrakuchō','30','',('新橋','Shimbashi'),('東京','Tokyo'))
def plate(k,x,y,no,line,to,en,col,w=980,h=150):
    D.rectangle([x,y,x+w,y+h],fill=(24,27,30)); D.rectangle([x+18,y+18,x+132,y+132],fill=col); ctr(x+75,y+75,no,EN(92,700),(255,255,255)); D.text((x+156,y+14),line,font=JP(50,700),fill=(255,255,255)); D.text((x+156,y+86),to,font=JP(36,600),fill=(235,238,240)); D.text((x+176+D.textlength(to,font=JP(36,600)),y+96),en,font=EN(26,400),fill=(200,204,208)); D.rectangle([x,y+h-8,x+w,y+h],fill=col); put(k,x,y,w,h)
KB=(0,178,229); OR=(246,139,30); CO=(241,90,34); SH=(0,94,170)
for k,(no,line,to,en,c) in enumerate([('5','山手線','品川・渋谷方面','for Shinagawa, Shibuya',GR),('4','山手線','上野・池袋方面','for Ueno, Ikebukuro',GR),('6','京浜東北線','品川・横浜方面','for Shinagawa, Yokohama',KB),('3','京浜東北線','上野・大宮方面','for Ueno, Omiya',KB),('3','山手線','品川・渋谷方面','for Shinagawa, Shibuya',GR),('2','山手線','東京・上野方面','for Tokyo, Ueno',GR),('4','京浜東北線','品川・横浜方面','for Shinagawa, Yokohama',KB),('1','京浜東北線','東京・上野方面','for Tokyo, Ueno',KB)]):
    plate('p%d'%k,10+(k%2)*1020,360+(k//2)*160,no,line,to,en,c)
A.save(O+'signs.png',optimize=True); json.dump(at,open(O+'signs.json','w')); print({f:os.path.getsize(O+f)//1024 for f in sorted(os.listdir(O))})
# ---------- platform floor, leaves ----------
f=np.full((512,512,3),182.); g=rng.random((512,512)); f+=(g[...,None]-.5)*26
for i in range(0,512,64): f[i:i+2]*=.80; f[:,i:i+2]*=.80
Image.fromarray(np.clip(f*np.array([1,.99,.96]),0,255).astype('uint8')).save(O+'pave.jpg',quality=82)
im=Image.new('RGBA',(512,512),(60,84,40,0)); D=ImageDraw.Draw(im)
for i in range(2600):
    a=rng.random()*6.283; r=235*np.sqrt(rng.random())*(.82+.18*np.sin(a*5+1)); x,y=256+r*np.cos(a),256+r*np.sin(a)*.92; v=rng.uniform(.55,1.25)*(1.15-.5*y/512); q=rng.uniform(5,12); b=rng.random()*3.14; D.polygon([(x+q*np.cos(b+t),y+q*np.sin(b+t)*.7) for t in(0,1.9,3.3,4.8)],fill=tuple(int(min(255,c*v)) for c in(88,118,52))+(255,))
im.save(O+'leaf.png',optimize=True); print(sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'KB',len(os.listdir(O)),'files')
