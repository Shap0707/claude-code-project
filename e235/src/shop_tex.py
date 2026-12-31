"""texture sheet of the shops under the viaduct -> web2/route/shop_col.jpg (4096 x 2048: left half tiling materials, right half signs), shop_nrm.jpg (left half only), src/shop_atlas.json
All wording is generic (kinds of food and drink); there are no real shop names, brands or advertisements."""
import numpy as np,os,json,math,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F=R+'/fonts/'; OUT=R+'/'+(sys.argv[1] if len(sys.argv)>1 else 'web2')+'/route/'; rng=np.random.default_rng(11)
# ================= tiling materials =================
def noise(n,cells,seed,oct=4,ax=(1,1)):
    """periodic value noise, 0..1"""
    r=np.random.default_rng(seed); o=np.zeros((n,n)); a=1.; s=0
    for k in range(oct):
        cx,cy=max(1,int(cells*ax[0]*2**k)),max(1,int(cells*ax[1]*2**k))
        if cx>n or cy>n: break
        g=r.random((cy,cx)).astype(np.float32); g=np.pad(g,((2,3),(2,3)),'wrap'); y=(np.arange(n)+.5)/n*cy-.5+2; x=(np.arange(n)+.5)/n*cx-.5+2; yi,xi=np.floor(y).astype(int),np.floor(x).astype(int); fy,fx=(y-yi)[:,None],(x-xi)[None]; fy=fy*fy*(3-2*fy); fx=fx*fx*(3-2*fx)
        v=(g[yi][:,xi]*(1-fx)+g[yi][:,xi+1]*fx)*(1-fy)+(g[yi+1][:,xi]*(1-fx)+g[yi+1][:,xi+1]*fx)*fy; o+=a*v; s+=a; a*=.5
    return o/s
def bond(n,W,H,cols,rows,shift,joint):
    """running pattern: per pixel the number of the block, and how deep it lies inside the block (m)"""
    x=(np.arange(n)+.5)/n*W; z=(np.arange(n)+.5)/n*H; ch=H/rows; r=np.floor(z/ch).astype(int); fz=z-r*ch; ID=np.zeros((n,n),int); D=np.zeros((n,n))
    for k in range(rows):
        m=np.where(r==k)[0]; c=cols(k); w=W/c; u=(x+shift(k)*w)%W; i=np.floor(u/w).astype(int); fx=u-i*w; dx=np.minimum(fx,w-fx); ID[m]=k*1000+i; dz=np.minimum(fz[m],ch-fz[m]); D[m]=np.minimum(dx[None],dz[:,None])-joint/2
    return ID,D
def pick(ID,seed,k=1): r=np.random.default_rng(seed).random((60000,k)); return r[ID%60000]
def nrm(h,W):
    """height (m) -> tangent space normal, v upwards"""
    n=h.shape[0]; s=n/W/2; dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s; l=np.sqrt(dx*dx+dy*dy+1); return np.stack([-dx/l,dy/l*1.,1/l],-1)
mix=lambda a,b,t:a*(1-t)+b*t
def rgb(*c): return np.array(c,float)
TILE={}; cell=[]
def tile(name,x,y,n,W,col,h,rough,metal=0):
    """n: pixels of the content, W: metres it covers; stored bottom-up in metres, so flip on paste"""
    cell.append((name,x,y,n,np.clip(col,0,255),nrm(h,W))); TILE[name]=dict(W=W,x=x,y=y,n=n,rough=rough,metal=metal,avg=[float(v) for v in ((np.clip(col,0,255)/255)**2.2).mean((0,1))])
Gt=16
def brick(name,x,y,n,seed,base,soot,paint=None):
    W=2.04; ID,D=bond(n,W,W,lambda k:18 if k%2 else 9,28,lambda k:.25 if k%2 else (0 if k%4 else .5),.009); p=pick(ID,seed,4); e=np.clip(D/.006,0,1); nz=noise(n,24,seed+1,5); big=noise(n,3,seed+2,4)
    c=base[None,None]*(.72+.5*p[...,:1])*np.where(p[...,1:2]>.86,.62,1)*(1+(p[...,2:3]-.5)*rgb(.10,-.10,-.16)); c=c*(.80+.42*nz[...,None]); mo=rgb(142,130,116)*(.80+.35*nz[...,None]); c=mix(mo,c,e[...,None]); g=np.clip((big-.38)*2.2,0,1)[...,None]*soot; c=mix(c,rgb(52,46,42),g); lime=np.clip((noise(n,5,seed+5,4,(3,.6))-.66)*4,0,1)[...,None]*.35; c=mix(c,rgb(196,186,172),lime)
    if paint is not None: k=np.clip((noise(n,9,seed+7,5)-.30)*9,0,1)[...,None]; c=mix(c,paint[None,None]*(.86+.22*nz[...,None]),k)
    h=e*.006+np.where(D>0,(p[...,3]-.5)*.0022,0)+nz*.0016; tile(name,x,y,n,W,c,h,.9)
brick('brick',0,0,1024,21,rgb(126,68,54),.80)
n=512
# granite blocks
ID,D=bond(n,2.04,2.04,lambda k:4,6,lambda k:.5*(k%2),.012); p=pick(ID,3,2); sp=noise(n,90,4,2); e=np.clip(D/.010,0,1); c=rgb(150,146,138)*(.80+.28*p[...,:1])*(.72+.52*sp[...,None])*(1-.30*np.clip(noise(n,3,5)-.45,0,1)[...,None]*2); c=mix(rgb(92,88,82),c,e[...,None]); tile('stone',1024,0,n,2.04,c,e*.012+sp*.004+noise(n,10,6)*.006,.88)
# concrete with board marks and tie holes
b=np.floor(np.arange(n)/n*12).astype(int); st=noise(n,4,8,5,(4,.5)); c=rgb(158,155,148)*(.90+.10*np.random.default_rng(1).random(12)[b][:,None,None])*(.84+.30*noise(n,14,9,5)[...,None])*(1-.42*np.clip(st-.5,0,1)[...,None]*1.6); h=noise(n,20,10,5)*.003; k=np.minimum((np.arange(n)/n*12)%1,1-(np.arange(n)/n*12)%1); h=h+np.clip(k*30,0,1)[:,None]*.0015
yy,xx=np.mgrid[0:n,0:n];
for cx in(.25,.75):
    for cy in(.25,.75): d=np.hypot(xx/n-cx,yy/n-cy)*2.04; m=np.clip((.018-d)/.004,0,1); c=mix(c,rgb(70,68,64),m[...,None]); h=h-m*.012
tile('conc',1536,0,n,2.04,c,h,.92)
# plaster, painted often, dirty towards patches
big=noise(n,3,12,5); f=noise(n,40,13,4); cr=np.abs(noise(n,5,14,5)-.5); c=rgb(214,208,194)*(.88+.18*f[...,None])*(1-.36*np.clip(big-.48,0,1)[...,None]*2); m=np.clip((.006-cr)/.004,0,1)*np.clip((noise(n,3,15)-.5)*6,0,1); c=mix(c,rgb(110,102,92),m[...,None]*.7); tile('plaster',1024,512,n,2.04,c,f*.0025-m*.004,.9)
# asphalt
a=np.random.default_rng(5).random((n,n)); a=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))).astype(float)/255; a=np.clip((a-.5)*2.6+.5,0,1); c=rgb(74,74,75)*(.62+.80*a[...,None])*(.86+.28*noise(n,3,16,4)[...,None]); tile('asphalt',1536,512,n,2.04,c,a*.006,.94)
def planks(name,x,y,seed,base,N,W=2.04,gap=.004,dirt=.35):
    i=np.floor(np.arange(n)/n*N).astype(int); f=(np.arange(n)/n*N)%1*W/N; d=np.minimum(f,W/N-f)-gap/2; r=np.random.default_rng(seed); t=r.random((N,3)); g=noise(n,34,seed+1,4,(3,.12)); fine=noise(n,120,seed+2,2,(2,.05)); wav=noise(n,6,seed+3,3,(2,.5)); ring=.5+.5*np.sin((xx/n*W*140)+wav*16+t[i][None,:,0]*40)
    c=base*(.72+.52*t[i][None,:,:1])*(.78+.26*g[...,None]+.20*fine[...,None]+.08*ring[...,None]); e=np.clip(d/.003,0,1)[None,:]; c=mix(rgb(20,16,13),c,np.broadcast_to(e,(n,n))[...,None]); c=c*(1-dirt*np.clip(noise(n,3,seed+4,4)-.45,0,1)[...,None]*2); tile(name,x,y,n,W,c,np.broadcast_to(e,(n,n))*.005+fine*.0012+ring*.0004,.72)
planks('woodd',0,1024,31,rgb(74,50,36),14); planks('woodl',512,1024,41,rgb(188,146,98),12,dirt=.22)
g=noise(n,30,51,4,(.10,3)); fi=noise(n,110,52,2,(.05,2)); wv=noise(n,5,53,3,(.5,2)); c=rgb(158,110,68)*(.74+.30*g[...,None]+.22*fi[...,None]+.08*(.5+.5*np.sin(yy/n*220+wv*18))[...,None]); tile('grain',1024,1024,n,1.02,c,fi*.0008,.55)
# white wall tile
ID,D=bond(n,2.0,2.0,lambda k:20,20,lambda k:0,.004); p=pick(ID,6,2); e=np.clip(D/.004,0,1); c=mix(rgb(150,146,136),rgb(232,232,226)*(.93+.08*p[...,:1]),e[...,None]); c=c*(1-.20*np.clip(noise(n,4,61,4)-.5,0,1)[...,None]*2); tile('wtile',1536,1024,n,2.0,c,e*.003+(p[...,1]-.5)*.0006,.18)
# pavement blocks, worn, with stains and chewing gum
ID,D=bond(n,2.4,2.4,lambda k:12,24,lambda k:.5*(k%2),.005); p=pick(ID,7,2); e=np.clip(D/.004,0,1); a=noise(n,130,71,2); c=np.where(p[...,:1]>.80,rgb(134,122,112),np.where(p[...,:1]>.55,rgb(150,146,140),rgb(162,158,150)))*(.88+.18*p[...,1:2])*(.80+.38*a[...,None]); c=mix(rgb(88,84,78),c,e[...,None]); c=c*(1-.34*np.clip(noise(n,3,72,5)-.46,0,1)[...,None]*2); r=np.random.default_rng(8)
for _ in range(46): q=np.hypot((xx-r.random()*n+n/2)%n-n/2,(yy-r.random()*n+n/2)%n-n/2); c=mix(c,rgb(62,60,58),(np.clip((r.uniform(2.,4.4)-q)/1.2,0,1)*.7)[...,None])
tile('pave',0,1536,n,2.4,c,e*.003+a*.0012,.88)
# dark floor tile
ID,D=bond(n,1.8,1.8,lambda k:6,6,lambda k:0,.006); p=pick(ID,9,2); e=np.clip(D/.004,0,1); a=noise(n,50,81,4); c=mix(rgb(96,92,86),rgb(78,72,66)*(.80+.36*p[...,:1])*(.72+.52*a[...,None]),e[...,None]); tile('floor',512,1536,n,1.8,c,e*.002+a*.0008,.42)
# corrugated sheet: ribs run up, paint gone at the laps, rust runs down
ph=xx/n*2.04/.068*2*np.pi; ph=np.round(2.04/.068)*xx/n*2*np.pi; ru=noise(n,7,91,5,(3,.7)); c=rgb(150,146,136)*(.84+.18*noise(n,30,92,3)[...,None]); k=np.clip((ru-.52)*6,0,1)[...,None]; c=mix(c,mix(rgb(112,62,34),rgb(76,44,30),noise(n,40,93,3)[...,None]),k); c=c*(.86+.16*np.sin(ph))[...,None]; tile('corr',1024,1536,n,2.04,c,.5*(1+np.sin(ph))*.018,.7,.2)
# paint on metal: nearly white, faint grime, chips
a=noise(n,60,101,3); b=noise(n,4,102,5,(3,.6)); c=rgb(238,237,232)*(.95+.06*a[...,None])*(1-.26*np.clip(b-.52,0,1)[...,None]*2); ch=np.clip((noise(n,26,103,4)-.78)*12,0,1); c=mix(c,rgb(150,112,84),ch[...,None]*.55); tile('paint',1536,1536,n,2.04,c,a*.0008,.6)
T=np.zeros((2048,2048,3),np.uint8); NN=np.zeros((2048,2048,3),np.uint8)
for name,x,y,n_,c,m in cell:
    s=n_-2*Gt; c=np.asarray(Image.fromarray(c.astype(np.uint8)).resize((s,s),1)); m=np.stack([np.asarray(Image.fromarray(((m[...,i]*.5+.5)*255).astype(np.uint8)).resize((s,s),1)) for i in range(3)],-1); T[y:y+n_,x:x+n_]=np.pad(c,((Gt,Gt),(Gt,Gt),(0,0)),'wrap')[::-1]; NN[y:y+n_,x:x+n_]=np.pad(m,((Gt,Gt),(Gt,Gt),(0,0)),'wrap')[::-1]
# u,v of a tile: u0+(m/W)*du, v up
for k,t in TILE.items(): s=t['n']-2*Gt; t['uv']=[(t['x']+Gt)/4096,1-(t['y']+t['n']-Gt)/2048,s/4096,s/2048]
# ================= signs =================
Q=2; A=Image.new('RGB',(2048*Q,2048*Q),(128,128,128)); D=ImageDraw.Draw(A); at={}
def font(n,s,w=None):
    f=ImageFont.truetype(F+n+'.ttf',int(s*Q))
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
YU,DE,KA,SH,RE,YM='yuji-syuku','dela-gothic-one','kaisei-decol','shippori-mincho-b1','reggae-one','yusei-magic'; GO=lambda s,w=800:font('NotoSansJP',s,w); EN=lambda s,w=700:font('Arimo',s,w)
class Box:
    """a sign being drawn: coordinates in final pixels from its own top left corner"""
    def __init__(s,k,x,y,w,h,bg): s.x,s.y,s.w,s.h=x,y,w,h; at[k]=[(x+1.)/4096+.5,1-(y+h-1.)/2048,(w-2.)/4096,(h-2.)/2048,w/h]; s.r(0,0,w,h,bg)
    def p(s,x,y): return ((s.x+x)*Q,(s.y+y)*Q)
    def r(s,a,b,c,d,f,o=None,wd=0,rad=0):
        q=[*s.p(a,b),*s.p(c,d)]; q=[q[0],q[1],q[2]-1,q[3]-1]
        D.rounded_rectangle(q,rad*Q,fill=f,outline=o,width=int(wd*Q)) if rad else D.rectangle(q,fill=f,outline=o,width=int(wd*Q))
    def e(s,cx,cy,rx,ry,f,o=None,wd=0): D.ellipse([*s.p(cx-rx,cy-ry),*s.p(cx+rx,cy+ry)],fill=f,outline=o,width=int(wd*Q))
    def l(s,pts,f,wd): D.line([s.p(*q) for q in pts],fill=f,width=int(wd*Q),joint='curve')
    def g(s,pts,f): D.polygon([s.p(*q) for q in pts],fill=f)
    def t(s,cx,cy,x,fn,size,f,fit=None,an='mm',st=0,sf=None,w=None):
        ft=font(fn,size,w) if isinstance(fn,str) else fn(size); L=D.textlength(x,font=ft)
        if fit and L>fit*Q: size*=fit*Q/L; ft=font(fn,size,w) if isinstance(fn,str) else fn(size)
        D.text(s.p(cx,cy),x,font=ft,fill=f,anchor=an,stroke_width=int(st*Q),stroke_fill=sf)
    def v(s,cx,y0,y1,x,fn,size,f,st=0,sf=None):
        """upright column of characters"""
        n=len(x); step=(y1-y0)/n; size=min(size,step*1.02)
        for i,ch in enumerate(x):
            if ch in 'ー-':                                    # the long-vowel bar stands upright in a column
                w=size*.10; D.rounded_rectangle([*s.p(cx-w/2,y0+step*(i+.16)),*s.p(cx+w/2,y0+step*(i+.84))],int(w*Q/2),fill=f)
            else: s.t(cx+(size*.10 if ch in 'っゃゅょッャュョ' else 0),y0+step*(i+.5),ch,fn,size,f,st=st,sf=sf)
    def grime(s,k=.12,seed=0):
        im=A.crop((s.x*Q,s.y*Q,(s.x+s.w)*Q,(s.y+s.h)*Q)); m=noise(256,3,seed+900,5); m=np.asarray(Image.fromarray((m*255).astype('uint8')).resize(im.size,3)).astype(float)/255; a=np.asarray(im).astype(float)*(1-k*np.clip(m-.35,0,1)[...,None]*2.2); A.paste(Image.fromarray(a.astype('uint8')),(s.x*Q,s.y*Q))
WH,BK,RD,NV,CR=(246,243,234),(24,20,18),(176,28,26),(26,38,74),(240,226,192)
# --- wide fascia signs 640 x 128
def fascia(k,x,y,bg,txt,fn,col,sub='',sc=(255,255,255),dec=None,size=86,fit=560):
    b=Box(k,x,y,640,128,bg);
    if dec: dec(b)
    b.t(320,54 if sub else 64,txt,fn,size,col,fit=fit)
    if sub: b.t(320,112,sub,lambda s:GO(s,600),17,sc,fit=560)
    b.grime(.10,len(at)); return b
fascia('f_yaki',0,0,(38,24,18),'炭火 やきとり',YU,(250,232,196),'もつ煮込み ・ 生ビール ・ 日本酒',(232,196,130),lambda b:(b.r(6,6,634,122,None,(168,120,66),3),b.e(52,64,30,30,RD),b.t(52,64,'串',YU,40,(255,246,230)),b.e(588,64,30,30,RD),b.t(588,64,'焼',YU,40,(255,246,230))),80,430)
fascia('f_soba',640,0,(250,246,232),'そば・うどん',RE,(170,24,20),'かき揚げ ・ 天ぷら ・ いなり寿司',(40,34,30),lambda b:(b.r(0,0,96,128,(178,30,26)),b.v(48,8,120,'立喰処',YU,38,(255,250,236)),b.r(544,0,640,128,(178,30,26)),b.v(592,8,120,'自家製',YU,38,(255,250,236))),74,420)
fascia('f_saka',0,128,(28,24,22),'大衆酒場',YU,(248,240,222),'',None,lambda b:(b.r(0,0,640,8,(150,104,58)),b.r(0,120,640,128,(150,104,58))),104)
fascia('f_bar',640,128,(20,44,46),'BAR  洋酒',KA,(236,196,118),'WHISKY  WINE  COCKTAIL',(206,214,206),lambda b:b.r(10,10,630,118,None,(200,160,90),2),70)
fascia('f_kissa',0,256,(34,74,54),'珈琲と軽食',KA,(250,244,226),'モーニング ・ ナポリタン ・ クリームソーダ',(226,232,214),lambda b:b.r(8,8,632,120,None,(222,200,140),2,10),80)
fascia('f_chuka',640,256,(196,26,22),'中華そば',DE,(255,220,60),'餃子 ・ 炒飯 ・ 麺飯定食',(255,255,255),lambda b:[b.l([(x+q[0]*9,y+q[1]*9) for q in((0,0),(2,0),(2,2),(1,2),(1,1))],(255,214,80),2.4) for y in(8,102) for x in [*range(12,110,30),*range(510,640,30)]],72)
fascia('f_kaisen',0,384,(22,52,104),'海鮮 ・ 地酒',YU,(255,255,255),'活貝 ・ 刺身 ・ 焼き魚',(214,232,250),lambda b:[b.l([(x+i*4,118-8*abs(math.sin(i*.39))) for i in range(9)],(120,170,220),2.4) for x in range(0,640,33)],82)
fascia('f_curry',640,384,(250,196,24),'カレーと定食',DE,(120,34,20),'ごはん大盛り無料 ・ お持ち帰りできます',(60,30,20),None,72)
fascia('f_kutsu',0,512,(236,234,226),'靴修理 ・ 合鍵',DE,(28,60,120),'かかと 靴底 その場で直します',(60,60,64),None,64)
fascia('f_hana',640,512,(246,240,236),'花',YU,(180,60,90),'花束 ・ 鉢植え ・ お供え',(70,110,70),lambda b:[b.e(60+i*150+(300 if i>1 else 0)*0,40,10,10,(230,140,160)) for i in range(0)],96)
# --- upright signs 96 x 384
def upr(k,x,y,bg,txt,fn,col,edge=None,size=70,top=None):
    b=Box(k,x,y,96,384,bg)
    if edge: b.r(4,4,92,380,None,edge,3)
    if top: b.e(48,46,32,32,None,col,3); b.t(48,46,top,fn,38,col); b.v(48,88,374,txt,fn,size,col)
    else: b.v(48,14,370,txt,fn,size,col)
    b.grime(.08,len(at))
for i,(k,*v) in enumerate([('u_yaki',WH,'やきとり',YU,BK,None,72,'鳥'),('u_biru',(250,204,40),'生ビール',DE,(150,24,18),None,70),('u_saka',WH,'大衆酒場',YU,BK,BK,76),('u_jizake',(30,30,34),'地酒処',YU,(248,240,222),(170,130,80),78),('u_motsu',RD,'もつ焼',YU,(255,250,238),(255,250,238),76),('u_kushi',WH,'串揚げ',RE,RD,RD,76),('u_bar',(18,40,42),'洋酒酒場',KA,(238,198,120),(200,160,90),64),('u_kissa',(240,232,208),'珈琲喫茶',KA,(60,36,24),(110,70,44),66),('u_sushi',(24,48,96),'海鮮丼',YU,(255,255,255),(255,255,255),76),('u_soba',WH,'蕎麦',YU,BK,None,86),('u_niku',(150,20,18),'ホルモン',DE,(255,226,90),None,66),('u_ramen',(255,214,40),'ラーメン',DE,(190,24,20),(190,24,20),66),('u_oden',(236,222,186),'おでん',YU,(110,30,20),None,80),('u_pub',(196,192,180),'立呑み',RE,(30,30,34),(30,30,34),76)]): upr(k,i*96,640,*v)
# --- noren 384 x 128 (cut into strips by the model)
nx=[(1344,640),(1696,640),(1344,736),(1696,736),(1344,832),(1696,832),(1344,928),(1696,928)]
def noren2(k,p,bg,txt,col,size=66):
    x,y=p; b=Box(k,x,y,352,96,bg); w=noise(256,70,len(at)+40,2); w=np.asarray(Image.fromarray((w*255).astype('uint8')).resize((352*Q,96*Q),3)).astype(float)/255; im=np.asarray(A.crop((x*Q,y*Q,(x+352)*Q,(y+96)*Q))).astype(float); A.paste(Image.fromarray(np.clip(im*(.88+.24*w[...,None]),0,255).astype('uint8')),(x*Q,y*Q))
    for i,ch in enumerate(txt): b.t(352*(i+.5)/len(txt),50,ch,YU,size,col)
for p,v in zip(nx,[('n_soba',(186,34,28),'そば処',(250,244,230)),('n_yaki',(92,46,30),'やきとり',(248,236,210)),('n_sake',(28,40,78),'地酒',(246,244,236)),('n_ramen',(200,30,24),'らーめん',(255,250,240)),('n_sushi',(240,236,222),'海鮮',(30,52,110)),('n_meshi',(44,84,62),'めし',(246,244,230)),('n_ten',(232,226,206),'天ぷら',(120,36,24)),('n_kon',(24,34,60),'串もつ',(226,232,240))]): noren2(v[0],p,*v[1:])
# --- lanterns, unrolled 256 x 160: words on two sides
def lant(k,x,y,bg,txt,col,fn=YU,band=BK):
    b=Box(k,x,y,256,160,bg); size=min(62,128/len(txt))
    for cx in(64,192): b.v(cx,12,148,txt,fn,size,col)
    for i in range(1,20): b.l([(0,i*8),(256,i*8)],tuple(int(c*.86) for c in bg),.8)
    b.r(0,0,256,5,band); b.r(0,155,256,160,band)
for i,v in enumerate([('l_yaki',(206,38,28),'やきとり',BK),('l_motsu',(206,38,28),'もつ焼',BK),('l_sake',(206,38,28),'酒',BK),('l_oden',(206,38,28),'おでん',BK),('l_jizake',(246,234,204),'地酒',BK),('l_kaisen',(246,234,204),'海鮮',(170,28,24)),('l_horu',(206,38,28),'ホルモン',BK),('l_plain',(248,238,212),'一二三',(60,46,40))]): lant(v[0],(i%8)*256,1024,*v[1:3],v[3])
# --- banners 80 x 256
def nobori(k,x,y,bg,txt,fn,col): b=Box(k,x,y,80,256,bg); b.v(40,10,246,txt,fn,58,col,st=2,sf=tuple(int(c*.5) for c in bg) if sum(col)>500 else (255,255,255))
for i,v in enumerate([('b_nama',(214,30,24),'生ビール',DE,(255,240,120)),('b_eigyo',(30,96,60),'営業中',DE,(255,255,255)),('b_soba',(24,46,110),'手打そば',YU,(255,255,255)),('b_lunch',(244,150,30),'ランチ',DE,(255,255,255)),('b_gyoza',(250,206,40),'餃子',DE,(190,24,20)),('b_kaki',(28,92,150),'牡蠣',YU,(255,255,255))]): nobori(v[0],i*80,1184,*v[1:])
# --- paper strips with dishes and prices 480 x 128
MN=['枝豆 三八〇','冷奴 三五〇','もつ煮 五二〇','焼鳥 一八〇','厚揚げ 四二〇','玉子焼き 五〇〇','ポテサラ 四五〇','漬物 三〇〇','アジフライ 五八〇','刺身 八八〇','唐揚げ 五五〇','串揚げ 一五〇','おでん 二〇〇','餃子 四八〇','〆そば 四〇〇','レモンサワー 四二〇']
def strips(k,x,y,w,h,n,cols,seed):
    b=Box(k,x,y,w,h,(196,172,132)); r=np.random.default_rng(seed); s=w/n
    for i in range(n): c=cols[r.integers(len(cols))]; o=r.uniform(0,4); b.r(i*s+2,2+o,(i+1)*s-2,h-4+o*.4,c); b.v(i*s+s/2,8+o,h-10,MN[(i+seed*5)%16].replace(' ',''),YU,s*.62,(150,22,18) if r.random()<.3 else BK)
strips('m_tan1',480,1184,480,128,16,[(250,246,230),(255,250,238),(250,232,150)],1); strips('m_tan2',480,1312,480,128,16,[(255,250,238),(250,236,170)],2)
# --- chalk boards 160 x 224
def chalk(k,x,y,ttl,rows,seed):
    b=Box(k,x,y,160,224,(92,62,40)); b.r(7,7,153,217,(30,40,36)); r=np.random.default_rng(seed); b.t(80,30,ttl,YM,22,(250,240,190),fit=130)
    b.l([(22,46),(138,46)],(230,140,150),1.6)
    for i,q in enumerate(rows): c=((245,245,240),(250,220,130),(170,220,240),(245,180,190))[r.integers(4)]; b.t(18,66+i*25,q[0],YM,16,c,an='lm',fit=84); b.t(142,66+i*25,q[1],YM,16,(245,245,240),an='rm')
chalk('c_osu',960,1184,'本日のおすすめ',[('まぐろ','780'),('鯖しめ','620'),('牡蠣','480'),('地酒','650'),('煮込み','520'),('串五本','900')],1); chalk('c_bar',1120,1184,'Today',[('ハイボール','500'),('ワイン','600'),('ホッピー','480'),('レモンサワー','450'),('枝豆','380'),('ミックス','500')],2)
# --- menu with pictures of dishes 224 x 320
def dish(b,cx,cy,r,kind,rd):
    pl=(238,236,228) if kind!='ramen' else (180,40,34); b.e(cx,cy,r,r*.86,(150,146,138)); b.e(cx,cy-1,r*.97,r*.82,pl)
    if kind=='ramen': b.e(cx,cy-1,r*.82,r*.68,(206,150,70)); [b.l([(cx-r*.6+i*r*.14,cy+rd.uniform(-.3,.3)*r),(cx-r*.5+i*r*.14,cy+rd.uniform(-.3,.4)*r)],(244,216,130),2) for i in range(9)]; b.e(cx-r*.3,cy-r*.2,r*.24,r*.20,(214,150,120)); b.e(cx+r*.28,cy-r*.22,r*.17,r*.15,(250,248,240)); b.e(cx+r*.28,cy-r*.22,r*.09,r*.08,(246,170,40)); b.r(cx+r*.02,cy+r*.1,cx+r*.34,cy+r*.5,(30,46,34))
    if kind=='curry': b.e(cx-r*.28,cy,r*.5,r*.56,(250,248,240)); b.e(cx+r*.30,cy+r*.04,r*.50,r*.56,(140,80,26)); [b.e(cx+rd.uniform(.05,.6)*r,cy+rd.uniform(-.3,.36)*r,r*.09,r*.08,((214,110,30),(196,150,70))[i%2]) for i in range(6)]; b.e(cx-r*.42,cy+r*.3,r*.11,r*.09,(190,30,30))
    if kind=='soba': b.e(cx,cy-1,r*.84,r*.70,(70,44,28)); [b.l([(cx-r*.6,cy-r*.3+i*r*.13),(cx+r*.6,cy-r*.26+i*r*.13)],(176,146,110),2) for i in range(5)]; b.e(cx+r*.15,cy,r*.38,r*.30,(226,166,60)); [b.e(cx-r*.4+rd.random()*r*.2,cy+r*.2+rd.random()*r*.2,2.4,2.4,(90,150,60)) for i in range(5)]
    if kind=='tei': b.e(cx-r*.2,cy-r*.1,r*.48,r*.38,(196,120,46)); [b.l([(cx+r*.2+i*3,cy-r*.3),(cx+r*.4+i*3,cy+r*.2)],(120,180,80),2.4) for i in range(6)]; b.e(cx+r*.36,cy+r*.34,r*.14,r*.12,(214,40,34))
    if kind=='don': b.e(cx,cy-1,r*.82,r*.68,(250,248,240)); [b.e(cx+math.cos(i*1.05)*r*.4,cy+math.sin(i*1.05)*r*.32,r*.27,r*.17,((206,56,50),(246,150,110),(240,236,226))[i%3]) for i in range(6)]; b.e(cx,cy,r*.13,r*.11,(90,150,70))
def menu(k,x,y,bg,ttl,kinds,names,col,w=224,h=320,cols=2):
    b=Box(k,x,y,w,h,bg); rd=np.random.default_rng(len(at)); b.t(w/2,24,ttl,DE,26,col,fit=w-24); n=len(kinds); rw=(h-52)/math.ceil(n/cols); cw=w/cols
    for i,q in enumerate(kinds): cx,cy=cw*(i%cols+.5),48+rw*(i//cols)+rw*.40; dish(b,cx,cy,min(cw,rw)*.38,q,rd); b.t(cx,cy+rw*.44,names[i],lambda s:GO(s,700),13,col,fit=cw-8)
    b.grime(.06,len(at))
menu('m_soba',1280,1184,(250,244,226),'かき揚げそば',['soba']*6,['かけ 360円','天ぷら 480円','月見 430円','山かけ 520円','肉そば 560円','カレー 540円'],(120,24,20)); menu('m_chuka',1504,1184,(210,30,24),'中華そば 餃子',['ramen','ramen','tei','ramen','tei','ramen'],['中華 680円','味噌 780円','餃子 420円','塩 700円','炒め 750円','大盛 820円'],(255,232,120)); menu('m_curry',1728,1184,(252,206,40),'カレー 定食',['curry','curry','tei','curry','don','tei'],['カレー 580円','カツ 780円','唐揚げ 720円','野菜 680円','海鮮丼 980円','日替り 750円'],(110,30,20))
# --- small things along the right edge 96 wide
b=Box('clock',1952,1184,96,96,(40,34,30)); b.e(48,48,44,44,(250,248,238)); [b.l([(48+math.sin(a)*36,48-math.cos(a)*36),(48+math.sin(a)*42,48-math.cos(a)*42)],BK,3 if i%3==0 else 1.6) for i in range(12) for a in [i*math.pi/6]]; b.l([(48,48),(48+18,48-14)],BK,4); b.l([(48,48),(48-10,48-34)],BK,3)
b=Box('exit',1952,1280,96,48,(24,140,80)); b.r(4,4,92,44,(240,250,244)); b.r(8,8,40,40,(24,140,80)); b.e(26,14,4,4,(255,255,255)); b.l([(24,18),(20,27),(28,30),(24,38)],(255,255,255),3.4); b.l([(20,27),(12,32)],(255,255,255),3); b.l([(16,20),(32,24)],(255,255,255),2.6); b.t(66,24,'非常口',lambda s:GO(s,800),15,(24,120,70))
b=Box('meter',1952,1328,48,72,(196,196,190)); b.e(24,26,18,18,(236,238,236),(90,92,92),2); b.r(12,20,36,28,(30,32,34)); b.t(24,24,'04718',EN,7.5,WH); b.r(10,52,38,66,(150,152,150))
b=Box('meterg',2000,1328,48,72,(214,206,184)); b.r(8,12,40,34,(40,42,42)); b.t(24,23,'0326.4',EN,8,(250,250,246)); b.r(12,44,36,60,(180,40,36))
b=Box('plate_a',1952,1400,96,40,(30,70,150)); b.t(48,14,'有楽町',lambda s:GO(s,800),17,WH); b.t(48,31,'千代田区',lambda s:GO(s,600),9,WH)
# --- vending machine front 160 x 288, drinks fridge 192 x 288
def cans(b,x0,y0,x1,y1,n,rd,bottle=.5):
    w=(x1-x0)/n; C=[(30,80,170),(200,36,30),(240,240,236),(40,130,70),(120,70,40),(240,180,40),(90,40,110),(20,20,24)]
    for i in range(n):
        c=C[rd.integers(8)]; cx=x0+w*(i+.5); h=y1-y0; q=w*.36
        if rd.random()<bottle: b.r(cx-q,y0+h*.30,cx+q,y1,c,rad=2); b.r(cx-q*.45,y0+h*.06,cx+q*.45,y0+h*.32,c); b.r(cx-q*.5,y0+h*.02,cx+q*.5,y0+h*.10,(236,236,232)); b.r(cx-q,y0+h*.48,cx+q,y0+h*.78,tuple(min(255,int(v*.4+150)) for v in c))
        else: b.r(cx-q,y0+h*.36,cx+q,y1,c,rad=1.5); b.r(cx-q,y0+h*.34,cx+q,y0+h*.40,(206,208,208)); b.r(cx-q,y0+h*.56,cx+q,y0+h*.76,tuple(min(255,int(v*.4+150)) for v in c))
for k,x,bg in(('vend_r',0,(204,30,28)),('vend_w',160,(236,238,236)),('vend_b',320,(24,70,150))):
    b=Box(k,x,1440,160,288,bg); rd=np.random.default_rng(x); b.r(8,8,152,176,(250,250,244));
    for i in range(3): cans(b,12,14+i*54,148,52+i*54,8,rd,.35+.2*i); b.r(10,54+i*54,150,62+i*54,(214,216,216)); [b.r(16+j*17,56+i*54,28+j*17,61+i*54,(40,90,190) if rd.random()<.6 else (200,40,36)) for j in range(8)]
    b.r(100,184,152,250,(206,208,206)); b.r(106,190,146,204,(24,30,28)); b.t(126,197,'1000',EN,9,(255,80,40)); b.r(112,210,140,216,(40,42,44)); b.r(108,224,144,244,(170,172,172)); b.r(8,250,96,280,(30,32,34)); b.t(50,216,'つめたい',lambda s:GO(s,800),15,(30,90,190) if k!='vend_b' else WH); b.r(8,186,92,190,(120,122,122))
b=Box('fridge',480,1440,192,288,(214,218,220)); rd=np.random.default_rng(4); b.r(8,8,184,280,(236,244,248)); [(cans(b,12,16+i*53,180,58+i*53,9,rd,.7),b.r(8,58+i*53,184,63+i*53,(160,166,170))) for i in range(5)]; b.r(94,8,98,280,(200,204,206))
# --- ticket machine 128 x 192, fish on ice 256 x 128, bottle labels, condenser grille, posters
b=Box('ticket',672,1440,128,192,(226,226,220)); rd=np.random.default_rng(6); b.r(0,0,128,26,(178,30,26)); b.t(64,13,'食券',lambda s:GO(s,900),18,WH); [b.r(8+i*19,34+j*18,24+i*19,48+j*18,((250,236,170),(250,250,246),(200,226,244),(248,200,190))[rd.integers(4)],(120,120,116),.6) for i in range(6) for j in range(5)]; b.r(8,132,60,146,(30,32,34)); b.t(34,139,'0000',EN,9,(255,80,40)); b.r(74,132,120,142,(40,42,44)); b.r(74,150,120,156,(60,62,62)); b.r(20,166,108,184,(80,82,82))
b=Box('fish',800,1440,256,128,(214,226,232)); rd=np.random.default_rng(9); [b.e(rd.uniform(0,256),rd.uniform(0,128),rd.uniform(3,7),rd.uniform(3,6),tuple(int(v) for v in np.array((226,236,242))+rd.integers(-16,14))) for _ in range(500)]
for i in range(7):
    x,y=30+i*32,rd.uniform(30,96); c=((150,160,170),(206,92,80),(120,140,160),(190,196,200))[i%4]; b.g([(x-4,y-34),(x+7,y-20),(x+8,y+14),(x+2,y+28),(x+9,y+40),(x-9,y+40),(x-3,y+28),(x-9,y+12),(x-10,y-18)],c); b.g([(x-3,y-30),(x+1,y-18),(x+1,y+12),(x-1,y+26),(x-5,y+8),(x-6,y-16)],tuple(min(255,v+46) for v in c)); b.e(x,y-26,1.8,1.8,(20,20,20))
b.r(0,0,256,10,(250,250,250)); b.t(40,5,'本日 入荷',lambda s:GO(s,800),8,(190,30,26))
for i,(k,bg,tx,co) in enumerate([('lb_a',(248,244,230),'純米',BK),('lb_b',(30,32,40),'地酒',(230,196,120)),('lb_c',(190,30,28),'焼酎',WH),('lb_d',(240,220,170),'Whisky',(80,40,20)),('lb_e',(40,80,56),'Wine',(240,230,200)),('lb_f',(250,250,246),'麦',(40,70,140)),('lb_g',(220,190,120),'梅酒',(110,30,30)),('lb_h',(24,24,26),'Rum',(240,240,236))]): b=Box(k,800+i*32,1568,32,48,bg); b.r(2,2,30,46,None,co,.8); (b.v(16,6,42,tx,YU,17,co) if len(tx)<3 else b.t(16,24,tx,KA,11,co,fit=26))
b=Box('grille',800,1616,192,144,(222,222,214)); b.e(82,72,62,62,(70,72,72)); [b.e(82,72,r,r,None,(196,198,194),1.6) for r in range(8,62,6)]; [b.l([(82,72),(82+62*math.cos(a),72+62*math.sin(a))],(180,182,178),1.4) for a in np.arange(0,6.28,.524)]; b.e(82,72,11,11,(206,208,202)); b.r(152,12,186,132,(210,210,202),(150,150,144),1); [b.r(158,20+i*7,180,23+i*7,(120,122,120)) for i in range(8)]; b.t(169,122,'8.0kW',EN,7,(80,82,82)); b.grime(.22,77)
def poster(k,x,y,f): b=Box(k,x,y,112,160,WH); f(b); b.grime(.10,len(at))
poster('p_beer',992,1616,lambda b:(b.r(0,0,112,160,(24,60,130)),b.r(30,46,78,126,(246,190,50),rad=5),b.r(28,34,80,62,(255,252,240),rad=10),b.r(78,66,92,108,None,(246,190,50),5,6),b.t(56,18,'生ビール',DE,20,WH,fit=100),b.t(56,144,'冷えてます',DE,15,(255,230,90))))
poster('p_high',1104,1616,lambda b:(b.r(0,0,112,160,(250,196,40)),b.g([(34,46),(78,46),(72,126),(40,126)],(255,240,190)),b.g([(36,64),(76,64),(71,124),(41,124)],(236,160,40)),b.e(66,50,13,13,(250,226,70),(240,200,40),2),b.t(56,20,'ハイボール',DE,17,(150,24,18),fit=100),b.t(56,144,'一杯 四〇〇円',DE,12,(90,30,16),fit=100)))
poster('p_event',1216,1616,lambda b:(b.r(0,0,112,160,(232,226,210)),b.r(8,8,104,96,(190,60,46)),[b.g([(8+i*16,96),(24+i*16,96),(16+i*16,60-6*(i%3))],((30,60,90),(60,100,120))[i%2]) for i in range(6)],b.e(78,34,15,15,(250,226,190)),b.t(56,114,'銀座 夏の市',KA,15,BK,fit=98),b.t(56,136,'七月二十日 土曜日',KA,9,BK,fit=98)))
poster('p_music',1328,1616,lambda b:(b.r(0,0,112,160,(26,26,34)),b.e(56,64,36,36,(200,60,50)),b.e(56,64,12,12,(26,26,34)),b.t(56,118,'LIVE & BAR',EN,16,(240,220,160),fit=98),b.t(56,140,'EVERY FRIDAY',EN,9,WH)))
poster('p_rec',1440,1616,lambda b:(b.r(0,0,112,160,(255,250,220)),b.r(0,0,112,30,(30,110,70)),b.t(56,15,'アルバイト募集',lambda s:GO(s,800),13,WH,fit=104),b.t(56,56,'時給 一三〇〇円',lambda s:GO(s,800),13,(190,30,26),fit=100),[b.r(12,76+i*12,100-(i%3)*14,80+i*12,(150,146,136)) for i in range(6)]))
poster('p_no',1552,1616,lambda b:(b.r(0,0,112,160,(250,250,246)),b.e(56,60,34,34,None,(200,30,26),8),b.l([(33,37),(79,83)],(200,30,26),8),b.t(56,116,'駐輪禁止',lambda s:GO(s,900),20,(200,30,26),fit=100),b.t(56,140,'NO PARKING',EN,11,BK)))
# --- food models behind glass 288 x 96, book of wine labels, tenant board, station signs
b=Box('sample',992,1784,288,96,(60,40,30)); rd=np.random.default_rng(3); b.r(4,4,284,92,(236,226,200)); [(dish(b,28+i*46,52,19,('tei','curry','ramen','don','tei','curry')[i],rd),b.r(12+i*46,78,44+i*46,90,(250,250,246)),b.t(28+i*46,84,('ナポリタン','カレー','スープ','プリン','トースト','ランチ')[i],lambda s:GO(s,700),6,BK,fit=30)) for i in range(6)]
b=Box('eki',0,1728,448,96,(15,16,17)); JG=(88,226,96); ar=lambda cx,cy,rx,ry,a,e:[(cx+rx*math.cos(math.radians(a+(e-a)*k/18)),cy+ry*math.sin(math.radians(a+(e-a)*k/18))) for k in range(19)]
b.l([(52,16),(52,50)]+ar(37,50,15,25,0,180)[1:]+[(22,50)],JG,11); b.l([(46.6,21.5),(92,21.5)]+ar(92,34,13,12.5,-90,90)[1:]+[(66,46.5)],JG,11); b.l([(80,46),(106,78)],JG,11.5); b.t(126,36,'有楽町駅',lambda s:GO(s,700),45,WH,an='lm'); b.t(128,76,'Yūrakuchō Station',EN,24,WH,an='lm')
b=Box('eki_w',0,1824,448,64,(248,250,248)); b.r(0,0,448,8,(24,120,60)); b.t(14,36,'日比谷口',lambda s:GO(s,800),30,BK,an='lm'); b.t(150,38,'Hibiya Exit',EN,20,BK,an='lm'); b.g([(404,20),(432,36),(404,52)],(24,120,60)); b.r(376,31,406,41,(24,120,60))
b=Box('gate',448,1728,96,160,(214,218,220)); b.r(0,0,96,18,(40,170,90)); b.r(14,30,82,60,(24,26,30)); b.t(48,45,'IC',EN,18,(120,200,255)); b.r(20,72,76,80,(60,62,64)); b.g([(30,110),(66,110),(66,100),(86,118),(66,136),(66,126),(30,126)],(40,170,90))
b=Box('map',544,1728,256,160,(250,250,248)); b.t(8,9,'きっぷうりば  運賃表  Fares',lambda s:GO(s,700),9,BK,an='lm'); [b.l([(16+i*24,42+20*math.sin(i*.7+j)) for i in range(10)],c,3.2) for j,c in enumerate(((128,194,65),(0,178,229),(246,139,30),(241,90,34),(255,212,0)))];
for _ in(0,):
    for j in range(5):
        for i in range(10): b.e(16+i*24,42+20*math.sin(i*.7+j),2.6,2.6,WH,(60,60,60),.8)
    for j in range(5):
        for i in range(10): b.t(16+i*24,78+j*16,str(150+((i*7+j*3)%6)*30),EN,7,(60,60,64))
# --- Shimbashi: green boards over the gates, name board of the shops inside the station (invented)
def jr(b,x,y,k,c): b.l([(x+15*k,y),(x+15*k,y+17*k)]+[(x+8*k+7*k*math.cos(t),y+17*k+11*k*math.sin(t)) for t in np.linspace(0,math.pi,12)],c,5*k); b.l([(x+13*k,y+2.4*k),(x+32*k,y+2.4*k)]+[(x+32*k+6*k*math.cos(t),y+8.4*k+6*k*math.sin(t)) for t in np.linspace(-math.pi/2,math.pi/2,10)]+[(x+21*k,y+14.4*k)],c,5*k); b.l([(x+27*k,y+14*k),(x+39*k,y+29*k)],c,5.2*k)
for k,y,t,e in(('sb_h',1616,'日比谷口','Hibiya Exit'),('sb_k',1668,'烏森口','Karasumori Exit')):
    b=Box(k,1664,y,384,50,(22,106,60)); jr(b,14,11,.95,WH); b.t(76,18,'新橋駅',lambda s:GO(s,700),26,WH,an='lm'); b.t(77,39,'Shimbashi Station',EN,11,WH,an='lm'); b.t(222,18,t,lambda s:GO(s,700),26,WH,an='lm'); b.t(223,39,e,EN,11,WH,an='lm')
b=Box('sb_x',1664,1720,192,54,(26,26,28)); b.t(96,21,'駅なか市場',lambda s:GO(s,700),24,(240,236,226),fit=170); b.t(96,42,'EKI MARKET',EN,10,(214,170,90))
b=Box('sb_m',1858,1720,120,54,(246,246,242)); [b.r(4+i*38,4,38+i*38,50,c) for i,c in enumerate(((236,214,170),(206,226,206),(232,200,196)))]; [b.t(21+i*38,27,t,lambda s:GO(s,700),9,BK) for i,t in enumerate(('弁当','惣菜','甘味'))]
# --- road and pavement pieces
b=Box('tact_l',1280,1784,48,48,(226,178,30)); [b.r(6+i*11,3,12+i*11,45,(248,206,62),rad=3) for i in range(4)]
b=Box('tact_d',1328,1784,48,48,(226,178,30)); [b.e(7+i*11.4,7+j*11.4,4,4,(250,210,70),(190,146,20),.8) for i in range(4) for j in range(4)]
b=Box('manh',1376,1784,96,96,(92,90,86)); b.e(48,48,46,46,(70,68,64)); b.e(48,48,43,43,(104,100,94)); [b.e(48,48,r,r,None,(66,64,60),2) for r in(14,24,34)]; [b.l([(48+14*math.cos(a),48+14*math.sin(a)),(48+42*math.cos(a),48+42*math.sin(a))],(66,64,60),2) for a in np.arange(0,6.2,.3927)]; b.e(48,48,9,9,(84,80,76)); b.t(48,48,'水',YU,12,(50,48,46))
b=Box('grate',1472,1784,96,48,(60,60,60)); [b.r(4+i*7.4,4,8+i*7.4,44,(16,16,16)) for i in range(12)]; b.r(0,0,96,48,None,(110,110,108),2.5)
for k,x,t,n in(('tag_a',1280,'あじ','480円'),('tag_b',1472,'さば','390円')): b=Box(k,x,1832,96,48,(252,250,240)); b.r(1,1,95,47,None,(196,40,34),2.5); b.t(48,15,t,lambda q:GO(q,800),19,(30,28,26)); b.t(48,35,n,lambda q:GO(q,700),16,(196,30,26))
def rsign(k,x,y,f): b=Box(k,x,y,96,96,(120,122,124)); f(b)
rsign('s_nop',1568,1784,lambda b:(b.e(48,48,46,46,(210,30,30)),b.e(48,48,36,36,(24,70,160)),b.l([(22,22),(74,74)],(210,30,30),10)))
rsign('s_one',1664,1784,lambda b:(b.r(0,0,96,96,(24,70,160)),b.r(12,38,60,58,WH),b.g([(56,22),(88,48),(56,74)],WH)))
rsign('s_park',1760,1784,lambda b:(b.r(0,0,96,96,(24,70,160)),b.t(48,42,'P',EN,60,WH),b.t(48,80,'60分',lambda s:GO(s,800),18,WH)))
rsign('s_stop',1856,1784,lambda b:(b.r(0,0,96,96,(150,152,152)),b.g([(4,10),(92,10),(48,90)],(206,24,24)),b.l([(10,14),(86,14),(48,83),(10,14)],WH,2.6),b.t(48,34,'止まれ',lambda s:GO(s,900),20,WH)))
b=Box('white',1952,1784,48,48,(255,255,255)); b=Box('bulb',2000,1784,48,48,(255,250,236)); b=Box('dark',1952,1832,48,48,(12,12,13)); b=Box('wire',2000,1832,48,48,(40,40,42))
# frosted sliding-door paper / window glows: warm panes with silhouettes of bottles and people-height clutter
b=Box('shoji',800,1760,96,120,(244,232,204)); [b.r(0,i*20-1,96,i*20+1,(110,78,50)) for i in range(7)]; [b.r(i*16-1,0,i*16+1,120,(110,78,50)) for i in range(7)]
b=Box('back1',0,1888,384,160,(118,74,44)); rd=np.random.default_rng(12); [b.r(0,i*40+34,384,i*40+40,(70,42,26)) for i in range(4)]
for i in range(4): cans(b,4,i*40+2,380,i*40+34,26,rd,.95)
b=Box('back2',384,1888,384,160,(222,214,196)); [b.r(0,y,384,y+3,(150,146,138)) for y in(40,86,132)]; [b.e(20+i*24,rd.choice([36,82,128]),9,4,((240,240,236),(60,80,120),(150,40,34),(200,200,196))[rd.integers(4)]) for i in range(16)]; [b.r(12+i*46,48+(i%2)*46,40+i*46,82+(i%2)*46,((170,172,172),(120,122,124),(196,150,90))[i%3],rad=3) for i in range(8)]; strips('m_tan3',768,1888,384,96,13,[(255,250,238),(250,236,170),(246,200,190)],3)
b=Box('hood',768,1984,256,64,(170,172,172)); [b.r(4+i*31.5,6,31+i*31.5,58,(120,122,122)) for i in range(8)]; [b.l([(4+i*31.5+j*5.4,6),(4+i*31.5+j*5.4,58)],(80,82,82),1.4) for i in range(8) for j in range(6)]; b.grime(.4,31)
b=Box('kanban_s',1024,1984,160,64,(250,240,214)); b.t(80,32,'営業中',RE,40,(180,26,22)); b=Box('kanban_j',1184,1984,160,64,(60,40,28)); b.t(80,32,'支度中',YU,40,(246,236,210))
b=Box('tenant',1152,1888,192,96,(30,32,36)); [(b.r(6,6+i*18,186,21+i*18,((200,40,34),(250,200,40),(240,240,236),(40,110,70),(30,70,140))[i]),b.t(96,13.5+i*18,('やきとり','中華そば','立喰そば','喫茶','海鮮丼')[i],lambda s:GO(s,800),11,(WH,BK,BK,WH,WH)[i])) for i in range(5)]
b=Box('mosaic',1344,1888,320,160,(236,232,222)); rd=np.random.default_rng(20); [b.r(i*8+.6,j*8+.6,i*8+7.4,j*8+7.4,tuple(int(v) for v in np.clip(np.array(((60,110,150),(236,226,196),(206,96,60),(120,160,120),(240,190,90))[int((math.sin(i*.24)+math.sin(j*.5+i*.1)+2)*1.2)%5])+rd.integers(-14,14,3),0,255))) for i in range(40) for j in range(20)]
b=Box('flowers',1664,1888,192,128,(56,90,48)); rd=np.random.default_rng(21); [b.e(rd.uniform(0,192),rd.uniform(20,128),rd.uniform(3,8),rd.uniform(2,4),(int(rd.integers(50,100)),int(rd.integers(100,150)),int(rd.integers(40,80)))) for _ in range(260)]; [(b.e(x,y,r,r*.9,c),b.e(x,y,r*.4,r*.36,(250,220,90))) for x,y,r,c in [(rd.uniform(6,186),rd.uniform(6,104),rd.uniform(4,8),((236,70,90),(250,250,246),(250,190,60),(200,120,200),(240,140,170))[rd.integers(5)]) for _ in range(90)]]
b=Box('chalkp',1856,1888,192,128,(74,66,58)); [(b.r(10+i*46,10,46+i*46,60,(210,206,196)),b.r(14+i*46,16,42+i*46,56,((150,60,50),(60,90,120),(90,110,70),(170,130,60))[i])) for i in range(4)]; b.t(96,92,'酒 肴 飯',YU,38,(226,210,180))
# --- the building across the lane: shop fronts of a department store (invented)
b=Box('f_kaden',1056,1504,492,112,(206,24,34)); b.r(0,100,492,112,(250,206,40)); b.t(246,50,'家電・カメラ・時計',lambda q:GO(q,900),50,WH,fit=460)
b=Box('f_drug',1552,1504,492,112,(250,250,248)); b.r(0,0,492,12,(24,140,80)); b.r(0,100,492,112,(24,140,80)); b.t(246,56,'くすり と 化粧品',lambda q:GO(q,900),50,(20,120,70),fit=440)
b=Box('f_cafe2',1056,1408,220,92,(46,34,28)); b.t(110,38,'COFFEE',lambda q:EN(q,700),34,(244,228,196)); b.t(110,70,'自家焙煎',lambda q:GO(q,500),16,(220,196,156))
rd=np.random.default_rng(31)
def poster_big(k,x,bg,title,sub,draw,tc=WH):
    b=Box(k,x,4,188,276,bg); [b.r(0,i*6,188,i*6+6,tuple(int(c*(1-.30*i/46)) for c in bg)) for i in range(46)]; draw(b); b.t(94,34,title,lambda q:GO(q,900),27,tc,fit=168); b.t(94,254,sub,lambda q:GO(q,600),14,tc,fit=164)
def d_cam(b): b.r(34,112,154,196,(28,28,30),rad=8); b.r(60,98,112,116,(36,36,38),rad=4); b.r(118,104,142,113,(190,190,192),rad=3); b.e(94,154,36,36,(14,14,16),(120,120,124),3); b.e(94,154,25,25,(30,44,84)); b.e(94,154,14,14,(12,16,34)); b.e(84,144,6,5,(200,214,240)); b.r(38,118,54,124,(206,40,34))
def d_tv(b): b.r(14,96,174,190,(16,16,18)); [b.r(18,100+i*1.1,170,102+i*1.1,(int(90+i*1.6),int(150+i*.8),int(214-i*.6))) for i in range(50)]; b.g([(18,176),(60,130),(84,154),(116,118),(170,176)],(54,92,70)); b.g([(60,130),(68,139),(54,139)],(240,240,244)); b.g([(116,118),(127,129),(106,130)],(244,244,248)); b.r(18,166,170,186,(40,104,120)); b.r(80,190,108,200,(60,60,62)); b.r(60,199,128,203,(70,70,72))
def d_head(b): b.l([(50+44*(1-math.cos(t)),146-58*math.sin(t)) for t in np.linspace(0,math.pi,24)],(236,232,224),11); b.r(38,136,62,190,(236,232,224),rad=11); b.r(126,136,150,190,(236,232,224),rad=11); b.r(56,142,68,186,(60,56,54),rad=5); b.r(120,142,132,186,(60,56,54),rad=5)
def d_watch(b): b.r(74,92,114,210,(70,50,36),rad=6); b.e(94,150,38,38,(214,214,216)); b.e(94,150,32,32,(18,30,60)); [b.l([(94+27*math.sin(t),150-27*math.cos(t)),(94+31*math.sin(t),150-31*math.cos(t))],WH,2) for t in np.arange(0,6.28,.5236)]; b.l([(94,150),(94,128)],WH,2.6); b.l([(94,150),(110,158)],WH,2.6); b.r(132,146,139,154,(200,200,202))
poster_big('w_cam',1284,(222,60,44),'撮る、が楽しい。','デジタルカメラ 各種',d_cam); poster_big('w_tv',1476,(28,60,120),'大画面で観る。','テレビ 新製品',d_tv); poster_big('w_head',1668,(120,40,96),'音に、ひたる。','ヘッドホン 試聴できます',d_head); poster_big('w_watch',1860,(206,196,176),'時計 春の市','電池交換 承ります',d_watch,(40,34,28))
b=Box('goods1',1284,288,376,172,(214,216,214))
for i in range(4):
    b.r(0,i*43+38,376,i*43+43,(150,152,154)); b.r(0,i*43+34,376,i*43+38,(250,220,60) if i%2 else (240,60,50)); x=3
    while x<366: w=rd.uniform(9,26); h=rd.uniform(18,31); c=((236,236,232),(30,32,38),(40,90,170),(210,50,44),(240,200,60),(70,150,90),(150,150,154))[rd.integers(7)]; b.r(x,i*43+34-h,min(372,x+w),i*43+34,c); b.r(x+2,i*43+34-h*.7,min(370,x+w-2),i*43+34-h*.35,tuple(int(v*.55+110*.45) for v in c)); x+=w+1.2
b=Box('goods2',1664,288,376,172,(40,42,46))
for i in range(5):
    for j in range(2):
        x,y=8+i*73,8+j*82; b.r(x,y,x+66,y+44,(10,10,12)); q=((70,140,210),(230,120,60),(60,150,90),(200,70,120),(240,200,90))[(i*2+j*3)%5]; [b.r(x+2,y+2+k*4,x+64,y+6+k*4,tuple(int(v*(1-.06*k)) for v in q)) for k in range(10)]; b.e(x+20+(i*7)%26,y+20,9,9,tuple(min(255,v+50) for v in q)); b.r(x+26,y+44,x+40,y+49,(90,90,94)); b.r(x+14,y+53,x+52,y+66,(250,250,246)); b.t(x+33,y+60,str(39800+((i*3+j*7)%6)*10000),lambda s:EN(s,700),9,(200,30,30))
b=Box('goods3',1284,464,376,172,(232,240,234))
for i in range(5):
    b.r(0,i*34+30,376,i*34+34,(170,176,172)); x=2
    while x<370: w=rd.uniform(5,12); h=rd.uniform(13,27); c=((250,250,250),(90,170,120),(240,150,170),(100,160,220),(250,214,90),(200,60,70))[rd.integers(6)]; b.r(x,i*34+30-h,min(374,x+w),i*34+30,c,rad=1.5); b.r(x+1,i*34+30-h*.6,min(373,x+w-1),i*34+30-h*.3,WH); x+=w+.8
b=Box('sale',1664,464,184,92,(250,214,30)); b.t(92,34,'本日のお買得',lambda q:GO(q,900),26,(200,20,24)); b.t(92,68,'8階 催事場',lambda q:GO(q,700),20,(30,30,30))
b=Box('floors',1852,464,188,172,(34,36,40)); [(b.r(6,8+i*20,182,25+i*20,(54,56,62)),b.t(20,16.5+i*20,k,lambda q:EN(q,700),12,(250,210,90)),b.t(104,16.5+i*20,t,lambda q:GO(q,500),11,(236,236,236))) for i,(k,t) in enumerate((('8F','催事場・食堂街'),('7F','ホール'),('6F','カメラ・時計'),('5F','パソコン'),('4F','テレビ・音響'),('3F','生活家電'),('2F','理美容・健康'),('1F','携帯・くすり')))]
b=Box('empty',1664,560,92,40,(20,20,20)); b.t(46,20,'空車',lambda q:GO(q,800),22,(255,90,40)); b=Box('plate1',1760,560,88,44,(250,250,246)); b.t(44,11,'品川 330',lambda q:GO(q,700),10,(20,90,50)); b.t(48,29,'・・・1',lambda q:GO(q,800),20,(20,90,50)); b=Box('plate2',1664,604,88,32,(250,214,40)); b.t(44,16,'足立 480 ・・12',lambda q:GO(q,700),10,(24,24,24)); b=Box('plateg',1760,608,88,28,(20,110,60)); b.t(44,14,'品川 500 ・・56',lambda q:GO(q,700),10,WH)
sg=A.resize((2048,2048),1); im=Image.new('RGB',(4096,2048)); im.paste(Image.fromarray(T),(0,0)); im.paste(sg,(2048,0)); os.makedirs(OUT,exist_ok=True); im.save(OUT+'shop_col.jpg',quality=84,subsampling=0); Image.fromarray(NN).resize((1024,1024),1).save(OUT+'shop_nrm.jpg',quality=86,subsampling=0)
avg={}; a=(np.asarray(sg).astype(float)/255)**2.2
for k,v in at.items(): x0=int((v[0]-.5)*4096); y1=int((1-v[1])*2048); avg[k]=[round(float(q),4) for q in a[max(0,y1-int(v[3]*2048)):y1,x0:x0+int(v[2]*4096)].mean((0,1))]
json.dump(dict(tile=TILE,sign=at,avg=avg),open(R+'/src/shop_atlas.json','w')); print({f:os.path.getsize(OUT+f)//1024 for f in('shop_col.jpg','shop_nrm.jpg')},len(at),'signs')
