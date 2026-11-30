"""Form a continuous wrist and hand, bound to the existing Kairos rig. Run on v4."""
from pathlib import Path
from math import sin, cos, pi, exp, radians
import bpy
from mathutils import Vector, Quaternion
from mathutils.kdtree import KDTree

root=Path(__file__).resolve().parent
unit=1.78/679
rig=bpy.data.objects['Kairos | pose rig']
def smooth(a,b,x):
    v=max(0,min(1,(x-a)/(b-a)))
    return v*v*(3-2*v)
def pigment(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=.65
    return m
skin=pigment('Bronze skin | hands',(.51,.235,.127))
nail=pigment('Nails | warm keratin',(.56,.30,.204))
bs=next(n for n in skin.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
attr=skin.node_tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='Skin tone'
skin.node_tree.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
def mesh_obj(name,verts,faces,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();me.materials.append(mat)
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
    for f in me.polygons:f.use_smooth=True
    return ob
def bind(ob):
    ob.parent=rig
    m=ob.modifiers.new('Wrist and digit deformation','ARMATURE');m.object=rig;m.use_deform_preserve_volume=True
def ring_geometry(rows,sg,verts,faces,n=32):
    first=len(verts)
    for i,(x,y,h,width,height) in enumerate(rows):
        for j in range(n):
            a=2*pi*j/n
            verts.append((sg*x*unit,(y+width*cos(a))*unit,(684-h+height*sin(a))*unit))
            if i:
                b=first+(i-1)*n+j;c=first+(i-1)*n+(j+1)%n;faces.append((b,c,c+n,b+n))
    faces.extend((tuple(reversed(range(first,first+n))),tuple(range(len(verts)-n,len(verts)))))
for side,sg in [('L',1),('R',-1)]:
    verts=[];faces=[];fingers=[]
    body=[(171,0,132,18.0,18.5),(181,0,132,19.0,20),(195,.3,132,18.4,19.3),(210,.4,132,15.6,15.5),(229,.5,131.7,12.4,11.8),(240,0,131.5,10.5,9.2),(248,0,131.5,10.3,8.2),(252,-.3,131.5,11.3,8.1),(260,-.6,131.8,13.5,8.1),(269,-.2,132,13.5,7.1),(274,0,131.8,12.8,5.8),(279,.2,131.6,10.2,3.8)]
    ring_geometry(body,sg,verts,faces)
    for i,(length,y) in enumerate([(28,-9),(34,-3),(31,3),(23,9),(18,-13)]):
        thumb=i==4
        start=256 if thumb else 275
        def axis(t):
            spread=((-1.2,-.45,.45,1.5,-7.4)[i])*smooth(0,.9,t)
            return (start+length*t,y+spread,(134 if thumb else 131.3)+1.8*t+(.6 if thumb else 0))
        rows=[]
        for t,width,height in [(-.15,3.9,4.4),(.02,3.55,4.1),(.18,2.72,3.65),(.33,2.53,3.25),(.46,2.83,3.40),(.60,2.48,2.88),(.76,2.22,2.66),(.84,2.27,2.55),(.92,2.15,2.30),(.98,1.52,1.68),(1,.45,.55)]:
            p=axis(t);rows.append((*p,width,height))
        ring_geometry(rows,sg,verts,faces,20)
        fingers.append((start,length,y,axis(.89)))
    obj=mesh_obj('Forearm and hand.'+side,verts,faces,skin)
    bpy.context.view_layer.objects.active=obj
    # Voxel union welds the intersecting thenar pad and all five metacarpal roots.
    obj.data.remesh_voxel_size=.0021
    bpy.ops.object.voxel_remesh()
    sm=obj.modifiers.new('Soften webs','SMOOTH');sm.factor=.58;sm.iterations=4
    bpy.ops.object.modifier_apply(modifier=sm.name)
    for f in obj.data.polygons:f.use_smooth=True
    color=obj.data.color_attributes.new(name='Skin tone',type='FLOAT_COLOR',domain='POINT')
    groups={n:obj.vertex_groups.new(name=n) for n in ['Fore.'+side,'Hand.'+side]+[f'Digit{i}.{j}.{side}' for i in range(1,6) for j in range(1,4)]}
    for v in obj.data.vertices:
        x=sg*v.co.x/unit;y=v.co.y/unit;h=684-v.co.z/unit
        wrist=smooth(238,256,x)
        options=[]
        for i,(start,length,cy,tip) in enumerate(fingers):
            t=(x-start)/length
            mid=cy+(tip[1]-cy)*smooth(0,.9,t)
            dist=abs(y-mid)
            reach=smooth(-.12,.17,t)
            if i==4:reach*=smooth(-9,-14,y) if y< -9 else 0
            options.append((dist,reach,t,i))
        dist,w,t,i=min((o for o in options if o[1]>0),default=(0,0,0,0))
        if x<275:w*=1-smooth(2.5,5,dist)
        a=smooth(.36,.56,t);b=smooth(.75,.94,t)
        weights=[('Fore.'+side,1-wrist),('Hand.'+side,wrist*(1-w))]
        weights.extend((f'Digit{i+1}.{j}.{side}',wrist*w*f) for j,f in enumerate((1-a,a-b,b),1))
        for n,f in weights:
            if f>0:groups[n].add([v.index],f,'REPLACE')
        # Dorsal tendon ridges converge at the wrist; knuckle pads follow the four rays.
        if x>245 and h<133:
            relief=0.0
            for cy in (-9,-3,3,9):
                ridge_y=cy*(.32+.68*smooth(246,275,x))
                relief+=1.05*exp(-((y-ridge_y)/1.5)**2-((x-264)/12)**2)
                relief+=1.65*exp(-((y-cy)/2.6)**2-((x-274)/3.9)**2)
            v.co.z+=relief*unit*(1-smooth(125,133,h))
        blush=smooth(251,290,x)*.35+smooth(131,142,h)*.22
        dorsal=1-smooth(121,136,h)
        color.data[v.index].color=(.46+.07*blush+.023*dorsal,.207+.020*blush+.012*dorsal,.105+.025*blush+.008*dorsal,1)
    bind(obj)
    for i,(start,length,cy,(cx,y,h)) in enumerate(fingers):
        # A thin curved nail plate lies on the dorsal side of the distal phalanx.
        nv=[];nf=[]
        for j in range(7):
            u=j/6
            for k in range(9):
                a=k/4-1
                width=(1.39+.27*sin(pi*u))*(1-.17*abs(2*u-1))
                px=cx+(u-.5)*length*.19
                ph=h-(2.33-.63*u+.34*sin(pi*u))+.64*a*a
                nv.append((sg*px*unit,(y+a*width)*unit,(684-ph)*unit))
                if j and k:
                    q=j*9+k;nf.append((q-10,q-9,q,q-1))
        plate=mesh_obj(f'Nail {i+1}.{side}',nv,nf,nail)
        g=plate.vertex_groups.new(name=f'Digit{i+1}.3.{side}');g.add(list(range(len(nv))),1,'REPLACE');bind(plate)
    for n in ['Palm.'+side,'Forearm.'+side]+[f'Digit {i}.{side}' for i in range(1,6)]:
        bpy.data.objects.remove(bpy.data.objects[n],do_unlink=True)
# The collapsible rod has one animatable mounting point, with its existing
# bindings preserved at rest. A second action carries it in the right hand.
from mathutils import Matrix
import sys
sys.path.insert(0,str(root.parents[1]/'tools/acg-character'))
from acg_render import art_pose
scene=bpy.context.scene;scene.frame_set(1)
rod_parts=[o for o in scene.objects if o.name.startswith('Rod |')]
world={o:o.matrix_world.copy() for o in rod_parts}
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
rd=rig.data.edit_bones.new('Fishing rod')
rd.head=(75*unit,39*unit,(684-282)*unit)
rd.tail=(111*unit,42*unit,(684-5)*unit)
rd.parent=rig.data.edit_bones['Chest']
bpy.ops.object.mode_set(mode='OBJECT')
for o in rod_parts:
    o.parent=rig;o.parent_type='BONE';o.parent_bone='Fishing rod'
    o.matrix_world=world[o]
# Turned cork sits around the grip section of the telescopic blank.
cork=pigment('Sea cork | handle',(.28,.13,.052))
nt=cork.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=85;tex.inputs['Detail'].default_value=2.5
ramp=nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.29;ramp.color_ramp.elements[0].color=(.112,.052,.025,1)
ramp.color_ramp.elements[1].position=.7;ramp.color_ramp.elements[1].color=(.49,.265,.111,1)
nt.links.new(tex.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.0006
nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
for label,mat,rows in [('Cork grip',cork,[(0,3.7),(1.6,4.8),(5,4.5),(12,4.1),(30,4.1),(43,4.6),(47,4.4),(49,3.5)]),('Butt cap',bpy.data.materials['Gunmetal'],[(-1,3.6),(-.4,4.6),(1.1,4.8),(2.3,4.7)]),('Winding check',bpy.data.materials['Worn brass'],[(46.5,4.45),(47,4.7),(48,4.6),(49,3.8)])]:
    vs=[];fs=[]
    for j,(dist,rad) in enumerate(rows):
        for k in range(32):
            a=k*2*pi/32
            vs.append(((75+.13*dist+rad*cos(a))*unit,(39+.01*dist+rad*sin(a))*unit,(684-283+dist)*unit))
            if j:
                n=(j-1)*32+k;m=(j-1)*32+(k+1)%32;fs.append((n,m,m+32,n+32))
    fs.extend([tuple(reversed(range(32))),tuple(range(len(vs)-32,len(vs)))])
    grip_obj=mesh_obj('Rod | '+label,vs,fs,mat)
    g=grip_obj.vertex_groups.new(name='Fishing rod');g.add(list(range(len(vs))),1,'REPLACE');bind(grip_obj)
idle=rig.animation_data.action;idle.use_fake_user=True
action=idle.copy();action.name='Kairos | check the fishing rod'
rig.animation_data.action=action
rod=rig.pose.bones['Fishing rod']
for frame,phase in [(1,0),(25,1),(49,0)]:
    scene.frame_set(frame)
    art_pose(rig,{'aim':[('Arm.R',(-.48,-.49,-.73)),('Fore.R',(.28,-.85,.45+.09*phase)),('Arm.L',(.35,-.16,-.92)),('Fore.L',(-.26,-.63,-.74))]})
    # Turn the hand so the rod follows the folded fingers across the palm.
    for finger in range(1,6):
        for j,amount in enumerate((51,58,37),1):
            pb=rig.pose.bones[f'Digit{finger}.{j}.R'];rest=pb.bone.matrix_local.to_quaternion()
            axis=Vector((0,-1,0)) if finger!=5 else Vector((0,-.94,-.34)).normalized()
            pb.rotation_quaternion=rest.inverted()@Quaternion(axis,radians((amount if finger!=5 else amount*.27) + ((-4.4,6.4,3,-2,-4.0)[finger-1] if j==1 else 0)))@rest
    bpy.context.view_layer.update()
    palm=rig.pose.bones['Hand.R'];relative=palm.matrix@palm.bone.matrix_local.inverted()
    # Translate the rod butt below the pinky. Its axis crosses the four
    # proximal phalanges and exits the thumb-index web.
    grasp=relative@Vector((-273.32*unit,0,(684-142.91)*unit))
    axis=(relative.to_3x3()@Vector((-.074,-1,-.246))).normalized()
    if axis.z<0:axis=-axis
    # Rotate the wrist and rod together; leave the sight line beside the face.
    wanted=Vector((-.46,-.35,.815)).normalized()
    adjust=axis.rotation_difference(wanted)
    wrist=palm.matrix.translation.copy()
    palm.matrix=Matrix.Translation(wrist)@adjust.to_matrix().to_4x4()@Matrix.Translation(-wrist)@palm.matrix
    bpy.context.view_layer.update()
    relative=palm.matrix@palm.bone.matrix_local.inverted()
    grasp=relative@Vector((-273.32*unit,0,(684-142.91)*unit))
    axis=wanted
    direction=rod.bone.matrix_local.to_3x3().col[1].normalized()
    rot=direction.rotation_difference(axis)@rod.bone.matrix_local.to_quaternion()
    rod.matrix=Matrix.Translation(grasp-axis*.062)@rot.to_matrix().to_4x4()
    head=rig.pose.bones['Head']
    head.rotation_quaternion=Quaternion((0,1,0),radians(-10+3*phase))@Quaternion((1,0,0),radians(6))
    for pb in rig.pose.bones:pb.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=pb.name)
    rod.keyframe_insert(data_path='location',frame=frame,group=rod.name)
action.use_fake_user=True
rig.animation_data.action=idle
rod.matrix_basis=Matrix.Identity(4)
for path in ('location','rotation_quaternion'):
    rod.keyframe_insert(data_path=path,frame=1,group=rod.name)
bpy.context.scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Kairos-v5.blend'))









