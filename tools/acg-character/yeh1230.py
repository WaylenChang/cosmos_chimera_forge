"""Preserve the fitted actor between consecutive, unarmed fitting ticks."""
from free_motion1229 import replace_once


def revise(s: str) -> str:
    # The outer band projection and hardware fitting install further clones
    # over working buffers. Compare the final owners, not intermediate meshes.
    marker = """ if(view.fabric26?.parts.some(p=>p.mesh.geometry!==p.geo))release26(view);
 const state=view.fabric26??=prepare26(view,role),V=THREE.Vector3;"""
    s = replace_once(s, marker, """ const continuous=continuous1230(view,role),previous=view.fabric26;
 if(previous){
  const reset=continuous?previous.role1230!==role||
   previous.outfit1230.size!==asset.outfit.size||
   [...asset.outfit].some(([k,v])=>previous.outfit1230.get(k)!==v)||
   previous.parts.some(p=>p.mesh.geometry!==p.owner1230)
   :previous.role1230||previous.parts.some(p=>p.mesh.geometry!==p.geo);
  if(reset)release26(view);
 }
 const state=view.fabric26??=prepare26(view,role),V=THREE.Vector3;
 if(continuous&&state!==previous){
  state.role1230=role;
  state.outfit1230=new Map(asset.outfit);
  for(const p of state.parts)p.owner1230=p.mesh.geometry;
 }""")
    marker = 'function update26(view,time,role){'
    s = replace_once(s, marker, """function continuous1230(view,role){
 return (role==='yeh_chengxi'||role==='roen')&&freeMotion1229(view);
}
""" + marker)
    # Attachment coordinates are bind-space data. Reading the posed axilla
    # would freeze its first pose into the collar whenever the actor mounts.
    args = 'fit32(meshes,role,cleanup,find,hide,attach,plain,grid,updates'
    s = replace_once(s, 'function ' + args + '){', 'function ' + args + ',bodySource){')
    s = replace_once(s, args + ');', args + ',continuous1230(view,role)&&view.knees?.source);')
    marker = "b=find('Fitting surface').geometry.attributes;"
    return replace_once(s, marker, "b=(bodySource||find('Fitting surface').geometry).attributes;")
