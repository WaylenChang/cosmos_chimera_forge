import bpy,bmesh,collections,numpy as np
r=bpy.data.objects['Kairos | pose rig'];r.data.pose_position='REST';bpy.context.view_layer.update()
h=next(o for o in bpy.data.objects if o.name.startswith('04 •'));print([(i,m.name) for i,m in enumerate(h.data.materials)])
bm=bmesh.new();bm.from_mesh(h.data);sets=collections.defaultdict(set)
for e in bm.edges:
 m=tuple(sorted(set(f.material_index for f in e.link_faces)))
 if len(m)>1:sets[m].update(v.index for v in e.verts)
for m,inds in sets.items():
 arr=np.array([tuple(h.data.vertices[i].co) for i in inds]);print(m,len(inds),arr.min(0),arr.max(0))
print([(o.name,[sp.type for sp in o.data.splines],len(o.data.splines[0].points),o.data.bevel_depth,o.matrix_world) for o in bpy.data.objects if o.name.startswith('Headband')])
print([o.name for o in bpy.context.visible_objects if any(s in o.name.lower() for s in ('hair','crown','temple','nape','forelock','lock','curl','band','wave'))])
