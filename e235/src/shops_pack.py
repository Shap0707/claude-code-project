"""Baked arches -> one compressed file for the viewer. usage: shops_pack.py OUT.json NODE_MODULES [names]"""
import sys,pickle,json,subprocess,tempfile,os
from shopkit import *
out,nm=os.path.abspath(sys.argv[1]),sys.argv[2]; D=ROOT+'/out/shops'; names=sys.argv[3:] or [n for n in 'yaki soba saka bar kissa chuka kaisen curry eki toori kura ko mise_a mise_b mise_c mise_d sbin sbka sbpan sbshop'.split() if os.path.exists(f'{D}/{n}.pkl')]
class O: pass
S={}
for n in names: o=O(); o.__dict__.update(pickle.load(open(f'{D}/{n}.pkl','rb'))); o.FA=[([V(v) for v in q],uv,m,l,p,c) for q,uv,m,l,p,c in o.FA]; o.CN=[[V(v) for v in c] for c in o.CN]; MT.update(o.MT); S[n]=o
# light at the joint between two arches: the mean of all, by direction of the surface and place
cls=lambda n:max(range(3),key=lambda i:abs(n[i]))*2+(1 if n[max(range(3),key=lambda i:abs(n[i]))]>0 else 0); bin_=lambda v,n:(cls(n),round(v.y/.45),round(v.z/.45)); Cm={}; Cc={}; GRP=False # shops in the arches and shop fronts across the lane meet only their own kind
for n_,o in S.items():
    GRP=n_.startswith('mise')
    for (q,uv,m,l,p,_),cn,L in zip(o.FA,o.CN,o.L):
        if l=='glass' or MT[m]['em']: continue
        for v,n,(c,a) in zip(q,cn,L):
            if (v.x<.32 or v.x>P-.32) and v.y<.6:
                for t,k in((Cm,(GRP,)+bin_(v,n)),(Cc,(GRP,cls(n)))): e=t.setdefault(k,[np.zeros(3),0.,0]); e[0]+=np.minimum(c,3); e[1]+=a; e[2]+=1
Cm={k:(e[0]/e[2],e[1]/e[2]) for k,e in Cm.items() if e[2]>2}; Cc={k:(e[0]/e[2],e[1]/e[2]) for k,e in Cc.items()}
def common(v,n):
    k=cls(n); a,b=v.y/.45,v.z/.45; w=0; L=np.zeros(3); A=0.
    for i in(math.floor(a),math.floor(a)+1):
        for j in(math.floor(b),math.floor(b)+1):
            e=Cm.get((GRP,k,i,j)); f=max(1e-3,(1-abs(a-i))*(1-abs(b-j)))
            if e: L+=e[0]*f; A+=e[1]*f; w+=f
    return (L/w,A/w) if w else Cc.get((GRP,k),(np.zeros(3),.5))
def seam(v,n,L,ao):
    d=min(v.x,P-v.x)
    if v.y>.6 or d>3: return L,ao
    c,a=common(v,n); t=max(0,min(1,d/.95)); t=t*t*(3-2*t); sp=math.exp(-max(0,d)/1.1); return (2*c*(1-t)+(np.asarray(L)+c*sp)*t, a*(1-t)+ao*t)
tmp=tempfile.mkdtemp(); meta=[]; blob=[]; off=0
for n,o in S.items():
    GRP=n.startswith('mise')
    for l in('shell','in','glass'):
        r=arrays(o,l,seam)
        if r is None: continue
        u,T=r; N=len(u); b=np.zeros((N,24),np.uint8); q=np.zeros((N,4),'<i2'); q[:,:3]=np.round(u[:,:3]*2048); b[:,0:8]=q.view(np.uint8).reshape(N,8); b[:,8:12]=u[:,3:7].astype(np.int8).view(np.uint8); b[:,12:16]=np.round(np.clip(u[:,7:9],0,1)*65535).astype('<u2').view(np.uint8).reshape(N,4); b[:,16:24]=u[:,9:17].astype(np.uint8)
        a=b.tobytes(); c=T.astype('<u4').tobytes(); meta.append(dict(name=n,layer=l,n=N,v=off,i=off+len(a),t=len(T))); blob+=[a,c]; off+=len(a)+len(c)
ex={n:dict(glow=o.glow,road=[int(round(255*math.sqrt(min(1,max(0,x)/4)))) for x in o.ROAD[:,:,:3].reshape(-1)],roadao=[int(round(255*min(1,x))) for x in o.ROAD[:,:,3].reshape(-1)]) for n,o in S.items()}
open(tmp+'/a.bin','wb').write(b''.join(blob)); json.dump(dict(meta=meta,ex=ex,P=P,RX=RX,RY=RY,LMAX=LMAX,tile={k:TILE[k]['uv']+[TILE[k]['W']] for k in('brick','stone','conc','asphalt','pave','paint')},sign={k:SIGN[k][:4] for k in('manh','grate','white','s_one','s_nop','s_stop','s_park','tact_l','tact_d')},pink=[round(255*math.sqrt(c)) for c in MT[GIRD]['tint']]),open(tmp+'/a.json','w'))
subprocess.run(['node',os.path.dirname(os.path.abspath(__file__))+'/shops_pack.mjs',tmp,out,nm],check=True)
