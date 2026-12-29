"""Trace thumb support and counter rearward thumb extension on the perfect block only."""

import hashlib
import json
import numpy as np
from scipy.spatial import cKDTree, ConvexHull
from human_deformation import read
import motion429_hands as h
from motion429_rig import require
from motion430_axe import tool_hits
from motion430_fist import hand_pose, surface, candidates, intersections, deform
from motion433_grip import grip, geometry
from motion433_guard import NAME
from motion433_stage import STAGE, MODEL, META


OUT = h.BASE / "motion436"
# Vectors in the mirrored hand basis. Base opposition brings the MCP up to
# the palm. The second joint folds down across the handle, above the index.
THUMB = ((-1, 25, 11), (8, 23, -18), (12, 7, -3))


def correct(doc, arr, clips):
    _, inv, _ = h.rig(doc, arr)
    t, hips, old = clips[NAME]
    require(len(t) == 22, "Unexpected perfect block length")
    new = dict(old)
    for side in h.SIDES:
        angles = hand_pose(side, inv, thumb=THUMB)
        for segment in h.LINKS:
            k = side + "Thumb" + segment
            require(np.max(abs(old[k] - old[k][0])) < 1e-5, "Variable finger track")
            new[k] = np.tile(angles[k], (len(t), 1)).astype("<f4")
    return {**clips, NAME: (t, hips, new)}


def extract(doc, arr):
    (action,) = [a for a in doc["animations"] if a["name"] == NAME]
    q = {}
    for channel in action["channels"]:
        key = doc["nodes"][channel["target"]["node"]]["name"]
        s = action["samplers"][channel["sampler"]]
        if channel["target"]["path"] == "rotation":
            q[key] = arr(s["output"])
        else:
            require(key == "Hips", "Unexpected translation")
            hips = arr(s["output"])
            t = arr(s["input"]).reshape(-1)
    return {NAME: (t, hips, q)}


def traces(doc, arr, side, old, new):
    order, inv, _ = h.rig(doc, arr)
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]

    def mesh(name):
        (node,) = [n for n in doc["nodes"] if n.get("name") == name]
        (prim,) = doc["meshes"][node["mesh"]]["primitives"]
        return tuple(
            arr(prim["attributes"][k]) for k in ("POSITION", "JOINTS_0", "WEIGHTS_0")
        ) + (arr(prim["indices"]).reshape(-1, 3),)

    sx, sj, sw, _ = mesh("Fitting surface")
    gx, gj, gw, gf = mesh("Thumb gusset" + (".001" if side == "Left" else ""))
    dist, ids = cKDTree(sx).query(gx)
    same = ((gw == sw[ids]) & (gj == sj[ids])).all(1)
    require(same.all(), "Gusset does not share skin support")
    prop, _, _, idx, handle = geometry(side)
    planes = ConvexHull(handle * 1000).equations
    _, _, _, mount = grip(side, inv)
    faces, labels, groups, pts = surface(doc, arr, side)
    result = dict(
        identical_gusset_support=int(same.sum()),
        total_vertices=len(gx),
        rest_gap_mm=(np.percentile(dist, [0, 50, 100]) * 1000).tolist(),
    )
    # Match the dressed rear detail camera in motion433_preview.
    sign = 1 if side == "Left" else -1
    eye = np.array([sign * 2, 1.2, -1.52])
    eye /= np.linalg.norm(eye)
    u = np.cross([0, 1, 0], eye)
    u /= np.linalg.norm(u)
    v = np.cross(eye, u)
    for version, clips in [("before", old), ("candidate", new)]:
        t, hips, q = clips[NAME]
        tracks = {(k, "rotation"): a for k, a in q.items()}
        tracks["Hips", "translation"] = hips
        world = h.pose(doc["nodes"], order, tracks, len(t))
        tool = np.linalg.inv(world[side + "Hand"] @ mount)
        transforms = {k: tool @ x @ inv[k] for k, x in world.items() if k in inv}
        mat = np.array(
            [transforms[n] if n in transforms else np.zeros_like(tool) for n in names]
        )
        weighted = np.einsum("nk,nktij->tnij", gw, mat[gj])

        def moving(x):
            return (
                np.einsum("tnij,nj->tni", weighted[:, :, :3, :3], x)
                + weighted[:, :, :3, 3]
            ) * 1000

        gusset = moving(gx)
        support = moving(sx[ids])
        gap = np.linalg.norm(gusset - support, axis=2)
        rear = np.max(np.where(gusset @ v > 18, sign * (gusset @ u), -np.inf), axis=1)
        joints = np.stack(
            [(tool @ world[side + "Thumb" + k])[:, :3, 3] * 1000 for k in h.LINKS],
            axis=1,
        )
        row = result[version] = dict(
            gap_mm=np.percentile(gap, [0, 50, 100]).tolist(),
            rear_in_upper_region_mm=float(rear.max()),
            joint_centers_mm=joints[6].round(3).tolist(),
            back_extension_mm=float((joints[:, 0, 2] - joints[:, 1, 2]).max()),
            gusset_tool_crossings={},
            hand_crossings={},
            self_crossings={},
            tip_plane_min_mm=[],
        )
        for i in range(len(t)):
            cross = tool_hits(gusset[i], gf, ["gusset"] * len(gf), prop, idx)
            if cross:
                row["gusset_tool_crossings"][i] = dict(cross)
            skin = deform(groups, {k: m[i] for k, m in transforms.items()}, len(pts))
            cross = tool_hits(skin, faces, labels, prop, idx)
            if cross:
                row["hand_crossings"][i] = dict(cross)
            thumb = skin[faces[np.array(labels) == "ThumbDistal"]].reshape(-1, 3)
            row["tip_plane_min_mm"].append(
                float((thumb @ planes[:, :3].T + planes[:, 3]).max(1).min())
            )
            if i in (0, 6, 7, 16, 21):
                cross = intersections(skin, faces, labels, candidates(skin, faces))
                if cross:
                    row["self_crossings"][i] = dict(cross)
    return result


def run():
    raw, doc, arr = read(STAGE / MODEL)
    digest = hashlib.sha256(raw).hexdigest()
    require(
        digest == json.loads(META.read_bytes())["inputs"][MODEL], "433 source changed"
    )
    old = extract(doc, arr)
    new = correct(doc, arr, old)
    changed = [
        k for k, v in new[NAME][2].items() if not np.array_equal(v, old[NAME][2][k])
    ]
    require(
        len(changed) == 6 and all("Thumb" in k for k in changed), "Unexpected changes"
    )
    report = dict(
        source_sha256=digest,
        clip=NAME,
        changed=changed,
        keys=22,
        thumb_rays=THUMB,
        scope="Original 433 hand and gusset support. Isolated thumb correction only. Full hand vs held tool at every key, hand self intersections at 0/6/7/16/21. Upper region in rear camera is above 18 mm. No dressed approval.",
        sides={s: traces(doc, arr, s, old, new) for s in h.SIDES},
    )
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "support.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf8"
    )
    for side, r in report["sides"].items():
        print(
            side,
            r["total_vertices"],
            r["before"]["rear_in_upper_region_mm"],
            r["candidate"]["rear_in_upper_region_mm"],
            r["candidate"]["back_extension_mm"],
            r["candidate"]["tip_plane_min_mm"][6],
        )
        a = r["candidate"]
        require(
            not a["gusset_tool_crossings"]
            and not a["hand_crossings"]
            and not a["self_crossings"],
            "Contact failed",
        )
        require(
            a["rear_in_upper_region_mm"] < r["before"]["rear_in_upper_region_mm"]
            and max(a["tip_plane_min_mm"]) < 1,
            "Thumb relief",
        )


if __name__ == "__main__":
    run()
