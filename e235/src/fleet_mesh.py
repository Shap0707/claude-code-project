"""The other trains: normals, shade, colour. usage: fleet_mesh.py [names] -> out/fleet/NAME.npz"""
from truck_mesh import raw,split,fbm,BVHTree
import sys,time,os
from fleet import *
OUTF=ROOT+'/out/fleet/'; os.makedirs(OUTF,exist_ok=True); K_=36; Hs=[]
for i in range(K_): u=(i+.5)/K_; t=i*2.399963; r=math.sqrt(u); Hs.append((r*math.cos(t),r*math.sin(t),math.sqrt(1-u)))
Hs=np.array(Hs); IN={k for k,v in GM.items() if v[2]==0}|{'dhl','dtl'}
def shadeF(P,N,bvh,far=1.6,low=.98):
    """share of sky and ground seen by a point of the outside"""
    o=np.zeros(len(P)); rc=bvh.ray_cast; g=np.random.default_rng(1).random(len(P))*6.283
    off=np.where((np.abs(N[:,2])<.85)&(P[:,2]>low)&((np.abs(P[:,1])>1.24)|(P[:,0]>9.3)),.045,.004)    # flat skin: what stands out a few millimetres must not stain it
    for i,(p,n) in enumerate(zip(P,N)):
        a=np.array([0,0,1.]) if abs(n[2])<.9 else np.array([1.,0,0]); u=np.cross(a,n); u/=np.linalg.norm(u)+1e-12; w=np.cross(n,u); c,s=math.cos(g[i]),math.sin(g[i]); D=Hs[:,0:1]*(u*c+w*s)+Hs[:,1:2]*(w*c-u*s)+Hs[:,2:3]*n; q=(p+n*off[i]).tolist(); t=0.
        for d in D.tolist():
            if rc(q,d,far)[0] is None: t+=1. if d[2]>-.02 else .20+.65*min(1,max(0,q[2])/1.3) if abs(q[1])>1.2 else .16
        o[i]=t/K_
    return o
def build(name):
    mb=PARTS[name](); 
    if not mb.F: print(name,'empty'); return
    gl=name[-1]=='_'; tg=name in TAGS; big=name in('am','ac','bm','bc','cm','cc','gm','gn','sm','so','sg','sc'); L=1.1 if big else .22 if name[:2]=='bf' else .45 if name[0]=='u' or name=='pan' else .7
    p,n,u,m=raw(mb,38); 
    if not(gl or tg): p,n,u,m=split(p,n,u,m,L)
    if gl: m=np.array(['black']*len(p))
    base=[q.split(':')[0] for q in m]; nt=len(p); fp,fn=p.reshape(-1,3),n.reshape(-1,3); inside=np.repeat(np.array([b in IN for b in base]),3); ao=np.ones(len(fp))
    if not(gl or tg):
        vs=np.array([tuple(v) for v in mb.V]); fs=[[a[0],a[i],a[i+1]] for a in mb.F for i in range(1,len(a)-1)]; bvh=BVHTree.FromPolygons(vs.tolist(),fs,all_triangles=True); key=np.concatenate([np.round(fp,3),np.round(fn,1)+0.],1); uq,ix,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); iv=iv.reshape(-1); w=inside[ix]; a=np.zeros(len(ix)); a[~w]=np.clip(.04+1.04*shadeF(fp[ix][~w],fn[ix][~w],bvh,low=.835 if name in('sc','so','sm','sg') else .98)**.9,0,1); ao=a[iv]
    ao[inside]=0
    col=np.array([GM[b][1] for b in base],float); rough=np.array([GM[b][2] or .03 for b in base]); metal=np.array([GM[b][3] for b in base],float); C=np.repeat(col[:,None],3,1).reshape(-1,3)
    # light of the saloon: strong on seats and floor under the lamps, weaker towards the lower walls
    li=np.clip(.62+.30*fn[:,2]+.16*(fp[:,2]-2.0),.25,1.); keep=np.repeat(np.array([b in('lamp','dhl','dtl','iscr') for b in base]),3); C[inside&~keep]*=li[inside&~keep][:,None]
    if big: # rain marks and brake dust: more towards the foot, a film on the roof
        z=fp[:,2]; d=np.clip(.16*np.exp(-np.maximum(z-1.0,0)/.22)+.05*fbm(fp*np.array([1,1,.18]),5.,3)+.10*np.clip(fn[:,2],0,1),0,.35); d[inside]=0; D_=np.array([.17,.135,.11]); C=C*(1-d[:,None])+D_*d[:,None]
    W=np.zeros((nt,3,2)); tl=np.array([GM[b][0] for b in base])
    for q in np.unique(tl):
        s=tl==q
        if q=='dec':
            for r in np.unique(m[s]): z=m==r; v=AT[r.split(':')[1]]; W[z,:,0]=v[0]+u[z][:,:,0]*v[2]; W[z,:,1]=v[1]+(1-u[z][:,:,1])*v[3]
        else: W[s]=(TI.index(q)/16,1.)
    np.savez_compressed(OUTF+name+'.npz',p=p.astype('f4'),n=n.astype('f4'),uv=W.astype('f4'),col=C.reshape(-1,3,3).astype('f4'),ao=ao.reshape(-1,3).astype('f4'),rough=np.repeat(rough[:,None],3,1).astype('f4'),metal=np.repeat(metal[:,None],3,1).astype('f4')); print(name,'triangles',nt,'x %.2f..%.2f z %.2f..%.2f'%(fp[:,0].min(),fp[:,0].max(),fp[:,2].min(),fp[:,2].max()),flush=True)
if __name__=='__main__':
    t=time.time()
    for q in sys.argv[1:] or PARTS: build(q)
    print('%.0f s'%(time.time()-t))
