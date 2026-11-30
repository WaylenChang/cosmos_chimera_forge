"""Surface revision built from the shipped gameplay rig."""
import bpy,bmesh,math
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path
from math import sin,cos,pi,exp
D=Path(bpy.data.filepath).parent
s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];u=1.78/679
def mat(name,c,rough=.65):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough
    return m
def fabric(name,c,scale):
    m=mat(name,c);nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Tailor coordinates'
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=2
    nt.links.new(attr.outputs['Vector'],noise.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    for k,mul in zip(ramp.color_ramp.elements,(.73,1.24)):k.color=(*(v*mul for v in c),1)
    nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.15;bump.inputs['Distance'].default_value=.00065
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m
def paint(o,m):
    for i in range(len(o.data.materials)):o.data.materials[i]=m
    if not o.data.materials:o.data.materials.append(m)
    a=o.data.attributes.get('Tailor coordinates') or o.data.attributes.new('Tailor coordinates','FLOAT_VECTOR','POINT')
    for v in o.data.vertices:a.data[v.index].vector=v.co
def mesh(name,vs,fs,m,collection,weights):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);collection.objects.link(o);me.materials.append(m)
    for f in me.polygons:f.use_smooth=True
    for i,ww in enumerate(weights):
        for n,w in ww:
            if w>0:(o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i],w,'REPLACE')
    o.parent=r;o.modifiers.new('Tailored skin','ARMATURE').object=r
    return o
def recalc(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
indigo=fabric('Saltwashed indigo twill',(.054,.075,.101),450)
canvas=fabric('Tide blue canvas',(.037,.117,.207),510)
cuff=fabric('Rolled ivory canvas',(.53,.45,.32),630)
boot=fabric('Oiled deck leather',(.055,.043,.034),850)
skin=mat('Kairos | unlit skin pigment',(.48,.224,.127))
head=next(o for o in s.objects if o.name.startswith('04 •'))
for o in [head,bpy.data.objects['Ear.L'],bpy.data.objects['Ear.R']]:
    for i in range(3):o.data.materials[i]=skin
for side in 'LR':bpy.data.objects['Upper eyelid.'+side].data.materials[0]=skin
bpy.data.objects['Kairos | throat'].data.materials[0]=skin
# Relax the muzzle patch and narrow geometric ridges, applying identical displacements to all visemes.
me=head.data;neighbors=[set() for v in me.vertices]
for e in me.edges:
    i,j=e.vertices;neighbors[i].add(j);neighbors[j].add(i)
orig=[v.co.copy() for v in me.vertices];points=[v.copy() for v in orig]
for step in range(3):
    nxt=[v.copy() for v in points]
    for i,p in enumerate(points):
        x,y,h=p.x/u,p.y/u,684-p.z/u
        if 45<h<86 and y<-14 and neighbors[i] and (abs(x)>8 or h<69) and len(neighbors[i]) in (3,4,5,6):
            nxt[i].y+=.32*(sum(points[j].y for j in neighbors[i])/len(neighbors[i])-p.y)
    points=nxt
for i,(a,b) in enumerate(zip(orig,points)):
    off=b-a
    for key in me.shape_keys.key_blocks:key.data[i].co+=off
    me.vertices[i].co=me.shape_keys.key_blocks[0].data[i].co
exec((D/'kairos_face_planes.py').read_text(encoding='utf-8-sig'))
exec((D/'kairos_face_surface.py').read_text(encoding='utf-8-sig'))
# Convex visible eye surfaces, iris and brow pigment. The lids retain their existing blink shapes.
surf=BVHTree.FromPolygons(points,[f.vertices[:] for f in me.polygons]);coll=head.users_collection[0]
def facept(x,y,offset):
    p=surf.ray_cast(Vector(((x*640/1199-320)*u,-1,(684-y*700/1312)*u)),Vector((0,1,0)))[0]
    p.y-=offset;return p
def patch(name,fn,m,cols,rows):
    vs=[fn(i/cols,j/rows) for j in range(rows+1) for i in range(cols+1)]
    fs=[(k,k+cols+1,k+cols+2,k+1) for j in range(rows) for i in range(cols) for k in [j*(cols+1)+i]]
    return mesh(name,vs,fs,m,coll,[[('Head',1)]]*len(vs))
ivory=mat('Sclera | warm ivory',(.60,.54,.44));iris=mat('Iris | dark amber',(.038,.108,.132),.32)
ink=mat('Brows and pupils',(.023,.020,.022));glint=mat('Corneal glint',(.94,.92,.85))
for side,x0,x1,upper,lower in [('R',564.5,590,(98.1,93.2,98.1),(100.4,104,101.1)),('L',608.5,634.8,(98.3,93.1,97.1),(101.3,104,99.8))]:
    def arc(u,v):return v[0]*(1-u)+v[2]*u+4*u*(1-u)*(v[1]-(v[0]+v[2])/2)
    def eyep(t,v):
        y=arc(t,upper)*(1-v)+arc(t,lower)*v
        p=facept(x0+t*(x1-x0),y,.00035+.00033*sin(pi*t)*sin(pi*v));return p
    eye=patch('Eye | almond.'+side,eyep,ivory,48,18)
    for m in [iris,ink,glint]:eye.data.materials.append(m)
    for f in eye.data.polygons:
        j,i=divmod(f.index,48);t=(i+.5)/48;v=(j+.5)/18
        x=(t-.5)*(x1-x0);y=arc(t,upper)*(1-v)+arc(t,lower)*v-98.6
        rad=(x*x+y*y)**.5
        f.material_index=3 if (x+1.4)**2+(y+1.6)**2<1.65 else 2 if rad<2.8 or 5.1<rad<5.8 else 1 if rad<5.8 else 0
    # Place moving lids ahead of the thin globe; existing shape keys track the same projected aperture.
    lid=bpy.data.objects['Upper eyelid.'+side]
    for k in lid.data.shape_keys.key_blocks:
        for v in k.data:
            hit=surf.ray_cast(Vector((v.co.x,-1,v.co.z)),Vector((0,1,0)))[0]
            if hit:v.co.y=hit.y-(.00120 if k==lid.data.shape_keys.key_blocks[0] else .0018)
    def brow(t,v):
        inner=t if side=='R' else 1-t
        return facept(x0-1+t*(x1-x0+2),86+7*inner-3*sin(pi*t)+(v-.5)*(1.4+5*sin(pi*t)**.6),.001+.00055*sin(pi*v))
    patch('Brows | tapered.'+side,brow,ink,36,4)
exec((D/'kairos_orbital.py').read_text(encoding='utf-8-sig'))
exec((D/'kairos_facial_hair.py').read_text(encoding='utf-8-sig'))
# One connected shell from waistband, through the crotch, to both cuffs.
old=bpy.data.objects['02 • Belt and trouser yoke'];bc=old.users_collection[0];vs=[];fs=[];ws=[]
def vert(x,y,h,weights):
    vs.append((x*u,y*u,(684-h)*u));ws.append(weights);return len(vs)-1
def bridge(a,b):
    fs.extend((v,a[(i+1)%len(a)],b[(i+1)%len(a)],b[i]) for i,v in enumerate(a))
last=None
for h,rx,ry in [(260,72,39),(268,77,43),(279,77,44),(292,78,43),(304,80,42)]:
    ring=[vert(rx*sin(i*pi/32),5-ry*cos(i*pi/32),h,[('Hips',1)]) for i in range(64)]
    if last:bridge(last,ring)
    last=ring
# Shared saddle joins front and back rises; its ends are common vertices.
saddle=[last[32]]+[vert(0,5+42*cos(pi*i/32),304+40*sin(pi*i/32)**.8,[('Hips',1)]) for i in range(1,32)]+[last[0]]
for side,sg in [('L',1),('R',-1)]:
    prev=[last[(sg*i)%64] for i in range(33)]+saddle[1:-1]
    thigh=bpy.data.objects['Cargo thigh.'+side];shin=bpy.data.objects['Knee and gathered trouser.'+side]
    rows=[(324,40,39,39),(346,42,40,39),(372,45,37,37),(403,45,34,34),(435,46,32,32),(453,46,33,33),(465,46,34,33),(478,46,31,30),(490,48,30,30),(508,48,31,31),(532,49,28,27),(545,49,29,28),(552,49,26,25),(560,49,28,27),(570,50,26,24),(581,50,22,20)]
    for h,cx,rx,ry in rows:
        ring=[]
        for i in range(64):
            a=pi*i/32;x=sg*(cx+rx*sin(a));y=5-ry*cos(a)
            z=h+max(0,1-(h-324)/40)*24*max(0,-sin(a))**2
            wh=max(0,min(1,(365-h)/75));wk=max(0,min(1,(h-436)/60));wk=wk*wk*(3-2*wk)
            ring.append(vert(x,y,z,[('Hips',wh),('Thigh.'+side,(1-wh)*(1-wk)),('Shin.'+side,(1-wh)*wk)]))
        bridge(prev,ring);prev=ring
    for o in [thigh,shin]:bpy.data.objects.remove(o,do_unlink=True)
pants=mesh('Overalls | continuous saddle and legs',vs,fs,indigo,bc,ws);recalc(pants);paint(pants,indigo)
bpy.data.objects.remove(old,do_unlink=True)
for o in list(s.objects):
    if o.type!='MESH':continue
    n=o.name
    if n.startswith(('Sea jacket |','Jacket | shoulder','Sleeve •')):paint(o,canvas)
    elif n.startswith(('Bellows pocket.','Flap.','Overalls | front','Overalls | shoulder')):paint(o,indigo)
    elif n.startswith('Rolled linen cuff'):paint(o,cuff)
    elif n.startswith('Deck boot.'):
        paint(o,boot);side=n[-1];sg=1 if side=='L' else -1
        for v in o.data.vertices:
            h=684-v.co.z/u
            if h<650:continue
            t=min(1,(h-650)/28)
            # Match the asymmetric welt so the leather wraps over the sole.
            theta=2*pi*(v.index%64)/64;sa=sin(theta);ca=-cos(theta)
            x=sg*(55+1.5*ca)+21.9*math.copysign(abs(sa)**.83,sa)*(1-.10*ca)
            y=-14+37.5*math.copysign(abs(ca)**.78,ca)
            v.co.x+=(x*u-v.co.x)*t;v.co.y+=(y*u-v.co.y)*t
        paint(o,boot)
# Sleeve insignia follows a cylinder in rest-space. Its contours follow arm rotation.
for side in 'LR':
    o=bpy.data.objects['Sleeve • '+side];sg=1 if side=='L' else -1
    base=o.data.materials[0].copy();base.name='Tide canvas | embroidered breakers.'+side
    nt=base.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');target=bs.inputs['Base Color'];prior=target.links[0].from_socket
    uv=o.data.uv_layers.new(name='Breaker embroidery')
    for face in o.data.polygons:
        uvcoords=[]
        for li in face.loop_indices:
            p=o.data.vertices[o.data.loops[li].vertex_index].co/u
            uvcoords.append((sg*p.x,(math.atan2(p.z-(684-136),p.y-2)+pi)/(2*pi)))
        if max(t for x,t in uvcoords)-min(t for x,t in uvcoords)>.5:uvcoords=[(x,t+1 if t<.5 else t) for x,t in uvcoords]
        for li,xy in zip(face.loop_indices,uvcoords):uv.data[li].uv=xy
    uvn=nt.nodes.new('ShaderNodeUVMap');uvn.uv_map=uv.name;sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(uvn.outputs[0],sep.inputs[0])
    def op(name,a,b=None):
        k=nt.nodes.new('ShaderNodeMath');k.operation=name
        for i,val in enumerate([a,b]):
            if val is None:continue
            if isinstance(val,(int,float)):k.inputs[i].default_value=val
            else:nt.links.new(val,k.inputs[i])
        return k.outputs[0]
    x,y=sep.outputs[:2];wave=op('MULTIPLY',op('SINE',op('MULTIPLY',y,6*pi)),4)
    pos=op('SUBTRACT',op('SUBTRACT',x,129),wave)
    fac=op('MAXIMUM',op('LESS_THAN',op('ABSOLUTE',pos),1.65),op('LESS_THAN',op('ABSOLUTE',op('SUBTRACT',pos,5)),.85))
    mix=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(fac,mix.inputs[0]);nt.links.new(prior,mix.inputs[1]);mix.inputs[2].default_value=(.71,.67,.49,1);nt.links.new(mix.outputs[0],target)
    for i in range(len(o.data.materials)):o.data.materials[i]=base
exec((D/'kairos_sewn_details.py').read_text(encoding='utf-8-sig'))
exec((D/'kairos_thumb_fit.py').read_text(encoding='utf-8-sig'))
r.animation_data.action=bpy.data.actions['chr_fish_cast'];s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Kairos-refined.blend'))





