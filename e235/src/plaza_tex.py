"""Signs and surfaces of the square and the two entrances of Shimbashi station -> web/route/plz.png (cut-out signs), plz_brick.jpg.
Everything is drawn here; the poster is invented."""
import os,json,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FD=R+'/fonts/'
def J(s,w=700):
    f=ImageFont.truetype(FD+'NotoSansJP.ttf',int(s))
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
N=1024; Q=2; im=Image.new('RGBA',(N*Q,N*Q),(46,122,92,0)); d=ImageDraw.Draw(im); at={}
def reg(k,x,y,w,h,bg=None):
    at[k]=[(x+.5)/N,1-(y+h-.5)/N,(w-1)/N,(h-1)/N,w/h]
    if bg: d.rectangle([x*Q,y*Q,(x+w)*Q-1,(y+h)*Q-1],fill=bg+(255,))
def tx(cx,cy,s,t,c,w=700,an='mm',fit=None):
    f=J(s*Q,w); L=d.textlength(t,font=f)
    if fit and L>fit*Q: f=J(s*Q*fit*Q/L,w)
    d.text((cx*Q,cy*Q),t,font=f,fill=c+(255,),anchor=an)
def jr(x,y,k,c):
    c=c+(255,); l=lambda P,w:d.line([(a*Q,b*Q) for a,b in P],fill=c,width=int(w*Q),joint='curve')
    l([(x+15*k,y),(x+15*k,y+17*k)]+[(x+8*k+7*k*math.cos(t),y+17*k+11*k*math.sin(t)) for t in np.linspace(0,math.pi,14)],5*k)
    l([(x+13*k,y+2.4*k),(x+32*k,y+2.4*k)]+[(x+32*k+6*k*math.cos(t),y+8.4*k+6*k*math.sin(t)) for t in np.linspace(-math.pi/2,math.pi/2,12)]+[(x+21*k,y+14.4*k)],5*k); l([(x+27*k,y+14*k),(x+39*k,y+29*k)],5.2*k)
GR=(46,122,92); WH=(248,248,246); BK=(38,38,40)
# cut-out letters on the brick tower
reg('hira',0,0,512,200); [tx(70+i*124,82,112,c,GR,900) for i,c in enumerate('しんばし')]; tx(256,170,40,'SHIMBASHI  STATION',GR,800,fit=490)
reg('kan',512,0,512,200); [tx(512+96+i*160,82,132,c,GR,800) for i,c in enumerate('新橋駅')]; tx(768,170,40,'SHIMBASHI  STATION',GR,800,fit=490)
# white plates of the Ginza side
for i,c in enumerate('J新橋駅'):
    reg('pl%d'%i,i*132,204,128,150,WH)
    if i: tx(i*132+64,278,104,c,BK,700)
    else: jr(24,226,2.1,(30,128,72)); tx(64,322,20,'新橋駅',BK,700)
def board(k,x,y,t,e):
    reg(k,x,y,440,60,(24,108,62)); jr(x+16,y+14,1.05,WH); tx(x+76,y+23,30,'新橋駅',WH,700,'lm'); tx(x+77,y+47,13,'Shimbashi Station',WH,600,'lm'); tx(x+240,y+23,30,t,WH,700,'lm'); tx(x+241,y+47,13,e,WH,600,'lm')
board('b_shio',536,204,'汐留口','Shiodome Exit'); board('b_gin',536,268,'銀座口','Ginza Exit')
reg('plate',536,332,150,40,(24,24,26)); d.rectangle([539*Q,335*Q,683*Q,369*Q],outline=(206,170,84,255),width=2*Q); tx(611,352,27,'C11 292',(214,180,96),800)
reg('sl',692,332,284,56,(60,42,34)); tx(834,352,26,'新橋駅前  SL広場',(240,236,226),700); tx(834,376,12,'Shimbashi Station Square',(220,214,200),600)
# invented poster on the tower
reg('ad',0,360,520,300,(244,190,40)); P=lambda a:[(x*Q,y*Q) for x,y in a]; rg=np.random.default_rng(5)
for i in range(8): x=24+i*60; h=30+int(rg.integers(6,62)); d.rectangle([x*Q,(640-h)*Q,(x+50)*Q,660*Q],fill=(206,140,24,255)); [d.rectangle([(x+7+a*14)*Q,(648-h+b*16)*Q,(x+14+a*14)*Q,(656-h+b*16)*Q],fill=(255,226,120,255)) for a in range(3) for b in range(int(h//16))]
for i in range(5): x=300+i*46; d.line(P([(x,360),(x,386+i%2*10)]),fill=(70,40,20,255),width=2*Q); d.ellipse([(x-15)*Q,(386+i%2*10)*Q,(x+15)*Q,(424+i%2*10)*Q],fill=(206,52,36,255)); d.rectangle([(x-8)*Q,(383+i%2*10)*Q,(x+8)*Q,(388+i%2*10)*Q],fill=(50,30,20,255))
tx(24,424,50,'新橋の夜は、',(70,34,14),800,'lm'); tx(24,486,50,'これから。',(70,34,14),800,'lm'); tx(24,530,18,'今日もおつかれさまです',(110,60,20),600,'lm')
# rubble wall of the bed and flowers above it (both repeat along the wall)
reg('rub',0,672,1024,120,(98,96,92)); rg=np.random.default_rng(9); px=np.asarray(im).copy()
pts=[]; 
for r in range(4):
    n=15; [pts.append(((i+.5+rg.uniform(-.28,.28)+(r%2)*.5)*N/n,672+15+r*30+rg.uniform(-6,6))) for i in range(n)]
pts=np.array(pts); yy,xx=np.mgrid[0:120*Q,0:N*Q]; X=xx/Q; Y=yy/Q+672; b1=np.full(X.shape,1e9); b2=b1.copy(); idx=np.zeros(X.shape,int)
for i,(a,b) in enumerate(pts):
    dx=np.abs(X-a); dx=np.minimum(dx,N-dx); e=np.hypot(dx*.62,Y-b); m=e<b1; b2=np.where(m,b1,np.minimum(b2,e)); idx=np.where(m,i,idx); b1=np.where(m,e,b1)
g=np.clip((b2-b1)/5,0,1)**.6; base=rg.uniform(.72,1.12,len(pts))[idx]; tone=np.array([[176,166,150],[158,152,146],[190,176,156],[146,140,132]])[rg.integers(0,4,len(pts))[idx]]; nz=np.asarray(Image.fromarray((rg.random((60,512))*255).astype('uint8')).resize((N*Q,120*Q),3))/255.; c=tone*(base*(.42+.58*g)*(.86+.28*nz))[...,None]; px[672*Q:792*Q,:, :3]=np.clip(c,0,255); im=Image.fromarray(px); d=ImageDraw.Draw(im)
reg('flo',0,800,1024,72); FC=[(206,60,120),(238,232,240),(236,190,40),(150,70,170),(220,90,60),(240,170,200)]
for i in range(1500):
    x,y=rg.uniform(0,N),rg.uniform(822,868); h=rg.uniform(4,12); d.line(P([(x,y+4),(x+rg.uniform(-3,3),y-h)]),fill=tuple(int(v) for v in(50+rg.uniform(0,40),96+rg.uniform(0,50),40))+(255,),width=3)
d.rectangle([0,846*Q,N*Q,872*Q],fill=(62,96,42,255))
for i in range(1300): x,y=rg.uniform(0,N),rg.uniform(812,866); r=rg.uniform(2.2,4.4); c=FC[int((x//34+rg.integers(0,2))%6)]; d.ellipse([(x-r)*Q,(y-r)*Q,(x+r)*Q,(y+r)*Q],fill=tuple(int(v*rg.uniform(.8,1)) for v in c)+(255,)); d.ellipse([(x-.8)*Q,(y-.8)*Q,(x+.8)*Q,(y+.8)*Q],fill=(240,210,90,255))
# horizontal louvre strip (one blade pair high) and a dark shop interior behind the columns
reg('info',536,396,130,170,(28,42,92)); tx(601,418,20,'ご案内',WH,700); d.rectangle([546*Q,434*Q,656*Q,540*Q],fill=(232,232,222,255)); [d.line(P([(546+rg.uniform(0,110),434+rg.uniform(0,106)),(546+rg.uniform(0,110),434+rg.uniform(0,106))]),fill=(170,190,150,255),width=5) for _ in range(9)]; d.rectangle([546*Q,482*Q,656*Q,490*Q],fill=(120,120,124,255)); d.ellipse([596*Q,496*Q,606*Q,506*Q],fill=(210,40,36,255)); tx(601,553,13,'現在地 You are here',WH,600)
im=im.resize((N,N),Image.LANCZOS); a=np.asarray(im).copy(); m=a[...,3]<8; a[m,:3]=(46,122,92); a[800:872][a[800:872,:,3]<8]=(70,104,46,0); Image.fromarray(a).save(R+'/web/route/plz.png',optimize=True)
# brick skin: 2.4 m square, 16 courses, tiles of 227 x 60 mm laid in stretcher bond
W=1024; n=10; K=32; h=W/K; col=np.zeros((W,W,3)); yy,xx=np.mgrid[0:W,0:W]; r=(yy//h).astype(int); u=(xx/W*n+(r%2)*.5)%n; i=u.astype(int); fx=(u-i)*W/n; fy=yy%h; rg=np.random.default_rng(4); t=rg.random((K,n)); s=rg.random((K,n)); B=np.array([158,98,76.]); A=np.array([132,78,62.]); C=np.array([180,122,96.]); v=t[r,i][...,None]; col=np.where(v<.5,A+(B-A)*v*2,B+(C-B)*(v*2-1)); nz=rg.normal(0,1,(W,W)); nz=np.asarray(Image.fromarray(((nz*20+128).clip(0,255)).astype('uint8')).filter(ImageFilter.GaussianBlur(1.4)),float)-128; col+=nz[...,None]*1.6; j=(fx<3.4)|(fy<3.4); col[j]=np.array([126,112,100.])+nz[j][:,None]; Image.fromarray(col.clip(0,255).astype('uint8')).save(R+'/web/route/plz_brick.jpg',quality=84)
json.dump(at,open(R+'/web/route/plz.json','w')); print(len(at),os.path.getsize(R+'/web/route/plz.png'),os.path.getsize(R+'/web/route/plz_brick.jpg'))
