"""Render paired front/profile diagnostics on the complete color-coded fitted skin."""

from motion808_dual import m, load, OUT, SOURCE, HANDS, read, np, fk
from motion807_dual_check import skin_mesh, linear, parts
import motion430_skin as sk
from PIL import Image, ImageDraw


def views():
    doc, a = load()
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    skin = linear(names, x, j, w)
    palette = np.tile([142, 156, 182], (len(names), 1))
    for i, n in enumerate(names):
        for side, color in (("Right", [239, 160, 103]), ("Left", [70, 204, 226])):
            if n.startswith(side) and not n.endswith(("Leg", "Toes", "Foot")):
                palette[i] = color
    color = palette[j[np.arange(len(w)), w.argmax(1)]]
    tools = read(SOURCE / "parts.json")
    assert (
        sk.OUT / ("raster_" + sk.sha256(sk.C.encode()).hexdigest()[:12] + ".dll")
    ).is_file()
    draw = sk.renderer()
    sk.W = sk.H = 209
    for clip, head, keys in (
        ("chr_atk_dash_r", "sword", [27, 30, 31, 32, 34, 36, 41, 44, 45, 47, 50]),
        (
            "chr_atk_melee_front_l_short",
            "twin",
            [11, 15, 16, 17, 19, 22, 27, 29, 30, 32, 35],
        ),
        (
            "chr_atk_melee_sweep_r",
            "sword",
            [11, 15, 16, 19, 28, 29, 32, 42, 43, 44, 48],
        ),
    ):
        sheet = Image.new("RGB", (len(keys) * sk.W, 4 * sk.H))
        u, _ = parts.joint(tools[head]["left"])
        triangles = np.ascontiguousarray(
            np.vstack((faces, len(x) + np.arange(len(u) * 2).reshape(-1, 3))), np.int32
        )
        shades = np.vstack(
            [
                color,
                np.tile([255, 227, 171], (len(u), 1)),
                np.tile([161, 251, 255], (len(u), 1)),
            ]
        )
        for row, (folder, version) in enumerate(((SOURCE, "807B"), (OUT, "808"))):
            file = folder / (clip + ".npz")
            assert m.digest(file) == next(
                r["source"] for r in read(folder / "trial.json") if r["clip"] == clip
            )
            q = dict(np.load(file))
            _, delta = fk(doc, a, q)
            for col, t in enumerate(keys):
                i = t * 4
                pts = skin @ np.stack([delta[n][i, :3].T for n in names]).reshape(-1, 3)
                vertices = np.vstack(
                    [pts]
                    + [
                        u @ q[p + "rotation"][i].T + q[p + "origin"][i]
                        for p, _ in HANDS
                    ]
                )
                r, s, z = vertices[triangles].transpose(1, 0, 2)
                normals = sk.unit(
                    np.stack(
                        [
                            np.bincount(
                                triangles.ravel(),
                                np.repeat(axis, 3),
                                minlength=len(vertices),
                            )
                            for axis in np.cross(s - r, z - r).T
                        ],
                        axis=1,
                    )
                )
                for j, (across, front) in enumerate(
                    (([1, 0, 0], [0, 0.12, 1]), ([0, 0, -1], [1, 0.12, 0]))
                ):
                    center = [0, 0.88, q["hip"][i, 2] + 0.28]
                    tile = sk.tile(
                        draw,
                        vertices,
                        normals,
                        (None, triangles, shades),
                        across,
                        front,
                        center,
                        2.8,
                    )
                    ImageDraw.Draw(tile).text((4, 4), f"{version}  {t}", fill="white")
                    sheet.paste(tile, (col * sk.W, (2 * j + row) * sk.H))
        sheet.save(OUT / (clip + ".jpg"), quality=95)


if __name__ == "__main__":
    views()
