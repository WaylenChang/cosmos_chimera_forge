"""Audit non-IK tracks, visual assets and bounds for the three physical builds."""

import json
import struct
import numpy as np
from body_ground import DEST, ACTIONS, LEGS
from body_profile import b, control, m, require, skin


def test_role(role):
    path = role + ".glb"
    raw, src, old = b.read(control.DEST / path)
    baked, g, a = b.read(DEST / path)

    k = g["scenes"][0]["extras"]["metresPerFitUnit"]
    require(g["animations"] == src["animations"] and g["skins"] == src["skins"], role)
    require(len(g["animations"]) == 158, role)
    clean = []
    keys = 0
    for clip in g["animations"]:
        name = clip["name"]
        t = a(clip["samplers"][0]["input"])
        keys += len(t)
        for ch in clip["channels"]:
            sampler = clip["samplers"][ch["sampler"]]
            node = g["nodes"][ch["target"]["node"]]["name"]
            kind = ch["target"]["path"]
            i = sampler["output"]
            require(np.array_equal(a(sampler["input"]), old(sampler["input"])), name)
            if name in ACTIONS and node in LEGS and kind == "rotation":
                if name == "chr_jump":
                    require(np.array_equal(old(i)[10:22], a(i)[10:22]), "flight")
                continue
            if kind == "translation":
                require(np.max(abs(a(i) - old(i) * k)) < 1e-6, name)
            else:
                require(np.array_equal(a(i), old(i)), (name, node, kind))
        if name not in ACTIONS:
            clean.append(name)
    require(len(clean) == 152 and "chr_talk_gesture" in clean, "Clean control")
    rig = m.Rig(g, a)
    ref = m.Rig(src, old)
    rig.compatible(ref)
    drift = max(
        np.linalg.norm(rig.offset(n) - ref.offset(n) * k) * 1000 for n in rig.ids
    )
    require(drift < 0.002, drift)
    prim, _ = skin(g, a)
    i = prim["attributes"]["POSITION"]
    x = old(i)
    face = (x[:, 1] > 1.398) & (abs(x[:, 0]) < 0.13)
    require(np.max(abs(x[face] * k - a(i)[face])) < 1e-6, "Head")
    for mesh in g["meshes"]:
        for pr in mesh["primitives"]:
            for block in [pr["attributes"], *pr.get("targets", [])]:
                idx = block["POSITION"]
                val = a(idx)
                require(np.all(np.isfinite(val)), idx)
                for key, fn in [("min", np.min), ("max", np.max)]:
                    if key in g["accessors"][idx]:
                        require(
                            np.array_equal(fn(val, axis=0), g["accessors"][idx][key]),
                            idx,
                        )

    def view(buf, index):
        v = g["bufferViews"][index]
        start = 28 + struct.unpack_from("<I", buf, 12)[0] + v.get("byteOffset", 0)
        return memoryview(buf)[start : start + v["byteLength"]]

    require(
        src.get("images") == g.get("images")
        and src.get("textures") == g.get("textures"),
        role,
    )
    for im in g.get("images", []):
        if "bufferView" in im:
            require(view(raw, im["bufferView"]) == view(baked, im["bufferView"]), role)
    return dict(
        role=role,
        all_keys=keys,
        clean_clips=clean,
        joint_error_mm=drift,
        facial_vertices=int(face.sum()),
        textures=len(g.get("textures", [])),
    )


if __name__ == "__main__":
    rows = [test_role(role) for role in m.ROLES]
    (DEST / "acceptance/invariants.json").write_text(json.dumps(rows, indent=2))
    for r in rows:
        print(
            r["role"],
            r["all_keys"],
            len(r["clean_clips"]),
            r["joint_error_mm"],
            r["facial_vertices"],
        )
