"""Mount the five rolls without double applying the 445 arm clearance."""

import json
import sys
import struct
from hashlib import sha256
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion430_stage import ENTRY, MODEL, encode, room, require
from motion445_stage import bare
from motion429_preview import capture
from motion445_skin import skin_mesh, analyze
from motion457_stage import assemble
from motion656_stage import patch
import motion569_digits as digits
from human_deformation import read
import motion681_stage as prev
from motion666_roll import cases

OUT = prev.OUT.with_name("motion683")
STAGE = prev.STAGE.with_name("motion683")
META = STAGE / "683.json"
PORT = 19495
URL = f"http://127.0.0.1:{PORT}"
NAMES = list(cases)
SOURCE = OUT.with_name("motion677")


def build():
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    OUT.mkdir(exist_ok=True)
    raw, d, a = read(prev.STAGE / MODEL)
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    trial = []
    for k in NAMES:
        file = SOURCE / (k + ".npz")
        record = patch(d, a, binary, k, np.load(file))
        record["source"] = sha256(file.read_bytes()).hexdigest()
        trial.append(record)
    js = (prev.STAGE / "studio.js").read_bytes()
    label = "681 · 長杖曲射".encode()
    require(js.count(label) == 2, "version")
    js = js.replace(label, "683 · 滾身支撐".encode())
    calls = b"clearFace(v,save,localWrist);separateReach(v,save,localWrist)"
    require(js.count(calls) == 1, "solver")
    js = js.replace(
        calls,
        b"if(!localWrist||!"
        + json.dumps(NAMES).encode()
        + b".includes(v.clip?.name)){"
        + calls
        + b"}",
    )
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


def detail(js):
    return (
        bare(js)
        .replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            "...Array.from({length:n},(_,i)=>i)",
        )
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[0,.18,3],[-3,.17,.35],[2,.62,1],[-2,.53,1.36]",
        )
        .replace("side?.156:1.22", "side?.18:1.18")
        .replace(
            "const center=side?at(side+'MiddleProximal'):focus;",
            "const center=side?at(side+'MiddleProximal'):focus.clone();if(!side){center.y=.805;}",
        )
        .replace(
            "function draw(j){",
            """function draw(j){
        const ground=new THREE.Mesh(new THREE.BoxGeometry(20,.04,20),new THREE.MeshBasicMaterial({color:0x8ba0b5}));
        ground.position.set(0,-.02,0);v.clone.add(ground);ground.updateMatrixWorld(true);""",
        )
        .replace(
            "for(const restore of undo)restore();",
            "v.clone.remove(ground);ground.geometry.dispose();ground.material.dispose();for(const restore of undo)restore();",
        )
    )


def preview():
    _, d, a = read(STAGE / MODEL)
    report = {}
    for row in json.loads((OUT / "trial.json").read_bytes()):
        k = row["clip"]
        file = SOURCE / (k + ".npz")
        require(row["source"] == sha256(file.read_bytes()).hexdigest(), "input")
        p = OUT / "views" / (k + ".json")
        if (
            not p.exists()
            or k == "chr_crouch_roll"
            and not (OUT / "audit.json").exists()
        ):
            capture(k, root=OUT, stage=STAGE, manifest=META, transform=detail)
        data = json.loads(p.read_bytes())
        frames = data["frames"]
        x = dict(np.load(file))
        t = x.pop("time")
        require(data["bare"] and len(t) == 4 * len(frames) + 1, "mount")
        err = {}
        for name, q in x.items():
            if name == "hip":
                err[name] = (
                    np.linalg.norm(
                        np.array([r["joints"]["Hips"][:3] for r in frames])
                        - np.array([r["joints"]["Root"][:3] for r in frames])
                        - R.from_quat([r["joints"]["Root"][3:] for r in frames]).apply(
                            q[:-1:4]
                        ),
                        axis=1,
                    ).max()
                    * 1000
                )
            else:
                obs = R.from_quat([r["joints"][name][3:] for r in frames])
                err[name] = np.degrees(
                    (obs.inv() * R.from_quat(q[:-1:4])).magnitude()
                ).max()
        print(k, err)
        require(max(err.values()) < 0.002, "runtime drift")
        rep = analyze(d, a, skin_mesh(d, a), p)
        report[k] = dict(deg_or_mm=err, skin=rep)
        (OUT / "audit.json").write_text(json.dumps(report, indent=2))
        digits.OUT = OUT
        digits.confirm("683", k)


if __name__ == "__main__":
    if "--live" in sys.argv:
        room.verify(STAGE, True, json.loads(META.read_bytes()), URL, ENTRY)
    elif "--preview" in sys.argv:
        preview()
    else:
        build()
