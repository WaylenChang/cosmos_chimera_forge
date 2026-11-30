import bpy
from pathlib import Path
s=bpy.context.scene;d=Path(bpy.data.filepath).parent;s.cycles.samples=6;s.render.resolution_x=450;s.render.resolution_y=570
for i,vl in enumerate(s.view_layers):
    for l in s.view_layers:l.use=l==vl
    s.render.filepath=str(d/'qa'/f'v7-layer-{i}.png');bpy.ops.render.render(write_still=True,layer=vl.name)
