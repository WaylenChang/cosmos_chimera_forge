import bpy, math, os, sys
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,exp
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'tools/acg-character'))
from acg_render import art_pose
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
K=1.78/679
def co(p): return ((p[0]-320)*K,p[1]*K,(684-p[2])*K)
def mat(name,rgb,metal=0,rough=.55,im=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Specular IOR Level'].default_value=.21;bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    if im:
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(D/im),check_existing=True);t.image.pack();m.node_tree.links.new(t.outputs['Color'],bs.inputs['Base Color']);m.node_tree.nodes.active=t
    return m
front=mat('Paint • portrait',(.2,.3,.45),im='front-atlas.png');back=mat('Paint • reverse',(.15,.2,.3),im='turnaround-atlas.png')
skin=mat('Sundried copper',(.49,.225,.12));hair=mat('Midnight indigo',(.017,.032,.062))
rope=mat('Flax | spun',(.52,.31,.14)); reed=mat('Honey cane',(.48,.25,.09));willow=mat('Split bamboo',(.64,.37,.15));iron=mat('Gunmetal',(.065,.083,.105),.65);brass=mat('Worn brass',(.64,.4,.16),.7);blue=mat('Tide glass',(.013,.32,.65),.38,.16);navy=mat('Storm canvas',(.027,.075,.13));denim=mat('Indigo twill',(.043,.052,.075)); sole=mat('Rubber',(.061,.064,.07)); cream=mat('Linen',(.74,.65,.49)); dark=mat('Woven shadow',(.16,.075,.025))
bindings=[]
def mesh(name,pts,faces,mats,bone,indices=None,uvfun=None):
    me=bpy.data.meshes.new(name); me.from_pydata([co(p) for p in pts],[],faces);me.update()
    ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob)
    for m in mats: me.materials.append(m)
    uv=me.uv_layers.new() if uvfun else None
    for i,f in enumerate(me.polygons):
        mode=indices[i] if indices else 0
        f.material_index=mode; f.use_smooth=True
        if uv:
            for li in f.loop_indices:
                j=me.loops[li].vertex_index;uv.data[li].uv=uvfun(pts[j],mode)
    bindings.append((ob,bone));return ob
def uv(p,mode):
    x,y,h=p
    if mode==0:return (x/640,1-h/700)
    return ((668-(x-320)*.505)/1100,1-(353-(684-h)*.505)/367)
def loft(name,rows,bone,base,reverse=False,face=False,axis=False,n=64):
    pts=[];ids=[];fs=[]
    for a,c,yy,rx,ry in rows:
        for i in range(n):
            t=i*2*pi/n; u=sin(t);v=cos(t)
            if axis: p=(a,yy-ry*v,c+rx*u)
            else:
                x=c+rx*u;y=yy-ry*v
                if face and v>0:
                    for xx,hh,ww,zz,dep in [(320,62,7,10,14),(320,53,5,13,6),(306,52,7,4,-3),(333,52,7,4,-3),(320,73,12,4,3),(320,83,11,5,4)]:
                        y-=dep*exp(-((x-xx)/ww)**2-((a-hh)/zz)**2)*v
                p=(x,y,a)
            pts.append(p)
    for j in range(len(rows)-1):
        for i in range(n):
            k=j*n+i; l=j*n+(i+1)%n
            fs.append((k,l,l+n,k+n)); v=cos((i+.5)*2*pi/n)
            ids.append(0 if v>-.10 else (1 if reverse else 2))
    fs.extend([tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))]);ids.extend([2,2])
    return mesh(name,pts,fs,[front,back,base],bone,ids,uv)
def strand(name,path,r,m,bone,closed=False):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r*K;cu.bevel_resolution=2
    sp=cu.splines.new('POLY');sp.points.add(len(path)-1)
    for v,p in zip(sp.points,path):v.co=(*co(p),1)
    sp.use_cyclic_u=closed
    ob=bpy.data.objects.new(name,cu);s.collection.objects.link(ob);cu.materials.append(m);bindings.append((ob,bone));return ob
def orb(name,p,r,m,bone):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=co(p));ob=bpy.context.object;ob.name=name;ob.scale=tuple(v*K for v in r);ob.data.materials.append(m)
    for f in ob.data.polygons:f.use_smooth=True
    bindings.append((ob,bone));return ob
def central(rows):return [(h,320,y,w,d) for h,w,d,y in rows]
loft('01 • Jacket shell and bib',central([(83,25,22,3),(90,49,32,3),(103,72,40,4),(117,88,44,6),(143,86,45,6),(166,79,44,6),(192,78,42,6),(221,81,43,6),(248,85,44,5),(262,85,45,5),(266,79,41,5)]),'Chest',navy)
loft('02 • Belt and trouser yoke',central([(260,72,39,4),(269,78,44,4),(280,77,44,4),(289,74,40,4),(311,80,40,5),(338,77,36,5),(357,67,29,6)]),'Hips',denim)
loft('03 • Neck',central([(70,17,16,1),(84,21,18,1),(93,22,21,1),(102,26,24,2),(112,24,20,2)]),'Chest',skin)
rows=[(21,17,20,1),(28,27,27,0),(36,29,28,0),(43,29,29,0),(47,28,29,0),(51,28,30,0),(54,28,30,0),(58,28,29,0),(62,27,28,0),(65,26,27,0),(68,25,27,0),(72,24,26,0),(75,23,25,0),(79,21,24,-1),(83,16,21,-2),(88,9,14,-4),(91,3,5,-5)]
loft('04 • Sculpted brow, cheeks, nose and jaw',central(rows),'Head',skin,True,True, n=96)
loft('05 • Crown and wrapped hairline',central([(8,5,5,4),(12,17,17,4),(17,26,24,4),(22,33,28,4),(28,36,30,4),(32,36,31,4),(37,32,30,5),(41,27,28,6)]),'Head',hair,True)
for sign in [-1,1]:
    side='L' if sign==1 else 'R'
    def lr(rows):return [(h,320+sign*x,y,w,d) for h,x,y,w,d in rows]
    def ar(rows):return [(320+sign*x,h,y,r,d) for x,h,y,r,d in rows]
    loft('Ear.'+side,lr([(47,27,0,2,5),(51,28,0,4,7),(58,27,0,4,7),(65,26,0,2,5)]),'Head',skin)
    loft('Sleeve • '+side,ar([(61,132,5,25,30),(76,133,4,29,33),(91,136,3,29,32),(111,136,2,28,29),(133,136,1,26,25),(151,136,0,27,24),(157,136,0,24,22)]),'Arm.'+side,navy,True,axis=True)
    loft('Rolled linen cuff.'+side,ar([(151,135,0,26,24),(155,135,0,29,25),(164,134,0,28,25),(177,132,0,25,22),(180,132,0,21,19)]),'Fore.'+side,cream,True,axis=True)
    loft('Forearm.'+side,ar([(172,132,0,21,19),(184,132,0,21,19),(201,132,0,19,17),(221,132,0,14,14),(241,131,0,10,12),(251,131,0,8,11)]),'Fore.'+side,skin,True,axis=True)
    loft('Palm.'+side,ar([(244,131,0,8,11),(254,131,0,9,13),(269,132,0,8,14),(279,132,0,6,13)]),'Hand.'+side,skin,axis=True)
    for f,(ln,y) in enumerate([(28,-9),(34,-3),(31,3),(23,9),(18,-13)]):
        start=256 if f==4 else 275;h=135 if f==4 else 131
        loft('Digit %d.%s'%(f+1,side),ar([(start,h,y,4,3.5),(start+ln*.45,h+.4,y,3.5,3),(start+ln*.86,h+1.3,y,2.7,2.4),(start+ln,h+1.8,y,1,1)]),'Hand.'+side,skin,axis=True,n=16)
    loft('Cargo thigh.'+side,lr([(293,40,5,35,36),(321,42,5,38,39),(354,44,5,38,39),(380,46,4,37,37),(404,47,4,37,37),(436,47,5,34,34),(458,46,5,32,32),(476,46,4,30,31)]),'Thigh.'+side,denim,True)
    loft('Knee and gathered trouser.'+side,lr([(453,46,4,32,32),(470,46,4,34,35),(487,48,5,36,36),(507,48,5,32,32),(532,49,5,33,32),(548,49,5,34,31),(554,49,5,31,30),(565,49,5,29,28),(576,49,5,25,24)]),'Shin.'+side,denim,True)
    loft('Deck boot.'+side,lr([(572,50,5,22,24),(578,50,5,22,25),(586,50,5,21,24),(608,51,4,18,21),(635,52,3,16,20),(647,53,-2,17,24),(657,54,-8,21,32),(669,55,-13,23,39),(677,55,-14,22,39),(682,55,-14,21,37)]),'Shin.'+side,sole,True)
# Bent willow creel. Interlaced diagonals follow a bulging ellipse.
def basket(t,h,offset=0):
    a=(h-83)/193;bulge=sin(pi*a)
    return (320+(85+26*bulge-1*a+offset)*sin(t),84+(45+11*bulge+offset)*cos(t),h)
for h,r in [(83,3.5),(89,2),(130,1.8),(172,2.6),(179,2),(224,2.4),(258,2),(268,3),(275,3.2)]:
    strand('Creel • bound hoop',[basket(i*pi/72,h) for i in range(144)],r,reed,'Chest',True)
for j in range(40):
    for direction in [-1,1]:
        path=[]
        for k in range(73):
            a=k/72;t=2*pi*j/40+direction*a*1.65
            path.append(basket(t,85+188*a, direction*.85*cos(a*10*pi+j*pi)))
        strand('Creel • alternating split cane',path,1.65,willow if (j+direction)%3 else reed,'Chest')
for k in range(13):
    u=-1+2*k/12;v=(max(0,1-u*u))**.5
    strand('Creel • plaited foot',[(320+82*u,84-43*v,273),(320+82*u,84+43*v,273)],3.2,reed,'Chest')
# Strap attachments and service hardware
for sign in [-1,1]:
    strand('Harness • rear webbing',[(320+sign*52,-14,98),(320+sign*50,8,88),(320+sign*53,32,89),(320+sign*64,49,105),(320+sign*75,58,149)],4.2,rope,'Chest')
def grip(p,q,r,m,name):strand(name,[p,q],r,m,'Chest')
grip((395,39,283),(427,42,32),3.6,iron,'Rod | telescopic shaft')
grip((427,42,32),(431,42,5),1.8,iron,'Rod | tip')
for h in [21,56,99,142,186,229,271]:
    x=431-(h-5)*.13
    grip((x,42,h),(x,42,h+3),3.9,brass,'Rod | ferrule')
    strand('Rod | line guide',[(x+2.5+3*cos(i*pi/10),41,h+3*sin(i*pi/10)) for i in range(20)],.65,iron,'Chest',True)
for dx in [-1,1]:
    orb('Reel • flanged brass cheek',(379+dx*10,-43,304),(3,11,15),brass,'Hips')
orb('Reel • cobalt line drum',(379,-43,304),(10,11,12),blue,'Hips')
strand('Reel • winding handle',[(390,-45,304),(396,-45,320),(407,-44,320)],1.8,iron,'Hips')
strand('Float • lanyard',[(257,-34,278),(255,-45,295),(252,-47,317)],1.7,rope,'Hips')
orb('Float • blown tide glass',(252,-47,326),(8,7,9),blue,'Hips')
for h in [316,335]:orb('Float • brass cap',(252,-47,h),(5,5,2),brass,'Hips')
for j in range(8):
    t=j*pi/4;strand('Float • flax tassel',[(252,-47,336),(252+cos(t)*2,-47+sin(t)*2,348),(252+cos(t)*5,-47+sin(t)*4,372)],.9,rope,'Hips')
# Crown curls taper to swept points. Each lock has its own editable cross sections.
import random
rand=random.Random(14)
for j in range(42):
    t=j*2.39996;level=j%3;radius=[16,25,30][level];z=[15,22,30][level]+rand.uniform(-3,3)
    cx=320+radius*sin(t);cy=4-radius*.85*cos(t);dx=6*cos(t)+4*sin(t);dy=6*sin(t)-4*cos(t)
    rr=rand.uniform(3,5)
    loft('Hair • swept lock',[(z+7,cx,cy,rr*.65,rr*.65),(z+2,cx+dx*.3,cy+dy*.3,rr,rr),(z-2,cx+dx*.8,cy+dy*.8,rr*.64,rr*.64),(z-rand.uniform(3,7),cx+dx,cy+dy,.35,.4)],'Head',hair,n=12).data.materials[0]=hair
# A folded hood hangs between the neck and the creel. The rim turns down into the lapels.
for sign in [-1,1]:
    rail=[(320+sign*x,y,h) for x,y,h in [(17,-26,128),(27,-34,102),(40,-24,89),(44,-6,85),(41,13,86),(32,29,92),(23,37,101),(11,39,107),(0,39,108)]]
    strand('Hood • piped navy rim',rail,3.3,navy,'Chest')
    strand('Hood • linen facing',[(x,y-.6,h-1.5) for x,y,h in rail],1.3,cream,'Chest')
for k in range(2):
    path=[]
    for j in range(200):
        t=j*pi/100;twist=sin(29*t+k*pi)
        path.append((320+(32+.9*twist)*sin(t),4-(29+.9*twist)*cos(t),34+1.4*cos(29*t+k*pi)+2*sin(t)))
    strand('Headband • twisted flax',path,1.25,rope,'Head',True)
# Bind all pieces; suit surfaces use a short blend at moving joints.
arm=bpy.data.armatures.new('Kairos • skeleton');rig=bpy.data.objects.new('Kairos | pose rig',arm);s.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
def bone(n,a,b,parent=None):
    eb=arm.edit_bones.new(n);eb.head=co(a);eb.tail=co(b)
    if parent:eb.parent=arm.edit_bones[parent]
bone('Hips',(320,5,345),(320,5,263));bone('Chest',(320,5,263),(320,4,89),'Hips');bone('Head',(320,4,89),(320,4,12),'Chest')
for sign,side in [(1,'L'),(-1,'R')]:
    def pt(x,h):return (320+sign*x,0,h)
    for nm,x1,x2,par in [('Arm',72,161,'Chest'),('Fore',161,246,'Arm.'+side),('Hand',246,300,'Fore.'+side)]:
        bone(nm+'.'+side,pt(x1,132),pt(x2,132),par)
    bone('Thigh.'+side,pt(41,312),pt(46,471),'Hips');bone('Shin.'+side,pt(46,471),pt(54,671),'Thigh.'+side)
bpy.ops.object.mode_set(mode='OBJECT')
for ob,b in bindings:
    ob.parent=rig
    if ob.type=='CURVE' or ob.location.length>.001:
        bpy.context.view_layer.update();world=ob.matrix_world.copy();ob.parent_type='BONE';ob.parent_bone=b;ob.matrix_world=world
        continue
    group=ob.vertex_groups.new(name=b); group.add(list(range(len(ob.data.vertices))),1,'REPLACE')
    mod=ob.modifiers.new('Pose deformation','ARMATURE');mod.object=rig
    if b.startswith('Arm.'):
        gc=ob.vertex_groups.new(name='Chest')
        for v in ob.data.vertices:
            w=max(0,min(1,(91-abs(v.co.x/K))/26))
            if w:gc.add([v.index],w,'REPLACE');group.add([v.index],1-w,'REPLACE')
# Idle has a watchful head turn and mirrored weight shifts in the sleeves.
from mathutils import Quaternion
for fr,phase in [(1,0),(25,1),(49,0)]:
    for pb in rig.pose.bones:pb.rotation_mode='QUATERNION';pb.rotation_quaternion.identity()
    art_pose(rig,{'aim':[(n+'.'+side,vec) for sg,side in [(1,'L'),(-1,'R')] for n,vec in [('Arm',(sg*(.39 if sg>0 else .47),-.10,-.90)),('Fore',(sg*.18,(-.57 if sg>0 else -.38)-.09*phase,-.83))]]})
    rig.pose.bones['Head'].rotation_quaternion=Quaternion((0,1,0),.055*phase)
    for pb in rig.pose.bones:pb.keyframe_insert(data_path='rotation_quaternion',frame=fr)
rig.animation_data.action.name='Harbour watch';s.frame_start=1;s.frame_end=48;s.render.fps=24;s.frame_set(1)
def cam(yaw,pitch=0,z=.90,scale=2.03):
    t=math.radians(yaw);p=math.radians(pitch);v=Vector((sin(t)*cos(p),-cos(t)*cos(p),sin(p)));target=Vector((0,0,z));c.location=target+4*v;c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale
bpy.ops.object.camera_add();c=bpy.context.object;s.camera=c;c.data.type='ORTHO';cam(-10)
def light(name,loc,energy,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
light('Softbox • port',(-3,-4,5),360,4);light('Softbox • starboard',(3,-2,3),190,3);light('Rim • dawn',(1,3,4),170,4)
s.world=bpy.data.worlds.new('Slate studio');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.22,.27,.33,1)
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=True;s.render.resolution_x=620;s.render.resolution_y=740;s.render.resolution_percentage=100;s.view_settings.view_transform='Standard'
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=rig
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False;area.spaces.active.shading.color_type='TEXTURE'
s['Character ID']='chr_quest_fishing_water';s['Quest']='Food route / Gathering / fishing';s['Design height (m)']=1.78
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Kairos.blend'))

