"""Play the new two-hand studies with a separate high-rate prop clock."""

import sys
import json
import numpy as np
import shutil
import motion496_stage as prev
import motion466_stage as rig
import motion493_prop as hammer
import motion495_prop as sword
from scipy.spatial.transform import Rotation as R
from motion430_stage import ENTRY as ENTRY, require

STAGE = prev.STAGE.with_name("motion499")
OUT = prev.OUT.with_name("motion499")
META = STAGE / "499.json"
PORT = 19311
URL = f"http://127.0.0.1:{PORT}"
HAMMER = "chr_atk_axe_hammer_2h_front"
LABELS = {
    HAMMER: "重錘下砸",
    "chr_atk_sword_2h_front": "大劍縱劈",
    "chr_atk_sword_2h_sweep": "大劍橫掃",
    "chr_wpn_sword_2h_block": "大劍格擋",
}
SOURCE = OUT / "source"

# Reference planes are in character coordinates, not inferred opponent geometry.
EVENT = {
    HAMMER: (16, [0, 1.04, 1.27]),
    "chr_atk_sword_2h_front": (14, [0, 1.68, 1.01]),
    "chr_atk_sword_2h_sweep": (16, [0, 1.46, 1.06]),
}


def config(key, x):
    return ("hammer" if key == HAMMER else "sword"), {}


def directions():
    rows = {}
    for k, (i, anchor) in EVENT.items():
        data = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        held = "hammer" if k == HAMMER else "sword"
        transform = (
            np.array([f["objects"][held] for f in data])
            .reshape(-1, 4, 4)
            .transpose(0, 2, 1)
        )
        local = hammer.face() if k == HAMMER else [0, 0.76, 0]
        world = transform[:, :3, 3] + transform[:, :3, :3] @ local
        normal = transform[i, :3, 2]
        velocity = (world[i + 1] - world[i - 1]) * 15
        speed = float(np.linalg.norm(velocity))
        aligned = float(normal @ velocity / speed)
        distance = float(np.linalg.norm(world[i] - anchor))
        require(
            distance < 0.1 and speed > 2 and aligned > 0.90 and world[i, 2] > 0.9,
            k + " event",
        )
        require(
            velocity[0] > 4 if k.endswith("sweep") else velocity[1] < -2, k + " path"
        )
        rows[k] = dict(
            frame=i,
            point=world[i].tolist(),
            reference=anchor,
            offset_m=distance,
            normal=normal.tolist(),
            centered_velocity_mps=velocity.tolist(),
            alignment=aligned,
        )
        print(
            k,
            "edge alignment",
            round(aligned, 3),
            "offset mm",
            round(distance * 1000, 1),
        )
    (OUT / "direction.json").write_text(json.dumps(rows, indent=2, allow_nan=False))


def camera(js):
    return (
        rig.detail(js, "499", "0,4,8,11,13,14,15,16,17,19,23,n-1")
        .replace(
            "[-1.65,.3,3],[-3,.6,0],[2,.55,2],[-2,1.4,1.5]",
            "[1.6,.7,3],[-3,.25,.48],[1.1,.65,2],[-1,.3,2.4]",
        )
        .replace("side?.175:1.31", "side?.16:1.68")
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side){center.z+=.22;center.y+=.13}",
        )
    )


def resample(inject):
    a = inject.index("const props499=") + len("const props499=")
    b = inject.index(";", a)
    payload = json.loads(inject[a:b])
    for k, data in payload["tracks"].items():
        with (
            np.load(SOURCE / (k + "_prop.npz")) as p,
            np.load(SOURCE / (k + ".npz")) as body,
        ):
            t = p["time"]
            require(
                len(t) == 8 * (len(body["time"]) - 1) + 1
                and np.max(abs(t - np.arange(len(t)) / 240)) < 1e-6,
                k + " time",
            )
            for field, tol in (("time", 1e-6), ("origin", 1e-5), ("rotation", 1e-4)):
                require(np.max(abs(p[field][::8] - body[field])) < tol, k + " " + field)
            m = p["rotation"]
            require(
                np.max(abs(np.linalg.det(m) - 1)) < 1e-5
                and np.max(abs(m @ m.transpose(0, 2, 1) - np.eye(3))) < 1e-5,
                k + " axes",
            )
            data["pose"] = np.c_[p["origin"], R.from_matrix(m).as_quat()].tolist()
    require(inject.count("time*30)") == 1, "clock")
    return (
        inject[:a]
        + json.dumps(payload, allow_nan=False, separators=(",", ":"))
        + inject[b:].replace("time*30)", "time*240)")
    )


def create(study):
    SOURCE.mkdir(parents=True, exist_ok=True)
    for k in LABELS:
        src = OUT.parent / ("motion493" if k == HAMMER else "motion495") / "body"
        for suffix in (".npz", "_prop.npz"):
            f = src / (
                "prop.npz" if k == HAMMER and suffix == "_prop.npz" else k + suffix
            )
            dst = SOURCE / (k + suffix)
            if dst.exists():
                require(dst.read_bytes() == f.read_bytes(), str(f))
            else:
                shutil.copyfile(f, dst)
    rig.build(
        study,
        prev,
        "499",
        "496 · 採礦",
        "499 · 雙手重武器",
        {**hammer.geometry(), "sword": sword.geometry()},
        config,
        SOURCE,
        [],
        213,
        customize=resample,
    )


if __name__ == "__main__":
    rig.run(sys.modules[__name__], config, camera, create)
    if "--preview" in sys.argv:
        directions()
