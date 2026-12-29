from motion666_roll import (
    ROOT,
    h,
    read,
    digest,
    tracks,
    sample,
    order_all,
    contacts,
    points,
    heights,
)
import numpy as np
import json
import csv

OUT = ROOT / "motion674"
NAME = "chr_field_deploy"
P = ROOT / "astraArt18/fitting/motion667/amemori_sumiha.glb"


def rig():
    _, d, a = h.read(P)
    order, inv, patch = h.rig(d, a)
    order_all(d, order)
    t, q = tracks(d, a, NAME)
    dense = sample(q, len(t), 4)
    m = h.pose(d["nodes"], order, dense, (len(t) - 1) * 4 + 1)
    return d, a, t, q, m, inv, patch


def validate(d, a, q, t):
    assert len(t) == 49 and np.allclose(t, np.arange(49) / 30)
    assert digest(P) == read(P.parent / "667.json")["inputs"][P.name]
    base = ROOT.parent.parent
    data = read(base / "Data/character-anims/character-anims.json")
    assert len(data) == 3
    for v in data:
        (c,) = [c for c in v["clips"] if c["action_id"] == "field_deploy"]
        assert (
            c["hand"] == "none"
            and not c["loop"]
            and not c["root_motion"]
            and c["frames"] == 48
            and c["duration_ms"] == 1600
        )
        assert c["events"] == [dict(name="ev_spawn_fx", frame=30, time_ms=1000)]
    assert all(node.get("name") != "Socket_Ground_FX" for node in d["nodes"])
    compare = {}
    for label in ("cloth428", "motion559", "motion638"):
        f = P.parent.parent / label / P.name
        if label == "cloth428":
            assert digest(f) == h.MODEL
        _, doc, arr = h.read(f)
        tc, qc = tracks(doc, arr, NAME)
        assert np.array_equal(tc, t) and set(qc) == set(q)
        changed = [".".join(key) for key in q if not np.array_equal(q[key], qc[key])]
        compare[label] = changed
    assert not compare["motion638"]
    assert set(compare["cloth428"]) == {
        "Root.translation",
        "LeftUpperArm.rotation",
        "LeftLowerArm.rotation",
        "LeftHand.rotation",
        "RightLowerArm.rotation",
        "RightHand.rotation",
    }
    source = read(ROOT / "motion519/observations.json")["field"]
    assert source["clip"] == NAME
    return dict(
        input_sha256=digest(P),
        channel_count=len(q),
        changed_vs=compare,
        reference=source,
    )


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def run():
    OUT.mkdir(exist_ok=True)
    d, a, t, q, m, inv, patch = rig()
    summary = validate(d, a, q, t)
    mesh = contacts(d, a)
    skin, mat = points(m, inv, mesh)
    groups = mesh[-1]
    z = heights(mat, mesh)

    def world(k):
        return m[k][:, :3, 3]

    # The 428 bind hand extends laterally with the thumb forward and palm down.
    wrist = world("RightHand")
    fingers = world("RightMiddleProximal")
    hand = unit(fingers - wrist)
    palm = unit(
        np.cross(world("RightIndexProximal") - world("RightLittleProximal"), hand)
    )
    assert (
        np.max(
            np.linalg.norm(palm + (m["RightHand"] @ inv["RightHand"])[:, :3, 1], axis=1)
        )
        < 1e-4
    )
    center = 0.5 * (wrist + fingers)
    righttips = {
        k: sum((m[bone] @ coeff)[:, :3] for bone, coeff in p.items())
        for k, p in patch.items()
        if k.startswith("Right")
    }
    # Local game datum, independent of the animated hip, hand and Root.y.
    anchor = world("Root")[120] * [1, 0, 1]
    assert np.max(np.abs(world("Root")[:, [0, 2]])) < 1e-6
    target = unit(anchor - center)
    angle = np.degrees(np.arccos(np.sum(target * palm, axis=1).clip(-1, 1)))
    intercept = center[120] + palm[120] * (-center[120, 1] / palm[120, 1])
    # The 638 receipt corresponds to the exact same sampled channels.
    rcpt = read(ROOT / "motion638/views/chr_field_deploy.json")["frames"]
    assert len(rcpt) == 48 and not any(r["held"] for r in rcpt)
    frames = [f["joints"] for f in rcpt]
    residual = {
        k: float(
            1000
            * np.max(
                np.linalg.norm(
                    world(k)[:-1:4] - np.array([f[k][:3] for f in frames]), axis=1
                )
            )
        )
        for k in frames[0]
    }
    diff = (
        np.array(
            [
                min(v[1] for k, v in f["floor480"].items() if "Lug sole" in k) * 1000
                for f in rcpt
            ]
        )
        - z["All"][:-1:4]
    )
    assert np.max(abs(diff)) < 0.1
    # Track the same material vertex under the left toe throughout the action.
    idx = groups["LeftSole"]
    x = mesh[1][idx]
    foot = m["LeftFoot"] @ inv["LeftFoot"]
    sole = foot[:, :3, :3] @ x.T + foot[:, :3, 3:4]
    assert np.max(abs(sole[:, 1].min(axis=1) * 1000 - z["LeftSole"])) < 0.01
    point = sole[:, :, np.argmin(sole[120, 1])]
    slide = np.linalg.norm(point[:, [0, 2]] - point[120, [0, 2]], axis=1) * 1000
    support = []
    for p in sole:
        support.append(p[:, p[1] < 0.002].mean(axis=1))
    support = np.array(support)
    summary.update(
        receipt638_max_mm=max(residual.values()),
        receipt638_sole_max_mm=float(np.max(abs(diff))),
        held_638_frames=0,
        shoe_left_mm=[
            float(v)
            for v in (
                z["LeftSole"].min(),
                z["LeftSole"][:-4].min(),
                z["LeftSole"].max(),
                z["LeftSole"][-1],
            )
        ],
        shoe_right_mm=[float(v) for v in (z["RightSole"].min(), z["RightSole"].max())],
        material_point_XZ_span_mm=(np.ptp(point[:, [0, 2]], axis=0) * 1000).tolist(),
        point_height_range_mm=(
            np.array([point[:, 1].min(), point[:, 1].max()]) * 1000
        ).tolist(),
        point_max_event_offset_mm=float(slide[112:129].max()),
        contact_band_XZ_span_mm=(np.ptp(support[:, [0, 2]], axis=0) * 1000).tolist(),
        hand_minimum_frame=float(z["RightFingers"].argmin() / 4),
        hand_min_mm=float(z["RightFingers"].min()),
        event=dict(
            frame=30,
            seconds=1.0,
            player_local_floor_m=anchor.tolist(),
            plane_up=[0, 1, 0],
            right_wrist_m=wrist[120].tolist(),
            mean_palm_m=center[120].tolist(),
            palm_normal=palm[120].tolist(),
            long_axis=hand[120].tolist(),
            angle_to_anchor_deg=float(angle[120]),
            palm_ray_ground_m=intercept.tolist(),
            ray_radius_m=float(np.linalg.norm(intercept - anchor)),
            finger_low_mm=float(z["RightFingers"][120]),
            right_tips_m={k: p[120].tolist() for k, p in righttips.items()},
            left_sole_mm=float(z["LeftSole"][120]),
            right_sole_mm=float(z["RightSole"][120]),
        ),
    )
    rows = []
    for i in range(len(wrist)):
        out = dict(
            frame=i / 4,
            t=i / 120,
            spawn=int(i == 120),
            left_sole_mm=z["LeftSole"][i],
            right_sole_mm=z["RightSole"][i],
            low_right_digit_mm=z["RightFingers"][i],
            inward_angle_deg=angle[i],
        )
        for col, v in [
            ("root_m", world("Root")[i]),
            ("hips_m", world("Hips")[i]),
            ("left_wrist_m", world("LeftHand")[i]),
            ("wrist_m", wrist[i]),
            ("axis", hand[i]),
            ("palm", palm[i]),
            ("left_material_m", point[i]),
            ("left_contact_m", support[i]),
        ]:
            for k, x in zip("xyz", v):
                out[col + "_" + k] = x
        if i >= 120:
            for k, x in zip("xyz", anchor):
                out["floor_m_" + k] = x
        rows.append({k: round(float(v), 8) for k, v in out.items()})
    with (OUT / "samples.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[-1].keys())
        writer.writeheader()
        writer.writerows(rows)
    (OUT / "audit.json").write_text(json.dumps(summary, indent=2))
    print(
        json.dumps(
            {k: v for k, v in summary.items() if k not in ("reference", "changed_vs")}
        ),
        flush=True,
    )
    return mesh, skin, center, palm, anchor, hand


if __name__ == "__main__":
    run()
