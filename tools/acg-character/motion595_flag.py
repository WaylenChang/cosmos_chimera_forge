"""Separately inspect the front, right, left and oblique sight lines."""

import json
import motion594_stage as room
from motion429_preview import capture
from motion430_stage import require

OUT = room.OUT.with_name("motion595")
KEY = room.KEY


def camera(js):
    s = room.camera(js).replace(
        "0,4,8,12,15,18,19,20,21,22,23,24,26,28,31,n-1",
        "0,4,7,10,13,17,20,22,24,26,28,n-1",
    )
    a = s.index("       const center=")
    b = s.index("       renderer.clear()", a)
    return (
        s[:a]
        + """
       const center=at('Head').clone();
       center.y+=.08;
       const radius=.59,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,.1,5);
       eye.position.set(...[[0,0,3],[-3,0,0],[3,0,0],[-2.12,0,2.12]][row]).add(center);
       eye.lookAt(center);eye.updateMatrixWorld();
"""
        + s[b:]
    ).replace(
        "(side||['Front','Side'][row])", "['Front','Right','Left','Right 45'][row]"
    )


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "trial.json").write_text(json.dumps([dict(clip=KEY, trial=True)]))
    path = OUT / "views" / (KEY + ".json")
    if not path.is_file():
        capture(KEY, root=OUT, stage=room.STAGE, manifest=room.META, transform=camera)
    ref = json.loads((room.OUT / "views" / (KEY + ".json")).read_bytes())
    require(json.loads(path.read_bytes())["frames"] == ref["frames"], "frame parity")
