import bpy, json, os, sys
from mathutils import Vector
cfg=json.load(open('items.json'))
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='TEXTURE'
sc.display.shading.show_cavity=True; sc.display.shading.cavity_type='WORLD'
sc.display.shading.show_object_outline=False
sc.render.film_transparent=True
sc.render.image_settings.color_mode='RGBA'
mat=bpy.data.materials['Atlas']; tnode=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'][0]
texs={k:bpy.data.images.load(os.path.abspath(f'tex/PolygonFantasyHero_Texture_{k}_A.png')) for k in sorted({'01','02','03','04','05','06'}|{i['tex'] for i in cfg['items']})}
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'
meshes=[o for o in bpy.data.objects if o.type=='MESH']
def shot(names,path,res,d=Vector((0.45,-1,0.2)),pad=1.15,tex='01'):
    tnode.image=texs[tex]
    for o in meshes: o.hide_render=o.name not in names
    pts=[o.matrix_world@Vector(c) for o in meshes if o.name in names for c in o.bound_box]
    mn=Vector([min(v[i] for v in pts) for i in range(3)]); mx=Vector([max(v[i] for v in pts) for i in range(3)])
    ctr=(mn+mx)/2; d=d.normalized()
    cam.location=ctr+d*6; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=max(mx-mn)*pad
    sc.render.resolution_x=sc.render.resolution_y=res
    sc.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True)
for it in cfg['items']:
    names=set(it['meshes'])
    # for paired items show just the right-hand-side piece large? show both.
    d=Vector((0.35,-1,0.15))
    if it['slot'] in ('gloves','shoulders','boots'):
        names={m for m in it['meshes'] if 'Right' in m}
        d=Vector((-0.6,-1,0.2)) if it['slot']!='boots' else Vector((-0.4,-1,0.1))
    shot(names,f'out/icons/{it["id"]}.png',256,d=d,tex=it['tex'])
base=[m for v in cfg['base'].values() for m in v]
shot(set(base),'prev_base.png',512,d=Vector((0.2,-1,0.1)),pad=1.05)
sol=['helm_a','chest_c','pants_b','gloves_b','boots_b','shoulders_b']
names=set(cfg['base']['head'])
for it in cfg['items']:
    if it['id'] in sol: names|=set(it['meshes'])
shot(names,'prev_full.png',512,d=Vector((0.2,-1,0.1)),pad=1.05)
