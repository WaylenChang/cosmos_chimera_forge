"""New shoulder actions for the fitted 428 bind. Sparse screen cues only, no imported poses."""

import csv
import json
import sys
from hashlib import sha256
import numpy as np
from scipy.interpolate import PchipInterpolator
import motion603_body as fit
from motion732_body import clone, rig, feature
import motion752_prop as prop
from motion430_stage import require

ROOT = fit.BASE
OUT = ROOT / "motion752"
EVIDENCE = ROOT / "motion603/landmarks.json"
OBS = ROOT / "motion647/observations.csv"
# count, event, silhouette, projected study, camera yaw, lift, torso turn, lean, load, lateral, gaze, rise, impulse
SPECS = {
    fit.IDLE: (60, 0, "lmg", fit.IDLE, 5, 4, -21, 6, 0.819, -0.006, 0, 1, 0),
    fit.LINE: (34, 16, "lmg", fit.LINE, 0, 1, -27, 13, 0.796, -0.003, 0, 4, 4),
    fit.CONE: (34, 16, "double", fit.CONE, 0, -3, -22, 16, 0.781, 0.006, 4, 4, 16),
    fit.ARC: (36, 18, "mortar", fit.ARC, 0, 26, -30, 6, 0.788, 0.013, -11, 5, 9),
    "chr_atk_ranged_line": (
        30,
        14,
        "rifle",
        fit.LINE,
        1.15,
        -0.6,
        -24,
        12,
        0.801,
        0.005,
        1,
        4,
        6,
    ),
    "chr_atk_ranged_cone": (
        30,
        14,
        "scatter",
        fit.CONE,
        1.5,
        0.1,
        -26,
        14,
        0.788,
        -0.002,
        2,
        4,
        13,
    ),
    "chr_atk_ranged_arc": (
        34,
        18,
        "grenade",
        fit.ARC,
        1.2,
        23,
        -26,
        6,
        0.798,
        0.009,
        -10,
        5,
        10,
    ),
    "chr_atk_burst_target": (
        34,
        16,
        "burst",
        fit.LINE,
        4,
        -3,
        -30,
        15,
        0.793,
        0.016,
        3,
        3,
        11,
    ),
    "chr_atk_smg_2h_line": (
        28,
        10,
        "smg",
        fit.LINE,
        0,
        0,
        -18,
        15,
        0.806,
        0.012,
        1,
        2,
        3,
    ),
    "chr_atk_sniper_2h_line": (
        49,
        27,
        "sniper",
        fit.LINE,
        0,
        0,
        -31,
        11,
        0.794,
        -0.002,
        1,
        6,
        9,
    ),
    "chr_atk_marksman_2h_line": (
        39,
        18,
        "marksman",
        fit.LINE,
        0,
        0,
        -28,
        10,
        0.801,
        -0.001,
        0,
        5,
        5,
    ),
}
REST = np.array([0.008, 0.004, 0.091, 5, 3, -4, -21, 6, 0.819, -0.003, -0.006, 0, 1])


def projected(k, ref, t, fire):
    src = json.loads(EVIDENCE.read_bytes())["events"][ref][0]
    poses = src["observations"]

    def pt(f, b):
        return np.array(f["points"][b]["xy"], float)

    keys = []
    measure = []
    for f in poses:
        keys.append(f["frame"])
        off = pt(f, "upper_center")[1] - pt(poses[0], "upper_center")[1]
        a = (
            pt(f, "right_elbow") - pt(f, "right_shoulder")
            if {"right_elbow", "right_shoulder"} <= f["points"].keys()
            else np.zeros(2)
        )
        measure.append(
            [np.clip(off / 95.0, -1.0, 1.0), a[0] / max(1, np.linalg.norm(a))]
        )
    flash = {fit.LINE: 134, fit.CONE: 94, fit.ARC: 46}
    u = (
        np.interp(t, [0, fire, t[-1]], [keys[0], flash[ref], keys[-1]])
        if fire
        else np.linspace(keys[0], keys[-1], len(t))
    )
    drop, spread = [np.interp(u, keys, v) for v in np.array(measure).T]
    visible = []
    for r in csv.DictReader(OBS.open(encoding="utf-8-sig")):
        if r["clip"] != k:
            continue
        for side in ("A", "B"):
            f = feature(r, side)
            if f:
                visible.append(f)
    lift = np.zeros(len(t))
    if visible:
        frames = sorted(set(r["key"] for r in visible))
        v = [
            np.mean([r["lift"] * r["weight"] for r in visible if r["key"] == i])
            for i in frames
        ]
        lift = np.interp(t, frames, v)
    return np.stack([drop, spread, lift], 1), dict(
        shot=src["title"],
        clip=src["url"],
        frames=keys,
        bounds=src["limit"],
        supplement=visible,
    )


def design(k, spec):
    n, event, style, ref, yaw, elev, turn, lean, y, x, gaze, rise, impulse = spec
    t = np.arange(4 * n - 3) / 4
    signals, info = projected(k, ref, t, event)
    env = np.sin(np.pi * t / t[-1]) ** 2
    if not event:
        out = np.tile(REST, (len(t), 1))
        out[:, 8] += env * 0.005
        out[:, 4] += env * 1.4
        out[:, 6] += np.sin(2 * np.pi * t / t[-1]) * 0.9
        return out, info
    lock = event - (8 if style == "sniper" else 3)
    ready = np.array(
        [0.009, 0.007, 0.088, yaw, elev, 0, turn, lean, y, 0.019, x, gaze, rise]
    )
    cue = ready.copy()
    cue[3:6] += [3, -6, -2]
    cue[6:11] += [3, -3, 0.006, -0.013, -0.008]
    keys = {0: REST, lock * 0.52: cue, lock: ready, event: ready, n - 1: REST}
    pulses = {"smg": [0, 2.7, 5.25, 8], "lmg": [0, 3.2, 6.6], "marksman": [0, 8]}.get(
        style, [0]
    )
    for j, u in enumerate(pulses):
        high = ready.copy()
        high[:3] += [-0.001, 0.003, -0.006]
        high[3:8] += [(-1) ** j * 0.86, impulse, 1.8, -2.3, -min(8, impulse * 0.59)]
        high[8:] += [-0.005, -0.024, 0.002, -1, 2]
        keys[event + u] = ready
        keys[event + u + (1.35 if len(pulses) > 1 else 3.25)] = high
    keys[n - 4] = 0.44 * ready + 0.56 * REST
    grid = sorted(keys)
    out = PchipInterpolator(grid, [keys[j] for j in grid])(t)
    out[:, 8] -= env * signals[:, 0] * 0.009
    out[:, 6] += env * signals[:, 1] * 1.7
    out[:, 12] += env * signals[:, 2] * 2.1
    info["visual_recoil_frames"] = [event + u for u in pulses]
    return out, info


def run(keys):
    fit.t.set_num_threads(1)
    raw, d, a = fit.read(fit.SRC / "amemori_sumiha.glb")
    require(sha256(raw).hexdigest() == fit.MODEL, "428")
    B = fit.profile(d, a)
    parents = {
        k: v["parent"]
        for k, v in json.loads((ROOT / "motion429/rig.json").read_bytes())[
            "bones"
        ].items()
    }
    _, inv, _ = fit.rig(d, a)
    folder = OUT / "body"
    folder.mkdir(parents=True, exist_ok=True)
    targets = json.loads((ROOT / "motion614/body/events.json").read_bytes())
    anchor = []
    for k in keys:
        spec = SPECS[k]
        plan, record = design(k, spec)
        n, event, style = spec[:3]
        geo, tip = prop.make(style)
        body = clone(
            fit.create,
            OUT=folder,
            study=lambda _: plan,
            prop=prop,
            arms=clone(fit.arms, prop=prop),
        )
        for attempt in range(4):
            body(d, a, B, inv, parents, k, anchor)
            file = folder / f"{k}_{4 * n - 3}.npz"
            data = dict(np.load(file))
            axis = data["rotation"][:, :, 2]
            muzzle = data["origin"] + data["rotation"] @ tip
            i = 4 * event
            if k not in targets:
                break
            dst = np.array(targets[k]["target"])
            v = dst - muzzle[i]
            dx = np.rad2deg(np.arctan2(v[0], v[2])) - plan[i, 3]
            dy = (
                0
                if style == "grenade"
                else np.rad2deg(np.arctan2(v[1], np.linalg.norm(v[[0, 2]])))
                - plan[i, 4]
            )
            if max(abs(dx), abs(dy)) < 0.001:
                break
            if attempt == 3:
                break
            plan[:, 3:5] += (
                np.sin(np.pi * np.arange(len(plan)) / (len(plan) - 1))[:, None] ** 2
                / np.sin(np.pi * i / (len(plan) - 1)) ** 2
                * np.array([dx, dy])
            )
        if k in targets:
            aim = muzzle[i] + axis[i] * v[2] / axis[i, 2]
            if style == "grenade":
                aim[1] = dst[1]
            record["target_error_mm"] = float(np.linalg.norm(aim - dst) * 1000)
            require(
                record["target_error_mm"] < 0.6,
                k + " target " + str(record["target_error_mm"]),
            )
            data["target"] = dst
        # Time the distinct trigger finger independently from the closed support grip.
        t = np.arange(len(axis)) / 4
        pulses = record.get("visual_recoil_frames", [])
        phase = (
            np.clip(
                np.minimum(t - event + 4, (pulses[-1] if pulses else 0) + 4 - t) / 4,
                0,
                1,
            )
            if event
            else t * 0
        )
        phase = phase * phase * (3 - 2 * phase)
        for j, f in enumerate(phase):
            shape = {b: [0, 0, 0] for b in rig.h.DIGITS[1:]}
            shape["Index"] = np.array([5, 16, 9]) + f * np.array([10, 22, 13])
            for b, v in rig.hand_pose("Right", inv, shape, rig.THUMB).items():
                if b.startswith("RightIndex"):
                    data[b][j] = v
        data.update(muzzle=muzzle, aim=axis)
        np.savez(file, **data)
        np.savez(
            folder / f"{k}_{n}.npz",
            **{key: v[::4] if key != "target" else v for key, v in data.items()},
        )
        record.update(
            style=style,
            event=event or None,
            source=sha256(EVIDENCE.read_bytes()).hexdigest(),
            observations=sha256(OBS.read_bytes()).hexdigest(),
            body=sha256(file.read_bytes()).hexdigest(),
            mesh=sha256(geo[0].tobytes()).hexdigest(),
            muzzle=muzzle[i].tolist(),
            aim=axis[i].tolist(),
        )
        (OUT / f"{k}.json").write_text(json.dumps(record, indent=2))
        print(k, style, record.get("target_error_mm"), flush=True)


if __name__ == "__main__":
    run(sys.argv[1:] or list(SPECS))
