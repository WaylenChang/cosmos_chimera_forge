import bpy,bmesh,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];h=next(o for o in s.objects if o.name.startswith('04 •'));headmesh=h.data
hair=[o for o in s.objects if o.name.startswith(('04 •','05 •','Crown |','Temple |','Nape |','Forelock |','Hair | fitted','Ear.'))]
band=[o for o in s.objects if o.name.startswith('Headband')]
def evaluated_tree(o,dg):
    e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles()
    out=BVHTree.FromPolygons([e.matrix_world@v.co for v in me.vertices],[tri.vertices[:] for tri in me.loop_triangles],all_triangles=True)
    e.to_mesh_clear();return out
report={}
for action,fr in [('chr_idle',1),('chr_fish_cast',17),('chr_talk_gesture',20)]:
    r.animation_data.action=bpy.data.actions[action];s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
    trees={o.name:evaluated_tree(o,dg) for o in hair}
    counts={}
    for o in band:
        bandtree=evaluated_tree(o,dg);counts[o.name]={n:len(overlap) for n,tree in trees.items() if (overlap:=bandtree.overlap(tree))}
    report[action]=counts
bm=bmesh.new();bm.from_mesh(headmesh);edge=[e for e in bm.edges if {f.material_index for f in e.link_faces}=={6,7}]
ids=list({v.index for e in edge for v in e.verts});assert len(edge)==len(ids)==256
keys=headmesh.shape_keys.key_blocks;base=keys[0]
# The same vertices form the exposed lip boundary and the continuation into the mouth.
# Pair opposite points by traversal to test the seal throughout the aperture.
links={}
for e in edge:
    for a,b in (e.verts,tuple(reversed(e.verts))):links.setdefault(a.index,[]).append(b.index)
k=keys['Viseme_A'];start=max(ids,key=lambda i:k.data[i].co.x);ring=[start,max(links[start],key=lambda i:k.data[i].co.z)]
while len(ring)<len(ids):ring.append(next(v for v in links[ring[-1]] if v!=ring[-2]))
report['aperture']={}
for k in keys:
    arr=np.array([k.data[i].co[:] for i in ring])
    delta=arr[1:128]-arr[-1:-128:-1]
    report['aperture'][k.name]={'peak_vertical_mm':round(float(np.max(delta[:,2])*1000),3),'minimum_vertical_mm':round(float(np.min(delta[:,2])*1000),3),'lateral_skew_mm':round(float(np.abs(delta[:,0]).max()*1000),3)}
report['rim_shared_edges']=len(edge)
print(json.dumps(report,indent=1))
(Path(bpy.data.filepath).parent/'qa/lip-band-audit.json').write_text(json.dumps(report,indent=2))
