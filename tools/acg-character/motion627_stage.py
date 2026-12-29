"""Verify a scythe arc and a retracting chain registered to the opposite hand."""

import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import motion626_parts as parts
import motion623_stage as prev
import motion530_stage as shared
import motion466_stage as rig
import motion620_prop as tools
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion627")
OUT = prev.OUT.with_name("motion627")
META = STAGE / "627.json"
PORT = 19439
URL = f"http://127.0.0.1:{PORT}"
SUBSTEPS = 4
COMPACT = True


REAP = tools.REAP
CHAIN = tools.CHAIN
LABELS = {REAP: "雙手大鐮收割", CHAIN: "鎖鐮甩鏈回收"}
SOURCE = OUT.parent / "motion620/body"
LENGTHS = {REAP: 34, CHAIN: 32}


def config(k, x):
    return "scythe" if k == REAP else "sickle", {}


def camera(js):
    return (
        rig.detail(js, "627", "0,3,5,7,9,11,13,14,15,16,17,18,19,20,22,25,27,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.12,.42,3],[3,.58,.33],[1.97,.57,1.16],[-2.02,.65,1.23]",
        )
        .replace("side?.175:1.31", "side?.174:2.03")
        .replace(
            "frames.push({objects,",
            "frames.push({objects,nodes:kit.chain?[...kit.chain.geometry.attributes.position.array]:null,",
        )
    )


def tracks(k):
    if k == REAP:
        return {}
    with np.load(SOURCE / (CHAIN + "_chain.npz")) as x:
        p = x["nodes"]
        require(
            p.shape == (125, 25, 3) and np.allclose(x["time"], np.arange(125) / 120),
            "chain",
        )
        return dict(
            spool=parts.rigid(x["origin"], x["rotation"]),
            weight=parts.rigid(p[:, -1]),
            chain=parts.cord(p, 0.005),
        )


def create(study):
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        for k, n in LENGTHS.items():
            shared.checked(SOURCE, folder, k, n)
        g = {config(k, None)[0]: tools.geometry(k) for k in LABELS}
        g.update(
            spool=tools.geometry("spool"),
            weight=tools.geometry("weight"),
            chain=parts.links(24, [0.37, 0.26, 0.11]),
        )
        rig.build(
            study,
            prev,
            "627",
            "623 · 拔刀與收刀",
            "627 · 大鐮與鎖鐮",
            g,
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
            customize=lambda src: parts.attach(src, "627", tracks),
        )


def report():
    rows = {}
    for k in LABELS:
        frames = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        if k == REAP:
            m = parts.matrix(frames, "scythe")
            tip = m[:, :3, 3] + m[:, :3, :3] @ tools.mark()
            rows[k] = dict(
                frame=17,
                point=tip[17].tolist(),
                velocity=((tip[18] - tip[16]) * 15).tolist(),
            )
            require(all(len(f["objects"]) == 1 for f in frames), "single scythe")
        else:
            with np.load(SOURCE / (CHAIN + "_chain.npz")) as x:
                expected = x["nodes"][:-1:4]
                chain = (
                    np.array([f["nodes"] for f in frames])
                    .reshape(len(frames), 24, 2, 8, 3)
                    .mean(axis=3)
                )
                require(
                    np.allclose(chain[:, :, 0], expected[:, :-1], atol=1e-5)
                    and np.allclose(chain[:, :, 1], expected[:, 1:], atol=1e-5),
                    "chain endpoints",
                )
                spool = parts.matrix(frames, "spool")
                end = parts.matrix(frames, "weight")[:, :3, 3]
                require(
                    np.allclose(end, expected[:, -1], atol=1e-5)
                    and np.allclose(
                        spool[:, :3, 3] + tools.EYE * spool[:, :3, 1],
                        expected[:, 0],
                        atol=1e-5,
                    ),
                    "eye and weight",
                )
                require(end[16, 2] > 1 and end[-1, 2] < end[16, 2] - 0.6, "return")
                rows[k] = dict(
                    frame=16,
                    weight=end[16].tolist(),
                    return_m=float(end[16, 2] - end[-1, 2]),
                )
    print(rows)
    (OUT / "impact.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
