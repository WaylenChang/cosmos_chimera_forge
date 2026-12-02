"""Sample the actual cap texture and smooth cap normal under the upper part of a lock."""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
class Crown:
 def __init__(self,obj):
  mesh=obj.data;mesh.calc_loop_triangles()
  self.points=np.array([tuple(obj.matrix_world@v.co) for v in mesh.vertices])
  self.faces=np.array([t.vertices[:] for t in mesh.loop_triangles])
  self.loops=np.array([t.loops[:] for t in mesh.loop_triangles])
  self.tree=BVHTree.FromPolygons(self.points.tolist(),self.faces.tolist(),all_triangles=True)
  self.uv=np.array([v.uv[:] for v in mesh.uv_layers.active.data])
  self.normals=np.array([v.vector[:] for v in mesh.corner_normals])@np.linalg.inv(np.asarray(obj.matrix_world)[:3,:3])
  mat=mesh.materials[0];bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  im=bs.inputs['Base Color'].links[0].from_node.image
  W,H=im.size;buf=np.empty(W*H*4,'f');im.pixels.foreach_get(buf);self.pixels=buf.reshape(H,W,4)[:,:,:3]
 def sample(self,pos,*,root_height,blend_height,outer_gap,gap_falloff):
  if min(blend_height,outer_gap,gap_falloff)<=0 or not np.isfinite([root_height,blend_height,outer_gap,gap_falloff]).all():raise ValueError("Expected finite distances and positive transition widths")
  close=[self.tree.find_nearest(Vector(x)) for x in pos]
  closest=np.array([v[:] for v,_,_,_ in close]);ids=np.array([i for _,_,i,_ in close])
  a,b,c=self.points[self.faces[ids]].transpose(1,0,2);u=b-a;v=c-a;p=closest-a
  dot=lambda x,y:np.einsum('ij,ij->i',x,y)
  uu=dot(u,u);vv=dot(v,v);uv=dot(u,v);pu=dot(p,u);pv=dot(p,v);den=np.maximum(uu*vv-uv*uv,1e-22)
  s=(pu*vv-pv*uv)/den;t=(pv*uu-pu*uv)/den;w=np.stack([1-s-t,s,t],axis=1)[:,:,None]
  normal=(self.normals[self.loops[ids]]*w).sum(1);normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-8)
  uv=(self.uv[self.loops[ids]]*w).sum(1);H,W=self.pixels.shape[:2]
  tex=uv*[W,H]-.5;ij=np.floor(tex).astype(int);frac=tex-ij
  rgb=np.zeros_like(pos)
  for i in [0,1]:
   for j in [0,1]:
    weight=(frac[:,0] if i else 1-frac[:,0])*(frac[:,1] if j else 1-frac[:,1])
    rgb+=self.pixels[(ij[:,1]+j)%H,(ij[:,0]+i)%W]*weight[:,None]
  def smooth(x):
   x=np.clip(x,0,1);return x*x*(3-2*x)
  height=smooth((pos[:,2]-root_height)/blend_height)
  gap=np.linalg.norm(pos-closest,axis=1)
  mix=height*smooth((outer_gap-gap)/gap_falloff)
  self.last_uv=uv
  return rgb,normal,mix
