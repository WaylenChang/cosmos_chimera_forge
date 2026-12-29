"""Place a measured yaw and foot support under the in-place turn sources."""

import sys
import json
import struct
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion656_stage as prev
import motion657_turn as turn
import motion655_crouch as solve
import motion569_digits as digits
from motion430_stage import room, require, MODEL, ENTRY, append, continuous, encode
from motion445_stage import bare
from motion445_skin import analyze, skin_mesh
from motion457_stage import assemble
from motion429_preview import capture
from motion556_floor import detail
from human_deformation import read

OUT = prev.OUT.with_name("motion658")
STAGE = prev.STAGE.with_name("motion658")
META = STAGE / "658.json"
PORT = 19470
URL = f"http://127.0.0.1:{PORT}"
NAMES = turn.NAMES


def patch(d, a, binary, k, values):
    q = dict(values)
    t = q.pop("time")
    (clip,) = [c for c in d["animations"] if c["name"] == k]
    changed = set()
    for c in clip["channels"]:
        target = c["target"]
        name = d["nodes"][target["node"]]["name"]
        key = (
            name
            if target["path"] == "rotation"
            else "hip"
            if target["path"] == "translation" and name == "Hips"
            else None
        )
        if key not in q:
            continue
        idx = c["sampler"]
        s = clip["samplers"][idx]
        require(
            sum(x["sampler"] == idx for x in clip["channels"]) == 1
            and key not in changed,
            "shared sampler",
        )
        arr = np.array(q[key], dtype="<f4")
        require(
            np.array_equal(a(s["input"]).ravel(), t)
            and arr.shape == a(s["output"]).shape
            and np.isfinite(arr).all(),
            "grid",
        )
        s["output"] = append(d, binary, arr if key == "hip" else continuous(arr))
        if key == "hip":
            spec = d["accessors"][s["output"]]
            spec.update(type="VEC3", min=arr.min(0).tolist(), max=arr.max(0).tolist())
        changed.add(key)
    require(changed == set(q), k + " channels")
    return dict(clip=k, trial=True, updated=sorted(changed))


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    raw, d, a = read(prev.STAGE / MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    trial = [patch(d, a, binary, k, np.load(turn.OUT / (k + ".npz"))) for k in NAMES]
    js = (prev.STAGE / "studio.js").read_bytes()
    label = "656 · 蹲姿支撐".encode()
    require(js.count(label) == 2, "room")
    js = js.replace(label, "658 · 轉向支撐".encode())
    assemble(
        prev,
        STAGE,
        OUT,
        META,
        PORT,
        meta,
        encode(d, binary),
        js,
        [],
        replacements=NAMES,
        compact=True,
    )
    (OUT / "trial.json").write_text(json.dumps(trial, indent=2))


def preview():
    guide = json.loads((turn.OUT / "turn.json").read_bytes())

    def focus(js):
        return bare(
            detail(js)
            .replace(
                "0,8,16,20,23,26,28,30,32,35,38,42,45,n-1",
                "0,...(n>50?[4,7,10,13,15,17,20,23,26,29,31,40,50]:[4,7,9,12,16,20,23,26,30,34,38,42,46,48]),n-1",
            )
            .replace("[1.1,.3,3],[3,.04,.32]", "[0,.04,3],[3,.02,.01]")
            .replace("side?.215:1.17", "side?.184:1.10")
            .replace(
                "eye.lookAt(center);",
                "if(side)eye.position.sub(center).applyAxisAngle(new THREE.Vector3(0,1,0),"
                + json.dumps(guide[k]["heading"])
                + "[j]*Math.PI/180).add(center);eye.lookAt(center);",
            )
        )

    _, d, a = read(STAGE / MODEL)
    parts = skin_mesh(d, a)
    report = {}
    for k in NAMES:
        path = OUT / "views" / (k + ".json")
        if not path.exists():
            capture(k, root=OUT, stage=STAGE, manifest=META, transform=focus)
        rows = json.loads(path.read_bytes())["frames"]
        x = solve.clip(d, a, k)
        require(len(rows) + 1 == len(x["time"]), k + " length")
        sole = {}
        for side, label in zip(solve.SIDES, ["Lug sole.001", "Lug sole"], strict=True):
            sole[label] = max(
                abs(f["floor480"][label][1] - guide[k][side]["lift"][i]) * 1000
                for i, f in enumerate(rows)
            )
        observed = np.array([r["joints"]["Hips"][3:] for r in rows])
        hips = R.from_quat(observed)
        require(
            np.max(np.degrees((hips.inv() * R.from_quat(x["Hips"][:-1])).magnitude()))
            < 0.001,
            "hip drift",
        )
        print("end", guide[k]["heading"][-2:])
        errors = {}
        for s in solve.SIDES:
            for p in solve.PARTS:
                key = s + p
                measured = R.from_quat([f["joints"][key][3:] for f in rows])
                errors[key] = float(
                    np.degrees(
                        (measured.inv() * R.from_quat(x[key][:-1])).magnitude()
                    ).max()
                )
        print(k, sole, errors, flush=True)
        report[k] = dict(
            sole_mm=sole, angle_delta_deg=errors, skin=analyze(d, a, parts, path)
        )
        digits.OUT = OUT
        digits.confirm("658", k)
        (OUT / "support.json").write_text(json.dumps(report, indent=2))
    require(
        all(
            len(z["sole_mm"]) == 2
            and max(z["sole_mm"].values()) < 0.15
            and max(z["angle_delta_deg"].values()) < 0.002
            for z in report.values()
        ),
        "player support",
    )


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
