"""Compile an isolated cloth player from the immutable 155 room."""

import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from resume_amemori import ROOT, GLB
import wasm97

src, dst = ROOT / "rain82drape155", ROOT / "rain82cloth156"
here = Path(__file__).parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build():
    if (
        digest(src / "studio.js")
        != "06098ef696cbd46cc26c7ab47f05ab9cc9acf3aa899922f38bf915fe25c25fd1"
        or digest(src / "amemori_sumiha.glb") != GLB
    ):
        raise ValueError("155 source drift")
    # All spans refer to the pinned player, including its shared room controls.
    lines = [""] + (src / "studio.js").read_text(encoding="utf8").split("\n")

    def cut(lo, hi, replacement=""):
        lines[lo : hi + 1] = [replacement] + [""] * (hi - lo)

    def sub(i, a, b):
        if lines[i].count(a) != 1:
            raise ValueError((i, lines[i], a))
        lines[i] = lines[i].replace(a, b)

    cut(1303, 2060, (here / "cloth156.js").read_text(encoding="utf8"))
    lines[2061] = "function sleeveMaterial(silk,panels,view){"
    cut(2063, 2064, " const startRow=7,R=(40-startRow)/3;")
    cut(2112, 2120)
    lines[2146] = ""
    sub(
        2136,
        "across.crossVectors(along,fore).normalize();",
        """across.crossVectors(along,fore);
  if(across.lengthSq()<1e-10){
   across.set(0,0,1).transformDirection(joints[0].bone.matrixWorld);
   across.addScaledVector(along,-along.dot(across));
   if(across.lengthSq()<1e-10)across.set(0,1,0).cross(along);
  }
  across.normalize();""",
    )
    sub(2179, "mining&&", "")
    for i in range(2199, 2450):
        lines[i] = (
            lines[i]
            .replace("if(mining)for", "for")
            .replace("mining?rest.map", "rest.map")
            .replace("())):null;", "()));")
        )
    cut(2261, 2307, " function surface154(){\n  for(let c=0;c<W;c++){")
    sub(2341, ".lerp(gravity154,.24*smooth26(3,17,r))", "")
    lines[2351] = ""

    lines[2497] = " // Use the sewn landmarks for both walls."
    lines[2521] = "   {"
    lines[2541] = ""
    # Use the same turned hem, woven warp and bound return in every pose.
    sub(2433, ".004*", ".009*")
    for i in [2591, 2594, 2595, 2596]:
        lines[i] = lines[i].split(")", 1)[1]
    cut(
        2633,
        2668,
        """  solveFabric({steps,h,reset,fixed,free,links,drag,
   support:t=>{if(!reset)pose(t)},
   air:(q,out)=>out.copy(flow[q.c]).multiplyScalar(1-.28*q.r/R),
   constrain(pass){
    if(pass<5){
     if(pass%2)for(let i=folds.length-1;i>=0;i--)unroll(folds[i]);
     else for(const fold of folds)unroll(fold);
    }
    returnEdge();bend152();release152();hang152();arc153(pass);
    if(pass===3||pass===5)for(const link of links)if(link.gain>=.44)spanContact(link);
    for(const q of free)clear(q.x,q.f,q.i,.005);
   }
  });""",
    )
    lines[2583] += " const paths=sleevePaths(rest,draw154,clear);"
    lines[2670] = "  surface154();paths();"
    cut(
        2685,
        2692,
        """    const lining=i+N;
    const original=silk[f].source.attributes.position;
    const gap=u.fromBufferAttribute(original,i).distanceTo(air.fromBufferAttribute(original,lining));
    // Remove skin-blend compression in world metres. Loft is included
    // in the source once and the outer material path stays unchanged.
    u.fromBufferAttribute(position,lining).applyMatrix4(refs[lining].m);
    air.fromBufferAttribute(position,i).applyMatrix4(refs[i].m);
    u.sub(air);
    if(u.lengthSq()<1e-14)u.fromBufferAttribute(original,lining).sub(air.fromBufferAttribute(original,i)).transformDirection(refs[i].m);
    u.setLength(gap+loft156(r,c)).add(d);
    for(const j of [i,lining]){
     const world=air.fromBufferAttribute(position,j).applyMatrix4(refs[j].m);
     wind.subVectors(j===i?d:u,world).applyMatrix3(refs[j].inv);
     position.setXYZ(j,position.getX(j)+wind.x,position.getY(j)+wind.y,position.getZ(j)+wind.z);
    }""",
    )
    cut(
        3028,
        3040,
        """function loft156(r,c){
 return .0011*smooth26(4,14,c)*smooth26(5,14,r)*smooth26(0,4,40-r)*(.55+.45*smooth26(44,55,c));
}""",
    )
    lines[5925] = ""
    lines[2469] = ""
    cut(2675, 2684, "    d.copy(draw154[f][i]);")
    cut(2699, 2785, "function sleevePanels(silk,view){")
    cut(2788, 2797)
    cut(2829, 2840)
    cut(2844, 2864, " return sleeveMaterial(silk,panels,view);\n}")
    cut(2925, 2959)
    cut(3058, 3060, "  return {side,sign,strap:bob85(53,.004),load:new V()};")
    cut(3078, 3091)
    cut(3220, 3225)
    cut(3100, 3163, "  skirts:waistPanels()")
    lines[7084] = "  const finish=view.cloth86.skirts(targets,view.cloth86.elapsed);"
    lines[7154] += "finish?.();"
    # No second motion history after collision response.
    cut(2981, 3025)
    sub(3064, "follow:follow150(),", "")
    for i in [7203, 7237, 7341]:
        lines[i] = ""
    sub(8000, "||view.clip?.name==='chr_mine_pick'", "")
    sub(
        3380,
        "state.clip===view.clip&&dt>=0&&dt<=.16?dt:-1",
        "view.transition&&state.clip!==view.clip?1/30:state.clip===view.clip&&dt>=0&&dt<=.16?dt:-1",
    )

    sub(5239, "let skirtSupport125,early125,gesture127; ", "")
    cut(5639, 5641, "    strip.geometry=axial;")
    cut(5698, 5873)
    lines[5875] = "  let solve;"
    cut(5878, 5884, "   if(!silk[0].mesh.visible){solve=null;return}")
    lines[5888] = "    if(Math.floor(i%sheet/stride)>=10)continue;"
    cut(5910, 5923, "   solve??=sleevePanels(silk,view);\n   solve(dt);")
    cut(5965, 6057)
    lines[6059] = ""
    lines[6097] = ""
    cut(6138, 6144)
    lines[6147] = (
        "  if(finalBand86)finalBand86(dt,press56);else press56?.()},step(dt){for(const update of updates)update(dt)},"
    )
    cut(6828, 6829)
    lines[6831] = ""
    cut(6856, 6863, "  const meta=await get('original.json').then(r=>r.json());")
    cut(6865, 6873)
    cut(6890, 6908)
    lines[6950] = " return {name,sync};"
    cut(6953, 7010)
    sub(
        7049,
        "m.geometry=geo;",
        "m.geometry=geo;geo.userData.cut156=source.attributes.position;",
    )
    lines[7077] = ""
    lines[7081] = "   t.reset95=true;"
    lines[7085] = ""
    cut(7108, 7109)
    sub(7134, "running?.028:", "")
    player = "\n".join(s for s in lines if s.strip())
    for token in (
        "prepareClimb(",
        "sleeveCycle47.has",
        "sleeveCycle47.apply",
        "tip155(",
        "if(mining)",
        "walk141(",
        "hanging132(",
    ):
        if token in player:
            raise ValueError(token)
    dst.mkdir(exist_ok=True)
    for f in src.glob("*.glb"):
        target = dst / f.name
        if not target.exists():
            shutil.copyfile(f, target)
        if digest(target) != digest(f):
            raise ValueError(target)
    subprocess.run(["node", "--check"], input=player.encode(), check=True)
    (dst / "studio.js").write_bytes(player.encode())
    (dst / "stage.json").write_text('{"port":18957}')
    verify = (
        (src / "verify.cjs")
        .read_text()
        .replace("18956/", "18957/")
        .replace("18955/", "18956/")
        .replace("BASE154", "BASE155")
        .replace("rain82drape154", "rain82drape155")
    )
    scan = (
        verify[: verify.index(" const result=await ev(fs.readFileSync")]
        + """
 const probe=fs.readFileSync('screen156.js','utf8');
 const count=await ev('asset.actualClips.size');
 const rows=[];
 const dense=process.env.CONTINUOUS==='1',step=dense?1:4;
 for(let i=0;i<count;i+=step){
  const result=await ev('('+probe+')(['+i+','+(i+step)+','+dense+'])');
  rows.push(...result);
  const progress=rows.length+'/'+count+' '+rows.at(-1).name;
  console.log(progress);
  fs.appendFileSync(process.env.OUT+'/clips.jsonl',JSON.stringify(result)+'\\n');
  fs.appendFileSync(process.env.OUT+'/progress.log',new Date().toISOString()+' '+progress+'\\n');
 }
 fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(rows));
 if(rows.length!==count)throw Error('Incomplete sample');
"""
        + verify[verify.index(" }\n }finally") :]
    )
    (dst / "screen.cjs").write_text(scan)
    shutil.copyfile(here / "screen156.js", dst / "screen156.js")
    (dst / "verify.cjs").write_text(verify)
    for name in ["mineHold.js", "mineJoin.js", "sleeve.js", "quick.js"]:
        shutil.copyfile(src / name, dst / name)
    print(dst, digest(dst / "studio.js"))


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = dst
        wasm97.serve()
    else:
        build()
