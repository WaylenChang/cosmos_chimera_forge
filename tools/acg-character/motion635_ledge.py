"""Compare the original 445 ledge climb and independent 641 capture without the mutable roster."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as Q
from PIL import Image
from motion635_audit import (
    OUT,
    ROOT,
    h,
    check,
    read,
    digest,
    rows,
    verify,
    measure,
    output,
    sha256,
    angle,
)

KEY = "chr_ledge_climb_up"
TARGET = "641"
TAGS = ("445", TARGET)


def candidate(row):
    folder = ROOT / "motion641"
    stage = ROOT / "astraArt18/fitting/motion641"
    path = folder / "views" / (KEY + ".json")
    frame = read(path)
    digits = read(folder / (KEY + ".json"))
    info = digits["summary"]
    check(
        frame["bare"]
        and frame["entry"] == frame["clip"] == KEY
        and len(frame["frames"]) == frame["n"] == int(row["digit_steps"]),
        "Capture",
    )
    check(
        all(abs(i / 30 - f["time"]) < 1e-5 for i, f in enumerate(frame["frames"])),
        "Grid",
    )
    pins = read(stage / "641.json")["inputs"]
    model = "amemori_sumiha.glb"
    check(
        read(stage / frame["folder"] / "served.json")
        == {"studio.js": pins["studio.js"], "amemori_sumiha-astra_fit.glb": pins[model]}
        and digest(stage / model) == pins[model],
        "Model receipt",
    )
    check(
        digits["receipt"] == digest(path)
        and info["study"] == TARGET
        and info["clip"] == KEY
        and info["frames"] == frame["n"]
        and all(info[side] == len(digits["hits"][side]) for side in h.SIDES),
        "Digit receipt",
    )
    with Image.open(path.with_suffix(".jpg")) as image:
        image.load()
    return (
        frame,
        digits,
        dict(
            clip=KEY,
            study=TARGET,
            receipt_sha256=digest(path),
            sampled=" ".join(map(str, frame["cols"])),
            sheet_sha256=digest(path.with_suffix(".jpg")),
        ),
    )


def xyz(joints, key):
    return np.array([x["joints"][key][:3] for x in joints])


def turns(joints, key):
    return Q.from_quat([x["joints"][key][3:] for x in joints])


def norm(v):
    return np.linalg.norm(v, axis=-1)


def deg(v):
    return np.degrees(v.magnitude())


def high(v):
    i = int(np.argmax(v))
    return dict(maximum=round(float(v[i]), 6), frame=i)


def run():
    raw, d, a = h.read(h.SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == h.MODEL, "Bind")
    _, inv, _ = h.rig(d, a)
    bind = {k: np.linalg.inv(v) for k, v in inv.items()}
    (original,) = [r for r in rows(OUT / "input.csv") if r["clip"] == KEY]
    extra = read(ROOT / "motion430/extra/intent.json")
    source = ROOT / "motion485" / (KEY + ".npz")
    with np.load(source) as design:
        q = {k: design[k] for k in design.files}
    times = q.pop("time")
    report = dict(
        clip=KEY,
        original_study="445",
        candidate_study=TARGET,
        designed_keys=len(times),
        source_sha256=digest(source),
        studies={},
        sides={},
    )
    old_cross = read(ROOT / "motion453/pairs" / ("445_" + KEY + ".json"))
    new_cross = read(ROOT / "motion641/skin.json")["report"]
    new_meta = read(ROOT / "motion641/trial.json")
    check(len(new_meta) == 1 and set(new_meta[0]["updated"]) == set(q), "Branch")
    runs = {}
    wrists = []
    capture = {}
    records = []
    samples = []
    for data, proof, rec in (verify(original, {}), candidate(original)):
        t = rec["study"]
        measured = data["frames"]
        capture[t] = measured
        check(
            len(times) == len(measured) + 1
            and np.allclose(times[:-1], [r["time"] for r in measured], atol=1e-6),
            "Key grid",
        )
        if t == "445":
            check(old_cross["source"] == rec["receipt_sha256"], "Original skin")
        skin = old_cross["result"] if t == "445" else new_cross
        hits = skin["crossings"]
        check(skin["frames"] == len(measured) and len(hits) == 9, "Scope")
        hip = xyz(measured, "Hips")
        report["studies"][t] = dict(
            steps=len(measured),
            receipt=rec["receipt_sha256"],
            sheet_sha256=rec["sheet_sha256"],
            columns=data["cols"],
            hip_delta_m=(hip[-1] - hip[0]).round(7).tolist(),
            hip_y_range_m=[float(hip[:, 1].min()), float(hip[:, 1].max())],
            digit_fold_steps=sum(proof["summary"][s] for s in h.SIDES),
            contact_pair_frames=sum(map(len, hits.values())),
            contact_frames=sorted({int(i) for group in hits.values() for i in group}),
            pair_counts={p: len(x) for p, x in hits.items()},
        )
        for side in h.SIDES:
            meta, items = measure(side, measured, rec, inv, bind, extra, {}, {})
            meta.update(
                digit_fold_steps=proof["summary"][side], source=rec["receipt_sha256"]
            )
            wrists.append(meta)
            samples.extend(items)
            runs[t, side] = items
            print(
                t,
                side,
                *[
                    meta[x]
                    for x in ("roll_deg", "spin_deg", "bend_deg", "bend_at", "step_deg")
                ],
            )
    u, v = [capture[t] for t in TAGS]
    errors = {
        bone: float(deg(turns(v, bone) * Q.from_quat(value[:-1]).inv()).max())
        for bone, value in q.items()
    }
    check(max(errors.values()) < 0.001, "Source agreement")
    report["measured_vs_design_peak_deg"] = max(errors.values())
    unedited = set(u[0]["joints"]) - set(q)
    drift = {
        bone: float(
            np.max(
                np.abs(
                    np.array([a["joints"][bone] for a in u])
                    - np.array([a["joints"][bone] for a in v])
                )
            )
        )
        for bone in unedited
    }
    report["untouched_max_component"] = max(drift.values())
    check(max(drift.values()) < 1e-6, "Unrelated animation channels")
    report["hip_residual_mm"] = high(1000 * norm(xyz(u, "Hips") - xyz(v, "Hips")))
    for side in h.SIDES:
        table = {}
        for bone in ("Hand", "IndexProximal", "LittleProximal", "ThumbDistal"):
            x, y = [xyz(f, side + bone) for f in (u, v)]
            table[bone + "_delta_mm"] = 1000 * norm(x - y)
        for tag, f in zip(TAGS, [u, v]):
            pos = xyz(f, side + "Hand")
            table[tag + "_wrist_step_mm"] = np.r_[0, 1000 * norm(np.diff(pos, axis=0))]
            for i, z in enumerate("xyz"):
                table[tag + "_wrist_" + z + "_m"] = pos[:, i]
        table["max_digit_delta_deg"] = np.max(
            np.stack(
                [
                    deg(turns(u, b) * turns(v, b).inv())
                    for b in q
                    if b.startswith(tuple(side + digit for digit in h.DIGITS))
                ]
            ),
            axis=0,
        )
        for name in ("forearm", "palm", "thumb_side"):
            x, y = [
                np.asarray([np.fromstring(r[name], sep=" ") for r in runs[tag, side]])
                for tag in TAGS
            ]
            table[name + "_delta_deg"] = angle(
                x / norm(x)[:, None], y / norm(y)[:, None]
            )
        for t in TAGS:
            for field in (
                "roll_deg",
                "spin_deg",
                "bend_deg",
                "flex_deg",
                "radial_deg",
                "step_deg",
                "palm_step_deg",
            ):
                table[t + "_" + field] = np.array([r[field] for r in runs[t, side]])
        report["sides"][side] = {
            name: high(val) for name, val in table.items() if "delta" in name
        }
        for i in range(len(u)):
            records.append(
                dict(
                    side=side,
                    frame=i,
                    seconds=round(i / 30, 6),
                    **{name: round(float(val[i]), 6) for name, val in table.items()},
                )
            )
        print(side, report["sides"][side])
    projected = []
    for tag in TAGS:
        # This is the pre-existing 485 diagnostic range. It is not a
        # measured contact interval. The world-space ledge is absent.
        use = np.arange(24, 54)
        hands_xyz = np.asarray([xyz(capture[tag], s + "Hand")[use] for s in h.SIDES])
        centers = hands_xyz.mean(axis=0)
        width = norm(hands_xyz[0] - hands_xyz[1])
        height = np.abs(hands_xyz[0, :, 1] - hands_xyz[1, :, 1])
        residual = norm((hands_xyz - centers)[0] - (hands_xyz[:, 0] - centers[0])[0])
        directions = {}
        for side in h.SIDES:
            normals = np.asarray(
                [np.fromstring(r["palm"], sep=" ") for r in runs[tag, side]]
            )[use]
            error = angle(
                normals / norm(normals)[:, None], np.tile([0, -1, 0], (len(use), 1))
            )
            directions[side] = dict(
                median_deg=float(np.median(error)),
                peak_deg=float(error.max()),
                peak_frame=int(use[error.argmax()]),
            )
            for n, i in enumerate(use):
                projected.append(
                    dict(
                        study=tag,
                        side=side,
                        frame=i,
                        palm_from_down_deg=round(float(error[n]), 4),
                        wrist_separation_mm=round(float(width[n] * 1000), 4),
                        wrist_height_difference_mm=round(float(height[n] * 1000), 4),
                        residual_after_shared_translation_mm=round(
                            float(residual[n] * 1000), 4
                        ),
                        **{
                            axis + "_translation_to_keep_midpoint_m": round(
                                float((centers[0] - centers[n])[a]), 6
                            )
                            for a, axis in enumerate("xyz")
                        },
                    )
                )
        stats = dict(
            window=[24, 53],
            down=directions,
            wrist_height_gap_mm=[
                float(np.median(height) * 1000),
                float(height.max() * 1000),
            ],
            wrist_separation_range_mm=[
                float(width.min() * 1000),
                float(width.max() * 1000),
            ],
            wrist_midpoint_delta_m=(centers[-1] - centers[0]).round(6).tolist(),
            residual_per_hand_after_common_translation_mm=high(residual * 1000),
        )
        stats["residual_per_hand_after_common_translation_mm"]["frame"] += 24
        report["studies"][tag]["diagnostic_only"] = stats
        print(tag, stats)
    output("ledge_support.csv", projected)
    output("ledge_compare.csv", records)
    output("ledge_wrists.csv", wrists)
    output("ledge_frames.csv", samples)
    (OUT / "ledge_summary.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
    print(
        "Hip travel", report["studies"]["641"]["hip_delta_m"], report["hip_residual_mm"]
    )


if __name__ == "__main__":
    run()
