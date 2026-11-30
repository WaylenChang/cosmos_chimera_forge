import bpy,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
unit=1.78/679;r=bpy.data.objects['Kairos | pose rig'];s=bpy.context.scene
neck=bpy.data.objects['Kairos | throat and upper sternum'];coll=neck.users_collection[0]
bpy.data.objects.remove(neck,do_unlink=True)
def surface(name,coll,vs,fs,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(name,me);coll.objects.link(ob);me.materials.append(mat)
    for f in me.polygons:f.use_smooth=True
    g=ob.vertex_groups.new(name='Chest');g.add(list(range(len(vs))),1,'REPLACE');ob.parent=r;ob.modifiers.new('Pose','ARMATURE').object=r
    return ob
vs=[];fs=[]
for j,(h,rx,ry,yy) in enumerate([(82,13,13,-1),(87,16,15,1),(94,18,16,3),(101,20,16,3),(108,24,18,3),(116,32,20,2),(126,39,22,1),(137,42,23,1)]):
    for i in range(64):
        a=i*math.tau/64
        y=yy-ry*math.cos(a)-1.15*math.exp(-((h-102)/8)**2)*max(0,math.cos(a))**16
        vs.append((rx*math.sin(a)*unit,y*unit,(684-h)*unit))
        if j:
            k=(j-1)*64+i;l=(j-1)*64+(i+1)%64;fs.append((k,k+64,l+64,l))
surface('Kairos | throat',coll,vs,fs,bpy.data.materials['Sundried copper'])
linen=bpy.data.materials['Linen'].copy();linen.name='Undyed linen | washed weave'
bs=next(n for n in linen.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
nt=linen.node_tree;tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=180;tex.inputs['Detail'].default_value=2
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.00042
nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
bs.inputs['Base Color'].default_value=(.72,.62,.49,1);bs.inputs['Roughness'].default_value=.86
shirtcoll=bpy.data.collections['Wardrobe 03 | linen shirt']
for ob in shirtcoll.objects:
    if ob.type=='MESH':ob.data.materials[0]=linen
ob=bpy.data.objects['Linen | lace-up shirt'];me=ob.data
tree=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
def hit(x,h):
    z=(684-h)*unit;p=tree.ray_cast((x*unit,-1,z),(0,1,0))[0]
    if p is None:raise RuntimeError('shirt surface missing')
    p.y-=.0018;return p
def cord(name,points,material,radius):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=radius;cu.bevel_resolution=3
    sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
    for v,p in zip(sp.points,points):v.co=(*p,1)
    ob=bpy.data.objects.new(name,cu);shirtcoll.objects.link(ob);cu.materials.append(material)
    # Convert the rest-space curve to a chest-bound mesh.
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.ops.object.convert(target='MESH')
    g=ob.vertex_groups.new(name='Chest');g.add(list(range(len(ob.data.vertices))),1,'REPLACE');ob.parent=r;ob.modifiers.new('Pose','ARMATURE').object=r
for j in range(3):
    for sg in (-1,1):
        path=[hit(sg*(1-2*i/8)*(6-.6*j),130+5*j+5*i/8) for i in range(9)]
        cord('Shirt | crossed lacing',path,bpy.data.materials['Honey cane'],.00145)
for sg in (-1,1):
    cord('Shirt | bound placket',[hit(sg*(8-.14*i),130+i) for i in range(17)],bpy.data.materials['Flax | spun'],.0015)
bpy.ops.object.select_all(action='DESELECT');r.select_set(True);bpy.context.view_layer.objects.active=r
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)

