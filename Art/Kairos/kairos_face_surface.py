"""Subdivide the neutral mesh and every viseme identically, then sculpt the nose on that topology."""
import numpy as np
from math import exp
old=head.data
keynames=[k.name for k in old.shape_keys.key_blocks]
arm=head.modifiers[0];arm.show_viewport=False
sub=head.modifiers.new('Facial sculpt resolution','SUBSURF');sub.levels=2;sub.render_levels=2
dg=bpy.context.evaluated_depsgraph_get();shapes={}
for name in keynames:
    for k in list(old.shape_keys.key_blocks)[1:]:k.value=float(k.name==name)
    bpy.context.view_layer.update()
    eo=head.evaluated_get(dg)
    if name==keynames[0]:new=bpy.data.meshes.new_from_object(eo,preserve_all_data_layers=True,depsgraph=dg)
    coords=np.empty(3*len(eo.data.vertices),np.float32);eo.data.vertices.foreach_get('co',coords);shapes[name]=coords.reshape(-1,3)
head.modifiers.remove(sub);arm.show_viewport=True
base=shapes[keynames[0]];x=np.abs(base[:,0]/u);h=684-base[:,2]/u
def gauss(cx,hc,wx,wh):return np.exp(-((x-cx)/wx)**2-((h-hc)/wh)**2)
relief=(2.9*gauss(0,62.7,3.7,2.3)+4.4*gauss(4.6,64,2.2,1.9)-3.6*gauss(3.85,65.3,1.3,.9)+1.8*gauss(0,65.8,1.6,1.75))*(base[:,1]<-.04)
head.data=new;me=new;new.name='Kairos | sculpted facial surface'
for name in keynames:
    coords=shapes[name].copy();coords[:,1]-=u*relief
    if name==keynames[0]:me.vertices.foreach_set('co',coords.ravel())
    k=head.shape_key_add(name=name,from_mix=False);k.data.foreach_set('co',coords.ravel());k.value=0
for k in old.shape_keys.key_blocks:k.value=0
me.update()
points=[v.co.copy() for v in me.vertices]

