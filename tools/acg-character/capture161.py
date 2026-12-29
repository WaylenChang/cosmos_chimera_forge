"""Capture live material inputs and reference outputs for a reconstruction unit test."""

from cloth161 import room, digest
import sys
import shutil

player = room / "studio.js"
saved = room / "modes" / "studio.js"
if "--restore" in sys.argv:
    if (
        digest(saved)
        != "6163ac64d6a76e63fadd54edd1de260925e6a2e6b4f2b5eec754c48eb1cfdad7"
    ):
        raise ValueError("Reference drift")
    shutil.copyfile(saved, player)
    sys.exit()
if digest(player) != "6163ac64d6a76e63fadd54edd1de260925e6a2e6b4f2b5eec754c48eb1cfdad7":
    raise ValueError("Reference drift")
shutil.copyfile(player, saved)
s = player.read_text(encoding="utf8")
s = s.replace(
    "surface154();wrap160();weave();paths();",
    """surface154();
  const capture=window.capture161;
  const dump=()=>draw154.map(face=>face.flatMap(v=>v.toArray()));
  const pre=capture?dump():null;
  wrap160();weave();paths();
  if(capture){
   capture.push({pre,post:dump(),side,rest:rest.map(face=>face.flatMap(v=>v.toArray())),
    joints:joints.map(j=>j.at.toArray()),along:along.toArray(),fore:fore.toArray(),across:across.toArray(),
    refs:panels.map(p=>p.refs.slice(0,N).flatMap(r=>r.m.elements.slice(0,12)))});
  }""",
)
player.write_bytes(s.encode())
s = (
    (room / "poses.js")
    .read_text()
    .replace(
        "   action.enabled=true;",
        "   window.capture161=i===3?[]:null;action.enabled=true;",
    )
)
s = s.replace(
    "  results.push({motion,", "  results.push({material:window.capture161,motion,"
)
s = s.replace(
    "  pictures[motion]=[shot('world'),shot('sleeves'),shot('world',1.57),shot('world',3.14)];",
    "",
)
(room / "capture.js").write_text(s)
(room / "capture.cjs").write_text(
    (room / "poses.cjs").read_text().replace("poses.js", "capture.js")
)
