"""824 blade timing and a read-only check of the actual local hand mounts.

Use python -B motion824_blades.py [motion824...] to measure an isolated room.
"""

from pathlib import Path
import json


# Drive into contact, resistance afterwards, downward swivel preference.
# Timing is for attacks only. Keep travel and loaded stance in the source clock.
WEIGHTS = {
    "sword_1h": (0.18, 0.15, 0.39),
    "sword_shield_guard": (0.16, 0.19, 0.42),
    "axe_1h": (0.15, 0.22, 0.34),
    "dagger_wand_1h": (0.21, 0.12, 0.32),
    "dual": (0.14, 0.11, 0.38),
}


def profile(k, menu):
    if menu.get("family") not in ("shield", "dual"):
        return None
    drive, brake, bias = WEIGHTS[menu["stem"]]
    if menu.get("variant") in ("short", "dagger"):
        drive, brake = drive + 0.02, brake * 0.85
    if not k.startswith("chr_atk_"):
        drive = brake = 0.0
    elif "_flurry" in k:
        # Keep the phase of the full wheel, open, repeat and exit identical.
        # Its extended arms pass through inversion with the whole torso.
        drive = brake = bias = 0.0
    elif "_spin" in k:
        # Preserve angular momentum through the turn.
        drive, brake = 0.10, 0.055
    elif "_cross" in k:
        drive, brake = 0.17, 0.18
    elif menu.get("mode") == "rise" or menu.get("direction") == "backward":
        # The paired contacts are just three ticks apart and already accelerate.
        drive, brake = (0.055, 0.045) if menu["family"] == "dual" else (0.10, 0.08)
        if menu["stem"] == "axe_1h":
            # Highest folded draw in the 823F shield group. Preserve the
            # one-sided axe head and its wide path past the chest.
            bias = 0.82
        elif menu["family"] == "dual":
            bias = 0.55
    elif menu["stem"] == "axe_1h" and k.endswith(("_front", "_jump", "_roll")):
        # Measured edge speed loses ground between -2 and the marker.
        drive, brake = 0.24, 0.16
    elif menu.get("mode") in ("roll", "jump"):
        drive, brake = drive * 0.67, brake * 0.8
    return dict(drive=drive, brake=brake, bias=bias)


def review(room):
    import numpy as np
    from motion823_stage import STAGE, c, read_pose, world, digest, m
    from motion810_blades import Weapons, unpack
    from motion807_stage import catalog

    folder = STAGE.with_name(room)
    study = c.Study(folder)
    pins = {file: digest(folder / file) for file in (m.MODEL, "studio.js")}
    if room == "motion823f":
        baseline = json.loads((folder / "823.json").read_text("utf8"))
        assert all(baseline["inputs"][file] == pin for file, pin in pins.items())

    class Assets:
        dual = catalog(study.js, "paired794")[2]
        single = json.JSONDecoder().raw_decode(study.js.split("shield794=", 1)[1])[0]
        kit = study.kit

    nodes = {n["name"]: n for n in study.d["nodes"] if "name" in n}
    records = {}
    for k, row in study.menu.items():
        params = profile(k, row)
        if params is None:
            continue
        track = study.track(k)
        q = read_pose(study, k)
        W = world(q, study.b)
        rate = round(1 / q["time"][1])
        events = (
            study.clips[k]["extras"]["events30"] if k.startswith("chr_atk_") else []
        )
        rec = records[k] = dict(label=row["label"], hz=rate, profile=params, hands={})
        for side, prefix in (("Right", ""), ("Left", "left_")):
            a, e, h = (W[side + n][1] for n in ("UpperArm", "LowerArm", "Hand"))
            height = (e - a)[:, 1] * 1000
            axis = h - a
            plane = np.sum((e - a) * axis, axis=1) / np.sum(axis**2, axis=1)
            offset = e - a - plane[:, None] * axis
            up = W["UpperChest"][0][:, :, 1]
            residual = np.sum(offset * up, axis=1) * 1000
            relative = np.sum((e - a) * up, axis=1) * 1000
            peak = int(np.argmax(residual))
            hand = rec["hands"][side] = dict(
                edge_mm=height[[0, -1]].round(3).tolist(),
                pole_up_mm=round(float(residual[peak]), 3),
                pole_tick=peak * 30 / rate,
                height_at_pole_mm=round(float(height[peak]), 3),
                torso_height_at_pole_mm=round(float(relative[peak]), 3),
            )
            if side == "Left" and row["family"] != "dual":
                continue
            mount = np.array(track[prefix + "mount"]).reshape(4, 4).T
            index, little = (
                np.array(nodes[side + digit + "Proximal"]["translation"])
                for digit in ("Index", "Little")
            )
            v = mount[:3, 1]
            dot = float(
                v
                @ (index - little)
                / (np.linalg.norm(v) * np.linalg.norm(index - little))
            )
            hand["grip"] = dot
            # Even the allowed exceptions are forward-mounted in the control.
            if dot <= 0.99:
                raise ValueError((room, k, side, dot))
            if not events:
                continue
            part = Weapons.part(Assets, dict(row, clip=k, held=track["held"]), side)
            vtx = unpack(part["position"])
            axis_i = 2 if track["held"] == "axe" else 1
            point = vtx[vtx[:, axis_i] > vtx[:, axis_i].max() - 0.006].mean(0)
            pos = h + W[side + "Hand"][0] @ (mount[:3, :3] @ point + mount[:3, 3])
            speed = np.linalg.norm(np.gradient(pos, axis=0), axis=1) * rate
            # Keep both blade samples at each event. The free blade need not peak.
            hand["speeds_mps"] = {
                int(t): [
                    round(float(speed[j]), 3) if 0 <= j < len(speed) else None
                    for j in ((int(t) + d) * rate // 30 for d in (-4, -2, 0, 2, 4))
                ]
                for t in sorted(set(events))
            }
    hands = [h for r in records.values() for h in r["hands"].values()]
    mounts = [h["grip"] for h in hands if "grip" in h]
    assert len(records) == 301 and len(mounts) == 384
    summary = dict(
        clips=len(records),
        mounts=len(mounts),
        min_dot=min(mounts),
        max_edge_mm=max(max(h["edge_mm"]) for h in hands),
    )
    print(room, summary)
    dest = Path(__file__).resolve().parents[2] / "Art/_incoming/motion824/blades"
    dest.mkdir(exist_ok=True, parents=True)
    (dest / (room + ".json")).write_text(
        json.dumps(
            dict(pins=pins, summary=summary, records=records),
            indent=1,
            ensure_ascii=False,
        ),
        encoding="utf8",
    )


if __name__ == "__main__":
    import sys

    review(sys.argv[1] if len(sys.argv) > 1 else "motion823f")
