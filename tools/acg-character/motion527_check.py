"""Reconstruct skin from saved 527 channels and audit lip clearance and prop support."""

import json
from functools import lru_cache
import motion431_contact as geometry
from motion472_check import nearest
import hashlib
import numpy as np
from PIL import Image, ImageDraw

from scipy.spatial.transform import Rotation as R, Slerp
import motion430_skin as sk
import motion430_fist as hand
from motion430_axe import tool_hits
from motion433_check import surface
from motion449_check import order_all

from motion527_body import h, require, read, SOURCE, OUT, NAME
import motion527_prop as prop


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


def assemble():
    _, doc, arr = read(SOURCE)
    joints = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    parents = {j: i for i, n in enumerate(doc["nodes"]) for j in n.get("children", [])}
    _, inv, _ = h.rig(doc, arr)
    deform, f, g, owner = geometry.mesh(doc, arr, joints, parents)
    lip = np.array(
        [
            1
            if n.get("name", "").startswith("Cupid lip")
            else 2
            if n.get("name", "") == "Lower lip"
            else 0
            for n in doc["nodes"]
        ]
    )
    g[lip[owner] == 1] = 21
    g[lip[owner] == 2] = 22

    def at(w, i):
        return deform({k: w[k][i] @ inv[k] for k in joints})

    return at, f, g, owner


@lru_cache(maxsize=1)
def sections():
    v, c, f = prop.geometry()["bottle"]
    return v[::36, :2][:25]


def sdist(points):
    # Conservative outer envelope solid of revolution: close the mouth plane.
    rings = sections()
    r = np.linalg.norm(points[:, ::2], axis=1)
    y = points[:, 1]
    d = np.full(len(r), np.inf)
    for u, v in zip(rings[1:-1], rings[2:]):
        a, b = v - u
        t = np.clip(((r - u[0]) * a + (y - u[1]) * b) / (a * a + b * b), 0, 1)
        d = np.minimum(d, np.hypot(r - u[0] - t * a, y - u[1] - t * b))
    d = np.minimum(d, np.hypot(np.maximum(r - rings[-1, 0], 0), y - rings[-1, 1]))
    d = np.minimum(d, np.hypot(np.maximum(r - rings[1, 0], 0), y - rings[1, 1]))
    inside = (
        (r < np.interp(y, rings[:, 1], rings[:, 0]))
        & (y < rings[-1, 1])
        & (y > rings[0, 1])
    )
    return np.where(inside, -d, d) * 1000


SAMPLES = [0, 16, 32, 44, 56, 64, 72, 84, 96, 104, 112, 124, 136, 148, 160]


def render(data, w, at, f, g):
    sk.OUT = OUT.parent
    draw = sk.renderer()
    sk.W = sk.H = 222
    sheet = Image.new("RGB", (len(SAMPLES) * sk.W, 8 * sk.H))
    keep = (g <= 9) | (g >= 21)
    ids, F = np.unique(f[keep], return_inverse=True)
    F = F.reshape(-1, 3)
    idx = g[keep]
    bottle, col, ix = prop.geometry()["bottle"]
    color = np.full((len(ids), 3), [0.76, 0.826, 0.90])
    for k, tint in [
        (7, [0.164, 0.092, 0.144]),
        (8, [0.268, 0.146, 0.235]),
        (9, [0.87, 0.45, 0.122]),
        (21, [0.927, 0.34, 0.387]),
        (22, [0.96, 0.42, 0.433]),
    ]:
        color[F[idx == k].ravel()] = tint
    c = np.vstack([color, col])
    ix = np.ascontiguousarray(np.vstack([F, ix + len(ids)]), dtype=np.int32)
    for j, i in enumerate(SAMPLES):
        v = at(w, i * 4)[ids]
        origin = data["origin"][i]
        tool = data["rotation"][i]
        x = np.vstack([v, bottle @ tool.T + origin])
        a, b, d = x[ix].transpose(1, 0, 2)
        normals = sk.unit(
            np.column_stack(
                [
                    np.bincount(ix.ravel(), weights=np.repeat(y, 3), minlength=len(x))
                    for y in np.cross(b - a, d - a).T
                ]
            )
        )
        target = [0, 0.863, 0.092]
        head = w["Head"][i * 4, :3, 3]
        lip = data["contact"][i]
        torso = [-0.071, 1.306, 0.092]
        shots = [
            ([1, 0, 0], [-0.19, 0.07, 1], target, 1.90),
            ([0, 0, 1], [-1, 0.07, 0.01], target, 1.90),
            ([0, 0, -1], [1, 0.1, 0.08], target, 1.90),
            ([0, 0, 1], [-1, 0.05, 0.082], head + [0, 0.025, 0.102], 0.484),
            ([1, 0, 0], [-0.62, 0.05, 1], torso, 0.595),
            ([1, 0, 0], [0.65, 0.14, 1], origin, 0.238),
            ([1, 0, 0], [-0.92, 0.53, 0.29], origin, 0.208),
            ([0, 0, 1], [-1, 0, 0.17], lip, 0.068),
        ]
        for row, (right, z, p, width) in enumerate(shots):
            tile = sk.tile(draw, x, normals, (None, ix, c * 255), right, z, p, width)
            ImageDraw.Draw(tile).text((6, 5), f"f{i / 4:g}", fill="white")
            sheet.paste(tile, (j * sk.W, row * sk.H))
    sheet.save(OUT.parent / (NAME + ".jpg"), quality=94)


def preview():
    data, w, *_ = load()
    at, f, g, _ = assemble()
    render(data, w, at, f, g)


def verify():
    from motion527_body import MOUTH, OFFSET

    report = {}
    at, f, g, owner = assemble()
    ids = {
        k: np.unique(f[g == k]) for k in [0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 21, 22]
    }
    _, doc, arr = read(SOURCE)
    _, inv, _ = h.rig(doc, arr)
    hats = [
        i
        for i, n in enumerate(doc["nodes"])
        if n.get("extras", {}).get("wardrobeSlot") == "hat"
    ]
    crown = np.unique(f[np.isin(owner, hats)])
    require(len(crown) > 0, "Crown")
    bottle, col, ix = prop.geometry()["bottle"]
    for n in [41, 161]:
        data, w, skin_at, body, labels, q = load(n)
        tools = w["RightHand"] @ data["mount"]
        head = w["Head"] @ inv["Head"]
        step = 640 // (n - 1)
        require(
            np.max(abs(tools[::step, :3, 3] - data["origin"])) < 2.0e-6
            and np.max(abs(tools[::step, :3, :3] - data["rotation"])) < 2.0e-6,
            "Mount",
        )
        tip = tools[:, :3, 3] + MOUTH * tools[:, :3, 1]
        target = w["Head"][:, :3, 3] + w["Head"][:, :3, :3] @ OFFSET
        error = np.linalg.norm(tip - target, axis=1)
        hold = slice(288, 497)
        drift = max(
            np.linalg.norm(
                w[s + "Foot"][:, :3, 3] - w[s + "Foot"][0, :3, 3], axis=1
            ).max()
            for s in h.SIDES
        )
        forward = tools[384, 1, 1]
        require(forward < 0, "Flask base must be higher than the mouth at effect")
        lip = at(w, 0)
        lips = []
        for key in [21, 22]:
            points = (lip[ids[key]] - head[0, :3, 3]) @ head[0, :3, :3]
            world = (
                points @ head[hold, :3, :3].transpose(0, 2, 1) + head[hold, None, :3, 3]
            )
            local = (world - tools[hold, None, :3, 3]) @ tools[hold, :3, :3]
            d = sdist(local.reshape(-1, 3)).reshape(len(local), -1).min(1)
            lips.append([float(d.min()), float(d.max())])
        report[n] = dict(
            hold_drift_mm=float(error[hold].max() * 1000),
            foot_drift_mm=float(drift * 1000),
            lip_clearances_mm=lips,
            downpour_deg=float(np.degrees(np.arcsin(-forward))),
            joint_step_deg=float(
                np.rad2deg(
                    max(
                        (R.from_quat(v[:-1]).inv() * R.from_quat(v[1:]))
                        .magnitude()
                        .max()
                        for v in q.values()
                    )
                )
            ),
        )
        print(n, report[n], flush=True)
    render(data, w, at, f, g)
    grip = np.isin(
        labels,
        ["RightHand"] + ["Right" + k + link for k in h.DIGITS for link in h.LINKS],
    )
    M = tools[0]
    x = (skin_at(0) - M[:3, 3]) @ M[:3, :3]
    hf, hl = body[grip], labels[grip]
    handcross = hand.intersections(x * 1000, hf, hl, hand.candidates(x * 1000, hf))
    toolcross = tool_hits(x * 1000, hf, hl, bottle, ix)
    gap = sdist(x)
    report["grip"] = dict(
        self_hits=dict(handcross),
        prop_hits=dict(toolcross),
        finger_mm={
            k: float(gap[np.unique(hf[hl == "Right" + k + "Distal"])].min())
            for k in h.DIGITS
        },
        palm_mm=float(gap[np.unique(hf[hl == "RightHand"])].min()),
    )
    print("grip", report["grip"], flush=True)
    rows = []
    contact = {}
    tips = ix[bottle[ix, 1].max(1) > 0.109]
    selected = np.isin(g, [0, 7, 8, 9, 21, 22])
    sf, sg = f[selected], g[selected]
    right_arm = np.union1d(ids[3], ids[5])
    right_arm = right_arm[at(w, 0)[right_arm, 0] < 0]
    chest = ids[6]
    chest = chest[at(w, 0)[chest, 1] > 1.0]
    for i in range(0, 641, 4):
        v = at(w, i)
        m = tools[i]
        xp = (v - m[:3, 3]) @ m[:3, :3]
        near = (
            (np.linalg.norm(xp[:, ::2], axis=1) < 0.122)
            & (xp[:, 1] < 0.205)
            & (xp[:, 1] > -0.215)
        )
        d = np.full(len(v), 1.0e3)
        d[near] = sdist(xp[near])
        row = dict(
            key=i / 16,
            arm_chest=nearest(v, right_arm, chest),
            arm_hair=nearest(v, right_arm, ids[8]),
            arm_crown=nearest(v, right_arm, crown),
            forearm_head=nearest(v, right_arm, ids[0]),
            bottle_crown=float(d[crown].min()),
            bottle_hair=float(d[ids[8]].min()),
            bottle_face=float(d[ids[0]].min()),
            bottle_torso=float(d[ids[6]].min()),
            upper_lip=float(d[ids[21]].min()),
            lower_lip=float(d[ids[22]].min()),
        )
        rows.append(row)
        if i >= 240 and i <= 528:
            narrow = (
                (np.linalg.norm(xp[:, ::2], axis=1) < 0.013)
                & (xp[:, 1] > 0.105)
                & (xp[:, 1] < 0.13)
            )
            mask = narrow[sf].any(1)
            if mask.any():
                crossed = tool_hits(
                    xp * 1000, sf[mask], sg[mask].astype(str), bottle, tips
                )
                if crossed:
                    contact[str(i)] = dict(crossed)
        if i % 160 == 0:
            print("skin", i, flush=True)
    report["min_mm"] = {k: min(r[k] for r in rows) for k in rows[0] if k != "key"}
    report["skin_samples"] = len(rows)
    report["lip_crossings"] = contact
    (OUT.parent / "samples.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )
    (OUT.parent / "validation.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    print(str(report)[-950:])
    require(
        not contact
        and not handcross
        and not toolcross
        and min(report["min_mm"].values()) > 0
        and min(v[0] for v in lips) > 0,
        "Contact",
    )


if __name__ == "__main__":
    verify()
