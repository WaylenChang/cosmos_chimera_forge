import bpy
from pathlib import Path
s=bpy.context.scene;d=Path(bpy.data.filepath).parent
j=bpy.data.collections['Wardrobe 01 | sea jacket'];s.cycles.samples=6
s.render.resolution_x=450;s.render.resolution_y=570
for mode in ['outfit','inner','jacket']:
    j.hide_render=mode=='inner'
    if mode=='jacket':
        for o in s.objects:
            if o.type in ('MESH','CURVE') and o not in j.objects[:] and not o.name.startswith('Studio'):o.hide_render=True
    s.render.filepath=str(d/'qa'/('v7-'+mode+'.png'));bpy.ops.render.render(write_still=True)
