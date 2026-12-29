"""Show only the annotated observations. Never reconstruct a character or fill gaps."""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming/motion550"


def draw():
    d = json.loads((BASE / "landmarks.json").read_bytes())
    keys = {
        "spark": [0, 1, 2, 3, 6],
        "settle": [62, 65, 70, 77, 82],
        "freeze": [0, 26, 29, 33, 62],
        "crescent": [75, 89, 95, 101, 111],
        "cannon": [45, 72, 76, 84, 124],
        "lift": [94, 103, 108, 120, 131],
        "beam": [38, 98, 133, 151, 187],
        "flame": [0, 48, 72, 121, 169],
        "ready": [0, 18, 32, 54, 79],
        "ready_turn": [84, 94, 102, 109, 118],
    }
    branches = {r["phase"]: r for phases in d["events"].values() for r in phases}
    assert set(keys) == set(branches)
    assert sum(len(v["observations"]) for v in branches.values()) == 102
    font = ImageFont.truetype("arial.ttf", 15)
    big = ImageFont.truetype("arialbd.ttf", 17)
    canvas = Image.new("RGB", (1400, 105 + 205 * len(keys)), "#F1F6FA")
    ink = ImageDraw.Draw(canvas)
    ink.text((18, 13), "550  /  Screen observations", font=big, fill="#153657")
    ink.text(
        (18, 39),
        "Blue   head, torso and visible joints       Orange   grip or shaft       Purple   spell center       Green   target",
        font=font,
        fill="#153657",
    )
    ink.text(
        (18, 62),
        "Crops are fixed within a row. Missing anatomy stays blank. B supports a visible phase. C gives partial geometry or a related action only.",
        font=font,
        fill="#153657",
    )
    for i, (label, subset) in enumerate(keys.items()):
        ref = branches[label]
        x, y, w, h = ref["native_crop_xywh"]
        observations = {f["frame"]: f for f in ref["observations"]}
        top = 95 + i * 205
        ink.text((15, top + 20), ref["grade"] + "  " + label, font=big, fill="#153657")
        ink.text(
            (15, top + 46),
            str(len(observations)) + " sampled",
            font=font,
            fill="#617287",
        )
        ink.text(
            (15, top + 67), f"+/- {ref['uncertainty_px']} px", font=font, fill="#617287"
        )
        for j, key in enumerate(subset):
            f = observations[key]
            left = 166 + j * 246
            scale = min(228 / w, 159 / h)
            ink.rectangle((left, top, left + 239, top + 196), fill="white")
            ink.text(
                (left + 8, top + 6),
                f"{key}   |   {f['seconds']:.3f} s",
                font=font,
                fill="#153657",
            )

            def pixel(pt):
                return (
                    int(left + 120 + (pt[0] - x - 0.5 * w) * scale),
                    int(top + 111 + (pt[1] - y - 0.5 * h) * scale),
                )

            P = {k: pixel(m["xy"]) for k, m in f["points"].items()}
            for side in ("left", "right", "near", "far"):
                for a, b in [
                    ("head", "upper_center"),
                    ("upper_center", "pelvis"),
                    ("upper_center", side + "_shoulder"),
                    (side + "_shoulder", side + "_elbow"),
                    (side + "_elbow", side + "_wrist"),
                    ("pelvis", side + "_knee"),
                    (side + "_knee", side + "_ankle"),
                ]:
                    if a in P and b in P:
                        ink.line((P[a], P[b]), fill="#6496C2", width=2)
            for a, b in [
                ("grip_area", "tool_end"),
                ("grip_area", "butt"),
                ("mouth", "grip_area"),
            ]:
                if a in P and b in P:
                    ink.line((P[a], P[b]), fill="#DB731B", width=2)
            for k, (u, v) in P.items():
                c = (
                    "#168467"
                    if k == "target"
                    else "#8C43B3"
                    if k == "projectile"
                    else "#DB731B"
                    if k in ("grip_area", "tool_end", "butt", "mouth")
                    else "#235483"
                )
                r = 5 if k in ("head", "projectile", "target") else 3
                ink.ellipse((u - r, v - r, u + r, v + r), fill=c)
    canvas.save(BASE / "projection.png")


if __name__ == "__main__":
    draw()
