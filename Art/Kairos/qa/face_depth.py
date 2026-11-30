import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
o=next(o for o in bpy.data.objects if o.name.startswith('04 •'));m=o.data
tree=BVHTree.FromPolygons([v.co for v in m.vertices],[f.vertices[:] for f in m.polygons]);u=1.78/679
for h in (38,44,48,52,54,56,58,60,62,64,66,68,70,72,73,74,75,76,78,80):
 print(h,[round(tree.ray_cast(Vector((x*u,-1,(684-h)*u)),Vector((0,1,0)))[0].y/u,2) for x in (0,3,6,9,12,15)])
