"""Fit the complete textile above the compressed hair volume."""
from mathutils.bvhtree import BVHTree
hair=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('05 •','Crown |','Temple |','Nape |','Forelock |'))]
bands=[o for o in s.objects if o.name.startswith('Headband •')]
u=1.78/679;cy=4*u
def mid(a):return (684-34-2*np.sin(a)-8*(1-np.cos(a)))*u
# Separate scalp pigment from the textile. Swept locks supply the real hair relief.
scalp=next(o for o in hair if o.name.startswith('05 •'))
basehair=bpy.data.materials.new('Hair | clean indigo undercoat');basehair.use_nodes=True
bs=next(n for n in basehair.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.024,.036,.063,1);bs.inputs['Roughness'].default_value=.57
# Retain the crown artwork above the band, but remove its painted duplicate along the actual dressing line.
attr=scalp.data.attributes.new('Clean band margin','FLOAT','POINT')
for v in scalp.data.vertices:
    a=np.arctan2(v.co.x,cy-v.co.y);t=np.clip((v.co.z-mid(a)-.007)/.011,0,1);attr.data[v.index].value=1-t*t*(3-2*t)
for i,src in enumerate(list(scalp.data.materials)):
    m=src.copy();m.name=src.name+' | clean band margin';nt=m.node_tree
    target=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color']
    prev=target.links[0].from_socket if target.links else None
    mix=nt.nodes.new('ShaderNodeMixRGB');mask=nt.nodes.new('ShaderNodeAttribute');mask.attribute_name=attr.name
    if prev:nt.links.new(prev,mix.inputs[1])
    else:mix.inputs[1].default_value=target.default_value
    mix.inputs[2].default_value=(.024,.036,.063,1);nt.links.new(mask.outputs['Fac'],mix.inputs[0]);nt.links.new(mix.outputs[0],target);scalp.data.materials[i]=m
def trees(obs):
    result=[]
    for o in obs:
        eo=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=eo.data
        result.append(BVHTree.FromPolygons([eo.matrix_world@v.co for v in m.vertices],[f.vertices[:] for f in m.polygons]))
    return result
def radius(tr,a,z):
    d=Vector((math.sin(a),-math.cos(a),0));o=Vector((0,cy,z));far=o+.35*d
    vals=[t.ray_cast(far,-d)[0] for t in tr]
    return max((h-o).dot(d) for h in vals if h is not None)
Nband=448;angles=np.arange(Nband)*2*np.pi/Nband
def angular(arr,a):return np.interp(a%(2*np.pi),np.r_[angles,2*np.pi],np.r_[arr,arr[0]])
core=trees([head,scalp]);baseR=np.array([radius(core,a,mid(a)) for a in angles])
for ob in hair:
    if ob==scalp:continue
    a=coords(ob.data.vertices);x,y,z=a.T;th=np.arctan2(x,cy-y);rad=np.hypot(x,y-cy)
    half=np.abs(z-mid(th));pressure=1-np.clip((half-.005)/.012,0,1);pressure=pressure*pressure*(3-2*pressure)
    compressed=np.maximum(rad-.0019,np.minimum(rad,angular(baseR,th)+.0043))
    ratio=1-pressure*(1-compressed/np.maximum(rad,.001))
    a[:,0]*=ratio;a[:,1]=cy+(y-cy)*ratio;put(ob.data.vertices,a);ob.data.update()
# A fitted occipital hair layer sits between skin and braid where the long locks separate.
# Rows overlap the lower crown; their taper follows the temples instead of crossing the forehead.
vs=[];fs=[];rows=24
for i,a in enumerate(angles):
    back=(1-np.cos(a))*.5;temple=np.clip((back-.10)/.26,0,1);temple=temple*temple*(3-2*temple)
    low=mid(a)+.010*(1-temple)-(.008+.003*np.cos(5*a+.45))*temple
    high=mid(a)+.034
    for j in range(rows+1):
        t=j/rows;z=low+(high-low)*t;d=Vector((np.sin(a),-np.cos(a),0));origin=Vector((0,cy,z));far=origin+.35*d
        hits=[b.ray_cast(far,-d)[0] for b in core]
        rr=max([(q-origin).dot(d) for q in hits if q is not None] or [.048])
        grain=.0005*(.5+.5*np.cos(39*a+8*t+2.8*np.sin(7*a+3*t)+1.1*np.sin(13*a)))**2
        # Below the crown the backing just clears skin; its upper edge tucks under the swept strands.
        rr+=.0006+.0028*np.sin(np.pi*t)**.7+grain*min(1,t*12)-.0055*max(0,(t-.69)/.31)**2
        vs.append((rr*d.x,cy+rr*d.y,z))
        if j:
            k=i*(rows+1)+j;l=((i+1)%Nband)*(rows+1)+j;fs.append((k-1,l-1,l,k))
m=bpy.data.meshes.new('Swept underhair');m.from_pydata(vs,[],fs);m.update()
under=bpy.data.objects.new('Hair | fitted temple and nape',m);scalp.users_collection[0].objects.link(under)
m.materials.append(basehair);grp=under.vertex_groups.new(name='Head');grp.add(list(range(len(vs))),1,'REPLACE');under.parent=r;under.modifiers.new('Head binding','ARMATURE').object=r
for f in m.polygons:f.use_smooth=True
hair.append(under)
bpy.context.view_layer.update();surface=trees([head,*hair])
# Ten heights include the edges and thickness of both cords. A short envelope bridges small gaps between locks.
sample=np.array([[radius(surface,a,mid(a)+h) for h in np.linspace(-.0075,.0075,11)] for a in angles])
env=sample.max(1)
for _ in range(10):env=np.maximum(env,(np.roll(env,1)+np.roll(env,-1))/2+.000008)
for bidx,ob in enumerate(bands):
    oldsp=ob.data.splines[0];ob.data.splines.remove(oldsp);sp=ob.data.splines.new('POLY');sp.points.add(Nband-1);sp.use_cyclic_u=True
    for i,(a,v) in enumerate(zip(angles,sp.points)):
        twist=29*a+bidx*np.pi
        rr=env[i]+.00460+.0010*np.sin(twist)
        v.co=(rr*np.sin(a),cy-rr*np.cos(a),mid(a)+.00236*np.cos(twist),1)
    ob.data.bevel_depth=.00265;ob.data.bevel_resolution=3
# Woven inner band fills the underside and supports the overlapping cords.
vs=[];fs=[]
cross=[(-.0049,.00037),(-.00515,.00105),(-.0045,.00275),(.0045,.00275),(.00515,.00105),(.0049,.00037)]
# Fit the lining by height so it contacts the underlying volume under the rounded braid.
for i,a in enumerate(angles):
    for dz,off in cross:
        local=radius(surface,a,mid(a)+dz)
        rr=env[i]+off
        vs.append((rr*np.sin(a),cy-rr*np.cos(a),mid(a)+dz))
    for j in range(len(cross)):
        k=i*len(cross)+j;l=((i+1)%Nband)*len(cross)+j
        fs.append((k,l,((i+1)%Nband)*len(cross)+(j+1)%len(cross),i*len(cross)+(j+1)%len(cross)))
m=bpy.data.meshes.new('Fitted inner weave');m.from_pydata(vs,[],fs);m.update()
o=bpy.data.objects.new('Headband | woven backing',m);bands[0].users_collection[0].objects.link(o)
m.materials.append(bpy.data.materials['Flax | spun']);grp=o.vertex_groups.new(name='Head');grp.add(list(range(len(vs))),1,'REPLACE')
o.parent=r;o.modifiers.new('Head binding','ARMATURE').object=r
for f in m.polygons:f.use_smooth=True



# Resolve contacts missed between the angular and vertical ray samples. Move only nearby supports.
band_parts=[*bands,o]
for iteration in range(40):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();required=np.zeros(Nband)
    for part in band_parts:
        ev=part.evaluated_get(dg);mm=ev.to_mesh();mm.calc_loop_triangles()
        pos=np.array([tuple(ev.matrix_world@v.co) for v in mm.vertices])
        tri=np.array([q.vertices[:] for q in mm.loop_triangles],int)
        bv=BVHTree.FromPolygons(pos,tri,all_triangles=True)
        hits={a for tree in surface for a,b in bv.overlap(tree)}
        if hits:
            pts=pos[tri[list(hits)].ravel()]
            bins=np.rint(np.arctan2(pts[:,0],cy-pts[:,1])*Nband/(2*np.pi)).astype(int)%Nband
            required[bins]=.00020
        ev.to_mesh_clear()
    if not required.any():break
    for j in range(1,8):
        required=np.maximum(required,np.maximum(np.roll(required,1),np.roll(required,-1))*.69)
    for part in bands:
        for i,v in enumerate(part.data.splines[0].points):
            v.co.x+=required[i]*np.sin(angles[i]);v.co.y-=required[i]*np.cos(angles[i])
    for v in o.data.vertices:
        i=v.index//len(cross);v.co.x+=required[i]*np.sin(angles[i]);v.co.y-=required[i]*np.cos(angles[i])
    o.data.update()
else:raise RuntimeError('Unable to clear braid from hair')
print('Verified band fit after local clearance steps',iteration)

