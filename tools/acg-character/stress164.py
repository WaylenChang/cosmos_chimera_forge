"""Audit fast motion without skipping intervening sleeve contact checks."""

from pathlib import Path
from cloth164 import room as control
import os
import sys
import subprocess

if len(sys.argv) > 2 and sys.argv[2] == "165":
    from cloth165 import room
elif len(sys.argv) > 2 and sys.argv[2] == "166":
    from cloth166 import room
elif len(sys.argv) > 2 and sys.argv[2] == "167":
    from cloth167 import room
elif len(sys.argv) > 2 and sys.argv[2] == "168":
    from cloth168 import room
elif len(sys.argv) > 2 and sys.argv[2] == "169":
    from cloth169 import room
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
elif len(sys.argv) > 2 and sys.argv[2] == "184":
    from cloth184 import room
else:
    room = control
source = (room / "survey.cjs").read_text()
probe = (
    (room / "survey.js")
    .read_text()
    .replace(
        "rows.length%6===0||t===c.duration?contacts(panels):null", "contacts(panels)"
    )
)
if "const hits=contacts(panels);" not in probe:
    raise ValueError("Contact sampling")
if "--walls" in sys.argv:
    js = (Path(__file__).with_name("measure173.js")).read_text()
    probe = probe.replace(
        " const contacts=(()=>{", js + "\n const contacts=(()=>{",1
    ).replace("  return hits;", "  measureWalls(q,pts);return hits;",1).replace(
        "rows.push({t,fitMs,hits,", "rows.push({t,fitMs,hits,walls:panels.map(q=>wallStats.get(q)),",1
    )
    if "measureWalls(q,pts);return" not in probe or "walls:panels" not in probe:
        raise ValueError("Wall probe drift")
(room / "stress.js").write_text(probe)
source = (
    source.replace("fs.readFileSync('survey.js'", "fs.readFileSync('stress.js'")
    .replace(
        "const count=await ev('asset.actualClips.size');",
        """const selection=await ev('[...asset.actualClips].map(([,c])=>c.name)');
 const ids=['chr_atk_sling_whirl','chr_run','chr_interact_pickup'].map(k=>selection.indexOf(k));
 if(ids.includes(-1))throw Error('Missing test motion');
 const count=ids.length;""",
    )
    .replace("for(let i=0;i<count;i+=step){", "for(const i of ids){")
)
if "for(const i of ids)" not in source:
    raise ValueError("Runner drift")
(room / "stress.cjs").write_text(source)
subprocess.run(
    ["node", "stress.cjs", "detail"],
    cwd=room,
    env={**os.environ, "CONTINUOUS": "1", "OUT": sys.argv[1]},
    check=True,
)
