"""Sew each open armscye to a new sleeve-cap panel with matching end weights."""
import bpy,bmesh,math
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;unit=1.78/679;r=bpy.data.objects['Kairos | pose rig']
coat=bpy.data.objects['Sea jacket | open front and armholes'];coll=coat.users_collection[0]
bm=bmesh.new();bm.from_mesh(coat.data)
edges={e for e in bm.edges if len(e.link_faces)==1};holes=[]
while edges:
    edge=edges.pop();vertices=set(edge.verts);stack=list(vertices)
    while stack:
        v=stack.pop()
        for e in v.link_edges:
            if e in edges:
                edges.remove(e);n=e.other_vert(v);vertices.add(n);stack.append(n)
    if len(vertices)<200:holes.append(vertices)
for vertices in holes:
    sg=1 if next(iter(vertices)).co.x>0 else -1;side='L' if sg==1 else 'R'
    slee=bpy.data.objects['Sleeve • '+side]
    # Match the third sleeve row, which is entirely weighted to the upper arm.
    sb=bmesh.new();sb.from_mesh(slee.data)
    bmesh.ops.delete(sb,geom=[v for v in sb.verts if sg*v.co.x/unit<90],context='VERTS')
    sb.to_mesh(slee.data);sb.free()
    def phase(y,z):return math.atan2(z,y)%(2*math.pi)
    a=sorted(vertices,key=lambda v:phase((v.co.y/unit-5.5)/27,(v.co.z/unit-(684-129))/34))
    b=sorted([v for v in slee.data.vertices if abs(sg*v.co.x/unit-91)<.01],key=lambda v:phase((v.co.y/unit-3)/32,(v.co.z/unit-(684-136))/29))
    assert len(b)==64
    pa=[phase((v.co.y/unit-5.5)/27,(v.co.z/unit-(684-129))/34) for v in a]
    pb=[phase((v.co.y/unit-3)/32,(v.co.z/unit-(684-136))/29) for v in b]
    for v,t in zip(a,pa):
        # Relax the block-cut opening to a true elliptical seam.
        v.co.y=unit*(5.5+27*math.cos(t));v.co.z=unit*(684-129+34*math.sin(t))
    vs=[];ws=[];fs=[]
    for j in range(7):
        u=j/7
        for i,(v,t) in enumerate(zip(a,pa)):
            # Piecewise linear interpolation lands on the distal ring rather than a circle approximation.
            n=next((k for k,w in enumerate(pb) if w>t),0)
            lo=pb[n-1];hi=pb[n];phase_t=t
            if n==0:
                hi+=2*math.pi
                if phase_t<lo:phase_t+=2*math.pi
            q=b[n-1].co.lerp(b[n].co,(phase_t-lo)/(hi-lo))
            w=u*u*(3-2*u)
            co=v.co.lerp(q,u);co.y+=.003*math.sin(math.pi*u)*math.cos(t);co.z+=.005*math.sin(math.pi*u)*math.sin(t)
            vs.append(co);ws.append(w)
            if j:
                k=(j-1)*len(a)+i;l=(j-1)*len(a)+(i+1)%len(a);fs.append([k,l,l+len(a),k+len(a)])
    last=len(vs);vs.extend(v.co.copy() for v in b);ws.extend([1]*len(b))
    i=k=0;a0=6*len(a)
    while i<len(a) or k<len(b):
        ta=pa[i+1] if i+1<len(a) else (pa[0]+2*math.pi if i<len(a) else math.inf)
        tb=pb[k+1] if k+1<len(b) else (pb[0]+2*math.pi if k<len(b) else math.inf)
        if ta<=tb:fs.append([a0+i%len(a),a0+(i+1)%len(a),last+k%len(b)]);i+=1
        else:fs.append([a0+i%len(a),last+(k+1)%len(b),last+k%len(b)]);k+=1
    me=bpy.data.meshes.new('Bound sleeve cap');me.from_pydata(vs,[],fs);me.update()
    ob=bpy.data.objects.new('Jacket | shoulder gusset.'+side,me);coll.objects.link(ob)
    me.materials.append(bpy.data.materials['Storm canvas'])
    for f in me.polygons:f.use_smooth=True
    ag=ob.vertex_groups.new(name='Arm.'+side);cg=ob.vertex_groups.new(name='Chest')
    for i,w in enumerate(ws):cg.add([i],1-w,'REPLACE');ag.add([i],w,'REPLACE')
    ob.parent=r;ob.modifiers.new('Sleeve cap deformation','ARMATURE').object=r
bm.to_mesh(coat.data);bm.free()
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
