"""Running gear: normals, surface coordinates, shade in the gaps, brake dust. usage: truck_mesh.py [names]  -> out/gear/NAME.npz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from truck import *
import under as UF
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
OUT=ROOT+'/out/gear/'; DUST=np.array([.205,.125,.092]); GREASE=np.array([.034,.028,.024]); I4=Matrix.Identity(4); RZ=Matrix.Rotation(math.pi,4,'Z'); T=lambda *q: Matrix.Translation(q)
PARTS=dict(half=half,midM=lambda:mid(True),midT=lambda:mid(False),lead=lead,box=axlebox,boxs=lambda:axlebox(False,True),wheelM=lambda:wheelset(True),wheelT=lambda:wheelset(False),cap=cap,capb=capb,coup=coup,air=airspring,shoe=shoe,rod=rod,top=top,cock=cock)
UND={v:k for k,v in UF.KINDS.items()}; PARTS.update({v:(lambda k=k:UF.parts(k)[0]) for v,k in UND.items()})
FAR=Matrix.Rotation(math.pi,4,'X')@Matrix.Rotation(1.1,4,'Y')          # the other end of an axle, turned a little so that no two ends look alike
MOT=(.652,.478)
AIRZ,ROD=.780,(.475,1.118,.425)
def placed(kind='M'):
    """everything of one bogie at rest: (part, matrix); a name with ~ stands for the mirror image (y -> -y) of that part"""
    M=kind=='M'; f='box' if M else 'boxs'; L=[('half',I4),('half~',I4),('midM' if M else 'midT',I4),(f,I4),(f+'~',I4),('box',RZ),('box~',RZ)]+([('lead',I4)] if kind=='L' else [])
    for e in(1,-1):
        A=T(e*WB,0,RW); L.append(('wheelM' if M else 'wheelT',A)); L+=[('cap',A@q) for q in(I4,FAR)] if M or e<0 else []
        if M: L.append(('coup',(I4 if e>0 else RZ)@T(MOT[0],0,MOT[1])))
    for y in(YS,-YS): L.append(('air',T(0,y,AIRZ)))
    for q in(I4,RZ): L+=[('shoe',q@T(WB,0,RW)),('shoe',q@T(WB,-1.126,RW))]
    for y in(1,-1): L.append(('rod',T(ROD[0],y*ROD[1],ROD[2])))
    return L+[('top',I4),('cock',I4)]
FL=np.array([1.,-1,1])
def raw(mb,ang=40):
    """triangles with corner normals; (points, normals, uv, material name)"""
    P=np.array([tuple(v) for v in mb.V],float); FN=[]; inc={}
    for i,q in enumerate(mb.F):
        p=P[q]; n=np.zeros(3)
        for a in range(len(q)): n+=np.cross(p[a-1]-p[0],p[a]-p[0])
        l=np.linalg.norm(n); FN.append((n/l if l>1e-14 else n,l))
        for v in q: inc.setdefault(v,[]).append(i)
    c=math.cos(math.radians(ang)); tp=[];tn=[];tu=[];tm=[]
    for i,q in enumerate(mb.F):
        n0,l0=FN[i]
        if l0<1e-13: continue
        N=[]
        for a,v in enumerate(q):
            g=mb.N[i][a]
            if any(g): N.append(np.array(g)); continue
            s=np.zeros(3)
            for j in inc[v]:
                n,l=FN[j]
                if n.dot(n0)>c: s+=n*l
            N.append(s/(np.linalg.norm(s)+1e-20))
        m=mb.mats[mb.M[i]]; u=mb.UV[i]; k=len(q)
        tr=[(0,a,a+1) for a in range(1,k-1)] if k<5 else tessellate_polygon([[V(P[v]) for v in q]])
        for t in tr:
            t=list(t); p=P[[q[a] for a in t]]
            if np.cross(p[1]-p[0],p[2]-p[0]).dot(n0)<0: t=t[::-1]; p=p[::-1]
            tp.append(p); tn.append([N[a] for a in t]); tu.append([u[a] for a in t]); tm.append(m)
    return np.array(tp),np.array(tn),np.array(tu,float),np.array(tm)
def split(p,n,u,m,L):
    """halve every edge longer than L; neighbours agree because the choice depends on the edge alone"""
    while True:
        e=np.stack([np.linalg.norm(p[:,(i+1)%3]-p[:,i],axis=1) for i in range(3)],1); long=e>(L if not isinstance(L,dict) else np.array([L.get(q,L['']) for q in m])[:,None]); k=long.sum(1)
        if not k.any(): return p,n,u,m
        o=[(p[k==0],n[k==0],u[k==0],m[k==0])]
        for i in np.unique(k[k>0]):
            for r in range(3):
                q=(k==i)&((np.argmax(long,1)==r) if i<3 and i==1 else (np.argmin(long,1)==r) if i==2 else (r==0))
                if not q.any(): continue
                g=lambda a: [a[q][:,(r+j)%3] for j in range(3)] if i!=2 else [a[q][:,(r+1+j)%3] for j in range(3)]
                A=[g(a) for a in(p,n,u)]; h=lambda j,a,b: (A[j][a]+A[j][b])*.5
                if i==1: f=[(0,'01',2),('01',1,2)]                    # edge 0-1 is long
                elif i==2: f=[(0,'01',2),('01','12',2),('01',1,'12')]  # edges 0-1 and 1-2
                else: f=[(0,'01','20'),('01',1,'12'),('20','12',2),('01','12','20')]
                for t in f:
                    c=[[A[j][z] if isinstance(z,int) else h(j,int(z[0]),int(z[1])) for z in t] for j in range(3)]; o.append((np.stack(c[0],1),np.stack(c[1],1),np.stack(c[2],1),m[q]))
        p,n,u,m=[np.concatenate([x[j] for x in o]) for j in range(4)]
def fbm(p,s,seed=0):
    """cheap smooth noise from sines, -1..1"""
    r=np.random.default_rng(seed); v=np.zeros(len(p)); a=1.; t=0
    for o in range(4):
        for _ in range(3): k=r.normal(size=3); k*=s*2**o/np.linalg.norm(k); v+=a*np.sin(p@k+r.random()*6.28)
        t+=a*1.7; a*=.6
    return np.clip(v/t,-1,1)
def occluders(kind,cache):
    vs=[];fs=[];b=0
    for q,M in(placed(kind) if kind not in UND else [(kind,I4)]):
        p=cache[q.strip('~')]*(FL if q[-1]=='~' else 1); R=np.array(M.to_3x3()); t=np.array(M.translation); w=(p.reshape(-1,3)@R.T+t); vs.append(w); fs.append(np.arange(len(w)).reshape(-1,3)+b); b+=len(w)
    X=3.2 if kind not in UND else 10.; body=np.array([[-X,-1.42,.962],[X,-1.42,.962],[X,1.42,.962],[-X,1.42,.962],[-X,-1.47,1.6],[X,-1.47,1.6],[X,1.47,1.6],[-X,1.47,1.6]]); vs.append(body); fs.append(np.array([[0,1,2],[0,2,3],[0,4,5],[0,5,1],[3,2,6],[3,6,7]])+b)
    return BVHTree.FromPolygons(np.concatenate(vs).tolist(),np.concatenate(fs).tolist(),all_triangles=True)
K=44; H=[]
for i in range(K): u=(i+.5)/K; t=i*2.399963; r=math.sqrt(u); H.append((r*math.cos(t),r*math.sin(t),math.sqrt(1-u)))
H=np.array(H)
def shade(P,N,bvh,far=2.6):
    """share of the surroundings each point sees; the ground under the train is dark, daylight comes in from the sides"""
    o=np.zeros(len(P)); rc=bvh.ray_cast; g=np.random.default_rng(1).random(len(P))*6.283
    for i,(p,n) in enumerate(zip(P,N)):
        a=np.array([0,0,1.]) if abs(n[2])<.9 else np.array([1.,0,0]); u=np.cross(a,n); u/=np.linalg.norm(u)+1e-12; w=np.cross(n,u); c,s=math.cos(g[i]),math.sin(g[i]); D=H[:,0:1]*(u*c+w*s)+H[:,1:2]*(w*c-u*s)+H[:,2:3]*n; q=(p+n*.0016).tolist(); t=0.
        for d in D.tolist():
            if rc(q,d,far)[0] is not None: continue
            if d[2]<-.02:
                k=(-.17-q[2])/d[2]; y=abs(q[1]+d[1]*k); t+=.10+.62*min(1,(y/1.75)**3) if k<6 else .8
            else: t+=1
        o[i]=t/K
    return o
def rawset(names):
    """plain triangles of the parts, kept on disk while the program is unchanged"""
    import hashlib; h=hashlib.md5(open(ROOT+'/src/truck.py','rb').read()+open(ROOT+'/src/gear.py','rb').read()+open(ROOT+'/src/under.py','rb').read()).hexdigest()[:10]; os.makedirs(OUT,exist_ok=True); r={}
    for q in names:
        f=OUT+f'raw_{q}_{h}.npy'
        if not os.path.exists(f):
            mb=PARTS[q](); P=np.array([tuple(v) for v in mb.V],'f4'); o=[]
            for a in mb.F: o+=[P[[a[0],a[i],a[i+1]]] for i in range(1,len(a)-1)]
            np.save(f[:-4]+f'.{os.getpid()}.npy',np.array(o)); os.replace(f[:-4]+f'.{os.getpid()}.npy',f)
        r[q]=np.load(f)
    return r
def build(name,cache=None):
    mb=PARTS[name](); p,n,u,m=split(*raw(mb),dict(midM=.32,midT=.32,lead=.32,wheelM=.5,wheelT=.5,rod=.3,cock=.2,top=.16).get(name,{'ubox':.34,'umonit':.34,'upipe':2.4,'':.6} if name in UND else .10)); nt=len(p); kind=name if name in UND else 'L' if name=='lead' else 'T' if name in('midT','wheelT','boxs') else 'M'
    if cache is None: cache=rawset(({a.strip('~') for a,_ in placed(kind)} if kind not in UND else set())|{name})
    M=I4 if kind in UND else next((M for q,M in placed(kind) if q==name),T(WB,0,RW)); R=np.array(M.to_3x3()); t=np.array(M.translation); bvh=occluders(kind,cache)
    fp,fn=p.reshape(-1,3),n.reshape(-1,3); key=np.concatenate([np.round(fp,4),np.round(fn,1)+0.],1); uq,ix,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.reshape(-1); wp,wn=fp[ix]@R.T+t,fn[ix]@R.T; ao=shade(wp,wn,bvh)
    if name[:3] in('whe','cap','cou'):                              # it turns: the same shade all round
        r=np.hypot(fp[ix][:,0],fp[ix][:,2]); rn=(fn[ix][:,0]*fp[ix][:,0]+fn[ix][:,2]*fp[ix][:,2])/(r+1e-9); k=np.stack([np.round(r,3),np.round(abs(fp[ix][:,1]),3),np.round(rn,0),np.round(fn[ix][:,1]*np.sign(fp[ix][:,1]),0)],1); _,g=np.unique(k,axis=0,return_inverse=True); g=g.reshape(-1); ao=(np.bincount(g,ao)/np.bincount(g))[g]
    finish(name,OUT,AT,p,n,u,m,wp,wn,ix,iv,ao)
def finish(name,OUT,AT,p,n,u,m,x,wn,ix,iv,ao,place='gear'):
    """dust, colour and sheet coordinates; writes OUT/NAME.npz. x, wn: distinct points with their directions, iv: corner -> point"""
    nt=len(p)
    ao=np.clip(.03+1.02*ao**.92,0,1)
    base=[q.split(':')[0] for q in m]; tile=[GM[b][0] for b in base]; col=np.array([GM[b][1] for b in base]); rough=np.array([GM[b][2] for b in base]); metal=np.array([GM[b][3] for b in base],float); share=np.array([GM[b][4] for b in base])
    no=fbm(x,9.,3)*.5+fbm(x,34.,4)*.35; up=np.clip(wn[:,2],0,1); dn=np.clip(-wn[:,2],0,1); d=np.clip(.85+.26*no+.16*up-.12*dn+.12*(ao-.35)-.10*np.clip(x[:,2]-.75,0,.3)/.3,0,1.05) if place!='floor' else np.clip(.35+.55*no+.30*up+.75*np.exp(-np.maximum(x[:,2],0)/.12)+.5*np.clip(.45-ao,0,1),0,1.4); d=d[iv].reshape(-1,3)*share[:,None]; d=np.clip(d,0,.97)
    A=ao[iv].reshape(-1,3); gr=np.clip((.30-A)*1.6,0,.45)*(share[:,None]>.2); tone=(1+.16*fbm(x,5.,9))[iv].reshape(-1,3); gr=gr*(place!='floor'); DU=DUST if place!='floor' else np.array([.200,.180,.155])
    c=(col[:,None]*(1-d[...,None])+DU*tone[...,None]*d[...,None]); c=c*(1-gr[...,None])+GREASE*gr[...,None]; rough=rough[:,None]+(.86-rough[:,None])*d*.75; metal=metal[:,None]*(1-d*.9)
    W=np.zeros((nt,3,2)); tl=np.array(tile)                   # coordinates on the sheet
    for q in np.unique(tl):
        s=tl==q; a=AT.get(q)
        if q=='dec':
            for r in np.unique(m[s]): z=m==r; v=AT[r.split(':')[1]]; W[z,:,0]=v[0]+u[z][:,:,0]*v[2]; W[z,:,1]=v[1]+(1-u[z][:,:,1])*v[3]
            continue
        if q=='wheel': W[s,:,0]=u[s][:,:,0]; W[s,:,1]=a[1]+np.clip((a[4]-u[s][:,:,1])/(a[4]-a[5]),.004,.996)*a[3]; continue
        if q=='rub' : k=u[s]
        else:
            nn=np.cross(p[s][:,1]-p[s][:,0],p[s][:,2]-p[s][:,0]); ax=np.argmax(abs(nn),1); I=np.array([[1,2],[0,2],[0,1]])[ax]; k=np.take_along_axis(p[s],I[:,None,:].repeat(3,1),2)
        k=k-np.floor(k.min(1)/a[5])[:,None]*a[5]; mn=k.min(1); q_=np.minimum(1,(a[4]-mn).min(1)/((k-mn[:,None]).max((1,2))+1e-9)); k=mn[:,None]+(k-mn[:,None])*q_[:,None,None]; W[s,:,0]=a[0]+np.clip(k[...,0]/a[4],0,1)*a[2]; W[s,:,1]=a[1]+np.clip(1-k[...,1]/a[4],0,1)*a[3]
    os.makedirs(OUT,exist_ok=True); np.savez_compressed(OUT+name+'.npz',p=p.astype('f4'),n=n.astype('f4'),uv=W.astype('f4'),col=c.astype('f4'),ao=A.astype('f4'),rough=np.broadcast_to(rough,A.shape).astype('f4'),metal=np.broadcast_to(metal,A.shape).astype('f4'),base=col.astype('f4')); print(name,'triangles',nt,'points shaded',len(ix),'mean ao %.2f'%ao.mean(),flush=True)
if __name__=='__main__':
    import time; t=time.time()
    for q in sys.argv[1:] or PARTS: build(q)
    print('%.0f s'%(time.time()-t))
