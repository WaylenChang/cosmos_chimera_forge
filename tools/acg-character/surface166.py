"""Record material, real arm triangles and world-space lining in one run."""
import mountedStudies as mounted_studies

from cloth166 import room as previous
import os
import sys
import subprocess

if len(sys.argv) > 2 and sys.argv[2] == "167":
    from cloth167 import room
elif len(sys.argv) > 2 and sys.argv[2] == "170":
    from cloth170 import room
elif len(sys.argv) > 2 and sys.argv[2] == "171":
    from cloth171 import room
elif len(sys.argv) > 2 and sys.argv[2] == "172":
    from cloth172 import room
elif len(sys.argv) > 2 and sys.argv[2] == "173":
    from cloth173 import room
elif len(sys.argv) > 2 and sys.argv[2] == "174":
    from cloth174 import room
elif len(sys.argv) > 2 and sys.argv[2] == "175":
    from cloth175 import room
elif len(sys.argv) > 2 and sys.argv[2] == "176":
    from cloth176 import room
elif len(sys.argv) > 2 and sys.argv[2] == "177":
    from cloth177 import room
elif len(sys.argv) > 2 and sys.argv[2] == "178":
    from cloth178 import room
elif len(sys.argv) > 2 and sys.argv[2] == "179":
    from cloth179 import room
elif len(sys.argv) > 2 and sys.argv[2] == "180":
    from cloth180 import room
elif len(sys.argv) > 2 and sys.argv[2] == "181":
    from cloth181 import room
elif len(sys.argv) > 2 and sys.argv[2] == "182":
    from cloth182 import room
elif len(sys.argv) > 2 and sys.argv[2] == "183":
    from cloth183 import room
elif len(sys.argv) > 2 and sys.argv[2] == "185":
    from cloth185 import room
elif len(sys.argv) > 2 and sys.argv[2] == "186":
    from cloth186 import room
elif len(sys.argv) > 2 and sys.argv[2] == "197":
    from cloth197 import room
elif len(sys.argv) > 2 and sys.argv[2] == "199":
    from cloth199 import room
elif len(sys.argv) > 2 and sys.argv[2] == "200":
    from cloth200 import room
elif len(sys.argv) > 2 and sys.argv[2] == "201":
    from cloth201 import room
elif len(sys.argv) > 2 and sys.argv[2] == "202":
    from cloth202 import room
elif len(sys.argv) > 2 and sys.argv[2] == "203":
    from cloth203 import room
elif len(sys.argv) > 2 and sys.argv[2] == "204":
    from cloth204 import room
elif len(sys.argv) > 2 and sys.argv[2] == "205":
    from cloth205 import room
elif len(sys.argv) > 2 and sys.argv[2] == "206":
    from cloth206 import room
elif len(sys.argv) > 2 and sys.argv[2] == "207":
    from cloth207 import room
elif len(sys.argv) > 2 and sys.argv[2] == "208":
    from cloth208 import room
elif len(sys.argv) > 2 and sys.argv[2] == "209":
    from cloth209 import room
elif len(sys.argv) > 2 and sys.argv[2] == "210":
    from cloth210 import room
elif len(sys.argv) > 2 and sys.argv[2] == "211":
    from cloth211 import room
elif len(sys.argv) > 2 and sys.argv[2] == "212":
    from cloth212 import room
elif len(sys.argv) > 2 and sys.argv[2] == "213":
    from cloth213 import room
elif len(sys.argv) > 2 and sys.argv[2] == "214":
    from cloth214 import room
elif len(sys.argv) > 2 and sys.argv[2] == "215":
    from cloth215 import room
elif len(sys.argv) > 2 and sys.argv[2] == "217":
    from cloth217 import room
elif len(sys.argv) > 2 and sys.argv[2] == "223":
    from cloth223 import room
elif len(sys.argv) > 2 and sys.argv[2] == "227":
    from cloth227 import room
elif len(sys.argv) > 2 and sys.argv[2] == "231":
    from cloth231 import room
elif len(sys.argv) > 2 and sys.argv[2] == "237":
    from cloth237 import room
elif len(sys.argv) > 2 and sys.argv[2] == "238":
    from cloth238 import room
elif len(sys.argv) > 2 and sys.argv[2] == "240":
    from cloth240 import room
elif len(sys.argv) > 2 and sys.argv[2] == "242":
    from cloth242 import room
elif len(sys.argv) > 2 and sys.argv[2] in mounted_studies.controls:
    room,_=mounted_studies.rooms(sys.argv[2])
elif len(sys.argv) > 2 and sys.argv[2] == "196":
    from cloth196 import room
elif len(sys.argv) > 2 and sys.argv[2] == "195":
    from cloth195 import room
elif len(sys.argv) > 2 and sys.argv[2] == "194":
    from cloth194 import room
elif len(sys.argv) > 2 and sys.argv[2] == "193":
    from cloth193 import room
elif len(sys.argv) > 2 and sys.argv[2] == "192":
    from cloth192 import room
elif len(sys.argv) > 2 and sys.argv[2] == "191":
    from cloth191 import room
elif len(sys.argv) > 2 and sys.argv[2] == "190":
    from cloth190 import room
elif len(sys.argv) > 2 and sys.argv[2] == "189":
    from cloth189 import room
elif len(sys.argv) > 2 and sys.argv[2] == "188":
    from cloth188 import room
elif len(sys.argv) > 2 and sys.argv[2] == "187":
    from cloth187 import room
else:
    room = previous
probe = (room / "quick.js").read_text()
poses = (room / "poses.js").read_text()
survey = (room / "survey.js").read_text()
camera = poses[
    poses.index("  function shot") : poses.index(" const results=[],pictures=")
]
body = survey[survey.index(" const body=") : survey.index(" const box=")].replace(
    " const contacts=(()=>{", ""
)
probe = probe.replace(
    " for(const [id,c]",
    body
    + """
 const M=THREE.Matrix4,role=asset.model.userData.rainProfile;
 const panels=v.fabric26.parts.filter(q=>q.binding);
 const meshIds=panels.map(q=>[q.geo,q.binding].map(g=>Array.from(g.index.array)));
 const captureGeometry=()=>({
  upper:['Right','Left'].map(side=>Array.from(arms.keys()).filter(i=>arm(i)===side+'UpperArm')),
  source:panels.map(q=>Array.from(q.source.attributes.position.array)),
  body:Array.from(arms.keys(),i=>[i,...body.boneTransform(i,new V().fromBufferAttribute(attr.position,i)).applyMatrix4(body.matrixWorld).toArray()]),
  panels:panels.map(q=>{
   const m=q.mesh,p=m.geometry.attributes.position;
   return {side:q.key,points:Array.from({length:p.count},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).toArray())};
  }),
  pictures:[shot('sleeves'),shot('world',1.57),shot('world',3.14)]
 });
"""
    + camera
    + " for(const [id,c]",
)
probe = (
    probe.replace(
        "material:window.material165",
        "material:window.material165,...captureGeometry()",
    )
    .replace("return {summary:results.map", "return {tri,meshIds,summary:results.map")
    .replace("0,1,2,5,21", "0,1,2,5,21,22,23")
)
if "return {tri,meshIds" not in probe:
    raise ValueError("Probe drift")
(room / "surface.js").write_text(probe)
(room / "surface.cjs").write_text(
    (room / "verify.cjs").read_text().replace("'quick.js'", "'surface.js'")
)
subprocess.run(["node", "--check", room / "surface.js"], check=True)
if __name__ == "__main__" and len(sys.argv) > 1:
    subprocess.run(
        ["node", "surface.cjs", "detail"],
        cwd=room,
        env={**os.environ, "FAST": "1", "OUT": sys.argv[1]},
        check=True,
    )
