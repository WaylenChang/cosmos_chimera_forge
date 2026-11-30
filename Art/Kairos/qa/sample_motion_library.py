"""Sample the project action library in rig space, without dependencies on source meshes."""
from pathlib import Path
import numpy as np,bpy
out=Path.cwd()/'Art/Kairos/qa/leo-game-motion.npz'
r=bpy.data.objects['Leo • rig'];s=bpy.context.scene
clips=[a for a in bpy.data.actions if a.name.startswith('chr_')]
for o in list(bpy.data.objects):
    if o!=r:bpy.data.objects.remove(o,do_unlink=True)
r.animation_data.use_nla=False
names=['root','pelvis','spine','chest','neck','head']+[n+'.'+side for side in ['L','R'] for n in ['clavicle','upper_arm','forearm','hand','thigh','shin','foot','toe','thumb','index','middle','ring','pinky']]
rest=np.array([np.array(r.data.bones[n].matrix_local) for n in names])
data={'bones':np.array(names),'rest':rest}
for a in clips:
    r.animation_data.action=a
    frames=range(int(a.frame_range[0]),int(a.frame_range[1])+1);poses=[]
    for f in frames:
        s.frame_set(f);poses.append([np.array(r.pose.bones[n].matrix) for n in names])
    data[a.name]=np.array(poses,dtype=np.float32)
np.savez_compressed(out,**data)
print('sampled',len(clips),'actions',out)
