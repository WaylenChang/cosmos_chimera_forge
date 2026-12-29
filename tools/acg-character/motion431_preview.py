"""Inspect the mounted tool, both wrists and the striking edge on every rendered step."""

import json
import numpy as np
from motion431_stage import STAGE, OUT, META, NAME, require, prop
from motion429_preview import capture
from human_deformation import read
from motion430_stage import MODEL


def detail(js):
    return (
        js.replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            "0,9,16,20,22,23,26,31",
        )
        .replace(
            "const focus=at('Hips').lerp(at('Head'),.12);",
            """const focus=at('Hips').lerp(at('Head'),.30);
    focus.z+=.30;""",
        )
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            """const center=side?at('LeftHand').lerp(at('RightHand'),.5):focus;""",
        )
        .replace("side?.156:1.22", "side?.218:1.22")
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[1.25,.33,3],[3,0,0],[2,.78,1.8],[-2,-.14,1.5]",
        )
        .replace(
            "frames.push({clock,",
            """const {axe,target}=v.chop431;
    if(!axe.visible||!target.visible)throw Error('Hidden mount');
    const inverse=v.clone.matrixWorld.clone().invert();
    const model=o=>inverse.clone().multiply(o.matrixWorld).toArray();
    frames.push({axe:model(axe),left:model(v.bones.get('LeftHand')),right:model(v.bones.get('RightHand')),target:model(target),clock,""",
        )
    )


def check(stage=STAGE, root=OUT):
    _, d, a = read(stage / MODEL)
    g = prop.axe.solve(d, a)
    r = json.loads((root / "views" / (NAME + ".json")).read_bytes())["frames"]

    def mat(k):
        return np.array([f[k] for f in r]).reshape(-1, 4, 4).transpose(0, 2, 1)

    axe = mat("axe")
    metrics = {}
    for side in ("Left", "Right"):
        hand = mat(side.lower())
        ideal = np.eye(4)
        ideal[:3, :3] = g[side]["rotation"]
        ideal[:3, 3] = g[side]["wrist"]
        delta = np.linalg.inv(axe @ ideal) @ hand
        metrics[side] = dict(
            mm=float(np.linalg.norm(delta[:, :3, 3], axis=1).max() * 1000),
            deg=float(
                np.rad2deg(
                    np.arccos(
                        ((delta[:, :3, :3].trace(axis1=1, axis2=2) - 1) * 0.5).clip(
                            -1, 1
                        )
                    )
                ).max()
            ),
        )
    e = (axe @ np.r_[g["edge"], 1])[:, :3]
    target = mat("target")[:, :3, 3]
    gap = np.linalg.norm((e - target)[:, [0, 2]], axis=1) - 0.105
    metrics["nearest_frame"] = int(gap.argmin())
    metrics["edge_mm"] = (gap * 1000).round(2).tolist()
    print(metrics)
    (root / "mounted.json").write_text(json.dumps(metrics, indent=2))
    require(
        len(r) == 32
        and max(metrics[k]["mm"] for k in ["Left", "Right"]) < 1
        and abs(gap[23]) < 0.002,
        "mounted grip or strike mismatch",
    )


if __name__ == "__main__":
    capture(NAME, root=OUT, stage=STAGE, manifest=META, transform=detail)
    check()
