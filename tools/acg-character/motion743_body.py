"""Paired AGC firearms, fitted independently to the 428 rest body and projected observations."""

from hashlib import sha256
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from motion732_body import rig, clone, cue, trace, require
from motion743_props import weapon, NAMES

OUT = rig.h.BASE / "motion743"
SRC = rig.h.BASE / "motion603/landmarks.json"
# New AGC design stations. Frame, hip xyz mm, pitch, turn, gaze, bearing, pitch,
# cant, elbow flexion, opening, other bearing, elevation and flexion.
STATIONS = {
    "line": [
        (4, -13, 778, -19, 10, 11, 2, 12, -13, 7, 61, 28, 14, -23, 69),
        (8, 2, 772, 4, 12, -7, 1, 2, -1, 3, 34, 21, 18, -17, 76),
        (11, 19, 774, 18, 9, -17, 0, 0, 0, 3, 21, 18, 23, -14, 82),
        (12.5, 17, 773, 6, 7, -18, -1, 1, 7, 6, 29, 24, 24, -13, 83),
        (15, 12, 774, 10, 8, -12, 0, 0, 1, 4, 31, 19, 18, -12, 78),
        (18, 9, 780, 2, 7, -4, 1, 5, -6, 5, 44, 26, 16, -16, 72),
    ],
    "cone": [
        (3, -12, 769, -21, 9, 8, 3, 13, -13, 5, 69, 30, 14, -17, 67),
        (7, -23, 748, -19, 15, 6, 4, 6, -2, 8, 54, 35, 20, -17, 73),
        (10, 7, 742, 5, 15, -8, 4, 2, 0, 6, 39, 30, 22, -14, 77),
        (12, 19, 746, 17, 14, -14, 2, 0, 0, 4, 31, 28, 26, -16, 79),
        (14.5, 27, 744, -14, 7, -20, -1, 1, 12, 7, 48, 38, 31, -12, 84),
        (17, 15, 747, -9, 10, -15, 2, 2, 4, 6, 43, 33, 27, -13, 79),
        (21, 3, 779, -6, 8, -4, 2, 5, -10, 5, 59, 22, 15, -16, 70),
    ],
    "arc": [
        (3, -9, 778, -21, 8, 10, 1, 11, -12, 6, 70, 29, 16, -17, 66),
        (6, -22, 752, -24, 10, 16, -1, 15, 1, 10, 68, 34, 13, -8, 67),
        (9, -21, 757, -12, 6, 12, -7, 9, 16, 8, 53, 32, 18, -8, 73),
        (12, 5, 759, 8, 3, -10, -14, 1, 27, 6, 40, 26, 22, -14, 77),
        (14, 13, 764, 16, 1, -16, -16, 0, 32, 4, 33, 24, 23, -16, 82),
        (16, 16, 758, -5, -2, -20, -18, 2, 40, 7, 41, 32, 25, -15, 86),
        (19, 12, 766, -6, 2, -12, -9, 4, 21, 7, 50, 32, 25, -19, 80),
        (23, 5, 783, -9, 7, -2, 0, 9, -7, 7, 58, 25, 18, -22, 70),
    ],
}


def extra(mode, grid):
    if mode == "line":
        return np.zeros((len(grid), 3))
    row = json.loads(SRC.read_bytes())["events"]["chr_atk_cannon_2h_" + mode][0]
    poses = row["observations"]
    keys = []
    features = []
    for f in poses:

        def pt(name):
            return np.array(f["points"][name]["xy"], float)

        # Shoulder descent and barrel climb are projected values, not metres.
        drop = pt("upper_center")[1] - poses[0]["points"]["upper_center"]["xy"][1]
        elbow = (
            pt("right_elbow") - pt("right_shoulder")
            if {"right_elbow", "right_shoulder"} <= set(f["points"])
            else None
        )
        rise = (
            pt("upper_center")[1] - pt("tool_end")[1]
            if "tool_end" in f["points"]
            else 0.0
        )
        spread = elbow[0] / np.linalg.norm(elbow) if elbow is not None else 0.0
        keys.append(f["frame"])
        features.append(
            [np.clip(drop / 105, -1, 1), spread, np.clip(rise / 260, -1, 1)]
        )
    phase = [3, 12, 15, 21] if mode == "cone" else [3, 9, 14, 23]
    refs = [75, 94, 100, 132] if mode == "cone" else [24, 32, 46, 69]
    t = np.interp(grid, phase, refs)
    return np.column_stack([np.interp(t, keys, c) for c in np.array(features).T])


def stations(mode, side, measure=True):
    n, event, _ = rig.TYPES[mode]
    key = mode + "_" + side[0].lower()
    stations = STATIONS[mode]
    inputs = trace(key)
    rows = {0: rig.READY}
    add = extra(mode, [r[0] for r in stations])
    for (
        i,
        x,
        y,
        z,
        pitch,
        turn,
        gaze,
        az,
        alt,
        cant,
        bend,
        wing,
        spare,
        down,
        bflex,
    ), obs in zip(stations, add):
        lift, fold, width = cue(inputs, i, "A") if measure else (0.0, 0.0, 0.0)
        other, bfold, bspan = cue(inputs, i, "B") if measure else (0.0, 0.0, 0.0)
        drop, spread, rise = obs if measure else (0.0, 0.0, 0.0)
        # The mirrored firing side uses a wider counterbalance and a different load.
        if side == "Left":
            wing += 4
            turn += 3
            y -= 6
            spare += 4
        y -= 8 * fold + 10 * drop
        x -= 6 * lift
        z += 6 * width - 5 * drop
        pitch += 2 * drop - 3 * lift
        turn -= 3 * width
        wing += 6 * spread - 3 * lift
        bend += 12 * fold - 4 * width
        bflex += 8 * bfold - 4 * bspan
        if i != event:
            alt += 6 * lift + 3 * rise
            az += 3 * width
        down += 5 * other
        rows[i] = [
            x / 1e3,
            y / 1e3,
            z / 1e3,
            pitch,
            turn,
            gaze - 2 * lift,
            az,
            alt,
            cant,
            bend,
            wing,
            -2,
            1,
            spare,
            down,
            7,
            bflex,
            15 + spare,
            -4,
            2,
        ]
    rows[n - 1] = rig.READY
    return rows


def plan(mode, side, grid):
    rows = stations(mode, side)
    return PchipInterpolator(list(rows), list(rows.values()))(grid)


def gun_frame(cfg, row, mode, fire_side, key):
    pos, q, report, tf = clone(rig.frame, prop=weapon(mode))(
        cfg, row, mode, fire_side, key
    )
    inv = {b: np.linalg.inv(v) for b, v in cfg[0].items()}
    for side in rig.h.SIDES:
        phase = (
            np.clip(1 - abs(key - rig.TYPES[mode][1]) / 4, 0, 1)
            if side == fire_side
            else 0
        )
        phase = phase * phase * (3 - 2 * phase)
        shape = {b: [0, 0, 0] for b in rig.h.DIGITS[1:]}
        shape["Index"] = np.array([5, 16, 9]) + phase * np.array([10, 22, 13])
        hand = rig.hand_pose(side, inv, shape, rig.THUMB)
        q.update({b: v for b, v in hand.items() if b.startswith(side + "Index")})
    return pos, q, report, tf


def build(mode, side, cfg):
    return clone(rig.build, prop=weapon(mode), frame=gun_frame, plan=plan)(
        mode, side, cfg
    )


def run():
    raw, doc, arr = rig.read(rig.SOURCE)
    require(sha256(raw).hexdigest() == rig.h.MODEL, "428")
    out = OUT / "body"
    clone(rig.solve, build=build, OUT=out)(doc, arr)
    report = {}
    for mode in STATIONS:
        for side in rig.h.SIDES:
            k = mode + "_" + side[0].lower()
            report[k] = dict(
                weapon=NAMES[mode],
                traces=trace(k),
                source=sha256(SRC.read_bytes()).hexdigest() if mode != "line" else None,
                controls=stations(mode, side),
                without=stations(mode, side, False),
            )
    (OUT / "design.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()
