"""Verify all exported keys against the 428 core bind and measure both hands in FK."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.interpolate import interp1d
from scipy.spatial.transform import Slerp
from human_deformation import read
from motion630_core import skeleton, channels
from motion429_rig import require, ROOM, SHA, SIDES, DIGITS

from motion668_review import PACK

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming"

OUT = PACK


def main(retimes=None):
    retimes = retimes or {}
    src, orig, control = read(ROOM / "amemori_sumiha.glb")
    raw, d, a = read(PACK / "Amemori-428-motions.glb")
    require(
        sha256(src).hexdigest() == SHA
        and sha256(raw).hexdigest()
        == json.loads((PACK / "manifest.json").read_bytes())["sha256"],
        "input",
    )
    nodes, slot = skeleton(d)
    expected, _ = skeleton(orig)
    require(nodes == expected, "428 local bind")
    up = {k: i for i, s in enumerate(nodes) for k in s.get("children", [])}
    names = [s["name"] for s in nodes]
    baseline = {
        (c["name"], orig["nodes"][ch["target"]["node"]]["name"]): c["samplers"][
            ch["sampler"]
        ]
        for c in orig["animations"]
        for ch in c["channels"]
        if ch["target"]["path"] == "translation"
    }
    rows = []
    for c in d["animations"]:
        tracks = channels(c, slot)
        t = np.unique(
            np.concatenate([a(s["input"]).ravel() for s in tracks.values()])
        ).astype(float)
        m = {}
        rec = dict(
            clip=c["name"], keys=len(t), max_bone_delta_mm=0.0, max_anchor_delta_mm=0.0
        )
        for i, s in enumerate(nodes):
            k = names[i]
            require(i == 0 or up[i] < i, k)

            def values(path):
                if (i, path) not in tracks:
                    return np.tile(s.get(path, [0, 0, 0]), (len(t), 1))
                b = tracks[i, path]
                tt = a(b["input"]).ravel()
                pts = a(b["output"]).astype(float)
                if np.array_equal(tt, t):
                    return pts
                return (
                    Slerp(tt, Rotation.from_quat(pts))(
                        np.clip(t, *tt[[0, -1]])
                    ).as_quat()
                    if path == "rotation"
                    else interp1d(tt, pts, axis=0)(np.clip(t, *tt[[0, -1]]))
                )

            p = values("translation")
            q = Rotation.from_quat(values("rotation"))
            local = np.tile(np.eye(4), (len(t), 1, 1))
            local[:, :3, :3] = q.as_matrix() * s.get("scale", [1, 1, 1])
            local[:, :3, 3] = p
            m[k] = m[names[up[i]]] @ local if i else local
            if i > 1:
                delta = (
                    np.linalg.norm(p - s.get("translation", [0, 0, 0]), axis=1).max()
                    * 1000
                )
                key = (
                    "max_anchor_delta_mm"
                    if k.endswith("UpperLeg")
                    else "max_bone_delta_mm"
                )
                rec[key] = max(rec[key], delta)
        rec["paired_leg_translations_428"] = 0
        for side in SIDES:
            bone = side + "UpperLeg"
            if (names.index(bone), "translation") in tracks:
                t0 = baseline[c["name"], bone]
                t1 = tracks[names.index(bone), "translation"]
                expected_leg = control(t0["output"])
                require(
                    np.array_equal(control(t0["input"]), a(t1["input"])),
                    bone + " times",
                )
                if c["name"] in retimes:
                    phase = retimes[c["name"]]
                    grid = np.arange(len(expected_leg))
                    require(
                        phase.shape == grid.shape
                        and np.all(np.diff(phase) > 0)
                        and phase[0] == 0
                        and phase[-1] == grid[-1],
                        "phase",
                    )
                    expected_leg = np.column_stack(
                        [np.interp(phase, grid, v) for v in expected_leg.T]
                    ).astype("<f4")
                require(
                    np.array_equal(expected_leg, a(t1["output"])),
                    c["name"] + " " + bone,
                )
                rec["paired_leg_translations_428"] += 1
            hand = m[side + "Hand"]

            def point(k):
                return m[side + k][:, :3, 3]

            base = np.stack([point(digit + "Proximal") for digit in DIGITS], axis=1)
            local = np.einsum(
                "nij,nkj->nki",
                np.linalg.inv(hand[:, :3, :3]),
                base - hand[:, None, :3, 3],
            )
            rest = np.array(
                [
                    nodes[names.index(side + digit + "Proximal")]["translation"]
                    for digit in DIGITS
                ]
            )
            drift = np.linalg.norm(local - rest, axis=-1).max() * 1000
            require(
                drift < 0.001 and np.min(np.linalg.det(hand[:, :3, :3])) > 0.9999,
                side + " palm",
            )
            rec[side + "_fan_mm"] = round(float(drift), 8)
            for digit in DIGITS:
                vec = point(digit + "Distal") - point(digit + "Proximal")
                require(np.isfinite(vec).all(), digit)
                rec[side + "_" + digit + "_shortest_mm"] = round(
                    float(np.min(np.linalg.norm(vec, axis=1)) * 1000), 4
                )
        require(rec["paired_leg_translations_428"] in (0, 2), "leg symmetry")
        rows.append(rec)
    require(
        sum(r["paired_leg_translations_428"] for r in rows) == 22
        and len(rows) == 213
        and max(r["max_bone_delta_mm"] for r in rows) < 0.01,
        "rig",
    )
    OUT.mkdir(exist_ok=True)
    with (OUT / "hands.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    print(
        len(rows),
        sum(r["keys"] for r in rows),
        max(r["max_anchor_delta_mm"] for r in rows),
        [
            (r["clip"], round(r["max_anchor_delta_mm"], 3))
            for r in rows
            if r["max_anchor_delta_mm"] > 0.01
        ],
    )


if __name__ == "__main__":
    main()
