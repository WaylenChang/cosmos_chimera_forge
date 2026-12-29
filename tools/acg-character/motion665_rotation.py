"""Resolve palm motion into inherited rotations, forearm roll and wrist-local changes."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion665_study import (
    setup,
    tracks,
    capture,
    clips,
    tags,
    fk,
    save,
    OUT,
    err,
    dense,
    mesh,
    posed,
    parts,
)
from motion665_repair import candidate
from motion635_audit import axis_rotation, step, change, h
from motion653_inspect import blocked
from motion430_skin import unit
from motion517_fit import hand_mesh


def rows(doc, arr, k, q, source):
    m, d = fk(doc, arr, q)
    for s, sign in zip(h.SIDES, [1, -1]):
        upper, lower, hand = [s + v for v in ("UpperArm", "LowerArm", "Hand")]

        def rel(parent, child):
            return R.from_matrix(
                d[parent][:, :3, :3].transpose(0, 2, 1) @ d[child][:, :3, :3]
            )

        def centre(key):
            return m[key][:, :3, 3]

        axis = unit(np.array([[0.188 * sign, -0.006, 0]]))[0]
        _, roll = axis_rotation(rel(upper, lower), axis)
        swing, spin = axis_rotation(rel(lower, hand), axis)
        values = dict(
            upper_step=step(R.from_quat(q[upper])),
            lower_step=step(R.from_quat(q[lower])),
            wrist_step=step(R.from_quat(q[hand])),
            signed_roll=np.degrees(roll),
            spin=np.degrees(spin),
            bend=np.degrees(swing.magnitude()),
            palm_step=change(-d[hand][:, :3, 1]),
            forearm_step=change(unit(centre(hand) - centre(lower))),
        )
        values["elbow"] = np.rad2deg(
            np.arccos(
                (
                    unit(centre(upper) - centre(lower))
                    * unit(centre(hand) - centre(lower))
                )
                .sum(1)
                .clip(-1, 1)
            )
        )
        for key in [lower, hand]:
            values[key + "_mm"] = np.r_[
                0, np.linalg.norm(np.diff(centre(key), axis=0), axis=1) * 1000
            ]
        for finger in h.DIGITS:
            values[finger + "_max_local_step"] = np.max(
                [step(R.from_quat(q[s + finger + joint])) for joint in h.LINKS], axis=0
            )
        for i, t in enumerate(q["time"]):
            point = centre(lower)[i] - centre(upper)[i]
            yield dict(
                clip=k,
                source=source,
                side=s,
                frame30=round(float(t * 30), 4),
                **{key: round(float(a[i]), 5) for key, a in values.items()},
                elbow_relative_mm=" ".join(
                    str(round(float(v) * 1000, 3)) for v in point
                ),
            )


def view(doc, arr, src, q):
    _, d = fk(doc, arr, dense(q))
    name = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    mats = np.stack([d[k] for k in name], axis=1)
    eyes = [mesh(doc, src, k) for k in ["Iris", "Iris.001"]]
    hand = [hand_mesh(doc, src, "Right")] + [mesh(doc, src, k) for k in parts("Right")]
    result = []
    for i, A in enumerate(mats):
        geometry = np.vstack([posed(A, z)[0][z[-1]] for z in hand])
        for s, e in zip(["Right", "Left"], eyes):
            x = posed(A, e)[0].mean(0)
            if blocked(x, x + d["Head"][i, :3, 2] * 5, geometry):
                result.append((i / 4, s))
    return result


if __name__ == "__main__":
    doc, arr, src, d0, a0 = setup()
    full = []
    report = {}
    for k, tag in zip(clips, tags):
        z, res = capture(doc, arr, k, tag)
        variants = {"428": tracks(d0, a0, k), "641": tracks(doc, arr, k), str(tag): z}
        if k == clips[1]:
            variants["665"] = candidate(doc, arr)[1]
        record = report[k] = dict(capture_residual_mm=res * 1000)
        for label, q in variants.items():
            full.extend(rows(doc, arr, k, q, label))
            if label == "428":
                continue
            result = view(doc, arr, src, q)
            record[label] = dict(iris_forward_blocked_by_right_hand=result)
            print(k, label, result)
        old = variants["641"]
        record["player_diff_deg"] = {
            key: float(err(old[key][:-1], z[key]).max())
            for key in z
            if key not in ("hip", "time")
        }
        if k == clips[1]:
            q = variants["665"]
            record["delta_641_deg"] = {
                key: err(old[key], q[key]).tolist()
                for key in q
                if key not in ("hip", "time") and not np.array_equal(old[key], q[key])
            }
            print(record["delta_641_deg"])
    save("angles", full)
    (OUT / "rotation.json").write_text(json.dumps(report, indent=1))
