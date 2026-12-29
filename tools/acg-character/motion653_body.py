"""Independent 428 response to a forward projectile, with 433 mesh compatibility."""

from hashlib import sha256
from base64 import b64decode
import csv
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
import motion429_hands as h
from motion429_rig import require
from human_deformation import read
from motion431_legs import profile
from motion433_guard import rot, unit, bend, axis, degrees
from motion433_grip import geometry
from motion430_fist import hand_pose
from motion570_body import continuous

CLIP = "chr_perfect_block"
SRC = h.SRC / "amemori_sumiha.glb"
OUT = h.BASE / "motion653"
DENSE = OUT / "body" / f"{CLIP}_85.npz"
TARGET = np.array([-0.11, 1.52, 5.2])
HIT = 6


def evidence():
    with (h.BASE / "motion649/observations.csv").open(encoding="utf-8-sig") as f:
        a = {
            (int(r["frame30"]), r["joint"]): np.array([float(r["x"]), float(r["y"])])
            for r in csv.DictReader(f)
            if r["clip"] == CLIP
        }
    for frame in (14, 21):
        require(
            (a[frame, "right_wrist"] > a[frame, "right_shoulder"]).all(),
            "Descending sword arm",
        )
    (event,) = [
        r
        for r in json.loads(
            (h.BASE / "motion431/video/observations.json").read_bytes()
        )["events"]
        if r["candidate"] == CLIP
    ]
    require(
        event["target_xy"][1]
        < event["projectile_region_xy"][1]
        < event["shield_region_xy"][1],
        "Defense reference",
    )
    return {CLIP: {"frames": 22}}


def spec(side, inv):
    # Grip around the project handle. The opposing thumb folds toward the
    # proximal index, traversing the rear surface of each calibrated radius.
    s = 1 if side == "Left" else -1
    palm = np.array([[0, s, 0], [0, 0, 1], [s, 0, 0]], float)
    center = np.array([s * (0.0385 if s == 1 else 0.03895), 0, -0.066])
    curl = (
        dict(
            Index=(34.1, 51, 47),
            Middle=(37.5, 54, 49),
            Ring=(34.5, 51, 47),
            Little=(26.5, 51, 46),
        )
        if s == 1
        else dict(
            Index=(34.8, 51, 48),
            Middle=(36.6, 54, 49),
            Ring=(36, 51, 47),
            Little=(27.85, 51, 46),
        )
    )
    thumb = (
        (-4 if s == 1 else -3.55, 25, 1),
        (15.0 if s == 1 else 15.5, 24, -20),
        (13, -1, -11),
    )
    fingers = hand_pose(side, inv, curl, thumb)
    matrix = np.eye(4)
    matrix[:3, :3] = palm @ np.linalg.inv(inv[side + "Hand"])[:3, :3]
    matrix[:3, 3] = center
    return palm, center, fingers, np.linalg.inv(matrix)


def plan(t):
    # Hips XYZ and yaw, upper chest yaw/pitch/bank, arm and forearm azimuth/elevation, then tool yaw/pitch/roll.
    # Front-left lead foot, staggered brace. Lower sword on load. Lift and advance
    # the upper rim beneath the gaze. Follow with a lateral deflection and recover.
    # fmt: off
    ready=[-.012,.800,.012,-12,-20,8,-2, 52,-66,-16,-13, -3,6,-5, -111,-62,-25,-42,-24,69,6]
    keys={
 0:ready,
 3:[-.042,.760,-.017,-5,-8,12,1, 55,-71,-19,-11,-8,7,-5, -119,-57,-27,-53,-25,83,5],
 6:[.022,.767,.066,-18,-30,13,-4, 19,-51,-9,-19,-1,-3,-3, -131,-55,-29,-65,-29,99,6],
 8:[.046,.775,.087,-23,-38,11,-6, 31,-54,1,-19,14,-1,-5, -135,-54,-33,-65,-36,101,7],
 11:[.032,.762,.061,-18,-32,13,-4, 45,-60,1,-16,16,6,-7, -131,-58,-28,-59,-28,91,5],
 15:[-.013,.778,.024,-11,-17,10,-1, 57,-67,-13,-14,4,8,-7, -117,-61,-25,-47,-22,76,6],
 21:ready}
    # fmt: on
    return PchipInterpolator(list(keys), list(keys.values()))(t)


def solve(doc, arr):
    evidence()
    bind = profile(doc, arr)
    p = {k: v[:3, 3] for k, v in bind.items()}
    rig = json.loads((h.BASE / "motion429/rig.json").read_bytes())
    parents = {k: v["parent"] for k, v in rig["bones"].items()}
    for key in rig["core"]:
        require(
            np.linalg.norm(p[key] - rig["bones"][key]["origin_m"]) < 1e-6,
            "Bind mismatch",
        )
    inv = {k: np.linalg.inv(v) for k, v in bind.items()}
    hands = {side: spec(side, inv) for side in h.SIDES}

    def frame(row):
        x, y, z, yaw, turn, pitch, tilt = row[:7]
        pos = {"Root": np.zeros(3), "Hips": np.array([x, y, z])}
        D = {"Root": np.eye(3), "Hips": rot(yaw, pitch * 0.42, tilt * 0.24)}
        metrics = {}
        props = {}

        def place(k, r):
            par = parents[k]
            pos[k] = pos[par] + D[par] @ (p[k] - p[par])
            D[k] = r

        for side, s in zip(h.SIDES, (1, -1)):
            a, b, f, toe = [side + k for k in ("UpperLeg", "LowerLeg", "Foot", "Toes")]
            place(a, np.eye(3))
            ankle = np.array([0.153 * s, 0.14315, 0.073 * s])
            shoe = rot(9 if s > 0 else -27)
            knee, n = bend(
                pos[a],
                ankle,
                np.linalg.norm(p[b] - p[a]),
                np.linalg.norm(p[f] - p[b]),
                rot(14 if s > 0 else -27)[:, 2],
            )
            ray = unit(p[f] - p[a])
            pole = p[b] - p[a]
            pole -= ray * (pole @ ray)
            D[a] = axis(knee - pos[a], n) @ axis(p[b] - p[a], pole).T
            place(b, axis(ankle - knee, n) @ axis(p[f] - p[b], pole).T)
            place(f, shoe)
            place(toe, shoe)
            require(np.linalg.norm(pos[f] - ankle) < 1e-6, "Foot drift")
            metrics[side + "_knee"] = degrees(pos[a] - knee, ankle - knee)
            metrics[side + "_ankle"] = degrees(knee - ankle, shoe[:, 2])
        for k, w in zip(("Spine", "Chest", "UpperChest"), (0.32, 0.72, 1)):
            place(
                k,
                rot(
                    yaw + (turn - yaw) * w,
                    pitch * (0.42 + 0.58 * w),
                    tilt * (0.24 + 0.76 * w),
                ),
            )
        place("Neck", rot(turn * 0.48, pitch * 0.38, tilt * 0.54))
        place("Head", rot(-1, -1, tilt * 0.14))
        for side, s, pre, cfg in [
            ("Left", 1, "left_", row[7:14]),
            ("Right", -1, "", row[14:]),
        ]:
            sh, up, lo, hand = [
                side + k for k in ("Shoulder", "UpperArm", "LowerArm", "Hand")
            ]
            bearing, elev, az, alt, ty, tx, tz = cfg
            place(
                sh,
                D["UpperChest"]
                @ rot(-12 if s == 1 else 3, 0, s * np.clip((elev + 60) * 0.21, -4, 7)),
            )
            u = rot(bearing, -elev)[:, 2]
            f = rot(az, -alt)[:, 2]
            X = u * s
            Y = unit(np.cross(f, X))
            place(up, np.column_stack([X, Y, np.cross(X, Y)]))
            palm, center, _, _ = hands[side]
            tool = rot(ty, tx, tz)
            palm = tool @ palm
            ray = palm @ unit(p[hand] - p[lo])
            wrist = R.from_quat(np.r_[np.cross(ray, f), 1 + ray @ f])
            place(lo, wrist.as_matrix() @ palm)
            place(hand, palm)
            props[pre + "rotation"] = tool
            props[pre + "origin"] = pos[hand] - tool @ center
            metrics[side + "_elbow"] = degrees(-u, f)
            metrics[side + "_wrist"] = np.degrees(wrist.magnitude())
            metrics[side + "_roll"] = np.degrees(
                np.arctan2(D[lo][:, 2] @ Y, D[lo][:, 2] @ np.cross(f, Y) * s)
            )
        q = {}
        for k, d in D.items():
            par = parents[k]
            r = D[par] @ bind[par][:3, :3] if par else np.eye(3)
            q[k] = R.from_matrix(r.T @ d @ bind[k][:3, :3]).as_quat()
        for side in h.SIDES:
            q.update(hands[side][2])
        require(set(q) == set(rig["core"]), "53 bones")
        return pos["Hips"], q, metrics, props

    grid = np.arange(85) / 4
    hip, q, metrics, props = zip(*(frame(r) for r in plan(grid)))
    curves = {k: continuous([a[k] for a in q]) for k in q[0]}
    channels = dict(
        time=(grid / 30).astype("<f4"),
        hip=np.array(hip, dtype="<f4"),
        **curves,
        **{k: np.array([a[k] for a in props]) for k in props[0]},
    )
    static = dict(
        mount=hands["Right"][-1],
        left_mount=hands["Left"][-1],
        target=TARGET,
        contact_frame=HIT,
    )
    i = 4 * HIT
    static["impact"] = (
        channels["left_origin"][i]
        + channels["left_rotation"][i, :, 2] * geometry("Left")[0][:, 2].max()
    )
    out = DENSE.parent
    out.mkdir(parents=True, exist_ok=True)
    for step in (1, 4):
        np.savez(
            out / f"{CLIP}_{len(grid[::step])}.npz",
            **{k: v[::step] for k, v in channels.items()},
            **static,
        )
    summary = {
        k: [round(min(a[k] for a in metrics), 3), round(max(a[k] for a in metrics), 3)]
        for k in metrics[0]
    }
    (OUT / "angles.json").write_text(
        json.dumps(dict(summary=summary, frames=metrics), indent=1)
    )
    print(summary, static["impact"])
    return channels["time"], channels["hip"], curves


def patch(raw):
    marker = b"const kit433="
    require(
        raw.count(marker) == 1
        and b"v.clip.name==='chr_perfect_block'?data.mount:mounts452[side]" in raw,
        "Shield branch changed",
    )
    source = raw.split(marker, 1)[1].split(b";", 1)[0]
    fields = json.loads(source)
    with np.load(DENSE) as q:
        for side, key in [("Left", "left_mount"), ("Right", "mount")]:
            g = geometry(side)
            require(
                np.array_equal(
                    np.frombuffer(b64decode(fields[side]["position"]), dtype="<f4"),
                    g[0].astype("<f4").ravel(),
                ),
                "Mesh mismatch",
            )
            fields[side]["mount"] = q[key].T.ravel().tolist()
    return raw.replace(
        marker + source, marker + json.dumps(fields, separators=(",", ":")).encode(), 1
    )


if __name__ == "__main__":
    raw, doc, arr = read(SRC)
    require(sha256(raw).hexdigest() == h.MODEL, "428")
    solve(doc, arr)
