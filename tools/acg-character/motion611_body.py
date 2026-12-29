"""Aerial control bar. Original 428 hanging cycle calibrated after side and rear observations."""

from hashlib import sha256
import sys
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion429_hands import BASE, SRC, MODEL, rig
from motion431_legs import profile, check
from human_deformation import read
from motion433_guard import rot, unit, degrees, bend
from motion465_body import continuous
from motion576_prop import GRIP, shape
from motion462_verify import fk, skin_mesh, pose, overlap, tile_view
from motion430_fist import surface, intersections, deform
from motion562_verify import contact, candidates

OUT = BASE / "motion611"
KEY = "chr_glide"
# Image-space near hand, elbow, shoulder, pelvis, knee, ankle. Missing or occluded points omitted.
PROFILE = {
    0: [[157, 135], [159, 173], [176, 190], [187, 238], [194, 265], None],
    15: [[158, 136], [159, 173], [177, 190], [187, 238], [194, 264], None],
    30: [[158, 135], [160, 175], [178, 191], [188, 238], [195, 265], None],
    45: [[158, 136], [159, 173], [177, 190], [187, 238], [194, 264], None],
    60: [[158, 136], [159, 173], [177, 190], [187, 238], [194, 264], None],
    75: [[69, 144], [87, 166], [108, 184], [139, 222], [159, 238], [191, 251]],
    90: [[87, 125], [102, 141], [123, 159], [155, 200], [180, 220], [210, 227]],
    105: [None, [154, 134], [171, 154], [190, 202], [208, 229], [224, 244]],
    120: [[161, 101], [165, 139], [179, 158], [185, 211], [190, 236], [199, 262]],
    135: [[144, 119], [149, 153], [161, 166], [169, 221], [170, 257], [177, 283]],
}
# Rear projected hand pair (hand hidden by effects can be approximate), shoulder pair, boots
REAR = {
    150: [[131, 104], [174, 99], [139, 135], [166, 132], [144, 217], [161, 226]],
    165: [[120, 91], [161, 91], [128, 128], [152, 127], [135, 204], [151, 210]],
    180: [[120, 91], [164, 91], [128, 128], [151, 127], [135, 202], [151, 207]],
    195: [[119, 92], [160, 90], [127, 128], [151, 127], [130, 201], [149, 210]],
}


def observations():
    d = dict(
        page="https://gamewith.jp/zelda-totk/article/show/397332",
        video="https://img.gamewith.jp/common_movies/f391ddf443f98a9912376c5b78917710.mp4",
        sample="fps=30, scale=960:540, crop=280:300:344:156. Manual projected pixels, about 6-14 px uncertainty. No finger or depth reconstruction.",
        profile=PROFILE,
        rear=REAR,
        notes="Heading screen left then into image. Feet trail grip during acceleration at samples 75-105. Use steady side suspension, rear width and small leg phase lag. Gust acceleration, canopy, line dynamics and turbulence outside loop. Both hands share a new AGC bar. Forward +Z, left +X.",
        source428=MODEL,
    )
    OUT.mkdir(exist_ok=True)
    (OUT / "observations.json").write_text(json.dumps(d, indent=2))


def geometry():
    triangles = []
    color = []

    def tube(a, b, r, c):
        a = np.array(a, dtype=float)
        b = np.array(b, dtype=float)
        z = unit(b - a)
        x = unit(np.cross(z, [0, 0, 1]))
        y = np.cross(z, x)
        theta = np.arange(17)[:, None] * np.pi / 8
        ring = (x * np.cos(theta) + y * np.sin(theta)) * r
        for u, v in zip(ring, ring[1:]):
            triangles.extend(
                [
                    [a + u, a + v, b + v],
                    [a + u, b + v, b + u],
                    [a, a + v, a + u],
                    [b, b + u, b + v],
                ]
            )
            color.extend([c] * 12)

    tube([-0.305, 0, 0], [0.305, 0, 0], GRIP, [0.065, 0.032, 0.073])
    for s in [-1, 1]:
        tube([s * 0.287, 0, 0], [s * 0.318, 0, 0], 0.022, [0.76, 0.35, 0.06])
        tube([s * 0.302, 0, 0], [s * 0.458, 0.256, 0], 0.005, [0.18, 0.16, 0.12])
    return (
        np.array(triangles).reshape(-1, 3),
        np.array(color),
        np.arange(len(color)).reshape(-1, 3),
    )


def design(t, B, parents, fingers):
    a = np.sin(t)
    b = np.cos(t)
    sway = 2.4 * a
    pitch = 10 + 3 * b
    pos = {"Hips": np.array([0.008 * a, 1.026 - 0.009 * b, -0.02 * b])}
    G = {"Root": np.eye(3), "Hips": rot(2 * a, pitch * 0.52, sway)}

    def off(k):
        return B[k][:3, 3] - B[parents[k]][:3, 3]

    def point(k):
        return pos[parents[k]] + G[parents[k]] @ off(k)

    def put(k, q):
        pos[k] = point(k)
        G[k] = q

    for k, w in [("Spine", 0.64), ("Chest", 0.82), ("UpperChest", 1)]:
        put(k, rot(1.4 * a, pitch * w, sway * 0.65))
    put("Neck", rot(2 * a, pitch * 0.77, sway * 0.4))
    put("Head", rot(3 * a, 5 + 1.5 * a, sway * 0.2))
    shoulders = []
    for side, s in [("Left", 1), ("Right", -1)]:
        knee = 21 + 6 * b + 5 * a * s
        thigh = 6 + 3 * b + 4 * s * a
        put(side + "UpperLeg", rot(6 * s, thigh, 2 * s + sway))
        put(side + "LowerLeg", rot(6 * s, thigh + knee, 2 * s + sway))
        put(side + "Foot", rot(7 * s, thigh + knee + 14, 2 * s + sway))
        put(side + "Toes", G[side + "Foot"])
        put(side + "Shoulder", G["UpperChest"] @ rot(-10 * s, 0, 26 * s))
        shoulders.append(point(side + "UpperArm"))
    M = rot(1.4 * a, 1 * b, 1.4 * a)
    o = np.mean(shoulders, axis=0) + M @ np.array(
        [0.002 * a, 0.363 + 0.004 * b, 0.160 + 0.016 * a]
    )
    stats = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        up, lo, hand = [side + k for k in ["UpperArm", "LowerArm", "Hand"]]
        A = point(up)
        H = M @ rot(0, 33 + 2 * a) @ np.array([[0, 0, -s], [s, 0, 0], [0, -1, 0]])
        W = o + M @ np.array([s * 0.212, 0, 0]) - H @ np.array([s * 0.0665, -0.044, 0])
        E, _ = bend(
            A,
            W,
            np.linalg.norm(off(lo)),
            np.linalg.norm(off(hand)),
            np.array([0.33 * s, -0.15, -1.0]),
        )
        L = unit(W - E)
        U = s * unit(E - A)
        Y = unit(np.cross(L, U))
        put(up, np.column_stack([U, Y, np.cross(U, Y)]))
        aim = H @ unit(off(hand))
        put(
            lo,
            R.from_rotvec(
                unit(np.cross(aim, L)) * np.radians(degrees(aim, L))
            ).as_matrix()
            @ H,
        )
        put(hand, H)
        check(np.linalg.norm(W - pos[hand]) < 1e-6, "wrist length")
        stats[side] = [
            degrees(E - A, L),
            degrees(s * H[:, 0], L),
            float(np.degrees(np.arcsin(L @ H[:, 2]))),
            degrees(Y, G[lo][:, 1]),
        ]
    q = dict(fingers)
    for k, D in G.items():
        p = parents[k]
        base = G[p] @ B[p][:3, :3] if p else np.eye(3)
        q[k] = R.from_matrix(base.T @ D @ B[k][:3, :3]).as_quat()
    return pos, q, o, M, stats


def solve(doc, arr):
    B = profile(doc, arr)
    parents = {
        k: v["parent"]
        for k, v in json.loads((BASE / "motion429/rig.json").read_bytes())[
            "bones"
        ].items()
    }
    _, inv, _ = rig(doc, arr)
    fingers = {k: v for side in ("Left", "Right") for k, v in shape(inv, side).items()}
    for k in parents:
        if k in B:
            check(np.isfinite(B[k]).all(), "bind")
    c = next(c for c in doc["animations"] if c["name"] == KEY)
    check(
        all(
            np.allclose(arr(j["input"]).ravel(), np.arange(45) / 30)
            for j in c["samplers"]
        ),
        "428 clock",
    )
    p, q, o, M, stats = zip(
        *(design(t, B, parents, fingers) for t in np.linspace(0, 2 * np.pi, 177))
    )
    for side in ("Left", "Right"):
        d = np.array([v[side] for v in stats])
        print(side, d.min(0), d.max(0))
    curves = {k: continuous([v[k] for v in q]).astype("<f4") for k in q[0]}
    check(
        len(curves) == 53
        and all(abs(float(v[-1] @ v[0])) > 0.999999 for v in curves.values()),
        "loop",
    )
    x = dict(
        time=(np.arange(177) / 120).astype("<f4"),
        hip=np.array([v["Hips"] for v in p], dtype="<f4"),
        origin=np.array(o),
        rotation=np.array(M),
        **curves,
    )
    m, delta = fk(doc, arr, x)
    err = max(
        np.linalg.norm(m[k][:, :3, 3] - [v[k] for v in p], axis=1).max() for k in p[0]
    )
    check(err < 1e-6, "fk")
    (OUT / "body").mkdir(exist_ok=True)
    for step in [4, 1]:
        np.savez(
            OUT / "body" / (KEY + f"_{176 // step + 1}.npz"),
            **{k: v[::step] for k, v in x.items()},
        )
    return x, delta, stats


def audit(q, delta, stats, doc, arr):
    from PIL import Image

    data = skin_mesh(doc, arr)
    names, rest, _, _, faces, j, w = data
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    head = faces[
        np.isin(labels[faces], ["Head", "Neck", "UpperChest", "Chest", "Spine"]).any(1)
    ]
    arms = faces[
        np.isin(
            labels[faces],
            [s + k for s in ["Left", "Right"] for k in ["UpperArm", "LowerArm"]],
        ).any(1)
    ]
    checks = {}
    for side in ["Left", "Right"]:
        fs, keys, group, bases = surface(doc, arr, side)
        p = deform(group, {k: v[0] for k, v in delta.items()}, len(bases))
        checks[side] = [fs, keys, group, bases, candidates(p, fs)]
    picks = [0, 44, 88, 132, 176]
    sheet = Image.new("RGB", (336 * 4, 196 * len(picks)))
    op, oc, idx = geometry()
    samples = picks if "quick" in sys.argv else range(len(q["time"]))
    record = {}
    gaps = []
    for i in samples:
        v, n, c, f = pose(q, delta, data, i)
        Q = q["rotation"][i]
        o = q["origin"][i]
        p = op @ Q.T + o
        hits = overlap(v, faces, labels, (p, oc, idx))
        body_hits = contact(v, arms, head, rest)
        row = {"bar": hits, "arms": body_hits}
        for side in checks:
            fs, keys, group, bases, _ = checks[side]
            pt = deform(group, {k: v[i] for k, v in delta.items()}, len(bases))
            gap = round(
                float(
                    np.linalg.norm(((pt - 1000 * o) @ Q)[:, 1:], axis=1).min()
                    - 1000 * GRIP
                ),
                3,
            )
            if i in picks:
                print(side, "bar gap mm", gap)
            gaps.append(gap)
            row[side] = dict(intersections(pt, fs, keys, candidates(pt, fs)))
        if any(row.values()):
            record[i] = row
        if i in picks:
            print(i, str(row)[:190], flush=True)
            tris = p[idx]
            norm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
            norm = norm / np.linalg.norm(norm, axis=1)[:, None]
            V = np.vstack([v, p])
            C = np.vstack([c, (oc**0.4545) * 255])
            N = np.vstack([n, np.repeat(norm, 3, axis=0)])
            mask = np.vstack([f, idx + len(v)])
            for col, (yaw, center, span) in enumerate(
                [
                    (8, [0, 1.16, 0.07], 4.0),
                    (-88, [0, 1.16, 0.07], 4.0),
                    (-32, o + Q @ [-0.212, 0, 0], 0.46),
                    (39, o + Q @ [0.212, 0, 0], 0.46),
                ]
            ):
                view = rot(yaw)
                tile = tile_view(
                    (V - center) * (0.185 / span),
                    N,
                    (None, mask, C),
                    view[:, 0],
                    view[:, 2],
                    np.zeros(3),
                )
                sheet.paste(tile, (col * 336, picks.index(i) * 196))
    sheet.save(OUT / "views.jpg", quality=94)
    (OUT / "checks.json").write_text(
        json.dumps(
            dict(
                samples=len(samples),
                bar_vertex_gap_mm=[min(gaps), max(gaps)],
                hits=record,
                elbow_wrist_deviation_twist=stats,
            ),
            indent=1,
        )
    )
    check(not record and max(gaps) < 1.5, "skin or grip")


if __name__ == "__main__":
    observations()
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == MODEL, "428 source")
    x, delta, stats = solve(doc, arr)
    audit(x, delta, stats, doc, arr)
