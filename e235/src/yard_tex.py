"""Sheet for track and platforms: surfaces that repeat, and every sign, label and screen. All posters and products are invented.
writes tex/yard_col.jpg, tex/yard_nrm.jpg, tex/yard_atlas.json"""
import numpy as np, json, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from texnoise import noise
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/tex/'; W,H=2048,3072; rg=np.random.default_rng(5); at={}
col=np.ones((H,W,3))*.8; hgt=np.zeros((H,W))
def tile(name,x0,y0,Wm,fn,m=.25,S=512):
    n=round(S/(1+m)); c,h=fn(n); c=np.concatenate([c,c[:S-n]],0); h=np.concatenate([h,h[:S-n]],0); c=np.concatenate([c,c[:,:S-n]],1); h=np.concatenate([h,h[:,:S-n]],1)
    col[y0:y0+S,x0:x0+S]=c; hgt[y0:y0+S,x0:x0+S]=h; at[name]=[x0/W,y0/H,S/W,S/H,Wm*S/n,Wm]
g3=lambda c: np.repeat(c[...,None],3,2)
def cast(n):
    a=noise(n,n,(30,30),4,1,.62); b=noise(n,n,(5,5),4,2); p=noise(n,n,(70,70),2,9); pit=(p>.80)*.10; return g3(.80+.13*(b-.5)+.12*(a-.5)-pit),(a*1.1+p*.5)*2.2-pit*4
def paint(n):
    b=noise(n,n,(3,3),5,3); a=noise(n,n,(40,40),3,4); c=.86+.07*(b-.5)+.04*(a-.5); h=a*.28; im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); r=np.random.default_rng(4)
    for _ in range(12): x,y=r.integers(0,n,2); t=r.random()*6.28; l=r.integers(8,40); d.line([(x,y),(x+l*np.cos(t),y+l*np.sin(t))],fill=int(30+70*r.random()),width=1)
    return g3(c-np.asarray(im)/255.*.12),h
def conc(n):                                             # fair-faced concrete: blotches, air holes, faint streaks downwards
    b=noise(n,n,(2,3),5,31,.6); a=noise(n,n,(60,60),3,32,.7); s=noise(n,n,(1,40),3,33); c=.80+.22*(b-.5)+.10*(a-.5)+.06*(s-.5); h=a*1.6+b; r=np.random.default_rng(8); y,x=np.mgrid[0:n,0:n]
    for _ in range(90): cx,cy=r.integers(4,n-4,2); q=r.uniform(.8,2.6); k=np.exp(-((x-cx)**2+(y-cy)**2)/q**2); c-=.28*k; h-=3.2*k
    return np.stack([c*1.0,c*.985,c*.955],2),h
def mach(n):
    s=noise(n,n,(2,170),3,7); b=noise(n,n,(4,4),4,8); return g3(.80+.16*(s-.5)+.10*(b-.5)),s*.8
def hair(n):                                             # brushed stainless, lines run across
    s=noise(n,n,(200,3),3,17,.6); b=noise(n,n,(3,3),3,18); return g3(.82+.10*(s-.5)+.08*(b-.5)),s*.5
def corr(n):                                             # corrugated slate, five broad waves to a tile, mottled grey-brown with lichen
    y,x=np.mgrid[0:n,0:n]/n; w=.5+.5*np.sin(x*2*np.pi*5); b=noise(n,n,(4,3),5,41); a=noise(n,n,(60,60),3,44,.75); d=noise(n,n,(2,24),4,42); c=.60+.22*w+.26*(b-.5)+.42*(a-.5)+.08*(d-.5); r=np.clip((noise(n,n,(34,34),3,43)-.60)*5,0,1)*.40; k=np.stack([c,c*.95,c*.87],2); k=k*(1-r[...,None])+np.array([.74,.71,.66])*r[...,None]*(.75+.35*w[...,None]); return k,w*12+a*1.6
def floor_(n,k,base,seed,gr=.5,jw=1.1):                         # platform tiles, k by k, worn and spotted
    y,x=np.mgrid[0:n,0:n]/n*k; iy,ix=y.astype(int),x.astype(int); r=np.random.default_rng(seed); t=r.random((k,k)); fx,fy=np.minimum(x%1,1-x%1),np.minimum(y%1,1-y%1); e=np.minimum(fx,fy); j=1-np.clip((e*n/k-jw)/1.2,0,1); a=noise(n,n,(90,90),2,seed+1,.7); b=noise(n,n,(2,2),6,seed+2,.62); c=.80+.10*(t[iy,ix]-.5)+.13*(a-.5)+.26*(b-.5); sp=noise(n,n,(26,26),2,seed+3); c-=np.clip((sp-.74)*5,0,1)*.22; k3=np.array(base)[None,None]*c[...,None]*(1-gr*j[...,None]); return k3,a*.5-j*2.4
def tact(n):                                             # guiding block 300 mm: 5 x 5 cut domes
    y,x=np.mgrid[0:n,0:n]/n; u,v=(x*5)%1-.5,(y*5)%1-.5; r=np.hypot(u,v); h=np.clip((.24-r)/.09,0,1); e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y)); j=np.clip(1-e*n/2.2,0,1); b=noise(n,n,(3,3),6,51,.62); a=noise(n,n,(70,70),2,52); c=.86+.24*(b-.5)+.10*(a-.5)-.10*np.clip(1-abs(r-.25)/.05,0,1)+.07*h; k=np.stack([c,c*.72,c*.15],2)*(1-.55*j[...,None]); w=np.clip((h-.6)*2.5,0,1)*np.clip((noise(n,n,(8,8),4,53)-.42)*3,0,1)*.5; k=k*(1-w[...,None])+np.array([.72,.68,.58])*w[...,None]; return k,h*13-j*4+a*.5
def slit(n):                                             # non-slip strip along the edge: rows of short dark ribs, as in the photographs
    y,x=np.mgrid[0:n,0:n]/n; u,v=(x*6)%1-.5,(y*5)%1-.5; m=np.clip((.42-abs(v))*18,0,1)*np.clip((.20-abs(u))*18,0,1); b=noise(n,n,(3,3),6,61,.62); a=noise(n,n,(80,80),2,62); c=.76+.24*(b-.5)+.10*(a-.5); k=g3(c)*(1-m[...,None])+np.array([.17,.17,.17])*(c[...,None]+.2)*m[...,None]; return k,m*4+a*.6
def bars(n):                                             # guiding block 300 mm: four long raised bars
    y,x=np.mgrid[0:n,0:n]/n; v=(y*4)%1-.5; h=np.clip((.24-abs(v))/.08,0,1)*np.clip((.47-abs(x-.5))/.025,0,1); e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y)); j=np.clip(1-e*n/2.2,0,1); b=noise(n,n,(3,3),6,71,.62); a=noise(n,n,(70,70),2,72); c=.86+.24*(b-.5)+.10*(a-.5)+.07*h; k=np.stack([c,c*.72,c*.15],2)*(1-.55*j[...,None]); w=np.clip((h-.6)*2.5,0,1)*np.clip((noise(n,n,(8,8),4,73)-.42)*3,0,1)*.45; k=k*(1-w[...,None])+np.array([.72,.68,.58])*w[...,None]; return k,h*13-j*4+a*.5
def sheet_(n):                                           # painted steel sheet, eight ribs to a tile, a little dust in the troughs
    y,x=np.mgrid[0:n,0:n]/n; t=(x*8)%1; w=np.clip((.30-abs(t-.5))/.13,0,1); b=noise(n,n,(3,2),5,141); a=noise(n,n,(2,30),3,142); c=.90+.05*(b-.5)+.06*(a-.5)-.10*(1-w); return np.stack([c,c*.985,c*.955],2),w*7
for i,(q,w,f) in enumerate([('cast',.40,cast),('paint',.60,paint),('conc',1.2,conc),('mach',.40,mach)]): tile(q,i*512,0,w,f)
for i,(q,w,f,m) in enumerate([('floorT',1.2,lambda n:floor_(n,3,(.97,.91,.83),81),.25),('floorY',1.2,lambda n:floor_(n,4,(.955,.925,.875),91,.62,.35),.25),('tact',.30,tact,.25),('slit',.30,slit,.25),('corr',.65,corr,.25),('hair',.50,hair,.25),('bars',.30,bars,.25),('sheet',.608,sheet_,.25)]): tile(q,(i%8)*256,512,w,f,m,256)
col[512:768,2016:]=1; hgt[512:768,2016:]=0; tile('glow',2018,514,1.,lambda n:(np.ones((n,n,3)),np.zeros((n,n))),.25,28)
FD=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/fonts/'; WQ='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def J(s,w=600):
    f=ImageFont.truetype(FD+'NotoSansJP.ttf',s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
sheet=Image.fromarray((np.clip(col,0,1)*255).astype('uint8'))
GR,SK,DK,WH,YE,RD=(122,192,62),(0,172,222),(22,25,27),(247,247,244),(246,200,28),(214,38,34); GN=(18,128,72); HG=(66,70,73); PICS=[]
class Pic:
    """one sign with its own canvas, drawn at double size; pack() finds it a place on the sheet"""
    def __init__(s,name,w,h,bg=WH): s.n,s.w,s.h=name,w,h; s.im=Image.new('RGB',(2*w,2*h),bg); s.d=ImageDraw.Draw(s.im); PICS.append(s)
    def t(s,x,y,tx,sz,c=DK,w=600,a='mm',f=None):
        fo=f(round(2*sz)) if f else J(round(2*sz),w); s.d.text((2*x,2*y),tx,font=fo,fill=c,anchor=a); b=s.d.textbbox((2*x,2*y),tx,font=fo,anchor=a)
        if b[0]<2 or b[1]<0 or b[2]>2*s.w-2 or b[3]>2*s.h: print('!! runs over the edge:',s.n,tx,[round(v/2,1) for v in b],(s.w,s.h))
    def r(s,x0,y0,x1,y1,c,rad=0,ol=None,wd=1): s.d.rounded_rectangle([2*x0,2*y0,2*x1,2*y1],2*rad,fill=c,outline=ol,width=round(2*wd))
    def e(s,x,y,r,c=None,ol=None,wd=1): s.d.ellipse([2*(x-r),2*(y-r),2*(x+r),2*(y+r)],fill=c,outline=ol,width=round(2*wd))
    def p(s,q,c): s.d.polygon([(2*a,2*b) for a,b in q],fill=c)
    def l(s,q,c,w=1): s.d.line([(2*a,2*b) for a,b in q],fill=c,width=round(2*w),joint='curve')
wq=lambda s: ImageFont.truetype(WQ,s)
def person(q,x,y,s,c=(255,255,255)):                      # sign figure of height s, feet at y
    q.e(x,y-s*.88,s*.11,c); q.r(x-s*.15,y-s*.74,x+s*.15,y-s*.36,c,s*.06); q.r(x-s*.13,y-s*.40,x-s*.02,y,c,s*.04); q.r(x+s*.02,y-s*.40,x+s*.13,y,c,s*.04)
def code(q,x,y,s,a,b,c):                                  # station number: white square in the colour of the line
    q.r(x-s/2,y-s/2,x+s/2,y+s/2,c,s*.12); q.r(x-s*.40,y-s*.40,x+s*.40,y+s*.40,WH,s*.05); q.t(x,y-s*.20,a,s*.34,DK,700); q.t(x,y+s*.17,b,s*.42,DK,700)
# ---- station name boards, laid out as the one photographed on platform 4 in May 2023
ST={'T':('東京','とうきょう','Tōkyō','东京','도쿄'),'Y':('有楽町','ゆうらくちょう','Yūrakuchō','有乐町','유라쿠초'),'S':('新橋','しんばし','Shimbashi','新桥','신바시')}
def nameb(n,st,lc,L,no,left,right,to):
    W_,H_=440,122; q=Pic(n,W_,H_,(250,251,252)); X=lambda f:f*W_; Yy=lambda f:f*H_; k,h,e,z,o=ST[st]; y0,y1=Yy(.554),Yy(.775)
    q.r(0 if to>0 else X(.095),y0,X(.905) if to>0 else W_,y1,GN); q.p([(X(.904),y0),(X(.958),(y0+y1)/2),(X(.904),y1)] if to>0 else [(X(.096),y0),(X(.042),(y0+y1)/2),(X(.096),y1)],GN); q.r(X(.472),y0,X(.528),y1,lc)
    if st=='T': q.r(X(.262),Yy(.07),X(.362),Yy(.49),DK,6); q.t(X(.312),Yy(.128),'TYO',10,WH,700); code(q,X(.312),Yy(.322),Yy(.31),L,no,lc)
    else: code(q,X(.300),Yy(.28),Yy(.38),L,no,lc)
    if len(k)==2: q.t(X(.425),Yy(.225),k[0],35,DK,800); q.t(X(.572),Yy(.225),k[1],35,DK,800)
    else: [q.t(X(.412+.088*i),Yy(.225),c,35,DK,800) for i,c in enumerate(k)]
    q.t(X(.500),Yy(.462),h,12.5,DK,800); q.t(X(.665 if len(k)==2 else .688),Yy(.17),z,10,DK,f=wq); q.t(X(.665 if len(k)==2 else .688),Yy(.31),o,10,DK,f=wq); q.t(X(.500),Yy(.885),e,16,DK,800)
    q.r(X(.835),Yy(.135),X(.875),Yy(.280),WH,2,DK,1.4); q.t(X(.855),Yy(.205),'山',13,DK,700); q.r(X(.885),Yy(.135),X(.925),Yy(.280),DK,2); q.t(X(.905),Yy(.205),'区',13,WH,700)
    for (k2,e2,l2,n2),s in((left,-1),(right,1)):
        big=s==to; xt=X(.835) if s>0 else X(.165); xt=xt if big else (X(.905) if s>0 else X(.095)); f=20 if big else 17; j=k2 if len(k2)!=2 else k2[0]+' '+k2[1]; q.t(xt,(y0+y1)/2-.5,j,f,WH,700); x2=xt-(6 if big else 0); hw=q.d.textlength(e2,font=J(25,500))/4+4; x2=min(W_-hw,max(hw,x2)); q.t(x2,Yy(.885),e2,12.5,DK,500)
        if big: b=q.d.textlength(e2,font=J(25,500))/2; code(q,x2+b/2+13,Yy(.885),17,l2,n2,lc)
KD,YR,TK,SB=('神田','Kanda'),('有楽町','Yūrakuchō'),('東京','Tōkyō'),('新橋','Shimbashi')
nameb('nmT4','T',GR,'JY','01',(*YR,'JY','30'),(*KD,'JY','02'),1); nameb('nmT5','T',GR,'JY','01',(*KD,'JY','02'),(*YR,'JY','30'),1); nameb('nmT3','T',SK,'JK','26',(*KD,'JK','27'),(*YR,'JK','25'),-1); nameb('nmT6','T',SK,'JK','26',(*YR,'JK','25'),(*KD,'JK','27'),-1)
nameb('nmY2','Y',GR,'JY','30',(*SB,'JY','29'),(*TK,'JY','01'),1); nameb('nmY3','Y',GR,'JY','30',(*TK,'JY','01'),(*SB,'JY','29'),1); nameb('nmY1','Y',SK,'JK','25',(*TK,'JK','26'),(*SB,'JK','24'),-1); nameb('nmY4','Y',SK,'JK','25',(*SB,'JK','24'),(*TK,'JK','26'),-1)
HM,SGW,OJ=('浜松町','Hamamatsuchō'),('品川','Shinagawa'),(240,120,30)
nameb('nmS4','S',GR,'JY','29',(*YR,'JY','30'),(*HM,'JY','28'),1); nameb('nmS5','S',GR,'JY','29',(*HM,'JY','28'),(*YR,'JY','30'),1); nameb('nmS3','S',SK,'JK','24',(*HM,'JK','23'),(*YR,'JK','25'),-1); nameb('nmS6','S',SK,'JK','24',(*YR,'JK','25'),(*HM,'JK','23'),-1)
nameb('nmS1','S',OJ,'JT','02',(*SGW,'JT','03'),(*TK,'JT','01'),-1); nameb('nmS2','S',OJ,'JT','02',(*TK,'JT','01'),(*SGW,'JT','03'),-1)
# ---- line boards and departure boards
LN={'T3':('3','京浜東北線','Keihin-Tōhoku Line','JK',SK,'上野・大宮方面','for Ueno & Ōmiya','大宮'),'T4':('4','山手線','Yamanote Line','JY',GR,'上野・池袋方面','for Ueno & Ikebukuro','上野・池袋'),'T5':('5','山手線','Yamanote Line','JY',GR,'品川・渋谷方面','for Shinagawa & Shibuya','品川・渋谷'),'T6':('6','京浜東北線','Keihin-Tōhoku Line','JK',SK,'品川・横浜方面','for Shinagawa & Yokohama','大船'),
 'Y1':('1','京浜東北線','Keihin-Tōhoku Line','JK',SK,'上野・大宮方面','for Ueno & Ōmiya','大宮'),'Y2':('2','山手線','Yamanote Line','JY',GR,'東京・上野方面','for Tōkyō & Ueno','東京・上野'),'Y3':('3','山手線','Yamanote Line','JY',GR,'品川・渋谷方面','for Shinagawa & Shibuya','品川・渋谷'),'Y4':('4','京浜東北線','Keihin-Tōhoku Line','JK',SK,'品川・横浜方面','for Shinagawa & Yokohama','蒲田')}
def head(q,k,w,h,f=1.,mid=.535):
    no,l,e,cd,c,d,de,_=LN[k]; q.r(0,0,w,h,HG); q.t(h*.42*(.8+.2*f),h*.50,no,h*.72*(.75+.25*f),WH,600); m=w*mid; q.r(m-h*.07,h*.42,m+h*.07,h,c); q.r(m-h*.13,h*.10,m+h*.13,h*.36,WH,h*.03); q.t(m,h*.23,cd,h*.17,DK,800)
    q.t(m-h*.24,h*.36,l,(h*.38 if len(l)<4 else h*.32)*f,WH,600,'rm'); q.t(m-h*.24,h*.76,e,(h*.215 if len(l)<4 else h*.17)*f,WH,500,'rm'); q.t(m+h*.24,h*.36,d,h*.30*f,WH,600,'lm'); q.t(m+h*.24,h*.76,de,h*.17*f,WH,500,'lm')
OR,LG=(255,168,40),(120,235,80)
for k,v in LN.items():
    if k[0]=='Y': continue
    q=Pic('bd'+k,300,105,(7,8,9)); head(q,k,300,39); q.r(0,39,300,42,(34,37,39))
    for i,(m) in enumerate(('約1分後','約5分後')):
        Y=58+i*30; q.t(10,Y,v[1],18.5 if len(v[1])<4 else 15,OR,700,'lm'); x=72 if len(v[1])<4 else 92; q.t(x,Y,m,18.5 if len(v[1])<4 else 16,LG,700,'lm'); x+=q.d.textlength(m,font=J(37 if len(v[1])<4 else 32,700))/2+6; q.t(x,Y,v[7],18.5,OR,700,'lm'); x+=q.d.textlength(v[7],font=J(37,700))/2+5; q.t(x,Y-6,'方',9.5,OR,700,'lm'); q.t(x,Y+5,'面',9.5,OR,700,'lm')
    a=np.asarray(q.im).copy(); b=a[86:].astype(float); b[:,::3]*=.42; b[::3]*=.42; a[86:]=b.astype('uint8'); q.im=Image.fromarray(a); q.d=ImageDraw.Draw(q.im)
    q=Pic('hd'+k,304,56); head(q,k,304,56,.90,.505)
YD={'Y1':('1','京浜東北線','Keihin-Tōhoku Line','','JK',SK,'東京・上野・大宮方面','for Tōkyō, Ueno & Ōmiya',('東京・上野','大宮方面','for Tōkyō, Ueno','& Ōmiya'),('大　宮',''),('新橋','浜松町','田町')),
 'Y2':('2','山手線','Yamanote Line','(内回り)','JY',GR,'東京・上野・池袋方面','for Tōkyō, Ueno & Ikebukuro',('東京・上野','池袋方面','for Tōkyō, Ueno','& Ikebukuro'),('東京・上野','方面'),('新橋','浜松町','田町')),
 'Y3':('3','山手線','Yamanote Line','(外回り)','JY',GR,'浜松町・品川・渋谷方面','for Hamamatsuchō, Shinagawa & Shibuya',('品川・目黒','渋谷方面','for Shinagawa, Meguro','& Shibuya'),('品川・渋谷','方面'),('東京','神田','秋葉原')),
 'Y4':('4','京浜東北線','Keihin-Tōhoku Line','','JK',SK,'浜松町・品川・横浜・大船方面','for Hamamatsuchō, Shinagawa, Yokohama & Ōfuna',('品川・横浜','大船方面','for Shinagawa, Yokohama','& Ōfuna'),('大　船',''),('東京','神田','秋葉原'))}
YD.update({'S3':('3','京浜東北線','Keihin-Tōhoku Line','','JK',SK,'浜松町・品川・横浜・大船方面','for Hamamatsuchō, Shinagawa, Yokohama & Ōfuna',('品川・横浜','大船方面','for Shinagawa, Yokohama','& Ōfuna'),('大　船',''),('有楽町','東京','神田')),
 'S4':('4','山手線','Yamanote Line','(外回り)','JY',GR,'浜松町・品川・渋谷方面','for Hamamatsuchō, Shinagawa & Shibuya',('品川・目黒','渋谷方面','for Shinagawa, Meguro','& Shibuya'),('品川・渋谷','方面'),('有楽町','東京','神田')),
 'S5':('5','山手線','Yamanote Line','(内回り)','JY',GR,'東京・上野・池袋方面','for Tōkyō, Ueno & Ikebukuro',('東京・上野','池袋方面','for Tōkyō, Ueno','& Ikebukuro'),('東京・上野','方面'),('浜松町','田町','高輪GW')),
 'S6':('6','京浜東北線','Keihin-Tōhoku Line','','JK',SK,'東京・上野・大宮方面','for Tōkyō, Ueno & Ōmiya',('東京・上野','大宮方面','for Tōkyō, Ueno','& Ōmiya'),('大　宮',''),('浜松町','田町','高輪GW'))})
for k,(no,l,e,lp,cd,c,d,de,d2,led,pre) in YD.items():
    for sd in 'LR':
        L=sd=='L'; q=Pic('bd'+k+sd,312,112,(7,8,9)); X=lambda x:x if L else 312-x; an='lm' if L else 'rm'; q.r(0,0,312,46,(62,66,69)); q.t(X(17),23,no,31,WH,500); m=126 if len(l)<4 else 142; q.r(X(m)-6,2,X(m)+6,44,c); q.r(X(m)-7,3,X(m)+7,17,WH,2); q.t(X(m),10,cd,8.5,DK,800)
        if len(l)<4:
            a=X(34); tx=[(l,14.6),(lp,7.2)] if L else [(lp,7.2),(l,14.6)]; b=(m-12-34-sum(q.d.textlength(t,font=J(round(2*z),600))/2 for t,z in tx))/2; x=34+b if L else 312-m+10+b
            for t,z in tx: q.t(x,17,t,z,WH,600,'lm'); x+=q.d.textlength(t,font=J(round(2*z),600))/2
        else: q.t(X((m-12+34)/2),17,l,16,WH,600)
        q.t(X((m-12+34)/2),34,e,8.8,WH,500); w=312-m-14; f=12.5
        while q.d.textlength(d,font=J(round(2*f),600))/2>w-4: f-=.25
        g=7.4
        while q.d.textlength(de,font=J(round(2*g),500))/2>w-4: g-=.1
        q.t(X(m+12),17,d,f,WH,600,an); q.t(X(m+12),33,de,g,WH,500,an); q.r(0,46,312,48,(30,33,35))
        for i,mi in enumerate(('約1分後','約5分後')):
            Y=62+i*21; x=36
            if len(l)<4: q.t(x,Y,l,17.5,OR,700,'lm'); x+=58
            else: q.t(x,Y,'各停',17.5,OR,700,'lm'); x+=42
            q.t(x,Y,mi,17.5,LG,700,'lm'); x+=q.d.textlength(mi,font=J(35,700))/2+6; q.t(x,Y,led[0],17.5,OR,700,'lm'); x+=q.d.textlength(led[0],font=J(35,700))/2+3
            if led[1]: q.t(x,Y-5,'方',8.5,OR,700,'lm'); q.t(x,Y+5,'面',8.5,OR,700,'lm')
        a=np.asarray(q.im).copy(); b=a[100:188].astype(float); b[:,::3]*=.42; b[::3]*=.42; a[100:188]=b.astype('uint8'); q.im=Image.fromarray(a); q.d=ImageDraw.Draw(q.im)
        for i,t in enumerate(pre): x=50+i*58; q.p([(x,98),(x+26,98),(x+30,103),(x+26,108),(x,108)],tuple(int(v*.55) for v in c)); q.t(x+13,103,t,6.6,WH,700)
        q.r(236,98,268,108,(222,200,40)); q.t(252,103,ST[k[0]][0]+'駅',6.8,DK,800)
        q=Pic('lb'+k+sd,170,100,(33,36,39)); X=lambda x:x if L else 170-x; q.r(4,3,166,14,(20,22,24)); q.t(X(8),8.5,'LED照明',6,(170,190,170),600,an); q.t(X(23),42,no,37,WH,600); q.r(X(52)-9,20,X(52)+9,94,c); T=66; ln=l if len(l)>3 else l; q.t(X(T),28,ln,16 if len(l)<4 else 17,WH,700,an)
        if lp: q.t(X(T+q.d.textlength(ln,font=J(32,700))/2+3),29,lp[1:-1],10,WH,600,an)
        q.t(X(T),43,e,9,WH,600,an); q.t(X(T),57,d2[0],11.5,WH,700,an); q.t(X(T),70,d2[1],11.5,WH,700,an); q.t(X(T),81.5,d2[2],7.2,WH,600,an); q.t(X(T),90.5,d2[3],7.2,WH,600,an)
def blk(q,x0,x1,h,k,num_left):                           # half of the lit board over the passage: number, code, line, where to
    no,l,e,lp,cd,c,d,de,d2,_,_=YD[k]; q.r(x0,0,x1,h,c); w=x1-x0; X=lambda x:x0+x if num_left else x1-x; an='lm' if num_left else 'rm'; q.t(X(14),h/2,no,h*.72,WH,700); q.r(X(35)-8,h/2-8,X(35)+8,h/2+8,WH,2); q.t(X(35),h/2,cd,9,DK,800); q.t(X(48),h*.36,l,13.5,WH,700,an); q.t(X(48),h*.76,e,6.4,WH,600,an); x=48+max(q.d.textlength(l,font=J(27,700)),q.d.textlength(e,font=J(13,600)))/2+7; q.t(X(x),h*.32,d2[0]+'・',7.6,WH,700,an) if 0 else q.t(X(x),h*.34,d2[0],8.2,WH,700,an); q.t(X(x),h*.70,d2[1],8.2,WH,700,an)
def liftsign(q,x,h,right):                                # white end piece: straight on to the lift
    a,b=(x+16,x+46) if not right else (x+46,x+16); q.l([(a,h*.52),(a,h*.18)],DK,2.4); q.p([(a-6,h*.30),(a+6,h*.30),(a,h*.08)],DK); q.t(a,h*.74,'直進',7,DK,700); q.r(b-10,h*.10,b+10,h*.56,DK,2); person(q,b-4,h*.52,11); person(q,b+4,h*.52,11); q.p([(b-6,h*.22),(b-3,h*.14),(b,h*.22)],WH); q.p([(b,h*.14),(b+6,h*.14),(b+3,h*.22)],WH); q.t(b,h*.74,'エレベーター',5.2,DK,700)
for n,(a,b) in(('tw12a',('Y1','Y2')),('tw12b',('Y2','Y1')),('tw34a',('Y3','Y4')),('tw34b',('Y4','Y3')),('twS34a',('S3','S4')),('twS34b',('S4','S3')),('twS56a',('S5','S6')),('twS56b',('S6','S5'))): q=Pic(n,470,42,(250,251,252)); blk(q,62,235,42,a,True); blk(q,235,408,42,b,False); liftsign(q,0,42,False); liftsign(q,408,42,True)
q=Pic('exY1',624,58,(250,251,252)); liftsign(q,2,58,False); liftsign(q,560,58,True); q.r(64,0,65.5,58,(120,120,120)); q.r(556,0,557.5,58,(120,120,120)); YO=(246,176,22); q.r(196,0,556,58,YO)
def dn(q,x,y,s,c=DK): q.l([(x,y-s),(x,y+s*.7)],c,s*.26); q.l([(x-s*.68,y+s*.05),(x,y+s*.80),(x+s*.68,y+s*.05)],c,s*.26)
dn(q,84,29,15); person(q,108,28,20,DK); person(q,119,28,20,DK); q.r(103,34,123,50,DK,2); q.t(113,42,'幼',10,WH,800); q.t(130,16,'化粧室',12,DK,700,'lm'); q.t(130,27,'Restrooms',6,DK,600,'lm'); q.t(130,40,'ベビー休憩室',10,DK,700,'lm'); q.t(130,51,'Nursery',6,DK,600,'lm'); dn(q,284,29,17); q.t(306,18,'中央口',18,DK,700,'lm'); q.t(306,36,'Central Exit',8.5,DK,600,'lm'); q.t(306,49,'中央出口',7,DK,f=wq,a='lm'); q.t(392,18,'中央西口',18,DK,700,'lm'); q.t(392,36,'Central West Exit',8.5,DK,600,'lm'); q.t(392,49,'中央西出口',7,DK,f=wq,a='lm')
q=Pic('exY2',420,82,(250,251,246)); q.r(196,0,420,82,(250,190,24)); 
for y,j,e2,c in((17,'有楽町線','Yūrakuchō Line',(196,140,40)),(44,'都営三田線','Toei Mita Line',(24,70,160))): q.t(100,y-4,j,13,DK,700,'rm'); q.t(100,y+8,e2,6.6,DK,600,'rm'); q.e(114,y+1,8,WH,c,3)
q.t(100,65,'化粧室',12,DK,700,'rm'); q.t(100,76,'Restrooms',6.4,DK,600,'rm'); q.r(105,60,123,78,DK,1); person(q,110,76,14); person(q,118,76,14); dn(q,162,42,25); q.t(206,20,'国際フォーラム口',16,DK,700,'lm'); q.t(206,37,'International Forum Exit',8.4,DK,600,'lm'); q.t(206,50,'国际广场出口',7,DK,f=wq,a='lm'); q.t(206,63,'국제포럼 출구',7,DK,f=wq,a='lm'); q.t(342,20,'京橋口',16,DK,700,'lm'); q.t(342,37,'Kyōbashi Exit',8.4,DK,600,'lm'); q.t(342,50,'京桥出口',7,DK,f=wq,a='lm'); q.t(342,63,'교바시 출구',7,DK,f=wq,a='lm')
q=Pic('lim',182,28,(24,24,24)); [(q.r(1+i*26,1,25+i*26,27,(246,246,242)),q.t(13+i*26,13.5,c,20 if i<3 or i==6 else 21,(20,24,60),800)) for i,c in enumerate(['制','限','高','4','.','0','M'])]
q=Pic('ynm',30,190,(248,248,246)); q.r(0,0,30,20,GR); [q.t(15,34+i*21.5,c,17,DK,800) for i,c in enumerate('ゆうらくちょう')]
for n,c in(('qyG',(52,170,92)),('qyB',(30,160,214))): q=Pic(n,120,24,(204,198,188)); [(q.r(2+i*30,2,27+i*30,22,c),q.t(14.5+i*30,12,t,13,WH,800)) for i,t in enumerate('整列位置')]
# ---- number on the green pillars: grey figures ranged right, thin joints between the panels
for k in('T3','T4','T5','T6'):
    no,l,e,cd,c,d,de,_=LN[k]; q=Pic('pl'+k,140,240,(233,234,232)); g=(84,87,89); r=np.random.default_rng(6); q.t(127,38,no,76,(74,77,79),600,'rm'); q.r(0,86,140,88,(120,120,116)); q.r(0,208,140,210,(120,120,116)); q.t(127,108,l,19 if len(l)<4 else 17,g,600,'rm'); q.t(127,126,e,11.5,g,500,'rm'); q.t(127,147,d,14.5,g,600,'rm'); q.t(127,163,de,8.6,g,500,'rm')
# ---- over the stairs
def lc(q,x,y,t,c): q.r(x,y-8,x+16,y+8,c,2); q.r(x+2.2,y-5.8,x+13.8,y+5.8,WH,1); q.t(x+8,y,t,8,DK,800)
def arrow(q,x,y,s,c=DK): q.l([(x,y-s),(x,y+s*.8)],c,s*.20); q.l([(x-s*.62,y+s*.25),(x,y+s*.92),(x+s*.62,y+s*.25)],c,s*.20)
q=Pic('exT',640,68,(250,251,252)); arrow(q,20,34,19)
for x,(a,b) in((44,(('JE',(200,30,60),'京葉線'),('JT',(236,130,30),'東海道線'))),(262,((None,None,'新幹線'),('JU',(236,130,30),'上野東京ライン'))),(146,(('JC',(226,90,34),'中央線'),('JO',(0,104,178),'横須賀・総武線')))):
    for (t,c,n),y in((a,19),(b,48)):
        if t: lc(q,x,y,t,c)
        else: q.r(x,y-8,x+16,y+8,(24,130,80),2); q.p([(x+2,y+5),(x+12,y-4),(x+15,y+1),(x+15,y+5)],WH)
        q.t(x+21,y,n,14 if len(n)<6 else 12.5,DK,700,'lm')
q.r(383,8,384.5,60,(150,150,150)); arrow(q,402,20,9); person(q,396,60,26,(30,60,150)); person(q,412,60,26,(210,40,50)); q.r(430,0,640,68,YE); arrow(q,450,34,18); q.t(474,20,'丸の内中央口',16.5,DK,700,'lm'); q.t(474,35,'Marunouchi Central Exit',7.5,DK,500,'lm'); q.t(474,52,'八重洲中央口',16.5,DK,700,'lm')
for y,c,t,n in((18,(226,40,50),'M','丸ノ内線'),(46,(0,150,200),'T','東西線')): q.e(584,y,7.5,WH,c,2.6); q.t(584,y,t,8,DK,800); q.t(595,y,n,9.5,DK,700,'lm')
q=Pic('elev',104,54,(250,251,252)); q.r(38,6,64,32,DK,3); q.t(51,23,'▲▼',8,WH,700) if 0 else [q.p([(46,12),(49,8),(52,12)],WH),q.p([(52,9),(58,9),(55,13)],WH)]; person(q,46,30,14); person(q,56,30,14); q.t(52,41,'エレベーター',9.5,DK,600); q.t(52,50,'Elevator',5.6,DK,500); q.l([(82,30),(82,18),(86,12),(92,12),(95,18),(95,26)],DK,2.6); q.p([(90,24),(100,24),(95,32)],DK); q.l([(20,10),(20,28)],DK,2.8); q.p([(13,24),(27,24),(20,33)],DK)
# ---- platform doors: car and door number in halves, warnings
for c in range(1,12): q=Pic('cr%d'%c,78,46,(74,76,79)); q.t(23 if c<10 else 25,24,str(c),33 if c<10 else 27,WH,700); q.t(56 if c<10 else 59,30,'号車',14 if c<10 else 13,WH,600)
for k in range(1,5): q=Pic('dr%d'%k,78,46,(74,76,79)); q.t(17,24,str(k),33,WH,700); q.t(51,30,'番ドア',14.5,WH,600)
q=Pic('pict4',156,70)
for i in range(4):
    x=20+i*38.5
    if i==0: q.p([(x,5),(x-16,33),(x+16,33)],(246,206,30)); q.l([(x,5),(x-16,33),(x+16,33),(x,5)],DK,1.6); q.r(x-7,20,x+6,29,DK,2)
    else: q.e(x,19,14,None,RD,2.6); person(q,x,30,20,DK) if i<3 else (q.r(x-3,9,x-1,29,DK),q.r(x+2,9,x+4,29,DK)); q.l([(x-9.5,9.5),(x+9.5,28.5)],RD,2.2)
    for j in range(4): q.l([(x-14,41+j*6),(x+14-(j*5+i*3)%11,41+j*6)],(128,128,128),1.5)
q=Pic('kake',150,52,(250,214,40)); q.t(75,15,'かけこみ乗車は',15,DK,800); q.t(75,34,'おやめください',15,DK,800); q.r(0,0,149,51,None,0,DK,1)
q=Pic('warnr',60,72); q.r(0,0,60,20,RD); q.t(30,10,'関係者用',11,WH,800); [q.l([(5,30+i*8),(55-(i%3)*9,30+i*8)],(90,90,90),1.4) for i in range(5)]
for n,c in(('quG',(40,168,84)),('quB',(20,140,210))):
    q=Pic(n,120,24,(176,160,143)); [q.p([(4+i*23,22),(14+i*23,2),(24+i*23,2),(14+i*23,22)],c) for i in range(5)]
def stripes(q,x0,y0,x1,y1): 
    q.r(x0,y0,x1,y1,WH); h=y1-y0
    for i in range(-3,9): a=x0+i*22; P=[(a,y1),(a+11,y1),(a+11+h*.6,y0),(a+h*.6,y0)]; q.p(P,RD)
q=Pic('stopb',88,132); stripes(q,0,0,88,132); q.r(12,36,76,98,(214,34,30),2); q.t(44,48,'STOP',20,WH,900); q.r(22,60,42,82,WH,3); q.r(25,64,39,73,(214,34,30),1); q.e(28,78,2,(214,34,30)); q.e(36,78,2,(214,34,30)); q.r(23,84,41,86,WH); q.e(57,66,4.4,WH); q.r(54.5,67,59.5,82,WH,2); q.r(51,75,66,89,WH,4)
q=Pic('stripe',88,72); stripes(q,0,0,88,72)
q=Pic('emg',96,190); q.r(0,0,96,78,(222,40,30)); q.t(48,12,'STOP',18,WH,900); q.r(14,26,45,64,WH,5); q.r(19,31,40,45,(222,40,30),2); q.e(22,55,3,(222,40,30)); q.e(37,55,3,(222,40,30)); q.e(66,36,7,WH); q.r(61,37,71,58,WH,4); q.r(56,48,80,68,WH,6); q.t(48,94,'非常停止',18.5,DK,900); q.t(48,115,'ボタン',18.5,DK,900); q.t(48,133,'Emergency Train',8.4,DK,500); q.t(48,144,'Stop Button',8.4,DK,500); q.p([(40,152),(56,152),(56,168),(66,168),(48,186),(30,168),(40,168)],RD)
q=Pic('child',44,72); person(q,28,42,36,DK); person(q,13,42,22,DK); q.l([(16,27),(23,22)],DK,2.6); q.t(22,51,'手をつないで',6,DK,700); [q.l([(5,58+i*5),(39-(i%2)*8,58+i*5)],(120,120,120),1.1) for i in range(3)]
q=Pic('ystr',34,320,YE)
for i in range(4):
    y=8+i*80; q.l([(10,y+18),(24,y+4)] if i%2==0 else [(9,y+11),(25,y+11)],DK,2.6); q.p([(8,y+20),(9,y+10),(18,y+19)] if i%2==0 else [(5,y+11),(13,y+5),(13,y+17)],DK); [q.t(17,y+31+j*8.2,c,8,DK,700) for j,c in enumerate('丸の内側' if i%2==0 else '八重洲側')]; q.r(2,y+68,32,y+69.5,DK)
# ---- clock, crew screens, timetable, route map
q=Pic('clock',128,128,(236,238,236)); q.r(0,0,127,127,(236,238,236),12,(60,64,66),2)
for i in range(60):
    a=i*math.pi/30; r0,r1=(46,56) if i%5==0 else (52,56); q.l([(64+r0*math.sin(a),64-r0*math.cos(a)),(64+r1*math.sin(a),64-r1*math.cos(a))],DK,3 if i%5==0 else 1)
for i in (12,3,6,9): a=i*math.pi/6; q.t(64+38*math.sin(a),64-38*math.cos(a),str(i),14,DK,700)
q=Pic('itv',128,104,(6,8,10))
for i in range(4):
    x,y=3+(i%2)*62,3+(i//2)*50; q.r(x,y,x+60,y+47,(58,64,66)); q.p([(x+4,y+47),(x+34,y+6),(x+60,y+6),(x+60,y+47)],(104,108,106)); q.p([(x+0,y+47),(x+30,y+6),(x+34,y+6),(x+12,y+47)],(150,140,60)); q.p([(x,y+8),(x+26,y+6),(x+6,y+47),(x,y+47)],(150,156,158)); q.t(x+12,y+42,str(i*3+1),7,WH,700)
def frame(q,ttl,c): q.r(0,0,q.w,24,c); q.t(8,12,ttl,12,WH,700,'lm')
q=Pic('time',170,240); frame(q,'標準時刻表　Timetable',GR); r=np.random.default_rng(3)
for i in range(20):
    y=34+i*10; q.r(4,y-5,166,y+5,(238,244,230) if i%2 else WH); q.t(12,y,str((i+4)%24),7,DK,800); m=r.integers(0,4); k=0
    while m<60 and k<17: q.t(26+k*8.2,y,'%02d'%m,5,DK,500); m+=int(r.integers(3,6) if 2<i<17 else r.integers(6,11)); k+=1
q=Pic('map',340,240); frame(q,'山手線　路線図　Yamanote Line',GR); st='東京 有楽町 新橋 浜松町 田町 高輪ゲートウェイ 品川 大崎 五反田 目黒 恵比寿 渋谷 原宿 代々木 新宿 新大久保 高田馬場 目白 池袋 大塚 巣鴨 駒込 田端 西日暮里 日暮里 鶯谷 上野 御徒町 秋葉原 神田'.split()
P=[(170+104*math.cos(-math.pi*.02+i/30*2*math.pi),134+72*math.sin(-math.pi*.02+i/30*2*math.pi)) for i in range(30)]; q.l(P+[P[0]],GR,6)
for i,(x,y) in enumerate(P): q.e(x,y,3.2,WH,DK,1); c,s=(x-170)/104,(y-134)/72; dx=6*(1 if c>=0 else -1); q.t(x,y+math.copysign(9.5+8*(i%2),s),st[i],6,DK,600) if abs(c)<.32 else q.t(x+dx+(c*3),y+s*7,st[i],6 if i else 7.5,RD if i==0 else DK,800 if i==0 else 600,'lm' if c>=0 else 'rm')
# posters: invented events, no real names
def poster(n,w,h,kind):
    q=Pic(n,w,h,(250,248,240)); r=np.random.default_rng(sum(map(ord,kind)))
    if kind=='mt':
        for i in range(h): t=i/h; q.l([(0,i),(w,i)],(int(110+120*t),int(168+66*t),int(220+20*t)))
        q.p([(0,h*.62),(w*.30,h*.30),(w*.46,h*.46),(w*.66,h*.24),(w,h*.60),(w,h),(0,h)],(92,118,150)); q.p([(w*.66,h*.24),(w*.56,h*.34),(w*.64,h*.33),(w*.70,h*.36),(w*.76,h*.33)],WH); q.p([(0,h*.72),(w*.5,h*.58),(w,h*.74),(w,h),(0,h)],(70,122,70)); q.r(0,h*.86,w,h,(235,240,214)); q.t(w/2,h*.10,'高原の夏へ',w*.15,WH,900); q.t(w/2,h*.92,'ひと足のばす週末',w*.075,DK,700)
    if kind=='sea':
        for i in range(h): t=i/h; q.l([(0,i),(w,i)],(int(250-160*t),int(214-60*t),int(150+70*t)))
        q.e(w*.68,h*.36,w*.13,(255,240,200)); q.r(0,h*.55,w,h,(32,96,140)); 
        for i in range(26): y=h*.56+i*h*.016; q.l([(w*.68-r.random()*w*.3,y),(w*.68+r.random()*w*.3,y)],(250,220,170),1)
        q.t(w*.16,h*.14,'海',w*.24,WH,900); q.t(w*.16,h*.32,'が',w*.12,WH,800); q.t(w*.16,h*.44,'近い',w*.12,WH,800); q.r(0,h*.875,w,h,(32,96,140)); q.t(w/2,h*.93,'一日きっぷで行こう',w*.08,WH,700)
    if kind=='ben':
        q.r(0,0,w,h,(176,38,34)); q.t(w/2,h*.13,'駅弁まつり',w*.17,(252,232,180),900); q.r(w*.10,h*.26,w*.90,h*.78,(52,30,22),6); q.r(w*.14,h*.29,w*.52,h*.75,(244,240,228),4); q.r(w*.55,h*.29,w*.86,h*.50,(214,120,52),4); q.r(w*.55,h*.53,w*.86,h*.75,(84,128,58),4); q.e(w*.33,h*.52,w*.06,(196,44,44))
        for i in range(5): q.e(w*(.60+.055*i),h*(.36+.03*(i%2)),w*.035,(240,180,70)); q.e(w*(.60+.055*i),h*(.61+.03*(i%2)),w*.03,(226,214,120))
        q.t(w/2,h*.88,'全国の味が大集合',w*.085,WH,700)
    if kind=='book':
        q.r(0,0,w,h,(238,226,196)); 
        for i in range(9): x=w*(.12+.085*i); hh=h*(.26+.10*r.random()); q.r(x,h*.76-hh,x+w*.075,h*.76,tuple(int(v) for v in r.integers(50,200,3)),1)
        q.r(w*.08,h*.76,w*.92,h*.79,(120,84,52)); q.t(w/2,h*.14,'秋の夜長に',w*.13,(70,52,36),900); q.t(w/2,h*.26,'一冊を。',w*.13,(70,52,36),900); q.t(w/2,h*.89,'文庫フェア開催中',w*.08,(70,52,36),700)
    if kind=='eng':
        q.r(0,0,w,h,(22,66,150)); q.p([(0,h*.7),(w,h*.45),(w,h),(0,h)],(246,200,28)); q.t(w*.08,h*.16,'英会話、',w*.15,WH,900,'lm'); q.t(w*.08,h*.30,'今年こそ。',w*.15,WH,900,'lm'); q.t(w*.92,h*.86,'駅前で学べます',w*.085,DK,800,'rm')
    if kind=='dent':
        q.r(0,0,w,h,(226,242,246)); q.p([(w*.30,h*.34),(w*.42,h*.28),(w*.5,h*.31),(w*.58,h*.28),(w*.70,h*.34),(w*.68,h*.52),(w*.60,h*.68),(w*.55,h*.68),(w*.5,h*.54),(w*.45,h*.68),(w*.40,h*.68),(w*.32,h*.52)],WH); q.t(w/2,h*.13,'歯の定期検診',w*.13,(24,110,150),900); q.t(w/2,h*.84,'おとなも年に二回',w*.085,(24,110,150),700)
for i,k in enumerate(['mt','sea','ben','book','eng','dent']): poster('ps%d'%i,160,240,k)
# drinks machine: buttons, price strips, reader
q=Pic('vbtn',300,22,(232,234,236))
for i in range(10): q.r(3+i*30,2,27+i*30,10,(30,60,120) if i<6 else (190,40,40),2); q.t(15+i*30,6,'つめたい' if i<6 else 'あたたかい',4.2,WH,700); q.r(9+i*30,12,21+i*30,20,(250,250,246),2,(60,60,60),1); q.t(15+i*30,16,str([130,160,160,180,110,150,130,130,140,120][i]),5.4,DK,700)
q=Pic('vpan',110,200,(214,217,219)); q.r(8,8,102,40,(20,24,28),3); q.t(55,24,'いらっしゃいませ',9,(120,240,200),600); q.r(14,50,52,92,(30,34,40),5); q.t(33,64,'IC',14,(80,200,255),800); q.t(33,80,'タッチ',7,WH,600); q.r(62,50,98,58,(40,40,42),2); q.r(62,64,98,70,(40,40,42),2); q.r(66,76,94,92,(90,94,96),3); q.t(55,104,'お金の入れ口',7,DK,600); q.r(12,116,98,160,WH,3,(120,120,120),1); q.t(55,127,'お問い合わせ',7,DK,700)
for i in range(3): q.l([(20,138+i*7),(90-(i%2)*20,138+i*7)],(120,120,120),1.3)
q.r(12,168,98,192,(246,200,28),3); q.t(55,180,'おつり',9,DK,800)
for i,(bg,t1,t2) in enumerate([((196,34,34),'のみもの','DRINKS'),((26,84,166),'ひとやすみ','COFFEE & TEA')]): q=Pic('vtop%d'%i,190,48,bg); q.t(95,20,t1,22,WH,900); q.t(95,39,t2,9,WH,600); q.p([(0,48),(34,0),(44,0),(10,48)],tuple(min(255,v+40) for v in bg))
CA=[(200,30,34),(28,96,60),(240,240,236),(36,72,160),(236,150,30),(90,52,30),(120,180,70),(230,200,60)]
for i,c in enumerate(CA):                                # labels round the bottles
    q=Pic('can%d'%i,48,52,c); k=DK if sum(c)>480 else WH; q.r(0,20,48,40,tuple(int(v*.55+110) for v in c)); q.t(24,10,['ソーダ','緑茶','みず','天然水','オレンジ','珈琲','すだち','レモン'][i],9,k,900); q.t(24,30,['CIDER','TEA','WATER','AQUA','JUICE','COFFEE','CITRUS','LEMON'][i],7,DK,800)
for i,(t1,t2,c) in enumerate([('ペットボトル','PET bottles',(36,96,170)),('ビン・カン','Bottles・Cans',(210,90,30)),('その他のゴミ','Other waste',(70,74,78))]): q=Pic('bin%d'%i,100,64); q.r(0,0,100,16,c); q.t(50,8,t1,10,WH,800); q.e(26,40,14,c); q.t(26,40,['P','C','G'][i],15,WH,900); k=t2.replace('・',' ').split(); q.t(70,34,k[0],8,DK,600); q.t(70,46,k[1],8,DK,600)
q=Pic('vfront',204,122,(238,240,241))                    # lower front of the drinks machine: white with a blue wave
q.p([(0,30)]+[(x,30+26*math.sin(x/204*2.6)-x*.10) for x in range(0,150,6)]+[(120,122),(0,122)],(0,134,176)); q.p([(0,62)]+[(x,62+20*math.sin(x/204*3.0)-x*.06) for x in range(0,122,6)]+[(92,122),(0,122)],(0,108,150)); q.t(156,24,'ひとやすみ',15,(0,108,150),800); q.t(156,38,'soft drinks',8,(0,108,150),600)
q=Pic('stp',170,40); q.r(0,0,40,40,(36,100,176)); q.l([(8,32),(16,32),(16,24),(24,24),(24,16),(32,16),(32,8)],WH,3); q.t(50,14,'足もとにご注意ください',10,DK,700,'lm'); q.t(50,28,'Watch your step',9,DK,500,'lm')
q=Pic('fire',60,60,RD); q.t(30,18,'消火器',15,WH,900); q.t(30,40,'FIRE',10,WH,700); q.t(30,51,'EXTINGUISHER',6,WH,600)
q=Pic('aed',60,60); q.r(0,0,60,60,WH,0,RD,3); q.t(30,18,'AED',19,RD,900); q.p([(30,54),(16,40),(20,32),(28,33),(30,37),(32,33),(40,32),(44,40)],RD)
q=Pic('grille',60,60,(60,63,66)); [q.e(3+i*5,3+j*5,1.3,(18,19,20)) for i in range(12) for j in range(12)]
q=Pic('cabl',108,60,(236,237,234)); q.r(0,0,108,18,YE); q.t(54,9,'高電圧注意',11,DK,900); q.t(54,32,'信号用器具箱',11,DK,700); [q.l([(12,42+i*6),(96-(i%2)*26,42+i*6)],(110,110,110),1.2) for i in range(3)]
q=Pic('coil',70,40,(236,176,34)); q.t(35,13,'地上子',12,DK,800); q.t(35,29,'P 0142',9,DK,600)
for i in range(10): q=Pic('k%d'%i,28,40,(246,246,242)); q.t(14,19,str(i),33,DK,700)
q=Pic('kL',40,40,(246,246,242)); q.t(20,19,'L',30,DK,700)
q=Pic('noent',200,136); q.r(0,0,200,34,RD); q.t(100,17,'立入禁止',22,WH,900); q.e(44,84,28,None,RD,6); person(q,44,106,42,DK); q.l([(25,64),(63,104)],RD,6); q.t(134,70,'線路に',15,DK,800); q.t(134,90,'降りないで',15,DK,800); q.t(134,110,'ください',15,DK,800)
q=Pic('smoke',200,74,(36,100,176)); q.t(100,22,'終日禁煙',22,WH,900); q.t(100,46,'No Smoking',14,WH,600); q.t(100,63,'黄色い線の内側へ',9,WH,600)
# ---- Shimbashi: long departure boards of the Tokaido line, exits, wraps round the big columns, green clock, stop marks
for k,no,l,sb,e,d,de,rows in(('S1','1','東海道線','','Tōkaidō Line','横浜・小田原・熱海方面','for Yokohama, Odawara & Atami',(('普通','14:36','小田原','10両'),('普通','14:47','熱　海','15両'),('快速','14:58','平　塚','15両'))),('S2','2','東海道線','(上野東京ライン)','Tōkaidō Line (Ueno-Tōkyō Line)','東京・上野・大宮・宇都宮方面','for Tōkyō, Ueno, Ōmiya & Utsunomiya',(('普通','14:34','宇都宮','15両'),('快速','14:42','籠　原','15両'),('普通','14:51','小金井','10両')))):
    for sd in 'LR':
        L=sd=='L'; q=Pic('bd'+k+sd,420,126,(7,8,9)); X=lambda x:x if L else 420-x; an='lm' if L else 'rm'; q.r(0,0,420,42,(74,78,81)); q.t(X(18),21,no,31,WH,500); q.r(X(170)-7,3,X(170)+7,39,(238,90,40)); q.t(X(104 if not sb else 99),14,(l+sb) if L else (sb+l),15 if not sb else 10.8,WH,600); q.t(X(104 if not sb else 99),31,e,8.2 if not sb else 7.6,WH,500); q.t(X(184),14,d,14.5 if len(d)<13 else 13,WH,600,an); q.t(X(184),31,de,8,WH,500,an)
        for i,(a,t,z,n) in enumerate(rows): Y=58+i*24; q.t(24,Y,a,20,(255,90,60) if a=='快速' else OR,700,'lm'); q.t(92,Y,t,20,LG,700,'lm'); q.t(172,Y,z,20,OR,700,'lm'); q.t(250,Y,n,20,LG,700,'lm'); q.r(312,Y-9,332,Y+9,LG,2); q.t(322,Y,'4',14,(8,20,8),800); q.t(344,Y,'ドア' ,17,OR,700,'lm')
        a=np.asarray(q.im).copy(); b=a[88:].astype(float); b[:,::3]*=.42; b[::3]*=.42; a[88:]=b.astype('uint8'); q.im=Image.fromarray(a); q.d=ImageDraw.Draw(q.im)
def linebox(q,x,h,no,l,e,c,ug=False):                     # numbers of the platforms with the colour of the line, dark on white
    q.r(x,4,x+9,h-4,c); u=0
    if ug: q.t(x+17,h*.18,'地',8,DK,700); q.t(x+17,h*.40,'下',8,DK,700); u=12
    q.t(x+14+u,h*.29,no,19,DK,700,'lm'); q.t(x+14,h*.66,l,9.5,DK,700,'lm'); q.t(x+14,h*.87,e,5,DK,500,'lm')
def ic(q,x,y,c,t,n): q.e(x,y,6.2,WH,c,2.4); q.t(x,y,t,7,DK,800); q.t(x+10,y,n,9,DK,700,'lm')
YO=(246,176,22)
for k,g1,g2,x1,x2,I in(('exS1','北改札','North Gate',('銀座口','Ginza Exit'),('日比谷口','Hibiya Exit'),(('G',(240,140,20),'銀座線'),)),('exS2','南改札','South Gate',('汐留口','Shiodome Exit'),('烏森口','Karasumori Exit'),(('U',(20,60,150),'ゆりかもめ'),('A',(226,60,50),'都営浅草線')))):
    q=Pic(k,640,46,(250,251,252)); q.l([(16,8),(16,34)],DK,3.4); q.p([(6,26),(26,26),(16,40)],DK)
    linebox(q,36,46,'2・1','東海道線','Tōkaidō Line',(238,90,40)); linebox(q,132,46,'2・1','横須賀・総武線(快速)','Yokosuka・Sōbu Line (Rapid)',(20,70,180),True); q.r(262,3,263.5,43,(120,120,120)); q.l([(276,10),(276,32)],DK,3); q.p([(268,26),(284,26),(276,38)],DK); person(q,298,30,22,(30,60,150)); person(q,312,30,22,(210,40,50)); q.t(305,38,'化粧室',7,DK,700)
    q.r(328,0,640,46,YO); q.l([(344,8),(344,34)],DK,3.4); q.p([(334,26),(354,26),(344,40)],DK); q.t(362,15,g1,17,DK,800,'lm'); q.t(362,33,g2,8.5,DK,600,'lm')
    for i,(j,n) in enumerate((x1,x2)): q.t(436+i*62,15,j,12.5,DK,700,'lm'); q.t(436+i*62,32,n,6.6,DK,600,'lm')
    for i,(t,c,n) in enumerate(I): ic(q,574,(23 if len(I)==1 else 13+i*20),c,t,n)
for k,g in(('exS3','北改札'),('exS4','南改札')):
    for sd in 'LR': q=Pic(k+sd,176,60,(250,251,252)); L=sd=='L'; liftsign(q,2 if L else 112,60,not L); q.r(66 if L else 0,0,176 if L else 110,60,YO); q.t(121 if L else 55,22,g,21,DK,800); q.t(121 if L else 55,43,'North Gate' if k=='exS3' else 'South Gate',9,DK,600)
def wrap(n,B,sg):                                         # boxed foot of a round column: bands in the colours of the lines, warning stripes above, small signs below each other
    q=Pic(n,104,270,(236,238,238)); q.r(0,262,104,270,(128,132,134))
    for x0,x1,c in B: q.r(x0,42,x1,262,c)
    stripes(q,0,0,104,42); q.p([(0,42),(104,42),(104,41),(0,41)],(236,238,238)); q.r(66,6,98,36,RD,2,WH,2); q.t(82,14,'STOP',9,WH,900); q.r(72,20,80,31,WH,2); q.e(89,24,3,WH); q.r(86,26,92,32,WH,2)
    if sg:
        x=38; y=48
        for h,c in((40,YO),(26,WH),(18,WH),(26,WH),(40,YO)):
            q.r(x,y,x+30,y+h,c,1,(150,150,150),1); q.l([(x+9,y+7),(x+4,y+7)],DK,1.6); q.p([(x+5,y+4),(x+5,y+10),(x+1.5,y+7)],DK); q.t(x+20,y+7,'北' if c==YO and y<60 else '南' if c==YO else '6・3' if h==26 else 'WC',6,DK,800); [q.l([(x+4,y+14+j*4.5),(x+26-(j%3)*5,y+14+j*4.5)],(80,80,80),1) for j in range(int((h-14)//4.5))]; y+=h+3
        q.r(x,y,x+30,y+44,(252,252,252),1,(170,170,170),1)
    else: [q.t(52 if len(B)<3 else 52,92+i*24,c,17,(70,74,76),800) for i,c in enumerate('しんばし')]
BL,GN2,OG=(96,186,226),(128,200,74),(242,150,30)
wrap('wrS',((6,28,BL),(76,98,GN2)),False); wrap('wrSs',((32,74,BL),),True); wrap('wrO',((30,40,OG),),False); wrap('wrOs',((32,74,OG),),True)
q=Pic('clockg',128,128,(12,44,20)); q.r(0,0,127,127,(12,44,20),6,(40,44,44),3)
for i in range(60): a=i*math.pi/30; r0,r1=(47,55) if i%5==0 else (52,55); q.l([(64+r0*math.sin(a),64-r0*math.cos(a)),(64+r1*math.sin(a),64-r1*math.cos(a))],(120,240,90),3 if i%5==0 else 1)
for i in range(1,13): a=i*math.pi/6; q.t(64+39*math.sin(a),64-39*math.cos(a),str(i),12.5,(140,250,100),700)
q=Pic('dia',64,64,(250,176,20)); q.p([(32,2),(62,32),(32,62),(2,32)],(250,176,20)); q.e(32,24,7.5,None,DK,3.4); q.l([(32,32),(32,46)],DK,3.6); q.l([(22,47),(42,47)],DK,3.6)
for i,t in enumerate(('11-10','9-8','7-6','5-4','3-2','2-1')):
    q=Pic('cam%d'%i,76,72,(10,11,12)); q.r(3,3,73,55,(70,84,86)); r=np.random.default_rng(40+i); s=-1 if i%2 else 1; Xs=lambda x:38+s*(x-38)
    q.p([(Xs(3),55),(Xs(34),12),(Xs(73),12),(Xs(73),55)],(116,118,114)); q.p([(Xs(14),55),(Xs(38),12),(Xs(41),12),(Xs(27),55)],(214,176,40)); q.p([(Xs(3),14),(Xs(30),12),(Xs(10),55),(Xs(3),55)],(188,194,196)); q.p([(Xs(27),55),(Xs(41),12),(Xs(44),12),(Xs(40),55)],(206,212,212)); q.p([(Xs(29),50),(Xs(42),13),(Xs(43),13),(Xs(33),50)],(110,190,60) if i<4 else (60,160,210)); [q.r(38+s*(14+j*4),26+j*2,38+s*(14+j*4)+2,38+j*3,(40,44,50)) for j in range(int(r.integers(1,4)))]; q.r(3,3,73,8,(40,46,48)); q.t(38,64,t,11,WH,700)
q=Pic('chui',30,170,(246,206,30)); [q.t(15,18+i*31,c,24,DK,900) for i,c in enumerate('列車注意')]; q.t(15,150,'！',24,DK,900)
q=Pic('ynS',30,190,(248,248,246)); q.r(0,0,30,20,GR); [q.t(15,44+i*36,c,22,DK,800) for i,c in enumerate('しんばし')]
q=Pic('g20',56,56,(250,250,250)); q.t(28,20,'6・3',17,DK,800); q.t(28,42,'京浜東北',9,DK,700)
# ---- signs of the building: gate on the Hibiya side, Shiodome side, brown wall of the Ginza side
q=Pic('stH',420,54,(24,104,58)); q.r(6,10,46,44,WH,4); q.t(26,27,'JR',21,(24,104,58),900); q.t(66,21,'新橋駅',25,WH,800,'lm'); q.t(66,43,'Shimbashi Station',10.5,WH,600,'lm'); q.t(238,21,'日比谷口',25,WH,800,'lm'); q.t(238,43,'Hibiya Exit',10.5,WH,600,'lm')
q=Pic('stK',420,54,(24,104,58)); q.r(6,10,46,44,WH,4); q.t(26,27,'JR',21,(24,104,58),900); q.t(66,21,'新橋駅',25,WH,800,'lm'); q.t(66,43,'Shimbashi Station',10.5,WH,600,'lm'); q.t(238,21,'烏森口',25,WH,800,'lm'); q.t(238,43,'Karasumori Exit',10.5,WH,600,'lm')
q=Pic('stS',470,80,(116,66,52)); q.t(235,26,'し ん ば し',34,WH,800); q.t(235,62,'新橋駅　SHIMBASHI STATION',19,WH,700)
# ---- put every picture on the sheet, tallest first, in rows; a rim of its own edge colour keeps neighbours from bleeding in
top=np.full(W,774)
for q in sorted(PICS,key=lambda q:(-q.h,-q.w)):
    w,h=q.w+5,q.h+5; b=min((int(top[x:x+w].max()),x) for x in range(0,W-w+1,2)); x,y=b[1]+2,b[0]+2; assert y+q.h+2<=H,('sheet full',q.n,y); top[b[1]:b[1]+w]=y+q.h+3
    im=q.im.resize((q.w,q.h),Image.LANCZOS); a=np.pad(np.asarray(im),((2,2),(2,2),(0,0)),'edge'); sheet.paste(Image.fromarray(a),(x-2,y-2)); at[q.n]=[x/W,y/H,q.w/W,q.h/H]
print('sheet used to',top.max())
im=np.asarray(sheet); out=Image.fromarray(im); out.save(D+'yard_col.jpg',quality=86,subsampling=0)
b=hgt; k=512; gy,gx=np.zeros_like(b),np.zeros_like(b); gy[1:-1]=(b[2:]-b[:-2])*.5; gx[:,1:-1]=(b[:,2:]-b[:,:-2])*.5
for i in range(0,W+1,256):                                # no slope across the borders of two tiles
    if i<W: gx[:,i]=gx[:,min(i+1,W-1)]
    if i>0: gx[:,i-1]=gx[:,max(i-2,0)]
gy[511]=gy[510]; gy[512]=gy[513]; gy[767:]=0; gx[768:]=0; n=np.stack([-gx,gy,np.ones_like(gx)],2); n/=np.linalg.norm(n,axis=2,keepdims=True); Image.fromarray(np.round((n*.5+.5)*255).astype('uint8')).crop((0,0,W,768)).save(D+'yard_nrm.jpg',quality=86,subsampling=0)
json.dump(at,open(D+'yard_atlas.json','w')); print(len(at),'regions',os.path.getsize(D+'yard_col.jpg'),os.path.getsize(D+'yard_nrm.jpg'))
