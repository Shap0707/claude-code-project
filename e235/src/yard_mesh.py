"""Track and platform parts: normals, shade in the gaps, dust. usage: yard_mesh.py [names]  -> out/yard/NAME.npz"""
from truck_mesh import *
import yard as Y
OUTY=ROOT+'/out/yard/'; AY=Y.AT; TI=['cast','paint','conc','mach','floorT','floorY','tact','slit','corr','hair','bars','glow','sheet']
def around(name):
    """neighbours that throw shade on a part"""
    R=lambda x=0:('rails',T(x,0,0)); t=lambda x:('tie',T(x,0,0))
    return dict(tie=[R()],weldp=[R()],joint=[R(),t(-.3),t(.3)],coil=[R(),t(-.3),t(.3)],bond=[R(),t(-.6),t(.6)],**{q:[('colA',I4)] for q in('emgA','lcab','yst')}).get(name,[])
def shadeY(P,N,bvh,track,far=2.2):
    o=np.zeros(len(P)); rc=bvh.ray_cast; g=np.random.default_rng(1).random(len(P))*6.283
    for i,(p,n) in enumerate(zip(P,N)):
        a=np.array([0,0,1.]) if abs(n[2])<.9 else np.array([1.,0,0]); u=np.cross(a,n); u/=np.linalg.norm(u)+1e-12; w=np.cross(n,u); c,s=math.cos(g[i]),math.sin(g[i]); D=H[:,0:1]*(u*c+w*s)+H[:,1:2]*(w*c-u*s)+H[:,2:3]*n; q=(p+n*.0014).tolist(); t=0.
        for d in D.tolist():
            if rc(q,d,far)[0] is not None: t+=.05; continue
            if track: t+=1. if d[2]>-.02 else .36
            elif d[2]<-.02: t+=.42
            elif d[2]<.03: t+=.85
            else: y=abs(q[1]+d[1]*(3.55-q[2])/d[2]); t+=.30 if y<4.2 and q[2]<3.5 else 1. if q[2]<3.5 else .25      # under the canopy
        o[i]=t/K
    return o
def rawY(names):
    r={}
    for q in names: mb=Y.rails() if q=='rails' else Y.PARTS[q](); P=np.array([tuple(v) for v in mb.V],'f4'); r[q]=np.array([P[[a[0],a[i],a[i+1]]] for a in mb.F for i in range(1,len(a)-1)])
    return r
def build(name):
    mb=Y.PARTS[name](); tr=name in Y.TRACK; L={'tie':{'tconc':.075,'':.3},'trough':.12,'cat':.6}.get(name) or (.14 if tr else {'cream':.35,'pan':.55,'pw':.5,'pg':.6,'white':.5,'pdw':.32,'stepc':.9,'steel':.45,'bige':.9,'':1.2}); p,n,u,m=split(*raw(mb),L); vs=[];fs=[];b=0; ctx=around(name); c=rawY({q for q,_ in ctx}|{name})
    for q,M in ctx+[(name,I4)]: w=c[q].reshape(-1,3)@np.array(M.to_3x3()).T+np.array(M.translation); vs.append(w); fs.append(np.arange(len(w)).reshape(-1,3)+b); b+=len(w)
    bvh=BVHTree.FromPolygons(np.concatenate(vs).tolist(),np.concatenate(fs).tolist(),all_triangles=True); fp,fn=p.reshape(-1,3),n.reshape(-1,3); key=np.concatenate([np.round(fp,4),np.round(fn,1)+0.],1); uq,ix,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.reshape(-1); x,wn=fp[ix],fn[ix]; ao=shadeY(x,wn,bvh,tr)
    finish(name,OUTY,AY,p,n,u,m,x,wn,ix,iv,ao,'gear' if tr else 'floor')
if __name__=='__main__':
    import time; t=time.time()
    for q in sys.argv[1:] or Y.PARTS: build(q)
    print('%.0f s'%(time.time()-t))
