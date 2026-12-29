"""Close-up of the irreversible delivery and both hands. Avoid holding the sheet across remounts."""

import json
from PIL import Image
import motion541_stage as parent
from motion429_preview import capture
from motion429_rig import require

OUT = parent.OUT.with_name("motion544")


def detail(js):
    js = parent.camera(js)
    a = js.index("       const center=")
    b = js.index("       eye.lookAt", a)
    js = (
        js[:a]
        + """
       const center=new THREE.Vector3(-.214,.376,.515).applyMatrix4(v.clone.matrixWorld);
       const radius=row<2?.145:.075,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,2.85,3.19);
       eye.position.set(...[[-3,.1,-.4],[3,.3,-1],[-2.4,1.9,-.6],[1.6,-2,-.96]][row]).normalize().multiplyScalar(3).add(center);
"""
        + js[b:]
    )

    return js.replace(
        "(side||['Front','Side'][row])", "['Right','Left','High','Low'][row]"
    ).replace("0,5,10,13,16,18,19,20,21,22,25,30,35,n-1", "15,17,18,19,20,21,22,23,25")


def main():
    OUT.mkdir(exist_ok=True)
    key = parent.KEY
    (OUT / "trial.json").write_text(json.dumps([dict(clip=key, trial=True)]))
    dest = OUT / "views" / (key + ".json")
    if not dest.exists():
        capture(
            key, root=OUT, stage=parent.STAGE, manifest=parent.META, transform=detail
        )
    with Image.open(dest.with_suffix(".jpg")) as im:
        for i in range(9):
            for j in range(4):
                x, y = i * 318, j * 328
                require(
                    max(
                        b - a
                        for a, b in im.crop((x, y + 24, x + 318, y + 318)).getextrema()
                    )
                    > 16,
                    "blank",
                )
    require(
        json.loads(dest.read_bytes())["frames"]
        == json.loads((parent.OUT / "views" / dest.name).read_bytes())["frames"],
        "timeline",
    )


if __name__ == "__main__":
    main()
