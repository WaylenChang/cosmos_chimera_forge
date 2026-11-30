# Sculpt features in the neutral surface and carry the same offsets through every mouth key.
def gaussian(x,h,xc,hc,w,d):
    return exp(-((x-xc)/w)**2-((h-hc)/d)**2)
for i,v in enumerate(head.data.vertices):
    x,y,z=v.co/u;h=684-z;xx=abs(x)
    if y>-12:continue
    g=gaussian
    offset=(2.6*g(xx,h,6.0,64.3,3.3,2.6)-1.9*g(xx,h,4.1,66,1.7,1.2)
            +2.8*g(xx,h,11,47.5,8,2.9)+2.7*g(xx,h,16,59,8,6)
            +1.2*g(xx,h,2.5,69,1.4,3)-1.5*g(xx,h,12,70,5,8))
    dy=-u*offset
    for k in head.data.shape_keys.key_blocks:k.data[i].co.y+=dy
    v.co=head.data.shape_keys.key_blocks[0].data[i].co
# Coherent outward normals across the reconstructed mouth border.
bm=bmesh.new();bm.from_mesh(head.data);bm.faces.ensure_lookup_table()
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
flips=[f.index for f in bm.faces if f.normal.dot(head.data.polygons[f.index].normal)<0]
bm.free()
for i in flips:head.data.polygons[i].flip()
head.data.update()
# Model lip rolls around the moving rim; all visemes keep the displacement.
lipmat=mat('Vermilion | muted copper rose',(.385,.141,.091))
me.materials.append(lipmat)
rim={i for f in me.polygons if f.material_index==6 for i in f.vertices}
inner=[f for f in me.polygons if f.material_index==0 and len(f.vertices)==4 and len(rim.intersection(f.vertices))==2]
outer=set()
for f in inner:
    outer.update(set(f.vertices)-rim);f.material_index=len(me.materials)-1
for i in outer:
    v=me.vertices[i];factor=max(.0,1-(v.co.x/.029)**2)
    for k in me.shape_keys.key_blocks:k.data[i].co.y-=.00155*factor
    v.co=me.shape_keys.key_blocks[0].data[i].co
# Evaluate the new head for all overlaid features.
points=[v.co.copy() for v in me.vertices]

