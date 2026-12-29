"""Side, front and actual two-palm close-ups of the transition studies."""

from PIL import Image, ImageDraw
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion711_check import tile_view, pose
from motion434_screen import skin_mesh
from motion728_build import OUT, IDLE, K, BLOCK, sample, setup, fk, unit, prop
from motion728_check import load


def run():
    ctx = setup()
    mesh = skin_mesh(*ctx[:2])
    op, oc, idx = prop.geometry()

    def render(sheet, row, col, q, d, i, label, detail):
        v, n, c, f = pose(q, d, mesh, i)
        o, M = q["origin"][i], q["rotation"][i]
        p = op @ M.T + o
        a, b, g = p[idx].transpose(1, 0, 2)
        nn = unit(np.cross(b - a, g - a))
        V = np.vstack([v, p])
        N = np.vstack([n, np.repeat(nn, 3, axis=0)])
        C = np.vstack([c, (oc.clip(0, 1) ** 0.4545) * 255])
        indices = np.ascontiguousarray(np.vstack([f, idx + len(v)]), dtype=np.int32)
        opts = [
            (8, [0, 0.84, q["hip"][i, 2] + 0.15], 3.31),
            (-79, [0, 0.92, q["hip"][i, 2] + 0.40], 3.18),
            (-65, o - 0.201 * M[:, 1], 0.39),
            (68, o + 0.145 * M[:, 1], 0.39),
        ]
        for j, (yaw, anchor, width) in enumerate(opts if detail else opts[:2]):
            axis = R.from_euler("y", yaw, degrees=True).as_matrix()
            if j >= 2:
                axis = M @ axis
            tile = tile_view(
                (V - anchor) * (0.185 / width),
                N,
                (None, indices, C),
                axis[:, 0],
                axis[:, 2],
                np.zeros(3),
            )
            ImageDraw.Draw(tile).text(
                (4, 3),
                label + " " + ("front", "profile", "right", "left")[j],
                fill="white",
            )
            if detail:
                sheet.paste(tile, (336 * j, 196 * row))
            else:
                sheet.paste(tile.resize((218, 127)), (218 * (2 * col + j), 127 * row))

    transitions = Image.new("RGB", (218 * 6, 127 * 10))
    for row, k in enumerate(K):
        for j, suffix in enumerate(("_in", "_out")):
            q = load(ctx, k + suffix)
            _, d = fk(*ctx[:2], q)
            for col, i in enumerate([0, len(q["time"]) // 2, -1]):
                render(
                    transitions,
                    2 * row + j,
                    col,
                    q,
                    d,
                    i,
                    k.rsplit("_", 1)[1] + suffix,
                    False,
                )
    transitions.save(OUT / "transitions.jpg", quality=94)
    detail = Image.new("RGB", (336 * 4, 196 * 6))
    for row, (k, legacy, i) in enumerate(
        [
            (IDLE, True, 0),
            (IDLE, False, 0),
            (K[0] + "_in", False, 16),
            (BLOCK + "_in", False, 26),
            (BLOCK, False, 48),
            (BLOCK, True, 48),
        ]
    ):
        q = sample(ctx, k) if legacy else load(ctx, k)
        _, d = fk(*ctx[:2], q)
        render(detail, row, 0, q, d, i, ("723" if legacy else "728") + " " + k, True)
    detail.save(OUT / "palms.jpg", quality=94)


if __name__ == "__main__":
    run()
