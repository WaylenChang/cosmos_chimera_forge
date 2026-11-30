import bpy
from pathlib import Path
from math import radians,sin,cos
from mathutils import Vector
d=Path(bpy.data.filepath).parent/'qa'/'surface-check'
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];c=s.camera
r.animation_data.action=bpy.data.actions['chr_idle'];s.frame_set(1);s.cycles.samples=6
s.render.resolution_x=300;s.render.resolution_y=300
for key,z,scale in [('boot',.20,.68),('leg',.70,.83),('coat',1.32,.86)]:
    for i,a in enumerate((22,91,154)):
        v=Vector((sin(radians(a)),-cos(radians(a)),.09)).normalized();c.location=Vector((0,0,z))+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
        s.render.filepath=str(d/f'{key}-{i}.png');bpy.ops.render.render(write_still=True)
