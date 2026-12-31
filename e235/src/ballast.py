"""Ballast: crushed stone modelled piece by piece, then one repeating tile of 1.6 m: colour with the shade in the gaps, direction and height.
writes tex/ballast_col.jpg, tex/ballast_nrm.jpg (red, green = slope along x and y, blue = height over .055 m)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh,random,math,numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX=ROOT+'/tex/'; T=1.6; N=1024; HR=.055
# colours after photographs near Yurakucho (sRGB of sunlit stone tops about 150,112,92): rust-red dust over grey andesite
PAL=[((.150,.098,.072),5),((.190,.128,.096),5),((.120,.084,.066),4),((.225,.160,.124),3),((.170,.138,.118),3),((.105,.088,.078),2),((.290,.235,.200),1.2),((.080,.062,.054),1.6),((.235,.222,.205),3.2),((.165,.158,.150),3.0),((.330,.310,.282),1.8)]
def rock(rnd,sub=2):
    """a broken stone: ball cut by random planes"""
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); pl=[]
    for _ in range(9):
        z=rnd.uniform(-1,1); t=rnd.uniform(0,6.283); r=math.sqrt(1-z*z); pl.append((r*math.cos(t),r*math.sin(t),z,rnd.uniform(.45,.78)))
    sx,sy,sz=rnd.uniform(.85,1.25),rnd.uniform(.70,1.0),rnd.uniform(.55,.85)
    for v in bm.verts:
        c=v.co
        for a,b,d,h in pl:
            q=c.x*a+c.y*b+c.z*d
            if q>h: c.x-=a*(q-h); c.y-=b*(q-h); c.z-=d*(q-h)
        c.x*=sx; c.y*=sy; c.z*=sz
    return bm
def rocks(n,seed=5,sub=2):
    rnd=random.Random(seed); r=[]
    for k in range(n): bm=rock(rnd,sub); me=bpy.data.meshes.new('rock%d'%k); bm.to_mesh(me); bm.free(); r.append(me)
    return r
def finish(c,n,z):
    """grit on the stones, then the two pictures"""
    from texnoise import noise
    a=noise(N,N,(128,128),3,21,.7)-.5; b=noise(N,N,(9,9),4,22)-.5; c=c*(1+.34*a+.18*b)[...,None]; c=np.clip(c*1.06,0,1); s=np.where(c<.0031308,12.92*c,1.055*c**(1/2.4)-.055); Image.fromarray((s*255).round().astype('uint8')).save(TEX+'ballast_col.jpg',quality=88,subsampling=0)
    q=np.clip(n/np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6),-1,1); gy,gx=np.gradient(a); q[...,0]-=gx*1.6; q[...,1]+=gy*1.6; h=np.clip(1+z/HR,0,1); o=np.stack([q[...,0]*.5+.5,q[...,1]*.5+.5,h],2); Image.fromarray((np.clip(o,0,1)*255).round().astype('uint8')).save(TEX+'ballast_nrm.jpg',quality=80,subsampling=0); print('mean colour',(s.mean((0,1))*255).round(),'height mean %.3f, %.3f..%.3f'%(h.mean(),*np.quantile(h,[.02,.98])),os.path.getsize(TEX+'ballast_col.jpg'),os.path.getsize(TEX+'ballast_nrm.jpg'))
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; import addon_utils; addon_utils.enable('cycles'); s.render.engine='CYCLES'; c=s.cycles; c.samples=int(sys.argv[1]) if len(sys.argv)>1 else 48; c.use_denoising=True; c.max_bounces=3; c.diffuse_bounces=3
    s.render.resolution_x=s.render.resolution_y=N; s.view_settings.view_transform='Raw'; me=rocks(16,sub=3); mats=[]
    for (q,w) in PAL:
        m=bpy.data.materials.new('p'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; o=nt.nodes.new('ShaderNodeObjectInfo'); t=nt.nodes.new('ShaderNodeTexCoord'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.6; no.inputs['Detail'].default_value=6; no.inputs['Roughness'].default_value=.68; ad=nt.nodes.new('ShaderNodeVectorMath'); ad.operation='ADD'; nt.links.new(t.outputs['Object'],ad.inputs[0]); nt.links.new(o.outputs['Random'],ad.inputs[1]); nt.links.new(ad.outputs[0],no.inputs['Vector']); r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.30; e[1].position=.72; e[0].color=(*[v*.62 for v in q],1); e[1].color=(*[min(1,v*1.42) for v in q],1); nt.links.new(no.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); mats.append(m)
    rnd=random.Random(3); wt=[w for _,w in PAL]; pool=[]
    for a in me:
        for m in mats: k=a.copy(); k.materials.append(m); pool.append((k,wt[mats.index(m)]))
    W=[w for _,w in pool]; pool=[k for k,_ in pool]; n=0
    # grid with jitter keeps the density even; large stones first, small ones fill the gaps lower down
    for layer,(st,rr,z0,z1) in enumerate([(.024,(.016,.026),-.034,-.016),(.034,(.017,.030),-.022,-.002),(.020,(.007,.013),-.032,-.012)]):
        g=round(T/st)
        for i in range(g):
            for j in range(g):
                if layer==1 and rnd.random()<.22: continue
                x,y=(i+rnd.random())*T/g,(j+rnd.random())*T/g; r=rnd.uniform(*rr); e=(rnd.uniform(0,6.3),rnd.uniform(0,6.3),rnd.uniform(0,6.3)); a=rnd.choices(pool,W)[0]; z=rnd.uniform(z0,z1)-r*.55
                for dx in(-T,0,T):
                    for dy in(-T,0,T):
                        if -.05<x+dx<T+.05 and -.05<y+dy<T+.05: q=bpy.data.objects.new('b',a); q.location=(x+dx,y+dy,z); q.rotation_euler=e; q.scale=(r,r,r); s.collection.objects.link(q); n+=1
    f=bpy.data.meshes.new('f'); f.from_pydata([(-1,-1,-.060),(3,-1,-.060),(3,3,-.060),(-1,3,-.060)],[],[(0,1,2,3)]); f.materials.append(mats[7]); s.collection.objects.link(bpy.data.objects.new('f',f))
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
    cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); s.collection.objects.link(cam); s.camera=cam; cam.location=(T/2,T/2,3); cd.type='ORTHO'; cd.ortho_scale=T
    vl=s.view_layers[0]; vl.use_pass_normal=True; vl.use_pass_position=True; s.render.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(s.render.image_settings,'media_type') else 'IMAGE'; s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; s.render.image_settings.color_depth='32'; import tempfile; tmp=tempfile.mkdtemp(); s.render.filepath=tmp+'/b.exr'; bpy.ops.render.render(write_still=True)
    import OpenEXR; fl=OpenEXR.File(tmp+'/b.exr',separate_channels=True); ex={k:v for q in fl.parts for k,v in q.channels.items()}; print(n,'stones'); g=lambda k,l: np.stack([np.asarray(next(v.pixels for q,v in ex.items() if q.endswith(k+'.'+e)),float) for e in l],-1)
    c,nn,po=g('Combined','RGB'),g('Normal','XYZ'),g('Position','XYZ')
    np.savez_compressed(ROOT+'/out/ballast.npz',c=c.astype('f4'),n=nn.astype('f4'),z=po[...,2].astype('f4')); finish(c,nn,po[...,2])
