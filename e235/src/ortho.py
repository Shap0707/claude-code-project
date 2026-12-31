"""check renders of the cab front. usage: ortho.py [ortho|side|top|low|back|q|crew]"""
from render import *
k=sys.argv[1] if len(sys.argv)>1 else 'ortho'; root,mats=assemble('cycles',[1]); s,cam=setup(960,960 if k in('ortho','side') else 640,24); sky(38,60,ex=-1.0)
if k=='ortho': cam.data.type='ORTHO'; cam.data.ortho_scale=3.2; look(cam,(130,0,2.2),(109,0,2.2),50)
if k=='side': cam.data.type='ORTHO'; cam.data.ortho_scale=1200/203.8; look(cam,(9.785+100+86.1/203.8-600/203.8,-30,3.054-(600-500)/198),(9.785+100+86.1/203.8-600/203.8,0,3.054-(600-500)/198),50); s.render.resolution_x=s.render.resolution_y=1200
if k=='q': look(cam,(116.0,-5.2,1.9),(108.4,-.4,1.95),44)
if k=='crew': look(cam,(108.9,-4.6,2.1),(108.3,-1.4,2.0),40)
if k=='top': look(cam,(112.6,-3.4,3.75),(109.6,-1.1,3.25),62)
if k=='low': look(cam,(112.8,-3.6,1.55),(109.65,-1.05,1.35),62)
if k=='back': look(cam,(105.6,-3.6,5.2),(109.5,-.75,3.45),50)
s.render.filepath=ROOT+f'/out/p_{k}.png'; bpy.ops.render.render(write_still=True)
