"""Mounted fixed-step probes. Consecutive switches use the original dropdown handler."""

import base64
import json
import sys
import time
from measure328 import run, read
from views426 import VIEWS
import stage427

FREE = [["run", 34], ["walk", 34], ["climb_move", 34], ["atk_axe_1h_dash", 30]]
SWITCH = [
    ["walk", 16],
    ["run", 19],
    ["walk", 12],
    ["run", 3],
    ["walk", 14],
    ["run", 26],
    ["walk", 36],
]
SAMPLE = """
  const s=snapshots.at(-1), V=THREE.Vector3;
  function point(m,i){
   return m.boneTransform(i,new V().fromBufferAttribute(m.geometry.attributes.position,i)).applyMatrix4(m.matrixWorld);
  }
  const wp=b=>new V().setFromMatrixPosition(v.bones.get(b).matrixWorld);
  s.actor=v.clone.uuid;s.mix=v.gait427?.weight;s.history=v.fabric26.clip?.name;
  s.tick=fixed.stats.steps;
  s.joints=['Left','Right'].map(side=>['UpperArm','LowerArm','Hand'].map(b=>wp(side+b).toArray()));
  s.hips=wp('Hips').toArray();
  s.panels=[];
  for(const p of v.fabric26.parts){
   const m=p.mesh;
   if(!m.visible||m.geometry.attributes.position.count!==4674)continue;
   const grid=[];
   let gap=0;
   for(let r=0;r<=40;r++){
    const pts=[0,20,36,44,51,52,54,56,2337+56].map(c=>point(m,r*57+c).toArray());
    grid.push(pts);
    if(p.lip&&r<40)for(let h=0;h<5;h++){
     const ref=point(m,57*r+52).lerp(point(m,57*r+109),h/5);
     gap=Math.max(gap,ref.distanceTo(point(p.lip,p.tapeIndex(r,0,h))));
    }
   }
   s.panels.push({name:m.name,side:p.key,grid,gap,trim:p.lip?.name,groups:m.geometry.groups.length});
  }
  if(s.panels.length!==4)throw Error('Incomplete sleeves');
  if(!snapshots[0].cut){
   const a=v.fabric26.parts.filter(q=>q.mesh.visible&&q.mesh.geometry.attributes.position.count===4674);
   s.cut=a.map(p=>Array.from({length:41},(_,r)=>new V().fromBufferAttribute(p.source.attributes.position,r*57+56).toArray()));
  }
"""


def capture(stage, switch=False, pics=True, all_frames=False):
    plan = SWITCH if switch else FREE

    def edit(code, probe, out):
        src = (
            probe[: probe.index(" const plan=")]
            + " const plan="
            + json.dumps(plan)
            + ";\n"
            + probe[probe.index(" const snapshots=") :]
        )
        marker = " }\n for(const [name,n] of plan)"
        src = src.replace(marker, SAMPLE + marker)
        a = src.index("    if([0,3,n,")
        b = src.index("    }", src.index("images.push", a))
        condition = (
            (
                "[0,1,3,6,10,n].includes(j)"
                if switch
                else "(['run','walk'].includes(name)?[0,2,5,8,12,16,20,23,29,33]:[5,24]).includes(j)"
            )
            if pics
            else "false"
        )
        if all_frames:
            condition = "true"
        views = VIEWS.replace(
            "-.625,.625,.625*height/width,-.625*height/width",
            "-.54,.54,.54*height/width,-.54*height/width",
        )
        src = (
            src[:a]
            + "    if("
            + condition
            + "){\n     snapshots.at(-1).image=images.length;\n"
            + views
            + src[b:]
        )
        if switch:
            src = src.replace(
                "selectMotion(keys.get('chr_'+name));",
                """const select=$('clipSelect');
  select.value=keys.get('chr_'+name);
  if(!select.value)throw Error('No option '+name);
  select.dispatchEvent(new Event('change',{bubbles:true}));""",
            )
            if stage is stage427:
                src = src.replace(
                    "  now+=100;",
                    "  /* No synthetic gap between input and the next pump. */",
                )
                src = src.replace(
                    "  const start=now;", "  const start=now,origin=clock;"
                )
                src = src.replace("Math.abs(clock-j/30)", "Math.abs(clock-origin-j/30)")
        else:
            src = src.replace(
                "  selectMotion(keys.get('chr_'+name));",
                "  window.freeze=true;selectMotion(keys.get('chr_'+name));window.freeze=false;",
            )
        return code.replace(json.dumps(probe), json.dumps(src)).replace(
            "fs.writeFileSync(process.env.OUT+'/result.json'",
            "if(failure)throw failure;fs.writeFileSync(process.env.OUT+'/result.json'",
        )

    start = time.monotonic()
    folder = run(True, True, stage.ROOM, False, edit)
    print(folder, time.monotonic() - start, flush=True)
    assert read(folder, "served")["studio.js"] == stage.release.digest(
        stage.ROOM / "studio.js"
    )
    d = read(folder, "result")
    rows = d["snapshots"]
    assert [(r["clip"], r["j"]) for r in rows] == [
        ("chr_" + name, i) for name, n in plan for i in range(n + 1)
    ]
    assert d["summary"]["ticks"]["steps"] == sum(n for _, n in plan)
    for i, r in enumerate(rows):
        if "image" in r:
            (folder / f"{i:03}_{r['clip']}_{r['j']}.png").write_bytes(
                base64.b64decode(d["images"][r["image"]].split(",")[1])
            )
    return folder


if __name__ == "__main__":
    capture(
        stage427.base if "426" in sys.argv else stage427,
        "switch" in sys.argv,
        "fast" not in sys.argv,
    )
