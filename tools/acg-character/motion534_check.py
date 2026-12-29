"""Reconstruct skin from saved 534 channels and audit delivery and geometry."""

import json
import hashlib
import numpy as np
from PIL import Image, ImageDraw
from motion505_check import distance
from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as sk
import motion430_fist as hand
from motion430_axe import tool_hits
from motion433_check import surface
from motion449_check import order_all

from motion534_body import h, require, read, SOURCE, OUT, NAME
import motion534_prop as prop


def load(count=161):
    raw, doc, arr = read(SOURCE)
    require(hashlib.sha256(raw).hexdigest() == h.MODEL, "Wrong model")
    data = dict(np.load(OUT / (NAME + f"_{count}.npz")))
    p = dict(np.load(OUT / "world.npz"))
    time, hip, q = (
        data["time"],
        data["hip"],
        {
            k: data[k]
            for k in json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
        },
    )
    require(
        len(q) == 53
        and len(time) == count
        and np.allclose(hip, p["Hips"][:: 160 // (count - 1)]),
        "Channels",
    )
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    times = np.arange(641) * (count - 1) / 640

    def sample(v):
        return Slerp(np.arange(count), R.from_quat(v))(times).as_quat()

    params = {(k, "rotation"): sample(v) for k, v in q.items()}
    params["Hips", "translation"] = np.stack(
        [np.interp(times, np.arange(count), x) for x in hip.T], axis=1
    )
    w = h.pose(doc["nodes"], order, params, len(times))
    require(
        max(
            np.max(
                np.abs(w[k][:: 640 // (count - 1), :3, 3] - v[:: 160 // (count - 1)])
            )
            for k, v in p.items()
        )
        < 1e-5,
        "FK mismatch",
    )
    g, n, f, labels = surface(doc, arr)

    def skin_at(i):
        return hand.deform(g, {k: w[k][i] @ inv[k] for k in g}, n) / 1000

    return data, w, skin_at, f, labels, q


def views(sheet, draw, col, i, v, faces, w, data, meshes):
    groups = [(v, np.tile([0.76, 0.82, 0.88], (len(v), 1)), faces)]
    for k, (pts, c, f) in meshes.items():
        if k == "berry":
            if not data["visible"][i]:
                continue
            pts = pts @ data["rotation"][i].T + data["origin"][i]
        else:
            pts = pts @ data["stone_rotation"].T + data["stone_origin"]
        groups.append((pts, c, f))
    x = np.vstack([g[0] for g in groups])
    c = np.vstack([g[1] for g in groups])
    ix = np.ascontiguousarray(
        np.vstack(
            [g[2] + sum(len(k[0]) for k in groups[:j]) for j, g in enumerate(groups)]
        ),
        dtype=np.int32,
    )
    a, b, d = x[ix].transpose(1, 0, 2)
    normals = sk.unit(
        np.column_stack(
            [
                np.bincount(ix.ravel(), weights=np.repeat(y, 3), minlength=len(x))
                for y in np.cross(b - a, d - a).T
            ]
        )
    )
    target = [-0.08, 0.76, 0.33]
    focus = w["RightIndexIntermediate"][i * 4, :3, 3]
    passive = w["LeftMiddleProximal"][i * 4, :3, 3]
    shots = [
        ([1, 0, 0], [-0.1, 0.06, 1], target, 1.82),
        ([0, 0, 1], [-1, 0.08, 0.03], target, 1.82),
        ([0, 0, -1], [1, 0.14, 0.07], target, 1.82),
        ([0, 0, 1], [-1, 0.08, 0.05], focus, 0.248),
        ([0, 0, -1], [1, 0.14, -0.05], focus, 0.212),
        ([-1, 0, 0], [-0.66, 0.29, -1], prop.MOUTH, 0.386),
        ([1, 0, 0], [0.21, 0.6, 1], passive, 0.284),
        ([1, 0, 0], [0.05, 1, 0.13], target, 1.21),
    ]
    for row, (right, z, p, width) in enumerate(shots):
        tile = sk.tile(draw, x, normals, (None, ix, c * 255), right, z, p, width)
        ImageDraw.Draw(tile).text((6, 5), f"f{i / 4:g}", fill="white")
        sheet.paste(tile, (col * sk.W, row * sk.H))


SAMPLES = [0, 20, 36, 48, 60, 68, 72, 76, 80, 81, 88, 104, 120, 136, 160]


def preview(data, w, skin_at, f):
    draw = sk.renderer()
    sk.W = sk.H = 210
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 8 * sk.H))
    meshes = prop.geometry()
    for j, i in enumerate(SAMPLES):
        views(sheet, draw, j, i, skin_at(i * 4), f, w, data, meshes)
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)


def verify():
    from motion472_check import nearest
    from motion527_check import assemble
    from scipy.spatial import cKDTree

    report = {"variants": {}}
    mesh = prop.geometry()
    pet, col, pf = mesh["stone"]
    pet = pet @ prop.TURN.T + prop.PLACEMENT
    tree = cKDTree(pet)
    require(abs(pet[:, 1].min()) < 1e-6, "Feet")
    for n in [41, 161]:
        data, w, skin_at, f, labels, q = load(n)
        tools = w["RightHand"] @ data["mount"]
        stride = 640 // (n - 1)
        require(
            np.allclose(tools[::stride, :3, 3], data["origin"], atol=1.0e-6)
            and np.allclose(tools[::stride, :3, :3], data["rotation"], atol=1.0e-6),
            "Mount",
        )
        drift = max(
            np.linalg.norm(
                w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
            ).max()
            for s in h.SIDES
        )
        gap = (
            np.array(
                [distance(pet[pf], p).min() - prop.RADIUS for p in tools[:321, :3, 3]]
            )
            * 1000
        )
        require(gap.min() >= 0 and np.argmin(gap) == 320 and gap[-1] < 0.6, "Mouth")
        report["variants"][n] = dict(
            interaction_mm=float(gap.min()),
            pre_contact_mm=float(gap[-17]),
            foot_drift_mm=float(drift * 1000),
            max_step_deg=float(
                np.rad2deg(
                    max(
                        (R.from_quat(a[:-1]).inv() * R.from_quat(a[1:]))
                        .magnitude()
                        .max()
                        for a in q.values()
                    )
                )
            ),
        )
        print(report["variants"][n], flush=True)
    preview(data, w, skin_at, f)
    at, af, ag, _ = assemble()
    hair = np.unique(af[np.isin(ag, [8, 9])])
    torso = np.unique(
        f[np.isin(labels, ["Hips", "Spine", "Chest", "UpperChest", "Head", "Neck"])]
    )
    chest = np.unique(f[np.isin(labels, ["Chest", "UpperChest", "Head"])])
    knee = np.unique(
        f[
            np.isin(
                labels,
                ["LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg"],
            )
        ]
    )
    main = np.union1d(torso, knee)
    keep = {
        s: np.isin(
            labels, [s + "Hand"] + [s + d + link for d in h.DIGITS for link in h.LINKS]
        )
        for s in h.SIDES
    }
    arms = {s: np.unique(f[keep[s] | (labels == s + "LowerArm")]) for s in h.SIDES}
    rows = []
    crossings = {}
    fingers = {}
    for i in range(0, 641, 4):
        v = skin_at(i)
        actor_close = (v[:, 2] > 0.40) & (v[:, 1] < 0.79)
        pt = tree.query(v[actor_close])[0].min(initial=1.0)
        row = dict(
            key=i / 16,
            hand_pair_mm=nearest(v, arms["Left"], arms["Right"]),
            leg_chest_mm=nearest(v, knee, chest),
            pet_vertex_mm=float(pt * 1000),
        )
        if i <= 320:
            H = f[keep["Right"]]
            gaps = distance(v[H], tools[i, :3, 3]) * 1000 - prop.RADIUS * 1000
            for digit in h.DIGITS:
                row["hold_" + digit] = float(
                    gaps[
                        np.char.startswith(labels[keep["Right"]], "Right" + digit)
                    ].min()
                )
        for s in h.SIDES:
            row[s + "_arm_body_mm"] = nearest(v, arms[s], main)
            if (i % 32 == 0 or 320 <= i <= 384 and i % 8 == 0) and (
                i >= 320 or i == 0 or s == "Left"
            ):
                sub = f[keep[s]]
                hits = hand.intersections(
                    v * 1000, sub, labels[keep[s]], hand.candidates(v * 1000, sub)
                )
                if hits:
                    fingers[f"{s}_{i}"] = dict(hits)
        if i % 16 == 0 or 288 <= i <= 352:
            row["pet_hair_ornament_mm"] = float(
                tree.query(at(w, i)[hair])[0].min() * 1000
            )
        active = (v[:, 2] > pet[:, 2].min() - 0.02) & (v[:, 1] < 0.70)
        use = active[f].any(1)
        if use.any():
            subset = f[use]
            lo = v[subset].min((0, 1))
            hi = v[subset].max((0, 1))
            test = pf[((pet[pf].min(1) <= hi) & (pet[pf].max(1) >= lo)).all(1)]
            if len(test):
                hit = tool_hits(v * 1000, subset, labels[use], pet, test)
                if hit:
                    crossings[str(i)] = dict(hit)
        if i % 160 == 0:
            print("skin", i, flush=True)
        rows.append(row)
    report["min_mm"] = {
        k: min(r[k] for r in rows if k in r) for k in rows[0] if k != "key"
    }
    report["max_pinch_mm"] = max(
        max(r["hold_Thumb"], r["hold_Index"]) for r in rows if "hold_Index" in r
    )
    report.update(
        skin_samples=len(rows),
        hair_keys=sum("pet_hair_ornament_mm" in r for r in rows),
        pet_crossings=crossings,
        hand_self=fingers,
        observed_mouth=prop.FACE.tolist(),
        mesh_socket=prop.RAW_SOCKET.tolist(),
    )
    (OUT.parent / "samples.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    print(str(report)[:1700])
    require(
        not crossings
        and not fingers
        and min(report["min_mm"].values()) > 0
        and report["max_pinch_mm"] < 1.15,
        "Contacts",
    )


if __name__ == "__main__":
    verify()
