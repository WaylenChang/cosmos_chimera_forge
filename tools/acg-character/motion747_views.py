"""Seven views of the socket pair, shoulder area, full silhouette and recovery."""

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial.transform import Rotation as R
from motion462_verify import pose, skin_mesh, fk
from motion432_fist import tile_view
from motion747_check import data, OUT, prop, unit


def render():
    doc, arr, q = data()
    m, d = fk(doc, arr, q)
    mesh = skin_mesh(doc, arr)
    V, C, F = prop.geometry()
    C = np.sqrt(C) * 255
    keys = [0, 8, 14, 16, 17, 19, 21, 26, 33]
    image = Image.new("RGB", (336 * len(keys), 196 * 7))
    for column, k in enumerate(keys):
        i = k * 4
        x, n, c, f = pose(q, d, mesh, i)
        o = q["origin"][i]
        M = q["rotation"][i]
        v = (V @ M.T + o)[F]
        normal = unit(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]))
        points = np.vstack([x, v.reshape(-1, 3)])
        normals = np.vstack([n, np.repeat(normal, 3, axis=0)])
        colors = np.vstack([c, C[F].reshape(-1, 3)])
        faces = np.ascontiguousarray(
            np.vstack([f, len(x) + np.arange(F.size).reshape(-1, 3)]), dtype=np.int32
        )
        opts = [
            (9, [0, 0.84, 0.1], 3.20),
            (-75, [0, 0.84, 0.15], 3.2),
            (167, [0, 1.16, 0.08], 1.76),
            (-72, o + M @ prop.PAD, 0.70),
            (-60, o + M @ prop.seat(-1), 0.38),
            (57, o + M @ prop.seat(1), 0.38),
            (96, o + M @ np.array([0, 0.121, 0.05]), 1.03),
        ]
        for row, (yaw, anchor, width) in enumerate(opts):
            axis = R.from_euler("y", yaw, degrees=True).as_matrix()
            tile = tile_view(
                (points - anchor) * (0.185 / width),
                normals,
                (None, faces, colors),
                axis[:, 0],
                axis[:, 2],
                np.zeros(3),
            )
            ImageDraw.Draw(tile).text((4, 4), "f" + str(k), fill="white")
            image.paste(tile, (336 * column, 196 * row))
    image.save(OUT / "screen.jpg", quality=94)


if __name__ == "__main__":
    render()
