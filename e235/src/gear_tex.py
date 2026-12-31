"""Surface sheet of the running gear: cast skin, paint, rubber, machined steel, the outer face of the wheel, plates and lettering.
writes tex/gear_col.jpg, tex/gear_nrm.jpg, tex/gear_atlas.json"""
import numpy as np, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/tex/'; W,H=2048,1024; rg=np.random.default_rng(5)
from texnoise import noise
col=np.ones((H,W,3))*.8; hgt=np.zeros((H,W)); at={}
# every tile shows W+m metres on 512 px; the content repeats after W so that small triangles can be shifted into it
def tile(name,x0,Wm,fn,m=.25):
    n=round(512/(1+m)); c,h=fn(n); rep=lambda a: np.concatenate([a,a[:512-n]],0); c=rep(c); h=rep(h); c=np.concatenate([c,c[:,:512-n]],1); h=np.concatenate([h,h[:,:512-n]],1)
    col[0:512,x0:x0+512]=c; hgt[0:512,x0:x0+512]=h; at[name]=[x0/W,0,512/W,.5,Wm*512/n,Wm]          # u0, v0 (from the top), du, dv, metres shown, metres of one period
def cast(n):
    a=noise(n,n,(30,30),4,1,.62); b=noise(n,n,(5,5),4,2); p=noise(n,n,(70,70),2,9); h=a*1.1+p*.5; c=.80+.13*(b-.5)+.12*(a-.5); pit=(p>.80)*.10; return np.repeat((c-pit)[...,None],3,2),h*2.2-pit*4
def paint(n):
    b=noise(n,n,(3,3),5,3); a=noise(n,n,(40,40),3,4); c=.82+.10*(b-.5)+.05*(a-.5); h=a*.35; im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); r=np.random.default_rng(4)
    for _ in range(26): x,y=r.integers(0,n,2); t=r.random()*6.28; l=r.integers(8,60); d.line([(x,y),(x+l*np.cos(t),y+l*np.sin(t))],fill=int(60+120*r.random()),width=1)
    s=np.asarray(im)/255.; c=c+s*.16
    for _ in range(40): x,y=r.integers(2,n-3,2); c[y:y+2,x:x+2]-=.22
    return np.repeat(c[...,None],3,2),h-s*1.2
def rub(n):                                              # bellows: cord lines every eighth of the tile across, moulding ribs every quarter
    y,x=np.mgrid[0:n,0:n]/n; a=noise(n,n,(24,24),3,6); l=np.exp(-((((x*6)%1)-.5)/.030)**2)+np.exp(-((((y*6)%1)-.5)/.040)**2); c=.78+.08*(a-.5)+l*.10; return np.repeat(c[...,None],3,2),a*.35+l*2.6
def mach(n):
    s=noise(n,n,(2,170),3,7); b=noise(n,n,(4,4),4,8); c=.80+.16*(s-.5)+.10*(b-.5); return np.repeat(c[...,None],3,2),s*.8
tile('cast',0,.40,cast); tile('paint',512,.60,paint); tile('rub',1024,.40,rub); tile('mach',1536,.40,mach)
F=lambda s,b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
JP=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/fonts/NotoSansJP.ttf'
def J(s,w=500):
    f=ImageFont.truetype(JP,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
# ---------- outer face of the wheel: u = angle, v = radius from the rim edge (.4235) to the hub (.0700) ----------
Y0,N=512,256; R0,R1=.4235,.070; v=np.arange(N)/N; r=R0+(R1-R0)*v; a1=noise(N,W,(10,60),4,11); a2=noise(N,W,(3,9),4,12); st=noise(N,W,(1,220),3,13); rad=noise(N,W,(60,1),3,14)
rim=(r>.3615)[:,None]; band=((r<=.3615)&(r>.318))[:,None]; k=np.ones((N,W,3))
grey=np.array([.66,.67,.70])*(1+.10*(a1-.5)[...,None]+.12*(a2-.5)[...,None]); brown=np.array([1.0,.78,.66])*(.80+.25*a2+.25*(st-.5))[...,None]; dark=np.array([.60,.52,.48])*(.80+.24*(a2-.5)+.22*(st-.5)+.10*(rad-.5))[...,None]
t=np.clip((r-.318)/.043,0,1)[:,None,None]; k=np.where(rim[...,None],grey,np.where(band[...,None],brown*(.42+.40*t),dark)); s=np.clip((r-.20)/.12,0,1)[:,None,None]*(1-rim[...,None]*1.); k=k*(1-.35*s)+brown*.75*.35*s
k*=(1-.35*np.exp(-((r-.3615)/.0022)**2)-.25*np.exp(-((r-.318)/.0025)**2)-.4*np.exp(-((r-.105)/.004)**2))[:,None,None]
k*=(1+.16*np.exp(-((r-.4205)/.003)**2))[:,None,None]; hh=a1*.5+st*.25
hh+=(-2.2*np.exp(-((r-.3615)/.002)**2)-1.2*np.exp(-((r-.318)/.003)**2))[:,None]
px=lambda ang,rr:((ang/6.28318*W)%W,(R0-rr)/(R0-R1)*N)
im=Image.new('L',(W,N),0); d=ImageDraw.Draw(im)
def stamp(txt,ang,rr,sz):                                # letters read from outside, feet towards the hub
    f=F(sz); x,y=px(ang,rr)
    for ch in txt: d.text((x,y),ch,font=f,fill=255,anchor='mm'); x+=sz*.95
stamp('14-10 5',.62,.392,13); stamp('E 2146',2.35,.392,13); stamp('0.86-A2',4.05,.392,13); stamp('H 07',5.35,.392,13)
m=np.asarray(im)/255.; k=k*(1-.62*m[...,None]); hh=hh-3*m
wm=np.zeros((N,W)); x,_=px(3.36,0); wm[int(.004/(R0-R1)*N):int(.064/(R0-R1)*N),int(x)-3:int(x)+4]=1; wm*=np.clip(.55+1.2*(a1-.3),0,1); k=k*(1-wm[...,None])+np.array([1.05,1.04,1.0])*wm[...,None]    # paint mark across the rim
for ang in (1.15,4.7): x,y=px(ang,.283); yy,xx=np.mgrid[0:N,0:W]; q=np.exp(-(((xx-x)/3.2)**2+((yy-y)/3.2)**2)); k*=(1-.5*q)[...,None]; hh-=2*q
col[Y0:Y0+N]=np.clip(k,0,1.2); hgt[Y0:Y0+N]=hh; at['wheel']=[0,Y0/H,1,N/H,R0,R1]
# ---------- plates and lettering ----------
sheet=Image.fromarray((np.clip(col,0,1)*255).astype('uint8')); d=ImageDraw.Draw(sheet); hm=Image.new('L',(W,H),0); hd=ImageDraw.Draw(hm); Y1=768
def region(n,x,y,w,h): at[n]=[x/W,y/H,w/W,h/H]
def plate(n,x,title,no,date):
    w,h=300,196; d.rectangle([x,Y1+4,x+w,Y1+4+h],fill=(214,204,200)); d.rectangle([x+4,Y1+8,x+w-4,Y1+h],outline=(96,90,88),width=2); d.text((x+w/2,Y1+40),title,font=J(46,600),fill=(28,26,26),anchor='mm')
    for i,(a,b) in enumerate((('製造番号',no),('製造年月',date))):
        y=Y1+84+i*34; d.text((x+34,y),a,font=J(21,500),fill=(40,36,36),anchor='lm'); d.rectangle([x+130,y-12,x+w-30,y+12],outline=(110,102,100),width=1); d.text((x+(130+w-30)/2,y),b,font=F(17,False),fill=(70,64,62),anchor='mm')
    d.text((x+w/2,Y1+168),'台 車 製 作 所',font=J(18,500),fill=(52,46,46),anchor='mm'); [d.ellipse([x+a-4,Y1+b-4,x+a+4,Y1+b+4],fill=(150,144,140),outline=(80,76,74)) for a in(13,w-13) for b in(17,h-9)]; region(n,x,Y1+4,w,h)
plate('pl_dt80',4,'DT80 台車','M 0671','2017. 9'); plate('pl_tr264',312,'TR264 台車','T 0418','2017. 9')
x=620; d.rectangle([x,Y1+4,x+150,Y1+92],fill=(206,204,198)); d.rectangle([x+3,Y1+7,x+147,Y1+89],outline=(90,90,88),width=2); [d.text((x+75,Y1+20+i*17),q,font=J(12,500),fill=(50,50,50),anchor='mm') for i,q in enumerate(('軸ばね 調整','A 12.0  B 11.5','C 12.0  D 11.5','検査  3 - 7'))]; region('pl_small',x,Y1+4,150,88)
def stencil(n,x,y,q,w,h,sz):
    d.rectangle([x,y,x+w,y+h],fill=(205,205,205)); d.text((x+w/2,y+h/2),q,font=F(sz),fill=(255,255,255),anchor='mm'); region(n,x,y,w,h)
# white stencil on dark paint: own ground colour, the vertex tint stays white
def dark(n,x,y,q,w,h,sz,bg=(52,50,49)): d.rectangle([x,y,x+w,y+h],fill=bg); d.text((x+w/2,y+h/2),q,font=F(sz),fill=(226,222,214),anchor='mm'); region(n,x,y,w,h)
dark('st_a',790,Y1+4,'^29. 8.21',170,52,29); dark('st_b',790,Y1+62,'^29. 8.23',170,52,29); dark('st_c',790,Y1+120,'RC-1',170,52,30)
def emb(n,x,y,q,w,h,sz):                                 # raised letters on the casting
    c=col[20:20+h,20:20+w]; sheet.paste(Image.fromarray((np.clip(np.tile(col[8:8+h,8:8+480],(1,2,1))[:,:w],0,1)*255).astype('uint8')),(x,y)); d.text((x+w/2,y+h/2),q,font=F(sz),fill=(232,232,232),anchor='mm'); hd.text((x+w/2,y+h/2),q,font=F(sz),fill=255,anchor='mm'); region(n,x,y,w,h)
emb('em_1',980,Y1+4,'41N0505-1',380,62,44); emb('em_2',980,Y1+72,'41N0505-2',380,62,44); emb('em_air',980,Y1+140,'YAS-520  17.06',380,54,34)
x=1380; d.rectangle([x,Y1+4,x+96,Y1+68],fill=(238,238,234)); [d.line([(x+8,Y1+14+i*9),(x+88-(i%3)*16,Y1+14+i*9)],fill=(120,120,124),width=2) for i in range(6)]; region('label',x,Y1+4,96,64)
d.rectangle([x,Y1+76,x+96,Y1+140],fill=(178,110,72)); [d.line([(x+8,Y1+86+i*10),(x+88-(i%2)*22,Y1+86+i*10)],fill=(70,44,34),width=2) for i in range(5)]; region('tag',x,Y1+76,96,64)
x,y,w,h=1552,Y1+4,492,248; d.rectangle([x,y,x+w,y+h],fill=(9,9,9)); at['mesh']=[x/W,y/H,w/W,h/H,.25,.15]      # woven wire, 15 mm
for i in range(18):
    q=x+i*w*.015/.25; r=y+h-i*h*.015/.25
    if q<x+w: d.rectangle([q,y,min(q+5,x+w),y+h],fill=(150,150,147)); hd.rectangle([q,y,min(q+5,x+w),y+h],fill=150)
    if r>y: d.rectangle([x,max(r-3,y),x+w,r],fill=(166,166,163)); hd.rectangle([x,max(r-3,y),x+w,r],fill=190)
c=np.asarray(sheet).astype(float)/255; Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).save(D+'gear_col.jpg',quality=93)
hm=np.asarray(hm.filter(ImageFilter.GaussianBlur(1.1)))/255.; hgt=hgt+hm*5
gx=(np.roll(hgt,-1,1)-np.roll(hgt,1,1))*.5; gy=(np.roll(hgt,-1,0)-np.roll(hgt,1,0))*.5; n=np.dstack([-gx,gy,np.ones_like(gx)*1.25]); n/=np.linalg.norm(n,axis=2,keepdims=True); Image.fromarray(((n*.5+.5)*255).round().astype('uint8')).save(D+'gear_nrm.jpg',quality=92)
json.dump(at,open(D+'gear_atlas.json','w')); print({k:[round(q,4) for q in v] for k,v in at.items()}, os.path.getsize(D+'gear_col.jpg'),os.path.getsize(D+'gear_nrm.jpg'))
