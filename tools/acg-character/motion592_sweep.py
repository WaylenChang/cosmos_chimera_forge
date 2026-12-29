"""Review the sword hand from above and behind the guard during the cut."""

import json
import motion587_stage as stage
from motion429_preview import capture
from motion430_stage import require

OUT = stage.OUT.with_name("motion592")
KEY = stage.KEY


def camera(js):
    s = stage.camera(js).replace(
        "0,4,6,8,9,10,11,12,13,14,15,16,18,20,22,n-1", "6,8,9,10,11,12,13,14,15,16,18"
    )
    a = s.index("       const center=")
    b = s.index("       renderer.clear()", a)
    return (
        s[:a]
        + """
       const center=row===0?focus:at('RightMiddleProximal');
       const radius=row===0?1.36:.157,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,row===0?.01:2.846,4.7);
       eye.position.set(...[[-.46,2.9,1.51],[-1,2.64,1.32],[2.91,.66,.48],[-1,.45,2.91]][row]).normalize().multiplyScalar(3).add(center);
       eye.lookAt(center);eye.updateMatrixWorld();
"""
        + s[b:]
    ).replace(
        "(side||['Front','Side'][row])", "['High','Knuckles','Inside','Front'][row]"
    )


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "trial.json").write_text(json.dumps([dict(clip=KEY, trial=True)]))
    path = OUT / "views" / (KEY + ".json")
    if not path.is_file():
        capture(KEY, root=OUT, stage=stage.STAGE, manifest=stage.META, transform=camera)
    ref = json.loads((stage.OUT / "views" / (KEY + ".json")).read_bytes())
    require(json.loads(path.read_bytes())["frames"] == ref["frames"], "frame parity")
