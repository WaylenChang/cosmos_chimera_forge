import bpy
from pathlib import Path
s=bpy.context.scene;d=Path(bpy.data.filepath).parent/'qa'
s.cycles.samples=4;s.render.resolution_x=390;s.render.resolution_y=480
for idx,prefix in enumerate(['Linen | tucked','Linen | lace-up']):
    for o in s.objects:
        if o.name.startswith('Linen |'):o.hide_render=o.name.startswith(prefix)
    s.render.filepath=str(d/f'v7-probe-{idx}.png');bpy.ops.render.render(write_still=True)
