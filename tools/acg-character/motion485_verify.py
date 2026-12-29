"""Paired bare-surface inspection and provenance for the 485 ledge climb."""

import json
import argparse
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R
from motion485_climb import STAGE, MODEL, read, CLIP, OUT, SIDES, source, fk
from motion434_screen import skin_mesh
from motion445_skin import classify, test
from motion432_fist import tile_view
from motion431_legs import rotate
from motion432_extra import plane
from motion430_free import axis_rotation
from motion429_hands import BASE
from motion432_extra import unit


def limb_metrics(q, m, d, j, inv):
    summary = {}
    for s in SIDES:
        a, b, c = [s + k for k in ("UpperArm", "LowerArm", "Hand")]
        axis = unit(
            np.einsum("nji,nj->ni", d[b][:, :3, :3], m[c][:, :3, 3] - m[b][:, :3, 3])
        )

        def G(k):
            return R.from_matrix(d[k][:, :3, :3])

        _, roll = axis_rotation(G(a).inv() * G(b), axis)
        swing, twist = axis_rotation(G(b).inv() * G(c), axis)
        bend, offset = plane(m, inv, s)
        palm = np.rad2deg(np.arccos(d[c][:, 1, 1].clip(-1, 1)))

        def jump(k):
            r = R.from_quat(q[k])
            v = np.degrees((r[1:] * r[:-1].inv()).magnitude())
            return [float(v.max()), int(v.argmax() + 1)]

        summary[s] = dict(
            roll_peak_deg=float(np.degrees(abs(roll).max())),
            wrist_peak_deg=float(np.degrees(swing.magnitude().max())),
            axial_peak_deg=float(np.degrees(abs(twist).max())),
            bend_deg=[float(bend.min()), float(bend.max())],
            elbow_plane_error_deg=float(abs(offset[16:52]).max()),
            palm_down_deg=palm[24:54].round(2).tolist(),
            peak_step={k: jump(k) for k in (a, b, c)},
            wrist_relative_to_hips=(m[c][:, :3, 3] - q["hip"]).round(6).tolist(),
        )
        print(
            s,
            {
                k: v
                for k, v in summary[s].items()
                if k not in ("palm_down_deg", "wrist_relative_to_hips")
            },
            flush=True,
        )
    return summary


def compare(doc, arr, version, frames, images=False):
    q, inv, j = source(doc, arr)
    if version == "485":
        patch = dict(np.load(OUT / (CLIP + ".npz")))
        q.update(patch)
    mounted = version == "mounted"
    if mounted:
        for k, data in j.items():
            q[k] = data[:, 3:]
        q["time"] = q["time"][:-1]
        q["hip"] = q["hip"][:-1]
    m, d = fk(doc, arr, q)
    summary = limb_metrics(q, m, d, j, inv)
    names, x, n, c, faces, idx, w = skin_mesh(doc, arr)
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(b) for b in tags])
    groups = {
        b: faces[(label[faces] == b).any(1)]
        for b in ("Left", "Right", "Trunk", "Head", "LeftLeg", "RightLeg")
    }
    pairs = [
        (s, k) for s in SIDES for k in ("Trunk", "Head", "LeftLeg", "RightLeg")
    ] + [("Left", "Right")]
    groups["bothFeet"] = faces[
        np.isin(tags[faces], ["LeftFoot", "RightFoot", "LeftToes", "RightToes"]).any(1)
    ]
    pairs += [(s, "bothFeet") for s in SIDES]
    for s in SIDES:
        groups[s + "UpperArm"] = faces[(tags[faces] == s + "UpperArm").any(1)]
        pairs.extend([(s + "UpperArm", k) for k in ("LeftLeg", "RightLeg")])
    hits = {}
    if images:
        sheet = Image.new("RGB", (336 * 4, 196 * len(frames)), (12, 16, 24))
        pen = ImageDraw.Draw(sheet)
    for row, i in enumerate(frames):
        mats = np.stack([d[b][i, :3] for b in names])
        mm = np.einsum("ntij,nt->nij", mats[idx], w)
        v = np.einsum("nij,nj->ni", mm[:, :, :3], x) + mm[:, :, 3]
        if not images:
            tri = {k: v[t] for k, t in groups.items()}
            for a, b in pairs:
                score = test(tri[a], tri[b])
                if score:
                    hits.setdefault(a + "-" + b, {})[i] = score
        else:
            normal = np.einsum("nij,nj->ni", mm[:, :, :3], n)
            center = m["Hips"][i, :3, 3] + [0, 0.21, 0.13]
            wrist = m["RightHand"][i, :3, 3]
            left = m["LeftHand"][i, :3, 3]
            for col, (yaw, tilt, at, span) in enumerate(
                [
                    (0, 0, center, 1.98),
                    (-90, 0, center, 1.98),
                    (-50, -18, wrist, 0.53),
                    (42, -8, left, 0.53),
                ]
            ):
                rot = rotate("y", yaw) @ rotate("x", tilt)
                local = (
                    faces
                    if col < 2
                    else faces[(np.max(abs(v - at), 1) < 0.26)[faces].any(1)]
                )
                tile = tile_view(
                    (v - at) * (0.185 / span),
                    normal,
                    (None, local, c),
                    rot[:, 0],
                    rot[:, 2],
                    np.zeros(3),
                )
                sheet.paste(tile, (col * 336, row * 196))
                pen.text(
                    (col * 336 + 4, row * 196 + 5),
                    version + " key " + str(i),
                    fill="white",
                )
    if images:
        sheet.save(OUT / (version + ".jpg"), quality=92)
    else:
        print(version, hits, flush=True)
        (OUT / (version + "_full.json")).write_text(
            json.dumps(
                dict(frames=list(frames), summary=summary, crossings=hits), indent=2
            ),
            encoding="utf8",
        )


def provenance():
    rows = {}
    for k, path in [
        ("Mesh2Motion", "Batch53_Expansion_OpenSource_CC0/chr_ledge_climb_up.glb"),
        ("drive83", "v5_0_unified_62b/Batch53_M2M_62b/chr_ledge_climb_up_combined.glb"),
    ]:
        _, d, a = read(BASE / "astraArt18/fitting/drive83/cache" / path)
        anim = d["animations"][0]
        for channel in anim["channels"]:
            name = d["nodes"][channel["target"]["node"]].get("name")
            if channel["target"]["path"] == "translation" and name in (
                "Root",
                "Hips",
                "pelvis",
            ):
                rows[k + "_" + name] = (
                    a(anim["samplers"][channel["sampler"]]["output"]).round(6).tolist()
                )
    (OUT / "provenance.json").write_text(json.dumps(rows, indent=2), encoding="utf8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="485", choices=["485", "raw", "mounted"])
    ap.add_argument("--views", action="store_true")
    ap.add_argument("--frames", type=int, nargs="+")
    args = ap.parse_args()
    _, doc, arr = read(STAGE / MODEL)
    provenance()
    frames = args.frames or (
        [12, 16, 24, 27, 34, 40, 44, 48, 52, 56, 62]
        if args.views
        else range(104 if args.version == "mounted" else 105)
    )
    compare(doc, arr, args.version, frames, args.views)
