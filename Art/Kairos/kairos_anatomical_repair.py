"""Correct the neutral face, ear anatomy and thumb web of the production rig."""
from pathlib import Path
import math,bpy,bmesh,numpy as np
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent;s=bpy.context.scene;r=bpy.data.objects['Kairos | pose rig'];p=r.pose.bones
u=1.78/679;head=next(o for o in s.objects if o.name.startswith('04 •'));me=head.data
skin=me.materials[0];coll=head.users_collection[0]
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def coords(data):
    arr=np.empty(len(data)*3,'f');data.foreach_get('co',arr);return arr.reshape(-1,3)
def write(data,arr):data.foreach_set('co',np.asarray(arr,dtype='f').ravel())
def tree(me):return BVHTree.FromPolygons([v.co for v in me.vertices],[f.vertices[:] for f in me.polygons])
oldtree=tree(me);basis=coords(me.shape_keys.key_blocks[0].data)
def g(x,h,c,z,w,d):return np.exp(-((x-c)/w)**2-((h-z)/d)**2)
# Profile in illustration units. On the medial sagittal line the bridge starts below the eye line.
def facial_plane(x,h):
    ax=np.abs(x)
    hs=[29,40,48,54,60,66,71,75,79,84,88,92]
    rad=np.interp(h,hs,[29,29,28.5,28,27.3,26,24.5,23,21.5,15.6,9,3])
    dep=np.interp(h,hs,[28,28.8,29,29,29,28.9,29.4,30.9,32.0,32.8,24,11])
    surface=-dep*np.sqrt(np.maximum(.03,1-(ax/rad)**2))
    ala=2.9*g(ax,h,4.6,64.8,2.8,2.1)-1.65*g(ax,h,3.8,66,1.45,.95)
    bridge=smooth(53,58,h)*(3.7*g(ax,h,0,59.4,4.35,5.4)+7.6*g(ax,h,0,63.5,4.6,3.35))
    cheek=2.2*g(ax,h,15,60.4,6.8,6.6)+1.3*g(ax,h,13,47.5,7.5,3)-1.3*g(ax,h,12,52.4,7.4,3.4)
    return surface-ala-bridge-cheek
x,y,z=(basis/u).T;h=684-z
weight=smooth(28,37,h)*(1-smooth(78,88,h))*smooth(8,19,-y)*(1-smooth(16.8,24,np.abs(x)))
# Give vermilion, inner mouth and teeth one local translation. Preserve lip projection and cavity depth.
# Reconstruct the external mouth plane continuously through the cheek. Only the interior may recede.
axis=73.0+1.03*(x/9.2)**2
taper=1-smooth(7.4,11.0,np.abs(x))
vermilion=taper*(1.25*np.exp(-((h-axis+.76)/.78)**2)+1.45*np.exp(-((h-axis-1.05)/.95)**2)-.40*np.exp(-((h-axis)/.30)**2))
target=facial_plane(x,h)-vermilion
internal={i for f in me.polygons if f.material_index in (3,4,5,6) for i in f.vertices}
for i in internal:
    a=front_y=oldtree.ray_cast(Vector((float(x[i]*u),-1,float(z[i]*u))),Vector((0,1,0)))[0]
    if a is not None:target[i]+=max(0,y[i]-a.y/u)
dy=u*weight*(target-y)
for key in me.shape_keys.key_blocks:
    arr=coords(key.data);arr[:,1]+=dy;write(key.data,arr)
write(me.vertices,coords(me.shape_keys.key_blocks[0].data));me.update()
newtree=tree(me)
def front(tr,x,z):
    hit=tr.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))[0];return hit.y if hit else None
# Move existing brows and facial hair with their supporting skin along all mouth keys.
for ob in list(s.objects):
    if not ob.name.startswith(('Brows |','Beard |','Moustache |')):continue
    arr=coords(ob.data.vertices);delta=np.zeros(len(arr),'f')
    for i,(xx,yy,zz) in enumerate(arr):
        a=front(oldtree,xx,zz);b=front(newtree,xx,zz)
        if a is not None and b is not None and abs(a-yy)<.012:delta[i]=b-a
    arr[:,1]+=delta
    if ob.name.startswith('Brows |'):arr[:,2]-=u*(.9+.9*np.exp(-((np.abs(arr[:,0]/u)-7)/5)**2))
    write(ob.data.vertices,arr)
    if ob.data.shape_keys:
        for key in ob.data.shape_keys.key_blocks:
            vals=coords(key.data);vals[:,1]+=delta;write(key.data,vals)
def mat(name,color,rough=.56):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough
    return m
def newmesh(name,vs,fs,m):
    data=bpy.data.meshes.new(name);data.from_pydata(vs,[],fs);data.update();data.materials.append(m)
    for f in data.polygons:f.use_smooth=True
    ob=bpy.data.objects.new(name,data);coll.objects.link(ob);ob.parent=r
    group=ob.vertex_groups.new(name='Head');group.add(list(range(len(vs))),1,'REPLACE');ob.modifiers.new('Head binding','ARMATURE').object=r;return ob
def grid(name,nu,nv,fn,m):
    vs=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    fs=[(k,k+1,k+nu+2,k+nu+1) for j in range(nv) for i in range(nu) for k in [j*(nu+1)+i]]
    return newmesh(name,vs,fs,m)
def anchor(x,h):
    z=(684-h)*u;return Vector((x*u,front(newtree,x*u,z),z))
sclera=mat('Eyes | warm sclera',(.67,.64,.55));iris=mat('Eyes | deep sea teal',(.047,.183,.202),.32);limb=mat('Eyes | limbus',(.018,.053,.063));dark=mat('Eyes | pupils and lashes',(.014,.017,.021));spark=mat('Eyes | cornea glint',(.88,.91,.84))
for sg,side in [(1,'L'),(-1,'R')]:
    # Move across the globe in its own tangent plane rather than projecting each iris sample onto the cheek.
    xeye=sg*12.0;eye_z=52.6
    cx=anchor(xeye,eye_z)
    tangent=(anchor(xeye+sg*.12,eye_z)-anchor(xeye-sg*.12,eye_z)).normalized()
    normal=Vector((tangent.y/tangent.length*sg,-abs(tangent.x),0)).normalized()
    def eyept(t,v):
        f=t*2-1;arc=max(0,1-f*f)**.74;height=eye_z-.76*f+(-2.08*(1-v)+1.09*v)*arc
        xx=sg*(12+6.9*f);base=anchor(xx,height)
        # Smooth dome, independent of eyelid thickness.
        base.y-=u*(.025+.62*arc*(.51+.49*sin(pi*v)));return base
    ob=bpy.data.objects['Eye | almond.'+side]
    bpy.data.objects.remove(ob,do_unlink=True)
    eye=grid('Eye | almond.'+side,80,32,eyept,sclera)
    for m in [iris,limb,dark,spark]:eye.data.materials.append(m)
    for f in eye.data.polygons:
        xy=f.center;xx=xy.x/u-xeye;zz=(684-xy.z/u)-eye_z+.64
        rad=(xx**2+zz**2)**.5
        f.material_index=4 if (xx+.70)**2+(zz+.80)**2<.32**2 else 3 if rad<1.36 else 2 if 2.46<rad<2.91 else 1 if rad<=2.46 else 0
    for name in ('Upper orbital fold.','Lower orbital fold.'):bpy.data.objects.remove(bpy.data.objects[name+side],do_unlink=True)
    lid=bpy.data.objects['Upper eyelid.'+side];data=lid.data;keys=data.shape_keys.key_blocks
    for key in keys:
        closed=key!=keys[0]
        for j in range(6):
            for i in range(33):
                t=i/32;v=j/5;f=t*2-1;arc=max(0,1-f*f)**.74
                border=eyept(t,1 if closed else 0)
                top=eyept(t,0);top.z+=u*2.4*arc
                vtx=top.lerp(border,v);vtx.y=front(newtree,vtx.x,vtx.z)-u*(.13+arc*(.80*v+.25*sin(pi*v)))
                key.data[j*33+i].co=vtx
    for i,v in enumerate(data.vertices):v.co=keys[0].data[i].co
    data.materials[0]=skin;data.materials[1]=dark
    for f in data.polygons:f.material_index=int(f.index//32==4)
    def lower(t,v):
        top=eyept(t,1);a=sin(pi*t);top.z-=u*v*1.4*a;top.y=front(newtree,top.x,top.z)-u*((1-v)*.42*a+sin(v*pi)*.16*a-.1*v);return top
    grid('Lower eyelid | rounded margin.'+side,40,6,lower,skin)
    brow=bpy.data.objects['Brows | tapered.'+side]
    bpy.data.objects.remove(brow,do_unlink=True)
    def brow_pt(t,v):
        xx=sg*(5.6+14.4*t);height=48.7-2.1*t-1.22*exp(-((t-.71)/.16)**2)
        width=(2.12+.62*sin(pi*t))*(.78+.22*smooth(0,.08,t))*(1-.91*smooth(.76,1,t))
        ph=height+(v-.5)*width;pnt=anchor(xx,ph);pnt.y-=u*(.42+.40*sin(pi*v));return pnt
    grid('Brows | tapered.'+side,40,6,brow_pt,bpy.data.materials['Brows and pupils'])
    # A cartilage bowl with an asymmetric helix, antihelix, tragus, notch and free earlobe.
    bpy.data.objects.remove(bpy.data.objects['Ear.'+side],do_unlink=True)
    vs=[];fs=[];nt=84;nr=26
    def ear(a,rho):
        q=cos(a);v=sin(a);yy=1+rho*(6.6+.9*v)*q+1.8*rho*v
        hh=57.5-rho*(10.7+1.3*q)*v
        helix=2.4*exp(-((rho-.81)/.125)**2)
        anti=1.4*exp(-((rho-.49)/.12)**2)*max(0,.35+.70*q+.42*v)
        tragus=2.4*exp(-((yy+2.5)/1.65)**2-((hh-57.5)/2.2)**2)
        canal=-1.55*exp(-((yy+.9)/1.8)**2-((hh-57)/2.5)**2)
        xx=29.3+helix+anti+tragus+canal+.28*yy-2.8*rho**7+.95*max(0,-v)*rho
        return (sg*xx*u,yy*u,(684-hh)*u)
    vs.append(ear(0,0))
    for j in range(1,nr+1):
        for i in range(nt):
            vs.append(ear(2*pi*i/nt,j/nr))
            k=1+(j-1)*nt+i;l=1+(j-1)*nt+(i+1)%nt
            fs.append((0,k,l) if j==1 else (k-nt,k,l,l-nt))
    first=len(vs);vs.extend([(sg*25*u,y,z) for _,y,z in vs[-nt:]])
    for i in range(nt):fs.append((first-nt+i,first-nt+(i+1)%nt,first+(i+1)%nt,first+i))
    fs.append(tuple(range(first,first+nt)))
    earob=newmesh('Ear.'+side,vs,fs,skin);bm=bmesh.new();bm.from_mesh(earob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(earob.data);bm.free()
# Fair both thenar webs on the actual skin and soften the concentration of joint weights.
for sg,side in [(1,'L'),(-1,'R')]:
    ob=bpy.data.objects['Forearm and hand.'+side];data=ob.data;arr=coords(data.vertices);orig=arr.copy()
    edges=np.array([e.vertices[:] for e in data.edges]);ii,jj=np.concatenate((edges,edges[:,::-1])).T
    count=np.maximum(np.bincount(ii,minlength=len(arr)),1)
    xx,yy,zz=(arr/u).T;xx=xx*sg;hh=684-zz
    mask=np.exp(-((xx-258)/8.8)**4-((yy+12.5)/7.8)**4-((hh-134)/8.5)**4)
    for _ in range(32):
        mean=np.column_stack([np.bincount(ii,weights=arr[jj,c],minlength=len(arr))/count for c in range(3)])
        arr+=(mean-arr)*(.65*mask[:,None])
    # The shallow palmar pad tapers toward the web. Preserve the distal segment and cork fit.
    arr[:,1]+=.0028*mask*smooth(9,17,-yy)
    write(data.vertices,arr);data.update()
    gs={g.index:g for g in ob.vertex_groups};w=np.zeros((len(arr),len(gs)))
    for v in data.vertices:
        for link in v.groups:w[v.index,link.group]=link.weight
    for _ in range(12):
        avg=np.column_stack([np.bincount(ii,weights=w[jj,c],minlength=len(arr))/count for c in range(w.shape[1])])
        w+=(avg-w)*(.65*mask[:,None])
    for i in np.where(mask>.015)[0]:
        for j,val in enumerate(w[i]):
            if val>.00001:gs[j].add([int(i)],float(val),'REPLACE')
    print('thenar surface change mm',side,np.linalg.norm(arr-orig,axis=1).max()*1000)
exec((D/'kairos_foot_plant.py').read_text(encoding='utf-8-sig'))
r.animation_data.action=bpy.data.actions['chr_idle'];s.frame_start=1;s.frame_end=int(r.animation_data.action.frame_range[1]);s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'Kairos-anatomy.blend'))


