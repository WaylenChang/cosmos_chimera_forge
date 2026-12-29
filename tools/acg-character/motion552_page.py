"""See the page, wrist and fingertip from both reader and outside angles."""

import json
from PIL import Image
import motion547_stage as parent
from motion429_preview import capture
from motion429_rig import require

OUT = parent.OUT.with_name("motion552")


def detail(js):
    js = parent.camera(js)
    a = js.index("       const center=")
    b = js.index("       eye.lookAt", a)
    js = (
        js[:a]
        + """
       const center=new THREE.Vector3(.004,1.176,.33).applyMatrix4(v.clone.matrixWorld);
       const radius=row<2?.196:.153,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,2.793,3.25);
       eye.position.set(...[[-.2,2.8,-1.2],[-2,1.5,-1],[2.4,1.9,-.6],[.1,.9,-2.8]][row]).normalize().multiplyScalar(3).add(center);
"""
        + js[b:]
    )

    return js.replace(
        "(side||['Front','Side'][row])", "['Reader','Right','Left','Page'][row]"
    ).replace(
        "0,4,9,14,18,22,26,30,34,38,42,46,51,n-1",
        "0,8,14,18,21,24,27,30,31,34,38,48,n-1",
    )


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
        for i in range(13):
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
