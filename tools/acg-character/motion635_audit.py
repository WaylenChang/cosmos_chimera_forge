"""Read mounted 438 bare branches and measure the wrist, forearm and hand fan."""

from hashlib import sha256
import csv
import json
from collections import Counter
import numpy as np
from scipy.spatial.transform import Rotation as Q
from PIL import Image
from motion442_wrist import h, axis_rotation, unit
from motion430_free import intent, phase, facing

ROOT = h.BASE
OUT = ROOT / "motion635"
check = h.check
SIDES = ("Left", "Right")


def read(p):
    return json.loads(p.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(p):
    with p.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def output(name, data):
    keys = list(dict.fromkeys(k for row in data for k in row))
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(data)


def angle(v, w):
    return np.degrees(np.arccos((v * w).sum(-1).clip(-1, 1)))


def vec(x):
    return " ".join(f"{v:.6f}" for v in x)


def step(q):
    return np.r_[0, np.degrees((q[1:] * q[:-1].inv()).magnitude())]


def change(a):
    return np.r_[0.0, angle(a[1:], a[:-1])]


def verify(row, checked):
    tag, k = row["study"], row["clip"]
    path = ROOT / ("motion" + tag) / "views" / (k + ".json")
    model = ROOT / "astraArt18/fitting" / ("motion" + tag)
    capture = read(path)
    frames = capture["frames"]
    n = len(frames)
    check(
        capture["entry"] == capture["clip"] == k and n == capture["n"],
        "Clip receipt " + k,
    )
    check(
        capture.get("bare")
        or (tag in ("559", "638") and all(x["held"] is None for x in frames)),
        "Held prop " + k,
    )
    check(all(abs(x["time"] - i / 30) < 1e-5 for i, x in enumerate(frames)), "Grid")
    pins = read(model / (tag + ".json"))["inputs"]
    served = read(model / capture["folder"] / "served.json")
    check(
        served
        == {
            "studio.js": pins["studio.js"],
            "amemori_sumiha-astra_fit.glb": pins["amemori_sumiha.glb"],
        },
        "Room receipt",
    )
    if tag not in checked:
        check(
            digest(model / "amemori_sumiha.glb") == pins["amemori_sumiha.glb"], "Model"
        )
        checked[tag] = served
    proof = (
        ROOT
        / (
            "motion638"
            if tag == "638"
            else "motion569"
            if tag in ("559", "566")
            else "motion502/pairs"
        )
        / (k + ".json")
    )
    digits = read(proof)
    receipt = digits["summary"]
    check(
        digits["receipt"] == digest(path)
        and receipt["clip"] == k
        and receipt["study"] == tag
        and int(row["digit_steps"]) == receipt["frames"] == n,
        "Digit receipt",
    )
    check(sum(receipt[s] for s in SIDES) == int(row["digit_fold_steps"]), "Fold scope")
    for s in SIDES:
        check(len(digits["hits"][s]) == receipt[s], "Folds")
    for pic in (path.with_suffix(".jpg"), ROOT / "motion438" / row["image"]):
        with Image.open(pic) as source:
            source.load()
    return (
        capture,
        digits,
        dict(
            clip=k,
            study=tag,
            frames=n,
            receipt_sha256=digits["receipt"],
            sheet="../motion" + tag + "/views/" + k + ".jpg",
            sheet_sha256=digest(path.with_suffix(".jpg")),
            sampled=" ".join(map(str, capture["cols"])),
            digit_proof="../" + proof.relative_to(ROOT).as_posix(),
            digit_sha256=digest(proof),
            register_image=row["image"],
            image_current=path.with_suffix(".jpg").resolve()
            == (ROOT / "motion438" / row["image"]).resolve(),
            design=row["design"],
            digit_contact=row["digit_contact"],
            task=row["task"],
            local_visual_record=row["local_visual"],
        ),
    )


def directions(s, k, body, world, t, extra):
    # Only assign a direction cue where the original authoring logic provides one.
    if k in extra:
        entry = extra[k]
        return entry["style"], entry["observation"], None, None, "expansion style"
    if "unarmed_fist" in k:
        return (
            "closed fist",
            "Check thumb outside the curl and local palm folds.",
            None,
            None,
            "fist",
        )
    if k == "chr_field_deploy":
        return (
            "native field cast",
            "Unmodified 428 fingers. Floor effect event at frame 30.",
            None,
            None,
            "native 428",
        )
    side = "Left" if s == 1 else "Right"
    start, grip, mode = intent(k[4:], side)
    weights = phase(k[4:], t, side, world)
    active = weights >= 0.9
    if not np.any(active):
        active[np.argmax(weights)] = True
    goal = unit(np.array(facing(mode, s)))
    if mode in ("in", "out", "balance", "chest", "water"):
        target = body @ goal
    else:
        target = np.tile(goal, (len(t), 1))
    return grip, start + " to " + grip, target, active, mode


def measure(side, frames, record, inv, bind, extra, ref, legacy):
    k = record["clip"]
    s = 1 if side == "Left" else -1
    n = len(frames)

    def point(b):
        return np.array([f["joints"][b][:3] for f in frames])

    def delta(p, c):
        return (
            Q.from_matrix(bind[p][:3, :3])
            * Q.from_quat([f["joints"][c][3:] for f in frames])
            * Q.from_matrix(inv[c][:3, :3])
        )

    upper, lower, wrist = [side + x for x in ("UpperArm", "LowerArm", "Hand")]
    # Following 463, fit a rotation from the four observed metacarpal vectors.
    knuckles = [side + d + "Proximal" for d in h.DIGITS[1:]]
    fan = np.stack([point(b) - point(wrist) for b in knuckles], axis=1)
    rest = np.stack([bind[b][:3, 3] - bind[wrist][:3, 3] for b in knuckles])
    u, _, vt = np.linalg.svd(fan.transpose(0, 2, 1) @ rest)
    u[:, :, 2] *= np.sign(np.linalg.det(u @ vt))[:, None]
    basis = u @ vt
    residual = np.linalg.norm(fan - rest @ basis.transpose(0, 2, 1), axis=(1, 2)) * 1000
    check(residual.max() < 0.01, "Palm fan offset " + k)
    lateral = unit(point("LeftShoulder") - point("RightShoulder"))
    front = unit(np.cross(lateral, point("UpperChest") - point("Spine")))
    body = np.stack([lateral, np.cross(front, lateral), front], axis=2)
    palm = -basis[:, :, 1]
    forearm = unit(point(wrist) - point(lower))
    # Signs refer to the local rest axis from elbow to wrist.
    axis = unit(bind[wrist][:3, 3] - bind[lower][:3, 3])
    radial = unit(np.cross(axis, [0.0, -1, 0])) * (-s)
    palmar = unit(np.cross(radial, axis)) * (-s)
    check(palmar[1] < -0.99 and radial[2] > 0.99, "Hand orientation")
    _, roll = axis_rotation(delta(upper, lower), axis)
    swing, spin = axis_rotation(delta(lower, wrist), axis)
    tilt = np.degrees(np.cross(swing.as_rotvec(), axis))
    flex = tilt @ palmar
    dev = tilt @ radial
    bend = np.degrees(swing.magnitude())
    check(np.allclose(bend, np.hypot(flex, dev), atol=1e-4), "Swing components")
    values = dict(
        roll=np.degrees(roll),
        spin=np.degrees(spin),
        bend=bend,
        flex=flex,
        radial=dev,
        step=step(delta(lower, wrist)),
        palm_step=change(palm),
        forearm_step=change(forearm),
    )
    vectors = {
        "palm": palm,
        "back": -palm,
        "forearm": forearm,
        "hand_axis": basis[:, :, 0] * s,
        "thumb_side": basis[:, :, 2],
    }
    for tag, vector in list(vectors.items()):
        vectors[tag + "_torso"] = np.einsum("nji,nj->ni", body, vector)
    pose = {}
    for b in [wrist, "Hips"]:
        pose[b] = np.zeros((n, 4, 4))
        pose[b][:, :3, 3] = point(b)
    gesture, description, goal, active, cue = directions(
        s, k, body, pose, np.arange(n) / 30, extra
    )
    meta = dict(
        clip=k,
        side=side,
        study=record["study"],
        n=n,
        gesture=gesture,
        description=description,
        cue=cue,
        fan_error_mm=round(float(residual.max()), 6),
    )
    if goal is not None:
        vectors["cue_direction"] = goal
        errors = angle(goal, palm)
        samples = np.flatnonzero(active)
        i = samples[errors[active].argmax()]
        meta.update(
            cue_first=int(samples[0]),
            cue_last=int(samples[-1]),
            cue_median_deg=round(float(np.median(errors[active])), 2),
            cue_peak_deg=round(float(errors[i]), 2),
            cue_peak_at=int(i),
        )
        if (k, side) in ref:
            old = ref[k, side]
            check(
                old["facing"] == cue
                and abs(float(old["median_deg"]) - meta["cue_median_deg"]) < 0.12
                and abs(float(old["peak_deg"]) - meta["cue_peak_deg"]) < 0.12,
                "Previous cue " + k,
            )
            meta["direction_source"] = "prior cue checked"
        else:
            meta["direction_source"] = "derived cue"
    else:
        meta["direction_source"] = "orientation only"
    for finger in h.DIGITS:
        parent = wrist
        for seg in h.LINKS:
            name = side + finger + seg
            deform = delta(parent, name)
            m = deform.as_matrix()
            values[finger + "_" + seg] = np.degrees(
                np.arctan2(-s * m[:, 1, 0], m[:, 0, 0])
            )
            values[finger + "_" + seg + "_step"] = step(deform)
            if finger == "Thumb" and seg == "Proximal":
                values["thumb_base_total"] = np.degrees(deform.magnitude())
                values["thumb_base_x"] = s * np.degrees(deform.as_rotvec()[:, 0])
                values["thumb_base_y"] = s * np.degrees(deform.as_rotvec()[:, 1])
            parent = name
    check(
        all(np.isfinite(v).all() for v in [*vectors.values(), *values.values()]),
        "Samples",
    )
    height = (point(wrist) - point("Hips"))[:, 1]
    meta["highest_at"] = int(np.argmax(height))
    meta["lowest_at"] = int(np.argmin(height))
    for name, x in values.items():
        peak = int(np.argmax(np.abs(x)))
        meta[name + "_deg"] = round(float(x[peak]), 4)
        meta[name + "_at"] = peak
        if name in ("roll", "spin", "flex", "radial"):
            for mode, i in [("min", np.argmin(x)), ("max", np.argmax(x))]:
                meta[name + "_" + mode + "_deg"] = round(float(x[i]), 4)
                meta[name + "_" + mode + "_at"] = int(i)
        if name in ("roll", "spin", "bend", "step") and (k, side) in legacy:
            prev = legacy[k, side]
            check(
                abs(float(prev["live_" + name]) - abs(float(x[peak]))) < 0.002
                and int(prev["n"]) == n,
                "442 " + k,
            )
    steps = {
        name: step(Q.from_quat([x["joints"][b][3:] for x in frames]))
        for name, b in [
            ("hip", "Hips"),
            ("spine", "Spine"),
            ("chest", "Chest"),
            ("upper_chest", "UpperChest"),
            ("shoulder", side + "Shoulder"),
            ("upper", upper),
            ("lower", lower),
            ("wrist", wrist),
        ]
    }
    steps["forearm_torso"] = change(vectors["forearm_torso"])
    steps["palm_torso"] = change(vectors["palm_torso"])
    hand_move = np.r_[0, np.linalg.norm(np.diff(point(wrist), axis=0), axis=1) * 1000]
    data = []
    for i in range(n):
        row = dict(
            clip=k,
            study=record["study"],
            side=side,
            frame=i,
            seconds=round(i / 30, 6),
            sampled=str(i) in record["sampled"].split(),
            cue_active=bool(active[i]) if goal is not None else "",
            cue_error_deg=round(float(errors[i]), 4) if goal is not None else "",
        )
        row.update({name: vec(v[i]) for name, v in vectors.items()})
        row.update({name + "_deg": round(float(v[i]), 4) for name, v in values.items()})
        row.update(
            {name + "_step_deg": round(float(v[i]), 4) for name, v in steps.items()}
        )
        row["hand_travel_mm"] = round(float(hand_move[i]), 3)
        data.append(row)
    return meta, data


def flags(meta, data, digits):
    k, s = meta["clip"], meta["side"]
    out = []

    def add(reason, index, priority=2):
        f = data[int(index)]
        out.append(
            dict(
                priority=priority,
                clip=k,
                study=meta["study"],
                side=s,
                frame=f["frame"],
                seconds=f["seconds"],
                reason=reason,
                visible_in_sheet=f["sampled"],
                gesture=meta["gesture"],
                palm=f["palm"],
                back=f["back"],
                forearm=f["forearm"],
                roll=f["roll_deg"],
                spin=f["spin_deg"],
                flex=f["flex_deg"],
                deviation=f["radial_deg"],
                cue_error=f["cue_error_deg"],
                sheet="../motion" + meta["study"] + "/views/" + k + ".jpg",
            )
        )

    for var, cut in [("roll", 95), ("spin", 12), ("bend", 40), ("step", 18)]:
        if abs(meta[var + "_deg"]) > cut:
            add(var + " review above " + str(cut) + " deg", meta[var + "_at"], 1)
    if meta.get("cue_median_deg", 0) > 45 or meta.get("cue_peak_deg", 0) > 60:
        add(
            "Direction differs from soft cue. Check interaction context.",
            meta["cue_peak_at"],
        )
    if digits["hits"][s]:
        add(
            "Closed fist. Inspect proximal palm folds and thumb position.",
            sorted(map(int, digits["hits"][s]))[0],
        )
    if k in ("chr_command_attack", "chr_command_point") and s == "Right":
        add("Check index pointing direction relative to target.", 10)
    if k == "chr_pet_xs" and s == "Left":
        add("Support under tiny pet.", meta["cue_peak_at"])
    if k == "chr_summon" and s == "Right":
        add("Check hair overlap.", 20)
    if k in ("chr_dodge_miss", "chr_hit_react"):
        add("Fast finger opening.", meta["Little_Intermediate_step_at"])
    if k == "chr_ledge_hang":
        add("Hook around actual ledge.", len(data) // 2)
    if k.startswith("chr_sit_chair"):
        add("Check chair surface against hand.", len(data) // 2, 3)
    if k == "chr_emote_no":
        add("Raised open palm and forearm twist.", meta["roll_at"])
    if k == "chr_field_deploy":
        add("Review unmodified cast fingers at ground event.", 30, 1)
    if k in (
        "chr_emote_greet",
        "chr_revive_ally",
        "chr_climb_move",
        "chr_climb_enter",
        "chr_climb_exit",
    ):
        add(
            "Review loaded gesture or intended hand support.",
            meta["lowest_at"] if k == "chr_revive_ally" else meta["highest_at"],
            3,
        )
    for var, cut in [("radial", 20), ("palm_step", 60), ("forearm_step", 70)]:
        if abs(meta[var + "_deg"]) > cut:
            add(var + " outlier. Compare with preceding pose.", meta[var + "_at"], 4)
    return out


def run():
    reg = OUT / "input.csv"
    selected = rows(reg)
    check(len(selected) == len({r["clip"] for r in selected}) == 94, "Roster changed")

    def indexed(path):
        return {(r["clip"], r["side"]): r for r in rows(ROOT / path)}

    prior = indexed("motion463/facing.csv") | indexed("motion475/facing.csv")
    legacy = indexed("motion442/wrist445.csv") | indexed("motion442/wrist475.csv")
    extra = read(ROOT / "motion430/extra/intent.json")
    raw, d, a = h.read(h.SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == h.MODEL, "428")
    _, inv, _ = h.rig(d, a)
    bind = {k: np.linalg.inv(m) for k, m in inv.items()}
    mounted = {}
    all_frames = []
    focus = []
    wrists = []
    records = []
    for row in selected:
        capture, digits, record = verify(row, mounted)
        for side in SIDES:
            meta, data = measure(
                side, capture["frames"], record, inv, bind, extra, prior, legacy
            )
            risk = flags(meta, data, digits)
            meta.update(focus_count=len(risk), digit_fold_steps=digits["summary"][side])
            for name in (
                "gesture",
                "cue",
                "roll_deg",
                "roll_at",
                "spin_deg",
                "spin_at",
                "bend_deg",
                "bend_at",
                "step_deg",
                "step_at",
                "cue_median_deg",
                "cue_peak_deg",
                "focus_count",
                "digit_fold_steps",
            ):
                record[side + "_" + name] = meta.get(name, "")
            focus.extend(risk)
            all_frames.extend(data)
            wrists.append(meta)
        records.append(record)
    check(len(wrists) == 188 and len(all_frames) == 8394, "Incomplete motion coverage")
    summary = dict(
        studies=mounted,
        bind_sha256=h.MODEL,
        register_sha256="6eb1985bc8f83f2bbf0e7622d16cc9b341cbef8fc9762bf2fe832cc807492cd6",
        subset_sha256=digest(reg),
        clips=len(records),
        steps=len(all_frames) // 2,
        wrists=len(wrists),
        direction_records=Counter(r["direction_source"] for r in wrists),
        prior_wrist_records=sum((r["clip"], r["side"]) in legacy for r in wrists),
        focus=len(focus),
        review_actions=len({r["clip"] for r in focus}),
        missing_from_selected_frames=sum(not x["visible_in_sheet"] for x in focus),
        old_image_links=sum(not r["image_current"] for r in records),
        risk=Counter(r["reason"] for r in focus),
    )
    OUT.mkdir(exist_ok=True)
    outliers = [
        r for r in all_frames if r["forearm_step_deg"] > 70 or r["palm_step_deg"] > 60
    ]
    shortlist = [
        "clip",
        "study",
        "side",
        "frame",
        "seconds",
        "sampled",
        "hand_travel_mm",
        "forearm_step_deg",
        "palm_step_deg",
        "forearm_torso_step_deg",
        "palm_torso_step_deg",
        "hip_step_deg",
        "spine_step_deg",
        "chest_step_deg",
        "upper_chest_step_deg",
        "shoulder_step_deg",
        "upper_step_deg",
        "lower_step_deg",
        "wrist_step_deg",
    ]
    output("rapid.csv", [{k: r[k] for k in shortlist} for r in outliers])
    for file, items in [
        ("register", records),
        ("wrists", wrists),
        ("frames", all_frames),
        (
            "focus",
            sorted(
                focus, key=lambda x: (x["priority"], x["clip"], x["frame"], x["side"])
            ),
        ),
    ]:
        output(file + ".csv", items)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    print({k: v for k, v in summary.items() if k != "studies"})


if __name__ == "__main__":
    run()
