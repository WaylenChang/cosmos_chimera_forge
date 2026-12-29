"""Single right-hand 428 presentations from the two visible 647 pistol sequences."""

import json
from hashlib import sha256
import numpy as np
from scipy.interpolate import PchipInterpolator
from motion732_body import rig, trace, cue, clone, require, SRC
from motion590_prop import shape
from motion748_props import PISTOL, REVOLVER, KEYS, weapon

OUT = rig.h.BASE / "motion748"
PACK = rig.h.BASE / "motion630/667/weapons"
CLOCK = (24, 11)
READY = [0, 0.802, 0, 6, 2, 3, 13, -30, 8, 52, 28, -2, 1, 28, -43, 4, 35, 23, -3, 2]

# Phase controls for a single occupied hand. Hip mm, chest, gaze, active bore,
# elbow flexion and guide angle, spare hand bearing, drop, flexion and cant.
STATIONS = {
    PISTOL: [
        (3, -11, 785, -18, 9, 11, 3, 19, -22, 10, 65, 34, 26, -38, 42, 6),
        (6, -7, 775, -4, 11, 5, 2, 10, -9, 7, 50, 28, 37, -36, 43, 9),
        (8, 5, 772, 11, 10, -7, 1, 4, -3, 4, 34, 21, 50, -34, 38, 12),
        (10, 17, 776, 19, 8, -15, 0, 1, -1.5, 2, 25, 19, 56, -32, 33, 17),
        (11, 21, 775, 22, 8, -17, 0, 0, 0, 2, 22, 18, 58, -33, 33, 16),
        (12.5, 19, 776, 7, 6, -18, -1, 1, 8, 4, 30, 25, 61, -31, 36, 14),
        (15, 14, 778, 13, 8, -13, 0, 1, 1, 4, 33, 23, 53, -35, 37, 12),
        (19, 5, 789, 3, 8, -4, 1, 6, -12, 5, 41, 24, 36, -39, 42, 7),
    ],
    REVOLVER: [
        (3, -12, 780, -24, 11, 14, 3, 22, -24, 12, 70, 34, 30, -40, 39, 4),
        (6, -15, 758, -21, 13, 9, 4, 14, -15, 10, 67, 29, 34, -46, 31, 7),
        (9, 4, 765, 10, 11, -6, 2, 4, -4, 5, 46, 23, 46, -36, 36, 12),
        (11, 20, 767, 20, 10, -20, 0, 0, 0, 3, 26, 22, 54, -31, 37, 17),
        (12.5, 24, 771, -6, 4, -24, -3, 1, 15, 6, 38, 34, 58, -27, 40, 19),
        (14.5, 21, 771, -3, 5, -22, -1, 2, 9, 6, 42, 32, 53, -29, 40, 18),
        (17, 17, 779, 3, 9, -12, 2, 2, 1, 6, 37, 24, 46, -33, 42, 12),
        (20, 5, 793, -4, 8, -3, 3, 9, -20, 7, 47, 24, 33, -41, 42, 6),
    ],
}


def rows(k, measured=True):
    notes = trace("line_r" if k == PISTOL else "line_l")
    out = {0: READY}
    for (
        i,
        x,
        y,
        z,
        lean,
        turn,
        gaze,
        az,
        alt,
        cant,
        bend,
        guide,
        spare,
        el,
        other,
        roll,
    ) in STATIONS[k]:
        lift, fold, span = cue(notes, i, "A") if measured else (0, 0, 0)
        rise, curl, opening = cue(notes, i, "B") if measured else (0, 0, 0)
        lean -= 4 * lift
        turn -= 5 * span
        y -= 15 * fold
        z += 11 * span
        guide += 2 * fold - 4 * lift
        bend += 23 * fold - 7 * span
        spare += 8 * opening
        other += 9 * curl - 4 * opening
        el += 6 * rise
        if i != CLOCK[1]:
            alt += 8 * lift
            az += 3 * fold
        out[i] = [
            x * 0.001,
            y * 0.001,
            z * 0.001,
            lean,
            turn,
            gaze,
            az,
            alt,
            cant,
            bend,
            guide,
            -2,
            (1 - (3.5 if k == PISTOL else 6) * np.exp(-(((i - 12.5) / 0.9) ** 2))),
            spare,
            el,
            roll,
            other,
            19 + 0.42 * spare,
            -3,
            2,
        ]
    out[23] = READY
    return out


def solve(k, cfg):
    item = weapon(k)
    states = rows(k)

    def plan(mode, side, t):
        return PchipInterpolator(list(states), list(states.values()))(t)

    inv = {b: np.linalg.inv(v) for b, v in cfg[0].items()}

    def frame(config, row, mode, side, key):
        pos, q, report, tf = clone(rig.frame, prop=item)(config, row, mode, side, key)
        phase = np.clip(1 - abs(key - 11) / 4, 0, 1)
        phase = phase * phase * (3 - 2 * phase)
        bends = {d: [0, 0, 0] for d in rig.h.DIGITS[1:]}
        bends["Index"] = np.array([5, 16, 9]) + phase * np.array([11.15, 22, 13])
        grip = rig.hand_pose(side, inv, bends, rig.THUMB)
        q.update({b: v for b, v in grip.items() if b.startswith("RightIndex")})
        q.update(shape(inv, 0.53 + 0.16 * np.sin(np.pi * key / 23) ** 2))
        return pos, q, report, tf

    data, aux, _, summary = clone(rig.build, prop=item, frame=frame, plan=plan)(
        "line", "Right", cfg
    )
    for name in ["left_origin", "left_rotation"]:
        del data[name]
    for name in ["left_mount", "end_lock"]:
        del aux[name]
    del summary["ev_end_lock"]
    aux["impact"] = data["muzzle"][44].copy()
    aux["muzzle_local"] = item.MUZZLE
    return data, aux, summary


def main():
    raw, d, a = rig.read(rig.SOURCE)
    require(sha256(raw).hexdigest() == rig.h.MODEL, "428")
    cfg = rig.calibration(d, a)
    names = {c["name"]: c for c in d["animations"]}
    require(PISTOL in names and REVOLVER not in names, "expansion ID")
    require(
        all(
            np.allclose(a(s["input"]).ravel(), np.arange(24) / 30)
            for s in names[PISTOL]["samplers"]
        ),
        "clock",
    )
    out = OUT / "body"
    out.mkdir(parents=True, exist_ok=True)
    summary = {}
    for k, key in KEYS.items():
        data, aux, check = solve(k, cfg)
        for step in [1, 4]:
            n = len(data["time"][::step])
            np.savez(
                out / f"{k}_{n}.npz", **{b: v[::step] for b, v in data.items()}, **aux
            )
        summary[k] = dict(
            geometry=key,
            source=sha256(SRC.read_bytes()).hexdigest(),
            paper=trace("line_r" if k == PISTOL else "line_l"),
            controls=rows(k),
            without=rows(k, False),
            event=check,
            expansion=k == REVOLVER,
        )
        print(k, check, flush=True)
    (OUT / "design.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
