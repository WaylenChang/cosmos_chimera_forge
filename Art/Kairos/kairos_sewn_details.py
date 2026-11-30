# The coat shell, gussets and sleeve crowns share boundary coordinates and skin weights.
coat=bpy.data.objects['Sea jacket | open front and armholes']
bpy.ops.object.select_all(action='DESELECT')
parts=[coat]+[o for o in s.objects if o.name.startswith(('Jacket | shoulder gusset','Sleeve •'))]
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=coat;bpy.ops.object.join()
bm=bmesh.new();bm.from_mesh(coat.data)
boundary={v for e in bm.edges if e.is_boundary for v in e.verts}
bmesh.ops.remove_doubles(bm,verts=list(boundary),dist=.00003)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(coat.data);bm.free()
coat.name='Sea jacket | sewn shell and sleeves'
# Actual belt and boot toplines. Both are looped solids, including their reverse sides.
def trim(name,c,material,point,bone,sections=96):
    vs=[point(i*2*pi/sections,k) for i in range(sections) for k in range(4)]
    fs=[(4*i+k,4*((i+1)%sections)+k,4*((i+1)%sections)+(k+1)%4,4*i+(k+1)%4) for i in range(sections) for k in range(4)]
    o=mesh(name,vs,fs,material,c,[[ (bone,1) ]]*len(vs));recalc(o);return o
beltmat=mat('Belt | saddle leather',(.083,.047,.031))
def waistband(a,k):
    edge=(0,.9,.9,0)[k];h=(273.8,274.1,282.7,283)[k]
    return ((78+edge)*sin(a)*u,(4.8-(44.4+edge)*cos(a))*u,(684-h)*u)
trim('Overalls | work belt',bc,beltmat,waistband,'Hips')
for side in 'LR':
    sg=1 if side=='L' else -1;o=bpy.data.objects['Deck boot.'+side];c=o.users_collection[0]
    def topline(a,k):
        bump=(0,1.2,1.2,0)[k];h=(573,573.5,579.5,580)[k]+.9*cos(a)
        return ((sg*50+(22+bump)*sin(a))*u,(5-(24+bump)*cos(a))*u,(684-h)*u)
    trim('Deck boot | rolled collar.'+side,c,beltmat,topline,'Shin.'+side)
# Brass frame and tongue follow the belt around the waist.
def bar(name,start,end,diam,material):
    a,b=Vector(start),Vector(end);axis=(b-a).normalized();v=axis.cross(Vector((0,1,0))).normalized();w=axis.cross(v)
    vs=[tuple(pt+diam*(v*cos(i*pi/6)+w*sin(i*pi/6))) for pt in (a,b) for i in range(12)]
    fs=[(i,(i+1)%12,(i+1)%12+12,i+12) for i in range(12)]
    return mesh(name,vs,fs,material,bc,[[('Hips',1)]]*24)
corners=[(x*u,-41*u,(684-h)*u) for x,h in [(-9,273),(9,273),(9,283),(-9,283)]]
for i in range(4):bar('Belt | buckle',corners[i],corners[(i+1)%4],.0025,bpy.data.materials['Worn brass'])
bar('Belt | tongue',(0,-42*u,(684-278)*u),(9*u,-42*u,(684-278)*u),.0017,bpy.data.materials['Worn brass'])
