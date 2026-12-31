"""Cycles-only surroundings: ballast, second track, masts, platform-side wall, city."""
from build import *
import random
def stones(mats,n=7):
    r=[]; rnd=random.Random(5)
    for k in range(n):
        import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
        for v in bm.verts: v.co=V((v.co.x*rnd.uniform(.7,1.15),v.co.y*rnd.uniform(.6,1.0),v.co.z*rnd.uniform(.5,.85)))*rnd.uniform(.82,1.12)
        me=bpy.data.meshes.new('stone%d'%k); bm.to_mesh(me); bm.free(); me.materials.append(mats['stone']); o=bpy.data.objects.new('stone%d'%k,me); r.append(o)
    c=bpy.data.collections.new('stones'); [c.objects.link(o) for o in r]; return c
def stonemat():
    m=bpy.data.materials.new('stone'); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; oi=N.new('ShaderNodeObjectInfo'); cr=N.new('ShaderNodeValToRGB')
    e=cr.color_ramp.elements; e[0].color=(.060,.054,.048,1); e[1].color=(.30,.285,.265,1); x=e.new(.45); x.color=(.15,.135,.12,1); x=e.new(.8); x.color=(.20,.155,.115,1)
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=5; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; ci=[i for i in mx.inputs if i.type=='RGBA']; mx.inputs[0].default_value=.6
    L.new(oi.outputs['Random'],cr.inputs[0]); L.new(cr.outputs[0],ci[0]); L.new(n.outputs[1],ci[1]); L.new([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.86; return m
def scatter(name,col,quads,dens,size,mats,seed=1):
    """geometry-nodes scatter of the stone collection over quads"""
    m=MB(); [m.f(q,'ballastbed') for q in quads]; o=link(name,m.mesh(name,mats),None)
    g=bpy.data.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N,L=g.nodes,g.links
    i=N.new('NodeGroupInput');u=N.new('NodeGroupOutput');d=N.new('GeometryNodeDistributePointsOnFaces');d.inputs['Density'].default_value=dens;d.inputs['Seed'].default_value=seed
    c=N.new('GeometryNodeCollectionInfo');c.inputs[0].default_value=col;c.inputs['Separate Children'].default_value=True;c.inputs['Reset Children'].default_value=True
    p=N.new('GeometryNodeInstanceOnPoints');p.inputs['Pick Instance'].default_value=True
    r=N.new('FunctionNodeRandomValue');r.data_type='FLOAT_VECTOR';r.inputs[1].default_value=(6.3,6.3,6.3)
    s=N.new('FunctionNodeRandomValue');s.data_type='FLOAT';fs=[q for q in s.inputs if q.type=='VALUE'];fs[0].default_value=size*.55;fs[1].default_value=size*1.25
    j=N.new('GeometryNodeJoinGeometry');L.new(i.outputs[0],d.inputs[0]);L.new(d.outputs[0],p.inputs['Points']);L.new(c.outputs[0],p.inputs['Instance']);L.new([q for q in r.outputs if q.type=='VECTOR'][0],p.inputs['Rotation']);L.new([q for q in s.outputs if q.type=='VALUE'][0],p.inputs['Scale']);L.new(p.outputs[0],j.inputs[0]);L.new(i.outputs[0],j.inputs[0]);L.new(j.outputs[0],u.inputs[0])
    o.modifiers.new('s','NODES').node_group=g; return o
def simple(name,col,rough=.8,met=0,em=0,emc=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=met
    if em: b.inputs['Emission Color'].default_value=(*(emc or col),1); b.inputs['Emission Strength'].default_value=em
    return m
def facade(name,wall,night):
    m=bpy.data.materials.new(name); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeUVMap'); br=N.new('ShaderNodeTexBrick')
    br.offset=0; br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=2.4; br.inputs['Row Height'].default_value=3.4; br.inputs['Mortar Size'].default_value=.55; br.inputs['Mortar Smooth'].default_value=.02
    br.inputs['Color1'].default_value=(.030,.042,.055,1); br.inputs['Color2'].default_value=(.10,.13,.16,1); br.inputs['Mortar'].default_value=(*wall,1); L.new(tc.outputs[0],br.inputs[0]); L.new(br.outputs[0],b.inputs['Base Color'])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.10; mr.inputs[4].default_value=.85; L.new(br.outputs[1],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
    if night:
        wn=N.new('ShaderNodeTexBrick'); 
        for k in('Scale','Brick Width','Row Height','Mortar Size','Mortar Smooth'): wn.inputs[k].default_value=br.inputs[k].default_value
        wn.offset=0; wn.inputs['Color1'].default_value=(0,0,0,1); wn.inputs['Color2'].default_value=(1,1,1,1); wn.inputs['Mortar'].default_value=(0,0,0,1); L.new(tc.outputs[0],wn.inputs[0]); rp=N.new('ShaderNodeValToRGB'); re=rp.color_ramp.elements; re[0].position=.60; re[0].color=(0,0,0,1); re[1].position=1; re[1].color=(1,.86,.62,1); x=re.new(.64); x.color=(.30,.19,.09,1); x=re.new(.82); x.color=(.62,.60,.56,1); L.new(wn.outputs[0],rp.inputs[0]); L.new(rp.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=night
    return m
def world(mats,xa=-125,xb=125,night=0,near=None,front=True,yard=-9):
    """tracks at y=0 and y=4.0; ballast shoulders; retaining wall; masts; skyline"""
    mats['stone']=stonemat(); mats['ballastbed']=simple('ballastbed',(.13,.118,.103),.95); mats['wall']=mats['conc']
    for y in(0,4.0):
        m=MB(); [rail(m,xb-xa,y+e,x0=xa) for e in(-.566,.566)]; link('rail%g'%y,m.mesh('rail%g'%y,mats),None)
        sl=MB(); sleeper(sl,0); me=sl.mesh('sl%g'%y,mats); 
        for i in range(int((xb-xa)/.6)): link('s',me,None,(xa+.3+i*.6,y,0))
        w=MB(); wires(w,int((xb-xa)//50)*50); link('w%g'%y,w.mesh('w%g'%y,mats),None,(xa,y,0))
    ms=MB(); mast(ms); me=ms.mesh('mast',mats)
    for x in range(int(xa)+30,int(xb),45): front and link('mast',me,None,(x,0,0)); link('mast',me,None,(x,4.0,0),(0,0,math.pi))
    col=stones(mats); zt=-.215; x0,x1=near or (xa,xb)
    Q=lambda a,b:[[(a,-2.0,zt),(b,-2.0,zt),(b,6.0,zt),(a,6.0,zt)],[(a,-2.9,-.55),(b,-2.9,-.55),(b,-2.0,zt),(a,-2.0,zt)],[(a,6.0,zt),(b,6.0,zt),(b,6.9,-.55),(a,6.9,-.55)]]
    scatter('bal_near',col,Q(x0,x1),1500,.027,mats); 
    if near: scatter('bal_a',col,Q(xa,x0),420,.040,mats,3); scatter('bal_b',col,Q(x1,xb),420,.040,mats,4)
    g=MB(); g.f([(-900,-900,-.56),(900,-900,-.56),(900,900,-.56),(-900,900,-.56)],'gravel'); mats['gravel']=simple('gravel',(.115,.105,.092),.95); link('ground',g.mesh('ground',mats),None)
    scatter('gravel_near',col,[[(x0-15,yard,-.56),(x1+15,yard,-.56),(x1+15,-2.8,-.56),(x0-15,-2.8,-.56)]],700 if yard>-10 else 480,.026 if yard>-10 else .032,mats,9)
    # cable trough, fence and wall on the far side
    w=MB()
    for x in np.arange(xa,xb,1.0): w.box((x+.5,-3.75,-.47),(.985,.42,.20),'conc',.012)
    for x in np.arange(xa,xb,2.0): w.box((x+1,8.6,.35),(1.985,.14,1.9),'conc',.012); w.box((x,8.5,.40),(.16,.18,2.05),'conc',.012)
    for x in np.arange(xa,xb,2.0): w.box((x,8.6,1.9),(.05,.05,1.3),'galv',.004)
    for z in np.arange(1.45,2.5,.17): w.tube([(xa,8.6,z),(xb,8.6,z)],.006,'galv',4)
    link('wayside',w.mesh('wayside',mats),None)
    rnd=random.Random(23); walls=[(.30,.275,.24),(.20,.155,.125),(.36,.36,.365),(.12,.135,.155),(.27,.215,.17),(.42,.40,.365)]; fm=[facade('fac%d'%i,c,night) for i,c in enumerate(walls)]
    for i,f in enumerate(fm): mats['fac%d'%i]=f
    b=MB()
    for row,(yy,h0,h1) in enumerate(((22,8,20),(42,14,34),(80,24,62),(150,40,120))):
        for sgn in(1,-1):
            if sgn<0 and row<2: continue
            x=-320
            while x<320:
                w_=rnd.uniform(10,26); h=rnd.uniform(h0,h1); d=rnd.uniform(10,20); y=sgn*(yy+rnd.uniform(0,8)); k='fac%d'%rnd.randrange(6); b.part(); o=rnd.uniform(0,20)
                P=[(x,y),(x+w_,y),(x+w_,y+sgn*d),(x,y+sgn*d)]; 
                for i in range(4):
                    (ax,ay),(bx,by)=P[i],P[(i+1)%4]; L_=math.hypot(bx-ax,by-ay); q=[(ax,ay,-.5),(bx,by,-.5),(bx,by,h),(ax,ay,h)]; b.out(q,k,(x+w_/2,y+sgn*d/2,h/2),[(o,0),(o+L_,0),(o+L_,h),(o,h)])
                b.f([(p[0],p[1],h) for p in P],'conc'); b.box((x+w_*.4,y+sgn*d*.5,h+1.2),(w_*.3,d*.4,2.4),'conc',.02); x+=w_+rnd.uniform(.6,5)
    link('city',b.mesh('city',mats),None)
