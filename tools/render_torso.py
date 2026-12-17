import bpy,os
from mathutils import Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.abspath('ModularCharacters.fbx'))
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='TEXTURE'; sc.display.shading.show_cavity=True; sc.display.shading.cavity_type='WORLD'
sc.render.film_transparent=True
img=bpy.data.images.load(os.path.abspath(os.environ.get('TEX','tex/PolygonFantasyHero_Texture_01_A.png')))
mat=bpy.data.materials.new('A'); mat.use_nodes=True
t=mat.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img; t.interpolation='Closest'
mat.node_tree.links.new(t.outputs[0],mat.node_tree.nodes['Principled BSDF'].inputs[0])
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'
meshes=[o for o in bpy.data.objects if o.type=='MESH']
want=os.environ.get('ONLY'); R=int(os.environ.get('RES','220'))
for o in meshes:
    if not o.name.startswith('Chr_Torso_Male_'): continue
    if want and o.name!=want: continue
    o.data.materials.clear(); o.data.materials.append(mat)
    for m in meshes: m.hide_render=m is not o
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(c) for c in o.bound_box]
    mn=Vector([min(v[i] for v in pts) for i in range(3)]); mx=Vector([max(v[i] for v in pts) for i in range(3)])
    ext=mx-mn; ctr=(mn+mx)/2
    print('EXT',o.name,tuple(round(e,3) for e in ext))
    # front of the character faces -Y in this file? try both via env
    fy=float(os.environ.get('FY','-1'))
    d=Vector((0,fy,0.04)).normalized()
    cam.location=ctr+d*600; cam.data.clip_end=5000; cam.rotation_euler=(-d).to_track_quat('-Z','Z' if False else 'Y').to_euler()
    cam.data.ortho_scale=max(ext.x,ext.z)*1.08
    sc.render.resolution_x=sc.render.resolution_y=R
    sc.render.filepath=os.path.abspath(os.environ.get('OUT','torsos')+f'/{o.name}.png'); bpy.ops.render.render(write_still=True)
