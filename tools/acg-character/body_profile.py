"""Bake the selected 19859 fitting models in metres. Preserve the sealed room."""

import argparse
import json
import struct
from pathlib import Path

import numpy as np

import stance_room as control
import support_ik as ik
from stance_room import b, m, require
from support_room import dump

DEST = control.DEST.with_name("body-profile-1229")
PORT = 19860
HERE = Path(__file__).resolve().parent


def bell(x, center, radius):
    # Compact support with zero slope at either end.
    return np.maximum(0, 1 - ((x - center) / radius) ** 2) ** 3


def contours(p, spec, rig):
    """Small radial offsets around the existing anatomy in the T pose."""
    x, y, z = p.T
    dx, dz = np.zeros_like(x), np.zeros_like(z)
    dy = dx.copy()
    # These gains tune the fitted art. They are not calibrated MPFB targets.
    bulk = spec["weight"] - 0.32
    tone = spec["muscle"] - 0.45
    waist = 0.108 * bulk * bell(y, 1.057, 0.177) * bell(x, 0, 0.405) * bell(z, 0, 0.365)
    dx += x * waist
    dz += z * waist
    ax = np.abs(x)
    for side, sign in zip(ik.SIDES, [1, -1]):

        def joint(name):
            return rig[side + name][:3, 3]

        hip, knee, foot = map(joint, ("UpperLeg", "LowerLeg", "Foot"))
        for top, end, center, width in [
            (hip, knee, 0.53, 0.155),
            (knee, foot, 0.33, 0.103),
        ]:
            axis = end + ((y - end[1]) / (top[1] - end[1]))[:, None] * (top - end)
            u, v = x - axis[:, 0], z - axis[:, 2]
            radius = np.hypot(u, v)
            gain = (0.082 * bulk + 0.125 * tone) * bell(
                y, top[1] * (1 - center) + end[1] * center, width
            )
            gain *= bell(radius, 0, 0.205) * bell(u, 0, 0.151)
            # The medial boundary must be continuous across both legs.
            gain *= np.clip(ax / 0.036, 0, 1) ** 2 * (x * sign > 0)
            dx += gain * u
            dz += gain * v
        shoulder, elbow = map(joint, ("UpperArm", "LowerArm"))
        u = y - shoulder[1]
        gain = (
            (0.058 * bulk + 0.108 * tone)
            * bell(x, (shoulder[0] + elbow[0]) / 2, 0.086)
            * bell(np.hypot(u, z), 0, 0.162)
        )
        dy += gain * u
        dz += gain * z
    return p + np.column_stack((dx, dy, dz))


def skin(g, a):
    (node,) = (n for n in g["nodes"] if n.get("name") == "Fitting surface")
    (p,) = g["meshes"][node["mesh"]]["primitives"]
    return p, a(p["attributes"]["POSITION"])[np.unique(a(p["indices"]))].astype(float)


def anatomy(g, a):
    p, q = skin(g, a)
    crown = q[q[:, 1].argmax()]
    sole = q[q[:, 1].argmin()]
    require(
        abs(crown[0]) < 0.04 and abs(crown[2]) < 0.1 and abs(sole[0]) > 0.06,
        "Check landmarks",
    )
    h = crown[1] - sole[1]

    def section(frac, leg=False):
        v = q[np.abs((q[:, 1] - sole[1]) / h - frac) < 0.003]
        if leg:
            v = v[v[:, 0] > 0]
        return np.ptp(v[:, [0, 2]], axis=0) * 100

    return dict(
        height_cm=h * 100,
        sole_m=sole,
        crown_m=crown,
        waist_xz_cm=section(0.635),
        thigh_xz_cm=section(0.41, True),
        calf_xz_cm=section(0.224, True),
    )


def bake(raw, g, a, profile):
    original = anatomy(g, a)
    k = profile["height_cm"] / original["height_cm"]
    require(0.93 < k < 1.07, "Unexpected height ratio")
    (s,) = g["skins"]
    ibm = a(s["inverseBindMatrices"])
    rig = dict(
        zip(
            [g["nodes"][i]["name"] for i in s["joints"]],
            np.linalg.inv(ibm.astype(float).reshape(-1, 4, 4).transpose(0, 2, 1)),
            strict=True,
        )
    )
    prim, _ = skin(g, a)
    body = prim["attributes"]["POSITION"]
    pos = set()
    delta = set()
    for mesh in g["meshes"]:
        for p in mesh["primitives"]:
            pos.add(p["attributes"]["POSITION"])
            delta.update(t["POSITION"] for t in p.get("targets", []))
    tracks = {
        c["samplers"][ch["sampler"]]["output"]
        for c in g["animations"]
        for ch in c["channels"]
        if ch["target"]["path"] == "translation"
    }
    require(not pos & delta and not (pos | delta) & tracks, "Aliased accessors")

    def bounds(i):
        for label, fn in [("min", np.min), ("max", np.max)]:
            if label in g["accessors"][i]:
                g["accessors"][i][label] = fn(a(i), axis=0).tolist()

    for i in sorted(pos):
        v = a(i)
        old = v.astype(float)
        new = contours(old, profile, rig)
        if i == body:
            # Transport normals with the inverse transpose of the contour map.
            normals = a(prim["attributes"]["NORMAL"])
            jac = np.stack(
                [
                    (contours(old + step, profile, rig) - new) / 1e-6
                    for step in np.eye(3) * 1e-6
                ],
                1,
            )
            nn = np.linalg.solve(jac, normals[..., None])[..., 0]
            normals[:] = nn / np.maximum(
                1e-12, np.linalg.norm(nn, axis=1, keepdims=True)
            )
            sv = np.linalg.svd(jac, compute_uv=False)
            strain = [sv.min(), sv.max()]
            require(
                sv.min() > 0.94 and sv.max() < 1.06 and np.min(np.linalg.det(jac)) > 0,
                "Local strain",
            )
            require(
                np.array_equal(
                    new[(old[:, 1] > 1.398) & (abs(old[:, 0]) < 0.13)],
                    old[(old[:, 1] > 1.398) & (abs(old[:, 0]) < 0.13)],
                ),
                "Head changed",
            )
        v[:] = new * k
        bounds(i)
    for i in delta | tracks:
        a(i)[:] *= k
        bounds(i)
    for n in g["nodes"]:
        if "translation" in n:
            n["translation"] = (np.array(n["translation"]) * k).tolist()
    ibm[:, 12:15] *= k
    g["scenes"][0]["extras"]["metresPerFitUnit"] = k
    return dict(
        before=original,
        after=anatomy(g, a),
        linear_scale=k,
        local_stretch=strain,
        positions=len(pos),
        morphs=len(delta),
        translations=len(tracks),
    )


def variants(bank, role, name, style, tracks):
    result = tracks.copy()
    for bone, values in bank[role][name][style].items():
        result[bone, "rotation"] = np.asarray(values, dtype="<f4").reshape(-1, 4)
    return result


def verify_role(path, role, bank, profile):
    raw, g, a = b.read(path)
    prev, src, old = b.read(control.DEST / path.name)

    def view(buf, idx):
        v = g["bufferViews"][g["accessors"][idx]["bufferView"]]
        start = 28 + struct.unpack_from("<I", buf, 12)[0] + v.get("byteOffset", 0)
        return memoryview(buf)[start : start + v["byteLength"]]

    rig, fields, surfaces, shoes = ik.measure(g, a)
    ref, _, old_surfaces, old_shoes = ik.measure(src, old)
    ref.compatible(rig)
    k = g["scenes"][0]["extras"]["metresPerFitUnit"]
    require(abs(fields["height_cm"] - profile["height_cm"]) < 0.00003, role)
    for mesh in g["meshes"]:
        for p in mesh["primitives"]:
            attrs = p["attributes"]
            for key in ["JOINTS_0", "WEIGHTS_0", "TEXCOORD_0"]:
                if key in attrs:
                    require(view(raw, attrs[key]) == view(prev, attrs[key]), key)
            require(np.array_equal(a(p["indices"]), old(p["indices"])), "Topology")
    require(g["animations"] == src["animations"], role)
    stats = {}
    keys = 0
    for name, c in b.catalog(g).items():
        t, d = m.tracks(g, a, c, b.CORE)
        grid, o = m.tracks(src, old, c, b.CORE)
        keys += len(t)
        require(np.array_equal(t, grid), name)
        for key, val in d.items():
            if key[1] == "translation":
                require(np.allclose(val, o[key] * k, atol=1e-6), key)
            else:
                require(np.array_equal(val, o[key]), key)
        if name not in control.FOCUS | {"chr_idle"}:
            continue
        stats[name] = {}
        for style in ik.STYLES:
            v = variants(bank, role, name, style, d) if name in control.FOCUS else d
            w = variants(bank, role, name, style, o) if name in control.FOCUS else o
            get = ik.pose(rig, v)
            before = ik.pose(ref, w)
            stats[name][style] = {}
            for side in ik.SIDES:
                rot, ankle = get(side + "Foot")
                rot0, ankle0 = before(side + "Foot")
                roll = np.degrees((rot0.inv() * rot).magnitude()).max()
                error = np.max(abs(ankle - ankle0 * k)) * 1000
                require(roll < 1e-4 and error < 0.01, (name, roll, error))
                y = ik.floor(get, surfaces[style, side]) * 1000
                prior = ik.floor(before, old_surfaces[style, side]) * 1000
                require(np.max(abs(y - k * prior)) < 0.02, (name, style, side))
                stats[name][style][side] = dict(
                    before_mm=prior, after_mm=y, roll_deg=roll, ankle_error_mm=error
                )
    require(keys == 19321, "Native keys")
    return dict(
        shoes=shoes, prior_shoes=old_shoes, rig=fields, contacts=stats, keys=keys
    )


def build():
    control.check(False)
    DEST.mkdir(exist_ok=False)
    out = DEST / "acceptance"
    out.mkdir()
    studio = (control.DEST / "studio.js").read_text(encoding="utf8")
    bank = json.loads(studio.split(" const supportData=")[1].split(";")[0])
    inputs = {
        p.name: b.hash_file(p)
        for p in [Path(__file__), HERE / "body_units.js", HERE / "shared_motion.json"]
    }
    info = dict(
        inputs=inputs, control=b.hash_file(control.DEST / "motion.json"), roles={}
    )
    for role in m.ROLES:
        spec = m.body(role)
        path = DEST / (role + ".glb")
        base = control.DEST / path.name
        path.write_bytes(base.read_bytes())
        require(b.hash_file(path) == b.hash_file(base), role)
        raw, g, a = b.read(path)
        metrics = bake(raw, g, a, spec)
        binary = raw[28 + struct.unpack_from("<I", raw, 12)[0] :]
        path.write_bytes(b.encode(g, binary))
        measurements = verify_role(path, role, bank, spec)
        info["roles"][role] = dict(
            profile=spec,
            spec_sha256=b.hash_file(HERE / "specs" / ("chr_" + role + ".json")),
            source=b.hash_file(base),
            sha256=b.hash_file(path),
            **metrics,
        )
        (out / (role + ".json")).write_text(dump(measurements))
        print(role, dump(metrics), flush=True)
    write_player(studio, info)


def write_player(studio, info):
    unit = (HERE / "body_units.js").read_text(encoding="utf8")
    (DEST / "studio.js").write_bytes(
        b.duo.replace_once(
            studio.replace("828C IK XZ", "828C IK XZ · 體態 1229"),
            "\ndocument.addEventListener('DOMContentLoaded', () => {",
            "\n" + unit + "\ndocument.addEventListener('DOMContentLoaded', () => {",
        ).encode()
    )
    info["player"] = b.hash_file(DEST / "studio.js")
    (DEST / "stage.json").write_text(dump(dict(port=PORT)))
    (DEST / "verify.cjs").write_bytes(
        (control.DEST / "verify.cjs").read_bytes().replace(b":19859/", b":19860/")
    )
    (DEST / "motion.json").write_text(dump(info))


def main():
    parser = argparse.ArgumentParser()
    for mode in ["build", "live", "serve"]:
        parser.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    if args.build:
        build()
    info = json.loads((DEST / "motion.json").read_bytes())
    require(
        b.hash_file(control.DEST / "motion.json") == info["control"], "Control changed"
    )
    for role, entry in info["roles"].items():
        require(
            b.hash_file(HERE / "specs" / ("chr_" + role + ".json"))
            == entry["spec_sha256"],
            role,
        )
    with control.patch.multiple(
        control.vertical, DEST=DEST, PORT=PORT, URL=f"http://127.0.0.1:{PORT}/"
    ):
        control.vertical.check(args.live)
    if args.serve:
        with b.duo.base.room(DEST) as server:
            for p in [
                *b.duo.base.RESOURCES.glob("*.bin"),
                b.duo.base.RESOURCES / "original.json",
                DEST / "motion.json",
            ]:
                server.room_overrides["/" + p.name] = p
            server.serve_forever()


if __name__ == "__main__":
    main()
