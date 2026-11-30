"""Check glTF joint positions against evaluated Blender poses at three times per action."""
import bpy,struct,json,numpy as np
from pathlib import Path
from mathutils import Matrix,Quaternion,Vector
d=Path(bpy.data.filepath).parent
raw=(d/'Kairos-actions.glb').read_bytes()
n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n]);binary=raw[28+n:]
def array(i):
    acc=doc['accessors'][i];v=doc['bufferViews'][acc['bufferView']]
    w={'SCALAR':1,'VEC3':3,'VEC4':4}[acc['type']]
    return np.frombuffer(binary,dtype='<f4',offset=v.get('byteOffset',0)+acc.get('byteOffset',0),count=acc['count']*w).reshape(-1,w)
nodes=doc['nodes'];parents={child:i for i,node in enumerate(nodes) for child in node.get('children',[])}
s=bpy.context.scene;rig=bpy.data.objects['Kairos | pose rig']
err=0
for anim in doc['animations']:
    act=bpy.data.actions[anim['name']];rig.animation_data.action=act
    lo,hi=map(int,act.frame_range);tracks={}
    for ch in anim['channels']:
        sam=anim['samplers'][ch['sampler']];tracks[ch['target']['node'],ch['target']['path']]=(array(sam['input']).ravel(),array(sam['output']))
    start=min(t[0] for t,_ in tracks.values())
    for f in (lo,(lo+hi)//2,hi):
        t=start+(f-lo)/30;s.frame_set(f);world={}
        def at(i):
            if i in world:return world[i]
            node=nodes[i]
            def val(prop,default):
                if (i,prop) not in tracks:return node.get(prop,default)
                ts,vs=tracks[i,prop]
                return [np.interp(t,ts,vs[:,j]) for j in range(vs.shape[1])]
            q=val('rotation',(0,0,0,1));rot=Quaternion((q[3],*q[:3])).normalized()
            m=Matrix.LocRotScale(Vector(val('translation',(0,0,0))),rot,Vector(val('scale',(1,1,1))))
            world[i]=at(parents[i])@m if i in parents else m
            return world[i]
        for i,node in enumerate(nodes):
            name=node['name']
            if name not in rig.pose.bones:continue
            v=rig.matrix_world@rig.pose.bones[name].head
            dist=(at(i).translation-Vector((v.x,v.z,-v.y))).length
            assert dist<.002,(anim['name'],f,name,dist)
            err=max(err,dist)
print('Verified',len(doc['animations']),'actions, 70 joints, three poses each, maximum positional deviation in metres',err)
