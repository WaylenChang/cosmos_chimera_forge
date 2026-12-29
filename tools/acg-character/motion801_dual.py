"""801 paired blades. Keep the 613 palm frame and all seven interchangeable heads."""

# ruff: noqa: E402
from pathlib import Path
import sys
from unittest.mock import patch
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = ART / "motion801/dual"
OLD = ART / "motion797"
BASE = ART / "motion801/base"
CONTROL = ART / "motion801/control"
sys.path.extend([str(OLD / "dual"), str(ART / "motion794/dual")])
import author
from author import (
    rig,
    m,
    read,
    write,
    fk,
    READY,
    GUARD,
    WIDE,
    rot,
    ramp,
    Curve,
    np,
    FULL,
    SPIN,
    CROSS,
    START,
    LOOP,
    END,
    BRACE,
)
import dual
from motion797_travel import matrix, quat, tr
from scipy.spatial.transform import Rotation as R


def curve(f, keys):
    t = sorted(keys)
    return Curve(t, [keys[i] for i in t])(f)


def source():
    rows = {}
    for d, p in [
        (ART / "motion794", "room796/trial.json"),
        (OLD, "room800/trial.json"),
        (BASE.parent, "base/trial.json"),
    ]:
        for row in read(d / p):
            if row["family"] != "dual" or row.get("adventure"):
                continue
            k = row["clip"]
            file = d / row["folder"] / row["file"]
            assert row["source"] == m.digest(file)
            row.update(folder="dual", file=k + ".npz")
            rows[k] = (row, file)
    assert len(rows) == 14
    return rows


def wheel(row):
    plan, feet, heading = author.design(FULL)
    x, f = plan[:2]
    for col, s in [(7, -1), (13, 1)]:
        # A fixed half-turn about the grip turns the ax/hammer working face inwards.
        # Keep each shaft ahead of its hand. Draw upwards to cut on the return.
        x[:, col : col + 6] = curve(
            f,
            {
                0: READY,
                9: WIDE,
                14: [73, -26, 56, 14, 26 * s, 15],
                21: [90 + 3 * s, -3, 90 - 3 * s, 3, s * 90, 23],
                37: [90 + 3 * s, -3, 90 - 3 * s, 3, s * 90, 23],
                41: [58, -54, 30, -34, s * 26, 34],
                43: [39, -64, 20, -38, -10, 40],
                44: [27, -60, 14, -30, -10, 39],
                45: [19, -29, 8, 6, -12, 20],
                46: [20, -24, 9, 10, -12, 18],
                49: [45, 2, 14, 44, -10, 5],
                52: [47, 4, 17, 45, -10, 5],
                60: GUARD,
                71: READY,
            },
        )
    return plan, feet, heading


def spin(row):
    plan, _, _ = author.design(SPIN)
    x, f = plan[:2]
    # Narrow the free leg during the acceleration. Maintain height on one skate.
    yaw = curve(
        f,
        {
            0: 0,
            16: 0,
            23: 13,
            28: 48,
            31: 90,
            36: 168,
            40: 241,
            41.5: 270,
            44: 331,
            46: 364,
            49: 373,
            54: 373,
            67: 360,
        },
    )
    x[:, 0:7] = curve(
        f,
        {
            0: BRACE,
            13: [-0.037, 0.685, -0.034, -38, 21, 8, 3],
            18: [-0.031, 0.672, -0.04, -43, 20, 9, 4],
            24: [0, 0.748, 0, -13, 9, 5, 5],
            29: [0, 0.782, 0, -2, 5, 2, 5],
            45: [0, 0.782, 0, 1, 5, 2, 5],
            49: [0.015, 0.699, 0.041, 25, 22, -5, 5],
            53: [0.021, 0.682, 0.041, 26, 26, -6, 4],
            59: author.RIGID,
            67: BRACE,
        },
    )
    for col, s in [(7, -1), (13, 1)]:
        pose = [90 + 3 * s, -3, 90 - 3 * s, 3, 90 * s, 79]
        x[:, col : col + 6] = curve(
            f,
            {
                0: READY,
                14: author.CHARGE if s < 0 else GUARD,
                18: author.CHARGE if s < 0 else GUARD,
                27: pose,
                45: pose,
                51: [64, -38, 37, -7, 41 * s, 29],
                59: GUARD,
                67: READY,
            },
        )

    def feet(s, ankle, shoe):
        if s == 1:
            w = ramp(f, 6, 15) * (1 - ramp(f, 55, 65))
            ankle[:, [0, 2]] *= 1 - w[:, None]
            ankle[:, 1] += 0.064 * 4 * w * (1 - w)
            return ankle, shoe
        w = ramp(f, 16, 25) * (1 - ramp(f, 46, 55))
        ankle[:, 0] += 0.065 * w
        ankle[:, 1] += 0.212 * w
        ankle[:, 2] -= 0.245 * w
        return ankle, shoe @ rot("x", 47 * w)

    row.update(events=[31, 42], sides=["Right", "Left"], event=31)
    return plan, feet, rot("y", yaw)


def standard(row):
    plan, feet, heading = dual.design(row["clip"])
    x, f = plan[:2]
    for i, e in enumerate(row["events"]):
        c = 12 + 6 * (i % 2)
        # The elbow initiates the cut and the trailing hand opens through the hit.
        x[:, c] += curve(
            f,
            {
                0: 0,
                e - 9: 0,
                e - 5: -15,
                e - 2: -13,
                e - 1: -7,
                e: 6,
                e + 2: 11,
                e + 5: 4,
                e + 8: 0,
                row["frames"]: 0,
            },
        )
    return plan, feet, heading


def cross(row):
    f = np.arange(4 * row["frames"] + 1) / 4
    e = row["event"]
    u = f - e
    lead = 1 if row["clip"].endswith("_l") else -1
    # Preserve the separate depth lanes of the 800 X even for the largest axe heads.
    v = (u + 19).clip(0, 45)
    t = curve(
        v,
        {
            0: 0,
            13: 13,
            16: 16.28,
            17: 17.32,
            18.25: 18.52,
            18.5: 18.70,
            18.75: 18.85,
            19: 19,
            45: 45,
        },
    )

    def hand(load, hit, tail, right):
        load, hit = np.asarray(load), np.asarray(hit)
        guard = np.asarray(GUARD)
        mid = [0, 0, 0, 0, 0, 8 if right else -9]
        x = curve(
            t,
            {
                0: READY,
                11: load,
                13: load,
                17: 0.5 * (load + hit) + mid,
                18.75: 0.925 * hit + 0.075 * load,
                19: hit,
                22: hit,
                26: tail,
                29: tail,
                34: hit,
                37: 0.5 * (hit + guard) + [0, 0, 0, 0, 0, 9 if right else -10],
                40: GUARD,
                45: READY,
            },
        )
        x[:, 5] += curve(
            v,
            {
                0: 0,
                10: -11,
                14: -11,
                16: 0,
                18.5: 0,
                18.75: 1.2 if right else 0.6,
                19: 11 if right else 10,
                22: 11 if right else 10,
                26: 0,
                45: 0,
            },
        )
        return x

    r = hand(
        [63, 16, 26, 54, -15, 15],
        [9, -31, 6, 2, 50, 20],
        [8, -53, 2, -11, 54, 25],
        True,
    )
    left = hand(
        [66, 14, 25, 57, -17, 16],
        [39, -61, -19, 12, 33, 24],
        [46, -68, -22, 6, 26, 28],
        False,
    )
    hit = [0, 0.711, 0.052, 21, 14, -5, 7]
    body = curve(
        t,
        {
            0: BRACE,
            9: [-0.03, 0.75, -0.036, -12, 8, 4, 11],
            13: [-0.02, 0.74, -0.032, -3, 8, 2, 12],
            17: [-0.01, 0.725, 0.022, 25, 12, 1, 8],
            19: hit,
            22: hit,
            26: [0.021, 0.681, 0.061, 23, 24, -4, 4],
            30: [0.016, 0.692, 0.059, 22, 21, -4, 5],
            34: hit,
            37: [0.003, 0.74, 0.03, 19, 14, 0, 6],
            40: author.RIGID,
            45: BRACE,
        },
    )
    if lead == 1:
        body[:, [0, 3, 5]] *= -1
    if row.get("mode"):
        row.update(
            label="雙持・衝刺 X 字斬" + ("（左起）" if lead == 1 else "（右起）")
        )
    row.update(events=[e, e], sides=["Right", "Left"])
    return (
        (np.column_stack([body, r, left]), f, lead, 0, f * 0, f * 0, f * 0, "dual"),
        None,
        None,
    )


def overhead(row):
    f = np.arange(4 * row["frames"] + 1) / 4
    jump = row["mode"] == "jump"
    e = row["event"]
    u = f - e
    row.update(events=[e, e], sides=["Right", "Left"])
    body = curve(
        u,
        {
            -43: BRACE,
            -25: BRACE,
            -17: [0, 0.75, 0, 0, 14, 0, 6],
            -10: [0, 0.74, 0, 0, -9, 0, 12],
            -6: [0, 0.74, 0, 0, -14, 0, 14],
            -3: [0, 0.74, 0, 0, -4, 0, 13],
            0: [0, 0.704, 0, 0, 28, 0, 6],
            4: [0, 0.7, 0, 0, 34, 0, 3],
            7: [0, 0.7, 0, 0, 34, 0, 3],
            17: author.RIGID,
            25: BRACE,
            32: BRACE,
        },
    )
    load = [48, 36, 10, 74, -12, 5]
    strike = [37, -64, 7, -57, -4, 60] if jump else [31, -58, 9, -44, -4, 59]
    tail = np.add(strike, [0, -1, 0, -1, 0, 1])
    hand = curve(
        u,
        {
            -43: READY,
            -21: READY,
            -16: WIDE,
            -8: load,
            -5: load,
            -3: [43, 16, 10, 48, -10, 1],
            -2: [37, -8, 10, 21, -8, 6],
            -1: [32, -37, 10, -13, -6, 20],
            -0.25: np.add(strike, [0, 6, 0, 11, 0, -12]),
            0: strike,
            1: tail,
            5: tail,
            9: np.add(strike, [9, 8, 7, 7, 0, -9]),
            17: GUARD,
            25: READY,
            32: READY,
        },
    )
    return (
        (np.column_stack([body, hand, hand]), f, -1, 0, f * 0, f * 0, f * 0, "dual"),
        None,
        None,
    )


def transplant(q, base, row):
    f = q["time"] * 30
    mode = row["mode"]
    weight = {"roll": (31, 40), "jump": (13, 24), "run": (12, 21)}[mode]
    blend = ramp(f, *weight)
    # Keep the exact carrier pelvis and leg tracks. Match the authored spine in world space.
    q["Spine"] = quat(tr(matrix(base["Hips"])) @ matrix(q["Hips"]) @ matrix(q["Spine"]))
    for b in rig.core:
        if b in ("Hips", "Root") or b.endswith(("Leg", "Foot", "Toes")):
            q[b] = base[b]
        else:
            r = R.from_quat(base[b])
            turn = r.inv() * R.from_quat(q[b])
            q[b] = rig.continuous(
                (r * R.from_rotvec(turn.as_rotvec() * blend[:, None])).as_quat()
            )
    q["hip"] = base["hip"]


def solve(row, file, doc, arr):
    k = row["clip"]
    design = (
        wheel
        if k == FULL
        else spin
        if k == SPIN
        else cross
        if k == CROSS or row.get("mode") == "run"
        else overhead
        if row.get("mode")
        else standard
    )
    plan, feet, heading = design(row)
    with patch.multiple(
        rig, OUT=OUT, SPEC={k: ("dual", row["frames"], None)}, plan=lambda _: plan
    ):
        rig.solve(k, footwork=feet, heading=heading)
    q = dict(np.load(OUT / row["file"]))
    if k == FULL:
        q["hip"] = np.load(file)["hip"]
        for pre in ["", "left_"]:
            q[pre + "mount"] = q[pre + "mount"] @ np.diag([-1.0, 1.0, -1.0, 1.0])
    elif row.get("mode"):
        transplant(q, dict(np.load(file)), row)
    nodes, _ = fk(doc, arr, q)
    for p, s in [("", "Right"), ("left_", "Left")]:
        grip = nodes[s + "Hand"] @ q[p + "mount"]
        q[p + "origin"] = grip[:, :3, 3]
        q[p + "rotation"] = grip[:, :3, :3]
    np.savez(OUT / row["file"], **q)
    return q


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    control = read(OLD / "room800/trial.json")
    assert len(control) == 264
    _, doc, arr = m.read(CONTROL / m.MODEL)
    rig.fit = read(rig.OUT / "fit.json")
    rig.B, rig.inv, rig.par, rig.core = rig.bind()
    rows = source()
    (OUT / "parts.json").write_bytes((OLD / "dual/parts.json").read_bytes())
    for k, (row, file) in rows.items():
        if k.startswith(FULL):
            row["label"] = row["label"].replace("空中迴轉亂舞", "舞空輪斬")
        if k not in (START, LOOP, END):
            q = solve(row, file, doc, arr)
            if k == FULL:
                for tag, i, j in [(START, 0, 21), (LOOP, 21, 37), (END, 37, 71)]:
                    part = {
                        b: t[i * 4 : j * 4 + 1].copy()
                        if not b.endswith("mount")
                        else t.copy()
                        for b, t in q.items()
                    }
                    part["time"] = np.arange((j - i) * 4 + 1) / 120
                    np.savez(OUT / (tag + ".npz"), **part)
    result = []
    for k, (row, file) in rows.items():
        out = OUT / row["file"]
        if out.exists():
            row["source"] = m.digest(out)
            result.append(row)
    assert len(result) == 14
    write(OUT / "trial.json", result)


if __name__ == "__main__":
    main()
