"""Render a rear, a profile, a high view and two hand views against the calibrated shaft."""

import numpy as np
from PIL import Image, ImageDraw
from motion783_sweep import K, BODY, OUT, read, SRC, prop
from motion434_screen import skin_mesh, fk
from motion570_check import pose
import motion430_skin as sk


def run():
    _, d, a = read(SRC / "amemori_sumiha.glb")
    data = skin_mesh(d, a)
    q = dict(np.load(BODY / f"{K}_117.npz"))
    m, dm = fk(d, a, q)
    frames = [0, 4, 7, 10, 12, 14, 16, 18, 21, 24, 27, 29]
    draw = sk.renderer()
    sk.W = sk.H = 232
    sheet = Image.new("RGB", (len(frames) * sk.W, sk.H * 5))
    pts, col, faces = prop.geometry(K)
    t, u, w = pts[faces].transpose(1, 0, 2)
    normals = np.zeros_like(pts)
    np.add.at(normals, faces, np.cross(u - t, w - t)[:, None, :])
    normals = sk.unit(normals)
    for j, f in enumerate(frames):
        i = 4 * f
        V, N, C, F = pose(q, dm, data, i)
        M, o = q["rotation"][i], q["origin"][i]
        x, n, c, idx = (
            np.vstack((V, pts @ M.T + o)),
            np.vstack((N, normals @ M.T)),
            np.vstack((C, 255 * col)),
            np.ascontiguousarray(np.vstack((F, len(V) + faces)), np.int32),
        )
        views = [
            ([-1, 0, 0], [0, 0.18, -1], [0, 0.96, 0.36], 2.32),
            ([0, 0, 1], [-1, 0.14, 0], [0, 0.96, 0.41], 2.32),
            ([-1, 0, 0], [0, 1, -0.01], [0, 1, 0.41], 2.32),
        ]
        for side, s in [("Right", -1), ("Left", 1)]:
            center = o + s * prop.LEFT * M[:, 1]
            hand = dm[side + "Hand"][i, :3, :3]
            views.append((M[:, 1], hand @ np.array([0, 0.86, 0.6]), center, 0.246))
        for r, view in enumerate(views):
            inds = idx
            if r >= 3:
                region = np.linalg.norm(x - view[2], axis=1) < 0.139
                region[len(V) :] = True
                inds = idx[region[idx].any(1)]
            tile = sk.tile(draw, x, n, (None, inds, c), *view)
            ImageDraw.Draw(tile).text((4, 4), str(f), fill="white")
            sheet.paste(tile, (j * sk.W, r * sk.H))
    sheet.save(OUT / "poses.jpg", quality=95)


if __name__ == "__main__":
    run()
