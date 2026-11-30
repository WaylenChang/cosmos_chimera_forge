"""Signed fingertip clearance against the evaluated cork at every animation frame."""
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene; rig=bpy.data.objects['Kairos | pose rig']
rig.animation_data.action=bpy.data.actions['Kairos | check the fishing rod']
hand=bpy.data.objects['Forearm and hand.R'];grip=bpy.data.objects['Rod | Cork grip'];dg=bpy.context.evaluated_depsgraph_get()
fingers=[]
for f in range(1,6):
    ids={g.index for g in hand.vertex_groups if g.name.startswith(f'Digit{f}.')}
    fingers.append([v.index for v in hand.data.vertices if sum(w.weight for w in v.groups if w.group in ids)>.65])
bounds=[[] for f in fingers]
for frame in range(1,50):
    s.frame_set(frame);gm=grip.evaluated_get(dg).data;hm=hand.evaluated_get(dg).data
    tree=BVHTree.FromPolygons([v.co for v in gm.vertices],[p.vertices[:] for p in gm.polygons])
    for values,ids in zip(bounds,fingers):
        nearest=[]
        for i in ids:
            p=hm.vertices[i].co;q,n,j,dist=tree.find_nearest(p)
            nearest.append(1000*(p-q).dot(n))
        values.append(min(nearest))
print('Signed cork clearance across 49 frames [mm]',[(round(min(a),2),round(max(a),2)) for a in bounds])
