"""Add visemes to the painted head in Kairos-v2.blend."""
import math
import sys
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parents[1] / "tools/acg-character"))
from protagonist_facial_shapes import FacialRig, MouthPose, VISEMES

unit = 1.78 / 679
head = bpy.data.objects["04 • Sculpted brow, cheeks, nose and jaw"]
mesh = head.data
surface = BVHTree.FromPolygons([v.co for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons])
class HeadSurface:
    center = (599 * 640 / 1199 - 320) * unit
    mouth_z = (684 - 136.6 * 700 / 1312) * unit
    hero = "kairos"
    def front(self, x, z):
        hit = surface.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]
        if hit is None:
            raise ValueError("Mouth outside cheek surface")
        return hit

face = HeadSurface()
rig = FacialRig(face)
neutral = MouthPose(23.3, .24, .30, -2.9)
# The neutral line follows the fisherman's slightly downturned painted lips.
def mouth_shape(pose):
    pts = rig.mouth_shape(pose)
    for i in range(192,256):
        # Keep even the seam at neutral closed without an inverted interior ring.
        rim = pts[i-64]
        pts[i].z = rim.z * .90 + pts[256].z * .10
    return pts

bm = bmesh.new()
bm.from_mesh(mesh)
bm.verts.ensure_lookup_table()
group = head.vertex_groups['Head'].index
weights = bm.verts.layers.deform.verify()
uv = bm.loops.layers.uv.active
def design_height(p):
    return 684 - p.z/unit
def texture(p):
    return ((p.x/unit+320)/640,1-design_height(p)/700)

# The face loft has 96 samples per ring, starting at the front meridian.
cut = []
for f in bm.faces:
    row = [design_height(v.co) for v in f.verts]
    ids = [v.index%96 for v in f.verts]
    if min(row)>64.99 and max(row)<83.01 and all(i<=12 or i>=84 for i in ids) and len(ids)==4:
        cut.append(f)
cut_edges = {e for f in cut for e in f.edges}
perimeter = {v for e in cut_edges if sum(f in cut for f in e.link_faces)==1 for v in e.verts}
if len(cut)!=120 or len(perimeter)!=58:
    raise ValueError(f"Unexpected face topology: {len(cut)} cells, {len(perimeter)} perimeter vertices")
bmesh.ops.delete(bm,geom=cut,context='FACES')
def angle(v):
    return math.atan2((v.co.z-face.mouth_z)/.024,(v.co.x-face.center)/.050)%(2*math.pi)
outer=sorted(perimeter,key=angle)
def material(name,color,roughness):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=roughness
    mesh.materials.append(m)
    return len(mesh.materials)-1
cavity=material('Mouth interior',(.065,.014,.021),.85)
teeth=material('Incisor enamel',(.67,.55,.42),.48)
tongue=material('Tongue',(.28,.067,.071),.63)
lip=material('Inner lip',(.22,.077,.055),.68)
def vertex(p):
    v=bm.verts.new(p);v[weights][group]=1;return v
def polygon(vs,mat):
    f=bm.faces.new(list(reversed(vs)));f.material_index=mat;f.smooth=True
    for loop in f.loops:loop[uv].uv=texture(loop.vert.co)
    return f

def details(pose,points):
    extra=[]
    # Two ribbons are recessed behind the lip line; the neutral state folds them inside.
    for upper,start,stop in [(True,3,29),(False,36,60)]:
        for layer in (0,1):
            for i in range(start,stop+1):
                rim=points[128+i]
                center=points[-1]
                taper=math.sin(math.pi*(i-start)/(stop-start))
                amount=(.04+layer*(.03+pose.teeth*.65)*taper) if upper else (.04+layer*.24*taper)
                p=rim.lerp(center,amount)
                p.y=rim.y+.0011+layer*.00065
                extra.append(p)
    return extra

basis=mouth_shape(neutral)
rings=[vertex(p) for p in basis]
# Sample the original cheeks between the cut and the moving lip margin. Long
# triangles spanning this region flatten the transition below the nose.
support=[]
for i in range(64):
    a=2*math.pi*i/64

    # Intersect the ray with the ordered perimeter in the portrait plane.
    dx,dz=math.cos(a),math.sin(a)
    for k,v in enumerate(outer):
        w=outer[(k+1)%len(outer)]
        x,z=(v.co.x-face.center)/.05,(v.co.z-face.mouth_z)/.024
        ex,ez=(w.co.x-v.co.x)/.05,(w.co.z-v.co.z)/.024
        det=dx*ez-dz*ex
        if abs(det)<1e-9:continue
        t=(x*ez-z*ex)/det
        frac=(x*dz-z*dx)/det
        if t>0 and -.00001<=frac<=1.00001:
            edge=v.co.lerp(w.co,max(0,min(1,frac)))
            break
    else:raise ValueError("No radial cheek intersection")
    mid=basis[i].lerp(edge,.54)
    support.append(vertex(face.front(mid.x,mid.z)))
# Stitch angularly ordered loops of different lengths.
i=j=0
while i<len(outer) or j<64:
    ao=angle(outer[(i+1)%len(outer)]) if i+1<len(outer) else (angle(outer[0])+2*math.pi if i<len(outer) else math.inf)
    ai=2*math.pi*(j+1)/64 if j<64 else math.inf
    if ao<=ai:
        polygon([outer[i%len(outer)],outer[(i+1)%len(outer)],support[j%64]],0);i+=1
    else:
        polygon([outer[i%len(outer)],support[(j+1)%64],support[j%64]],0);j+=1
for i in range(64):
    j=(i+1)%64
    polygon([support[i],support[j],rings[j],rings[i]],0)
for k,mat in enumerate((0,0,lip)):
    for i in range(64):
        j=(i+1)%64
        polygon([rings[k*64+i],rings[k*64+j],rings[(k+1)*64+j],rings[(k+1)*64+i]],mat)
for i in range(64):
    polygon([rings[192+i],rings[192+(i+1)%64],rings[256]],cavity)
extra=[vertex(p) for p in details(neutral,basis)]
for offset,count,mat in ((0,27,teeth),(54,25,tongue)):
    for i in range(count-1):
        polygon([extra[offset+i],extra[offset+i+1],extra[offset+count+i+1],extra[offset+count+i]],mat)
bm.verts.index_update()
added=[v.index for v in rings+extra]
bm.to_mesh(mesh);bm.free();mesh.update()
origins=[v.co.copy() for v in mesh.vertices]
head.shape_key_add(name='Basis')
new=set(added)
for name,pose in VISEMES.items():
    key=head.shape_key_add(name=name,from_mix=False)
    for i,p in enumerate(origins):
        if i not in new:key.data[i].co=rig.jaw(p,pose)
    coords=mouth_shape(pose)
    for index,p in zip(added,coords+details(pose,coords)):
        key.data[index].co=p
# Compact demonstration; all sliders are independent of the two eyelid tracks.
beats=[(1,None),(5,'MBP'),(10,'A'),(16,'O'),(20,'U'),(26,'I'),(31,'MBP'),(37,'E'),(43,'A'),(49,None)]
for frame,suffix in beats:
    for name in VISEMES:
        key=mesh.shape_keys.key_blocks[name];key.value=float(name=='Viseme_'+str(suffix))
        key.keyframe_insert('value',frame=frame,group='Dialogue')
action=mesh.shape_keys.animation_data.action
action.name='Kairos | dialogue articulation'
s=bpy.context.scene;s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Kairos-v3.blend'))



