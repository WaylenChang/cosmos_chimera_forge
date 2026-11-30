# Cropped facial hair follows the jaw surface, with short individual hairs along its boundary.
import random
rng=random.Random(514)
stubble=mat('Beard | indigo brown',(.046,.037,.039));tips=mat('Beard | sun-tipped strands',(.091,.069,.059))
def jawpoint(a,h,lift):
    dire=Vector((sin(a),-cos(a),0));pt=Vector((0,-.01,(684-h)*u))
    hit=surf.ray_cast(pt+dire*.3,-dire)[0]
    if hit is None:return pt
    return hit+dire*lift
def hairline(a):
    t=abs(a)/pi
    return 81.8-18*(min(1,t/.48))**1.45-5*exp(-((t-.48)/.07)**2)+1.1*cos(18*a)
def beard(t,v):
    a=(t-.5)*pi*1.18;h0=hairline(a);h=h0+(88.2-h0)*v
    return jawpoint(a,h,.00045+.0018*sin(pi*v)**.7)
facial=[]
facial.append(patch('Beard | cropped jawline',beard,stubble,108,16))
def moust(t,v,sg):
    x=sg*(.6+12.3*t);h=69.7+2.0*t*t-.7*sin(pi*t)
    p=surf.ray_cast(Vector((x*u,-1,(684-h-(v-.5)*2*(.52+.48*sin(pi*t)))*u)),Vector((0,1,0)))[0];p.y-=.0015+.0010*sin(pi*v);return p
for sg in (-1,1):facial.append(patch('Moustache | tapered',lambda t,v:moust(t,v,sg),stubble,28,5))
vs=[];fs=[]
for i in range(2000):
    a=rng.uniform(-.58*pi,.58*pi);t=rng.random();h0=hairline(a);h=h0+(88.1-h0)*t
    if i%4==0:h=h0+rng.uniform(-2.5,.8)
    width=rng.uniform(.0025,.009);length=rng.uniform(.6,2.6)
    idx=len(vs);vs.extend([jawpoint(a-width,h,.0021),jawpoint(a+width,h,.0021),jawpoint(a+.008*sin(a),min(89,h+length),.0026)])
    fs.append((idx,idx+1,idx+2))
facial.append(mesh('Beard | short guard hairs',vs,fs,tips,coll,[[('Head',1)]]*len(vs)))
# Copy local viseme motion to the facial hair via the closest neutral head vertex.
from mathutils.kdtree import KDTree
kd=KDTree(len(points))
for i,pnt in enumerate(points):kd.insert(pnt,i)
kd.balance()
for o in facial:
    indices=[kd.find(v.co)[1] for v in o.data.vertices];o.shape_key_add(name='Basis')
    for key in list(head.data.shape_keys.key_blocks)[1:]:
        k=o.shape_key_add(name=key.name,from_mix=False);k.value=0
        for v,neutral,idx in zip(k.data,o.data.shape_keys.key_blocks[0].data,indices):v.co=neutral.co+(key.data[idx].co-head.data.shape_keys.key_blocks[0].data[idx].co)
        driver=k.driver_add('value').driver;var=driver.variables.new();var.name='v';var.type='SINGLE_PROP';tar=var.targets[0];tar.id_type='KEY';tar.id=head.data.shape_keys;tar.data_path=key.path_from_id('value');driver.expression='v'

