"""Second viewpoints for the shield grip and bottle rim in 532."""

import json
from motion429_preview import capture
import motion532_stage as room
import motion530_stage as shield
from motion430_stage import require

OUT = room.OUT.with_name("motion536")


def camera(js, bottle):
    s = (room if bottle else shield).camera(js)
    a = s.index("       const center=")
    b = s.index("       eye.lookAt", a)
    return (
        s[:a]
        + (
            """
       const center=row<2?at('Head').lerp(at('Neck'),.22):at('RightMiddleProximal');
       const radius=row<2?.232:.14,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,2.70,3.4);
       eye.position.set(...[[-3,.1,.85],[2,-.86,2.4],[2.5,-.72,1],[-1,-.55,2.8]][row]).normalize().multiplyScalar(3).add(center);
"""
            if bottle
            else """
       const center=at('LeftMiddleProximal');
       const radius=row===0?.27:.115,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,row===0?2.5:2.915,3.36);
       eye.position.set(...[[2.8,-1,-.9],[2.7,-.1,-.3],[-2.6,-.72,-.45],[1,-2.6,-1]][row]).normalize().multiplyScalar(3).add(center);
"""
        )
        + s[b:].replace(
            "(side||['Front','Side'][row])",
            (
                '["Rim 1","Rim 2","Right 1","Right 2"]'
                if bottle
                else '["Left","Grip A","Grip B","Grip C"]'
            )
            + "[row]",
        )
    )


def main():
    keys = list(shield.LABELS) + [room.KEY]
    OUT.mkdir(exist_ok=True)
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=k, trial=True) for k in keys])
    )
    for k in keys:
        dst = OUT / "views" / (k + ".json")
        if not dst.exists():
            capture(
                k,
                root=OUT,
                stage=room.STAGE,
                manifest=room.META,
                transform=lambda js, bottle=k == room.KEY: camera(js, bottle),
            )
        data = json.loads(dst.read_bytes())
        previous = json.loads(
            ((room if k == room.KEY else shield).OUT / "views" / dst.name).read_bytes()
        )
        require(data["frames"] == previous["frames"], k + " motion mismatch")
        print(k, len(data["frames"]))


if __name__ == "__main__":
    main()
