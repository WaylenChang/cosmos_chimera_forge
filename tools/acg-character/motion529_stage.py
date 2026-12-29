"""Fit a grounded spear stride. The root travels once in the hips and in the tool."""

import sys
import json
from tempfile import TemporaryDirectory
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
import motion522_stage as prev
import motion466_stage as rig
import motion512_prop as spear
from motion430_stage import ENTRY as ENTRY, require
from motion450_replace import NAMES

STAGE = prev.STAGE.with_name("motion529")
OUT = prev.OUT.with_name("motion529")
META = STAGE / "529.json"
PORT = 19341
URL = f"http://127.0.0.1:{PORT}"
DASH = "chr_atk_spear_2h_dash"
IDLE = "chr_wpn_spear_2h_idle"
LABELS = {DASH: "槍戟疾衝突刺", IDLE: "雙手長槍待機"}
SOURCE = OUT.parent / "motion524"
SUBSTEPS = 8
COMPACT = True


def config(k, x):
    return "spear", {}


def camera(js):
    return (
        rig.detail(
            js,
            "529",
            "...(clip.endsWith('dash')?[0,4,6,9,10,11,12,13,14,15,18,22,n-1]:[0,7,15,22,29,35,43,50,n-1])",
        )
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[-1.3,.36,3],[3,.22,.12],[1.65,-1.06,.96],[-.41,-1,1.85]",
        )
        .replace("side?.175:1.31", "side?.173:1.67")
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side){center.z+=.39;center.y=1.04;if(row===1)center.set(0,1.04,clip.endsWith('dash')?.85:.42)}",
        )
    )


def dense(k):
    with (
        np.load(SOURCE / "body" / (k + ".npz")) as x,
        np.load(SOURCE / "body" / (k + "_prop.npz")) as prop,
        np.load(SOURCE / (k + "_lift.npz")) as ground,
        np.load(SOURCE / (k + "_root.npz")) as root,
    ):
        t = prop["time"]
        u = x["time"]
        require(
            np.allclose(t, ground["time"])
            and np.allclose(t[::8], u)
            and np.allclose(root["time"], u),
            "time",
        )
        height = ground["lift"]
        require(np.max(abs(height[::8])) < 1e-6 and np.max(abs(height)) < 0.003, "lift")
        require(
            np.linalg.norm(root["displacement"][-1] - [0, 0, 0.82 if k == DASH else 0])
            < 1e-5,
            "travel",
        )
        body = {
            name: Slerp(u, R.from_quat(x[name]))(np.clip(t, u[0], u[-1])).as_quat()
            for name in NAMES
        }
        hip = np.stack([np.interp(t, u, v) for v in x["hip"].T], 1)
        hip[:, 1] += height
        origin = prop["origin"].copy()
        origin[:, 1] += height
        for name in NAMES:
            b = body[name]
            signs = np.where((b[::8] * x[name]).sum(1) < 0, -1, 1)
            b[::8] = signs[:, None] * x[name]
        body.update(hip=hip, origin=origin, rotation=prop["rotation"], time=t)
        for name in ["hip", "origin", "rotation", "time"]:
            require(np.max(abs(body[name][::8] - x[name])) < 1e-5, name)
        return body


def create(study):
    OUT.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        from pathlib import Path

        for k in LABELS:
            np.savez(Path(folder) / (k + ".npz"), **dense(k))
        rig.build(
            study,
            prev,
            "529",
            "522 · 手套貼合",
            "529 · 槍戟突進",
            {"spear": spear.geometry()},
            config,
            Path(folder),
            [],
            213,
            substeps=SUBSTEPS,
        )


def report():
    f = json.loads((OUT / "views" / (DASH + ".json")).read_bytes())["frames"]
    m = (
        np.array([x["objects"]["spear"] for x in f])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    target = json.loads((SOURCE / "targets.json").read_bytes())[DASH]
    tip = m[:, :3, 3] + m[:, :3, 1] * target["blade_y_m"]
    hit = target["frame"]
    require(
        hit == 12 and np.linalg.norm(tip[hit] - target["actor_space_m"]) < 1e-5,
        "impact",
    )
    delta = (tip[hit + 1] - tip[hit - 1]) * 15
    require(delta[2] > 2, "forward travel")
    hips = np.array([row["joints"]["Hips"][:3] for row in f])
    body = np.load(OUT / (DASH + ".npz"))["hip"][:-1:8]
    z = hips[:, 2] - hips[0, 2]
    expected = body[:, 2] - body[0, 2]
    details = dict(
        hit=hit,
        tip=tip[hit].tolist(),
        velocity=delta.tolist(),
        hip_z=z.tolist(),
        offline_z=expected.tolist(),
        max_delta_m=float(np.max(abs(z - expected))),
    )
    (OUT / "travel.json").write_text(json.dumps(details, indent=2))
    print(
        "tip",
        tip[hit],
        "forward speed",
        delta[2],
        "travel error",
        details["max_delta_m"],
    )
    require(details["max_delta_m"] < 0.0001, "root mismatch")


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        report()
