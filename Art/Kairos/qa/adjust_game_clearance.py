import bpy,math
from mathutils import Vector,Matrix
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];p=r.pose.bones
for name,center,sides in [('chr_run',3,'L'),('chr_jump',5,'LR'),('chr_jump',5,'L')]:
    a=bpy.data.actions[name];r.animation_data.action=a;end=int(a.frame_range[1]);targets=[]
    for f in range(1,end+1):
        s.frame_set(f);dist=abs(f-center)
        if name=='chr_run':dist=min(dist,abs(dist-(end-1)))
        weight=.5+.5*math.cos(math.pi*min(1,dist/6))
        if weight<.001:continue
        for side in sides:
            b=p['Arm.'+side];vec=p['Hand.'+side].head-b.head
            outward=p['Chest'].matrix.to_quaternion()@p['Chest'].bone.matrix_local.to_quaternion().inverted()@Vector((1 if side=='L' else -1,0,0))
            d=vec.rotation_difference(vec+(.07 if sides=='L' and name=='chr_jump' else .105)*weight*outward)
            mat=b.matrix.copy();pos=mat.translation.copy()
            mat=d.to_matrix().to_4x4()@mat;mat.translation=pos;b.matrix=mat
            q=b.rotation_quaternion.copy();targets.append((f,b.name,q))
    for f,n,q in targets:
        b=p[n];b.rotation_quaternion=q;b.keyframe_insert(data_path='rotation_quaternion',frame=f,group=n)
r.animation_data.action=bpy.data.actions['chr_fish_cast'];s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)

