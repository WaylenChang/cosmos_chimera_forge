from pathlib import Path
import bpy,bmesh,json
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;rig=bpy.data.objects['Kairos | pose rig'];hand=bpy.data.objects['Forearm and hand.R'];grip=bpy.data.objects['Rod | Cork grip']
dg=bpy.context.evaluated_depsgraph_get();report={}
for o in [bpy.data.objects['Overalls | continuous saddle and legs'],bpy.data.objects['Sea jacket | sewn shell and sleeves']]:
    bm=bmesh.new();bm.from_mesh(o.data);faces=set(bm.faces);islands=[]
    while faces:
        stack=[faces.pop()];total=0
        while stack:
            f=stack.pop();total+=1
            for e in f.edges:
                for q in e.link_faces:
                    if q in faces:faces.remove(q);stack.append(q)
        islands.append(total)
    report[o.name]=sorted(islands,reverse=True);bm.free()
head=next(o for o in s.objects if o.name.startswith('04 •'))
assert all(not m.node_tree.nodes.get('ShaderNodeTexImage') and not any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes) for m in head.data.materials)
assert all(k.value==0 for k in list(head.data.shape_keys.key_blocks)[1:])
ids=[v.index for v in hand.data.vertices if v.co.x<-.708 and sum(g.weight for g in v.groups if hand.vertex_groups[g.group].name.startswith('Digit5'))>.65]
for act in ['chr_fish_cast','chr_fish_wait','chr_fish_reel']:
    a=bpy.data.actions[act];rig.animation_data.action=a;mins=[]
    for fr in range(1,int(a.frame_range[1])+1):
        s.frame_set(fr);g=grip.evaluated_get(dg);h=hand.evaluated_get(dg)
        tr=BVHTree.FromPolygons([g.matrix_world@v.co for v in g.data.vertices],[f.vertices[:] for f in g.data.polygons])
        distances=[]
        for i in ids:
            pt=h.matrix_world@h.data.vertices[i].co;q,n,_,_=tr.find_nearest(pt);distances.append(1000*(pt-q).dot(n))
        mins.append(min(distances))
    report[act]=[len(mins),min(mins),max(mins)]
print(report)
(Path(bpy.data.filepath).parent/'qa'/'surface-audit.json').write_text(json.dumps(report,indent=2))
