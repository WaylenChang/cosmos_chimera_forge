"""Stage or audit a cut-aware sleeve trial on the live 105 player."""

import hashlib
import shutil
import subprocess
import sys
import wasm97
import verify_silk91 as audit

src = audit.ROOT / "rain82perf105"
version = (
    114
    if "--swing" in sys.argv
    else 113
    if "--free" in sys.argv
    else 112
    if "--arc" in sys.argv
    else 111
    if "--smooth" in sys.argv
    else 110
)
dst = audit.ROOT / f"rain82silk{version}"
archive = audit.ROOT / "rain82silk92"


def build():
    data = (src / "studio.js").read_bytes()
    if (
        hashlib.sha256(data).hexdigest()
        != "ba74380e703834f28aea0e003c21b5fcc6fa2a95e483837c785d33e2be74acca"
    ):
        raise ValueError("Unexpected control")
    player = data.decode()
    old = player[
        player.index("   // Fan the compressed elbow") : player.index(
            "  }\n }\n const arc=new Float64Array",
            player.index("   // Fan the compressed elbow"),
        )
    ]
    new = """   // A shallow sinusoidal bow consumes about pi^2 A^2 / (4 chord)
   // of slack. Share its amplitude so the sewn faces move together.
   const length=cut[r][hi-lo];
   const chord=.5*(l[start+lo].distanceTo(l[start+hi])+h[start+lo].distanceTo(h[start+hi]));
   const slack=Math.max(0,length-chord);
   const bow=Math.min(.035,2*Math.sqrt(slack*length)/Math.PI);
   for(let c=lo+1;c<hi;c++){
    const t=cut[r][c-lo]/length;
    const mix=.95*S(0,.32,t)*(1-S(.68,1,t));
    for(const {p} of panels){
     d.lerpVectors(p[start+lo],p[start+hi],t);
     d.addScaledVector(outward,bow*Math.sin(Math.PI*t));
     p[start+c].lerp(d,mix);
    }
   }
"""
    if version == 111:
        # Filter in material space. A hard transition from slack to taut
        # on adjacent rows creates a crease across the grain.
        new = (
            new[: new.index("   // A shallow")]
            + """   const length=cut[r][hi-lo];
   const chord=.5*(l[start+lo].distanceTo(l[start+hi])+h[start+lo].distanceTo(h[start+hi]));
   bows[r]=.035*S(-.12,.14,(length-chord)/length);
  }
  for(let r=0;r<=40;r++){
   const start=r*W,length=cut[r][hi-lo];
   let sum=0;
   for(let k=-6;k<=6;k++)sum+=(7-Math.abs(k))*bows[Math.max(0,Math.min(40,r+k))];
   const bow=sum/49;
"""
            + new[new.index("   for(let c=lo+1;") :]
        )
        player = player.replace(
            " function hammer(){",
            " const bows=new Float64Array(41);\n function hammer(){",
        )
    if version >= 113:
        snippet = (wasm97.HERE / "freeHem113.js").read_text(encoding="utf8")
        for before, after in [
            (
                "function sleeveBend89(silk,forge){",
                snippet + "\nfunction sleeveBend89(silk,forge,free=false){",
            ),
            (
                "   for(let pass=0;pass<8;pass++){",
                "   if(free)return;\n   for(let pass=0;pass<8;pass++){",
            ),
            (
                " const finish=fold90(silk,panels,forge);",
                " if(free)return freeHem113(silk,panels);\n const finish=fold90(silk,panels,forge);",
            ),
            ("let bend89,forge91;", "let bend89,forge91,hem113;"),
            (
                "    bend89();\n   }",
                "    bend89();\n   }else if(view.clip){\n    hem113??=sleeveBend89(silk,false,true);\n    hem113();\n   }",
            ),
        ]:
            if player.count(before) != 1:
                raise ValueError(before)
            player = player.replace(before, after)
    if version == 114:
        player = player.replace(
            "function freeHem113(",
            (wasm97.HERE / "swing114.js").read_text(encoding="utf8")
            + "\nfunction freeHem113(",
        )
        player = player.replace(
            "if(free)return freeHem113(silk,panels);",
            "if(free){const redistribute=freeHem113(silk,panels),swing=swing114(panels);return cloth=>{redistribute();swing(cloth)}}",
        ).replace("    hem113();", "    hem113(cloth);")
    if version >= 112:
        new = (
            old
            + """
   // Re-space material stations along the deformed fold, retaining
   // both moving ends, the curve and the width of the facing.
   for(const {p} of panels){
    for(let j=0;j<=hi-lo;j++){
     curve[j].copy(p[start+lo+j]);
     if(j)arc[j]=arc[j-1]+curve[j].distanceTo(curve[j-1]);
    }
    const span=arc[hi-lo],length=cut[r][hi-lo];
    for(let j=1,k=1;j<hi-lo;j++){
     const goal=cut[r][j]*span/length;
     while(k<hi-lo&&goal>arc[k])k++;
     const t=(goal-arc[k-1])/Math.max(1e-10,arc[k]-arc[k-1]);
     p[start+lo+j].lerp(d.lerpVectors(curve[k-1],curve[k],t),.65);
    }
   }
"""
        )
    dst.mkdir(exist_ok=True)
    for f in [*src.glob("*.glb"), archive / "contact.js", archive / "probe.js"]:
        if not (dst / f.name).exists():
            shutil.copyfile(f, dst / f.name)
        if f.read_bytes() != (dst / f.name).read_bytes():
            raise ValueError(f)
    runner = (
        (src / "verify.cjs")
        .read_text()
        .replace("18906/", f"{18801 + version}/")
        .replace("18892/", "18906/")
        .replace("rain82silk91", "rain82perf105")
        .replace("BASE91", "BASE105")
    )
    (dst / "verify.cjs").write_text(runner, encoding="utf8")
    scanner = wasm97.HERE / "screen110.js"
    shutil.copyfile(scanner, dst / scanner.name)
    (dst / "screen.cjs").write_text(
        runner.replace("'probe.js'", "'screen110.js'"), encoding="utf8"
    )
    (dst / "studio.js").write_bytes(
        player.replace(old, new).replace(src.name, dst.name).encode()
    )
    (dst / "stage.json").write_text('{"port":%d}' % (18801 + version))
    subprocess.run(["node", "--check", dst / "studio.js"], check=True)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = dst
        wasm97.serve()
    elif "--audit" in sys.argv:
        if version >= 113:
            for script in ["audit113.py", "review113.py"]:
                subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        wasm97.HERE / script,
                        *(["--swing"] if version == 114 else []),
                    ],
                    check=True,
                )
            sys.exit()
        audit.compare("check", free_hem=True, room=dst, control=src)
        audit.contacts("check", room=dst, control=src)
        subprocess.run(
            [
                sys.executable,
                "-B",
                wasm97.HERE / "review_silk91.py",
                "--study",
                str(version),
            ],
            check=True,
        )
    else:
        build()
