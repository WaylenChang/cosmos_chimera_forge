"""Fit trouser and boot side paint to the actual garment sections, and build the deck sole."""
import math,bpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
unit=1.78/679
rig=bpy.data.objects['Kairos | pose rig']
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def interp(rows,x):
    for (a,*v),(b,*w) in zip(rows,rows[1:]):
        if x<=b:
            t=max(0,min(1,(x-a)/(b-a)))
            return [k*(1-t)+l*t for k,l in zip(v,w)]
    return rows[-1][1:]
# Raw pixels in the side-quarter of the 2172 x 724 sheet. Bands follow
# landmark heights from the waist through the boot opening and outsole.
mapping=[(293,291,708,802),(321,322,711,807),(354,354,712,807),(380,381,715,805),(404,401,715,806),(436,437,717,805),(458,451,719,807),(476,472,720,807),(487,492,727,807),(507,512,731,808),(532,537,735,812),(548,549,733,811),(554,555,738,810),(565,565,738,810),(576,577,744,804),(586,590,748,797),(608,610,750,796),(635,640,747,794),(647,650,739,795),(657,663,726,797),(669,674,702,798),(677,688,697,798),(682,696,697,798)]
cache={}
def panelmat(base):
    if base in cache:return cache[base]
    m=base.copy();m.name=base.name+' | outer-leg paint'
    nt=m.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    dst=bs.inputs['Base Color'];prior=dst.links[0].from_socket if dst.links else None
    mix=nt.nodes.new('ShaderNodeMixRGB')
    if prior:nt.links.new(prior,mix.inputs[1])
    else:mix.inputs[1].default_value=dst.default_value
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images['turnaround-atlas.png']
    uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='Side cut'
    mask=nt.nodes.new('ShaderNodeAttribute');mask.attribute_name='Side paint'
    nt.links.new(uv.outputs[0],tex.inputs[0]);nt.links.new(tex.outputs[0],mix.inputs[2])
    nt.links.new(mask.outputs['Fac'],mix.inputs[0]);nt.links.new(mix.outputs[0],dst)
    cache[base]=m;return m
def bound_mesh(name,vs,fs,material,bone):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);me.materials.append(material)
    g=ob.vertex_groups.new(name=bone);g.add(list(range(len(vs))),1,'REPLACE')
    ob.parent=rig;ob.modifiers.new('Follow boot','ARMATURE').object=rig
    return ob
materials=bpy.data.materials
def plain(name,c):
    m=materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.64
    return m
welt=plain('Deck gum | sand',(.32,.224,.143))
rubber=plain('Deck tread | vulcanized',(.031,.034,.038))
for side,sg in [('L',1),('R',-1)]:
    for prefix in ['Cargo thigh.','Knee and gathered trouser.','Deck boot.']:
        ob=bpy.data.objects[prefix+side];me=ob.data
        old=me.uv_layers.active.name;uv=me.uv_layers.new(name='Side cut')
        attr=me.attributes.new('Side paint','FLOAT','POINT')
        by_height={}
        for v in me.vertices:
            h=round(684-v.co.z/unit,2);by_height.setdefault(h,[]).append(v.co.y/unit)
        for v in me.vertices:
            h=round(684-v.co.z/unit,2);ys=by_height[h]
            t=(v.co.y/unit-min(ys))/(max(ys)-min(ys))
            side_amount=1-smooth(.25,.9,abs(2*t-1))
            attr.data[v.index].value=side_amount
        for loop in me.loops:
            v=me.vertices[loop.vertex_index];h=round(684-v.co.z/unit,2);ys=by_height[h]
            t=(v.co.y/unit-min(ys))/(max(ys)-min(ys))
            py,l,r=interp(mapping,h)
            if h<374 and prefix.startswith('Cargo'):
                # The flat side drawing includes the hanging spool. Sample uncovered
                # twill beneath it so the actual reel casts the sole gear silhouette.
                py=348+26*max(0,(h-293)/81)
                l,r=714,805
            uv.data[loop.index].uv=((l+2+(r-l-4)*t)/2172,1-py/724)
        me.uv_layers.active=me.uv_layers[old];me.uv_layers[old].active_render=True
        for i,m in enumerate(me.materials):me.materials[i]=panelmat(m)
    # Continuous welt around an asymmetric toe box. Tread panels seat into the outsole.
    bone='Shin.'+side
    def sole_point(t,pad,h):
        u,v=math.sin(t),math.cos(t)
        x=sg*(55+(22+pad)*math.copysign(abs(u)**.83,u)*(1-.10*v)+1.5*v)
        y=-14+(37+pad)*math.copysign(abs(v)**.78,v)
        return (x*unit,y*unit,(684-h)*unit)
    for name,mat,rows in [('Gum welt',welt,[(674,-1.1),(675.3,.8),(676.6,1.2),(680.9,1.0),(681.2,.2)]),('Deck outsole',rubber,[(680.4,.5),(681.1,1.0),(682.3,.6)])]:
        vs=[];fs=[]
        for j,(h,pad) in enumerate(rows):
            for k in range(64):
                vs.append(sole_point(k*math.tau/64,pad,h))
                if j:
                    a=(j-1)*64+k;b=(j-1)*64+(k+1)%64;fs.append((a,b,b+64,a+64))
        fs.extend([tuple(reversed(range(64))),tuple(range(len(vs)-64,len(vs)))])
        ob=bound_mesh(name+'.'+side,vs,fs,mat,bone)
        for f in ob.data.polygons:f.use_smooth=len(f.vertices)==4
    for j in range(9):
        y=-45+j*7.9
        fraction=(y+14)/37
        width=20.1*math.sqrt(max(.03,1-fraction*fraction))
        for sign in (-1,1):
            vs=[]
            for h in [681.8,683.6]:
                for u,dy in [(.07,-1.85),(.91,-1.85),(.99,1.85),(.07,1.85)]:
                    yy=y+dy+3.4*u
                    v=math.copysign(min(.999,abs((yy+14)/37.6))**(1/.78),yy+14)
                    safe_width=20.7*(1-v*v)**(.83/2)*(1-.1*v)
                    vs.append((sg*(55+1.5*v+sign*safe_width*u)*unit,yy*unit,(684-h)*unit))
            fs=[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
            ob=bound_mesh('Deck | chevron tread.'+side,vs,fs,rubber,bone)
            bevel=ob.modifiers.new('Molded edge','BEVEL');bevel.width=.0007;bevel.segments=2
# A separate display collection keeps the portrait lighting and floor editable.
from mathutils import Vector
s=bpy.context.scene
studio=bpy.data.collections.new('Studio | display');s.collection.children.link(studio)
for ob in [o for o in s.objects if o.type in {'CAMERA','LIGHT'}]:
    for col in list(ob.users_collection):col.objects.unlink(ob)
    studio.objects.link(ob)
cu=bpy.data.curves.new('Studio floor surface','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH'
sp=cu.splines.new('POLY');sp.points.add(3)
for point,(x,y) in zip(sp.points,[(-100,-100),(100,-100),(100,100),(-100,100)]):point.co=(x,y,0,1)
sp.use_cyclic_u=True
floor=bpy.data.objects.new('Studio | slate floor',cu);floor.location.z=-.0015;studio.objects.link(floor)
cu.materials.append(plain('Harbour slate',(.079,.115,.129)))
c=s.camera;v=Vector((.22,-1,.06)).normalized();center=Vector((0,-.055,.93))
c.location=center+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=2.13
s.render.resolution_x=780;s.render.resolution_y=960;s.cycles.samples=24
rig.animation_data.action=bpy.data.actions['Kairos | check the fishing rod']
s.frame_set(1)
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.context.scene.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Kairos-v6.blend'))


