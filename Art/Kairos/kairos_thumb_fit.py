"""Fit the thumb pad to the cork and bake the same opposition in each grip action."""
import numpy as np
from mathutils.bvhtree import BVHTree
p=r.pose.bones;hand=bpy.data.objects['Forearm and hand.R'];cork=bpy.data.objects['Rod | Cork grip'];dg=bpy.context.evaluated_depsgraph_get()
s.frame_set(1)
bones=[p[f'Digit5.{j}.R'] for j in (1,2,3)]
names={g.index:g.name for g in hand.vertex_groups}
ids=[v.index for v in hand.data.vertices if sum(g.weight for g in v.groups if names[g.group].startswith('Digit5'))>.65]
tip=[i for i in ids if hand.data.vertices[i].co.x<-.708]
g=cork.evaluated_get(dg);gm=g.data
tree=BVHTree.FromPolygons([g.matrix_world@v.co for v in gm.vertices],[f.vertices[:] for f in gm.polygons])
axis=(p['Fishing rod'].tail-p['Fishing rod'].head).normalized()
def measure():
    obj=hand.evaluated_get(dg);vs=obj.data.vertices
    def gap(i):
        pt=obj.matrix_world@vs[i].co;q,n,_,_=tree.find_nearest(pt);return 1000*(pt-q).dot(n)
    distances=[gap(i) for i in ids[::3]];pads=[gap(i) for i in tip[::2]]
    joint=p['Digit5.1.R'].head;end=sum((obj.matrix_world@vs[i].co for i in tip[::5]),Vector())/len(tip[::5])
    nail=bpy.data.objects['Nail 5.R'].evaluated_get(dg)
    center=sum((nail.matrix_world@v.co for v in nail.data.vertices),Vector())/len(nail.data.vertices)
    cp,normal,_,_=tree.find_nearest(center);align=(center-end).normalized().dot(normal)
    return min(distances),min(pads),(end-joint).normalized().dot(axis),align
print('Original grip',measure())
def pose(vals):
    for i,b in enumerate(bones):
        basis=b.bone.matrix_local.to_quaternion()
        turn=Quaternion((0,0,1),math.radians(vals[0] if i==0 else vals[3] if i==1 else 0))
        curl=Quaternion((0,-1,0),math.radians(vals[i+1] if i<2 else vals[4]))
        b.rotation_quaternion=basis.inverted()@turn@curl@basis@Quaternion((0,1,0),math.radians(vals[5] if i==0 else 0))
    bpy.context.view_layer.update()
def cost(vals):
    pose(vals);minimum,pad,direction,align=measure()
    return 3*max(0,-minimum)**2+(pad-.22)**2+18*(direction-.65)**2+48*(1-align)**2+.004*(vals[4]-29)**2+.001*(vals[1]-28)**2
winner=None
for seed in ([14,25,18,0,24,24],[-9,27,18,15,27,-25],[12,33,14,-5,18,36]):
    vals=list(seed);best=cost(vals)
    for step in (12,6,2,1):
        for repeat in range(3):
            changed=False
            for j in range(6):
                for sign in (-1,1):
                    test=vals.copy();test[j]+=step*sign
                    if not (-40,10,10,-40,16,-68)[j]<=test[j]<=(65,65,65,65,58,68)[j]:continue
                    val=cost(test)
                    if val<best:best=val;vals=test;changed=True
            if not changed:break
    if winner is None or best<winner[0]:winner=(best,vals)
best,vals=winner
pose(vals);print('Revised grip',vals,measure())
rot=[b.rotation_quaternion.copy() for b in bones]
for name in ('chr_fish_cast','chr_fish_wait','chr_fish_reel','Kairos | check the fishing rod'):
    a=bpy.data.actions[name];r.animation_data.action=a
    for fr in range(int(a.frame_range[0]),int(a.frame_range[1])+1):
        for b,q in zip(bones,rot):
            b.rotation_quaternion=q;b.keyframe_insert(data_path='rotation_quaternion',frame=fr,group=b.name)
# Seat the four opposing distal pads around the cork, retaining independent knuckle bends.
r.animation_data.action=bpy.data.actions['chr_fish_cast'];s.frame_set(1)
for digit,length in enumerate((28,34,31,23),1):
    chain=[p[f'Digit{digit}.{j}.R'] for j in (1,2,3)]
    subset=[v.index for v in hand.data.vertices if sum(g.weight for g in v.groups if names[g.group].startswith(f'Digit{digit}.'))>.65]
    distal=[i for i in subset if hand.data.vertices[i].co.x<-(275+.80*length)*u]
    def fit(angles):
        for b,ang in zip(chain,angles):
            basis=b.bone.matrix_local.to_quaternion();b.rotation_quaternion=basis.inverted()@Quaternion((0,-1,0),math.radians(ang))@basis
        bpy.context.view_layer.update()
        obj=hand.evaluated_get(dg)
        def nearest(i):
            v=obj.matrix_world@obj.data.vertices[i].co;q,n,j,_=tree.find_nearest(v);return (v-q).dot(n)*1000
        pad=min(nearest(i) for i in distal[::3]);lo=min(nearest(i) for i in subset[::5])
        return (pad-.18)**2+6*max(0,-lo)**2+.0004*sum((x-y)**2 for x,y in zip(angles,(51,58,37)))
    angles=[51,58,37];best=fit(angles)
    for step in (14,6,2):
        for j in range(3):
            for sign in (-1,1):
                test=angles.copy();test[j]+=sign*step
                val=fit(test)
                if val<best:best=val;angles=test
    fit(angles);saved=[b.rotation_quaternion.copy() for b in chain]
    for name in ('chr_fish_cast','chr_fish_wait','chr_fish_reel','Kairos | check the fishing rod'):
        a=bpy.data.actions[name];r.animation_data.action=a
        for fr in range(int(a.frame_range[0]),int(a.frame_range[1])+1):
            for b,q in zip(chain,saved):b.rotation_quaternion=q;b.keyframe_insert(data_path='rotation_quaternion',frame=fr,group=b.name)
    r.animation_data.action=bpy.data.actions['chr_fish_cast'];s.frame_set(1)


# A softly yielding fleshy pad touches the cork over a small area rather than on a single corner.
r.animation_data.action=bpy.data.actions['chr_fish_cast'];s.frame_set(1)
obj=hand.evaluated_get(dg)
corrections=[]
for i in ids:
    v=hand.data.vertices[i]
    if v.co.x>-.704:continue
    pt=obj.matrix_world@obj.data.vertices[i].co
    q,n,_,_=tree.find_nearest(pt);gap=(pt-q).dot(n)
    if not .00008<gap<.004:continue
    compression=min(.00115,gap-.00008)*(1-min(1,max(0,(gap-.0013)/.0027)))**2
    weights=[(hand.vertex_groups[g.group].name,g.weight) for g in v.groups if g.weight>.001]
    displacement=Vector()
    for name,w in weights:
        b=p[name];xf=(b.matrix@b.bone.matrix_local.inverted()).to_quaternion()
        displacement+=w*(xf.inverted()@(-n*compression))
    corrections.append((i,displacement))
for i,delta in corrections:hand.data.vertices[i].co+=delta
hand.data.update()
