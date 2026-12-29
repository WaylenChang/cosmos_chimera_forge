"""Inspect the sword and shield grips on the fitted 548 actions."""

import json
from motion429_preview import capture
import motion548_stage as room

from motion430_stage import require

OUT = room.OUT.with_name("motion555")


def camera(js):
    s = room.camera(js)
    a = s.index("       const center=")
    b = s.index("eye.lookAt", a)
    return (
        s[:a]
        + """
       const center=row<2?at('RightMiddleProximal'):at('LeftMiddleProximal');
       const radius=row<2?.138:.115,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,row<2?2.894:2.915,3.85);
       eye.position.set(...[[-2.8,-.6,-.9],[1.2,-1.8,-1.9],[-2.6,-.72,-.45],[1,-2.6,-1]][row]).normalize().multiplyScalar(3).add(center);
"""
        + s[b:].replace(
            "(side||['Front','Side'][row])",
            ('["Sword A","Sword B","Grip B","Grip C"]') + "[row]",
        )
    )


def main():
    keys = list(room.LABELS)
    OUT.mkdir(exist_ok=True)
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=k, trial=True) for k in keys])
    )
    for k in keys:
        dst = OUT / "views" / (k + ".json")
        if not dst.exists():
            capture(k, root=OUT, stage=room.STAGE, manifest=room.META, transform=camera)
        data = json.loads(dst.read_bytes())
        previous = json.loads((room.OUT / "views" / dst.name).read_bytes())
        require(data["frames"] == previous["frames"], k + " motion mismatch")
        print(k, len(data["frames"]))


if __name__ == "__main__":
    main()
