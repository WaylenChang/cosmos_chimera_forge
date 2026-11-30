from pathlib import Path
import bpy,math
from mathutils import Vector
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];c=s.camera;d=Path(bpy.data.filepath).parent
for name,action in [('idle',r.animation_data.action),('rod',bpy.data.actions['Kairos | check the fishing rod'])]:
    r.animation_data.action=action
    for fr in (1,25,49):
        s.frame_set(fr);bpy.context.view_layer.update()
        rod=r.pose.bones['Fishing rod'];origin=rod.head;axis=(rod.tail-origin).normalized();p=r.pose.bones['Digit3.1.R'].head
        print(name,fr,'knuckle axis dist',round((p-origin).cross(axis).length,3),'butt',tuple(round(x,3) for x in origin))
        for mode in (['body','hand'] if fr==1 else ['body']):
            center=Vector((0,-.05,.93)) if mode=='body' else p
            v=Vector((-.63,-1,.10)).normalized()
            c.location=center+v*4;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=2.15 if mode=='body' else .24
            s.render.resolution_x=500;s.render.resolution_y=660 if mode=='body' else 500
            s.render.filepath=str(d/'qa'/f'v5-{name}-{mode}-{fr}.png');bpy.ops.render.render(write_still=True)
