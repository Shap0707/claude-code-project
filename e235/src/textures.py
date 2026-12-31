"""E235-0 texture set: paint gradients, LED signs, decals, steel, interior screens."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=R+'/tex/'; F=R+'/fonts/'
rng=np.random.default_rng(235)
GREEN=np.array([124,190,88])/255.
def font(name,size,w):
    f=ImageFont.truetype(F+name,size); f.set_variation_by_axes([w]); return f
JP=lambda s,w=700: font('NotoSansJP.ttf',s,w)
EN=lambda s,w=700: font('Arimo.ttf',s,min(w,700))
def save(a,n,q=None):
    im=a if isinstance(a,Image.Image) else Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8'))
    im.save(T+n,quality=q or 92) if n.endswith('jpg') else im.save(T+n)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def hexdots(X,Y,p):
    """distance to nearest centre of a staggered dot lattice of pitch p"""
    h=p*np.sqrt(3)/2; best=np.full(X.shape,9e9)
    j0=np.floor(Y/h)
    for dj in(-1,0,1,2):
        j=j0+dj; off=np.where(j%2==0,0,.5)
        i=np.round(X/p-off); cx=(i+off)*p; cy=j*h
        best=np.minimum(best,np.hypot(X-cx,Y-cy))
    return best
def dotmask(X,Y,cov,p,px):
    d=hexdots(X,Y,p); r=np.where(cov>=.995,p,np.sqrt(np.clip(cov,0,1)*np.sqrt(3)/(2*np.pi))*p)
    r=np.where(cov>.82,p*(.475+(cov-.82)/.18*.13),r); r=np.where(cov<=.004,-1,r)
    return smooth(px,-px,d-r)

def checker(X,Y,cov,c,px):
    """the E235 halftone: a checkerboard whose green squares grow and black squares shrink with cov"""
    i=np.floor(X/c);j=np.floor(Y/c);fx=np.abs(X/c-i-.5);fy=np.abs(Y/c-j-.5);k=c/2
    d=((fx*c)**5+(fy*c)**5)**.2                      # rounded square metric
    ev=((i+j)%2==0); hg=k*1.03*np.minimum(1,2*cov); hb=k*1.03*np.minimum(1,2*(1-cov))
    g=np.where(cov<.03,0,np.where(cov>=.5,1,smooth(px,-px,d-hg))); b_=np.where(cov>.97,0,np.where(cov<=.5,1,smooth(px,-px,d-hb))); return np.where(ev,g,1-b_)
def quant(Z,c): return (np.floor(Z/c)+.5)*c          # coverage is constant along a row

DOORCOV=lambda x: np.clip((.705-np.abs(x))/.180,0,1)          # solid green, halftone only at the left/right edges (measured on the side scan)
# ---------- 1. side door paint: 1.44 m wide x 2.16 m high (z 1.10..3.26) ----------
W,H=1024,1536
x=(np.arange(W)+.5)/W*1.44; z=3.32-(np.arange(H)+.5)/H*2.22
X,Z=np.meshgrid(x,z); C=.0100
m=checker(X-.72,Z,DOORCOV(quant(X-.72,C)),C,.0009); C=.0305
steel=np.array([.78,.785,.79])*(1+.02*rng.normal(size=(H,1)))[:,:,None]
col=GREEN[None,None]*m[...,None]+steel*(1-m[...,None]); save(col,'door_col.png')
orm=np.stack([np.ones_like(m),.34*m+.36*(1-m),1-m],-1); save(orm,'door_orm.png')

# ---------- 2. front: y -1.5..1.5, z .75..3.75 (inner loop black above, halftone, green below) ----------
N=2048; y=(np.arange(N)+.5)/N*3-1.5; z=3.75-(np.arange(N)+.5)/N*3
Y,Z=np.meshgrid(y,z); cov=np.clip((1.985-quant(Z,C))/(1.985-1.47),0,1)
m=checker(Y,Z,cov,C,.0009); blk=np.array([.010,.011,.012]); col=GREEN[None,None]*m[...,None]+blk*(1-m[...,None]); save(col,'front_col.png')

# ---------- 3. LED signs (dot matrix) ----------
def led(img,scale,name,bg=(4,4,5)):
    a=np.asarray(img.convert('RGB')).astype(float)/255; h,w,_=a.shape
    big=np.repeat(np.repeat(a,scale,0),scale,1)
    yy,xx=np.mgrid[0:h*scale,0:w*scale]; r=np.hypot((xx%scale)-scale/2+.5,(yy%scale)-scale/2+.5)
    k=smooth(scale*.56,scale*.30,r)[...,None]; out=big*k*1.0+big*.22*(1-k)
    save(out,name)
def grad(w,h,c0,c1,vert=False):
    t=np.linspace(0,1,h if vert else w); g=np.array(c0)*(1-t)[:,None]+np.array(c1)*t[:,None]
    a=np.repeat(g[:,None],w,1) if vert else np.repeat(g[None],h,0); return Image.fromarray(a.astype('uint8'))
def signfront():
    w,h=256,44; im=Image.new('RGB',(w,h),(1,1,2)); d=ImageDraw.Draw(im)
    f=JP(33,600); f2=EN(19,400); t1,t2='山手線','Yamanote Line'; w1=d.textlength(t1,font=f1) if False else d.textlength(t1,font=f); w2=d.textlength(t2,font=f2); x=(w-w1-w2-4)/2
    b=d.textbbox((x,0),t1,font=f); d.text((x,3-b[1]),t1,font=f,fill=(235,240,255)); d.text((x+w1+3,13),t2,font=f2,fill=(235,240,255)); d.rectangle([x-1,37,x+w1+w2+5,41],fill=(110,205,40)); led(im,6,'led_front.png')
    im=Image.new('RGB',(w,h),(1,2,2)); d=ImageDraw.Draw(im); r=np.random.default_rng(4)          # tail sign: red marker bars + flowers of the month
    for x in(3,237): d.rectangle([x,2,x+15,41],fill=(255,28,8))
    def fl(cx,cy,q,c,c2):
        d.line([(cx,cy),(cx-1,43)],fill=(40,130,30),width=2); d.polygon([(cx,40),(cx-7,33),(cx-2,40)],fill=(40,130,30))
        for k in range(14):
            a=k*2*np.pi/14; d.line([(cx,cy),(cx+q*np.cos(a),cy+q*.72*np.sin(a))],fill=c if k%2 else c2,width=2)
        d.ellipse([cx-2,cy-2,cx+2,cy+2],fill=(255,190,60))
    for cx,cy,q in((36,14,11),(56,22,8),(88,30,12),(112,18,14),(136,28,12),(158,22,10),(176,32,8),(216,14,12)): fl(cx,cy,q,(225,225,70),(190,205,60))
    for cx,cy,q in((68,10,6),(82,12,7),(192,10,6),(198,28,9)): fl(cx,cy,q,(230,235,255),(170,190,250))
    led(im,6,'led_rear.png')
signfront()
def signside():
    """full-colour side sign: white kanji, small yellow 'Bound for', English in two lines, green line-colour bar"""
    w,h=208,48; im=Image.new('RGB',(w,h),(2,2,3)); d=ImageDraw.Draw(im); W_=(236,238,255); Y_=(255,214,60)
    d.text((6,-1),'新宿・渋谷',font=JP(25,700),fill=W_); d.text((6,28),'方面',font=JP(10,600),fill=Y_); d.text((30,28),'Bound for',font=EN(10,600),fill=Y_)
    d.text((136,1),'Shinjuku',font=EN(14,600),fill=W_); d.text((136,19),'& Shibuya',font=EN(14,600),fill=W_); d.rectangle([4,42,203,46],fill=(110,205,40)); led(im,8,'led_side.png')
signside()
im=Image.new('RGB',(64,16),(2,2,2)); ImageDraw.Draw(im).text((3,-1),'1513G',font=EN(17,700),fill=(190,205,255)); led(im,10,'led_run.png')

# ---------- 4. brushed stainless (tile = 1 m) ----------
N=1024; a=rng.normal(size=(N,N))
k=np.exp(-.5*(np.fft.fftfreq(N)*N/3.0)**2)       # long streaks along X
s=np.fft.ifft(np.fft.fft(a,axis=1)*k,axis=1).real; s/=s.std()
b=rng.normal(size=(N,N)); fy,fx=np.meshgrid(np.fft.fftfreq(N)*N,np.fft.fftfreq(N)*N,indexing='ij')
c=np.fft.ifft2(np.fft.fft2(b)*np.exp(-.5*((fx/2.2)**2+(fy/3.)**2))).real; c/=c.std()
rough=.31+.022*s+.004*c; save(np.stack([np.ones_like(s),rough,np.ones_like(s)],-1),'steel_orm.jpg',90)
base=.835+.008*s+.0015*c; save(np.stack([base*.992,base,base*1.006],-1),'steel_col.jpg',92)
save(np.stack([np.ones_like(s),.56+.010*s+.004*c,np.ones_like(s)],-1),'steelm_orm.jpg',90); base=.775+.004*s+.0015*c; save(np.stack([base*.995,base,base*1.004],-1),'steelm_col.jpg',92)
# roof / generic painted grime
g=.36+.018*c+.02*a*.5; save(np.stack([g*1.0,g*1.0,g*.985],-1),'roof_col.jpg',88)

# ---------- 5. decal atlas 2048 (alpha) ----------
A=Image.new('RGBA',(2048,2048),(0,0,0,0)); D=ImageDraw.Draw(A); atlas={}
def put(n,x,y,w,h): atlas[n]=(x/2048,1-(y+h)/2048,(x+w)/2048,1-y/2048,w/h)
def txt(n,s,x,y,f,fill,pad=6):
    b=D.textbbox((0,0),s,font=f); w,h=b[2]-b[0]+2*pad,b[3]-b[1]+2*pad; D.text((x+pad-b[0],y+pad-b[1]),s,font=f,fill=fill); put(n,x,y,w,h); return w
ink=(44,48,52,255)
CARS=['クハE234-1','モハE234-3','モハE235-3','サハE235-1','モハE234-2','モハE235-2','サハE234-1','モハE234-1','モハE235-1','サハE235-4620','クハE235-1']
for i,s in enumerate(CARS):
    x,y=(i%2)*620+10,(i//2)*80+10
    k,e=s[:2],s[2:]; f1,f2=JP(50,600),EN(58,400)
    w1=D.textlength(k,font=f1); D.text((x+4,y-10),k,font=f1,fill=ink); D.text((x+8+w1,y-2),e,font=f2,fill=ink)
    put('car%d'%(i+1),x,y,int(w1+16+D.textlength(e,font=f2)),66)
txt('series','E235',10,560,EN(110,700),ink); txt('seriesS','series',330,590,EN(64,400),ink)
# JR mark (outline strokes)
def jr(n,x,y,h,c):
    t=h*.235; w=h*1.72
    D.line([(x+h*.46,y),(x+h*.46,y+h*.62)],fill=c,width=int(t))
    D.arc([x,y+h*.30,x+h*.46+t/2,y+h],0,180,fill=c,width=int(t))
    D.rectangle([x+h*.80,y,x+h*.80+t,y+h],fill=c)
    D.rounded_rectangle([x+h*.80,y,x+w-2,y+h*.60],radius=h*.29,outline=c,width=int(t))
    D.line([(x+h*1.12,y+h*.50),(x+h*1.60,y+h)],fill=c,width=int(t*1.05)); put(n,x,y,int(w),int(h))
jr('jr',640,560,120,(62,150,54,255)); jr('jrk',880,560,120,(112,117,120,255))
txt('set','01',1120,560,EN(110,400),(225,240,235,255))
for i in range(11):
    x,y=10+i*150,720; D.rounded_rectangle([x,y,x+130,y+130],14,fill=(150,184,208,255))
    s=str(i+1); f=EN(104,700); w=D.textlength(s,font=f); D.text((x+65-w/2,y+6),s,font=f,fill=(255,255,255,255)); put('no%d'%(i+1),x,y,130,130)
x,y=10,880; D.rounded_rectangle([x,y,x+300,y+170],14,fill=(30,110,190,255)); f=JP(54,800); D.text((x+42,y+8),'優先席',font=f,fill='white'); D.text((x+56,y+80),'Priority Seat',font=EN(32,700),fill='white')
D.ellipse([x+24,y+128,x+52,y+156],fill='white'); D.ellipse([x+92,y+128,x+120,y+156],fill='white'); D.ellipse([x+160,y+128,x+188,y+156],fill='white'); D.ellipse([x+228,y+128,x+256,y+156],fill='white'); put('prio',x,y,300,170)
x=330; D.rounded_rectangle([x,y,x+330,y+120],12,fill=(70,170,220,255)); D.text((x+40,y+4),'弱冷房車',font=JP(62,800),fill='white'); D.text((x+40,y+82),'Mildly Air-Conditioned',font=EN(24,700),fill='white'); put('cool',x,y,330,120)
x=680; D.rounded_rectangle([x,y,x+150,y+150],10,fill=(30,104,205,255)); D.ellipse([x+52,y+16,x+76,y+40],fill='white'); D.line([(x+64,y+42),(x+68,y+84),(x+98,y+86),(x+112,y+118),(x+124,y+114)],fill='white',width=11,joint='curve'); D.line([(x+67,y+62),(x+96,y+64)],fill='white',width=9); D.arc([x+26,y+58,x+96,y+128],20,262,fill='white',width=9); put('wheel',x,y,150,150)
x=850; D.rounded_rectangle([x,y,x+150,y+120],8,fill=(214,236,224,255)); D.rounded_rectangle([x+34,y+10,x+118,y+88],6,fill=(24,140,84,255)); D.rectangle([x+44,y+18,x+74,y+82],fill=(214,236,224,255)); D.rectangle([x+79,y+18,x+109,y+82],fill=(214,236,224,255))
D.ellipse([x+76,y+22,x+90,y+36],fill=(24,140,84,255)); D.line([(x+80,y+38),(x+70,y+58),(x+82,y+66),(x+76,y+82)],fill=(24,140,84,255),width=7,joint='curve'); D.line([(x+70,y+58),(x+56,y+70)],fill=(24,140,84,255),width=7); D.line([(x+78,y+44),(x+92,y+52)],fill=(24,140,84,255),width=6)
D.text((x+22,y+92),'かけこみ乗車は危険',font=JP(12,700),fill=(30,90,60,255)); put('door',x,y,150,120)
D.rounded_rectangle([x+160,y,x+235,y+75],5,fill=(238,242,242,255)); D.rectangle([x+172,y+12,x+222,y+44],fill=(120,150,165,255)); put('note',x+160,y,75,75)
x=1100; D.polygon([(x+70,y+6),(x+136,y+122),(x+4,y+122)],fill=(250,205,20,255),outline=(20,20,20,255)); D.polygon([(x+76,y+34),(x+52,y+78),(x+68,y+78),(x+58,y+112),(x+92,y+66),(x+74,y+66)],fill=(20,20,20,255)); put('volt',x,y,140,130)
for i,(n,s) in enumerate([('l1','主制御装置'),('l2','主変換装置 SC104'),('l3','補助電源装置 SC107'),('l4','電動空気圧縮機'),('l5','蓄電池'),('l6','ブレーキ制御装置'),('l7','断流器'),('l8','元空気溜'),('l9','接地スイッチ'),('l10','高圧注意')]):
    txt(n,s,10+(i%4)*430,1080+(i//4)*70,JP(38,600),(225,225,220,255))
for n,x,fl in(('seatp',10,0),('floorp',420,1)):
    y=1400; f=JP(84,800); D.text((x+10,y),'優先席',font=f,fill=(255,238,238,255)); f=EN(30,700)
    if fl: D.rectangle([x,y,x+300,y+166],fill=(0,0,0,0)); f2=JP(74,800); [(D.rounded_rectangle([x+3+k*97,y+8,x+93+k*97,y+98],12,outline=(250,240,225,255),width=5),D.text((x+11+k*97,y-6),ch,font=f2,fill=(250,240,225,255))) for k,ch in enumerate('優先席')]; f=EN(30,700); D.text((x+62,y+122),'Priority Seat',font=f,fill=(255,238,238,255))
    put(n,x,y,300,166 if fl else 118)
x,y=820,1400; D.rounded_rectangle([x,y,x+150,y+150],10,fill=(30,104,205,255)); D.ellipse([x+36,y+20,x+62,y+46],fill='white'); D.line([(x+50,y+50),(x+58,y+92),(x+30,y+126)],fill='white',width=11); D.line([(x+56,y+66),(x+94,y+80)],fill='white',width=9); D.arc([x+80,y+62,x+130,y+112],0,180,fill='white',width=12); D.ellipse([x+84,y+112,x+100,y+128],fill='white'); D.ellipse([x+112,y+112,x+128,y+128],fill='white'); put('pram',x,y,150,150)
for n,x,t in(('dt80',1000,'DT80台車'),('tr264',1240,'TR264台車')):
    y=1400; D.text((x+8,y),t,font=JP(40,700),fill=(60,50,50,255)); D.line([(x+8,y+66),(x+190,y+66)],fill=(110,90,90,255),width=4); D.line([(x+8,y+88),(x+190,y+88)],fill=(110,90,90,255),width=4); D.text((x+24,y+92),'総合車両製作所',font=JP(20,600),fill=(80,60,60,255)); put(n,x,y,210,124)
x,y=1480,1400; D.rectangle([x,y,x+90,y+110],fill=(245,205,40,255)); [D.rectangle([x+10,y+34+i*12,x+(78 if i<5 else 50),y+38+i*12],fill=(60,50,20,255)) for i in range(6)]; D.rectangle([x+10,y+8,x+80,y+26],fill=(200,40,30,255)); put('ylab',x,y,90,110)
x=1590; D.rectangle([x,y,x+170,y+50],fill=(232,232,228,255)); D.text((x+10,y+4),'SIV',font=EN(36,700),fill=(40,40,40,255)); put('siv',x,y,170,50); y=1470; D.rectangle([x,y,x+230,y+50],fill=(232,232,228,255)); D.text((x+8,y+4),'補助空気溜 他',font=JP(28,600),fill=(40,40,40,255)); put('wlab',x,y,230,50)
x,y=1480,1530; c=(250,246,236,255); D.ellipse([x+70,y+4,x+98,y+32],fill=c); D.line([(x+84,y+36),(x+90,y+96),(x+130,y+98),(x+152,y+146),(x+172,y+138)],fill=c,width=15,joint='curve'); D.line([(x+88,y+66),(x+126,y+66)],fill=c,width=11); D.arc([x+24,y+62,x+126,y+164],20,262,fill=c,width=11); put('fwheel',x,y,190,170)
x=1690; D.ellipse([x+30,y+2,x+60,y+32],fill=c); D.polygon([(x+24,y+38),(x+62,y+38),(x+66,y+92),(x+30,y+92)],fill=c); D.line([(x+40,y+90),(x+22,y+160)],fill=c,width=15); D.line([(x+54,y+90),(x+70,y+160)],fill=c,width=15); D.line([(x+60,y+52),(x+108,y+74)],fill=c,width=10); D.pieslice([x+84,y+50,x+168,y+130],0,180,fill=c); D.ellipse([x+96,y+134,x+116,y+154],fill=c); D.ellipse([x+138,y+134,x+158,y+154],fill=c); put('fpram',x,y,180,170)
x,y=1230,1560; D.rectangle([x,y,x+120,y+100],fill=(214,40,34,255)); D.text((x+14,y-2),'SOS',font=EN(44,700),fill='white'); D.ellipse([x+42,y+50,x+78,y+86],outline=(255,255,255,255),width=8); put('sos',x,y,120,100)
x,y=1000,1560; D.rectangle([x,y,x+200,y+120],fill=(20,96,60,255)); D.text((x+22,y+2),'優先席',font=JP(50,800),fill=(255,240,60,255)); D.text((x+30,y+72),'Priority Seat',font=EN(24,700),fill=(255,255,255,255)); put('priw',x,y,200,120)
# door-top thin caution, inspection stencil
D.text((14,1298),'東',font=JP(70,700),fill=ink); D.text((92,1326),'トウ',font=JP(34,600),fill=ink); put('tou',10,1304,160,80)
for n,t,x in(('cap','160',200),('capL','142',400)): D.text((x+4,1318),'定員',font=JP(34,700),fill=ink); D.text((x+92,1314),t,font=EN(42,500),fill=ink); put(n,x,1316,176,48)
D.rectangle([603,1307,663,1367],outline=ink,width=5); D.text((616,1300),'C',font=EN(54,500),fill=ink); put('cmk',600,1304,67,67)
D.ellipse([703,1307,763,1367],outline=ink,width=4); D.text((720,1304),'2',font=EN(48,500),fill=ink); put('2mk',700,1304,67,67)
A.save(T+'decals.png'); import json; json.dump(atlas,open(T+'decals.json','w'))

# ---------- 6. interior ----------
# moquette: bright green backs with soft tonal squares, grey cushions
N=512; X,Y=np.meshgrid(np.arange(N)/N,np.arange(N)/N)
cell=rng.random((16,16)); v=cell[(Y*16).astype(int)%16,(X*16).astype(int)%16]; e=checker(X,Y,np.full(X.shape,.42),1/16.,.004)
p=(np.array([.36,.66,.10])+(np.array([.56,.84,.22])-np.array([.36,.66,.10]))*(v*.55+e*.45)[...,None])*(1+.05*rng.normal(size=(N,N,1))); save(p,'seat.jpg',88)
p=(np.array([.42,.44,.47])*(1+.05*(cell.T[(Y*16).astype(int)%16,(X*16).astype(int)%16]-.5))[...,None])*(1+.05*rng.normal(size=(N,N,1))); save(p,'seatg.jpg',86)
X,Y=np.meshgrid((np.arange(1152)+.5)/1152*1.44-.72,(np.arange(160)+.5)/160*.2); C3=.0125; cv=np.clip((.125-np.abs((np.floor(X/C3)+.5)*C3))/.10,0,1); m=checker(X,Y,cv,C3,.0009)[...,None]
save(np.array([.985,.78,.12])*m+np.array([.905,.90,.89])*(1-m),'doorin.png')
# floor, u: 1.2 m along the car, v: across y -1.38..1.38; halftone brightens towards the centre line
W,H=512,1178; X,Y=np.meshgrid((np.arange(W)+.5)/W*1.2,(np.arange(H)+.5)/H*2.76-1.38); C2=.025
cv=np.clip(.62*(1-np.abs((np.floor(Y/C2)+.5)*C2)/.36),0,1); m=checker(X,Y,cv,C2,.0015)[...,None]
f=np.where(np.abs(Y)[...,None]>.80,.255,.33)*np.array([.97,.99,1.03]); f=f*(1-m)+np.array([.53,.54,.555])*m; f=f*(1+.03*rng.normal(size=(H,W,1))); save(f,'floor.png')
# hanging posters
P=Image.new('RGB',(1024,512)); d=ImageDraw.Draw(P)
for i,(c0,c1,t,u) in enumerate([((245,248,250),(214,232,240),'毎日を、ひとまわり。',(30,90,120)),((255,236,190),(255,196,120),'冬の東京めぐり',(150,50,20)),((226,244,214),(150,205,110),'緑の電車で行こう',(20,70,20)),((240,226,244),(196,170,220),'新しい街の歩き方',(80,40,110))]):
    x,y=(i%2)*512,(i//2)*256; P.paste(grad(512,256,c0,c1),(x,y)); d.ellipse([x+330,y+40,x+490,y+200],fill=tuple(int(v*.88) for v in c1)); d.text((x+26,y+62),t,font=JP(42,800),fill=u); d.text((x+28,y+150),'SAMPLE AD',font=EN(24,700),fill=u); d.rectangle([x,y+218,x+511,y+255],fill=u)
save(P,'poster.jpg',86)
# LCD atlas 1536x512 : 3 x 512x288 + door LCD
S=Image.new('RGB',(1536,576)); d=ImageDraw.Draw(S)
d.rectangle([0,0,511,287],fill=(246,248,252)); d.rectangle([0,0,511,72],fill=(44,54,58)); d.rectangle([118,0,138,72],fill=(128,204,50))
d.text((8,14),'渋谷・新宿',font=JP(21,700),fill='white'); d.text((72,44),'方面',font=JP(14,500),fill='white'); d.text((148,-1),'ただいま',font=JP(15,500),fill='white')
d.rounded_rectangle([148,22,190,68],6,fill='white',outline=(128,204,50),width=4); d.text((156,24),'JY',font=EN(15,700),fill=(30,30,30)); d.text((156,42),'24',font=EN(20,700),fill=(30,30,30)); d.text((214,4),'大　崎',font=JP(52,700),fill='white'); d.text((420,2),'15:13',font=EN(17,400),fill='white'); d.text((484,2),'1',font=EN(17,400),fill='white'); d.text((478,22),'号車',font=JP(11,500),fill='white')
d.rounded_rectangle([14,140,498,206],33,outline=(128,204,50),width=17)
UP=['Shin-Okubo','Takadanobaba','Mejiro','Ikebukuro','Otsuka','Sugamo','Komagome','Tabata','Nishi-Nippori','Nippori','Uguisudani','Ueno','Okachimachi','Akihabara','Kanda']; DN=['Shinjuku','Yoyogi','Harajuku','Shibuya','Ebisu','Meguro','Gotanda','Osaki','Shinagawa','Takanawa GW','Tamachi','Hamamatsucho','Shimbashi','Yurakucho','Tokyo']
for row,L_ in((0,UP),(1,DN)):
    for i,nm in enumerate(L_):
        x=50+i*29.5; y=148 if row==0 else 198; hot=nm=='Osaki'
        if hot: d.rectangle([x-11,y-9,x+11,y+9],fill=(205,30,70))
        d.ellipse([x-4,y-4,x+4,y+4],fill='white'); t=Image.new('L',(120,18),0); ImageDraw.Draw(t).text((2,1),nm,font=EN(13,700 if nm in('Shinjuku','Shibuya','Ikebukuro','Ueno','Tokyo','Shinagawa') else 400),fill=255); t=t.crop(t.getbbox()); q=t.rotate(52,expand=True)
        S.paste((20,24,28),(int(x-6),int(y-10-q.height)) if row==0 else (int(x+5-q.width),int(y+11)),q)
d.text((8,272),'Transfer and waiting times are not included. Times may differ by train.',font=EN(10,400),fill=(60,60,60))
g=grad(512,288,(20,90,170),(120,210,240),True); S.paste(g,(512,0)); d.text((540,60),'東京の景色を、',font=JP(44,800),fill='white'); d.text((540,124),'まるごと一周。',font=JP(44,800),fill='white'); d.text((544,220),'SAMPLE AD',font=EN(24,700),fill=(230,245,255))
g=grad(512,288,(250,170,60),(240,80,90)); S.paste(g,(1024,0)); d.ellipse([1290,30,1500,240],fill=(255,225,150)); d.text((1050,70),'あったかい、',font=JP(40,800),fill='white'); d.text((1050,130),'冬のコーヒー',font=JP(40,800),fill='white'); d.text((1052,230),'SAMPLE AD',font=EN(22,700),fill='white')
# cab monitors
d.rectangle([0,288,511,575],fill=(6,10,16)); d.arc([40,316,280,556],140,400,fill=(230,235,240),width=8)
for i in range(13):
    import math; a=math.radians(140+i*260/12); d.line([(160+96*math.cos(a),436+96*math.sin(a)),(160+112*math.cos(a),436+112*math.sin(a))],fill='white',width=4)
d.line([(160,436),(92,396)],fill=(255,80,40),width=7); d.text((128,480),'0',font=EN(48,700),fill='white')
for i in range(6): d.rectangle([320,320+i*36,320+[150,120,90,140,60,110][i],344+i*36],fill=[(60,200,90),(60,200,90),(240,190,40),(60,150,230),(60,200,90),(240,190,40)][i])
d.rectangle([512,288,1023,575],fill=(12,28,60))
for i in range(11): d.rectangle([536+i*43,360,572+i*43,392],outline=(120,220,255),width=3); d.text((544+i*43,364),str(i+1),font=EN(18,700),fill='white')
for i in range(5): d.rectangle([536,420+i*28,1000,440+i*28],fill=(24,52,100)); 
d.text((540,302),'INTEROS',font=EN(32,700),fill=(255,220,90))
d.rectangle([1024,288,1535,575],fill=(238,242,246)); d.text((1050,310),'山手線 運行情報',font=JP(36,700),fill=(30,60,40)); d.rectangle([1050,376,1510,384],fill=(128,194,65)); d.text((1050,404),'平常運転',font=JP(60,800),fill=(40,130,40)); d.text((1052,500),'Service: normal',font=EN(32,400),fill=(60,60,60))
save(S,'lcd.png')

# ---------- 7. ground ----------
N=1024; n=np.zeros((N,N))
for o in(4,16,64,200): 
    q=np.fft.ifft2(np.fft.fft2(rng.normal(size=(N,N)))*np.exp(-.5*(np.hypot(fx,fy)/o)**2)).real; n+=q/q.std()/(1+o**.35)
n/=n.std(); c=.36+.05*n; save(np.stack([c*1.03,c*1.0,c*.94],-1),'ground.jpg',88)
print('ok',{f:os.path.getsize(T+f)//1024 for f in sorted(os.listdir(T))})
