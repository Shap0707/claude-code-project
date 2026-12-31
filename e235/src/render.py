"""Cycles stills. usage: render.py shot [width] [samples] [cars]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build import *
import addon_utils
SH={}
def look(cam,p,t,lens,fstop=0,focus=None,shift=(0,0)):
    cam.location=p; cam.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens; cam.data.clip_end=3000; cam.data.shift_x,cam.data.shift_y=shift
    if fstop: cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=fstop; cam.data.dof.focus_distance=(V(focus or t)-V(p)).length
def setup(w,h,spp):
    s=bpy.context.scene; addon_utils.enable('cycles'); s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
    try: c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    except Exception as e: print('denoise n/a',e)
    c.max_bounces=10; c.transparent_max_bounces=24; c.glossy_bounces=5; c.diffuse_bounces=4; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.threads_mode='AUTO'; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); s.collection.objects.link(cam); s.camera=cam; return s,cam
def sky(el=38,rot=200,strength=.12,sun=1.,ex=0):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; b=N['Background']; t=N.new('ShaderNodeTexSky')
    print([e.identifier for e in t.bl_rna.properties['sky_type'].enum_items]); t.sun_elevation=math.radians(el); t.sun_rotation=math.radians(rot); t.sun_intensity=sun; t.sun_size=math.radians(1.2)
    L.new(t.outputs[0],b.inputs[0]); b.inputs[1].default_value=strength; bpy.context.scene.view_settings.exposure=ex; return t
if __name__=='__main__':
    shot=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 960; spp=int(sys.argv[3]) if len(sys.argv)>3 else 24
    cars={'front':[1],'side':[1,2],'roof':[3],'bogie':[2],'face':[1],'under':[3],'gap':[1,2],'cab':[1],'int':[2],'car10':[10,11],'tc':[1],'pri':[2],'free':[2],'sideL':[3,4],'desk':[1]}.get(shot,[1])
    root,mats=assemble('cycles',cars); s,cam=setup(W,int(W*.5625),spp); sky(ex=-1.0)
    me=MB(); me.f([(-400,-400,-.35),(400,-400,-.35),(400,400,-.35),(-400,400,-.35)],'conc'); link('g',me.mesh('g',mats),None)
    m=MB(); rail(m,300,.566,x0=-150); rail(m,300,-.566,x0=-150); link('r',m.mesh('r',mats),None)
    X=(6-cars[0])*20
    {'front':lambda:look(cam,(X+21,8.5,2.2),(X+5.8,.2,2.0),50),
     'face':lambda:look(cam,(X+19,.8,2.0),(X+9.8,0,1.95),70),
     'side':lambda:look(cam,(X-5,-24,2.0),(X-5,0,1.9),40),
     'roof':lambda:look(cam,(X-9,-7.5,7.6),(X+2.5,0,3.5),32),
     'bogie':lambda:look(cam,(X+9.6,-5.2,1.1),(X+6.7,-.9,.75),45),
     'under':lambda:look(cam,(X+5,-7.5,1.0),(X-1,-1,.9),32),
     'gap':lambda:look(cam,(X-6,-5.5,2.4),(X-11,-.8,2.0),35),
     'cab':lambda:look(cam,(X+12.6,1.6,2.9),(X+9.2,.3,2.3),40),
     'int':lambda:look(cam,(X-5.6,.0,2.55),(X+6,.0,2.15),21),
     'tc':lambda:look(cam,(X+3.5,-15.5,2.1),(X+3.5,0,2.0),30),
     'pri':lambda:look(cam,(X-7.35,.55,2.72),(X-9.4,-1.0,2.0),18),
     'free':lambda:look(cam,(X-6.6,.0,2.60),(X-9.6,-.12,2.05),17),
     'sideL':lambda:look(cam,(X-6,14.5,1.9),(X-6,0,1.75),24),
     'desk':lambda:look(cam,(X+7.80,-.25,2.72),(X+9.6,.30,2.28),17),
     'car10':lambda:look(cam,(-78,-15,3.2),(-88,0,2.2),35)}[shot]()
    s.render.filepath=ROOT+f'/out/p_{shot}.png'; bpy.ops.render.render(write_still=True)
