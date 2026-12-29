"""Independent 428 seat and gallop solves on a representative pommel frame."""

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

OUT = BASE / "motion617"
IDLE = "chr_mount_idle"
RUN = "chr_mount_run"


def observations():
    meta = dict(
        page="https://gamewith.jp/zelda-totk/article/show/397675",
        video="https://img.gamewith.jp/common_movies/810d036e2fb475dbe9fa0f4d9aff1cbb.mp4",
        sample="fps=30 scale=960:540. Hand measurements in crop pixels, uncertainty around 8-17 px. Nose and torso face image left. Actor forward +Z. No finger or depth measurement.",
        source428=MODEL,
    )
    # Near head, shoulder, elbow, wrist, seated hip estimate, knee, ankle.
    meta[RUN] = dict(
        crop=[280, 280, 256, 160],
        scope="Horse moving left. Compare torso inclination relative to saddle and slight delayed rise. Camera follows horse. Ground travel and horse motion excluded.",
        points={
            0: [
                [190, 32],
                [191, 59],
                [201, 76],
                [165, 101],
                [204, 114],
                [159, 143],
                [165, 172],
            ],
            3: [
                [183, 27],
                [182, 55],
                [198, 74],
                [162, 105],
                [196, 112],
                [157, 143],
                [168, 175],
            ],
            6: [
                [172, 25],
                [179, 53],
                [191, 74],
                [171, 108],
                [188, 111],
                [164, 149],
                [170, 181],
            ],
            9: [
                [157, 42],
                [164, 70],
                [177, 90],
                None,
                [176, 128],
                [151, 169],
                [161, 199],
            ],
            12: [
                [135, 69],
                [148, 94],
                [160, 111],
                [130, 145],
                [160, 151],
                [136, 192],
                [144, 227],
            ],
            15: [
                [124, 82],
                [134, 107],
                [147, 125],
                [118, 158],
                [151, 168],
                [118, 199],
                [133, 237],
            ],
            18: [
                [115, 90],
                [126, 119],
                [136, 137],
                [109, 168],
                [152, 179],
                [107, 207],
                [123, 239],
            ],
            21: [
                [100, 109],
                [112, 133],
                [131, 150],
                [116, 191],
                [145, 187],
                [109, 227],
                [140, 257],
            ],
            24: [
                [97, 111],
                [112, 138],
                [131, 153],
                [125, 196],
                [139, 190],
                [108, 227],
                [139, 262],
            ],
            27: [
                [126, 101],
                [128, 130],
                [143, 149],
                [123, 182],
                [146, 183],
                [111, 222],
                [119, 251],
            ],
        },
    )
    meta[IDLE] = dict(
        crop=[268, 256, 302, 170],
        scope="Upright seat before rearing, different window. Seated posture reference only, no stationary breathing cycle seen. The one visible arm rests low. Use two AGC saddle grips, never extrapolate a rein constraint from occluded hands.",
        points={
            32: [
                [111, 76],
                [106, 101],
                [113, 120],
                [97, 130],
                [116, 151],
                [78, 175],
                [84, 202],
            ],
            36: [
                [136, 95],
                [133, 121],
                [139, 143],
                [126, 148],
                [139, 177],
                [96, 195],
                [106, 220],
            ],
            40: [
                [130, 106],
                [127, 135],
                [132, 152],
                [110, 161],
                [135, 180],
                [100, 205],
                [105, 235],
            ],
            44: [
                [126, 86],
                [126, 113],
                [129, 131],
                [119, 141],
                [136, 152],
                [98, 190],
                [106, 213],
            ],
            48: [
                [132, 63],
                [128, 90],
                [131, 106],
                [119, 115],
                [132, 135],
                [108, 159],
                [108, 187],
            ],
        },
    )
    OUT.mkdir(exist_ok=True)
    (OUT / "observations.json").write_text(json.dumps(meta, indent=2))


TILT = rot(0, 16)


def handle(s):
    return np.array([0.086 * s, 0.205, 0.324])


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

    color1 = [0.062, 0.024, 0.043]
    gold = [0.73, 0.315, 0.047]
    for s in [1, -1]:
        p = handle(s)
        tube(p - TILT[:, 1] * 0.125, p + TILT[:, 1] * 0.07, GRIP, color1)
        tube(p + TILT[:, 1] * 0.067, p + TILT[:, 1] * 0.081, 0.021, gold)
        tube(p - TILT[:, 1] * 0.123, [0, -0.07, 0.26], 0.012, gold)
    tube([0, -0.072, 0.265], [0, -0.13, -0.09], 0.028, color1)
    return (
        np.array(triangles).reshape(-1, 3),
        np.array(color),
        np.arange(len(color)).reshape(-1, 3),
    )


def design(run, t, B, parents, fingers):
    a = np.sin(t)
    b = np.cos(t)
    sway = (2.2 if run else 1.1) * a
    pitch = 19 + 5 * b if run else 6 + 1.5 * b
    o = np.array(
        [
            0.004 * a,
            1.105 + (0.032 if run else 0.004) * np.sin(t - 0.38),
            (0.017 if run else 0.002) * b,
        ]
    )
    M = rot(a, 0.8 * b if run else 0.3 * b, 0.6 * a)
    pos = {
        "Hips": o
        + np.array(
            [0.0, 0.018 * (1 + a) if run else 0.002 * (1 + a), -0.012 * b if run else 0]
        )
    }
    G = {"Root": np.eye(3), "Hips": rot(0.6 * a, pitch * 0.4, sway)}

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
    from motion433_guard import axis

    for side, s in [("Left", 1), ("Right", -1)]:
        thigh, shin, foot, toes = [
            side + k for k in ("UpperLeg", "LowerLeg", "Foot", "Toes")
        ]
        hip = point(thigh)
        ankle = o + M @ np.array([s * 0.254, -0.496, 0.154])
        K, n = bend(
            hip,
            ankle,
            np.linalg.norm(off(shin)),
            np.linalg.norm(off(foot)),
            np.array([0.57 * s, 0.2, 1]),
        )
        ref = unit(off(shin) + off(foot))
        front = off(shin) - ref * (ref @ off(shin))
        put(thigh, axis(K - hip, n) @ axis(off(shin), front).T)
        put(shin, axis(ankle - K, n) @ axis(off(foot), front).T)
        put(foot, M @ rot(11 * s, -4))
        put(toes, G[foot])
        check(np.linalg.norm(pos[foot] - ankle) < 1e-6, "stirrup")
        put(side + "Shoulder", G["UpperChest"] @ rot(-s * 11, 0, -5 * s))
    stats = {}
    for side, s in [("Left", 1), ("Right", -1)]:
        up, lo, hand = [side + k for k in ["UpperArm", "LowerArm", "Hand"]]
        A = point(up)
        H = M @ TILT @ rot(-s * 23) @ np.array([[0, s, 0], [0, 0, 1], [s, 0, 0]])
        W = o + M @ handle(s) - H @ np.array([s * 0.0665, -0.044, 0])
        E, _ = bend(
            A,
            W,
            np.linalg.norm(off(lo)),
            np.linalg.norm(off(hand)),
            np.array([0.45 * s, -1.0, -0.4]),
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


def solve(doc, arr, KEY):
    N = 60 if KEY == IDLE else 24
    count = 4 * N - 3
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
            np.allclose(arr(j["input"]).ravel(), np.arange(N) / 30)
            for j in c["samplers"]
        ),
        "428 clock",
    )
    p, q, o, M, stats = zip(
        *(
            design(KEY == RUN, t, B, parents, fingers)
            for t in np.linspace(0, 2 * np.pi, count)
        )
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
        time=(np.arange(count) / 120).astype("<f4"),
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
            OUT / "body" / (KEY + f"_{(count - 1) // step + 1}.npz"),
            **{k: v[::step] for k, v in x.items()},
        )
    return x, delta, stats


def audit(q, delta, stats, doc, arr, KEY):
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
    picks = list(map(int, np.linspace(0, len(q["time"]) - 1, 5)))
    sheet = Image.new("RGB", (336 * 4, 196 * len(picks)))
    op, oc, idx = geometry()
    samples = (
        picks
        if "quick" in sys.argv
        else sorted(set(picks) | set(range(0, len(q["time"]), 4)))
    )
    record = {}
    gaps = []
    for i in samples:
        v, n, c, f = pose(q, delta, data, i)
        Q = q["rotation"][i]
        o = q["origin"][i]
        p = op @ Q.T + o
        hits = {}
        for a in range(0, len(idx), 64):
            hits.update(
                overlap(
                    v,
                    faces,
                    labels,
                    (p[3 * a : 3 * (a + 64)], oc, idx[a : a + 64] - 3 * a),
                )
            )
        body_hits = contact(v, arms, head, rest)
        row = {"bar": hits, "arms": body_hits}
        for side in checks:
            fs, keys, group, bases, _ = checks[side]
            pt = deform(group, {k: v[i] for k, v in delta.items()}, len(bases))
            gap = round(
                float(
                    np.linalg.norm(
                        (
                            (pt - 1000 * o) @ Q
                            - 1000 * handle(1 if side == "Left" else -1)
                        ).dot(TILT)[:, [0, 2]],
                        axis=1,
                    ).min()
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
                    (-32, o + Q @ handle(-1), 0.46),
                    (39, o + Q @ handle(1), 0.46),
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
    sheet.save(OUT / (KEY + ".jpg"), quality=94)
    (OUT / (KEY + ".json")).write_text(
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
    for key in (IDLE, RUN):
        x, delta, stats = solve(doc, arr, key)
        audit(x, delta, stats, doc, arr, key)
