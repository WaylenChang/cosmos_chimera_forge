import bpy
r=bpy.data.objects['Kairos | pose rig'];s=bpy.context.scene;r.animation_data.action=bpy.data.actions['Kairos | check the fishing rod'];s.frame_set(1)
rod=r.pose.bones['Fishing rod'];origin=rod.head;axis=(rod.tail-origin).normalized()
ob=bpy.data.objects['Forearm and hand.R'];og=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
for i in range(1,6):
    ids={g.index for g in ob.vertex_groups if g.name.startswith('Digit'+str(i)+'.')}
    vv=[v.co for v in og.data.vertices if sum(g.weight for g in v.groups if g.group in ids)>.7 and 0<(v.co-origin).dot(axis)<.125]
    dd=sorted((p-origin).cross(axis).length for p in vv)
    print(i,len(dd),[round(dd[int((len(dd)-1)*f)]*1000,1) for f in [0,.03,.1,.5]] if dd else None)
inv=(r.pose.bones['Hand.R'].matrix@r.pose.bones['Hand.R'].bone.matrix_local.inverted()).inverted()
unit=1.78/679
for i in range(1,6):
    for j in range(1,4):
        p=inv@r.pose.bones[f'Digit{i}.{j}.R'].tail
        print(i,j,round(-p.x/unit,1),round(p.y/unit,1),round(684-p.z/unit,1))
import numpy as np
cloud={}
for i in range(6):
    ids=({g.index for g in ob.vertex_groups if g.name.startswith('Digit'+str(i)+'.')} if i else {ob.vertex_groups['Hand.R'].index})
    pts=[inv@v.co for v in og.data.vertices if sum(g.weight for g in v.groups if g.group in ids)>.6]
    cloud['f'+str(i)]=np.array([(-p.x/unit,p.y/unit,684-p.z/unit) for p in pts])
np.savez(str(__import__('pathlib').Path(bpy.data.filepath).parent/'qa'/'grasp.npz'),**cloud)
