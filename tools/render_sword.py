import bpy,sys,os,math
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]; fbx=args[0]; out=args[1]; tex=args[2]; W=int(args[3]) if len(args)>3 else 1600
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.abspath(fbx))
ms=[o for o in bpy.data.objects if o.type=='MESH']
img=bpy.data.images.load(os.path.abspath(tex))
mat=bpy.data.materials.new('A'); mat.use_nodes=True
t=mat.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img; t.interpolation='Closest'
mat.node_tree.links.new(t.outputs[0],mat.node_tree.nodes['Principled BSDF'].inputs[0])
for o in ms:
    o.data.materials.clear(); o.data.materials.append(mat)
bpy.context.view_layer.update()
pts=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
mn=Vector([min(p[i] for p in pts) for i in range(3)]); mx=Vector([max(p[i] for p in pts) for i in range(3)])
ext=mx-mn; ax=max(range(3),key=lambda i:ext[i]); print('EXT',tuple(round(e,3) for e in ext),'AX',ax,'MN',tuple(round(v,3) for v in mn),'MX',tuple(round(v,3) for v in mx))
ctr=(mn+mx)/2
# lay blade horizontal: long axis -> screen X, tip to the right
root=bpy.data.objects.new('root',None); bpy.context.scene.collection.objects.link(root)
for o in ms: o.parent=root; o.matrix_parent_inverse=root.matrix_world.inverted()
root.location=-ctr
bpy.context.view_layer.update()
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='TEXTURE'
sc.display.shading.show_cavity=True; sc.display.shading.cavity_type='WORLD'
sc.render.film_transparent=True
L=ext[ax]; thick=sorted(ext)[1]
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=L*1.04
# choose view: look along the thinnest axis
thin=min(range(3),key=lambda i:ext[i])
d=Vector((0,0,0)); d[thin]=1
cam.location=d*5
up=Vector((0,0,0)); up[3-ax-thin]=1
import mathutils
# build rotation: camera -Z looks at -d, camera X along long axis
x=Vector((0,0,0)); x[ax]=float(os.environ.get('FLIP','1'))
z=d; y=z.cross(x)
cam.rotation_euler=mathutils.Matrix((x,y,z)).transposed().to_euler()
ratio=(sorted(ext)[1])/L*1.25
sc.render.resolution_x=W; sc.render.resolution_y=max(64,int(W*ratio))
sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
