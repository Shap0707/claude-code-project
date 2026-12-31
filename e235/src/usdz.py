"""USDZ for iPhone / iPad (Files, AR Quick Look). usage: usdz.py lead|train OUT.usdz
lead: car 1 complete with saloon and cab. train: all 11 cars, saloons left out behind dark glass, small parts thinned."""
import sys; what,out=sys.argv[1:3]
sys.argv=['build.py','none']
from build import *
import os,shutil,tempfile
from pxr import Usd,UsdGeom,UsdUtils,Sdf,UsdShade
root,mats=assemble('gltf',range(1,2) if what=='lead' else range(1,12),gear=1 if what=='lead' else 2,plain=True)
if what=='lead': root.location.x=-100; bpy.context.view_layer.update()                     # stand in the middle of the scene, not 100 m away
def drop(o):
    for c in list(o.children): drop(c)
    bpy.data.objects.remove(o)
if what=='train':
    for n in list(mats):
        if n.startswith('glass') and 'alpha' in (MATS[n][3] if len(MATS[n])>3 else {}): b=next(q for q in mats[n].node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Alpha'].default_value=1; b.inputs['Base Color'].default_value=(.012,.016,.018,1); b.inputs['Roughness'].default_value=.06
    for o in list(bpy.data.objects):
        if o.name.endswith(('_interior','_cab')): drop(o)
    import bmesh
    LIM={'underfloor':.16,'roofgear':.14}                      # leave out loose parts smaller than this (m): bolts, clips, lettering plates
    done={}
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.data.name in done: continue
        me=o.data; done[me.name]=1; r=next((v for k,v in LIM.items() if k in me.name),None)
        if not r: continue
        bm=bmesh.new(); bm.from_mesh(me); w=bm.copy(); bmesh.ops.remove_doubles(w,verts=w.verts[:],dist=1e-5); w.free(); bm.verts.ensure_lookup_table(); seen=set(); kill=[]; n0=len(bm.faces)
        key=lambda v:(round(v.co.x,4),round(v.co.y,4),round(v.co.z,4)); at={}
        for v in bm.verts: at.setdefault(key(v),[]).append(v)
        for v in bm.verts:
            if v in seen: continue
            st=[v]; seen.add(v); isl=[]
            while st:
                q=st.pop(); isl.append(q)
                for e in q.link_edges:
                    u_=e.other_vert(q)
                    if u_ not in seen: seen.add(u_); st.append(u_)
                for u_ in at[key(q)]:
                    if u_ not in seen: seen.add(u_); st.append(u_)
            c=[[f(q.co[i] for q in isl) for i in range(3)] for f in(min,max)]
            if math.dist(*c)<r: kill+=isl
        bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(me); bm.free(); print(me.name,n0,'->',len(me.polygons))
tris=0
for o in bpy.data.objects:
    if o.type=='MESH': o.data.calc_loop_triangles(); tris+=len(o.data.loop_triangles)
print('placed triangles',tris)
d=tempfile.mkdtemp(); u=d+'/e235.usdc'
bpy.ops.wm.usd_export(filepath=u,export_animation=False,use_instancing=False,export_materials=True,generate_preview_surface=True,export_textures_mode='NEW',overwrite_textures=True,relative_paths=True,convert_orientation=True,export_global_forward_selection='NEGATIVE_Z',export_global_up_selection='Y',triangulate_meshes=True,export_lights=False,export_cameras=False,convert_world_material=False,root_prim_path='/E235',export_custom_properties=False,author_blender_name=False,meters_per_unit=1.0,convert_scene_units='METERS')
st=Usd.Stage.Open(u); pr=st.GetPrimAtPath('/E235'); st.SetDefaultPrim(pr); UsdGeom.SetStageUpAxis(st,'Y'); UsdGeom.SetStageMetersPerUnit(st,1.0); Usd.ModelAPI(pr).SetKind('component')
for p in st.Traverse():
    if p.IsA(UsdGeom.Mesh): UsdGeom.Mesh(p).CreateSubdivisionSchemeAttr('none'); UsdGeom.Mesh(p).CreateDoubleSidedAttr(True)
st.GetRootLayer().documentation='E235 series, Yamanote Line. Modelled from photographs.'; st.GetRootLayer().Save()
if os.path.exists(out): os.remove(out)
print('packed',UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(u),out),round(os.path.getsize(out)/1e6,1),'MB'); shutil.rmtree(d)
from pxr import UsdValidation
rg=UsdValidation.ValidationRegistry(); vs=[v for v in rg.GetOrLoadAllValidators()]; er=UsdValidation.ValidationContext(vs).Validate(Usd.Stage.Open(out)); k={}
for e in er: k.setdefault((str(e.GetType()).split('.')[-1],e.GetName()),[]).append(e.GetMessage())
print('checked with',len(vs),'validators:',{q:(len(v),v[0][:160]) for q,v in k.items()} or 'clean')
st=Usd.Stage.Open(out); b=UsdGeom.BBoxCache(0,['default','render']).ComputeWorldBound(st.GetPseudoRoot()).ComputeAlignedRange(); print('size m',[round(v,2) for v in b.GetSize()])
