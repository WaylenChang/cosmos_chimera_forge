"""Measure 815F and the 816 close-combat changes on both native pose grids."""

from motion816_stage import Study, HOME, STAGE, TAG, catalog, write
from motion816_blades import apply, leg, phase, np
from motion810_blades import world, HANDS
from motion797_floor import hull
import json
import sys


def metrics(q, b, i, first):
    t = phase(q)
    frame = 4 * i
    rec = dict(hip_mm=float(q["hip"][frame, 1] * 1000), joint_peak={})
    legs = {}
    for side in ("Left", "Right"):
        w = leg(q, b, side)
        A, ankle = w[-1]
        legs[side] = ankle
        toe = ankle + A @ (
            b[side + "Foot"][:3, :3].T
            @ (b[side + "Toes"][:3, 3] - b[side + "Foot"][:3, 3])
        )
        rec[side] = dict(
            toe_mm=float(1000 * toe[frame, 1]),
            ankle_mm=float(1000 * ankle[frame, 1]),
            knee_mm=float(1000 * w[-2][1][frame, 1]),
            min_knee_mm=float(1000 * w[-2][1][t >= first, 1].min()),
            max_frame_mm=float(
                1000
                * np.linalg.norm(np.diff(ankle[4 * first :: 4], axis=0), axis=1).max()
            ),
            plant_drift_mm=float(
                1000
                * np.linalg.norm(ankle[frame : frame + 13] - ankle[frame], axis=1).max()
            ),
        )
    for key, v in q.items():
        if v.ndim != 2 or v.shape[1] != 4:
            continue
        x = v[4 * first :] / np.linalg.norm(v[4 * first :], axis=1)[:, None]
        theta = np.degrees(2 * np.arccos(np.abs((x[1:] * x[:-1]).sum(1)).clip(0, 1)))
        rec["joint_peak"][key] = float(theta.max())
    rec["stride_mm"] = float(1000 * (legs["Left"][frame, 2] - legs["Right"][frame, 2]))
    rec["peak_deg_per_key"] = max(rec["joint_peak"].values())
    return rec


def selector(s, k, row, name, side, heads):
    if name == "shield":
        return True
    base = row.get("baseClip", k)
    if row["family"] == "dual":
        for other in heads[side]:
            pair = {name, other}
            variants = []
            if pair == {"dagger"}:
                variants.append("dagger")
            if pair <= {"twin", "dagger", "wand"}:
                variants.append("short")
            elif pair <= {"twin", "dagger", "wand", "hammer"}:
                variants.append("medium")
            if (
                next(
                    (base + "_" + v for v in variants if base + "_" + v in s.menu), base
                )
                == k
            ):
                return True
        return False
    if row["camera"] not in (548, 560, 587):
        return True
    parts = []
    if name in ("wand", "hammer"):
        parts.append(name)
    if name in ("wand", "dagger"):
        parts.append("short")
    if name in ("hammer", "axe"):
        parts.append("medium")
    return next((base + "_" + v for v in parts if base + "_" + v in s.menu), base) == k


def mounted(s, k, row, heads, q, e):
    W = world(q, s.b)
    if row["family"] == "unarmed":
        return {}
    table = s.track(k)
    result = {}
    for side, p in HANDS:
        if p + "mount" not in table:
            continue
        if side == "Left" and row["stem"] in ("sword_1h", "dagger_wand_1h"):
            continue
        M = np.array(table[p + "mount"]).reshape(4, 4).T
        hand, wrist = W[side + "Hand"]
        frame = hand @ M[:3, :3]
        origin = wrist + hand @ M[:3, 3]
        if row["family"] == "dual":
            choices = heads[side]
        elif side == "Left":
            choices = heads["shield"]
        elif row["stem"] in ("sword_1h", "sword_shield_guard"):
            choices = heads["single"]
        else:
            choices = heads[table["held"]]
        for name, v in choices.items():
            working = origin + frame[:, :, 1] * v[:, 1].max()
            low = origin[:, 1] + (frame[:, 1] @ v.T).min(1)
            t = 4 * e
            result[side + "_" + name] = dict(
                selectable=selector(s, k, row, name, side, heads),
                min_mm=float(1000 * low.min()),
                tick=float(low.argmin() / 4),
                speed_mps=((working[t + 1] - working[t - 1]) * 60).tolist(),
            )
    return result


def controls(s, target):
    report = {}
    for k, row in s.menu.items():
        if row["family"] not in ("dual", "shield"):
            continue
        dash = k.startswith("chr_atk_") and row.get("mode") == "run"
        wheel = k.startswith("chr_atk_dual_flurry")
        guard = k.startswith("chr_def_")
        spin = k.startswith("chr_atk_") and "spin" in k
        if not (dash or wheel or guard or spin):
            continue
        q = s.read(k)
        cand = target.read(k)
        assert set(q) == set(cand) and all(
            np.array_equal(v, cand[n]) for n, v in q.items()
        ), k
        assert target.track(k) == s.track(k)
        report[k] = {}
        if not dash:
            continue
        events = s.clips[k]["extras"]["events30"]
        for j, e in enumerate(events):
            sign = (-1 if "dash_l" in k else 1) * (-1) ** j
            w = leg(cand, s.b, "Left")[-1][1] - leg(cand, s.b, "Right")[-1][1]
            lead = sign * w[4 * e, 2] * 1000
            assert lead > 0, (k, e, lead)
            report[k][str(e)] = float(lead)
    print(
        "Controls", len(report), "opposing leads", sum(len(v) for v in report.values())
    )
    assert sum(len(v) for v in report.values()) == 14
    return report


def run(packed=False):
    s = Study()
    apply(s)
    assert len(s.edits) == 65
    target = Study(STAGE) if packed else None
    dual = catalog(s.js, "paired794")[2]
    single = json.JSONDecoder().raw_decode(s.js.split("shield794=", 1)[1])[0]
    heads = {
        side: {k: hull(v[side.lower()]) for k, v in dual.items()} for side, p in HANDS
    }
    heads["single"] = {
        k: hull(v) for k, v in {"sword": s.kit(548)["parts"]["sword"], **single}.items()
    }
    for item, camera in (("shield", 530), ("dagger", 605), ("axe", 530)):
        heads[item] = {item: hull(s.kit(camera)["parts"][item])}
    control = controls(s, target) if packed else {}
    results = {}
    for k, candidate in s.edits.items():
        row = s.menu[k]
        event = (s.clips[k]["extras"]["events30"] or [13])[0]
        i = 46 if row.get("mode") == "jump" and event == 36 else event
        cut = s.routes[k]["tick"]
        q = s.read(k)
        new = target.read(k) if packed else candidate
        for bone, value in new.items():
            old = candidate[bone]
            if bone in ("time", "hip"):
                assert np.allclose(old, value, atol=1e-6), (k, bone)
            else:
                assert (
                    np.max(np.minimum(abs(old - value).max(1), abs(old + value).max(1)))
                    < 1e-6
                ), (k, bone)
        if packed and row["camera"]:
            assert target.track(k) == s.track(k)
        rec = results[k] = dict(
            event=event, support=i, cut=cut, mode=row.get("mode"), family=row["family"]
        )
        for label, pose in (("before", q), ("after", new)):
            details = rec[label] = metrics(pose, s.b, i, cut)
            details["heads"] = mounted(s, k, row, heads, pose, event)
            right = row.get("direction") == "right" or row["mode"] == "sweep_r"
            vertical = row["mode"] == "rise" or event == 43
            arm = "Left" if row["family"] == "dual" and right else "Right"
            axis = 1 if vertical else 0
            sign = -1 if right or event == 43 else 1
            speeds = [
                h["speed_mps"][axis] * sign
                for key, h in details["heads"].items()
                if h["selectable"] and key.startswith(arm)
            ]
            if speeds:
                assert min(speeds) > 0, (k, speeds)
                details["min_signed_speed_mps"] = min(speeds)
    stats = {}
    for label in ("before", "after"):
        pack = [v[label] for v in results.values()]
        all_props = [m for v in pack for m in v["heads"].values()]
        props = [m for m in all_props if m["selectable"]]
        stats[label] = dict(
            clips=len(pack),
            heads=len(props),
            all_heads=len(all_props),
            incompatible_min_mm=min(
                m["min_mm"] for m in all_props if not m["selectable"]
            ),
            min_floor_mm=min(m["min_mm"] for m in props),
            roll_min_stride_mm=min(
                v[label]["stride_mm"] for v in results.values() if v["mode"] == "roll"
            ),
            roll_max_hip_mm=max(
                v[label]["hip_mm"] for v in results.values() if v["mode"] == "roll"
            ),
            side_jump_min_stride_mm=min(
                v[label]["stride_mm"]
                for v in results.values()
                if v["mode"] == "jump" and v["event"] == 36
            ),
            paired_jump_max_knee_min_mm=max(
                v[label]["Right"]["min_knee_mm"]
                for v in results.values()
                if v["mode"] == "jump" and v["event"] == 43
            ),
            max_toe_rise_sweep_mm=max(
                v[label][side]["toe_mm"]
                for v in results.values()
                if v["mode"] in ("rise", "sweep_l", "sweep_r")
                for side in ("Left", "Right")
            ),
            dash_max_delta_mm=results["chr_atk_unarmed_fist_dash"][label]["Left"][
                "max_frame_mm"
            ],
            dash_peak_deg_per_key=results["chr_atk_unarmed_fist_dash"][label][
                "peak_deg_per_key"
            ],
            dash_stride_mm=results["chr_atk_unarmed_fist_dash"][label]["stride_mm"],
        )
    print(stats)
    for r in results.values():
        assert r["after"]["heads"].keys() == r["before"]["heads"].keys()
        for head, detail in r["after"]["heads"].items():
            assert (
                detail["min_mm"] >= min(0, r["before"]["heads"][head]["min_mm"]) - 0.01
            )
    for k, v in results.items():
        floor = min(
            [0] + [x["min_mm"] for x in v["after"]["heads"].values() if x["selectable"]]
        )
        if (
            floor < 0
            or v["after"]["peak_deg_per_key"] > v["before"]["peak_deg_per_key"] + 0.1
        ):
            print(
                k,
                floor,
                v["before"]["peak_deg_per_key"],
                v["after"]["peak_deg_per_key"],
            )
    out = HOME / "blades"
    out.mkdir(parents=True, exist_ok=True)
    write(
        out / ((TAG if packed else "source-" + TAG) + ".json"),
        dict(stats=stats, results=results, controls=control),
    )
    assert stats["after"]["min_floor_mm"] > 0
    assert stats["after"]["roll_min_stride_mm"] > 450
    assert stats["after"]["side_jump_min_stride_mm"] > 450
    assert stats["after"]["max_toe_rise_sweep_mm"] < 70
    assert stats["after"]["dash_stride_mm"] > 450
    assert (
        stats["after"]["dash_peak_deg_per_key"]
        < stats["before"]["dash_peak_deg_per_key"]
    )


if __name__ == "__main__":
    run("--packed" in sys.argv)
