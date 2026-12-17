import bpy, json, os, math
from mathutils import Vector, Matrix
cfg=json.load(open('items.json'))
keep=set(m for v in cfg['base'].values() for m in v)|set(m for it in cfg['items'] for m in it['meshes'])|set(cfg.get('extra',[]))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='ModularCharacters.fbx')
missing=keep-set(o.name for o in bpy.data.objects); print('MISSING',missing)
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name not in keep: bpy.data.objects.remove(o,do_unlink=True)
arm=bpy.data.objects['Armature']
meshes0=[o for o in bpy.data.objects if o.type=='MESH']
for o in meshes0:
    mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
bpy.ops.object.select_all(action='DESELECT')
for o in meshes0: o.select_set(True)
bpy.context.view_layer.objects.active=meshes0[0]
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.select_all(action='DESELECT')
arm.scale=(0.01,0.01,0.01); arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
for o in meshes0:
    for m in o.modifiers:
        if m.type=='ARMATURE': m.object=arm
bpy.ops.object.mode_set(mode='POSE')
from mathutils import Quaternion
def rot_world(bname,axis,ang):
    pb=arm.pose.bones[bname]
    B=(arm.matrix_world@pb.bone.matrix_local).to_quaternion()
    R=Quaternion(Vector({'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[axis]),ang)
    pb.rotation_mode='QUATERNION'
    pb.rotation_quaternion=B.inverted()@R@B
    bpy.context.view_layer.update()
xl=(arm.matrix_world@arm.pose.bones['Shoulder_L'].head).x
s=1 if xl>0 else -1
A=math.radians(72)
import os
SHOULDER_PAD_DEG=float(os.environ.get('PADDEG','0'))
rot_world('Shoulder_L','Y',s*A); rot_world('Shoulder_R','Y',-s*A)
SA=math.radians(SHOULDER_PAD_DEG)
rot_world('Shoulder_Attachment_L','Y',s*SA); rot_world('Shoulder_Attachment_R','Y',-s*SA)
bpy.ops.object.mode_set(mode='OBJECT')
img=bpy.data.images.load(os.path.abspath('tex/PolygonFantasyHero_Texture_01_A.png'))
mat=bpy.data.materials.new('Atlas'); mat.use_nodes=True
nt=mat.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; t.interpolation='Closest'
bsdf=nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0],bsdf.inputs[0]); bsdf.inputs['Roughness'].default_value=0.85
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    o.data.materials.clear(); o.data.materials.append(mat)
    o.vertex_groups.clear()
for o in bpy.data.objects:
    if o.type=='MESH':
        zs=[(o.matrix_world@v.co) for v in o.data.vertices]
        print('BB',o.name,[round(min(p[i] for p in zs),2) for i in range(3)],[round(max(p[i] for p in zs),2) for i in range(3)])
bpy.data.objects.remove(arm,do_unlink=True)
for o in list(bpy.data.objects):
    if o.type!='MESH': bpy.data.objects.remove(o,do_unlink=True)
# Admiral's Spaulders sit too high once the arms are lowered: drop just that piece.
DROP=float(os.environ.get('SPAULDER_DROP','0.07'))
for side in ('Left','Right'):
    o=bpy.data.objects[f'Chr_ShoulderAttach{side}_'+os.environ.get('SPAULDER_MODEL','11')]
    IN=float(os.environ.get('SPAULDER_IN','0.035'))
    sgn=1 if sum(v.co.x for v in o.data.vertices)>0 else -1
    for v in o.data.vertices: v.co.z-=DROP; v.co.x-=sgn*IN
import bmesh
ANK=0.115
for side in ('Left','Right'):
    o=bpy.data.objects[f'Chr_Leg{side}_Male_00']
    zs=sorted(v.co.z for v in o.data.vertices); print('LEGZ',side,round(zs[0],3),round(zs[-1],3))
    foot=o.copy(); foot.data=o.data.copy(); foot.name=f'Chr_Leg{side}_Male_00_Foot'; bpy.context.collection.objects.link(foot)
    for ob,keep_low in ((o,False),(foot,True)):
        bm=bmesh.new(); bm.from_mesh(ob.data)
        dead=[f for f in bm.faces if (f.calc_center_median().z<ANK)!=keep_low]
        bmesh.ops.delete(bm,geom=dead,context='FACES'); bm.to_mesh(ob.data); bm.free()
bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/hero.glb'),export_format='GLB',export_apply=True,export_image_format='NONE' if False else 'AUTO',export_materials='EXPORT',export_texcoords=True,export_normals=True,export_skins=False,export_animations=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('posed.blend'))
