import bpy,sys,os,math,mathutils
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]; tex=args[0]; outdir=args[1]; W=int(args[2]); files=args[3:]
img=bpy.data.images.load(os.path.abspath(tex))
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='TEXTURE'
sc.display.shading.show_cavity=True; sc.display.shading.cavity_type='WORLD'; sc.render.film_transparent=True
for f in files:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(f))
    ms=[o for o in bpy.data.objects if o.type=='MESH']
    mat=bpy.data.materials.new('A'); mat.use_nodes=True
    t=mat.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img; t.interpolation='Closest'
    mat.node_tree.links.new(t.outputs[0],mat.node_tree.nodes['Principled BSDF'].inputs[0])
    for o in ms: o.data.materials.clear(); o.data.materials.append(mat)
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
    mn=Vector([min(p[i] for p in pts) for i in range(3)]); mx=Vector([max(p[i] for p in pts) for i in range(3)])
    ext=mx-mn; ctr=(mn+mx)/2
    thin=min(range(3),key=lambda i:ext[i]); up=max([i for i in range(3) if i!=thin],key=lambda i:ext[i])
    side=3-thin-up
    sgn=float(os.environ.get('FACE','1'))
    d=Vector((0,0,0)); d[thin]=sgn
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
    cam.data.type='ORTHO'; cam.data.ortho_scale=max(ext[up],ext[side])*1.05
    cam.location=ctr+d*5
    y=Vector((0,0,0)); y[up]=1; z=d; x=y.cross(z)
    cam.rotation_euler=mathutils.Matrix((x,y,z)).transposed().to_euler()
    sc.render.resolution_x=sc.render.resolution_y=W
    sc.render.filepath=os.path.join(outdir,os.path.basename(f).replace('.fbx','.png')); bpy.ops.render.render(write_still=True)
    print('EXT',os.path.basename(f),tuple(round(e,3) for e in ext),'thin',thin,'up',up)
