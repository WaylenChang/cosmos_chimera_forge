"""Build and serve a separate, locally reviewable three-role motion set."""

import argparse
import json
import struct
from pathlib import Path
import subprocess
import tempfile
from hashlib import file_digest, sha256
from urllib.request import urlopen

import numpy as np

import amemori_release828 as release
import duo1230 as duo
from human_deformation import read
from motion429_rig import OUT, require
from motion430_stage import encode
from motion528_pack import remap, refs, view_refs
from shared_motion import (
    MASTER,
    ROLES,
    HERE,
    GAITS,
    Rig,
    apply_profile,
    body,
    edit,
    gait_scale,
    settings,
    sole_proxy,
    tracks,
    transfer,
)

DEST = duo.BASE / "shared-motion-828"
PORT = 19857
URL = f"http://127.0.0.1:{PORT}/"
PLAYER = "88f5f5e2b6cdd5a0cd78b6565f3a9dec6f683cf16876d103897797783ed1c9e2"
CORE = set(json.loads((OUT / "rig.json").read_bytes())["core"])


def hash_file(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def catalog(doc):
    items = {v["name"]: v for v in doc["animations"]}
    require(len(items) == len(doc["animations"]), "Duplicate actions")
    return items


def collect():
    raw, doc, array = read(release.DEST / (MASTER + ".glb"))
    require(
        sha256(raw).hexdigest() == release.MANIFEST["inputs"][MASTER + ".glb"],
        "Donor drift",
    )
    source = Rig(doc, array)
    actions = catalog(doc)
    _, recipient, _ = read(duo.TARGET / "roen.glb")
    names = catalog(recipient).keys()
    require(
        len(names) == 158 and names <= actions.keys() and len(CORE) == 53,
        "Expected common catalog",
    )
    cfg = settings(names, CORE)
    bank = {}
    for name in names:
        clip = actions[name]
        t, data = tracks(doc, array, clip, CORE)
        edit(data, t, cfg["shared"].get(name, {}))
        bank[name] = (
            t.copy(),
            {key: v.copy() for key, v in data.items()},
            len(clip["channels"]) > len(data),
        )
    return source, bank, cfg


def geometry(doc, raw):
    # Keep only reachable non-motion data. The two material extensions have
    # no accessor references. Other extensions require explicit handling.
    ext = doc.pop("extensionsUsed", [])
    require(
        set(ext) <= {"KHR_materials_emissive_strength", "KHR_materials_specular"},
        "New extension",
    )
    doc["animations"] = []
    remap(doc, refs, "accessors")
    remap(doc, view_refs, "bufferViews")
    if ext:
        doc["extensionsUsed"] = ext
    start = 28 + struct.unpack_from("<I", raw, 12)[0]
    buf = bytearray()
    for view in doc["bufferViews"]:
        offset = start + view.get("byteOffset", 0)
        view["byteOffset"] = len(buf)
        buf.extend(raw[offset : offset + view["byteLength"]])
        buf.extend(bytes(-len(buf) % 4))
    return buf


def accessor(doc, buf, values):
    a = np.ascontiguousarray(values, dtype="<f4")
    record = dict(bufferView=len(doc["bufferViews"]), componentType=5126, count=len(a))
    if a.ndim == 1:
        record.update(type="SCALAR", min=[float(a[0])], max=[float(a[-1])])
    else:
        record["type"] = {3: "VEC3", 4: "VEC4"}[a.shape[1]]
    doc["accessors"].append(record)
    doc["bufferViews"].append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes))
    buf.extend(a.tobytes())
    return len(doc["accessors"]) - 1


def add_clip(doc, buf, rig, name, t, data):
    time_id = accessor(doc, buf, t)
    channels, samplers = [], []
    for (bone, kind), values in data.items():
        target = dict(node=rig.ids[bone], path=kind)
        channels.append(dict(sampler=len(samplers), target=target))
        samplers.append(
            dict(
                input=time_id, output=accessor(doc, buf, values), interpolation="LINEAR"
            )
        )
    doc["animations"].append(dict(name=name, channels=channels, samplers=samplers))


def build_role(folder, role, source, bank, cfg):
    path = folder / (role + ".glb")
    raw, doc, array = read(duo.TARGET / path.name)
    target = Rig(doc, array)
    source.compatible(target)
    actions = catalog(doc)
    require(actions.keys() == bank.keys(), role)
    profile = body(role)
    base = body(MASTER)
    scale = gait_scale(base, profile, target.width / source.width, cfg["gait"])
    # Resolve local secondary curves before remapping the recipient's accessors.
    secondary = {}
    for name, (times, _, dense) in bank.items():
        if dense:
            clip = actions[name]
            extras = {}
            for ch in clip["channels"]:
                target_node = ch["target"]
                bone = doc["nodes"][target_node["node"]]["name"]
                if bone in CORE:
                    continue
                s = clip["samplers"][ch["sampler"]]
                require(
                    s.get("interpolation", "LINEAR") == "LINEAR"
                    and np.array_equal(array(s["input"]).ravel(), times),
                    name,
                )
                key = bone, target_node["path"]
                values = array(s["output"])
                require(
                    key not in extras
                    and len(values) == len(times)
                    and np.isfinite(values).all(),
                    key,
                )
                extras[key] = values
            secondary[name] = extras
    buf = geometry(doc, raw)
    expected = {}
    for name, (t, original, _) in bank.items():
        styled = original.copy()
        apply_profile(styled, t, name, base, profile, cfg["by_profile"])
        data = transfer(
            name, t, styled, source, target, scale, cfg["roles"][role].get(name, {})
        )
        expected[name] = data
        add_clip(doc, buf, target, name, t, data | secondary.get(name, {}))
    path.write_bytes(encode(doc, buf))
    _, out, arr = read(path)
    require(
        out["nodes"] == doc["nodes"] and list(catalog(out)) == list(bank),
        "Node or order drift",
    )
    target.compatible(Rig(out, arr))
    max_error = 0.0
    for name, clip in catalog(out).items():
        t, data = tracks(out, arr, clip, CORE)
        grid, original, _ = bank[name]
        require(
            np.array_equal(t, grid)
            and data.keys() == expected[name].keys()
            and all(np.array_equal(v, expected[name][key]) for key, v in data.items()),
            "Readback " + name,
        )
        if name in GAITS:
            max_error = max(
                max_error,
                float(
                    np.max(abs(sole_proxy(source, original) - sole_proxy(target, data)))
                ),
            )
    return dict(
        profile=profile,
        hip_width_m=target.width,
        gait_scale=scale.tolist(),
        max_gait_ankle_toe_difference_mm=1000 * max_error,
        sha256=hash_file(path),
    )


def inputs():
    return {
        p.name: hash_file(p)
        for p in [
            HERE / "shared_motion.py",
            HERE / "shared_motion_room.py",
            HERE / "shared_motion.json",
            OUT / "rig.json",
            *(HERE / "specs" / ("chr_" + k + ".json") for k in ROLES),
        ]
    }


def build():
    require(duo.check() == PLAYER, "Control drift")
    pins = inputs()
    source, bank, cfg = collect()
    with tempfile.TemporaryDirectory(dir=duo.BASE) as tmp:
        folder = Path(tmp)
        studio = (
            (duo.TARGET / "studio.js")
            .read_text(encoding="utf8")
            .replace("洛恩與葉 · 連續檢查 1230", "共用骨架 · 雨森 828C")
        )
        studio = duo.replace_once(
            studio,
            "meta.maleClips.includes(id)?'男性動捕重映射':'雨森原動作'",
            "'雨森 828C · 身形適配'",
        )
        (folder / "studio.js").write_bytes(studio.encode())
        subprocess.run(["node", "--check", str(folder / "studio.js")], check=True)
        (folder / "stage.json").write_text(json.dumps(dict(port=PORT)))
        runner = duo.replace_once(
            (duo.TARGET / "verify.cjs").read_text(encoding="utf8"),
            ":19856/",
            f":{PORT}/",
        )
        (folder / "verify.cjs").write_bytes(runner.encode())
        info = dict(
            inputs=pins,
            source=release.MANIFEST["inputs"][MASTER + ".glb"],
            player=hash_file(folder / "studio.js"),
            actions=len(bank),
            core=sorted(CORE),
            samples=sum(len(t) for t, _, _ in bank.values()),
            secondary=sum(dense for _, _, dense in bank.values()),
            roles={},
        )
        for role in ROLES:
            info["roles"][role] = build_role(folder, role, source, bank, cfg)
            print(role, info["roles"][role], flush=True)
        require(inputs() == pins, "Settings changed during build")
        receipt = folder / "motion.json"
        receipt.write_text(json.dumps(info, indent=2, allow_nan=False), encoding="utf8")
        DEST.mkdir(exist_ok=True)
        for p in list(folder.iterdir()):
            if p != receipt:
                p.replace(DEST / p.name)
        receipt.replace(DEST / receipt.name)


def check(live):
    info = json.loads((DEST / "motion.json").read_bytes())
    require(
        info["inputs"] == inputs()
        and info["source"] == release.MANIFEST["inputs"][MASTER + ".glb"],
        "Run --build first",
    )
    pins = {
        "studio.js": info["player"],
        **{role + ".glb": info["roles"][role]["sha256"] for role in ROLES},
    }
    for name, pin in pins.items():
        require(hash_file(DEST / name) == pin, name)
        if live:
            with urlopen(
                URL + name.replace(".glb", "-astra_fit.glb"), timeout=30
            ) as response:
                require(sha256(response.read()).hexdigest() == pin, "Served " + name)
    if live:
        with urlopen(URL, timeout=10) as response:
            require(
                response.url
                == URL
                + "character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit",
                "Redirect",
            )
    print(
        "Verified",
        info["actions"],
        "actions",
        info["samples"],
        "keys per role",
        URL,
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    for key in ("build", "serve", "live"):
        modes.add_argument("--" + key, action="store_true")
    args = parser.parse_args()
    if args.build:
        build()
    check(args.live)
    if args.serve:
        with duo.base.room(DEST) as server:
            for path in [
                *duo.base.RESOURCES.glob("*.bin"),
                duo.base.RESOURCES / "original.json",
                DEST / "motion.json",
            ]:
                server.room_overrides["/" + path.name] = path
            server.serve_forever()
