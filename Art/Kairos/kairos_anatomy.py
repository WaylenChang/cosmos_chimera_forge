"""Author Kairos's editable anatomical fitting mesh from the CC0 HM08 body."""
from pathlib import Path
import sys,json,bpy,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from kairos_human_source import source_mesh
p,faces,j=source_mesh()
s=bpy.context.scene;rig=bpy.data.objects['Kairos | pose rig'];coll=bpy.data.collections['Fitting | body surface']
for old in list(coll.objects):bpy.data.objects.remove(old,do_unlink=True)
unit=1.78/679
def anchor(name,tail=False):
    b=rig.data.bones[name];return np.array(b.tail_local if tail else b.head_local)
def frame(direction,across):
    u=direction/np.linalg.norm(direction);v=across-u*np.dot(u,across);v/=np.linalg.norm(v)
    return np.array([u,v,np.cross(u,v)]).T
def transform(a,b,c,d,scale,srcside=(0,1,0),dstside=(0,1,0)):
    f=frame(b-a,np.array(srcside,dtype=float));g=frame(d-c,np.array(dstside,dtype=float))
    mat=g@np.diag([np.linalg.norm(d-c)/np.linalg.norm(b-a),scale,scale])@f.T
    return (p-a)@mat.T+c
# Axial trunk fitting keeps mass through the pectorals while the arm groups
# rotate from the source's lowered arms to the character's T-pose.
trunk=p.copy()
trunk[:,2]=np.interp(p[:,2],[0,.92,1.06,1.23,1.38,1.48,1.53,1.62],[.003,.966,1.09,1.255,1.43,1.521,1.574,1.65])
trunk[:,0]*=np.interp(p[:,2],[.92,1.08,1.31,1.42,1.52],[1.04,.98,1.10,1.06,.91])
trunk[:,1]=.012+(p[:,1]+.008)*1.09
# Derive the ankle and toe pivots directly from the same foot geometry.
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
def foot_coord(point,side):
    sg=1 if side=='L' else -1
    q=point-j[side.lower()+'-ankle']+np.array([sg*.137,.013,.106])
    q[2]=.004+(point[2]-.002)*1.20
    return q
for side in ['L','R']:
    lr=side.lower()
    def add_bone(name,a,b,parent):
        bone=rig.data.edit_bones.new(name);bone.head=foot_coord(a,side);bone.tail=foot_coord(b,side);bone.parent=rig.data.edit_bones[parent]
    add_bone('Foot.'+side,j[lr+'-ankle'],j[lr+'-toe-2-1'],'Shin.'+side)
    for n in range(1,6):
        add_bone(f'Toe{n}.'+side,j[f'{lr}-toe-{n}-1'],j[f'{lr}-toe-{n}-3'],'Foot.'+side)
bpy.ops.object.mode_set(mode='OBJECT')
# The molded sole and shell travel with the foot while the shaft bends into the shin.
for ob in bpy.data.collections['Wardrobe 04 | deck boots'].objects:
    if ob.type!='MESH':continue
    side=next((t for t in ('L','R') if ob.vertex_groups.get('Shin.'+t)),None)
    if not side:continue
    shin=ob.vertex_groups['Shin.'+side];foot=ob.vertex_groups.new(name='Foot.'+side)
    for v in ob.data.vertices:
        w=max(0,min(1,(.15-v.co.z)/.07))
        foot.add([v.index],w,'REPLACE');shin.add([v.index],1-w,'REPLACE')
out=np.zeros_like(p);total=np.zeros(len(p));votes={}
wtable=json.loads((root/'qa/hm-weights.json').read_text())['weights']
for name,pairs in wtable.items():
    base,_,side=name.partition('.');lr=side.lower();dst='Chest';points=trunk
    sg=1 if side=='L' else -1
    if base.startswith(('upperarm','lowerarm','wrist','metacarpal','finger','upperleg','lowerleg','foot','toe')):
        def joint(n):return j[lr+'-'+n]
        breadth=joint('finger-5-1')-joint('finger-2-1')
        if base.startswith('upperarm'):a,b=joint('shoulder'),joint('elbow');dst='Arm.'+side;c,d=anchor(dst),anchor(dst,True);points=transform(a,b,c,d,1.12)
        elif base.startswith('lowerarm'):a,b=joint('elbow'),joint('hand');dst='Fore.'+side;c,d=anchor(dst),anchor(dst,True);points=transform(a,b,c,d,1.03,breadth)
        elif base.startswith(('wrist','metacarpal')):
            dst='Hand.'+side;a,b=joint('hand'),joint('finger-3-1');c,d=anchor(dst),anchor('Digit2.1.'+side);points=transform(a,b,c,d,.77,breadth)
        elif base.startswith('finger'):
            n,k=map(int,base[6:].split('-'));digit=[5,1,2,3,4][n-1]
            dst=f'Digit{digit}.{k}.{side}';a,b=joint(f'finger-{n}-{k}'),joint(f'finger-{n}-{k+1}')
            points=transform(a,b,anchor(dst),anchor(dst,True),.87,breadth)
        elif base.startswith('upperleg'):
            dst='Thigh.'+side;points=transform(joint('upper-leg'),joint('knee'),anchor(dst),anchor(dst,True),1.02)
        elif base.startswith('lowerleg'):
            dst='Shin.'+side;c=anchor(dst);d=np.array([sg*.137,.013,.106]);points=transform(joint('knee'),joint('ankle'),c,d,.99)
        else:
            dst=(('Toe'+base[3:].split('-')[0]) if base.startswith('toe') else 'Foot')+'.'+side;points=p-joint('ankle')+np.array([sg*.137,.013,.106])
            points[:,2]=.004+(p[:,2]-.002)*1.20
    elif base.startswith(('pelvis','root','spine04','spine05')):dst='Hips'
    elif base.startswith(('neck','head')):dst='Chest'
    arr=np.array(pairs);idx=arr[:,0].astype(int);w=arr[:,1]
    out[idx]+=points[idx]*w[:,None];total[idx]+=w
    votes.setdefault(dst,np.zeros(len(p)))[idx]+=w
ok=total>1e-5;out[ok]/=total[ok,None];out[~ok]=trunk[~ok]
# Retain all body faces below the source neck ring; Kairos owns the head.
faces=[f for f in faces if max(p[i,2]+.028*max(0,min(1,(-p[i,1]-.023)/.062)) for i in f)<1.535]
ids=sorted(set(i for f in faces for i in f));newidx={v:i for i,v in enumerate(ids)}
me=bpy.data.meshes.new('HM08 | fitted body topology');me.from_pydata(out[ids].tolist(),[],[tuple(newidx[i] for i in f) for f in faces]);me.update()
o=bpy.data.objects.new('Kairos | editable fitting anatomy',me);coll.objects.link(o);o.parent=rig
me.materials.append(bpy.data.materials['Sundried copper'])
for f in me.polygons:f.use_smooth=True
for n,ws in votes.items():
    g=o.vertex_groups.new(name=n)
    for vi in ids:
        if ws[vi]>.00001:g.add([newidx[vi]],ws[vi]/total[vi],'REPLACE')
o.modifiers.new('Kairos skeleton','ARMATURE').object=rig
o['Geometry source']='MakeHuman HM08 and official morph/weights, CC0 (2020–2021)'
# The neck from the painted outfit contains the shirt collar; hide it only on the fitting layer.
neck=bpy.data.collections.new('Wardrobe | painted neckline');s.collection.children.link(neck)
ob=bpy.data.objects['03 • Neck']
for col in list(ob.users_collection):col.objects.unlink(ob)
neck.objects.link(ob);s.view_layers['03 | Body fitting'].layer_collection.children[neck.name].exclude=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Kairos-v7.blend'))

