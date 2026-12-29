"""Plot actual 698 and candidate world paths in a common frame, with native-key gap traces."""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from motion702_body import OUT, cases


def run():
    w, h = 1340, 268
    page = Image.new("RGB", (w, h * len(cases) + 58), "#101e30")
    d = ImageDraw.Draw(page)
    title = ImageFont.truetype("segoeuib.ttf", 20)
    text = ImageFont.truetype("segoeui.ttf", 16)
    original = "#fbb26c"
    candidate = "#62ebc8"
    guide = "#3f536b"
    d.text((20, 12), "702   /   698 and B, world-space check", font=title, fill="white")
    d.text((464, 16), "698 hips / minimum gap", font=text, fill=original)
    d.text((680, 16), "B hips / minimum gap", font=text, fill=candidate)
    d.text(
        (942, 16), "XZ paths share scale.  Each tick is 1 m.", font=text, fill="white"
    )
    for j, clip in enumerate(cases):
        y = 58 + j * h
        allrows = np.genfromtxt(
            OUT / (clip + "_support.csv"),
            delimiter=",",
            dtype=",".join(["U3"] + ["f8"] * 21),
            encoding="utf-8",
            names=True,
        )
        d.line([18, y, w - 20, y], fill=guide)
        d.text((22, y + 12), clip, font=title, fill="white")
        src = allrows[allrows["version"] == "698"]
        mid = np.array([(src[z][0] + src[z][-1]) / 2 for z in ("root_x", "root_z")])

        def plot(seq):
            return np.array([158, y + 146]) + (seq - mid) * [54, -54]

        for xx in range(-5, 6):
            for zz in range(-5, 6):
                a, b = plot(np.array([xx, zz]))
                if 22 < a < 295 and y + 48 < b < y + h - 9:
                    d.ellipse((a - 1, b - 1, a + 1, b + 1), fill=guide)
        d.text((330, y + 16), "X left  /  Z forward", font=text, fill="white")
        d.text((330, y + 48), "Root, unchanged", font=text, fill="#a8b9cd")
        d.text(
            (330, y + 77), f"X {src['root_x'][-1]:+.3f} m", font=text, fill="#a8b9cd"
        )
        d.text(
            (330, y + 103), f"Z {src['root_z'][-1]:+.3f} m", font=text, fill="#a8b9cd"
        )
        lo, hi = (36, 64) if len(src) == 81 else (20, 48)

        def xy(k, mm):
            return (560 + 720 * (k - lo) / (hi - lo), y + 222 - mm * 1.55)

        d.text(
            (560, y + 14),
            "Minimum distance to floor in mm, sampled at 120 Hz",
            font=text,
            fill="white",
        )
        for g in [0, 10, 50, 100]:
            p = xy(lo, g)
            d.line([p, xy(hi, g)], fill=guide)
            if g:
                d.text((515, p[1] - 10), str(g), fill="#a8b9cd", font=text)
        for k in range(lo, hi + 1, 4):
            a, b = xy(k, 0)
            d.text((a - 12, b + 4), str(k), font=text, fill="#a8b9cd")
        for ver, col in [("698", original), ("B", candidate)]:
            arr = allrows[allrows["version"] == ver]
            path = plot(np.column_stack([arr["hip_x"], arr["hip_z"]]))
            d.line([tuple(p) for p in path], fill=col, width=2)
            d.line(
                [xy(k, arr["gap_mm"][k]) for k in range(lo, hi + 1)], fill=col, width=3
            )
            off = np.hypot(arr["hip_x"] - arr["root_x"], arr["hip_z"] - arr["root_z"])
            if ver == "B":
                d.text((330, y + 158), "Peak hip offset", font=text, fill=col)
                d.text(
                    (330, y + 183), f"{1000 * off.max():.0f} mm", font=title, fill=col
                )
                for k, n in [(0, "Start"), (-1, "End")]:
                    a, b = path[k]
                    d.ellipse((a - 3, b - 3, a + 3, b + 3), fill="white")
                    d.text(
                        (a + 6, b - 23 if a < 120 else b - 8),
                        n,
                        font=text,
                        fill="white",
                    )
    page.save(OUT / "world.png")


if __name__ == "__main__":
    run()
