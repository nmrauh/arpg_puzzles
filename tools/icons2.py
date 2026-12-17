import bpy, json, os
from mathutils import Vector
exec(open('icons.py').read().split("for it in cfg['items']:")[0])
for it in cfg['items']:
    if it['slot'] not in ('gloves','boots'): continue
    for side in ('Left','Right'):
        names={m for m in it['meshes'] if side in m}
        sx=-1 if side=='Right' else 1
        d=Vector((sx*0.6,-1,0.2)) if it['slot']=='gloves' else Vector((-0.7,-1,0.15))
        shot(names,f'pair/{it["id"]}_{side}.png',256,d=d,pad=1.05,tex=it['tex'])
