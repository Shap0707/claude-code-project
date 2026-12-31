"""Assemble the 11-car E235-0 set. usage: build.py glb | blend"""
import sys, os, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gear import *

def srgb(*c): return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
G=srgb(124/255,190/255,88/255)
#        base colour (linear)     metal rough  extras
MATS=dict(
 steel=((.62,.63,.64),1,.34,dict(col='steel_col.jpg',orm='steel_orm.jpg')), steelm=((.55,.56,.57),1,.55,dict(col='steelm_col.jpg',orm='steelm_orm.jpg')), steeld=((.36,.37,.38),1,.42), seam=((.10,.10,.11),.4,.6),
 door=((1,1,1),0,.4,dict(col='door_col.png',orm='door_orm.png',coat=.25)), green=(G,0,.38), black=((.010,.010,.011),0,.32), rubber=((.018,.018,.019),0,.72),
 yellow=(srgb(.98,.78,.10),0,.5), redlens=((.45,.01,.01),0,.15,dict(em=(1,.05,.02),es=.0)), redfl=(srgb(.76,.14,.13),0,.36), seatr=(srgb(.70,.18,.22),0,.85), seatk=(srgb(.22,.23,.24),0,.9), cabt=(srgb(.205,.235,.265),0,.55), desk=(srgb(.63,.64,.61),0,.5), seatb=(srgb(.12,.29,.58),0,.92), cabfl=(srgb(.42,.41,.37),0,.7), lampc=((1,1,1),0,.5,dict(em=(1,.98,.93),es=16.)), pinkfl=(srgb(.86,.33,.58),0,.42), frost=((.80,.80,.78),0,.32,dict(alpha=.46)), doorin=((1,1,1),0,.38,dict(col='doorin.png')), wsill=((.10,.105,.11),.5,.45), castl=((.15,.14,.14),.35,.55), cplr=((.34,.30,.255),.55,.46), galvd=((.24,.245,.25),.6,.5), roof=((.30,.305,.31),.15,.62,dict(col='roof_col.jpg')),
 ac=((.44,.45,.46),0,.45), acd=((.22,.225,.23),.6,.5), white=((.78,.78,.77),0,.35), insul=((.72,.71,.68),0,.18), panto=((.105,.110,.116),.45,.42), pantol=((.40,.41,.42),.8,.38), strip=((.05,.045,.04),.5,.45), copper=((.45,.22,.12),1,.38),
 glass=((.012,.035,.024),0,.03,dict(alpha=.62,glass=(.34,.50,.40))), glassf=((.010,.030,.034),0,.02,dict(alpha=.56,glass=(.40,.54,.54))), glassp=((.6,.65,.65),0,.06,dict(alpha=.22,glass=(.90,.94,.93))), lens=((.6,.6,.6),0,.02,dict(alpha=.12,glass=(.97,.97,.97))),
 fgreen=(G,0,.20,dict(coat=1)), blind=((.030,.055,.075),0,.7), antg=((.10,.115,.13),0,.45), led_rear=((0,0,0),0,.12,dict(emtex='led_rear.png',es=3.6)),
 glassk=((.004,.004,.005),0,.035,dict(coat=1)), front=((1,1,1),0,.16,dict(col='front_col.png',coat=1)), skirt=((.024,.026,.031),0,.46), hose=((.175,.15,.122),0,.66),
 inwall=((.74,.74,.73),0,.42), ceil=((.82,.82,.81),0,.5), floor=((.4,.4,.42),0,.5,dict(col='floor.png')), lamp=((1,1,1),0,.5,dict(em=(1,.98,.93),es=9.)), seat=((1,1,1),0,.9,dict(col='seat.jpg')), seatd=(srgb(.22,.40,.16),0,.8), chrome=((.75,.76,.77),1,.16), chromed=((.30,.31,.32),1,.22), strap=(srgb(.42,.76,.12),0,.40), strapo=(srgb(.97,.68,.08),0,.40), seatg=((1,1,1),0,.9,dict(col='seatg.jpg')), pink=(srgb(.955,.85,.88),0,.42), pink_=(srgb(.93,.70,.72),0,.45), poster=((1,1,1),0,.5,dict(col='poster.jpg')),
 lcd=((0,0,0),0,.2,dict(emtex='lcd.png',es=1.6)), led_side=((0,0,0),0,.25,dict(emtex='led_side.png',es=3.2)), led_front=((0,0,0),0,.12,dict(emtex='led_front.png',es=3.6)), led_run=((0,0,0),0,.25,dict(emtex='led_run.png',es=3.)), decal=((1,1,1),0,.4,dict(col='decals.png',mask=1)),
 cast=((.075,.075,.075),.5,.55), castr=((.085,.072,.064),.3,.72), under=((.070,.073,.078),.1,.55), pipe=((.20,.20,.20),.6,.5), alu=((.50,.51,.52),1,.40), bog=((.095,.100,.106),.1,.48), bogl=((.135,.143,.150),.1,.42), guard=((.42,.46,.50),0,.5), grip=((.125,.122,.118),.0,.95), mesh=((.012,.014,.018),.3,.5), monit=((.30,.32,.33),.1,.42), springs=((.06,.06,.06),.4,.45), damper=((.16,.16,.15),.2,.4), brake=((.10,.07,.05),.3,.8), tread=((.62,.61,.60),1,.20), disc=((.36,.34,.32),1,.36),
 headl=((1,1,1),0,.2,dict(em=(1,.97,.90),es=14.)), taill=((.35,.0,.0),0,.25,dict(em=(1,.03,.01),es=.0)), hood=((.040,.041,.043),0,.78), cabg=(srgb(.70,.71,.70),0,.5), cabd=((.035,.036,.038),0,.6),
 conc=((.44,.43,.40),0,.85), rust=((.14,.065,.035),.3,.8), railtop=((.60,.59,.58),1,.16), railside=((.13,.075,.05),.35,.75), galv=((.50,.52,.53),.9,.45))

def material(name,mode):
    base,met,rough,*x=MATS[name]; x=x[0] if x else {}
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N,L=nt.nodes,nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); out=next(n for n in N if n.type=='OUTPUT_MATERIAL')
    b.inputs['Base Color'].default_value=(*base,1); b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=rough
    def tex(f,nc=False):
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+f,check_existing=True)
        if nc: t.image.colorspace_settings.name='Non-Color'
        return t
    if 'col' in x:
        t=tex(x['col']); L.new(t.outputs['Color'],b.inputs['Base Color'])
        if x.get('mask'): L.new(t.outputs['Alpha'],b.inputs['Alpha'])
    if 'orm' in x:
        t=tex(x['orm'],True); s=N.new('ShaderNodeSeparateColor'); L.new(t.outputs['Color'],s.inputs[0]); L.new(s.outputs[1],b.inputs['Roughness']); L.new(s.outputs[2],b.inputs['Metallic'])
    if 'coat' in x: b.inputs['Coat Weight'].default_value=x['coat']; b.inputs['Coat Roughness'].default_value=.03
    if 'em' in x: b.inputs['Emission Color'].default_value=(*x['em'],1); b.inputs['Emission Strength'].default_value=x['es']
    if 'emtex' in x: L.new(tex(x['emtex']).outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=x['es']
    if 'alpha' in x:
        if mode=='gltf' or 'glass' not in x: b.inputs['Alpha'].default_value=x['alpha']; m.surface_render_method='BLENDED'
        else:
            tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*x['glass'],1); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.012; fr=N.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.52; mx=N.new('ShaderNodeMixShader')
            geo=N.new('ShaderNodeNewGeometry'); mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=1.7 
            L.new(fr.outputs[0],mm.inputs[0]); L.new(mm.outputs[0],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs['Surface'])
    if x.get('mask') and mode=='gltf': m.surface_render_method='DITHERED'
    if mode=='cycles': enrich(name,m,nt,b)
    return m
def enrich(name,m,nt,b):
    """render-only realism: micro bumps, grime gathered in cavities, anisotropy"""
    N,L=nt.nodes,nt.links
    if name in('steel','steelm','ac','steeld'): b.inputs['Anisotropic'].default_value=.15
    if name in('under','bog','roof','cast','castr','bogl','skirt','ac','pipe','hood','springs','railside','acd','conc'):
        dirt=(.045,.034,.026) if name!='roof' else (.10,.098,.095); k={'under':.30,'bog':.28,'bogl':.20,'roof':.40,'skirt':.25,'ac':.30,'conc':.30}.get(name,.5)
        co=N.new('ShaderNodeTexCoord'); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=3.1; n1.inputs['Detail'].default_value=9; n1.inputs['Roughness'].default_value=.68; L.new(co.outputs['Object'],n1.inputs['Vector'])
        ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.12; ao.samples=4
        inv=N.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1.; L.new(ao.outputs['AO'],inv.inputs[1])
        a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; L.new(n1.outputs[0],a.inputs[0]); a.inputs[1].default_value=k*1.1; L.new(inv.outputs[0],a.inputs[2])
        c=N.new('ShaderNodeMath'); c.operation='MULTIPLY'; c.use_clamp=True; L.new(a.outputs[0],c.inputs[0]); c.inputs[1].default_value=k*1.35
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; src=b.inputs['Base Color']; cin=[i for i in mx.inputs if i.type=='RGBA']
        if src.links: L.new(src.links[0].from_socket,cin[0])
        else: cin[0].default_value=src.default_value
        cin[1].default_value=(*dirt,1); L.new(c.outputs[0],mx.inputs[0]); L.new([o for o in mx.outputs if o.type=='RGBA'][0],src)
        r=N.new('ShaderNodeMath'); r.operation='MULTIPLY_ADD'; L.new(c.outputs[0],r.inputs[0]); r.inputs[1].default_value=.35; r.inputs[2].default_value=b.inputs['Roughness'].default_value; L.new(r.outputs[0],b.inputs['Roughness'])
    if name in('steel','steelm','door'):              # soft vertical grime streaks low on the body
        co=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,5,.35); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.6; n1.inputs['Detail'].default_value=7
        L.new(co.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n1.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.80; mr.inputs[3].default_value=0; mr.inputs[4].default_value=.05; L.new(n1.outputs[0],mr.inputs[0])
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; cin=[i for i in mx.inputs if i.type=='RGBA']; src=b.inputs['Base Color']; L.new(src.links[0].from_socket,cin[0]); cin[1].default_value=(.20,.18,.15,1); L.new(mr.outputs[0],mx.inputs[0]); L.new([o for o in mx.outputs if o.type=='RGBA'][0],src)
        # faint oil-canning so long flat panels don't reflect like a mirror
        n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.9; n2.inputs['Detail'].default_value=1; L.new(co.outputs['Object'],n2.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.035; bp.inputs['Distance'].default_value=.02; L.new(n2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])

NUM={1:'Tc',2:"M'",3:'M',4:'Tm',5:"M'",6:'M',7:'T7',8:"M'",9:'M',10:'T',11:'Tc'}
HP=5.003-.116-PZ
def link(name,data,parent,loc=(0,0,0),rot=(0,0,0),col=None):
    o=bpy.data.objects.new(name,data); (col or bpy.context.scene.collection).objects.link(o); o.parent=parent; o.location=loc; o.rotation_euler=rot; return o
def rig(name,data,parent,loc=(0,0,0),rot=(0,0,0)):
    """animated part: pivot empty carries the motion, mesh child keeps whatever offset compression gives it"""
    e=link(name,None,parent,loc,rot); link(name+'_m',data,e); return e
def decals(n,sp):
    m=MB()
    for s in(1,-1):
        S=Side(prof,s); mir=s>0
        flip=n==11
        decal(m,S,'car%d'%n,0.,1.24,.092,mir=mir)
        xn=sp.doors[0]-.82 if sp.cab else sp.doors[3]+.80; decal(m,S,'no%d'%n,xn,2.885 if sp.cab else 2.855,.135,mir=mir)
        zi=2.71 if sp.cab else 2.855; decal(m,S,'pram',sp.doors[0]-1.0,zi,.15,mir=mir); decal(m,S,'wheel',sp.doors[0]-.83,zi,.15,mir=mir)
        if n==4:
            for x in sp.doors: decal(m,S,'cool',x,3.115,.105,mir=mir)
        xi=7.505 if sp.cab else -8.9; decal(m,S,'tou',xi,1.212,.066,mir=mir); decal(m,S,'capL' if sp.cab else 'cap',xi,1.128,.030,mir=mir)
        for x in sp.doors:
            for e in(-1,1): decal(m,S,'door',x+e*.337,2.58,.155,off=.0485,mir=mir)
            decal(m,S,'note',x-.337*s,2.05,.125,off=.0485,mir=mir)
        if sp.cab: decal(m,S,'jrk',9.082,3.232,.205,mir=mir); decal(m,S,'cmk',9.325,1.352,.062,mir=mir); decal(m,S,'2mk',9.350,1.075,.040,mir=mir)
    return m
def assemble(mode='gltf',cars=range(1,12),gear=0,plain=False):
    """gear: level of detail of the running gear (0 = full); None leaves it out, the viewer brings its own"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats={k:material(k,mode) for k in MATS}; t=time.time(); info={}
    def M(name,mb,ang=38): me=mb.mesh(name,mats,ang); me.calc_loop_triangles(); info[name]=len(me.loop_triangles); return me
    SP={'mid':Spec('mid'),'Tc':Spec('Tc'),'old':Spec('T',True)}
    P={}
    for k,sp in SP.items():
        s=shell(sp)
        if k=='Tc': s.add(cabfront()); 
        P['shell_'+k]=M('shell_'+k,s); P['int_'+k]=M('interior_'+k,interior(sp)) ; d=doors(sp); [P.__setitem__('door%s_'%q+k,M('door%s_'%q+k,d[i])) for i,q in enumerate('ABCD')]
    P['cab']=M('cab',cab()); P['signF']=M('sign_front',frontsign(False)); P['signR']=M('sign_rear',frontsign(True))
    for k in('mid','Tc','M','M2','ant','old'):
        g=MB(); rs=Spec('Tc') if k=='Tc' else Spec('mid'); rs.kind='M' if k in('M','M2') else rs.kind; rs.flip=k=='old'; roofcommon(g,rs)
        if k=='Tc': roofcab(g)
        if k in('M','M2'): pantobase(g,PX,1)
        if k in('ant','old'):
            for x in(3.55,5.58): cone(g,x,.33)
        if k=='M2': pantobase(g,-PX,-1,True)
        P['roof_'+k]=M('roofgear_'+k,g)
    P['gps1']=M('aerials_1',gps(-6.27)); P['gps11']=M('aerials_11',gps(2.02))
    import under as UF
    for k in('M',"M'",'Tc','T','Tm','T7'): P['under_'+k]=M('underfloor_lettering_'+k,UF.parts(k)[1])
    if gear is not None: import truck_bpy as TB; GM_=TB.Mats(plain); GC={}
    P['gang']=M('gangway',gangway())
    lo,up,hd=pantoarm(); l2=MB(); l2.add(lo,Matrix.Rotation(math.pi,4,'Z')); P['plo']=M('panto_lower',l2); P['pup']=M('panto_upper',up); P['phd']=M('panto_head',hd)
    root=link('E235_Yamanote',None,None)
    for n in cars:
        k=NUM[n]; sk='Tc' if k=='Tc' else 'old' if n==10 else 'mid'; sp=SP[sk]
        c=link(f'car{n:02d}',None,root,((6-n)*20,0,0),(0,0,math.pi if n==11 else 0)); pre=f'c{n:02d}_'
        link(pre+'shell',P['shell_'+sk],c); link(pre+'interior',P['int_'+sk],c); [rig(pre+'door'+q,P['door%s_'%q+sk],c) for q in 'ABCD']; link(pre+'decals',M('decals_%02d'%n,decals(n,sp)),c)
        if sk=='Tc': link(pre+'cab',P['cab'],c); link(pre+'sign',P['signR' if n==11 else 'signF'],c)
        link(pre+'roof',P['roof_'+('Tc' if k=='Tc' else 'M2' if n==6 else 'M' if k=='M' else 'ant' if n==2 else 'old' if n==10 else 'mid')],c)
        if sk=='Tc': link(pre+'aerial',P['gps%d'%n],c)
        if P['under_'+k].polygons: link(pre+'underd',P['under_'+k],c)
        if gear is not None:
            q=UF.KINDS[k]; GC.setdefault(q,None); GC[q]=GC[q] or TB.gmesh(q,GM_,gear); link(pre+'under',GC[q],c); TB.hang(link,rig,pre,c,'M' if k in('M',"M'") else 'Tc' if k=='Tc' else 'T',GM_,GC,gear)
        if k=='M':
            for sg,up_ in(((1,True),(-1,False)) if n==6 else((1,True),)):
                r=link(pre+'panto'+('' if up_ else 'R'),None,c,(sg*(PX-.05),0,PZ),(0,0,math.pi if sg>0 else 0)); a,b_=pantopose(HP if up_ else .0)
                kx,kz=-A1*math.cos(a),A1*math.sin(a); rig(pre+'plo'+('' if up_ else 'R'),P['plo'],r,(0,0,0),(0,a,0)); rig(pre+'pup'+('' if up_ else 'R'),P['pup'],r,(kx,0,kz),(0,-b_,0)); rig(pre+'phd'+('' if up_ else 'R'),P['phd'],r,(kx+A2*math.cos(b_),0,kz+A2*math.sin(b_)))
        if n<11 and n+1 in cars: link('gang%02d'%n,P['gang'],root,((6-n)*20-10,0,0))
    print('built in %.1fs'%(time.time()-t)); tot=0
    for o in bpy.data.objects:
        if o.type=='MESH': tot+=info.get(o.data.name,len(o.data.polygons))
    print('unique tris',sum(info.values()),'scene tris',tot); print(info)
    return root,mats
def trackkit(mats):
    r=link('TRACK',None,None)
    m=MB(); 
    for y in(-.566,.566): rail(m,20,y)
    link('trk_rail',m.mesh('trk_rail',mats),r)
    m=MB(); sleeper(m,0); link('trk_sleeper',m.mesh('trk_sleeper',mats),r)
    m=MB(); mast(m); link('trk_mast',m.mesh('trk_mast',mats),r)
    m=MB(); wires(m,50); link('trk_wire',m.mesh('trk_wire',mats),r)
    return r
if __name__=='__main__':
    what=sys.argv[1]
    if what in('glb','web'):                                  # web: without running gear, that comes from gear.json
        root,mats=assemble('gltf',gear=0 if what=='glb' else None); trackkit(mats); f=ROOT+('/out/raw.glb' if what=='glb' else '/out/raw_web.glb')
        bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',export_yup=True,export_apply=False,export_cameras=False,export_lights=False,export_animations=False,export_image_format='AUTO')
        print(os.path.getsize(f)/1e6,'MB')
    if what=='blend':
        root,mats=assemble('cycles'); trackkit(mats); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/out/E235_Yamanote_11cars.blend',compress=True); print(os.path.getsize(ROOT+'/out/E235_Yamanote_11cars.blend')/1e6,'MB')
