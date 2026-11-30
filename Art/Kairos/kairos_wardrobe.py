"""Build independent inner and outer garments on Kairos's rest-pose landmarks."""
from pathlib import Path
from math import asin,cos,sin,pi,sqrt
import bpy
from mathutils import Vector
s=bpy.context.scene;root=Path(bpy.data.filepath).parent;rig=bpy.data.objects['Kairos | pose rig'];unit=1.78/679
def coll(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
jacket=coll('Wardrobe 01 | sea jacket');bib=coll('Wardrobe 02 | work overalls');shirt=coll('Wardrobe 03 | linen shirt')
def move(o,c):
    for old in list(o.users_collection):old.objects.unlink(o)
    c.objects.link(o)
def xyz(p):return ((p[0]-320)*unit,p[1]*unit,(684-p[2])*unit)
def interp(h,rows):
    for a,b in zip(rows,rows[1:]):
        if h<=b[0]:
            t=max(0,min(1,(h-a[0])/(b[0]-a[0])))
            return [u+(v-u)*t for u,v in zip(a[1:],b[1:])]
    return rows[-1][1:]
def surface(name,c,wrows,wcols,point,mats,index,uvmap,bones,thick=0):
    ps=[point(i/(wcols-1),j/(wrows-1)) for j in range(wrows) for i in range(wcols)]
    fs=[];slots=[]
    for j in range(wrows-1):
        for i in range(wcols-1):
            a=j*wcols+i;indices=(a,a+wcols,a+wcols+1,a+1)
            pos=tuple(sum(ps[k][m] for k in indices)/4 for m in range(3))
            mat=index(pos,(i+.5)/(wcols-1),(j+.5)/(wrows-1))
            if mat is not None:fs.append(indices);slots.append(mat)
    me=bpy.data.meshes.new(name);me.from_pydata([xyz(p) for p in ps],[],fs);me.update()
    ob=bpy.data.objects.new(name,me);c.objects.link(ob)
    for m in mats:me.materials.append(m)
    uv=me.uv_layers.new()
    for f,slot in zip(me.polygons,slots):
        f.material_index=slot;f.use_smooth=True
        for li in f.loop_indices:
            p=ps[me.loops[li].vertex_index];x,h=uvmap(p);uv.data[li].uv=(x/640,1-h/700)
    for i,p in enumerate(ps):
        for name,w in bones(p):
            if w>0:
                g=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);g.add([i],w,'REPLACE')
    ob.parent=rig;ob.modifiers.new('Pose','ARMATURE').object=rig
    if thick:
        mod=ob.modifiers.new('Fabric edge','SOLIDIFY');mod.thickness=thick;mod.offset=0
    return ob
def chest(p):return [('Chest',1)]
def uv(p):return(p[0],p[2])
m=bpy.data.materials
front=m['Paint • portrait'];navy=m['Storm canvas'];linen=m['Linen'];denim=m['Indigo twill'];brass=m['Worn brass']
outer=[(86,30,23,3,24),(93,53,34,4,37),(103,72,40,4,39),(117,88,44,6,30),(140,86,45,6,25),(163,80,44,6,29),(184,78,43,6,34),(215,81,43,6,38),(245,85,44,5,42),(264,83,44,5,46)]
def shell(h,t,inset=0):
    rx,ry,yy,_=interp(h,outer);return (320+(rx-inset)*sin(t),yy-(ry-inset)*cos(t),h)
def outer_point(u,v):
    h=86+178*v;rx,ry,y,gap=interp(h,outer);edge=asin(min(.96,gap/rx))
    return shell(h,edge+u*(2*pi-2*edge))
def outer_slot(p,u,v):
    x,y,h=p;rx,ry,yy,g=interp(h,outer)
    if ((h-129)/34)**2+((y-yy)/27)**2<1:return None
    return 0 if y<yy-.2*ry else 1
new=surface('Sea jacket | open front and armholes',jacket,66,101,outer_point,[front,navy],outer_slot,uv,chest,.002)
bpy.data.objects.remove(bpy.data.objects['01 • Jacket shell and bib'],do_unlink=True)
for ob in list(s.objects):
    if ob.name.startswith(('Sleeve • ','Rolled linen cuff.','Hood |')):move(ob,jacket)
    if ob.name.startswith(('Cargo thigh.','Knee and gathered trouser.','Bellows pocket.','Flap.','Pocket press stud.','02 • Belt')):move(ob,bib)
# Shoulder and chest fabric runs behind a separate bib; keep the visible lace-up
# placket mapped to its actual location on the portrait.
body=[(92,23,20,3),(104,49,29,4),(118,69,34,4),(140,72,36,5),(162,68,37,5),(184,65,36,5),(213,65,35,5),(243,67,35,5),(266,66,34,5)]
def blouse(u,v):
    t=2*pi*u;h=92+174*v
    # Scoop the front neckline below the neck, maintaining the shoulder line.
    h+=17*max(0,cos(t))**3*(1-v)**10
    rx,ry,y=interp(h,body)
    return (320+rx*sin(t),y-ry*cos(t),h)
def shirt_uv(p):
    x,y,h=p
    if h<=178 and abs(x-320)<18:return (x,min(177,max(111,h)))
    return (315+(x-320)*.045,152+((h-90)*.17)%23)
surface('Linen | lace-up shirt',shirt,50,81,blouse,[front],lambda *args:0,shirt_uv,chest,.0015)
for sg,side in [(1,'L'),(-1,'R')]:
    def under(u,v):
        t=2*pi*u;x=55+126*v
        ry,rz,h=interp(x,[(55,23,19,129),(69,29,22,130),(90,26,25,132),(112,24,23,133),(136,21,22,134),(154,20,21,134),(170,18,19,133),(181,17,18,132)])
        return (320+sg*x,3+ry*cos(t),h+rz*sin(t))
    def sleeve_weights(p):
        x=abs(p[0]-320);shoulder=min(1,max(0,(85-x)/26));elbow=min(1,max(0,(x-148)/22))
        return [('Chest',shoulder),('Arm.'+side,(1-shoulder)*(1-elbow)),('Fore.'+side,elbow)]
    surface('Linen | tucked sleeve.'+side,shirt,32,41,under,[front],lambda *args:0,
            lambda p:(315+(p[1]/12),150+abs(p[0]-320)*.15),sleeve_weights,.0015)
# Full waist ring and ascending front/back bibs. Front texture samples only
# the indigo panel; stitched side borders are actual raised edges.
def overalls(u,v):
    t=2*pi*u;f=cos(t)
    top=247-67*min(1,max(0,(f-.14)/.65))**1.65-48*min(1,max(0,(-f-.13)/.70))**1.65
    h=top+(268-top)*v;rx,ry,y=interp(h,body)
    return (320+(rx+3.2)*sin(t),y-(ry+3.4)*cos(t),h)
def bib_uv(p):
    x,y,h=p;return (320+(x-320)*.40,184+max(0,h-180)*.89)
surface('Overalls | front and back bib',bib,40,101,overalls,[front,denim],lambda p,u,v:0 if cos(2*pi*u)>.15 else 1,bib_uv,chest,.0022)
for sg,side in [(1,'L'),(-1,'R')]:
    path=[(25,-34,185),(25,-35,166),(29,-31,140),(33,-24,116),(36,-18,104),(34,-7,99),(32,8,100),(29,21,115),(28,30,141),(26,36,173),(26,39,209)]
    def strap(u,v):
        ix=min(len(path)-2,int(v*(len(path)-1)));t=v*(len(path)-1)-ix
        x,y,h=[a+(b-a)*t for a,b in zip(path[ix],path[ix+1])]
        return (320+sg*(x+(u-.5)*10),y,h)
    surface('Overalls | shoulder strap.'+side,bib,46,7,strap,[denim],lambda *args:0,uv,chest,.0024)
    # A rectangular keeper follows the strap instead of being painted on the chest.
    for part,(off,z,ww,hh) in enumerate([(0,161,12,1.7),(0,170,12,1.7),(-5.5,165.5,1.8,10),(5.5,165.5,1.8,10)]):
        bpy.ops.mesh.primitive_cube_add(size=1,location=xyz((320+sg*(25+off),-36.5,z)))
        ob=bpy.context.object;ob.name='Overalls | strap keeper.'+side;ob.dimensions=(ww*unit,1.9*unit,hh*unit)
        bpy.ops.object.transform_apply(location=True,rotation=False,scale=True);move(ob,bib);ob.data.materials.append(brass)
        g=ob.vertex_groups.new(name='Chest');g.add(list(range(8)),1,'REPLACE')
        ob.parent=rig;ob.modifiers.new('Pose','ARMATURE').object=rig
        bevel=ob.modifiers.new('Soft brass edge','BEVEL');bevel.width=.001;bevel.segments=2
# Open the ends of the rolled cuffs in the standalone jacket display.
import bmesh
for ob in jacket.objects:
    if ob.name.startswith(('Rolled linen cuff.','Sleeve • ')):
        bm=bmesh.new();bm.from_mesh(ob.data)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if len(f.verts)>8],context='FACES')
        bm.to_mesh(ob.data);bm.free()
        mod=ob.modifiers.new('Turned fabric', 'SOLIDIFY');mod.thickness=.0018
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Kairos-v7.blend'))

