"""Refit the painted head against Kairos's orthographic profile. Run on v3."""
from pathlib import Path
from mathutils import Vector
import bpy

root=Path(__file__).resolve().parent
unit=1.78/679
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)
def curve(points,h):
    for (a,v),(b,w) in zip(points,points[1:]):
        if h<=b:return v+(w-v)*smooth(a,b,h)
    return points[-1][1]
# Depth corrections in design pixels. The mouth/chin plane was recessed relative
# to the nose. Taper through both cheeks and through the underside of the jaw.
offsets=[(20,0),(44,0),(52,1),(58,2),(62,4),(65,2),(68,-1),(72,-4),(75,-6),(79,-9),(83,-12),(87,-16),(91,-17),(102,0)]
head=bpy.data.objects['04 • Sculpted brow, cheeks, nose and jaw']
for key in head.data.shape_keys.key_blocks:
    for i,v in enumerate(key.data):
        base=head.data.vertices[i].co
        h=684-base.z/unit
        w=smooth(-1,19,-base.y/unit)* (1-smooth(16,31,abs(base.x/unit)))
        v.co.y+=unit*curve(offsets,h)*w
for i,v in enumerate(head.data.vertices):v.co=head.data.shape_keys.key_blocks[0].data[i].co
atlas=bpy.data.images['turnaround-atlas.png']
cache={}
def side_mat(base):
    if base in cache:return cache[base]
    m=base.copy();m.name=base.name+' • temple blend'
    nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    target=bs.inputs['Base Color'];prior=target.links[0].from_socket if target.links else None
    mix=nt.nodes.new('ShaderNodeMixRGB')
    if prior:nt.links.new(prior,mix.inputs[1])
    else:mix.inputs[1].default_value=target.default_value
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=atlas
    uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='Profile'
    nt.links.new(uv.outputs[0],tex.inputs[0]);nt.links.new(tex.outputs[0],mix.inputs[2])
    attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Profile weight'
    nt.links.new(attr.outputs['Fac'],mix.inputs[0]);nt.links.new(mix.outputs[0],target)
    cache[base]=m;return m
for obj in [head,bpy.data.objects['Ear.L'],bpy.data.objects['Ear.R'],bpy.data.objects['05 • Crown and wrapped hairline']]:
    me=obj.data;original=me.uv_layers.active.name
    uv=me.uv_layers.new(name='Profile');mask=me.attributes.new('Profile weight','FLOAT','POINT')
    for v in me.vertices:
        x,y,z=[a/unit for a in v.co];h=684-z
        w=smooth(-22,-6,y)*(1-smooth(20,35,y))*smooth(12,23,abs(x))
        if obj.name.startswith('Ear'):w=1
        if obj==head and h>86:w*=1-smooth(86,91,h)
        mask.data[v.index].value=w
    for loop in me.loops:
        p=me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=((772+p.y/unit)/2172,1-(13.5+1.03*(684-p.z/unit))/724)
    me.uv_layers.active=me.uv_layers[original];me.uv_layers[original].active_render=True
    for i,m in enumerate(me.materials):
        if i<=2:me.materials[i]=side_mat(m)
# Lay the twisted band along the diagonal in the profile drawing. Follow the
# union of the crown and scalp so the rear binding stays against the hair.
import math
from mathutils.bvhtree import BVHTree
def bvh(obj):
    return BVHTree.FromPolygons([v.co for v in obj.data.vertices],[p.vertices[:] for p in obj.data.polygons])
surfaces=[bvh(head),bvh(bpy.data.objects['05 • Crown and wrapped hairline'])]
for band in [o for o in bpy.data.objects if o.name.startswith('Headband •')]:
    for spline in band.data.splines:
        for v in spline.points:
            x,y,z,_=v.co
            theta=math.atan2(x/32,-(y/unit-4)*unit/29)
            h=684-z/unit+8*(1-math.cos(theta))
            direction=Vector((math.sin(theta),-math.cos(theta),0))
            origin=Vector((0,4*unit,(684-h)*unit))
            hits=[tree.ray_cast(origin+direction*.19,-direction)[0] for tree in surfaces]
            hit=max((p for p in hits if p is not None),key=lambda p:(p-origin).length)
            point=hit+direction*unit*(.9+.45*math.sin(29*theta))
            v.co=(*point,1)

# Replace the short conical tips with long lenticular meshes following the
# direction of growth. Cross-section tapers in both width and thickness.
from mathutils.geometry import interpolate_bezier
scalp=bpy.data.objects['05 • Crown and wrapped hairline']
for old in [o for o in bpy.data.objects if o.name.startswith('Hair • swept lock')]:
    bpy.data.objects.remove(old,do_unlink=True)
base=bpy.data.materials['Midnight indigo']
def hair_tone(name,rgb):
    m=base.copy();m.name=name;m.diffuse_color=(*rgb,1)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=.48
    return m
tones=[hair_tone('Indigo • undersweep',(.015,.023,.044)),hair_tone('Indigo • crown',(.025,.039,.069)),hair_tone('Indigo • glancing ridge',(.036,.052,.085))]
def lock(name,ctrl,width,tone):
    path=interpolate_bezier(*[Vector((x,y,-h)) for x,y,h in ctrl],18)
    coords=[];faces=[]
    for i,p in enumerate(path):
        t=i/(len(path)-1);tangent=(path[min(i+1,17)]-path[max(i-1,0)]).normalized()
        normal=Vector((p.x/36,(p.y-4)/34,(p.z+40)/31)).normalized()
        across=tangent.cross(normal).normalized();normal=across.cross(tangent).normalized()
        w=width*(.025+math.sin(math.pi*t)**.72)*(1.18-.43*t)
        for k in range(10):
            a=k*math.tau/10;q=p+across*(math.cos(a)*w)+normal*(math.sin(a)*w*.42)
            coords.append((q.x*unit,q.y*unit,(684+q.z)*unit))
    for i in range(17):
        for k in range(10):
            l=(k+1)%10;faces.append((10*i+k,10*i+l,10*(i+1)+l,10*(i+1)+k))
    faces.extend([tuple(range(9,-1,-1)),tuple(range(170,180))])
    me=bpy.data.meshes.new(name);me.from_pydata(coords,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    painted=tones[tone]
    if not painted.node_tree.nodes.get('Hair grain'):
        nt=painted.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        tx=nt.nodes.new('ShaderNodeTexImage');tx.name='Hair grain';tx.image=atlas
        mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.65
        mix.inputs[1].default_value=bs.inputs['Base Color'].default_value
        nt.links.new(tx.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    me.materials.append(painted)
    grain=me.uv_layers.new(name='Painted hair grain')
    for poly in me.polygons:
        for li in poly.loop_indices:
            row,col=divmod(me.loops[li].vertex_index,10)
            cross=math.cos(col*math.tau/10)
            grain.data[li].uv=((757+row*.94+tone*2)/2172,1-(35+row*.49+cross*4)/724)
    for f in me.polygons:f.use_smooth=True
    g=ob.vertex_groups.new(name='Head');g.add(list(range(len(coords))),1,'REPLACE')
    ob.parent=scalp.parent;ob.modifiers.new('Follow head','ARMATURE').object=scalp.parent
def crown(t,r,h):
    return (r*math.sin(t),4-r*.95*math.cos(t),h)
for i in range(19):
    t=i*math.tau/19
    lock('Crown | combed wave', [crown(t-.93,10,14),crown(t-.65,21,2+(i%3)),crown(t-.24,40,17+(i%2)*3),crown(t+.13*math.sin(t*3),32+3*math.sin(t*2.3),29+(i%4)*1.7)],4.9+(i%3)*.8,i%3)
for i in range(9):
    t=i*math.tau/9
    lock('Crown | loose curl',[crown(t-1.2,4,14),crown(t-.75,10,1),crown(t-.32,24,6),crown(t,26,19)],5.1,i%2+1)
for sign in (-1,1):
    for i in range(3):
        lock('Temple | tapered sideburn',[(sign*(26+i),-6+i*4,36),(sign*(32+i),-10+i*4,43),(sign*(30+i),-15+i*4,52+i*2),(sign*(26+i),-14+i*4,58+i*2)],2.9+i*.35,i%2)
    for i in range(4):
        lock('Nape | feathered ends',[(sign*(8+4*i),26-i,50),(sign*(14+4*i),32-i,61),(sign*(15+3*i),28-i,71),(sign*(16+2*i),29-i,77-i)],4.3,i%2)
lock('Forelock | loose curl',[(-8,-15,17),(-21,-29,8),(-34,-25,27),(-28,-23,38)],4.7,1)
# A hood is folded fabric: two offset surfaces meet along a stitched edge.
# Follow the established lapel and neckline path, preserving the jacket beneath.
navy=bpy.data.materials['Storm canvas'];linen=bpy.data.materials['Linen']
for old in [o for o in bpy.data.objects if o.name.startswith(('Hood • piped','Hood • linen'))]:
    bpy.data.objects.remove(old,do_unlink=True)
for side in (-1,1):
    inner=[(18,-37,136),(25,-38,116),(32,-35,103),(35,-26,94),(33,-12,89),(30,4,88),(26,19,91),(19,32,97),(8,37,101),(0,38,102)]
    outer=[(20,-37,135),(34,-35,117),(48,-31,104),(53,-21,93),(52,-7,86),(48,11,86),(41,28,94),(30,39,105),(14,44,116),(0,45,119)]
    coords=[];faces=[]
    for (ix,iy,ih),(ox,oy,oh) in zip(inner,outer):
        for f,roll in [(0,0),(.08,-.6),(.22,-1.8),(.50,-3.4),(.76,-1.7),(.97,-.4),(1,0)]:
            coords.append((side*(ix+(ox-ix)*f)*unit,(iy+(oy-iy)*f)*unit,(684-ih-(oh-ih)*f-roll)*unit))
    for r in range(9):
        for j in range(6):
            a=r*7+j;faces.append((a,a+7,a+8,a+1))
    me=bpy.data.meshes.new('Rolled collar');me.from_pydata(coords,[],faces);me.update()
    ob=bpy.data.objects.new('Hood | folded collar',me);bpy.context.scene.collection.objects.link(ob)
    for m in (navy,linen):me.materials.append(m)
    for f in me.polygons:f.material_index=int(f.index%6==1);f.use_smooth=True
    g=ob.vertex_groups.new(name='Chest');g.add(list(range(len(coords))),1,'REPLACE')
    ob.parent=scalp.parent;ob.modifiers.new('Follow chest','ARMATURE').object=scalp.parent
    mod=ob.modifiers.new('Canvas thickness','SOLIDIFY');mod.thickness=.0017
    mod=ob.modifiers.new('Rounded fold','BEVEL');mod.width=.001;mod.segments=2
# Articulate the five existing digit meshes. Keep the neutral binding horizontal.
from mathutils import Quaternion
arm=scalp.parent
bpy.context.view_layer.objects.active=arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
digits=[]
for side,sg in [('L',1),('R',-1)]:
    for f,(length,y) in enumerate([(28,-9),(34,-3),(31,3),(23,9),(18,-13)]):
        start=256 if f==4 else 275
        h=135 if f==4 else 131
        chain=[]
        for j,(lo,hi) in enumerate([(0,.46),(.46,.84),(.84,1)]):
            n=f'Digit{f+1}.{j+1}.{side}'
            eb=arm.data.edit_bones.new(n)
            eb.head=(sg*(start+lo*length)*unit,y*unit,(684-h-1.8*lo)*unit)
            eb.tail=(sg*(start+hi*length)*unit,y*unit,(684-h-1.8*hi)*unit)
            eb.parent=arm.data.edit_bones[chain[-1] if chain else 'Hand.'+side]
            eb.use_connect=bool(chain)
            chain.append(n)
        digits.append((side,sg,f,start,length,chain))
bpy.ops.object.mode_set(mode='OBJECT')
for side,sg,f,start,length,chain in digits:
    ob=bpy.data.objects[f'Digit {f+1}.{side}']
    ob.vertex_groups.clear()
    groups=[ob.vertex_groups.new(name=n) for n in chain]
    for vertex in ob.data.vertices:
        t=(sg*vertex.co.x/unit-start)/length
        w1=smooth(.36,.57,t);w2=smooth(.73,.95,t)
        for g,w in zip(groups,[1-w1,w1-w2,w2]):
            if w>0:g.add([vertex.index],w,'REPLACE')
    for j,n in enumerate(chain):
        pb=arm.pose.bones[n];base_q=pb.bone.matrix_local.to_quaternion()
        for fr,extra in [(1,0),(25,2),(49,0)]:
            degrees=([15,22,12][j]+[0,4,8,12,-4][f]+extra)
            axis=Vector((0,sg,0))
            if f==4:axis=Vector((0,.42*sg,-.90*sg)).normalized()
            pb.rotation_mode='QUATERNION'
            pb.rotation_quaternion=base_q.inverted() @ Quaternion(axis,math.radians(degrees)) @ base_q
            pb.keyframe_insert(data_path='rotation_quaternion',frame=fr,group=n)
bpy.context.scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Kairos-v4.blend'))



