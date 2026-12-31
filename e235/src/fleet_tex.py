"""Sheet for the other trains: four surfaces that repeat (upper half) and every sign, number and label (lower half).
writes tex/fleet_col.jpg, tex/fleet_nrm.jpg (upper half only), tex/fleet_atlas.json"""
import numpy as np, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from texnoise import noise
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/tex/'; W,H=2048,2560; TH=512; at={}; col=np.ones((H,W,3))*.5; hgt=np.zeros((TH,W)); g3=lambda c: np.repeat(c[...,None],3,2)
def tile(name,x0,Wm,fn,m=.25,S=512):
    n=round(S/(1+m)); c,h=fn(n); c=np.concatenate([c,c[:S-n]],0); h=np.concatenate([h,h[:S-n]],0); c=np.concatenate([c,c[:,:S-n]],1); h=np.concatenate([h,h[:,:S-n]],1); col[:S,x0:x0+S]=c; hgt[:S,x0:x0+S]=h; at[name]=[x0/W,0,S/W,S/H,Wm*S/n,Wm]
def paint(n): b=noise(n,n,(3,3),5,3); a=noise(n,n,(40,40),3,4); return g3(.93+.05*(b-.5)+.02*(a-.5)),a*.10
def hair(n): s=noise(n,n,(200,3),3,17,.6); b=noise(n,n,(3,3),3,18); return g3(.93+.035*(s-.5)+.05*(b-.5)),s*.17             # brushed stainless
def cast(n): a=noise(n,n,(30,30),4,1,.62); b=noise(n,n,(5,5),4,2); return g3(.80+.13*(b-.5)+.12*(a-.5)),a*2.2
def grille(n): y,x=np.mgrid[0:n,0:n]/n; u,v=(x*20)%1-.5,(y*10)%1-.5; k=np.clip((.40-abs(u))*14,0,1)*np.clip((.34-abs(v))*14,0,1); return g3(.95-.88*k),-k*4
for i,(q,w,f) in enumerate([('paint',1.2,paint),('hair',.8,hair),('cast',.40,cast),('mesh',.40,grille)]): tile(q,i*512,w,f)
FD=os.path.dirname(D[:-1])+'/fonts/'; from functools import lru_cache
@lru_cache(None)
def J(s,w=600):
    f=ImageFont.truetype(FD+'NotoSansJP.ttf',s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
sheet=Image.fromarray((np.clip(col,0,1)*255).astype('uint8')); Y=[TH]
def text(im,x,y,t,s,c,w=600,a='mm',fit=None):
    d=ImageDraw.Draw(im); s=round(2*s)
    while fit and d.textlength(t,font=J(s,w))>2*fit: s-=1
    d.text((2*x,2*y),t,font=J(s,w),fill=c,anchor=a); b=d.textbbox((2*x,2*y),t,font=J(s,w),anchor=a)
    if b[0]<0 or b[1]<0 or b[2]>im.width or b[3]>im.height: print('!! runs over the edge:',t,b,im.size)
def lay(im,x,y):
    """paste with its edge drawn out by two dots, so that the grey between two pictures never shows as a frame"""
    sheet.paste(Image.fromarray(np.pad(np.asarray(im),((2,2),(2,2),(0,0)),'edge')),(x-2,y-2))
def grid(name,w,h,items,cols=None):
    """equal cells; the atlas keeps the first cell and the step to its neighbours"""
    cols=cols or W//(w+4); y0=Y[0]+2
    for i,fn in enumerate(items):
        im=Image.new('RGB',(2*w,2*h)); fn(im); lay(im.resize((w,h),Image.LANCZOS),2+i%cols*(w+4),y0+i//cols*(h+4))
    at[name]=[2/W,y0/H,w/W,h/H]; CELL[name]=[(w+4)/W,(h+4)/H,cols,len(items)]; Y[0]=y0+((len(items)-1)//cols+1)*(h+4)
    if Y[0]>H: print('!! sheet full at',name,Y[0])
CELL={}
def dots(im,p=4,k=.45):
    a=np.asarray(im).astype(float); a[:,::p]*=k; a[::p]*=k; im.paste(Image.fromarray(a.astype('uint8')))
BK=(6,7,8); SK,OR,GN=(0,178,229),(246,139,30),(0,150,64)
# --- signs: taken from the set of display parts the user made; the car numbers and the two-line side sign of the E233-1000 follow the photographs
SG=D+'signs/'
def got(n,bg=BK):
    def f(im): a=Image.open(SG+n+'.png'); im.paste(bg,(0,0,*im.size)); a=a.resize(im.size,Image.LANCZOS); im.paste(a,(0,0),a)
    return f
def two(c,k,d,e,ks=17):
    def f(im):
        g=ImageDraw.Draw(im); im.paste(BK,(0,0,*im.size)); w,h=im.width/2,im.height/2; g.rectangle([0,0,w*.68,2*h],c)
        if len(k)==2: text(im,w*.145,h*.29,k[0],28,(255,226,226),600); text(im,w*.195,h*.73,k[1],28,(255,226,226),600)
        else: text(im,w*.17,h*.5,k[0],33,(255,255,255),700,fit=w*.30)
        text(im,w*.67,h*.40,d,37,(250,246,250),600,fit=w*.60); text(im,w*.67,h*.86,e,14,(250,246,250),600); dots(im)
    return f
RD=(214,38,40)
# front signs: a row of lamps 128 x 32, coloured field on the left, name on the right with its reading below, after the photographs of the E233 and E231
YL,WHI,GRE,ORA,REB,BLU=(255,232,20),(250,250,252),(20,205,90),(255,150,40),(226,40,36),(40,120,235); CY,OG,GG=(0,190,225),(240,136,30),(0,160,80)
def lampsign(w,h,put,p=8,back=BK):
    """put draws on a small picture, one dot to a lamp; every lamp then becomes a round spot with a little glow"""
    a=np.zeros((h,w,3)); put(a); u=(np.arange(p)+.5)/p*2-1; d=np.clip((1.02-np.hypot(*np.meshgrid(u,u)))/.30,0,1); B=np.kron(a,np.ones((p,p,1))); g=np.kron(np.ones((h,w)),d)[...,None]; im=Image.fromarray(np.clip(B*(.34+.66*g)+np.array(back),0,255).astype('uint8'))
    return Image.fromarray(np.maximum(np.asarray(im),np.asarray(im.filter(ImageFilter.GaussianBlur(p*.8)))*.55).astype('uint8'))
def glyph(s,size,w=500,wide=1.):
    f=J(round(size*4),w); b=f.getbbox(s); q=Image.new('L',(b[2]-b[0],b[3]-b[1]),0); ImageDraw.Draw(q).text((-b[0],-b[1]),s,font=f,fill=255); return np.asarray(q.resize((max(1,round(q.width/4*wide)),max(1,round(q.height/4))),Image.BOX))/255
def dotstext(a,s,x,y,size,c,w=500,wide=1.,cut=.42):
    """letters about the point (x, y), lamps fully on or off"""
    g=glyph(s,size,w,wide)>cut; h_,w_=g.shape; x0,y0=round(x-w_/2),round(y-h_/2); assert x0>=0 and y0>=0 and x0+w_<=a.shape[1] and y0+h_<=a.shape[0],(s,x0,y0,g.shape); a[y0:y0+h_,x0:x0+w_][g]=c
def ledf(kind,to,en):
    def put(a):
        a[0:32,0:55]={'k':CY,'r':RD,'u':OG,'f':GG}[kind]
        if kind=='k': [dotstext(a,c,x,y,15,WHI,520,1.,.40) for c,x,y in(('各',11,8.5),('駅',28,8.5),('停',27,23.5),('車',44,23.5))]
        elif kind=='u': [dotstext(a,c,8+13*i,8.5,12.5,WHI,500,1.,.40) for i,c in enumerate('上野東京')]; [dotstext(a,c,14+13.5*i,24,12.5,WHI,500,1.,.40) for i,c in enumerate('ライン')]
        else: [dotstext(a,c,15.5+24*i,16,21,WHI,520,1.,.42) for i,c in enumerate('快速' if kind=='r' else '普通')]
        [dotstext(a,c,x,10.5,19 if len(to)==2 else 18,WHI,540,1.,.42) for c,x in zip(to,(71,113) if len(to)==2 else (70,92,114))]; dotstext(a,en,92,26.5,9.5,WHI,480,1.,.38)
    return lambda im: im.paste(lampsign(128,32,put,8,(5,7,7)).resize(im.size,Image.LANCZOS))
K_=[('k','大船','Ōfuna'),('k','蒲田','Kamata'),('r','大船','Ōfuna'),('k','大宮','Ōmiya'),('k','南浦和','Minami-Urawa'),('r','南浦和','Minami-Urawa'),('u','熱海','Atami'),('u','小田原','Odawara'),('f','平塚','Hiratsuka'),('u','宇都宮','Utsunomiya'),('u','高崎','Takasaki'),('f','籠原','Kagohara')]
grid('ledF',384,96,[ledf(*q) for q in K_])
def ledg(s):
    p_=80/len(s); return lambda im: im.paste(lampsign(96,29,lambda a:[dotstext(a,c,48+(i-(len(s)-1)/2)*p_,14.5,18 if len(s)==4 else 14,(255,64,20),540,1.,.42) for i,c in enumerate(s)],8,(9,15,15)).resize(im.size,Image.LANCZOS))
grid('ledG',288,87,[ledg('東海道線'),ledg('高崎線直通'),ledg('宇都宮線直通')])
def tok(im):
    """Tokaido line for Tokyo: the line name of the user's own sign, the terminus set beside it in the same lamps"""
    a=Image.new('RGB',(300,68),BK); s=Image.open(SG+'S12.png').convert('RGBA').resize((300,68),Image.LANCZOS); a.paste(s.crop((0,0,172,68)),(0,0),s.crop((0,0,172,68))); c=Image.new('RGB',(240,136),BK); text(c,60,32,'東　京',36,(246,160,30),600); c=c.resize((120,68),Image.LANCZOS); dots(c,4,.6); a.paste(c,(176,0)); im.paste(a.resize(im.size,Image.LANCZOS))
grid('ledS',300,68,[two(SK,('各駅','停車'),'大　船','Ōfuna'),two(SK,('各駅','停車'),'蒲　田','Kamata'),two(RD,('快速',),'大　船','Ōfuna'),two(SK,('各駅','停車'),'大　宮','Ōmiya'),two(SK,('各駅','停車'),'南浦和','Minami-Urawa'),two(RD,('快速',),'南浦和','Minami-Urawa')]+[got('S%d'%i) for i in range(6,18)]+[tok])
def runno(s,c):
    """train number in single rows of lamps, as on the two front photographs the user sent (1679C and 872M)"""
    F={'1':"010 110 010 010 010 010 010 010 111",'6':"01110 10001 10000 10000 11110 10001 10001 10001 01110",'7':"11111 10001 00001 00010 00010 00100 00100 00100 00100",'9':"01110 10001 10001 10001 01111 00001 00001 10001 01110",'8':"01110 10001 10001 10001 01110 10001 10001 10001 01110",'2':"01110 10001 00001 00001 00010 00100 01000 10000 11111",'C':"01110 10001 10000 10000 10000 10000 10000 10001 01110",'M':"10001 11011 10101 10101 10001 10001 10001 10001 10001"}
    def put(a):
        G=[np.array([[int(q) for q in r] for r in F[k].split()]) for k in s]; w=sum(g.shape[1]+2 for g in G)-2; x=(a.shape[1]-w+1)//2
        for g in G: a[4:13,x:x+g.shape[1]][g>0]=c; x+=g.shape[1]+2
    return lambda im: im.paste(lampsign(39,16,put,12).resize(im.size,Image.LANCZOS))
grid('run',116,48,[runno('1679C',WHI) if i==0 else runno('872M',(255,84,30)) if i==10 else got('R%d'%i) for i in range(11)])
# side signs of the N700S: rows of lamps, 128 x 38, after the picture the user sent and the photograph of car 5
def seatmark(a,x,y):
    """green reserved-seat mark: rounded square with a white edge and crossed belts"""
    for j in range(12):
        for i in range(12):
            e=min(i,j,11-i,11-j); k=min(i+j,11-i+j,i+11-j,22-i-j)
            if k<2: continue
            a[y+j,x+i]=WHI if e==0 or k==2 or i==j or i+j==11 else GRE
def ledn(name,no,to,cls):
    bg,fg={'のぞみ':(YL,(12,12,8)),'ひかり':(REB,WHI),'こだま':(BLU,WHI)}[name]
    def put(a):
        a[2:36,8:56]=bg; dotstext(a,name,32,12,16,fg,440,1.0,.36); dotstext(a,no,32,29,15,fg,460,1.,.40); x=[72,107] if len(to)==2 else [70,89.5,109]; [dotstext(a,c,q,12,17 if len(to)==2 else 16,WHI,520,1.,.38) for c,q in zip(to,x)]
        if cls==1: [dotstext(a,c,72+12*i,29,11.5,GRE,420,1.,.36) for i,c in enumerate('指定席')]; seatmark(a,103,23)
        elif cls==0: [dotstext(a,c,77+13*i,29,11.5,ORA,420,1.,.36) for i,c in enumerate('自由席')]
        else: [dotstext(a,c,68+11*i,29,11 if c!='ー' else 9,GRE,420,1.,.36) for i,c in enumerate('グリーン車')]
    return lambda im: im.paste(lampsign(128,38,put).resize(im.size,Image.LANCZOS))
grid('ledN',384,114,[ledn(a,b,c,k) for a,b,c in(('のぞみ','41','新大阪'),('のぞみ','3','博多'),('こだま','805','新大阪'),('のぞみ','64','東京'),('ひかり','640','東京'),('こだま','842','東京')) for k in range(3)])
def smalln(s,c): return lambda im: im.paste(lampsign(56,18,lambda a:[dotstext(a,q,28+(i-(len(s)-1)/2)*(54/max(3.4,len(s))),9,13 if len(s)<4 else 10.5,c,460,1.,.38) for i,q in enumerate(s)]).resize(im.size,Image.LANCZOS))
grid('ledR',168,54,[smalln('自由席',ORA),smalln('指定席',GRE),smalln('グリーン車',GRE)])
grid('noN',64,64,[got('B%d'%i,(236,237,236)) for i in range(1,17)])
# --- cut-outs: white letters on black, or dark letters on white; the viewer leaves the ground away
def wt(t,s,w=600,fit=None,a='mm'):
    def f(im): im.paste((0,0,0),(0,0,*im.size)); text(im,im.width/4 if a=='mm' else 2,im.height/4,t,s,(255,255,255),w,a,fit)
    return f
def dk(t,s,w=600,fit=None):
    def f(im): im.paste((255,255,255),(0,0,*im.size)); text(im,im.width/4,im.height/4,t,s,(20,22,24),w,'mm',fit)
    return f
def plate(n):
    def f(im): im.paste((76,79,79),(0,0,*im.size)); text(im,im.width/4,im.height/4-.5,str(n),34,(240,241,240),700,fit=im.width/2-7)
    return f
grid('noC',44,44,[plate(i) for i in range(1,16)])
K10=['クハE232-10%02d','モハE232-12%02d','モハE233-12%02d','モハE232-10%02d','モハE233-10%02d','サハE233-10%02d','モハE232-14%02d','モハE233-14%02d','サハE233-12%02d','クハE233-10%02d']
B10=['クハE232-3007','モハE232-3407','モハE233-3007','サロE232-3007','サロE233-3007','モハE232-3807','モハE233-3407','モハE232-3007','モハE233-3207','クハE233-3007','クハE232-3507','モハE232-3607','モハE233-3607','サハE233-3007','クハE233-3507']
C10=['クハE230-8042','モハE230-3542','モハE231-1542','サロE230-1042','サロE231-1042','サハE231-1125','サハE231-1124','モハE230-1501','モハE231-3501','クハE231-8501','クハE230-6044','モハE230-1085','モハE231-1085','サハE231-3044','クハE231-8044']
S16=['743-1','747-1','746-501','745-1','745-301','746-1','747-401','735-1','736-1','737-1','746-701','745-601','745-501','746-201','747-501','744-1']
grid('ser',220,30,[dk(s,21.5,500,212) for s in [k%28 for k in K10]+B10+C10+S16]); grid('set',96,42,[wt(t,29,500,90) for t in('128','E-07','E-57','K-01','S-16')])
def jr(im,wh=(255,255,255),bg=(0,0,0)):
    im.paste(bg,(0,0,*im.size)); g=ImageDraw.Draw(im); w,h=im.size; t=int(h*.17); X=lambda a:a*w
    g.line([(X(.42),h*.10),(X(.42),h*.62)],fill=wh,width=t); g.arc([X(.10),h*.30,X(.42)+t/2,h*.93],0,180,fill=wh,width=t); g.line([(X(.08),h*.86),(X(.26),h*.86)],fill=wh,width=t)
    g.line([(X(.42),h*.10+t/2-1),(X(.80),h*.10+t/2-1)],fill=wh,width=t); g.arc([X(.60),h*.10,X(.95),h*.60],-92,92,fill=wh,width=t); g.line([(X(.56),h*.60-t/2),(X(.80),h*.60-t/2)],fill=wh,width=t); g.line([(X(.66),h*.56),(X(.93),h*.94)],fill=wh,width=t)
grid('jr',108,66,[jr]); y=Y[0]
def put(name,w,h,fn,x):
    im=Image.new('RGB',(2*w,2*h)); fn(im); lay(im.resize((w,h),Image.LANCZOS),x,put.y); at[name]=[x/W,put.y/H,w/W,h/H]
    if put.y+h>H or x+w>W: print('!! outside',name,x,put.y,w,h)
put.y=y+2; put('ejrc',470,44,got('E',(0,0,0)),4)
def nosmoke(im):
    im.paste((236,237,236),(0,0,*im.size)); g=ImageDraw.Draw(im); w=im.width; g.rounded_rectangle([w*.2,w*.46,w*.72,w*.56],2,fill=(40,42,44)); g.arc([w*.55,w*.2,w*.75,w*.42],90,300,fill=(40,42,44),width=4); g.ellipse([3,3,w-4,w-4],outline=(176,24,34),width=8); g.line([(w*.17,w*.17),(w*.83,w*.83)],fill=(176,24,34),width=8)
put('nosm',42,42,nosmoke,490)
def logo(im):
    """gold emblem of the N700S, traced from a photograph of the side brought to a front view (px: metres along the car, height)"""
    W_,H_=im.size; k=3; im.paste((255,255,255),(0,0,W_,H_)); X=lambda x:(x-.495)/.86*W_; Z=lambda z:(2.99-z)/.83*H_
    P=[(1.236,2.800),(1.258,2.855),(1.277,2.905),(1.283,2.940),(1.262,2.954),(1.222,2.932),(1.172,2.878),(1.105,2.765),(1.035,2.625),(.970,2.485),(.915,2.365),(.855,2.270),(.785,2.215),(.722,2.198),(.663,2.228),(.628,2.290),(.611,2.352),(.625,2.408),(.670,2.446),(.735,2.466),(.800,2.475),(.876,2.478)]; w=[.003,.010,.013,.013,.013,.013,.0145,.016,.0175,.018,.017,.0145,.0125,.012,.0115,.011,.0105,.010,.008,.006,.004,.0008]; P=np.array(P)
    def sweep(dx,dz,s,at=0.):
        q=Image.new('L',(W_,H_),0); g=ImageDraw.Draw(q)
        for i in range(len(P)-1):
            a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
            for u in np.linspace(0,1,40): x=.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3); r=(w[i]+(w[i+1]-w[i])*u)*s; cx,cz=X(x[0]+dx+at*r),Z(x[1]+dz); rx,rz=r/.86*W_,r/.86*W_; g.ellipse([cx-rx,cz-rz,cx+rx,cz+rz],fill=255)
        return q
    def word(s,x0,x1,z0,z1,sh,wt,rise=0.):
        """the word stretched into its box and leaned over"""
        f=J(200,wt); b=f.getbbox(s); q=Image.new('L',(b[2]-b[0],b[3]-b[1]),0); ImageDraw.Draw(q).text((-b[0],-b[1]),s,font=f,fill=255); h=round(Z(z0)-Z(z1)); n=round(X(x1)-X(x0)-sh*h); q=q.resize((n,h),Image.LANCZOS); o=Image.new('L',(W_,H_),0); o.paste(q,(round(X(x0)),round(Z(z1)))); y0=Z(z0); return o.transform((W_,H_),Image.AFFINE,(1,sh,-sh*y0,rise,1,-rise*X(x0)),Image.BICUBIC)
    T=Image.fromarray(np.maximum(np.asarray(word('N700',.535,.978,2.552,2.772,.42,800)),np.asarray(word('upreme',1.000,1.315,2.368,2.505,.42,800,-.02)))); S_=sweep(0,0,1)
    def ink(m,c): im.paste(c,(0,0),m) if isinstance(c,Image.Image) else im.paste(c,(0,0,W_,H_),m)
    from PIL import ImageChops as IC
    sh=lambda m,a,b:IC.offset(m,a,b); d=max(2,round(W_*.0042))
    for m in(T,S_): ink(sh(m,d,round(d*1.2)).filter(ImageFilter.GaussianBlur(1.2)),(38,36,34))
    y=np.linspace(2.99,2.16,H_)[:,None]; f=lambda z0,z1:np.clip((y-z0)/(z1-z0),0,1)
    v=f(2.55,2.77); g=.62+.30*np.exp(-((v-.40)/.10)**2)+.16*np.exp(-((v-.72)/.12)**2)-.18*np.exp(-((v-.27)/.10)**2); lo=(y<2.53); v2=f(2.37,2.50); g=np.where(lo,.66+.26*np.exp(-((v2-.55)/.16)**2)-.12*v2,g); G=np.clip(np.stack([236*g,216*g,160*g],2),0,255)*np.ones((1,W_,1)); ink(T,Image.fromarray(G.astype('uint8')))
    ink(S_,(52,42,36)); u=np.clip((y-2.2)/.75,0,1); g=.74+.20*np.sin(u*9.0+.8); G=np.clip(np.stack([230*g,206*g,150*g],2),0,255)*np.ones((1,W_,1)); ink(sweep(-.0035,.0035,.70),Image.fromarray(G.astype('uint8')))
def slant(fn,k=.22):
    def f(im): t=Image.new('RGB',im.size,(255,255,255)); fn(t); w,h=im.size; im.paste(t.transform(t.size,Image.AFFINE,(1,k,-k*h*.55,0,1,0),Image.BICUBIC,fillcolor=(255,255,255)))
    return f
def clover(im):
    im.paste((255,255,255),(0,0,*im.size)); g=ImageDraw.Draw(im); w,h=im.size; c=(22,150,62)
    for dx,dy in((-1,-1),(1,-1),(1,1),(-1,1)): x,y=w/2+dx*w*.23,h/2+dy*h*.23; g.ellipse([x-w*.235,y-h*.235,x+w*.235,y+h*.235],fill=c)
    g.rectangle([w*.3,h*.3,w*.7,h*.7],fill=c); g.line([(w*.12,h*.1),(w*.88,h*.9)],fill=(250,250,250),width=4); g.line([(w*.88,h*.1),(w*.12,h*.9)],fill=(250,250,250),width=4); g.rectangle([w*.47,h*.86,w*.53,h],fill=c)
y_=put.y; put.y=H-306; put('n7s',620,299,logo,1012); put('jrc',108,66,lambda im:jr(im,(238,92,34),(255,255,255)),1700); put.y=y_
put('clov',56,76,clover,780)
def stick(im): im.paste((236,240,238),(0,0,*im.size)); g=ImageDraw.Draw(im); g.ellipse([18,10,62,54],outline=(200,30,36),width=5); g.rectangle([34,22,46,48],fill=(40,60,70)); text(im,20,38,'ドアにご注意',5.6,(30,40,44),700); text(im,20,47,'Watch your hand',3.9,(30,40,44),600,fit=36)
put('stick',40,52,stick,850)
def btn(im): im.paste((150,152,152),(0,0,*im.size)); g=ImageDraw.Draw(im); g.rounded_rectangle([3,3,im.width-4,im.height-4],12,fill=(118,120,121),outline=(196,198,198),width=3); g.ellipse([11,20,45,54],fill=(214,92,34)); g.ellipse([19,28,37,46],fill=(246,150,70)); text(im,14,36,'ドア',7.5,(245,245,245),700); text(im,14,46,'OPEN',5,(245,245,245),700)
put('btn',28,56,btn,900)
def vvvf(im): im.paste((222,224,222),(0,0,*im.size)); text(im,24,8,'VVVF',10.5,(30,32,34),700)
put('vvvf',48,16,vvvf,940)
def siv(im): im.paste((222,224,222),(0,0,*im.size)); text(im,24,10,'SIV',13,(30,32,34),700)
put('siv',48,20,siv,1822)
def cpu(im): im.paste((214,214,208),(0,0,*im.size)); text(im,66,9.5,'コンプレッサユニット',11,(30,32,34),700,fit=124)
put('cpu',132,19,cpu,1876)
def kik(im): im.paste((244,206,20),(0,0,*im.size)); g=ImageDraw.Draw(im); g.rectangle([1,1,im.width-2,im.height-2],outline=(30,28,20),width=2); text(im,34,10,'危険',12,(28,26,20),700); [g.polygon([(20,y),(30,y-10),(40,y),(30,y+10)],outline=(28,26,20),width=3) for y in(34,58)]; [g.line([(46,y),(108,y)],fill=(28,26,20),width=3) for y in(30,40,54,64)]
put('kik',56,38,kik,1638)
print('rows used to',Y[0],'of',H); sheet.save(D+'fleet_col.jpg',quality=93,subsampling=0)
gy,gx=np.gradient(hgt); 
n=np.stack([-gx,gy,np.ones_like(gx)],2); n/=np.linalg.norm(n,axis=2,keepdims=True); Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(D+'fleet_nrm.jpg',quality=92,subsampling=0)
json.dump(dict(at=at,cell=CELL),open(D+'fleet_atlas.json','w')); print({k:os.path.getsize(D+k)//1000 for k in('fleet_col.jpg','fleet_nrm.jpg')})
