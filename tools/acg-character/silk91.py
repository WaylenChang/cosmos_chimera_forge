"""Build the local climbing and forging room from the pinned Fold 90 player."""

import argparse
from pathlib import Path
import shutil
from resume_amemori import ROOT, check_room

check_room(90, False)
src = ROOT / "rain82silk90"
dst = ROOT / "rain82silk91"
parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
check = parser.parse_args().check
if not check:
    dst.mkdir(exist_ok=True)
for f in src.glob("*.glb"):
    if not check and not (dst / f.name).exists():
        shutil.copyfile(f, dst / f.name)
    assert f.read_bytes() == (dst / f.name).read_bytes()


def read(name):
    return (src / name).read_text(encoding="utf8")


def write(name, s):
    if check:
        if (dst / name).read_bytes() != s.encode("utf8"):
            raise ValueError(name)
        return
    (dst / name).write_text(s, encoding="utf8", newline="\n")


for name in ["contact.js", "probe.js"]:
    write(
        name,
        read(name).replace("'chr_climb_move']", "'chr_climb_move','chr_craft_forge']"),
    )
write(
    "verify.cjs",
    read("verify.cjs")
    .replace("18891", "18892")
    .replace("18890", "18891")
    .replace("BASE89", "BASE90")
    .replace("rain82silk89", src.name),
)
write("stage.json", '{"port":18892}')
s = read("studio.js").replace(src.name, dst.name)


def edit(old, new):
    global s
    if s.count(old) != 1:
        raise ValueError(old)
    s = s.replace(old, new)


key = "function fold90(silk,panels){"
edit(
    key,
    Path(__file__).with_name("tension91.js").read_text(encoding="utf8")
    + "\n"
    + key
    + "\n const tension=tension91(silk,panels);",
)
edit("  turnLining();", "  tension();\n  turnLining();")
edit(
    "for(let r=0;r<=40;r++)for(let c=11;c<W;c++){",
    "for(let r=0;r<=40;r++)for(let c=10;c<W;c++){",
)

edit("  let climbing=false;", "  let climbing=false,forging=false;")
edit(
    "   if(!climbing)return;",
    """   forging=view.clip?.name==='chr_craft_forge';
   if(forging){
    // Turn from the wrist plane into the simulated hanging direction.
    // Integrate the tangent by material depth, without extending the hem.
    cloth.drop(climbPull).applyMatrix3(rotation).normalize();
    climbSide.set(0,-cos,-sin);
    climbAcross.set(0,-sin,cos);
    // A flared support in moving pelvis coordinates deflects the
    // hanging path before it reaches the skirt. Only the inward
    // component of the tangent is constrained.
    const sk=liner.mesh.skeleton,h=sk.bones.findIndex(b=>b.name==='Hips');
    const hip=new T.Matrix4().multiplyMatrices(sk.bones[h].matrixWorld,sk.boneInverses[h]);
    const local=hip.clone().invert().multiply(s.frame);
    const back=local.clone().invert(),point=new V(),normal=new V();
    const tangent=new V();
    for(let j=1;j<climbPath.length;j++){
     const depth=(j-.5)*.01;
     tangent.copy(climbSide).lerp(climbPull,S(0,.14,depth)).normalize();
     point.copy(climbPath[j-1]);
     point.x+=side*.405;
     point.y+=1.323;
     point.applyMatrix4(local);
     const radius=Math.hypot(point.x,point.z);
     normal.set(point.x,0,point.z).transformDirection(back);
     const clearance=.205+.068*S(.74,1.03,1.77-point.y);
     const support=S(0,.12,depth)*S(.0,.08,clearance+.04-radius);
     const outward=Math.min(.62,.22+Math.max(0,clearance-radius)*5);
     tangent.addScaledVector(normal,support*Math.max(0,outward-tangent.dot(normal))).normalize();
     climbPath[j].copy(climbPath[j-1]).addScaledVector(tangent,.01);
    }
    return;
   }
   if(!climbing)return;""",
)
edit(
    "   climbPoint.x+=side",
    """   if(forging){
    climbPoint.x+=side*(.405-.0045*(56-c));
    climbPoint.y+=1.323;
    climbPoint.addScaledVector(climbSide,1.323-y-d).addScaledVector(climbAcross,z);
    out.lerp(climbPoint.applyMatrix4(rel),blend);
    return;
   }
   climbPoint.x+=side""",
)
edit("if(climbing)return climbingEdge", "if(climbing||forging)return climbingEdge")
edit(
    "['climb_idle','climb_move'].includes(startup)",
    "['climb_idle','climb_move','craft_forge'].includes(startup)",
)
edit("const pressure=.028*S", "const pressure=forge?0:.028*S")
edit("function fold90(silk,panels){", "function fold90(silk,panels,forge){")
edit("function sleeveBend89(silk){", "function sleeveBend89(silk,forge){")
edit("const finish=fold90(silk,panels);", "const finish=fold90(silk,panels,forge);")
edit("  let bend89;", "  let bend89,forge91;")
edit(
    "   if(climbing){\n    bend89",
    """   if(forging){
    forge91??=sleeveBend89(silk,true);
    forge91();
   }else if(climbing){
    bend89""",
)
edit("axis.multiplyScalar(.027*S", "axis.multiplyScalar(forge?0:.027*S")

edit(
    " function write({p,base,refs,position}){",
    """ // Carry the lining through the turn at the hammer stroke. Determine
 // the inward side from the cut, never from the current fold.
 const inward=new Map();
 const normal=new V(),offset=new V();
 if(forge)panels.forEach((panel,f)=>{
  const rest=silk[f].source.attributes.position;
  const at=i=>new V().fromBufferAttribute(rest,i);
  const i=25*W+36;
  const n=at(i+1).sub(at(i-1)).cross(at(i+W).sub(at(i-W)));
  const sign=Math.sign(n.dot(at(i+N).sub(at(i))));
  if(!sign)throw Error('Missing lining orientation');
  inward.set(panel,sign);
 });
 function write(panel){
  const {p,base,refs,position}=panel;""",
)
edit(
    "    }else u.copy(v);\n    if(!u.lengthSq())continue;",
    """    }else if(forge&&k>=N&&r>0){
     u.fromBufferAttribute(position,k).applyMatrix4(refs[k].m);
     offset.subVectors(u,base[i]);
     const thickness=offset.length();
     normal.subVectors(p[i+1],p[i-1]).cross(a.subVectors(p[i+W],p[i-W]));
     if(normal.lengthSq()>1e-16){
      normal.setLength(thickness*inward.get(panel));
      const w=S(10,16,c)*(1-S(47,52,c))*S(0,4,r);
      offset.lerp(normal,w).setLength(thickness);
     }
     u.subVectors(p[i],u).add(offset);
    }else u.copy(v);
    if(!u.lengthSq())continue;""",
)
write("studio.js", s)
