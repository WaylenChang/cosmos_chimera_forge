"""Do not blend an inverted roll or free fall directly into a planted stance."""

from motion807_stage import once


def land(js):
    # Timings from motion797_travel. Jump touches down at 43, absorbs
    # through 48. The shoulder roll untucks through 43 and rises to 48.
    js = once(
        js,
        " function tick(){\n  stats.due810",
        """ function landing812(v,target){
  const menu=window.armed803?.menu,from=menu?.[v.clip.name],to=menu?.[target.name];
  if(!from?.adventure||from.stem!==to?.stem||!['idle','crouch'].includes(to.mode))return false;
  const frame=30*v.mixer.existingAction(v.clip).time;
  if(from.mode==='jump')return frame>=18-1e-5&&frame<48-1e-5;
  if(from.mode==='roll')return frame>=9-1e-5&&frame<48-1e-5;
  return false;
 }
 function tick(){
  stats.due810""",
    )
    js = once(
        js,
        "   if(!current.sequenceMix&&(!active||t-current.sequenceStart>=active.duration-1e-6)){",
        """   if(!current.sequenceMix&&(!active||t-current.sequenceStart>=active.duration-1e-6)&&
      (active||!landing812(current,asset.actualClips.get(pending)))){""",
    )
    # The hip has already crossed part of the distance between clip origins.
    # Reapplying the blend weight to that displacement produces a sideways pan.
    js = once(js, " mix.progress808=0;", " mix.shift812=dx;\n mix.progress808=0;")
    js = once(
        js,
        "  if(track)v.camera.position.x+=track*v.bones.get('Hips').position.x;",
        """  if(track){
   const entering=window.armed803.menu[v.clip.name]?.mode==='roll';
   const origin=(mix?.shift812||0)*(entering?1:-1);
   v.camera.position.x+=track*(v.bones.get('Hips').position.x+(1-track)*origin);
  }""",
    )
    js = once(js, "guard?.42:jump||roll?.34:0", "guard?.42:jump?.41:roll?.34:0")
    return js
