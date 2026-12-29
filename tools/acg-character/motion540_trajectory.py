"""Plot the observed 540 socket path and axial attitude independently of the body closeups."""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from motion540_body import THROW, CATCH, OUT, CENTER
from motion540_prop import geometry


def draw_path():
    throw, catch = [
        dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        for clip, n in [(THROW, 93), (CATCH, 69)]
    ]

    def path(k):
        return np.concatenate([throw[k], catch[k][1:]])

    r = path("rotation")
    o = path("origin")
    center = o + r @ CENTER
    x = geometry()["boomerang"][0]
    wing = x[:432][x[:432, 1].argmax()]
    other = x[:432][x[:432, 1].argmin()]
    canvas = Image.new("RGB", (1350, 850), "#F4F6FA")
    ink = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("arial.ttf", 17)
    bold = ImageFont.truetype("arialbd.ttf", 21)
    ink.text(
        (30, 20),
        "540   |   Return path in actor coordinates",
        fill="#162940",
        font=bold,
    )
    ink.text(
        (30, 54),
        "Dark blue   outgoing     /     Green   incoming     /     Amber   crescent wings every 1/30 s     /     Grey   held",
        fill="#2e495e",
        font=font,
    )
    for row, axis in enumerate((0, 1)):
        y0 = 100 + row * 365
        ink.rectangle((26, y0, 1324, y0 + 337), fill="white")
        ink.text(
            (42, y0 + 15),
            ["Top view  /  +X up, +Z right", "Profile  /  +Y up, +Z right"][row],
            fill="#172e45",
            font=bold,
        )

        def uv(p):
            return (140 + p[2] * 420, y0 + 185 - (p[axis] - [0.02, 1.265][row]) * 200)

        def line(a, b, color, w=2):
            ink.line([uv(a), uv(b)], fill=color, width=w)

        for i in range(6):
            px = 140 + i * 210
            ink.line((px, y0 + 58, px, y0 + 303), fill="#dbe4ef")
            ink.text((px - 18, y0 + 307), str(i / 2) + " m", fill="#5b718c", font=font)
        for i in range(40, 117, 4):
            a = o[i] + r[i] @ wing
            b = o[i] + r[i] @ other
            line(a, b, "#e9ab59")
            line(o[i], o[i] + r[i] @ CENTER, "#e9ab59")
        for i in range(len(center) - 1):
            line(
                center[i],
                center[i + 1],
                "#a7b3c3"
                if i < 40 or i >= 116
                else ("#194983" if i < 79 else "#148772"),
                3,
            )
        for i, label, px, py in [
            (40, "Release", -72, 9),
            (65, "Aim", -33, 22),
            (79, "Turn", 20, 14),
            (92, "Clip join", -74, -39),
            (116, "Catch", 10, 20),
        ]:
            a, b = uv(center[i])
            ink.ellipse((a - 5, b - 5, a + 5, b + 5), fill="#0e2336")
            ink.line((a, b, a + px + 13, b + py + 8), fill="#7A8895", width=1)
            ink.rounded_rectangle(
                (
                    a + px - 3,
                    b + py - 1,
                    a + px + ink.textlength(label, font=font) + 4,
                    b + py + 21,
                ),
                3,
                fill="white",
            )
            ink.text((a + px, b + py), label, font=font, fill="#22394b")
    canvas.save(OUT / "flight.png")


if __name__ == "__main__":
    draw_path()
