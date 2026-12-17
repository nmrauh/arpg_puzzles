import bpy,bmesh,math,os,sys
from mathutils import Vector
OUT=os.environ.get('OUT','renders/gems'); RES=int(os.environ.get('RES','384')); SAMP=int(os.environ.get('SAMP','256'))
ONLY=os.environ.get('ONLY')
def svgpts(a): return [((x-50)/46,-(y-50)/46) for x,y in a]
CUTS={
 'ruby':dict(pts=svgpts([(20,14),(80,14),(93,30),(58,90),(42,90),(7,30)]),col=(0.85,0.02,0.07),ior=1.77,dens=1.4),
 'sapphire':dict(pts=[(math.cos(i/16*2*math.pi+math.pi/16),math.sin(i/16*2*math.pi+math.pi/16)) for i in range(16)],col=(0.05,0.2,0.78),ior=1.77,dens=1.5),
 'topaz':dict(pts=[(0.0,1.0)]+[(0.64*math.cos(math.radians(a)),-0.28+0.64*math.sin(math.radians(a))) for a in range(40,-221,-26)],col=(1.0,0.52,0.05),ior=1.62,dens=0.8),
 'amethyst':dict(pts=[(math.copysign(abs(math.cos(t))**(2/3.2),math.cos(t))*0.96,math.copysign(abs(math.sin(t))**(2/3.2),math.sin(t))*0.96) for t in [i/16*2*math.pi+math.pi/16 for i in range(16)]],col=(0.3,0.05,0.72),ior=1.54,dens=1.8),
 'emerald':dict(pts=svgpts([(33,5),(67,5),(84,22),(84,78),(67,95),(33,95),(16,78),(16,22)]),col=(0.04,0.62,0.26),ior=1.58,dens=1.2),
}
def build(name,pts,twist=0):
    cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
    P=[(x-cx,y-cy) for x,y in pts]
    rings=[(0.56,0.30),(0.80,0.20),(1.0,0.03),(1.0,-0.03),(0.62,-0.38)]   # (scale, z): table, upper crown, girdle top/bottom, pavilion
    bm=bmesh.new(); R=[]
    import math as _m
    for k,(s,z) in enumerate(rings):
        a=twist if k in (1,4) else 0; ca,sa=_m.cos(a),_m.sin(a)
        R.append([bm.verts.new(((x*ca-y*sa)*s,(x*sa+y*ca)*s,z)) for x,y in P])
    cul=bm.verts.new((0,0,-0.72)); n=len(P)
    bm.faces.new(R[0])
    for a,b in zip(R,R[1:]):
        for i in range(n):
            j=(i+1)%n; bm.faces.new((a[i],b[i],b[j],a[j]))
    for i in range(n): bm.faces.new((R[-1][i],cul,R[-1][(i+1)%n]))
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)==4])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=False
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
def material(c):
    m=bpy.data.materials.new('gem'); m.use_nodes=True; nt=m.node_tree
    b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*[min(1,v*1.0+0.02) for v in c['col']],1)
    b.inputs['Transmission Weight'].default_value=1.0; b.inputs['Roughness'].default_value=0.0; b.inputs['IOR'].default_value=c['ior']
    va=nt.nodes.new('ShaderNodeVolumeAbsorption'); va.inputs['Color'].default_value=(*c['col'],1); va.inputs['Density'].default_value=c['dens']
    nt.links.new(va.outputs[0],nt.nodes['Material Output'].inputs['Volume'])
    return m
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMP; sc.cycles.use_denoising=True
sc.cycles.max_bounces=24; sc.cycles.transmission_bounces=24; sc.cycles.glossy_bounces=12; sc.cycles.caustics_refractive=True; sc.cycles.caustics_reflective=True
sc.render.film_transparent=True; sc.cycles.film_transparent_glass=False
sc.render.resolution_x=sc.render.resolution_y=RES; sc.view_settings.view_transform='Standard'
# studio world: bright top, dark floor, a warm and a cool band so facets flash different tones
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; nt=w.node_tree
tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'] if False else tc.outputs['Object'],sep.inputs[0])
mp=nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value=-1; mp.inputs['From Max'].default_value=1
nt.links.new(sep.outputs['Z'],mp.inputs['Value']); nt.links.new(mp.outputs[0],ramp.inputs[0])
el=ramp.color_ramp.elements; el[0].position=0.0; el[0].color=(0.0,0.0,0.0,1); el[1].position=1.0; el[1].color=(0.55,0.53,0.5,1)
e=el.new(0.45); e.color=(0.02,0.02,0.02,1); e=el.new(0.62); e.color=(0.45,0.42,0.38,1); e=el.new(0.75); e.color=(0.05,0.05,0.06,1)
nt.links.new(ramp.outputs[0],nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value=1.0
def area(loc,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('L','AREA'); l.size=size; l.energy=power; l.color=col
    o=bpy.data.objects.new('L',l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-3,3,5),2.5,800); area((4,-1,3),1.0,300,(1,0.92,0.85)); area((-1,-4,2),0.6,60,(0.85,0.9,1)); area((0,0,-4),3,160); area((2,3,1),0.6,120)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=2.35
tilt=math.radians(float(os.environ.get('TILT','14'))); d=Vector((0,-math.sin(tilt),math.cos(tilt)))
cam.location=d*10; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
for name,c in CUTS.items():
    if ONLY and name!=ONLY: continue
    ob=build(name,c['pts'],math.pi/16 if name in ('sapphire','amethyst') else 0); ob.data.materials.append(material(c))
    if name=='sapphire': ob.scale=(0.97,0.97,0.97)
    sc.render.filepath=f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True)
