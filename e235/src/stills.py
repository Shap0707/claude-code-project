"""Final stills. usage: stills.py shot width samples"""
from render import *
from world import *
shot=sys.argv[1]; W=int(sys.argv[2]); spp=int(sys.argv[3]); asp=.5625
CF=dict(hero=(range(1,12),(84,122)),nose=((1,2),(92,122)),side=((1,2,3),(62,120)),end=((1,2),(94,124)),roof=((2,3,4),(34,86)),bogie=((1,2),(78,98)),night=(range(1,12),(84,122)),car10=((9,10,11),(-112,-66)),int=((4,5,6),(16,24)),free=((2,3,4),(56,64)),desk=((1,2),(100,124)))[shot]
night=shot=='night'; inside=shot in('int','free','desk')
root,mats=assemble('cycles',CF[0]); s,cam=setup(W,int(W*asp),spp); world(mats,*((50,440) if shot=='desk' else (-125,150)),1.1 if night else 0,CF[1],front=shot not in('side','car10','bogie','end'),yard=-15 if shot in('side','car10') else -9)
if shot=='end':                                             # plain sky behind, paved yard in front: like a line-scan photograph
    bpy.data.objects.remove(bpy.data.objects['city']); mats['pave']=simple('pave',(.46,.45,.43),.9); g=MB(); g.f([(60,-60,-.53),(160,-60,-.53),(160,-4.4,-.53),(60,-4.4,-.53)],'pave'); link('pave',g.mesh('pave',mats),None)
def em(k,v):
    if k in mats: mats[k].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v
if night:
    sky(-4.5,150,.30,.0,1.0); em('lamp',11); em('headl',60); em('led_front',5)
    def lt(kind,p,t,W,col,**k):
        d=bpy.data.lights.new('l',kind); d.energy=W; d.color=col; [setattr(d,a,b) for a,b in k.items()]; o=bpy.data.objects.new('l',d); bpy.context.scene.collection.objects.link(o); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
    for x in(126,100,70,40): lt('AREA',(x,-11,9.5),(x-6,0,1.5),800,(1,.90,.76),size=.7)
    for y in(-.92,.92): lt('SPOT',(110.05,y,3.4),(135,y*.6,-.2),2600,(1,.95,.86),spot_size=.5,spot_blend=.8,shadow_soft_size=.08)
else:
    # sun height, sun bearing, exposure
    el,rot,ex=dict(hero=(27,62,-.35),nose=(30,62,-.4),side=(38,142,-.75),end=(40,146,-.75),roof=(42,140,-.35),bogie=(24,140,.15),car10=(38,142,-.7),int=(38,150,.9),free=(38,150,.9),desk=(36,120,1.15))[shot]
    sky(el,rot,.13,.8,ex)
    if inside: em('lamp',9); em('lampc',6)
{'hero':lambda:look(cam,(120.5,-6.3,1.75),(107.0,-.1,2.05),42,8,(110,-1,2)),
 'night':lambda:look(cam,(120.5,-6.3,1.75),(107.0,-.1,2.05),42,8,(110,-1,2)),
 'nose':lambda:look(cam,(119.5,-1.7,1.75),(109.8,-.05,1.95),52,8,(109.8,0,2)),
 'side':lambda:look(cam,(97,-14.5,1.7),(92.5,0,2.0),27),
 'end':lambda:look(cam,(107.0,-30,1.80),(107.0,0,1.80),152),
 'roof':lambda:look(cam,(44,-8.0,7.6),(56,0,3.6),36),
 'bogie':lambda:look(cam,(90.4,-5.6,.80),(86.9,-.9,.95),38,5.6,(86.9,-1.3,.6)),
 'car10':lambda:look(cam,(-74,-13,2.6),(-88,0,2.2),32),
 'int':lambda:look(cam,(20-5.6,.0,2.55),(20+6,.0,2.15),20),
 'free':lambda:look(cam,(60-6.3,.05,2.60),(60-9.6,-.06,2.12),17),
 'desk':lambda:look(cam,(100+7.80,-.25,2.72),(100+9.6,.30,2.30),17)}[shot]()
s.render.filepath=ROOT+f'/out/s_{shot}.png'; bpy.ops.render.render(write_still=True)
