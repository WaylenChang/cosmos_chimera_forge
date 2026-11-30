"""Render the in-game fishing sequence with a camera wide enough to include the rod tip."""
import bpy
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;rig=bpy.data.objects['Kairos | pose rig'];d=Path(bpy.data.filepath).parent/'qa'/'fishing-sequence'
d.mkdir(exist_ok=True)
s.render.resolution_x=460;s.render.resolution_y=440;s.render.resolution_percentage=100;s.cycles.samples=5
center=Vector((-.09,-.05,1.36));c=s.camera;v=Vector((.81,-1,.07)).normalized()
c.location=center+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=2.25
for name in ('cast','wait','reel'):
    a=bpy.data.actions['chr_fish_'+name];rig.animation_data.action=a
    for fr in range(1,int(a.frame_range[1]),3):
        s.frame_set(fr);s.render.filepath=str(d/f'{name}-{fr:03}.png');bpy.ops.render.render(write_still=True)
