"""Anchor the lowest shoe on walking frames and the low phase of the run."""
import bpy,numpy as np
from pathlib import Path
from mathutils import Vector
r=bpy.data.objects['Kairos | pose rig'];p=r.pose.bones;s=bpy.context.scene
out=Path(bpy.data.filepath).parent
treads={}
for side in 'LR':
    rows=[]
    for o in s.objects:
        if o.name.startswith('Deck | chevron tread.'+side):rows.extend([tuple(v.co) for v in o.data.vertices])
    treads[side]=np.array(rows)
for name in ('chr_walk','chr_run'):
    a=bpy.data.actions[name];r.animation_data.action=a;values=[]
    for fr in range(int(a.frame_range[0]),int(a.frame_range[1])+1):
        s.frame_set(fr);bottom=[]
        for side in 'LR':
            b=p['Foot.'+side];m=np.array(b.matrix@b.bone.matrix_local.inverted())
            bottom.append((treads[side]@m[2,:3]+m[2,3]).min())
        z=min(bottom)
        factor=1.0 if name=='chr_walk' else np.clip((.034-z)/.012,0,1)
        hip=p['Hips'];basis=hip.parent.matrix.to_quaternion()@hip.parent.bone.matrix_local.to_quaternion().inverted()@hip.bone.matrix_local.to_quaternion()
        values.append((fr,hip.location+basis.inverted()@Vector((0,0,-z*factor))))
    for fr,v in values:
        hip.location=v;hip.keyframe_insert(data_path='location',frame=fr,group='Hips')
r.animation_data.action=bpy.data.actions['chr_idle'];s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
