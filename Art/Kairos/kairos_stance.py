"""Establish a planted, staggered stance for the rod inspection action."""
from pathlib import Path
from math import sqrt,radians
import bpy
from mathutils import Vector,Matrix,Quaternion
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];bones=r.pose.bones
def rotate_toward(b,a,d):
    pivot=b.head.copy();rot=a.normalized().rotation_difference(d.normalized())
    b.matrix=Matrix.Translation(pivot)@rot.to_matrix().to_4x4()@Matrix.Translation(-pivot)@b.matrix
    bpy.context.view_layer.update()
for fr,phase in [(1,0),(25,1),(49,0)]:
    s.frame_set(fr)
    hips=bones['Hips']
    hips.location=hips.bone.matrix_local.to_quaternion().inverted()@Vector((.032+phase*.002,.006,-.025))
    hips.keyframe_insert(data_path='location',frame=fr,group=hips.name)
    for side,dx,dy in [('L',.031,.053),('R',-.052,-.073)]:
        th,sh,foot=[bones[n+'.'+side] for n in ['Thigh','Shin','Foot']]
        for b in (th,sh,foot):b.rotation_quaternion.identity()
        bpy.context.view_layer.update()
        h=th.head.copy();k=sh.head.copy();a=foot.head.copy()
        target=foot.bone.head_local+Vector((dx,dy,0))
        v=target-h;dist=v.length;v.normalize();upper=(k-h).length;lower=(a-k).length
        along=(upper**2-lower**2+dist**2)/(2*dist)
        pole=Vector((.1 if side=='L' else -.15,-1,0));pole=(pole-v*pole.dot(v)).normalized()
        knee=h+along*v+sqrt(max(0,upper**2-along**2))*pole
        rotate_toward(th,k-h,knee-h)
        rotate_toward(sh,foot.head-sh.head,target-sh.head)
        # Keep the entire sole planted, rotating only around world up.
        mat=(Quaternion((0,0,1),radians(-7 if side=='L' else 10)).to_matrix().to_4x4()@foot.bone.matrix_local)
        mat.translation=foot.head.copy();foot.matrix=mat;bpy.context.view_layer.update()
        for b in (th,sh,foot):b.keyframe_insert(data_path='rotation_quaternion',frame=fr,group=b.name)
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
