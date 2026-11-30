import bpy,math,bmesh
from mathutils import Quaternion,Vector
from pathlib import Path
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];c=s.camera;d=Path(bpy.data.filepath).parent
for side in 'LR':
    ob=bpy.data.objects['Forearm and hand.'+side]
    bm=bmesh.new();bm.from_mesh(ob.data)
    assert all(e.is_manifold for e in bm.edges)
    visited=set();stack=[next(iter(bm.verts))]
    while stack:
        v=stack.pop()
        if v in visited:continue
        visited.add(v);stack.extend(e.other_vert(v) for e in v.link_edges)
    assert len(visited)==len(bm.verts)
    assert all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in ob.data.vertices)
    print(side,'connected skin',len(visited),'vertices');bm.free()
for side,sg in [('L',1),('R',-1)]:
    for pose in ['relaxed','grip']:
        s.frame_set(1)
        if pose=='grip':
            idle=r.animation_data.action;r.animation_data.action=idle.copy()
            for f in range(1,6):
                for j,deg in enumerate([53,64,42],1):
                    pb=r.pose.bones[f'Digit{f}.{j}.{side}'];q=pb.bone.matrix_local.to_quaternion()
                    axis=Vector((0,sg,0)) if f!=5 else Vector((0,sg*.54,-sg*.85)).normalized()
                    pb.rotation_quaternion=q.inverted()@Quaternion(axis,math.radians(deg if f!=5 else deg*.55))@q
                    pb.keyframe_insert(data_path='rotation_quaternion',frame=1)
        bpy.context.view_layer.update()
        center=r.matrix_world@r.pose.bones['Digit3.1.'+side].head
        v=Vector((sg*.85,-.65,-.10)).normalized();c.location=center+v*3;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=.24
        s.render.resolution_x=s.render.resolution_y=340;s.render.filepath=str(d/'qa'/f'hand-v5-{side}-{pose}.png');bpy.ops.render.render(write_still=True)

        if pose=='grip':r.animation_data.action=idle

