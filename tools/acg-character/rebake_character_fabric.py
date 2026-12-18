"""Bake constrained fabric modes into ordinary glTF weights channels. Run from current/."""

import hashlib
import json
import struct
import sys
from pathlib import Path as P

import numpy as np

from human_deformation import read


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def unit(x):
    return x / np.maximum(1e-9, np.linalg.norm(x, axis=-1, keepdims=True))


def rot(q):
    x, y, z, w = unit(q).T
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    ).transpose(2, 0, 1)


def ramp(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def modes(n, p):
    x, y, z = p.T
    left = ramp((x + 0.045) / 0.09)
    v = np.stack([x, y * 0, z], 1)
    if n in [
        "Pleats",
        "Silk.001",
        "Apron",
        "Wear_shorts",
        "ShortsWaist",
        "L_ShortLeg",
        "R_ShortLeg",
    ]:
        h, low = {
            "Pleats": (0.99, 0.79),
            "Silk.001": (1.03, 0.82),
            "Apron": (1.02, 0.83),
            "Wear_shorts": (0.90, 0.61),
            "ShortsWaist": (0.975, 0.82),
        }.get(n, (0.84, 0.783))
        if n in ["Wear_shorts", "L_ShortLeg", "R_ShortLeg"]:
            v[:, 0] -= 0.09 * (2 * left - 1)
        a = ramp((h - y) / (h - low))
        if n == "Wear_shorts":
            a *= ramp((0.13 - abs(x)) / 0.035) + 0.15
        if n == "Apron":
            v[:, 2] = abs(z)
        return [
            unit(v) * a[:, None] * s[:, None]
            for s in (
                [left, 1 - left]
                if n in ["Pleats", "Wear_shorts", "ShortsWaist"]
                else [np.ones_like(x)]
            )
        ]
    if n in ["Kosode", "Wear_jacket", "L_RolledSleeve", "R_RolledSleeve"]:
        a = ramp((abs(x) - 0.14) / 0.15)
        if n == "Kosode":
            a *= ramp((1.28 - y) / 0.25)
        cy = 1.25 if n == "Kosode" else 1.34 if n == "Wear_jacket" else 1.22
        sleeve = unit(np.stack([x * 0, y - cy, z], 1)) * a[:, None]
        m = (
            [sleeve * left[:, None], sleeve * (1 - left[:, None])]
            if n in ["Kosode", "Wear_jacket"]
            else [sleeve]
        )
        if n == "Wear_jacket":
            m.append(unit(v) * ramp((1.16 - y) / 0.17)[:, None])
        return m
    if n in ["Sock", "Wear_socks", "Glove", "Wear_gloves"]:
        if "love" in n:
            v = np.stack([x * 0, y - (1.34 if n.startswith("Wear") else 1.24), z], 1)
            a = ramp((0.58 - abs(x)) / 0.09)
        else:
            v[:, 0] -= 0.09 * (2 * left - 1)
            a = ramp((y - 0.12) / 0.15)
        return [unit(v) * a[:, None]]
    if n.startswith(("L_Sock", "R_Sock")):
        v[:, 0] -= 0.09 * (2 * left - 1)
        return [unit(v) * ramp((y - 0.14) / 0.09)[:, None]]
    if n == "Obi":
        return [unit(v) * ramp((1.13 - y) / 0.08)[:, None]]
    if n in ["Bodice", "Wear_shirt", "Charcoal cropped tank", "Neckerchief"]:
        return [unit(v) * ramp((1.24 - y) / 0.18)[:, None]]
    return []


def solve(src, path):
    if not __debug__ or (path / src.name).resolve() == src.resolve():
        raise ValueError("Validation and separate output required")
    b, g, acc = read(src)
    nodes = g["nodes"]
    skin = g["skins"][0]
    joints = skin["joints"]
    names = [nodes[i]["name"] for i in joints]
    bind = g["accessors"][skin["inverseBindMatrices"]]
    view = g["bufferViews"][bind["bufferView"]]
    start = 28 + struct.unpack_from("<I", b, 12)[0]
    inv = (
        np.frombuffer(
            b,
            "<f4",
            len(joints) * 16,
            start + view.get("byteOffset", 0) + bind.get("byteOffset", 0),
        )
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
    )
    blob = bytearray(b[start : start + g["buffers"][0]["byteLength"]])

    def add(values, dim=1):
        values = np.asarray(values, "<f4").reshape(-1, dim)
        assert np.isfinite(values).all()
        blob.extend(bytes((-len(blob)) % 4))
        g["bufferViews"].append(
            dict(buffer=0, byteOffset=len(blob), byteLength=values.nbytes)
        )
        g["accessors"].append(
            dict(
                bufferView=len(g["bufferViews"]) - 1,
                componentType=5126,
                count=len(values),
                type="VEC3" if dim == 3 else "SCALAR",
                min=values.min(0).tolist(),
                max=values.max(0).tolist(),
            )
        )
        blob.extend(values.tobytes())
        return len(g["accessors"]) - 1

    parent = {k: i for i, n in enumerate(nodes) for k in n.get("children", [])}
    groups = []
    channels = {}
    done = set()
    limits = []
    for i, n in enumerate(nodes):
        if "mesh" not in n:
            continue
        name = n["name"]
        nm = len(modes(name, np.ones((1, 3))))
        if not nm:
            continue
        meshes = list(
            dict.fromkeys([n["mesh"]] + n.get("extras", {}).get("wardrobeMeshes", []))
        )
        old = len(g["meshes"][n["mesh"]]["primitives"][0].get("targets", []))
        targets = g["meshes"][n["mesh"]].get("extras", {}).get("targetNames", [])
        existing = [k for k, v in enumerate(targets) if v.startswith("Fabric16_")]
        if existing:
            if existing != list(range(old - nm, old)):
                raise ValueError((name, existing))
            old -= nm
            if "weights" in n:
                n["weights"] = n["weights"][:old]
        samples = []
        amp = (
            0.0045
            if name in ["Pleats", "Apron", "Kosode", "Silk.001"]
            else 0.0026
            if name in ["Wear_jacket", "Wear_shorts", "Neckerchief"]
            else 0.00065
            if "ock" in name or "love" in name or name == "Obi"
            else 0.00145
        )
        for mid in meshes:
            if mid in done:
                raise ValueError(name)
            done.add(mid)
            m = g["meshes"][mid]
            if existing:
                ids = m["extras"]["targetNames"]
                if ids[old:] != targets[old:]:
                    raise ValueError((name, mid))
                m["extras"]["targetNames"] = ids[:old]
                m["weights"] = m["weights"][:old]
                for p in m["primitives"]:
                    p["targets"] = p["targets"][:old]
            for pr in m["primitives"]:
                x = pr["attributes"]
                pos = acc(x["POSITION"])
                js = acc(x["JOINTS_0"])
                ws = acc(x["WEIGHTS_0"])
                target = pr.setdefault("targets", [])
                assert len(target) == old
                normals = bool(old and "NORMAL" in target[0])
                ds = np.stack(modes(name, pos), 1)
                samples.append((pos, js, ws, ds))
                for direction in ds.transpose(1, 0, 2):
                    item = {"POSITION": add(direction * amp, 3)}
                    if normals:
                        item["NORMAL"] = add(np.zeros_like(pos), 3)
                    target.append(item)
            m["weights"] = m.get("weights", [0.0] * old) + [0.0] * nm
            m.setdefault("extras", {}).setdefault(
                "targetNames", ["pose" + str(k) for k in range(old)]
            ).extend(["Fabric16_" + str(k) for k in range(nm)])
        if "weights" in n:
            n["weights"] += [0.0] * nm
        channels[i] = (old, len(groups), nm)
        pos, js, ws, ds = [np.vstack(arr) for arr in zip(*samples)]
        for k in range(nm):
            d = ds[:, k]
            power = np.linalg.norm(d, axis=1)
            ids = np.where(power > max(0.001, power.max() * 0.48))[0]
            if not len(ids):
                raise ValueError((name, k, power.max()))
            ids = ids[np.linspace(0, len(ids) - 1, 32).astype(int)]
            groups.append((pos[ids], js[ids], ws[ids], d[ids]))
            limits.append(amp)
    print(
        src.name, "modes", len(groups), [nodes[i]["name"] for i in channels], flush=True
    )
    pos, js, ws, ds = [np.stack(v) for v in zip(*groups)]
    limits = np.array(limits)
    stats = []
    path.mkdir(exist_ok=True, parents=True)
    # Precompute homogeneous influences for all samples, including alternate cuts.
    basis = np.zeros((len(groups), 32, len(joints), 4, 2), "f")
    for influence in range(4):
        rows = np.indices(js.shape[:2])
        q = js[:, :, influence]
        w = ws[:, :, influence]
        basis[rows[0], rows[1], q, :, 0] += (
            np.concatenate([pos, np.ones_like(pos[:, :, :1])], axis=2) * w[:, :, None]
        )
        basis[rows[0], rows[1], q, :3, 1] += ds * w[:, :, None]
    used = np.where(abs(basis).sum((0, 1, 3, 4)) > 0)[0]
    basis = basis[:, :, used].transpose(2, 3, 0, 1, 4).reshape(len(used) * 4, -1)
    for ci, c in enumerate(g["animations"]):

        def sample(ch):
            return c["samplers"][ch["sampler"]]

        inputs = c["samplers"][0]["input"]
        t = acc(inputs).ravel()
        N = len(t)
        data = {
            (ch["target"]["node"], ch["target"]["path"]): acc(sample(ch)["output"])
            for ch in c["channels"]
            if ch["target"]["path"] != "weights"
        }
        worlds = {}

        def world(i):
            if i in worlds:
                return worlds[i]
            n = nodes[i]
            M = np.broadcast_to(np.eye(4, dtype="f"), (N, 4, 4)).copy()

            def get(k, d):
                return data.get((i, k), np.asarray(n.get(k, d), "f")[None])

            M[:, :3, :3] = (
                rot(get("rotation", [0, 0, 0, 1])) * get("scale", [1, 1, 1])[:, None, :]
            )
            M[:, :3, 3] = get("translation", [0, 0, 0])
            if i in parent:
                M = world(parent[i]) @ M
            worlds[i] = M
            return M

        mat = np.stack([world(joints[index]) @ inv[index] for index in used], axis=1)
        x, d = (
            (mat[:, :, :3, :].transpose(0, 2, 1, 3).reshape(N * 3, -1) @ basis)
            .reshape(N, 3, len(groups), 32, 2)
            .transpose(4, 0, 2, 3, 1)
        )
        # Project material acceleration into pinned radial modes. Use substeps for stiff hems.
        offset = np.zeros((N, len(groups)))
        vel = np.zeros(len(groups))
        hit = 0
        if N > 2:
            dt = np.diff(t)
            assert dt.min() > 0
            accel = (
                np.diff(np.diff(x, axis=0) / dt[:, None, None, None], axis=0)
                / ((dt[:-1] + dt[1:]) * 0.5)[:, None, None, None]
            )
            force = np.sum(
                (np.array([0, -0.95, 0]) - np.clip(accel, -18, 18) * 0.31) * d[1:-1],
                axis=(2, 3),
            ) / np.maximum(1e-6, (d[1:-1] ** 2).sum((2, 3)))
            for f in range(1, N - 1):
                step = dt[f - 1] / 4
                u = offset[f - 1].copy()
                for _ in range(4):
                    vel += step * (force[f - 1] - 34 * vel - 520 * u)
                    u = np.clip(u + vel * step, -limits * 0.22, limits)
                offset[f] = u
            # Reject added movement toward animated body capsules at support contacts.
            for a, z, r in [("Hips", "Chest", 0.081)] + (
                [(f"UpperLeg.{s}", f"LowerLeg.{s}", 0.057) for s in "LR"]
                + [(f"UpperArm.{s}", f"LowerArm.{s}", 0.034) for s in "LR"]
                if "roen" in src.name
                else [
                    (s + "UpperLeg", s + "LowerLeg", 0.055) for s in ("Left", "Right")
                ]
                + [(s + "UpperArm", s + "LowerArm", 0.03) for s in ("Left", "Right")]
            ):

                def center(k):
                    return world(joints[names.index(k)])[:, None, None, :3, 3]

                u = center(a)
                v = center(z) - u
                rel = x - u
                gap = rel - v * np.clip(
                    (rel * v).sum(3, keepdims=True)
                    / np.maximum(1e-8, (v * v).sum(3, keepdims=True)),
                    0,
                    1,
                )
                dist = np.linalg.norm(gap, axis=3)
                slope = (gap * d).sum(3) / np.maximum(dist, 1e-6)
                inward = slope * offset[:, :, None]
                scale = np.where(
                    inward < -0.00001,
                    np.maximum(dist - r, 0) / np.maximum(-inward, 1e-8),
                    1,
                ).min(2)
                hit += int((scale < 1).sum())
                offset *= np.minimum(1, scale)
            fade = np.minimum(1, np.minimum(t, t[-1] - t) / 0.105)
            offset *= fade[:, None]
        assert np.isfinite(offset).all() and not offset[[0, -1]].any()
        stats.append(
            dict(
                clip=c["name"],
                frames=N,
                seconds=float(t[-1]),
                peak_mm=float(abs(offset).max() * 1000),
                contacts=hit,
            )
        )
        for node, (old, k, count) in channels.items():
            ch = next(
                (
                    v
                    for v in c["channels"]
                    if v["target"] == dict(node=node, path="weights")
                ),
                None,
            )
            if ch:
                sm = sample(ch)
                assert np.array_equal(acc(sm["input"]).ravel(), t)
                prev = acc(sm["output"]).reshape(N, -1)[:, :old]
            else:
                prev = np.zeros((N, old))
            out = add(np.column_stack([prev, (offset / limits)[:, k : k + count]]))
            sm = dict(input=inputs, output=out, interpolation="LINEAR")
            if ch:
                ch["sampler"] = len(c["samplers"])
            else:
                c["channels"].append(
                    dict(
                        sampler=len(c["samplers"]),
                        target=dict(node=node, path="weights"),
                    )
                )
            c["samplers"].append(sm)
        if ci % 20 == 0:
            print(src.stem, ci, c["name"], flush=True)
    g["buffers"][0]["byteLength"] = len(blob)
    g["asset"].get("extras", {}).pop("unusedSurface", None)
    g["asset"].setdefault("extras", {})["fabricBake16"] = {
        "source": sha(src),
        "slots": [nodes[i]["name"] for i in channels],
    }
    head = json.dumps(
        g, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode()
    head += b" " * ((-len(head)) % 4)
    out = path / src.name
    blob.extend(bytes((-len(blob)) % 4))
    out.write_bytes(
        struct.pack(
            "<5I", 0x46546C67, 2, 28 + len(head) + len(blob), len(head), 0x4E4F534A
        )
        + head
        + struct.pack("<II", len(blob), 0x004E4942)
        + blob
    )
    _, check, readback = read(out)
    for c in check["animations"]:
        for node, (old, k, count) in channels.items():
            (ch,) = [
                a
                for a in c["channels"]
                if a["target"] == dict(node=node, path="weights")
            ]
            sm = c["samplers"][ch["sampler"]]
            w = readback(sm["output"]).reshape(len(readback(sm["input"])), old + count)
            assert np.isfinite(w).all() and not w[[0, -1], old:].any()
    if not stats or not any(r["peak_mm"] > 0 for r in stats):
        raise ValueError("No dynamic fabric displacement")
    (path / (src.stem + "-bake.json")).write_text(
        json.dumps(
            dict(
                source=sha(src),
                result=sha(out),
                controls={nodes[i]["name"]: v for i, v in channels.items()},
                clips=stats,
            ),
            indent=1,
        ),
        encoding="utf8",
    )
    print("VERIFIED", out, len(stats), flush=True)


if __name__ == "__main__":
    src, path = map(P, sys.argv[1:])
    if not __debug__ or (path / src.name).resolve() == src.resolve():
        raise RuntimeError("Requires validation and isolated output")
    solve(src, path)
