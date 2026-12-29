"""Run the actual fine-grid code on recorded solver inputs. No viewer changes."""

from cloth161 import room, here
import subprocess
import sys


def replay(
    folder, check, inputs=room / "material" / "result.json", driver="replay161.cjs"
):
    program = build_replay(folder, driver)
    subprocess.run(
        [
            "node",
            "-",
            inputs,
            "check" if check else "sample",
        ],
        input=program.encode(),
        check=True,
    )


def build_replay(folder, driver):
    """Use one extractor for the browser and Node replay runners."""
    code = (folder / "studio.js").read_text(encoding="utf8")

    def section(a, b):
        start = code.index(a)
        return code[start : code.index(b, start)]

    body = section("function sleevePaths", "// Restore grain length") + section(
        "function weave158", "function sleeveMaterial("
    )
    body += """function update(frame){
 const {side}=frame,W=57,N=W*41;
 const vec=x=>new V().fromArray(x);
 const list=flat=>Array.from({length:N},(_,i)=>new V().fromArray(flat,3*i));
 const rest=frame.rest.map(list),draw154=frame.pre.map(list);
 const panels=frame.refs.map(array=>({refs:Array.from({length:N},(_,i)=>({m:{elements:array.slice(i*12,i*12+12)}}))}));
 const joints=frame.joints.map(p=>({at:vec(p)}));
 const along=vec(frame.along),fore=vec(frame.fore),across=vec(frame.across),inside=new V();
 const segments=[0,1].map(i=>{
  const origin=joints[i].at,axis=new V().subVectors(joints[i+1].at,origin);
  return {origin,axis,i,inv:1/axis.lengthSq()};
 });
"""
    if " function support172()" in code:
        body += """
 const capture=frame.sample,u=new V(),offset=side==='Right'?0:2;
 const silk=capture.source.slice(offset,offset+2).map(a=>({source:{attributes:{position:new THREE.BufferAttribute(Float64Array.from(a),3)}}}));
 const ids172=capture.upper[offset/2],points=new Map(capture.body.map(([i,...xyz])=>[i,xyz]));
 const attr172={position:{getX:i=>points.get(i)[0],getY:i=>points.get(i)[1],getZ:i=>points.get(i)[2]}};
 const body172={matrixWorld:new THREE.Matrix4(),boneTransform:(i,v)=>v};
"""
        body += section(" const du171=", " const fixed=[],free=[],links=[];")
        body += section("function loft156(", "function cloth86(")
        if " function resolve196(" in code:
            body = section("function armContact196(", "function sleevePaths(") + body
            body += """
 const contact196=armContact196(THREE,tri.filter(x=>x.label.startsWith(side)).map(x=>x.t),
  meshIds.slice(offset,offset+2),(i,v)=>v.fromArray(points.get(i)),side);
"""
        body += section(" const bins172=", " const planes162=")
    body += section(
        " const planes162="
        if " const planes162=" in code
        else " const normal=new V(),bias=new V();",
        " function bridge(x,f,i)",
    )
    if " const hinge163=" in code:
        body += section(" let ready=false; const ", " const bend164=")
        body += " const axis164=vec(frame.axis);"
        body += section(" const hinge163=", " function trace163(")
        if ' const prior215=' in code:
            body += """if(frame.prior215){
 seed215=true;
 copy185(prior215,frame.prior215.map(list));
}
"""
        body += section(
            '  trace163("particles",raw154);', 'trace163("final");'
        ).replace('trace163("particles",raw154);', "")
        body = body.replace(
            "const axis164=vec(frame.axis);",
            "const axis164=vec(frame.axis); const trace163=()=>{};",
        )
        body += "return {rest,draw154};}" + chr(10)
    else:
        body += section(" let ready=false; const ", " function advance(dt){")
        body += section(
            "  routed162=false;surface154();"
            if " const planes162=" in code
            else "  surface154();",
            "  for(const [f,{position,refs,base}]",
        ).replace("surface154();", "")
        body += "return {rest,draw154};\n}\n"
    program = (here / driver).read_text().replace("// INSERT", body)
    if " function support172()" in code:
        if "update(state)" not in program:
            raise ValueError("This version requires the captured arm surface driver")
        program = program.replace("update(state)", "update({...state,sample})")
    return program


if __name__ == "__main__":
    replay(room / "modes" if "--check" in sys.argv else room, "--check" in sys.argv)
