"""Test bidirectional material constraints on the pinned 161 player."""

import sys
import subprocess
import shutil
from cloth161 import room as base, here, digest, ROOT, wasm97
from replay161 import replay

room = ROOT / "rain82cloth162"


def stage():
    if (
        digest(base / "studio.js")
        != "6bd9150be91e7f99a23b14e50955b61c3377c5e51c2132e43afdb158b906b947"
    ):
        raise ValueError("161 drift")
    code = (base / "studio.js").read_text(encoding="utf8")
    a = code.index(" // Distribute strain across")
    b = code.index(" return (balance=false)=>", a)
    code = code[:a] + (here / "tension162.js").read_text() + code[b:]

    def change(a, b):
        nonlocal code
        if code.count(a) != 1:
            raise ValueError(a)
        code = code.replace(a, b)

    change(
        "k<8;k++){weave(true);if(k%2)paths()",
        "k<18;k++){weave(true);if(k%3===2)paths()",
    )
    change(
        "tension161();soften160();contact();return",
        "tension161();pressureStep162();soften160();contact();return",
    )
    change(
        " const normal=new V(),bias=new V();",
        """
 const planes162=rest.map(face=>face.map(()=>new V()));
 const contact162=new V();
 let routed162=false;
 const normal=new V(),bias=new V();""",
    )
    change(
        " function clear(x,f,i,pad){",
        """ function clear(x,f,i,pad){
  if(routed162){
   const plane=planes162[f][i];
   const gap=contact162.subVectors(x,joints[1].at).dot(plane);
   if(gap<plane.bound)x.addScaledVector(plane,plane.bound-gap);
  }""",
    )
    change(
        "face[i].lerp(point161,1-released);",
        """face[i].lerp(point161,1-released);
     // Retain the contact half-space along the outside of a flexed elbow.
     const plane=planes162[f][i].subVectors(face[i],joints[1].at);
     const radius0=plane.length();
     plane.divideScalar(Math.max(1e-9,radius0));
     const outside=Math.min(plane.dot(along),-plane.dot(fore));
     plane.bound=.032-.22*(1-smooth26(1.3,1.9,bend)*smooth26(-.16,.24,outside)*(1-smooth26(.056,.085,radius0)));""",
    )
    change(
        "surface154();wrap161();weave();",
        "routed162=false;surface154();wrap161();routed162=true;weave();",
    )
    change(
        "if(distanceIn>0){",
        """if(distanceIn<-.0001){
      // Pay the outside turning arc from the available material along the arm.
      const rho=-distanceIn,arc=rho*bend;
      const offset=station+mid161.dot(forward161)+arc*.5;
      const angle=Math.max(0,Math.min(bend,offset/rho));
      high160.copy(along).applyAxisAngle(across,angle);
      axis160.crossVectors(high160,across);
      root160.copy(joints[1].at).addScaledVector(high160,offset-rho*angle)
        .addScaledVector(axis160,rho).addScaledVector(across,mid161.dot(across));
      point161.lerp(root160,(1-smooth26(.06,.13,rho))*smooth26(.003,.028,rho));
     }
     if(distanceIn>0){""",
    )
    subprocess.run(["node", "--check"], input=code.encode(), check=True)
    room.mkdir(exist_ok=True)
    for f in [
        *base.glob("*.glb"),
        *(
            base / f
            for f in (
                "mineHold.js",
                "mineJoin.js",
                "sleeve.js",
                "quick.js",
                "screen156.js",
                "survey.js",
                "poses.js",
            )
        ),
    ]:
        dest = room / f.name
        if not dest.exists():
            shutil.copyfile(f, dest)
        if digest(dest) != digest(f):
            raise ValueError(dest)
    for f in ("verify.cjs", "screen.cjs", "survey.cjs", "poses.cjs"):
        (room / f).write_text((base / f).read_text().replace("18962/", "18963/"))
    (room / "stage.json").write_text('{"port":18963}')
    (room / "studio.js").write_bytes(code.encode())
    print(digest(room / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
        replay(room, False)
