"""Review final front-left and dash-left high-twist windows on fitted 428 skin."""

from motion731_body import OUT, read, SRC, geometry, fk
from motion607_check import pose, render, skin_mesh
import motion430_skin as sk
from PIL import Image
import numpy as np


def run():
    _, d, a = read(SRC)
    data = skin_mesh(d, a)
    raster = sk.renderer()
    sk.W = sk.H = 192
    output = Image.new("RGB", (8 * sk.W, 4 * sk.H))
    for j, (clip, n) in enumerate(
        [("chr_atk_melee_front_l", 85), ("chr_atk_dash_l", 93)]
    ):
        q = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        m, delta = fk(d, a, q)
        mats = {
            s.lower(): m[s + "Hand"] @ q[p + "mount"]
            for s, p in [("Left", "left_"), ("Right", "")]
        }
        sheet = Image.new("RGB", (4 * sk.W, 8 * sk.H))
        for col, k in enumerate([5, 6, 7, 8]):
            i = k * 4
            render(
                raster, (clip, i), pose(q, delta, data, i), col, mats, geometry(), sheet
            )
        for row, src in enumerate((0, 1, 6, 7)):
            output.paste(
                sheet.crop((0, src * sk.H, 4 * sk.W, (src + 1) * sk.H)),
                (j * 4 * sk.W, row * sk.H),
            )
    output.save(OUT / "focus.jpg", quality=95)


if __name__ == "__main__":
    run()
