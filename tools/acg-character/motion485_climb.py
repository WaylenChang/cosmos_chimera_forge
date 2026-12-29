"""485. Minimum arm-only clearance on the 445 CC0 ledge climb."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
import torch as t
from motion445_stage import MODEL, STAGE, OUT as CONTROL
import motion429_hands as rig
from motion429_hands import check, read
from motion430_free import axis_rotation
from motion432_extra import unit, plane
from motion434_screen import fk
from motion443_body import continuous

OUT = CONTROL.parent / "motion485"
CLIP = "chr_ledge_climb_up"
SIDES = ["Left", "Right"]
F = np.arange(105)


def ramp(lo, hi):
    x = ((F - lo) / (hi - lo)).clip(0, 1)
    return x * x * (3 - 2 * x)


def pulse(a, b, c, d):
    return ramp(a, b) * (1 - ramp(c, d))


def source(doc, arr):
    order, inv, _ = rig.rig(doc, arr)
    times, d = next(
        (tt, tracks) for k, tt, tracks in rig.clips(doc, arr, order) if k == CLIP
    )
    check(np.max(np.abs(times - F / 30)) < 1e-6, "Unexpected timeline")
    data = json.loads((CONTROL / "views" / (CLIP + ".json")).read_bytes())
    check(data["bare"] and len(data["frames"]) == 104, "Expected full 445 capture")
    joints = {
        k: np.array([f["joints"][k] for f in data["frames"]])
        for k in data["frames"][0]["joints"]
    }
    q = {"time": times, "hip": d["Hips", "translation"]}
    # The hand audit iterator deliberately excludes legs, neck and head.
    # Read every actual core rotation before evaluating self-contact.
    anim = next(a for a in doc["animations"] if a["name"] == CLIP)
    for ch in anim["channels"]:
        n = doc["nodes"][ch["target"]["node"]]["name"]
        if ch["target"]["path"] != "rotation" or n not in joints:
            continue
        slot = anim["samplers"][ch["sampler"]]
        check(np.allclose(arr(slot["input"]).reshape(-1), times), "Channel timeline")
        q[n] = arr(slot["output"]).astype(float)
    check(set(joints).issubset(q), "Missing core pose")
    m, _ = fk(doc, arr, q)
    for b in ["Head", "LeftLowerLeg", "RightLowerLeg", "LeftUpperArm", "RightUpperArm"]:
        diff = (m[b][:-1, :3, 3] - m["Hips"][:-1, :3, 3]) - (
            joints[b][:, :3] - joints["Hips"][:, :3]
        )
        check(
            np.max(np.linalg.norm(diff, axis=1)) < 0.004,
            "Unexpected 445 FK difference at " + b,
        )
    return q, inv, joints


def fingers(q, inv):
    # Keep the authored hook at entry. For the press use the broad support
    # hand already present in the same open-source clip, reducing distal curl.
    out = {}
    w = pulse(11, 21, 54, 64)
    for s, sign in zip(SIDES, [1, -1]):
        for j, d in enumerate(("Index", "Middle", "Ring", "Little")):
            for link, b in enumerate(("Proximal", "Intermediate", "Distal")):
                name = s + d + b
                parent = s + (
                    "Hand" if link == 0 else d + ["Proximal", "Intermediate"][link - 1]
                )
                pre = R.from_matrix(np.linalg.inv(inv[parent])[:3, :3])
                post = R.from_matrix(inv[name][:3, :3])
                src = R.from_quat(q[name])
                support = pre * src[51] * post
                rv = support.as_rotvec()
                rv[2] = -sign * np.deg2rad([1.5, 3, 1.8][link]) * (1 + 0.06 * j)
                dest = pre.inv() * R.from_rotvec(rv) * post.inv()
                out[name] = continuous(
                    (
                        src * R.from_rotvec((src.inv() * dest).as_rotvec() * w[:, None])
                    ).as_quat()
                )
        for b in ["Proximal", "Intermediate", "Distal"]:
            name = s + "Thumb" + b
            src = R.from_quat(q[name])
            out[name] = continuous(
                (
                    src * R.from_rotvec((src.inv() * src[51]).as_rotvec() * w[:, None])
                ).as_quat()
            )
    return out


def arm(q, inv, side, sign, world, delta):
    t.set_num_threads(1)

    def T(v):
        return t.as_tensor(np.asarray(v), dtype=t.float64)

    def sq(x):
        return x.square().sum()

    def norm(x):
        return t.linalg.vector_norm(x, dim=-1, keepdim=True)

    def hat(x):
        return x / norm(x).clamp(min=1e-10)

    def mv(r, x):
        return (r @ x[..., None]).squeeze(-1)

    def rot(axis, a):
        if isinstance(a, float):
            a = T([a])
        c, s = a.cos(), a.sin()
        z = c * 0
        o = z + 1
        rows = (
            [o, z, z, z, c, -s, z, s, c],
            [c, z, s, z, o, z, -s, z, c],
            [c, -s, z, s, c, z, z, z, o],
        )
        return t.stack(rows[axis], 1).reshape(-1, 3, 3)

    def align(a, b):
        r = t.linalg.cross(a, b)
        j, k, lst = r.unbind(1)
        z = 0 * j
        cross = t.stack([z, -lst, k, lst, z, -j, -k, j, z], 1).reshape(-1, 3, 3)
        return (
            T(np.eye(3))
            + cross
            + cross @ cross / (1 + (a * b).sum(1)).clamp(min=1e-8)[:, None, None]
        )

    def smooth(q, v, a):
        a1 = q[1:] - q[:-1]
        return sq(a1 / v) + sq((a1[1:] - a1[:-1]) / a)

    A, B, H = [side + k for k in ("UpperArm", "LowerArm", "Hand")]

    def center(b):
        return T(world[b][:, :3, 3])

    shoulder, elbow, wrist = map(center, [A, B, H])
    dU = elbow - shoulder
    dL = wrist - elbow
    b0, b1, b2 = [np.linalg.inv(inv[k])[:3, 3] for k in [A, B, H]]
    shaft = unit(b2 - b1)
    ax = T(np.tile(shaft, (len(F), 1)))
    x0 = T(delta[A][:, :3, :3])
    x1 = T(delta[B][:, :3, :3])
    x2 = T(delta[H][:, :3, :3])
    _, off = plane(world, inv, side)
    _, rs = axis_rotation(
        R.from_matrix(delta[A][:, :3, :3]).inv() * R.from_matrix(delta[B][:, :3, :3]),
        ax.numpy(),
    )
    original = R.from_matrix(delta[B][:, :3, :3]).inv() * R.from_matrix(
        delta[H][:, :3, :3]
    )
    orig = T(original.as_rotvec()[:, 2])
    influence = T(ramp(0, 7))
    support = T(pulse(7, 16, 51, 62))
    load = T(pulse(21, 29, 48, 55))
    side_step = T(pulse(28, 36, 49, 56))
    # Derive the relative press plane from the original bilateral wrists.
    # Leave room for the incoming knee while both hands share the same height.
    reference = (center("RightHand")[:, 1] + center("LeftHand")[:, 1]) * 0.5
    deck = (
        reference - 0.024 * T(pulse(23, 30, 34, 40)) + 0.052 * T(pulse(39, 44, 48, 55))
    )
    early = T(pulse(0, 6, 10, 15))
    recovery = T(ramp(58, 69))
    sweep = T(pulse(34, 43, 52, 61))
    tar_roll = T(rs) * (1 - support) - sign * 1.14 * support
    tar_flex = orig * (1 - support) + sign * (0.10 + 0.69 * load) * support
    prox = T(np.deg2rad(off))
    x = t.zeros((len(F), 10), dtype=t.float64, requires_grad=True)
    guide = []
    for b in [
        side + d + p
        for d in ("Index", "Middle", "Little", "Thumb")
        for p in ("Proximal", "Distal")
    ]:
        guide.append(mv(x2.transpose(1, 2), center(b) - wrist))
    guide = t.stack(guide, 1)
    torso = t.stack(
        [center(k) for k in ["Head", "Neck", "UpperChest", "Chest", "Spine", "Hips"]], 1
    )
    r0 = T([0.173, 0.109, 0.158, 0.155, 0.142, 0.153])
    thigh = center(side + "UpperLeg")
    knee = center(side + "LowerLeg")
    ankle = center(side + "Foot")
    legs = t.stack(
        [thigh * (1 - u) + knee * u for u in (0, 0.2, 0.4, 0.6, 0.8, 1)]
        + [knee * (1 - u) + ankle * u for u in (0.2, 0.4, 0.6, 0.8)],
        1,
    )
    r1 = T([0.117, 0.112, 0.102, 0.093, 0.082, 0.081, 0.078, 0.076, 0.072, 0.067])
    if sign == 1:
        # The opposite lifted boot turns laterally between the forearms.
        ankle_right = center("RightFoot")
        toe_right = center("RightToes")
        boot = t.stack(
            [ankle_right, toe_right, toe_right + 0.68 * (toe_right - ankle_right)], 1
        )

    def run(final=False):
        if not final:
            opt.zero_grad()
        y = x * influence[:, None]
        U = hat(dU + 0.05 * y[:, :3])
        L = hat(dL + 0.08 * y[:, 3:6])
        E = shoulder + norm(dU) * U
        W = E + norm(dL) * L
        baseX = sign * U
        baseY = hat(t.linalg.cross(L, baseX))
        baseZ = t.linalg.cross(baseX, baseY)
        bend = t.stack([baseX, baseY, baseZ], 2)
        err = prox * (1 - support) + 0.21 * y[:, 6]
        upper = bend @ rot(0, -sign * err)
        roll = tar_roll + 0.42 * y[:, 7]
        lower = align(mv(upper, ax), L) @ upper
        # Decompose about the measured bind shaft including its small drop.
        fore = (
            lower
            @ rot(2, np.arctan2(shaft[1] * sign, abs(shaft[0])) + 0 * roll)
            @ rot(0, roll * sign)
            @ rot(2, -np.arctan2(shaft[1] * sign, abs(shaft[0])) + 0 * roll)
        )
        flex = tar_flex + 0.32 * y[:, 8]
        rad = 0.21 * y[:, 9]
        palm = fore @ rot(2, flex * 0.5) @ rot(1, rad) @ rot(2, flex * 0.5)
        hand = W[:, None, :] + guide @ palm.transpose(1, 2)
        if final:
            return upper, fore, palm, E, W, roll, flex, rad
        cost = 0.34 * sq(x) + smooth(y, 1.0, 0.48)
        # Stay near the source trajectory. Avoid the captured inside-hip branch.
        cost += sq((E - elbow) / 0.067) + sq((W - wrist) / 0.057)
        cost += sq((upper - x0) / 2.1) + sq((fore - x1) / 2.9)
        cost += sq((W[:, 1] - deck) * support / 0.010)
        cost += sq(
            (
                0.102
                + 0.08 * early
                + 0.067 * recovery
                + 0.078 * support
                + 0.098 * side_step * (sign < 0)
                - sign * W[:, 0]
            ).relu()
            / 0.014
        )
        cost += sq(
            (0.113 + 0.065 * recovery + 0.045 * support - sign * E[:, 0]).relu() / 0.018
        )
        cost += sq(
            (
                0.088 + 0.066 * support - sign * hand[:, :, 0].min(1).values
                if sign > 0
                else 0.088 + 0.066 * support + hand[:, :, 0].max(1).values
            ).relu()
            * support
            / 0.022
        )
        cost += sq((roll.abs() - 1.405).relu() / 0.009) + sq(
            (rad.abs() - 0.319).relu() / 0.014
        )
        cost += sq((flex.abs() - 0.97).relu() / 0.01) + sq(
            (err.abs() - 0.26).relu() * support / 0.04
        )
        cost += sq(((U * L).sum(1) - 0.945).relu() / 0.012) + sq(
            (-0.84 - (U * L).sum(1)).relu() / 0.008
        )
        # Press the palms down, fingertips forward. Retain a soft release.
        cost += sq((palm[:, :, 1] - T([0, 1, 0])) * support[:, None] / 0.195)
        cost += sq((sign * palm[:, :, 0] - T([0, 0, 1])) * support[:, None] / 0.30)
        cost += smooth(E, 0.067, 0.023) + smooth(W, 0.055, 0.017)
        for q1 in [
            upper,
            upper.transpose(1, 2) @ fore,
            fore.transpose(1, 2) @ palm,
            palm,
        ]:
            cost += smooth(q1, 0.35, 0.116)
        arm = t.stack([E * (1 - u) + W * u for u in (0, 0.25, 0.5, 0.75, 1)], 1)
        for pts, pad in [(arm, 0.013), (hand, -0.011)]:
            for obs, r in [(torso, r0), (legs, r1)]:
                delta = pts[:, :, None, :] - obs[:, None, :, :]
                dist = norm(delta).squeeze(-1)
                cost += sq((r + pad - dist).relu() * influence[:, None, None] / 0.003)
        if sign > 0:
            cost += sq(((0.267 - W[:, 0]).relu() * sweep) / 0.011)
            cost += sq(
                ((0.399 - W[:, 2] + center("Hips")[:, 2]).relu() * sweep) / 0.015
            )
            for pts, pad in [(arm, 0.122), (hand, 0.100)]:
                gap = norm(pts[:, :, None, :] - boot[:, None, :, :]).squeeze(-1)
                cost += sq((pad - gap).relu() * sweep[:, None, None] / 0.003)
        else:
            line = t.stack(
                [shoulder * (1 - u) + E * u for u in (0.16, 0.30, 0.47, 0.67, 0.84)], 1
            )
            gap = norm(line - knee[:, None, :]).squeeze(-1)
            cost += sq((0.086 - gap).relu() * sweep[:, None] / 0.0027)
        cost.backward()
        return cost

    opt = t.optim.LBFGS(
        [x], history_size=28, max_iter=235, line_search_fn="strong_wolfe"
    )
    opt.step(run)
    with t.no_grad():
        upper, fore, palm, E, W, roll, flex, rad = run(True)
    out = {}
    for k, p, m in [
        (A, T(delta[side + "Shoulder"][:, :3, :3]), upper),
        (B, upper, fore),
        (H, fore, palm),
    ]:
        parent = side + "Shoulder" if k == A else A if k == B else B
        local = (
            inv[parent][:3, :3]
            @ p.numpy().transpose(0, 2, 1)
            @ m.numpy()
            @ np.linalg.inv(inv[k])[:3, :3]
        )
        rot2 = R.from_matrix(local)
        before = R.from_quat(q[k])
        check(
            np.max((rot2[influence == 0] * before[influence == 0].inv()).magnitude())
            < 0.001,
            "boundary " + k,
        )
        arr = rot2.as_quat()
        arr[influence == 0] = before.as_quat()[influence == 0]
        out[k] = continuous(arr)
    print(
        side,
        "max roll flex radial",
        *(round(float(t.rad2deg(v.abs().max())), 2) for v in (roll, flex, rad)),
        "support normal deg",
        np.degrees(np.arccos(palm[20:52, 1, 1].numpy().clip(-1, 1))).round(1),
        "elbow wrist offsets mm",
        *(
            round(float(norm(a - b).max() * 1000), 1)
            for a, b in [(E, elbow), (W, wrist)]
        ),
        flush=True,
    )
    return out


def solve(doc, arr):
    q, inv, _ = source(doc, arr)
    out = fingers(q, inv)
    world, delta = fk(doc, arr, q | out)
    for side, sign in zip(SIDES, [1, -1]):
        out.update(arm(q, inv, side, sign, world, delta))
    OUT.mkdir(exist_ok=True)
    out = {b: v.astype("<f4") for b, v in out.items()}
    np.savez(OUT / (CLIP + ".npz"), time=q["time"], **out)
    return {CLIP: out}


if __name__ == "__main__":
    _, doc, arr = read(STAGE / MODEL)
    solve(doc, arr)
