"""Separate the creel's carrier from the coat. Each outfit gets its fitted harness."""
from pathlib import Path
from math import sqrt,sin,pi
from mathutils import Vector
import bpy
s=bpy.context.scene;rig=bpy.data.objects['Kairos | pose rig'];unit=1.78/679
kit=bpy.data.collections['Equipment | creel, fishing gear and harness']
for o in list(kit.objects):
    if o.name.startswith('Harness'):bpy.data.objects.remove(o,do_unlink=True)
def mesh(name,coll,verts,faces,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);coll.objects.link(ob);me.materials.append(mat)
    g=ob.vertex_groups.new(name='Chest');g.add(list(range(len(verts))),1,'REPLACE');ob.parent=rig;ob.modifiers.new('Carry','ARMATURE').object=rig
    for f in me.polygons:f.use_smooth=True
    return ob
fiber=bpy.data.materials['Flax | spun'];brass=bpy.data.materials['Worn brass'];leather=bpy.data.materials['Split bamboo']
for mode in ('jacket','shirtsleeves'):
    c=bpy.data.collections.new('Equipment | straps in '+mode);s.collection.children.link(c)
    for layer in s.view_layers:
        layer.layer_collection.children[c.name].exclude=(layer.name.startswith('03') or (layer.name.startswith('01')!=(mode=='jacket')))
    for sg in (-1,1):
        path=[(70,60,128),(56,39,101),(51,20,91),(51,3,89),(53,-12,96),(55,-22,105),(60,-26,121),(65,-24,140),(70,-19,157),(74,-13,174),(78,-5,191),(81,4,207),(83,15,223),(86,32,234),(90,51,239),(89,72,239)]
        if mode=='shirtsleeves':
            path=[(x-(9*sin(pi*i/(len(path)-1))),y+(3 if y<0 else 0),h+(7 if 1<i<6 else 0)) for i,(x,y,h) in enumerate(path)]
        points=[Vector((sg*x*unit,y*unit,(684-h)*unit)) for x,y,h in path]
        # The strip rotates from the shoulder plane to the flank, then enters the creel.
        cross=[]
        for i,p in enumerate(points):
            t=(points[min(len(points)-1,i+1)]-points[max(i-1,0)]).normalized()
            v=Vector((sg,0,0)).lerp(Vector((0,1,0)),max(0,min(1,(i-9)/5)))
            cross.append((v-t*v.dot(t)).normalized())
        for label,width,offset,mat in [('woven webbing',5.3,0,fiber),('left binding',.62,-4.9,leather),('right binding',.62,4.9,leather)]:
            verts=[];faces=[]
            for i,(p,v) in enumerate(zip(points,cross)):
                for j in range(3):
                    verts.append(p+v*(offset+width*(j-1))*unit)
                if i:
                    for k in [0,1]:
                        a=(i-1)*3+k;faces.append((a,a+3,a+4,a+1))
            ob=mesh('Harness | '+label,c,verts,faces,mat)
            su=ob.modifiers.new('Smooth strap','SUBSURF');su.levels=2
            so=ob.modifiers.new('Woven thickness','SOLIDIFY');so.thickness=.0018
        # Two raised transverse brass keepers secure the shoulder adjustment.
        for f in (.18,.51):
            center=points[7].lerp(points[8],f);v=cross[7];forward=(points[8]-points[7]).normalized()
            normal=v.cross(forward).normalized()
            if normal.y>0:normal=-normal
            verts=[]
            for z in (0,.0038):
                for x,y in [(-6,-.75),(-6,.75),(6,.75),(6,-.75)]:
                    verts.append(center+normal*z+v*x*unit+forward*y*unit)
            mesh('Harness | brass keeper',c,verts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],brass)
r=rig;idle=bpy.data.actions['Harbour watch'];active=r.animation_data.action
r.animation_data.action=idle
for name,path in [('Hips','location'),('Foot.L','rotation_quaternion'),('Foot.R','rotation_quaternion')]:
    pb=r.pose.bones[name]
    if path=='location':pb.location=(0,0,0)
    else:pb.rotation_quaternion=(1,0,0,0)
    pb.keyframe_insert(data_path=path,frame=1,group=name)
r.animation_data.action=active;s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
