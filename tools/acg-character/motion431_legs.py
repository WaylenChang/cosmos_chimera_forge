"""Standing-block leg design from 684–716. Return complete posed GLB world frames."""

import csv
import json
import hashlib
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation

from human_deformation import read, unit

ROOT = Path(__file__).resolve().parents[2] / "Art/_incoming"
REFERENCE = ROOT / "motion430/video"
SOURCE = ROOT / "astraArt18/fitting/motion430/amemori_sumiha.glb"
SIDES = ("Left", "Right")
PARTS = ("UpperLeg", "LowerLeg", "Foot", "Toes")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def profile(doc, arr):
    (skin,) = doc["skins"]
    names = [doc["nodes"][i]["name"] for i in skin["joints"]]
    matrices = np.linalg.inv(
        arr(skin["inverseBindMatrices"])
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)
        .astype(float)
    )
    bind = dict(zip(names, matrices))
    check(len(bind) == len(names), "Duplicate bone")
    for side in SIDES:
        p = "Hips"
        for k in PARTS:
            child = side + k
            check(
                skin["joints"][names.index(child)]
                in doc["nodes"][skin["joints"][names.index(p)]]["children"],
                "Incorrect parent",
            )
            p = child
    return bind


def curves():
    with (REFERENCE / "stroke.csv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    samples = {
        p["frame"]: p for p in json.loads((REFERENCE / "pose.json").read_bytes())
    }
    frames = np.arange(684, 717)
    check([int(r["frame"]) for r in rows] == frames.tolist(), "Unexpected phase grid")
    points = np.array([samples[i]["image_xy_visibility_presence"] for i in frames])

    def filtered(field, ids):
        ok = (points[:, ids, 2:].min((1, 2)) >= 0.70) & np.array(
            [bool(r[field]) for r in rows]
        )
        check(ok.sum() >= 24, "Not enough reliable observations for " + field)
        # Masked smoothing only drives an envelope. It never supplies missing
        # joint coordinates. Image angles are not anatomical target angles.
        y = np.array([float(r[field] or 0) for r in rows])
        w = gaussian_filter1d(ok.astype(float), 1.2)
        return gaussian_filter1d(np.where(ok, y, 0.0), 1.2) / w

    x = filtered("hip_x", [23, 24])
    y = filtered("hip_y", [23, 24])
    heel = filtered("right_heel_y", [30])
    left = filtered("left_knee_included_deg", [23, 25, 27])
    right = filtered("right_knee_included_deg", [24, 26, 28])

    def scale(a):
        return (a - a.min()) / np.ptp(a)

    i = np.arange(33)

    def ramp(v):
        v = np.clip(v, 0, 1)
        return v * v * (3 - 2 * v)

    # The take begins with residual heel lift from the preceding stroke.
    # Keep one new lift and blend both recovery boundaries to planted feet.
    envelope = ramp(i / 6) * ramp((32 - i) / 5)
    transfer = (scale(-x) - 0.45) * envelope
    drop = (0.60 * scale(y) + 0.4 * scale(-left)) * envelope
    lift = scale(-heel) * ramp((i - 13) / 5) * ramp((31 - i) / 4)
    lift = np.maximum(lift - 0.08, 0) / 0.92
    turn = CubicSpline(
        [0, 6, 12, 15, 18, 20, 23, 26, 29, 32],
        [0, -11, -25, -31, -27, -17, 0, 5, 3, 0],
        bc_type="periodic",
    )(i)
    push = scale(-right) * envelope
    return np.column_stack(
        [
            0.075 * transfer,
            0.807 - 0.046 * drop - 0.006 * push,
            0.076 * transfer,
            turn,
            26 * lift,
        ]
    )


def rotate(axis, deg):
    return Rotation.from_euler(axis, deg, degrees=True).as_matrix()


def frame(a, b, p):
    along = unit(b - a)
    normal = unit(np.cross(along, p))
    return np.column_stack((along, np.cross(normal, along), normal))


def transform(bind, position, rotation):
    m = np.eye(4)
    m[:3, :3] = rotation @ bind[:3, :3]
    m[:3, 3] = position
    return m


def solve(doc, arr):
    bind = profile(doc, arr)
    joints = {n: m[:3, 3] for n, m in bind.items()}
    out = {n: [] for n in ["Hips"] + [s + p for s in SIDES for p in PARTS]}
    for x, y, z, yaw, lift in curves():
        pelvis = np.array([x, y, z])
        turn = rotate("y", yaw)
        out["Hips"].append(transform(bind["Hips"], pelvis, turn))
        for s, sign in zip(SIDES, (1, -1)):
            names = [s + p for p in PARTS]
            a, b, c, d = [joints[n] for n in names]
            hip = pelvis + turn @ (a - joints["Hips"])
            planted = np.array([sign * 0.20, c[1], 0.18 if sign > 0 else -0.14])
            flat = rotate("y", 9 if sign > 0 else -19)
            rolling = flat @ rotate("x", 0 if sign > 0 else lift)
            toe = planted + flat @ (d - c)
            ankle = toe + rolling @ (c - d)
            length = np.linalg.norm(ankle - hip)
            thigh = np.linalg.norm(b - a)
            shin = np.linalg.norm(c - b)
            u = unit(ankle - hip)
            dist = (thigh**2 - shin**2 + length**2) / (2 * length)
            check(abs(dist) < thigh, "Unreachable foot plant")
            pole = rotate("y", (14 if sign > 0 else -20) + 0.23 * yaw)[:, 2]
            bend = unit(pole - u * (pole @ u))
            knee = hip + dist * u + np.sqrt(thigh**2 - dist**2) * bend
            bind_pole = b - (a + unit(c - a) * ((b - a) @ unit(c - a)))
            upper = frame(hip, knee, bend) @ frame(a, b, bind_pole).T
            lower = frame(knee, ankle, bend) @ frame(b, c, bind_pole).T
            for n, position, q in zip(
                names, [hip, knee, ankle, toe], [upper, lower, rolling, flat]
            ):
                out[n].append(transform(bind[n], position, q))
    return {name: np.stack(values) for name, values in out.items()}


def verify(doc, arr):
    result = solve(doc, arr)
    bind = profile(doc, arr)
    for k, v in result.items():
        check(
            v.shape == (33, 4, 4) and np.max(abs(v[0] - v[-1])) < 1e-9, "Loop seam " + k
        )
        check(np.max(abs(np.linalg.det(v[:, :3, :3]) - 1)) < 1e-5, "Reflected " + k)
    for side in SIDES:
        names = [side + p for p in PARTS]
        a, b, c, d = [result[k][:, :3, 3] for k in names]
        knee = np.degrees(
            np.arccos(np.sum(unit(a - b) * unit(c - b), axis=1).clip(-1, 1))
        )
        print(
            side,
            "knee included",
            knee.min(),
            knee.max(),
            "ankle y",
            c[:, 1].min(),
            c[:, 1].max(),
        )
        parent = "Hips"
        for n in names:
            local = np.linalg.inv(result[parent]) @ result[n]
            rest = np.linalg.inv(bind[parent]) @ bind[n]
            check(np.max(abs(local[:, :3, 3] - rest[:3, 3])) < 1e-7, "Stretched " + n)
            r = Rotation.from_matrix(local[:, :3, :3])
            print(
                n,
                "max local step",
                np.degrees((r[1:] * r[:-1].inv()).magnitude()).max(),
            )
            parent = n
        check(np.ptp(d, axis=0).max() < 1e-8, "Toe drift")
    print("hip", result["Hips"][:, :3, 3].min(0), result["Hips"][:, :3, 3].max(0))


if __name__ == "__main__":
    raw, doc, arr = read(SOURCE)
    check(
        hashlib.sha256(raw).hexdigest()
        == "46240da1c522ff654fadd664e91d53148736f3331dd3d9acbbf21a441e049f29",
        "Unexpected 430",
    )
    verify(doc, arr)
