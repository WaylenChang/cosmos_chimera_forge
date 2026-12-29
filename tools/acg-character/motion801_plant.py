"""Resolve the 801 rear knee and toe on the actual skin. Preserve both hands in world space."""

import numpy as np
from motion801_base import (
    BASE,
    lower,
    m,
    CONTROL,
    profile,
    step,
    curve,
    rot,
    mv,
    matrix,
    quat,
    tr,
    unit,
)
from motion495_body import basis
from motion797_floor import fk


def plant(q, mode, b):
    if mode not in ("jump", "run"):
        return
    c, _ = lower(mode, b)
    t = q["time"] * 30
    before = fk(q, b)
    pivot = before["Spine"][1]
    orig = before["Hips"][0]
    neutral = b["Hips"][:3, :3]
    if mode == "jump":
        w = step(t, 34, 43) - step(t, 49, 63)
        lean = curve(
            t.clip(0, 68),
            {0: 0, 34: 0, 41: 9, 43: 21, 45: 16, 47: 17, 49: 21, 60: 0, 68: 0},
        )
        frame = rot("z", lean)
    else:
        w = step(t, 20, 27)
        yaw = np.rad2deg(
            np.arctan2((orig @ neutral.T)[:, 1, 0], (orig @ neutral.T)[:, 0, 0])
        )
        frame = rot("z", (1 - w) * yaw)
    # Rotate the pelvis under the stationary first spine joint.
    pelvis = frame @ neutral
    hip = pivot - frame @ (b["Spine"][:3, 3] - b["Hips"][:3, 3])
    q["Hips"] = quat(tr(matrix(q["Root"])) @ pelvis)
    q["Spine"] = quat(tr(pelvis) @ before["Spine"][0])
    q["hip"] = hip
    for s, side in [(1, "Left"), (-1, "Right")]:
        upper, knee, foot = [side + i for i in ("UpperLeg", "LowerLeg", "Foot")]
        thigh = b[knee][:3, 3] - b[upper][:3, 3]
        shin = b[foot][:3, 3] - b[knee][:3, 3]
        u, v = np.linalg.norm(thigh), np.linalg.norm(shin)
        origin = hip + frame @ (b[upper][:3, 3] - b["Hips"][:3, 3])
        ankle = c[str(s)].copy()
        if mode == "run":
            ankle = hip + mv(frame, ankle - c["hip"])
        if mode == "jump" and s == -1:
            ankle[:, 1] += 0.055 * w + 0.212 * w * (1 - w)
            ankle[:, 2] += 0.133 * w
        d = ankle - origin
        axis = unit(d)
        dist = np.linalg.norm(d, axis=1)
        assert (dist < u + v + 0.00001).all(), (mode, side, max(dist))
        ref = c["knee" + str(s)] - c["hip"] - (b[upper][:3, 3] - b["Hips"][:3, 3])
        if mode == "run":
            # The carrier stores the rotated point, its author used the local pole.
            ref = mv(
                frame,
                mv(tr(rot("z", c["roll"])), c["knee" + str(s)] - c["hip"])
                - (b[upper][:3, 3] - b["Hips"][:3, 3]),
            )
        elif s == -1:
            ref = ref * (1 - w[:, None]) + np.array([-0.015, -u, 0]) * w[:, None]
        pole = unit(ref - axis * (axis * ref).sum(1)[:, None])
        h = (dist**2 + u * u - v * v) / (2 * dist)
        bend = h[:, None] * axis + np.sqrt(np.maximum(0, u * u - h * h))[:, None] * pole
        straight = unit(thigh + shin)
        rest = thigh - straight * (thigh @ straight)
        A = basis(bend, pole) @ basis(thigh, rest).T @ b[upper][:3, :3]
        K = basis(d - bend, pole) @ basis(shin, rest).T @ b[knee][:3, :3]
        F = c["foot" + str(s)] @ b[foot][:3, :3]
        if mode == "run":
            F = frame @ F
        for key, mat in [(upper, tr(pelvis) @ A), (knee, tr(A) @ K), (foot, tr(K) @ F)]:
            mask = (w > 0) if mode == "run" else np.full(len(t), s == 1) | (w > 0)
            mask |= np.abs(lean) > 0 if mode == "jump" else False
            q[key] = quat(np.where(mask[:, None, None], mat, matrix(q[key])))
    after = fk(q, b)
    for key in ("Spine", "UpperChest", "Head"):
        assert np.max(abs(after[key][1] - before[key][1])) < 2e-6


def audit():
    from motion434_screen import fk as full, skin_mesh
    from motion742_check import linear

    _, d, a = m.read(CONTROL / m.MODEL)
    b = profile(d, a)
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    label = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    skin = linear(names, x, j, w)
    results = {}
    for k, e in [("jump", 43), ("roll", 46), ("dash", 32)]:
        q = dict(np.load(BASE / ("chr_atk_sword_1h_" + k + ".npz")))
        plant(q, "run" if k == "dash" else k, b)
        mat, D = full(d, a, q)
        out = []
        for i in range((e - 3) * 4, (e + 22) * 4):
            v = skin @ np.stack([D[n][i, :3] for n in names]).transpose(
                0, 2, 1
            ).reshape(-1, 3)
            out.append(
                [
                    i / 4,
                    mat["RightLowerLeg"][i, 1, 3],
                    v[(label == "RightLowerLeg") | (label == "RightUpperLeg"), 1].min(),
                    v[(label == "LeftFoot") | (label == "LeftToes"), 1].min(),
                    v[(label == "RightFoot") | (label == "RightToes"), 1].min(),
                ]
            )
        results[k] = out
        print(k, np.round(out[::4], 4))
    return results


if __name__ == "__main__":
    audit()
