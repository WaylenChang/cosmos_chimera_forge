"""Render paired front/profile diagnostics on the complete color-coded fitted skin."""

from motion809_dual import m, load, OUT, SOURCE, HANDS, read, np, fk
from motion807_dual_check import skin_mesh, linear, parts
import motion430_skin as sk
from motion809_size import resize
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
        ("chr_adv_dual_roll", "sword", [10, 15, 24, 28, 30, 32, 34, 36, 39, 43]),
        ("chr_atk_dash_r", "sword", [20, 25, 29, 31, 32, 34, 38, 43, 45, 49]),
        ("chr_atk_dual_spin", "sword", [17, 24, 29, 32, 34, 37, 40, 41, 43, 49]),
        ("chr_atk_dual_cross", "sword", [5, 10, 15, 17, 18, 19, 20, 22, 25, 31]),
        ("chr_atk_dual_flurry", "sword", [9, 14, 17, 20, 21, 23, 25, 27, 29, 33]),
        ("chr_atk_dual_flurry", "sword", [34, 36, 37, 38, 39, 40, 42, 43, 45, 48]),
        ("chr_atk_dual_jump", "sword", [31, 34, 38, 40, 42, 43, 45, 47, 50, 53]),
        ("chr_atk_dual_roll", "sword", [6, 11, 15, 18, 25, 32, 37, 40, 46, 52]),
        ("chr_def_dual_block", "sword", [0, 5, 8, 10, 11, 12, 14, 17, 22, 32]),
    ):
        sheet = Image.new("RGB", (len(keys) * sk.W, 2 * sk.H))
        u, _ = parts.joint(tools[head]["left"])
        u = resize(613, "left", u)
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
        for row, (folder, version) in enumerate(((OUT, "809"),)):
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
                    center = [0, q["hip"][i, 1] + 0.16, q["hip"][i, 2] + 0.12]
                    tile = sk.tile(
                        draw,
                        vertices,
                        normals,
                        (None, triangles, shades),
                        across,
                        front,
                        center,
                        4.1,
                    )
                    ImageDraw.Draw(tile).text((4, 4), f"{version}  {t}", fill="white")
                    sheet.paste(tile, (col * sk.W, (j + row) * sk.H))
        sheet.save(OUT / (clip + str(keys[0]) + ".jpg"), quality=95)


if __name__ == "__main__":
    views()
