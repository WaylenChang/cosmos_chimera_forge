"""Native 428 ground field audit, with no motion or viewer changes."""

from hashlib import sha256
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R
import motion429_hands as h
import motion430_skin as sk
import motion430_fist as hand
from motion433_check import surface
from motion449_check import order_all
from motion472_check import nearest
from human_deformation import read
from motion429_rig import require

NAME = "chr_field_deploy"
OUT = h.BASE / "motion551"
SOURCE = h.SRC / "amemori_sumiha.glb"
STAGES = [0, 6, 12, 18, 24, 28, 30, 32, 36, 40, 44, 48]


def pairs(v, faces, lab, a, b):
    from scipy.spatial import cKDTree
    from collections import Counter

    # Conservative axis-aligned bounds, then segment-triangle tests.
    ta, tb = v[faces[a]], v[faces[b]]
    lo, hi = ta.min(1), ta.max(1)
    select = ((tb.min(1) <= hi.max(0)) & (tb.max(1) >= lo.min(0))).all(1)
    if not select.any():
        return {}
    tb = tb[select]
    lo2, hi2 = tb.min(1), tb.max(1)
    idx = cKDTree((lo2 + hi2) * 0.5).query_ball_point(
        (lo + hi) * 0.5, ((hi - lo).max(1) + (hi2 - lo2).max()) * 0.5 + 1e-7, p=np.inf
    )
    i, j = (
        np.array([(i, j) for i, group in enumerate(idx) for j in group], dtype=int)
        .reshape(-1, 2)
        .T
    )
    if not len(i):
        return {}
    valid = ((lo[i] <= hi2[j]) & (lo2[j] <= hi[i])).all(1)
    i, j = i[valid], j[valid]
    if not len(i):
        return {}
    hit = hand.crossing(ta[i], tb[j]) | hand.crossing(tb[j], ta[i])
    return dict(
        Counter(f"{x}/{y}" for x, y in zip(lab[a][i[hit]], lab[b][select][j[hit]]))
    )


def audit():
    OUT.mkdir(exist_ok=True)
    raw, doc, arr = read(SOURCE)
    require(sha256(raw).hexdigest() == h.MODEL, "Wrong control")
    order, inv, patch = h.rig(doc, arr)
    order_all(doc, order)
    name, t, tracks = next(v for v in h.clips(doc, arr, order) if v[0] == NAME)
    require(len(t) == 49 and np.allclose(t, np.arange(49) / 30), "Time")
    w = h.pose(doc["nodes"], order, tracks, len(t))
    measures = {}
    hands = h.measure(name, t, tracks, w, order, inv, patch, measures)
    g, n, f, labels = surface(doc, arr)
    arms = {
        s: np.isin(
            labels, [s + "Hand"] + [s + d + k for d in h.DIGITS for k in h.LINKS]
        )
        for s in h.SIDES
    }
    pair = {s: np.unique(f[arms[s]]) for s in h.SIDES}
    core = np.unique(
        f[
            np.isin(
                labels,
                [
                    "Head",
                    "Neck",
                    "Chest",
                    "Spine",
                    "UpperChest",
                    "Hips",
                    "LeftUpperLeg",
                    "RightUpperLeg",
                ],
            )
        ]
    )
    draw = sk.renderer()
    parts = {s: sk.surface(doc, arr, s) for s in h.SIDES}
    sk.W = sk.H = 208
    sheet = Image.new("RGB", (len(STAGES) * sk.W, 10 * sk.H))
    body_color = np.tile([0.76, 0.82, 0.88], (n, 1))
    for s, col in zip(h.SIDES, [[0.18, 0.79, 0.91], [0.99, 0.61, 0.29]]):
        body_color[pair[s]] = col
    rows = []
    for i in range(len(t)):
        v = hand.deform(g, {k: w[k][i] @ inv[k] for k in g}, n) * 0.001
        row = dict(
            key=i,
            seconds=float(t[i]),
            heel_height_mm=float(v[:, 1].min() * 1000),
            hand_gap_mm=nearest(v, pair["Left"], pair["Right"]),
            joints_m={
                k: w[k][i, :3, 3].tolist()
                for k in ["Root", "Head", "Hips"]
                + [
                    s + b
                    for s in h.SIDES
                    for b in (
                        "UpperArm",
                        "LowerArm",
                        "Hand",
                        "UpperLeg",
                        "LowerLeg",
                        "Foot",
                    )
                ]
            },
        )
        row["left_contact"] = pairs(
            v * 1000,
            f,
            labels,
            arms["Left"] | (labels == "LeftLowerArm"),
            np.isin(labels, ["LeftUpperLeg", "LeftLowerLeg"]),
        )
        if i in STAGES:
            ix = np.ascontiguousarray(f, dtype=np.int32)
            a, b, d = v[ix].transpose(1, 0, 2)
            normal = sk.unit(
                np.column_stack(
                    [
                        np.bincount(
                            ix.ravel(), weights=np.repeat(y, 3), minlength=len(v)
                        )
                        for y in np.cross(b - a, d - a).T
                    ]
                )
            )
            for j, (right, front) in enumerate(
                [
                    ([1, 0, 0], [0, 0.04, 1]),
                    ([0, 0, 1], [-1, 0.02, 0]),
                    ([0, 0, -1], [1, 0.02, 0]),
                    ([-1, 0, 0], [0, 0.05, -1]),
                ]
            ):
                tile = sk.tile(
                    draw,
                    v,
                    normal,
                    (None, ix, body_color * 255),
                    right,
                    front,
                    [0, 0.84, 0.04],
                    1.88,
                )
                ImageDraw.Draw(tile).text((6, 6), f"f{i}", fill="white")
                sheet.paste(tile, (STAGES.index(i) * sk.W, j * sk.H))
        for j, s in enumerate(h.SIDES):
            pose = w[s + "Hand"][i] @ inv[s + "Hand"]
            contact = nearest(v, pair[s], core)
            links = f[arms[s]]
            crossing = hand.intersections(
                v * 1000, links, labels[arms[s]], hand.candidates(v * 1000, links)
            )
            views, p99, worst, palm = sk.sample(draw, parts[s], w, inv, s, i)
            if i in STAGES:
                for k, tile in enumerate(views):
                    sheet.paste(tile, (STAGES.index(i) * sk.W, (4 + 3 * j + k) * sk.H))
            fore = w[s + "LowerArm"][i] @ inv[s + "LowerArm"]
            r = R.from_matrix((np.linalg.inv(fore) @ pose)[:3, :3]).as_matrix()
            row[s] = dict(
                palm=palm.tolist(),
                thumb_side=pose[:3, 2].tolist(),
                wrist_swing_deg=float(np.degrees(np.arccos(np.clip(r[0, 0], -1, 1)))),
                wrist_twist_deg=float(measures[s + "wrist_twist_deg"][i]),
                forearm_twist_deg=float(measures[s + "forearm_twist_deg"][i]),
                gap_to_core_mm=contact,
                skin_edge_p99=float(p99),
                skin_edge_max=float(worst),
                self_crossings=dict(crossing),
                fingers={
                    d: {
                        "bend_deg": measures[s + d + "_bend_deg"][i].tolist(),
                        "tip_palm_mm": measures[s + d + "_palm_mm"][i].tolist(),
                    }
                    for d in h.DIGITS
                },
            )
        rows.append(row)
        if i % 12 == 0:
            print(i, rows[-1]["joints_m"]["LeftHand"], flush=True)
    sheet.save(OUT / "native.jpg", quality=94)
    report = dict(
        clip=NAME,
        hash=h.MODEL,
        event={"ev_spawn_fx": 30},
        ground_socket_present=any(
            n.get("name") == "Socket_Ground_FX" for n in doc["nodes"]
        ),
        min_hand_gap_mm=min(r["hand_gap_mm"] for r in rows),
        hands=hands,
        skin={
            s: dict(
                min_core_gap=min(r[s]["gap_to_core_mm"] for r in rows),
                max_edge_p99=max(r[s]["skin_edge_p99"] for r in rows),
                max_edge=max(r[s]["skin_edge_max"] for r in rows),
                crossings=[r["key"] for r in rows if r[s]["self_crossings"]],
            )
            for s in h.SIDES
        },
    )
    archive = json.loads(
        (h.BASE / "motion429/sources/profile_evidence.json").read_text()
    )
    report["profile"] = archive["actions"][NAME]
    report["archive"] = archive["archived_sources"]["02_06"]
    report["comparison"] = json.loads(
        (h.BASE / "motion429/sources/actions.json").read_bytes()
    )["actions"][NAME]["comparison"]
    report["contact"] = {r["key"]: r["left_contact"] for r in rows if r["left_contact"]}
    report["max_foot_low_mm"] = max(r["heel_height_mm"] for r in rows)
    for filename, data in [("native.json", report), ("frames.json", rows)]:
        (OUT / filename).write_text(json.dumps(data, indent=2), encoding="utf8")
    print(report["skin"])


if __name__ == "__main__":
    audit()
