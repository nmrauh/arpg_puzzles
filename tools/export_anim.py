# Skinned + animated export: Synty modular hero with the Mixamo idle retargeted onto its rig.
# Writes out/hero_anim.glb. Static icons still come from export.py / posed.blend.
import bpy, json, os, bmesh
from mathutils import Vector, Matrix, Quaternion
cfg=json.load(open('items.json'))
keep=set(m for v in cfg['base'].values() for m in v)|set(m for it in cfg['items'] for m in it['meshes'])
IDLE=os.environ.get('IDLE','idle.fbx')   # like the other inputs, read from the working folder

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='ModularCharacters.fbx')
A=bpy.data.objects['Armature']
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name not in keep: bpy.data.objects.remove(o,do_unlink=True)
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=IDLE)
B=[o for o in set(bpy.data.objects)-before if o.type=='ARMATURE'][0]
act=B.animation_data.action
f0,f1=map(int,act.frame_range)
sc=bpy.context.scene; sc.render.fps=30

# ---- retarget (world-space rotation deltas), done in the original cm space ----
def bname_B(n): return n.replace('.001','1') if n.endswith('.001') else n
Arot=A.matrix_world.to_quaternion(); Brot=B.matrix_world.to_quaternion()
restA={b.name:b.matrix_local.to_quaternion() for b in A.data.bones}          # armature space
restAw={n:Arot@q for n,q in restA.items()}
restBw={b.name:Brot@b.matrix_local.to_quaternion() for b in B.data.bones}
order=[]                                                                     # parents first
def walk(b):
    order.append(b)
    for c in b.children: walk(c)
for b in A.data.bones:
    if b.parent is None: walk(b)
for pb in A.pose.bones: pb.rotation_mode='QUATERNION'
hipB=B.data.bones['Hips']; hip_rest_w=B.matrix_world@hipB.head_local
prev={}
# Spread the arms a little so the hands clear wide hip pieces (e.g. the Viper Kilt).
import math
OUT=math.radians(float(os.environ.get('ARM_OUT','11')))
spread={}
def mark(b,q):
    spread[b.name]=q
    for c in b.children: mark(c,q)
xl=(A.matrix_world@A.data.bones['Shoulder_L'].head_local).x
sgnL=1 if xl>0 else -1
mark(A.data.bones['Shoulder_L'],Quaternion((0,1,0),-sgnL*OUT))
mark(A.data.bones['Shoulder_R'],Quaternion((0,1,0),sgnL*OUT))
for f in range(f0,f1+1):
    sc.frame_set(f)
    poseArm={}
    for b in order:
        nb=bname_B(b.name); pbB=B.pose.bones.get(nb)
        if pbB is not None:
            d=(Brot@pbB.matrix.to_quaternion())@restBw[nb].inverted()          # world delta from rest
            if b.name in spread: d=spread[b.name]@d
            poseArm[b.name]=Arot.inverted()@(d@restAw[b.name])
        else:
            p=b.parent
            poseArm[b.name]=(poseArm[p.name]@restA[p.name].inverted()@restA[b.name]) if p else restA[b.name]
        if b.parent:
            p=b.parent
            ql=restA[b.name].inverted()@restA[p.name]@poseArm[p.name].inverted()@poseArm[b.name]
        else:
            ql=restA[b.name].inverted()@poseArm[b.name]
        if b.name in prev: ql.make_compatible(prev[b.name])
        prev[b.name]=ql
        pb=A.pose.bones[b.name]; pb.rotation_quaternion=ql
        pb.keyframe_insert('rotation_quaternion',frame=f)
    # hips translation (world delta -> bone rest space)
    dw=(B.matrix_world@B.pose.bones['Hips'].head)-hip_rest_w
    pbh=A.pose.bones['Hips']
    pbh.location=(restAw['Hips'].inverted()@dw)
    pbh.keyframe_insert('location',frame=f)
bpy.data.objects.remove(B,do_unlink=True)
anim=A.animation_data.action; anim.name='Idle'

# ---- normalise to metres (as in export.py) ----
meshes0=[o for o in bpy.data.objects if o.type=='MESH']
for o in meshes0:
    mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
bpy.ops.object.select_all(action='DESELECT')
for o in meshes0: o.select_set(True)
bpy.context.view_layer.objects.active=meshes0[0]
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.select_all(action='DESELECT')
A.scale=(0.01,0.01,0.01); A.select_set(True); bpy.context.view_layer.objects.active=A
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
def fcurves(a):
    if hasattr(a,'fcurves') and a.fcurves is not None and len(a.fcurves): return list(a.fcurves)
    return [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for fc in fcurves(anim):
    if fc.data_path.endswith('.location'):
        for k in fc.keyframe_points:
            k.co[1]*=0.01; k.handle_left[1]*=0.01; k.handle_right[1]*=0.01
for o in meshes0:
    for m in o.modifiers:
        if m.type=='ARMATURE': m.object=A
    o.parent=A; o.matrix_parent_inverse=A.matrix_world.inverted()

# ---- materials ----
img=bpy.data.images.load(os.path.abspath('tex/PolygonFantasyHero_Texture_01_A.png'))
mat=bpy.data.materials.new('Atlas'); mat.use_nodes=True
nt=mat.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; t.interpolation='Closest'
bsdf=nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0],bsdf.inputs[0]); bsdf.inputs['Roughness'].default_value=0.85
for o in meshes0: o.data.materials.clear(); o.data.materials.append(mat)

# ---- per-item mesh fixes (rest pose, metres) ----
DROP=float(os.environ.get('SPAULDER_DROP','0.07')); IN=float(os.environ.get('SPAULDER_IN','0.035'))
for side in ('Left','Right'):
    o=bpy.data.objects[f'Chr_ShoulderAttach{side}_'+os.environ.get('SPAULDER_MODEL','11')]
    sgn=1 if sum(v.co.x for v in o.data.vertices)>0 else -1
    for v in o.data.vertices: v.co.z-=DROP; v.co.x-=sgn*IN
ANK=0.115
for side in ('Left','Right'):
    o=bpy.data.objects[f'Chr_Leg{side}_Male_00']
    foot=o.copy(); foot.data=o.data.copy(); foot.name=f'Chr_Leg{side}_Male_00_Foot'; bpy.context.collection.objects.link(foot)
    for ob,keep_low in ((o,False),(foot,True)):
        bm=bmesh.new(); bm.from_mesh(ob.data)
        dead=[f for f in bm.faces if (f.calc_center_median().z<ANK)!=keep_low]
        bmesh.ops.delete(bm,geom=dead,context='FACES'); bm.to_mesh(ob.data); bm.free()

# Base pants are plain trousers (Chr_Hips_Male_14, set in items.json), not the underwear mesh with its belt and flaps.

for a in list(bpy.data.actions):
    if a!=anim: bpy.data.actions.remove(a)
for o in list(bpy.data.objects):
    if o.type not in ('MESH','ARMATURE'): bpy.data.objects.remove(o,do_unlink=True)
print('ARMPARENT',A.parent, A.matrix_world.to_scale())
sc.frame_start,sc.frame_end=f0,f1; sc.frame_set(f0)
bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/hero_anim.glb'),export_format='GLB',export_apply=False,
    export_materials='EXPORT',export_texcoords=True,export_normals=True,export_skins=True,export_animations=True,
    export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('anim.blend'))
print('DONE frames',f0,f1)
