"""Let the inner elbow use the remaining span of each moving support."""
from cloth199 import ROOT, room as base, digest, wasm97, publish
import shutil
import sys

room = ROOT / "rain82cloth200"


def stage():
    if digest(base / "studio.js") != "8437565e352286c036e15c6fd0712f9a0bb0759154d390a4f75f28f614dd5bf5":
        raise ValueError("199 player drift")
    code = (base / "studio.js").read_text(encoding="utf8")
    old = """const sArm=station+mid161.dot(forward161);
      const inset=Math.min(.70*L,distanceIn*Math.tan(.5*bend));"""
    new = """const stationFree=station+mid161.dot(forward161);
      const inset=Math.min(.70*L,distanceIn*Math.tan(.5*bend));
      // The inside of the turn consumes axial support length. Redistribute
      // its stations over the remaining span, fading into the free sheet.
      // Use the original material station to determine contact extent.
      const span=stationFree<0?L:joints[2].at.distanceTo(joints[1].at);
      const sArm=stationFree*(1-Math.min(.95,inset/span)*(1-smooth26(.03,.09,distanceIn)));"""
    if code.count(old)!=1 or code.count("Math.abs(sArm)")!=1:
        raise ValueError("Inside support mapping drift")
    code=code.replace(old,new).replace("Math.abs(sArm)","Math.abs(stationFree)")
    room.mkdir(exist_ok=True)
    for name in ("weave.c","weave.wasm"):
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19000,19001)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        wasm97.DST = room
        wasm97.serve()
    else:
        stage()
