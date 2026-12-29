"""Opposing views of the held sword and shield, in the frame of each grip."""

import numpy as np
from PIL import Image, ImageDraw
from motion578_check import sk, read, SRC, skin_mesh, pose, fk, geometry, P, S, OUT


def run():
    _, doc, arr = read(SRC)
    data = skin_mesh(doc, arr)
    draw = sk.renderer()
    sk.W = sk.H = 212
    meshes = geometry()
    sheet = Image.new("RGB", (sk.W * 6, sk.H * 4))
    for row, (clip, n, i) in enumerate(
        [(P, 117, 0), (P, 117, 48), (S, 101, 48), (S, 101, 62)]
    ):
        q = dict(np.load(OUT / "body" / (clip + f"_{n}.npz")))
        m, d = fk(doc, arr, q)
        v, nrm, col, f = pose(q, d, data, i)
        for idx, (name, side, prefix) in enumerate(
            [("sword", "Right", ""), ("shield", "Left", "left_")]
        ):
            if clip == P:
                name = "spear"
                grip = np.eye(4)
                grip[:3, :3] = q["rotation"][i]
                grip[:3, 3] = (
                    q["origin"][i] + (0.16 if side == "Left" else -0.16) * grip[:3, 1]
                )
            else:
                grip = m[side + "Hand"][i] @ q[prefix + "mount"]
            x = (v - grip[:3, 3]) @ grip[:3, :3]
            nx = nrm @ grip[:3, :3]
            ix = f[(np.linalg.norm(x[f], axis=2) < 0.116).any(axis=1)]
            tool, c, t = meshes[name]
            if clip == P:
                tool = tool - np.array([0.0, 0.16 if side == "Left" else -0.16, 0.0])
            normals = np.zeros_like(tool)
            a, b, e = tool[t].transpose(1, 0, 2)
            np.add.at(normals, t, np.cross(b - a, e - a)[:, None, :])
            for k, (hor, eye) in enumerate(
                [
                    ([0, 0, -1], [1, 0.18, -0.12]),
                    ([0, 0, 1], [-1, 0.18, -0.12]),
                    ([-1, 0, 0], [0, 0.68, -1]),
                ]
            ):
                tri = np.ascontiguousarray(np.vstack((ix, t + len(x))), np.int32)
                pic = sk.tile(
                    draw,
                    np.vstack([x, tool]),
                    np.vstack([nx, sk.unit(normals)]),
                    (None, tri, np.vstack([col, c * 255])),
                    hor,
                    eye,
                    [0, 0, 0],
                    0.157,
                )
                if not k:
                    ImageDraw.Draw(pic).text(
                        (5, 5), f"{clip.split('_')[-1]} {i / 4:g} {side}", fill="white"
                    )
                sheet.paste(pic, ((idx * 3 + k) * sk.W, row * sk.H))
    sheet.save(OUT / "grips.jpg", quality=96)


if __name__ == "__main__":
    run()
