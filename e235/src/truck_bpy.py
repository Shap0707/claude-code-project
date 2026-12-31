"""Finished running-gear parts as Blender meshes, for the GLB, the .blend and the USDZ. Same corners and levels of detail as the viewer."""
from truck_mesh import *
from PIL import Image
PK=json.load(open(OUT+'pack.json')); BIN=np.memmap(OUT+'pack.bin',np.uint8,'r'); REC={m['name']:m for m in PK['meta']}; TI=['cast','paint','rub','mach','mesh']; DEC=PK['dec']
def tiles():
    """one period of every tiled surface as a picture of its own"""
    for n,i in(('gear_col.jpg',''),('gear_nrm.jpg','_n')):
        im=Image.open(TEX+n); W,H=im.size
        for q in TI:
            a=AT[q]; f=a[5]/a[4]; m=(1-f)/2; x,y,w,h=a[0]*W,a[1]*H,a[2]*W,a[3]*H; im.crop((round(x+w*m),round(y+h*m),round(x+w*(m+f)),round(y+h*(m+f)))).resize((512,512),3).save(TEX+f'g_{q}{i}.jpg',quality=90)
FIN=[(.68,0.),(.46,0.),(.25,0.),(.36,1.)]
class Mats:
    """materials made when first needed: one for each kind of surface and finish"""
    def __init__(s,plain=False): s.d={}; s.plain=plain
    def get(s,tile,fin):
        k=(tile,fin)
        if k in s.d: return s.d[k]
        m=bpy.data.materials.new(('gear_%s_%d'%k) if not s.plain else 'gear_%d'%fin); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; b=next(q for q in N if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value,b.inputs['Metallic'].default_value=FIN[fin]; im=lambda f,nc=False:(lambda i:(setattr(i.colorspace_settings,'name','Non-Color') if nc else None,i)[1])(bpy.data.images.load(TEX+f,check_existing=True))
        t=N.new('ShaderNodeTexImage'); col=b.inputs['Base Color']
        if s.plain: t.image=im('gear_ramp.png'); t.extension='EXTEND'; L.new(t.outputs[0],col)
        else:
            t.image=im('gear_col.jpg' if tile=='sheet' else f'g_{tile}.jpg'); a=N.new('ShaderNodeVertexColor'); a.layer_name='Color'; x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; i=[q for q in x.inputs if q.type=='RGBA']; L.new(t.outputs[0],i[0]); L.new(a.outputs[0],i[1]); L.new([q for q in x.outputs if q.type=='RGBA'][0],col)
            y=N.new('ShaderNodeTexImage'); y.image=im('gear_nrm.jpg' if tile=='sheet' else f'g_{tile}_n.jpg',True); q=N.new('ShaderNodeNormalMap'); q.inputs[0].default_value=.8; L.new(y.outputs[0],q.inputs[1]); L.new(q.outputs[0],b.inputs['Normal'])
        s.d[k]=m; return m
HUE=np.array([.205,.125,.092]); HUE=HUE/HUE.dot([.25,.62,.13])
def ramp():
    """brightness across, grey to rust-brown upwards: every colour of the running gear on one small picture"""
    x=np.linspace(0,1,256)[None,:,None]**2; t=np.linspace(0,1,64)[:,None,None]; c=x*(1-t+HUE*t); c=np.clip(c,0,1); s=np.where(c<.0031308,12.92*c,1.055*c**(1/2.4)-.055); Image.fromarray((s[::-1]*255).round().astype('uint8')).save(TEX+'gear_ramp.png')
def records(name,lod=0):
    r=REC[name]; v=np.array(BIN[r['v']:r['v']+r['n']*20]).reshape(-1,20); I=np.array(BIN[r['i']:r['i']+r['t']*12]).view('<u4') if not lod else np.fromfile(OUT+f'lod_{name}_{lod}.bin','<u4'); I=I.reshape(-1,3).astype(int)
    q=v[:,:6].copy().view('<i2').astype(float)/r['sc']; p=np.stack([q[:,0],-q[:,2],q[:,1]],1); n=v[:,8:11].copy().view(np.int8).astype(float)/127; n=np.stack([n[:,0],-n[:,2],n[:,1]],1); uv=v[:,12:16].copy().view('<u2').astype(float)/65535; c=(v[:,16:19]/255.)**2; code=v[:,19]/255.; return p,n,uv,c,code,v[:,11]/255.,I
def gmesh(name,mats,lod=0,gain=1.35):
    mir=name[-1]=='~'; p,n,uv,c,code,ao,I=records(name.strip('~'),lod); used,I2=np.unique(I,return_inverse=True); I=I2.reshape(-1,3); p,n,uv,c,code,ao=[a[used] for a in(p,n,uv,c,code,ao)]
    if mir: p,n=p*FL,n*FL; I=I[:,::-1]
    key=np.round(p,5); u,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); F=iv[I]; ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); F=F[ok]; I=I[ok]; F,ix=np.unique(np.sort(F,1),axis=0,return_index=True); ix.sort(); I=I[ix]; F=iv[I]
    me=bpy.data.meshes.new(name.replace('~','_m')+('_lod%d'%lod if lod else '')); me.from_pydata(u.tolist(),[],F.tolist()); m=len(F); til=np.where(uv[I[:,0],1]>.9995,np.round(uv[I[:,0],0]*16).astype(int),-1); cd=code[I].mean(1); ro=np.where(cd<.5,cd*2,cd*2-1); fin=np.where(cd<.5,3,np.where(ro>.55,0,np.where(ro>.36,1,2)))
    shade=np.clip(.04+ao**.62,0,1); W=np.zeros((m,3,2)); q=p[I]
    if mats.plain:
        w=np.clip(c*shade[:,None]*gain,0,1); l=np.maximum(w@np.array([.25,.62,.13]),1e-4); t=np.clip((w[:,0]/l-1)/(HUE[0]-1),0,1); t[uv[:,1]<.9995]*=1; W[...,0]=np.clip(np.sqrt(l),.004,.996)[I]; W[...,1]=(.01+.98*t)[I]; til[:]=0
    else:
        nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); ax=np.argmax(abs(nn),1); J=np.array([[1,2],[0,2],[0,1]])[ax]; k=np.take_along_axis(q,J[:,None,:].repeat(3,1),2); per=np.array([AT[a][5] for a in TI]+[1.])[til]; W=k/per[:,None,None]; W-=np.floor(W.min((0,1)) if m else 0); s=til<0; r=uv[I[s]].copy()
        if mir:
            cc=r.mean(1)
            for x,y,w,h in DEC: b=(cc[:,0]>x)&(cc[:,0]<x+w)&(cc[:,1]>y)&(cc[:,1]<y+h); r[b,:,0]=2*x+w-r[b,:,0]
        r[...,1]=1-r[...,1]; W[s]=r
    kinds,mi=np.unique(np.stack([til,fin],1),axis=0,return_inverse=True); [me.materials.append(mats.get(TI[a] if a>=0 else 'sheet',int(b))) for a,b in kinds]; me.polygons.foreach_set('material_index',mi.reshape(-1).astype('i4')); me.polygons.foreach_set('use_smooth',np.ones(m,bool)); w=me.uv_layers.new(name='UVMap'); w.data.foreach_set('uv',W.astype('f4').ravel())
    if not mats.plain: a=me.color_attributes.new('Color','BYTE_COLOR','CORNER'); cc=np.clip(c*shade[:,None]*gain,0,1)[I].reshape(-1,3); a.data.foreach_set('color',np.concatenate([cc,np.ones((len(cc),1))],1).astype('f4').ravel()); me.color_attributes.active_color=a
    me.normals_split_custom_set(n[I].reshape(-1,3).tolist()); me.update(); return me
def hang(link,rig,pre,car,kind,mats,cache,lod=0,skip=()):
    """running gear and cases of one car. kind: M or T, 'Tc' for the driving trailers"""
    get=lambda q: cache.setdefault(q,gmesh(q,mats,lod) if q not in cache else None)
    for i,x in enumerate((6.9,-6.9)):
        b=link(pre+'bogie%d'%i,None,car,(x,0,0),(0,0,0 if i==0 else math.pi)); k='M' if kind=='M' else 'L' if kind=='Tc' and i==0 else 'T'; n={}; W=[]
        for q,M in placed(k):
            if q in skip: continue
            if q[:5]=='wheel': W.append((M,[(q,I4)])); continue
            if q=='cap': W[-1][1].append((q,W[-1][0].inverted()@M)); continue
            n[q]=n.get(q,0)+1; o=link(pre+'b%d_%s%d'%(i,q.replace('~','m'),n[q]),get(q),b); o.matrix_local=M
        for M,L in W:
            e=(1 if i==0 else -1)*M.translation.x; j=0 if e>0 else 1; r=link(pre+'wheel%d%d'%(i,j),None,car,(x+e,0,RW))
            for a,(q,N_) in enumerate(L): o=link(pre+'w%d%d_%s%d'%(i,j,q,a),get(q),r); o.matrix_local=(Matrix.Rotation(math.pi,4,'Z') if i else I4)@N_
if __name__=='__main__': tiles(); ramp(); print('tiles, ramp')
