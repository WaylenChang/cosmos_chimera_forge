"""Rebuild elbow hinge frames for existing bare-hand takes without moving landmarks."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d
import motion429_hands as h
import motion430_stage as base
from motion432_extra import plane, unit
from motion430_free import axis_rotation
from motion429_rig import require

OUT = base.OUT.with_name("motion432") / "free"


def smooth(x, w, loop):
    n = len(x)
    D = np.diff(np.eye(n), axis=0)
    dd = np.diff(D, axis=0)
    A = np.diag(w) + 0.082 * D.T @ D + 0.086 * dd.T @ dd
    if loop:
        diff = np.eye(n)[0] - np.eye(n)[-1]
        A += 60 * np.outer(diff, diff)
    return np.linalg.solve(A + np.eye(n) * 1.0e-8, x * w)


def calibrate(data, w, inv, order, doc, side):
    upper, lower, hand = [side + k for k in ["UpperArm", "LowerArm", "Hand"]]
    U, F, H = [R.from_quat(data[k, "rotation"]) for k in (upper, lower, hand)]

    def offset(k):
        return data.get(
            (k, "translation"),
            np.tile(doc["nodes"][order[k][0]]["translation"], (len(U), 1)),
        )

    flex, theta = plane(w, inv, side)
    weights = np.clip((flex - 4) / 18, 0, 1) ** 2 + 0.0001
    good = weights > 0.02
    close = (
        abs(U[0].as_quat() @ U[-1].as_quat()) > 0.99995
        and abs(F[0].as_quat() @ F[-1].as_quat()) > 0.99995
    )
    if np.any(good):
        angles = np.interp(
            np.arange(len(U)), np.nonzero(good)[0], np.unwrap(np.radians(theta[good]))
        )
        angles -= np.round(np.median(angles) / (2 * np.pi)) * 2 * np.pi
        bias = smooth(angles, weights, close)
    else:
        bias = np.zeros(len(U))
    upper_offset = R.from_rotvec(unit(offset(lower)) * bias[:, None])
    new_U = U * upper_offset
    ref_F = upper_offset.inv() * F
    bu, bf = [R.from_matrix(np.linalg.inv(inv[k])[:3, :3]) for k in [upper, lower]]
    axis = unit(offset(hand))
    _, roll = axis_rotation(bu * ref_F * bf.inv(), bf.apply(axis))
    fixed = np.clip(roll, -1.41, 1.41)
    fixed = gaussian_filter1d(fixed, 0.58, mode="nearest")
    delta = smooth(fixed, np.ones(len(U)), close) - roll
    undo = R.from_rotvec(axis * delta[:, None])
    new_F = ref_F * undo
    new_H = R.from_rotvec(axis * np.clip(-delta, -0.11, 0.11)[:, None]) * H
    out = {k: q.as_quat() for k, q in zip([upper, lower, hand], [new_U, new_F, new_H])}
    return out, (flex, theta, roll, delta)


def solve(doc, arr):
    _, d, a = h.read(base.STAGE / base.MODEL)
    require(
        base.release.digest(base.STAGE / base.MODEL)
        == "46240da1c522ff654fadd664e91d53148736f3331dd3d9acbbf21a441e049f29",
        "wrong hand study",
    )
    require(d["nodes"] == doc["nodes"], "different bind")
    groups = {
        r["clip"]: r["group"]
        for r in json.loads((base.OUT / "trial.json").read_bytes())
        if r["group"] != "expansion"
    }
    changes = {}
    rows = []
    order, inv, _ = h.rig(d, a)
    for name, t, c in h.clips(d, a, order):
        if name not in groups:
            continue
        w = h.pose(d["nodes"], order, c, len(t))
        out = {
            k: q
            for (k, prop), q in c.items()
            if prop == "rotation"
            and any(
                k.startswith(side + finger) for side in h.SIDES for finger in h.DIGITS
            )
        }
        for side in h.SIDES:
            u, (flex, theta, roll, delta) = calibrate(c, w, inv, order, d, side)
            out.update(u)
            wi = h.pose(
                d["nodes"],
                order,
                c | {(k, "rotation"): v for k, v in u.items()},
                len(t),
            )
            _, after = plane(wi, inv, side)
            drift = max(
                np.linalg.norm(
                    wi[side + k][:, :3, 3] - w[side + k][:, :3, 3], axis=1
                ).max()
                for k in ("LowerArm", "Hand")
            )
            require(drift < 0.00001, "shift")
            strong = flex > 16

            def step(q):
                r = R.from_quat(q)
                return float(np.degrees((r[1:] * r[:-1].inv()).magnitude()).max())

            rows.append(
                dict(
                    clip=name,
                    side=side,
                    drift_mm=float(drift * 1000),
                    before_deg=float(abs(theta[strong]).max(initial=0)),
                    after_deg=float(abs(after[strong]).max(initial=0)),
                    twist_deg=float(np.degrees(abs(roll + delta).max())),
                    palm_delta_deg=float(
                        np.degrees(
                            (
                                R.from_matrix(wi[side + "Hand"][:, :3, :3])
                                * R.from_matrix(w[side + "Hand"][:, :3, :3]).inv()
                            ).magnitude()
                        ).max()
                    ),
                    local_step_deg=max(step(q) for q in u.values()),
                )
            )
        require(len(out) == 36, "digit count")
        changes[name] = out
    require(set(changes) == set(groups), "coverage")
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "hinge.json").write_text(json.dumps(rows, indent=1))
    return changes


if __name__ == "__main__":
    _, d, a = h.read(base.prev.STAGE / base.MODEL)
    solve(d, a)
    items = json.loads((OUT / "hinge.json").read_bytes())
    for k in [
        "drift_mm",
        "before_deg",
        "after_deg",
        "twist_deg",
        "palm_delta_deg",
        "local_step_deg",
    ]:
        print(
            k,
            [
                (r["clip"], r["side"], round(r[k], 3))
                for r in sorted(items, key=lambda i: i[k], reverse=True)[:4]
            ],
        )
