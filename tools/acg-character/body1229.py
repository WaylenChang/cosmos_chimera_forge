"""Fit shoulder folds and redirect the reach only on the two local rigs."""
from hashlib import sha256
from pathlib import Path

from free_motion1229 import replace_once


def module(name, digest):
    data = Path(__file__).with_name(name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError("Changed body reference " + name)
    return data.decode("utf8").replace("\r\n", "\n")


def revise(source):
    reference = module("body83.js", "efa30bb8b32c026eda7f61b5ae132dbd21741631ad479011177deacb41f5f2aa")
    shoulder = reference[reference.index("function easeShoulders("):reference.index("// Spread abrupt")]
    # Roen has a 163 mm shoulder offset, Yeh a 148 mm offset. Use the
    # inverse bind transform to place the fold relative to that joint.
    shoulder = replace_once(shoulder, "const sign=h?-1:1,ids=[];", """const sign=h?-1:1,ids=[];
  const shoulder=new V().setFromMatrixPosition(skin.boneInverses[id(side+'UpperArm')].clone().invert());
  const lateral=Math.abs(shoulder.x)-.148,height=shoulder.y-1.323;""")
    shoulder = replace_once(shoulder, "const x=sign*p.getX(i),y=p.getY(i);",
                            "const x=sign*p.getX(i)-lateral,y=p.getY(i)-height;")
    shoulder = replace_once(shoulder, "point.applyMatrix4(m.invert());",
                            "if(Math.abs(m.determinant())>.0001)point.applyMatrix4(m.invert());else point.fromBufferAttribute(p,i);")
    reach = module("reach84.js", "a76b71336920f0aa316a175b2d81d5948773326673a53afa7789bb2f64ebed3a")
    # Both fitted glTFs contain a Neck mesh. The loader assigns Neck_1 to
    # the joint on these two rigs. Other rooms retain their own naming.
    reach = replace_once(reach, "const b=v.bones.get(name);", """
  const b=v.bones.get(name) ?? (name==='Neck'?v.bones.get('Neck_1'):null);
  if(!b||!skin.bones.includes(b))throw Error('Missing fitting joint '+name);
""")
    # Each probe follows its host bone. Keep the wrist orientation and
    # elbow bend while moving the arm away from the face, torso or other hand.
    reach = replace_once(reach, "['Head',1.55,0,.118]", "['Head',1.55,0,.122]")
    reach = replace_once(reach, "['Head',1.47,.015,.091]", "['Head',1.47,.015,.116]")
    reach = replace_once(reach, "if(type!=='upper'||o.type==='leg'||(o.type==='chest'&&lever.lengthSq()>.011))",
                         "if(type!=='upper'||o.type==='leg')")
    shoulder = replace_once(shoulder, "(.48-dir.x*sign)/.42", "(.57-dir.x*sign)/.42")
    # In a deep squat the outside of Yeh's raised thigh reaches the
    # forearm close to the wrist. Fit that upper leg before moving the hand.
    reach = replace_once(reach, "sign*.079,.821-i*.053,0,.084-i*.0055",
                         "sign*.079,.821-i*.053,0,.084-i*.0055+(v.clip.name==='chr_pet_s'&&asset.model.userData.rainProfile==='yeh_chengxi'?.012:0)")
    # With a tightly flexed elbow, changing only the shoulder cannot move
    # fingertips clear of the face. Keep the elbow pole and solve the wrist.
    face = reference[reference.index("function clearFace("):reference.index("  // The recall gesture")]
    face += reference[reference.index("  if(depth<1e-6)"):reference.index("// Redistribute the axillary")]
    face = replace_once(face, ".112*Math.sqrt", ".122*Math.sqrt")
    face = replace_once(face, ".066*Math.sqrt", ".079*Math.sqrt")
    face = replace_once(face, "(h+.018-z)", "(h+.034-z)")
    # Keep the wrist on the face side of the raised knee. The correction
    # fades out with fingertip depth and distance to the projected wrist.
    face = replace_once(face, "const dir=C.clone().addScaledVector(forward,depth).sub(A);", """
  const target=C.clone().addScaledVector(forward,depth);
  if(v.clip.name==='chr_pet_s'){
   const knee=pos(v.bones.get(side+'LowerLeg'));
   const close=smooth((.19-target.distanceTo(knee))/.09);
   target.addScaledVector(up,close*Math.min(.063,depth*.64));
  }
  const dir=target.sub(A);""")
    helpers = shoulder + reach + face + """
function fold1229(view,role){
 const {source,mesh}=view.knees;
 const out=mesh.geometry.attributes.position;
 // Always restore before the next seek, including switches to a prop.
 for(const band of view.axillaBands||[])for(const [i] of band.ids)
  out.copyAt(i,source.attributes.position,i);
 if((role==='roen'||role==='yeh_chengxi') && freeMotion1229(view)){
  const skin=mesh.skeleton;
  easeShoulders(view,i=>new THREE.Matrix4().multiplyMatrices(skin.bones[i].matrixWorld,skin.boneInverses[i]));
 }
 if(view.axillaBands)out.needsUpdate=true;
}
"""
    marker = " function preserveKnees(view){"
    source = replace_once(source, marker, helpers + marker)
    marker = "  if(v.clip?.name==='chr_run'&&role!=='roen'&&!v.hold){"
    source = replace_once(source, marker, """  if((role==='roen'||role==='yeh_chengxi')&&v.knees&&freeMotion1229(v)&&
     (v.clip.name==='chr_swim_move'||v.clip.name==='chr_pet_s'||(role==='yeh_chengxi'&&
      ['chr_gather_forage','chr_pet_m','chr_pet_xs','chr_talk_gesture'].includes(v.clip.name)))){
   v.clone.updateMatrixWorld(true);
   if(v.clip.name==='chr_swim_move'||v.clip.name==='chr_pet_s')clearFace(v,save);
   separateReach(v,save);
  }
""" + marker)
    marker = "if(meta?.singleSurface)preserveKnees(view);"
    return replace_once(source, marker,
        "if(meta?.singleSurface){preserveKnees(view);if(view.knees)fold1229(view,meta.rainProfile);}")
