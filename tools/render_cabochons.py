# Cabochon (domed, polished) gems for opaque stones: bloodstone and banded onyx.
import bpy,bmesh,math,os
from mathutils import Vector
OUT=os.environ.get('OUT','.'); RES=int(os.environ.get('RES','384')); SAMP=int(os.environ.get('SAMP','256')); ONLY=os.environ.get('ONLY')
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMP; sc.cycles.use_denoising=True
sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=RES; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs['Color'].default_value=(0.06,0.06,0.07,1)
def area(loc,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('L','AREA'); l.shape='DISK'; l.size=size; l.energy=power; l.color=col
    o=bpy.data.objects.new('L',l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-3,3,5),1.6,700); area((4,-1,3),0.9,220,(1,0.93,0.86)); area((0,-4,2),1.2,45,(0.85,0.9,1))
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=2.3
tilt=math.radians(14); d=Vector((0,-math.sin(tilt),math.cos(tilt))); cam.location=d*10; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
def dome(name,sx,sy,h):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=32,radius=1.0)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-1e-4],context='VERTS')
    edge=[e for e in bm.edges if e.is_boundary]; bmesh.ops.holes_fill(bm,edges=edge)
    for v in bm.verts: v.co.x*=sx; v.co.y*=sy; v.co.z*=h
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    ob=bpy.data.objects.new(name,me); sc.collection.objects.link(ob); return ob
def mat_bloodstone():
    m=bpy.data.materials.new('blood'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.2; nz.inputs['Detail'].default_value=8; nz.inputs['Roughness'].default_value=0.62
    nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].position=0.0; e[0].color=(0.004,0.03,0.016,1); e[1].position=0.6; e[1].color=(0.012,0.075,0.04,1)
    x=e.new(0.625); x.color=(0.2,0.02,0.01,1); y=e.new(0.68); y.color=(0.5,0.03,0.015,1)
    nz2=nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value=2.5; nt.links.new(tc.outputs['Object'],nz2.inputs['Vector'])
    mx=nt.nodes.new('ShaderNodeMath'); mx.operation='ADD'; nt.links.new(nz.outputs['Fac'],mx.inputs[0]); mx.inputs[1].default_value=0
    nt.links.new(nz.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=0.25; b.inputs['Specular IOR Level'].default_value=0.25; b.inputs['Coat Weight'].default_value=0.7; b.inputs['Coat Roughness'].default_value=0.02
    b.inputs['Subsurface Weight'].default_value=0.0
    return m
def mat_onyx():
    m=bpy.data.materials.new('onyx'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); wv=nt.nodes.new('ShaderNodeTexWave'); wv.wave_type='RINGS'; wv.rings_direction='SPHERICAL'
    wv.inputs['Scale'].default_value=0.75; wv.inputs['Distortion'].default_value=5.0; wv.inputs['Detail'].default_value=4; wv.inputs['Detail Scale'].default_value=1.5
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(0.25,-0.2,-0.9); mp.inputs['Scale'].default_value=(1,1.4,1)
    nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs[0],wv.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].position=0.0; e[0].color=(0.006,0.006,0.008,1); e[1].position=0.42; e[1].color=(0.012,0.011,0.013,1)
    a=e.new(0.5); a.color=(0.25,0.24,0.24,1); c=e.new(0.58); c.color=(0.82,0.8,0.76,1); f=e.new(0.74); f.color=(0.7,0.68,0.65,1); g=e.new(0.82); g.color=(0.02,0.02,0.022,1)
    nt.links.new(wv.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=0.08; b.inputs['Coat Weight'].default_value=1.0; b.inputs['Coat Roughness'].default_value=0.02
    return m
GEMS={'bloodstone':(lambda:dome('bloodstone',0.95,0.95,0.55),mat_bloodstone),
      'onyx':(lambda:dome('onyx',0.78,0.98,0.5),mat_onyx)}
for name,(mk,mt) in GEMS.items():
    if ONLY and name!=ONLY: continue
    ob=mk(); ob.data.materials.append(mt())
    sc.render.filepath=f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True)
