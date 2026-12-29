"""Read existing 445 player receipts. Reconstruct and compare adjacent mounted and stored joint paths."""

import csv
import numpy as np
from scipy.spatial.transform import Rotation as Q
from PIL import Image, ImageDraw, ImageFont
from motion635_audit import ROOT, rows, read, digest, h, unit, angle, step

OUT = ROOT / "motion642"
STUDY = ROOT / "motion635"
SIDE = ["Left", "Right"]
KEYS = ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"]
CHAINS = {
    s: [
        [s + b for b in ["UpperLeg", "LowerLeg", "Foot", "Toes"]],
        [s + b for b in ["Shoulder", "UpperArm", "LowerArm", "Hand"]],
    ]
    for s in SIDE
}
for s in SIDE:
    for chain in CHAINS[s]:
        KEYS.extend(chain)


def delta(v):
    return np.r_[0.0, angle(v[1:], v[:-1])]


def turning(p):
    # Direction change of consecutive angular increments in the parent frame.
    r = (p[1:] * p[:-1].inv()).as_rotvec()
    active = np.linalg.norm(r, axis=1) > 1e-6
    q = r / np.maximum(1e-10, np.linalg.norm(r, axis=1)[:, None])
    turn = np.where(active[1:] & active[:-1], angle(q[1:], q[:-1]), 0)
    return np.r_[0, turn, 0]


def report_csv(name, records):
    with (OUT / name).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)


def raw(doc, arr, clip, n, dense, inv):
    (c,) = [v for v in doc["animations"] if v["name"] == clip]
    tracks = {}
    for ch in c["channels"]:
        t = ch["target"]
        k = doc["nodes"][t["node"]]["name"]
        sampler = c["samplers"][ch["sampler"]]
        if t["path"] != "rotation" or k not in KEYS:
            continue
        time = arr(sampler["input"]).ravel()
        stride = int(np.rint(1 / (30 * time[1])))
        h.check(
            np.allclose(time[::stride][:n], np.arange(n) / 30, atol=0.00001), "Sampler"
        )
        h.check(k not in tracks, "Duplicate rig")
        full = Q.from_quat(arr(sampler["output"]))
        tracks[k] = full[::stride][:n]
        increments = step(full)
        if k.endswith("Toes"):
            parent = k.replace("Toes", "Foot")
            ref = (
                Q.from_matrix(inv[parent][:3, :3]).inv()
                * full
                * Q.from_matrix(inv[k][:3, :3])
            )
            pitch = np.degrees(ref.as_rotvec())[:, 0]
        for i, speed in enumerate(increments):
            dense.append(
                dict(
                    clip=clip,
                    frame=i / stride,
                    bone=k,
                    rate=30 * stride,
                    stored_step_deg=round(speed, 4),
                    toe_x_deg=round(pitch[i], 3) if k.endswith("Toes") else "",
                )
            )
    return tracks


def run():
    OUT.mkdir(exist_ok=True)
    cues = rows(STUDY / "rapid.csv")
    relevant = {r["clip"] for r in cues}
    meta = {r["clip"]: r for r in rows(STUDY / "register.csv") if r["clip"] in relevant}
    h.check({r["study"] for r in meta.values()} == {"445"}, "Unexpected input")
    base = ROOT / "astraArt18/fitting/motion445"
    data, doc, arr = h.read(base / "amemori_sumiha.glb")
    h.check(
        digest(base / "amemori_sumiha.glb")
        == read(base / "445.json")["inputs"]["amemori_sumiha.glb"],
        "GLB pin",
    )
    del data
    _, inv, _ = h.rig(doc, arr)
    dense = []
    bank = {
        (r["clip"], r["side"], int(r["frame"])): r
        for r in rows(STUDY / "frames.csv")
        if r["clip"] in relevant
    }
    details = []
    local = []
    summary = []
    for clip, meta_row in meta.items():
        path = ROOT / "motion445/views" / (clip + ".json")
        h.check(digest(path) == meta_row["receipt_sha256"], "Receipt")
        info = read(path)
        frames = info["frames"]
        n = len(frames)
        h.check(
            n == info["n"]
            and info["clip"] == clip
            and info["bare"]
            and all(abs(f["time"] - i / 30) < 1e-5 for i, f in enumerate(frames)),
            "Clock",
        )
        joints = {
            k: np.array([r["joints"][k][:3] for r in frames])
            for k in frames[0]["joints"]
        }
        measured = {
            k: Q.from_quat([r["joints"][k][3:] for r in frames])
            for k in frames[0]["joints"]
        }
        baked = raw(doc, arr, clip, n, dense, inv)
        targeted = [r for r in cues if r["clip"] == clip]
        marks = {(r["side"], int(r["frame"])) for r in targeted}
        motions = {}
        for k in KEYS:
            q = measured[k]
            inc = step(q)
            src = step(baked[k])
            dev = np.rad2deg((q * baked[k].inv()).magnitude())
            net = np.r_[0, np.degrees((q[2:] * q[:-2].inv()).magnitude()), 0]
            rev = turning(q)
            mid = np.zeros(n)
            halfway = Q.from_rotvec(0.5 * (q[2:] * q[:-2].inv()).as_rotvec()) * q[:-2]
            mid[1:-1] = np.degrees((q[1:-1] * halfway.inv()).magnitude())
            motions[k] = inc
            for t in range(n):
                local.append(
                    dict(
                        clip=clip,
                        bone=k,
                        frame=t,
                        step=round(inc[t], 3),
                        stored_step=round(src[t], 3),
                        player_vs_stored=round(dev[t], 3),
                        out_step=round(inc[t + 1], 3) if t + 1 < n else "",
                        turn=round(rev[t], 3) if 0 < t < n - 1 else "",
                        net=round(net[t], 3) if 0 < t < n - 1 else "",
                        midpoint_error=round(mid[t], 3) if 0 < t < n - 1 else "",
                    )
                )
        lateral = unit(joints["LeftShoulder"] - joints["RightShoulder"])
        front = unit(np.cross(lateral, joints["UpperChest"] - joints["Spine"]))
        basis = np.stack([lateral, np.cross(front, lateral), front], axis=2)

        def torso(v):
            return np.einsum("nji,nj->ni", basis, v)

        metrics = {}
        for side in SIDE:
            up, lo, wrist = CHAINS[side][1][1:]
            u = unit(joints[lo] - joints[up])
            v = unit(joints[wrist] - joints[lo])
            elbow = angle(-u, v)
            plane = unit(np.cross(u, v))
            plane_change = delta(torso(plane))
            palm = np.stack(
                [np.fromstring(bank[clip, side, t]["palm"], sep=" ") for t in range(n)]
            )
            along = torso(joints[wrist] - joints[up])
            drift = np.r_[0, np.linalg.norm(np.diff(along, axis=0), axis=1) * 1000]
            metrics[side] = dict(
                elbow=elbow, plane=plane_change, palm=palm, torso=delta(torso(v))
            )
            for t in range(n):
                r = bank[clip, side, t]
                assert abs(delta(v)[t] - float(r["forearm_step_deg"])) < 0.001
                values = {
                    k: float(r[k])
                    for k in (
                        "hand_travel_mm",
                        "forearm_step_deg",
                        "palm_step_deg",
                        "forearm_torso_step_deg",
                        "palm_torso_step_deg",
                        "hip_step_deg",
                        "upper_step_deg",
                        "lower_step_deg",
                        "wrist_step_deg",
                        "roll_deg",
                        "spin_deg",
                        "bend_deg",
                    )
                }
                details.append(
                    dict(
                        clip=clip,
                        side=side,
                        frame=t,
                        rapid=(side, t) in marks,
                        elbow_angle=round(elbow[t], 3),
                        plane_step_torso=round(plane_change[t], 3),
                        wrist_mm_torso=round(drift[t], 3),
                        **values,
                    )
                )
        world_dis = np.ptp(joints["Hips"], axis=0)
        summary.append(
            dict(
                clip=clip,
                count=n,
                targets=len(targeted),
                peak_hip=round(motions["Hips"].max(), 3),
                peak_local_bone=max(motions, key=lambda k: motions[k].max()),
                peak_local_deg=round(max(a.max() for a in motions.values()), 3),
                hip_range_m=world_dis.round(4).tolist(),
                sha=digest(path),
            )
        )
        render(clip, n, marks, joints, basis, metrics, motions)
    report_csv("whole_body.csv", local)
    report_csv("stored_steps.csv", dense)
    report_csv("arms.csv", details)
    report_csv("rapid.csv", [r for r in details if r["rapid"]])
    report_csv("receipt.csv", summary)
    print(
        [
            (r["clip"], r["count"], r["peak_local_bone"], r["peak_local_deg"])
            for r in summary
        ]
    )


def render(clip, n, marks, joints, basis, metrics, motions):
    cols = 5
    W, H = 468, 258
    bg = "#111d2e"
    neutral = "#e2eaf6"
    colors = {"Left": "#61decc", "Right": "#ff9564"}
    marker = "#ffdb74"
    page = Image.new("RGB", (2 * (cols * W + 26), 2 * (119 + H * ((n + 4) // 5))), bg)
    ink = ImageDraw.Draw(page)
    fonts = {
        i: ImageFont.truetype("arialbd.ttf" if i >= 15 else "arial.ttf", i * 2)
        for i in [12, 13, 14, 15, 16, 25]
    }

    def text(x, y, words, size=14, fill=neutral):
        ink.text((round(x * 2), round(y * 2)), words, fill=fill, font=fonts[size])

    text(21, 10, clip + "     /     445 mounted joints     /     30 Hz", 25)
    text(
        21,
        49,
        "Front and side follow hip XZ, retaining height. Third view faces the chest and removes torso rotation. Arrows show palm normals. Hip shows change since the previous frame.",
        16,
    )
    text(21, 78, "LEFT", 15, colors["Left"])
    text(95, 78, "RIGHT", 15, colors["Right"])
    text(176, 78, "635 flagged step", 15, marker)
    text(
        365,
        78,
        "All values in degrees. L / R are chest-relative forearm changes. Floor contact and cloth are outside this diagram.",
        15,
    )
    for t in range(n):
        x = 13 + t % cols * W
        y = 107 + t // cols * H
        targeted = [s for s in SIDE if (s, t) in marks]
        ink.rounded_rectangle(
            (2 * x, 2 * y, 2 * (x + W - 8), 2 * (y + H - 8)),
            radius=12,
            fill="#1b2f48" if targeted else "#17283e",
            outline=marker if targeted else "#344961",
            width=3 if targeted else 1,
        )
        text(x + 10, y + 8, f"F {t:02d}", 16, marker if targeted else neutral)
        text(x + 70, y + 9, f"Hip   {motions['Hips'][t]:.1f}", 14)
        for j, s in enumerate(SIDE):
            text(
                x + 175 + j * 97,
                y + 9,
                f"{s[0]}   {metrics[s]['torso'][t]:.1f}",
                14,
                colors[s],
            )
        text(
            x + 354,
            y + 9,
            "/".join(s[0] for s in targeted) + ("  CHECK" if targeted else ""),
            13,
            marker,
        )
        for view in range(3):
            center = (x + 76 + 154 * view, y + 122)
            text(
                center[0] - 24, y + 226, ["FRONT", "SIDE", "CHEST"][view], 12, "#b6c8da"
            )
            anchor = joints["Hips"][t].copy()
            if view == 2:
                anchor = joints["UpperChest"][t].copy()
            else:
                anchor[1] = 0.71
            scale = 80 if view != 2 else 97

            def proj(pt):
                a = pt - anchor
                if view == 2:
                    a = a @ basis[t]
                return (
                    int((center[0] + (a[0] if view != 1 else -a[2]) * scale) * 2),
                    int((center[1] - a[1] * scale) * 2),
                )

            def line(a, b, color, w):
                ink.line([a, b], fill=color, width=round(2 * w))

            def dot(pt, color, r):
                a, b = pt
                ink.ellipse((a - 2 * r, b - 2 * r, a + 2 * r, b + 2 * r), fill=color)

            def point(k):
                return proj(joints[k][t])

            def chain(seq, color, w):
                for a, b in zip(seq, seq[1:]):
                    line(point(a), point(b), color, w)

            if view == 2:
                line(
                    proj(anchor - [0.55, 0, 0] @ basis[t].T),
                    proj(anchor + [0.55, 0, 0] @ basis[t].T),
                    "#3e5572",
                    1,
                )
            else:
                line(
                    proj(anchor - [0.54, 0.71, 0.54]),
                    proj(anchor + [0.54, -0.71, 0.54]),
                    "#405974",
                    1,
                )
            chain(KEYS[:6], neutral, 3)
            dot(point("Head"), neutral, 6)
            for s in SIDE:
                color = colors[s]
                leg, arm = CHAINS[s]
                if view != 2:
                    chain(["Hips"] + leg, color, 3)
                chain(["UpperChest"] + arm, color, 3)
                for k in arm[1:]:
                    dot(point(k), color, 2.7)
                if view != 2:
                    for k in leg[:3]:
                        dot(point(k), color, 2.7)
                for digit in h.DIGITS:
                    chain(
                        [s + "Hand"] + [s + digit + link for link in h.LINKS],
                        color,
                        1.1,
                    )
                a = point(s + "Hand")
                dest = proj(joints[s + "Hand"][t] + metrics[s]["palm"][t] * 0.122)
                line(a, dest, "#f0d6ff", 1.25)
                dot(dest, "#f0d6ff", 1.7)
                if s in targeted:
                    ink.ellipse(
                        (a[0] - 11, a[1] - 11, a[0] + 11, a[1] + 11),
                        outline=marker,
                        width=2,
                    )
    page.resize((page.width // 2, page.height // 2), Image.Resampling.LANCZOS).save(
        OUT / (clip + ".png")
    )


if __name__ == "__main__":
    run()
