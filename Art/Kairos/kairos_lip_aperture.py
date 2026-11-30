"""Reform the lip rim around the aperture on the existing keyed mesh."""
from pathlib import Path
import bpy,bmesh,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent;r=bpy.data.objects['Kairos | pose rig'];s=bpy.context.scene
r.data.pose_position='REST';bpy.context.view_layer.update()
head=next(o for o in s.objects if o.name.startswith('04 •'));me=head.data
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
edge=[e for e in bm.edges if {f.material_index for f in e.link_faces}=={6,7}]
links={}
for e in edge:
    for a,b in (e.verts,tuple(reversed(e.verts))):links.setdefault(a.index,[]).append(b.index)
start=max(links,key=lambda i:bm.verts[i].co.x);nxt=max(links[start],key=lambda i:bm.verts[i].co.z)
rim=[start,nxt]
while len(rim)<len(links):
    i,j=rim[-2:];rim.append(next(v for v in links[j] if v!=i))
N=len(rim);assert N==256
def next_ring(current,seen,mat):
    result=[]
    for i in current:
        candidates=[e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges if any(f.material_index==mat for f in e.link_faces)]
        options=set(candidates)-seen
        if len(options)!=1:raise ValueError((i,mat,options))
        result.append(options.pop())
    assert len(set(result))==N
    return result
def walk(mats):
    seq=[rim];seen=set(rim)
    for mat in mats:
        row=next_ring(seq[-1],seen,mat);seq.append(row);seen.update(row)
    return seq
out=walk([7]*4+[0]*7);inside=walk([6]*4)
def coords(values):
    a=np.empty(3*len(values),'f');values.foreach_get('co',a);return a.reshape(-1,3)
def put(data,a):data.foreach_set('co',np.asarray(a,'f').ravel())
def bvh(a):return BVHTree.FromPolygons(a,[f.vertices[:] for f in me.polygons])
keys=me.shape_keys.key_blocks;old={k.name:coords(k.data) for k in keys}
base=old['Basis'];cx=(base[rim,0].max()+base[rim,0].min())/2
cz=(684-136.6*700/1312)*1.78/679
theta=2*np.pi*np.arange(N)/N;cs=np.cos(theta);sn=np.sin(theta);av=np.abs(sn)
# Positive aperture values in metres. The two rims coincide for a seal.
poses={'Basis':(22,0,0,-1.1,0),'Viseme_MBP':(19,0,0,-.45,1.1),'Viseme_A':(19,4.4,10.3,-.35,.3),'Viseme_O':(10.8,5.3,8.2,.2,2),'Viseme_U':(8.3,3.5,4.5,.4,2.3),'Viseme_I':(22.5,1.4,3.4,1.15,.2),'Viseme_E':(21,2.5,6,.8,.45)}
verts_by_mat={m:sorted({i for f in me.polygons if f.material_index==m for i in f.vertices}) for m in (3,4,5)}
# Map the original cavity fan to a disk via its radial topology; intermediate vertices stay inside the lip.
cavity=set(verts_by_mat[3]);boundary=inside[-1];interior=sorted(cavity-set(boundary))
from collections import deque
uv={i:np.array([cs[j],sn[j]]) for j,i in enumerate(boundary)}
for i in interior:uv[i]=np.zeros(2)
for _ in range(72):
    for i in interior:
        near=[e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges]
        uv[i]=np.mean([uv[j] for j in near if j in cavity],axis=0)
cids=np.array(sorted(cavity));unit=np.array([uv[i] for i in cids]);rad=np.linalg.norm(unit,axis=1)
# Baseline curvature joins both commissures to the surrounding muzzle.
def plane(x,z):
    u=1.78/679;h=684-z/u
    hs=[29,40,48,54,60,66,71,75,79,84,88,92]
    rad=np.interp(h,hs,[29,29,28.5,28,27.3,26,24.5,23,21.5,15.6,9,3])
    dep=np.interp(h,hs,[28,28.8,29,29,29,28.9,29.4,30.9,32.,32.8,24,11])
    return -u*dep*np.sqrt(np.maximum(.03,1-(x/u/rad)**2))
new={};distance={}
for k in keys:
    arr=old[k.name].copy();width,upper,lower,corners,pout=np.array(poses[k.name])*.001
    def outline(c,ss):
        t=np.abs(ss)
        # Cupid's bow on the lip body. The opening has its own softer bow.
        return cz+corners*c*c+np.where(ss>=0,upper,-lower)*t**.88
    z=outline(cs,sn);xx=cx+width*cs;depth=plane(xx,z)-pout*(.45+.55*av)
    margin=np.where(sn>=0,.0021+.0013*np.exp(-((np.abs(cs)-.30)/.19)**2),.0035)*av**.65
    neutral_curve=cz-.0011*cs**2
    # Carry the muzzle around the moving lip line. A low lip cannot fold back across a static chin ring.
    outer_x=cx+(width+.0017)*cs;outer_z=z+np.sign(sn)*margin
    ref=base[out[4]][:,[0,2]]
    displacement=np.column_stack((outer_x,outer_z))-ref
    active=np.flatnonzero((np.abs(base[:,0]-cx)<.056)&(np.abs(base[:,2]-cz)<.035)&(base[:,1]<-.045))
    for block in np.array_split(active,12):
        v=base[block][:,[0,2]];dist2=np.sum((v[:,None,:]-ref[None,:,:])**2,axis=2)
        ds=np.sqrt(dist2.min(1));ww=np.exp(-(dist2-dist2.min(1)[:,None])/.000009)
        disp=ww@displacement/ww.sum(1)[:,None];w=np.exp(-(ds/.018)**2)
        for jj,col in enumerate([0,2]):arr[block,col]=(1-w)*arr[block,col]+w*(v[:,jj]+disp[:,jj])
        yy=plane(arr[block,0],arr[block,2])
        arr[block,1]+=(yy-arr[block,1])*w*np.exp(-((arr[block,2]-cz)/.018)**4)
    outer_anchor=arr[out[-1]].copy()
    for j,row in enumerate(out):
        if j<=4:
            f=j/4;xx2=cx+(width+.0017*f)*cs
            zz=z+np.sign(sn)*margin*f
            bulge=.00135*np.sin(np.pi*(.10+.83*f))*(.38+.62*av)
            arr[row]=np.column_stack([xx2,plane(xx2,zz)-pout*(.45+.55*av)-bulge,zz])
    for j,row in enumerate(inside):
        f=j/4
        # Recess the mucosa behind the SAME aperture that defines the lip surface.
        arr[row]=np.column_stack([cx+width*(1-.11*f)*cs,arr[out[0],1]+.0068*f,z+f*(cz-z)*.16])
    vv=unit[:,1];cc=unit[:,0]
    arr[cids,0]=cx+.89*width*cc
    arr[cids,2]=cz+.84*(outline(np.divide(cc,rad,out=np.zeros_like(cc),where=rad>.0001),np.divide(vv,rad,out=np.zeros_like(vv),where=rad>.0001))-cz)*rad
    arr[cids,1]=plane(arr[cids,0],arr[cids,2])-pout+.0068+.009*(1-rad**2)
    arr[boundary,1]=arr[out[0],1]+.0068
    # The enamel and tongue sit behind the mouth and scale with the actual opening.
    for mat in (4,5):
        ids=verts_by_mat[mat];ref=base[ids];a=(ref[:,0]-ref[:,0].min())/np.ptp(ref[:,0])*2-1
        height=(ref[:,2]-ref[:,2].min())/max(.00001,np.ptp(ref[:,2]))
        xx3=cx+width*a*.79;ap=np.sqrt(1-(a*.79)**2)
        zz=cz+corners*(a*.79)**2+(upper*(.69+.38*height) if mat==4 else -lower*(.80+.18*(1-height)))*ap
        arr[ids]=np.column_stack([xx3,plane(xx3,zz)-pout+(.0071 if mat==4 else .0077),zz])
    put(k.data,arr);new[k.name]=arr
put(me.vertices,new['Basis']);me.update();bm.free()
skinmat=me.materials[7];bs=next(n for n in skinmat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.364,.142,.098,1)
# Keep the moustache on the skin above the moving upper lip, independently of mouth width.
for o in [v for v in s.objects if v.name.startswith('Moustache |')]:
    ks=o.data.shape_keys.key_blocks;original=coords(ks[0].data);sg=1 if np.mean(original[:,0])>0 else -1
    for k in ks:
        surf=bvh(new[k.name]);arr=original.copy()
        # Refit the tapered hair strip to the upper lip and preserve its own thickness.
        for i,v in enumerate(arr):
            row,col=divmod(i,29);t=col/28;cross=row/5
            x=cx+sg*(.0018+.025*t)
            w,up,_,corner,puff=np.array(poses[k.name])*.001
            c=min(1,abs(x-cx)/w);sn0=math.sqrt(1-c*c)
            liptop=cz+corner*c*c+up*sn0**.88+(.0021+.0013*math.exp(-((c-.30)/.19)**2))*sn0**.65
            z=cz+.0068+.79*up*(1-t*t)-.0043*t**1.6+.0011*math.sin(math.pi*t)+(.00035+.00092*math.sin(math.pi*t)**.65)*(1-2*cross)
            hit=surf.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))[0]
            arr[i]=(x,hit.y-.00038-.00048*math.sin(math.pi*cross),z)
        put(k.data,arr)
        if k.name=='Basis':put(o.data.vertices,arr)
    o.data.update()
exec((D/'kairos_outer_headband.py').read_text(encoding='utf-8-sig'))
r.data.pose_position='POSE';s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Kairos-dialogue-fit.blend'))



