"""A low planted brace on the 428 bind from the 561 / 648 projected evidence."""

from hashlib import sha256
import csv
import json
import numpy as np
from scipy.interpolate import PchipInterpolator
from motion732_body import clone
import motion570_body as author
from motion570_body import C, S, SRC, h, rot, read
from motion570_prop import geometry as geometry
from motion434_screen import skin_mesh

OUT = h.BASE / "motion770"
STUDY = h.BASE / "motion561/landmarks.json"
CHAIN = h.BASE / "motion648/observations.csv"


def sources():
    doc = json.loads(STUDY.read_bytes())
    assert doc["actor_sha256"] == h.MODEL
    record = doc["events"][C][S]
    contract = record["contract"]
    assert (
        contract["category"] == "guard"
        and contract["hand"] == "off_shield"
        and contract["frames"] == 28
    )
    assert not any(contract[b] for b in ("root_motion", "loop", "events"))
    assert set(contract["active_sockets"]) == {
        "Socket_HandL_Prop",
        "Socket_HandR_Prop",
        "Socket_Hands_Armor",
    }
    with CHAIN.open(encoding="utf-8-sig") as f:
        chain = [r for r in csv.DictReader(f) if r["clip"] == C]
    obs = {v["frame"]: v["points"] for v in record["observations"]}
    assert sorted(obs) == [int(row["frame"]) for row in chain]
    signals = []
    for r in chain:
        frame = int(r["frame"])
        assert r["url"] == record["decision"]["video"] and r["grid"] == "566x318"
        p = obs[frame]
        span = np.linalg.norm(np.subtract(p["waist"], p["head"]))
        load = (p["waist"][1] - p["head"][1]) / span
        plate = (p["waist"][1] - p["shield_center"][1]) / span
        shift = (p["shield_center"][0] - p["waist"][0]) / span
        stagger = (p["near_ankle"][1] - p["far_ankle"][1]) / span
        knee = (p["near_knee"][0] - p["waist"][0]) / span
        sample = dict(
            frame=frame, plate=plate, shift=shift, stagger=stagger, knee=knee, load=load
        )
        if r["wrist_x"]:
            arm = np.array(
                [
                    [int(r[j + "_x"]), int(r[j + "_y"])]
                    for j in ["shoulder", "elbow", "wrist"]
                ]
            )
            u, f = np.diff(arm, axis=0)
            # Magnitude under uncertainty is a cue, never an anatomical angle.
            lateral = f[0] / (np.linalg.norm(f) + float(r["uncertainty_px"]))
            raise_arm = -u[1] / (np.linalg.norm(u) + float(r["uncertainty_px"]))
            shaft = np.subtract(p["shaft_right"], p["shaft_left"])
            sample.update(
                lateral=lateral,
                raise_arm=raise_arm,
                slope=shaft[1] / np.linalg.norm(shaft),
            )
        signals.append(sample)
    assert len([r for r in signals if "lateral" in r]) == 6
    return record, chain, signals


def controls(rows, live=True):
    frame = np.array([r["frame"] for r in rows])
    # The eight source samples map to the low entry, brace and recovery.
    # The transition out of the hold is authored, outside the observed window.
    grid = np.array([0, 3, 6, 9, 12, 16, 19, 21, 24, 27])
    ref = [0, 1, 2, 3, 4, 5, 6, 7, 1, 0]
    keys = []
    for k, idx, weight in zip(
        grid, ref, [0, 0.36, 0.86, 1, 1, 0.98, 0.95, 0.91, 0.45, 0]
    ):
        row = rows[idx]
        shift, stagger, knee, plate, lat, rise, slope = np.zeros(7)
        if live:
            shift = row["shift"] - 0.29
            stagger = row["stagger"] - 0.56
            knee = row["knee"] - 0.49
            plate = row["plate"] - 1.04
            lat = row.get("lateral", 0)
            rise = row.get("raise_arm", 0)
            slope = row.get("slope", 0)
        # Body and defence paths are separate from camera motion. The mounted
        # left arm is hidden and has to cover the sternum in actor +Z.
        w = weight
        hip = [
            0.017 + w * (0.026 + 0.034 * shift),
            0.697 - w * (0.076 + 0.024 * stagger),
            -0.073 + w * (0.039 + 0.036 * knee),
        ]
        trunk = [
            -16 - w * (8 + 6 * shift),
            -23 - w * (13 + 12 * shift),
            18 + w * (5 + 5 * knee),
            -3 - w * (3 + 6 * shift),
        ]
        guard = [
            46 - w * (18 + 9 * shift),
            -44 + w * (11 + 7 * plate),
            -21 - w * (4 + 5 * shift),
            1 + w * (9 + 6 * plate),
            -1 - w * 8,
            -2 + w * 7,
            16 + w * (5 + 4 * shift),
        ]
        guard[1] -= 8 + 7 * w
        guard[3] -= 17 + 13 * w
        guard[5] -= 17 + 8 * w
        guard[6] -= 2 * w
        # Reinterpret the visible near shaft arm as a separate right sword.
        # The plate continues to own the forward coverage task.
        right = [
            -83 - w * (11 + 17 * rise),
            -51 + w * (19 + 26 * rise),
            -26 + w * (7 + 35 * lat),
            -20 + w * (14 + 18 * rise - 17 * slope),
            12 - w * (6 + 12 * rise),
            21 + w * (2 + 4 * lat),
            -4 - w * (2 + 7 * lat),
        ]
        keys.append([*hip, *trunk, *guard, *right])
    assert len(frame) == 8
    return grid, np.array(keys)


def soles(doc, arr, obs):
    skin = skin_mesh(doc, arr)[1]
    bind = author.profile(doc, arr)
    planted = {}
    # Place a lead sole and a raised rear heel using the actual lowest point.
    # Both supports remain fixed over the clip.
    stagger = np.mean([r["stagger"] for r in obs[2:]])
    for side, s in [("Left", 1), ("Right", -1)]:
        offset = bind[side + "Foot"][:3, 3]
        v = skin[(skin[:, 0] * s > 0) & (skin[:, 1] < 0.093)] - offset
        shoe = rot(10 if s > 0 else -22, 0 if s > 0 else 29)
        height = -(v @ shoe.T)[:, 1].min()
        anchor = np.array(
            [
                0.184 * s,
                height,
                0.184 + 0.021 * stagger if s > 0 else -0.132 - 0.025 * stagger,
            ]
        )
        planted[s] = (anchor, shoe, True)
    return planted


def solve():
    raw, doc, arr = read(SRC)
    assert sha256(raw).hexdigest() == h.MODEL
    record, chain, obs = sources()
    grid, controls_live = controls(obs)
    _, without = controls(obs, False)
    anchor = soles(doc, arr, obs)
    interpolate = PchipInterpolator(grid, controls_live)

    def plan(k, t):
        assert k == C
        return interpolate(t)

    def supports(k, t, s):
        assert k == C
        return anchor[s]

    def evidence():
        return {C: record["contract"]}

    build = clone(author.solve, evidence=evidence, plan=plan, support=supports, OUT=OUT)
    build(doc, arr)
    data = dict(
        sources=[sha256(p.read_bytes()).hexdigest() for p in (STUDY, CHAIN)],
        bind=h.MODEL,
        reference=record,
        chain=chain,
        signals=obs,
        grid=grid.tolist(),
        controls=controls_live.tolist(),
        effect=(controls_live - without).tolist(),
    )
    (OUT / "design.json").write_text(json.dumps(data, indent=2))


if __name__ == "__main__":
    solve()
