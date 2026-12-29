from motion614_check import CLIPS, load, prop, OUT, h, np
from PIL import Image, ImageDraw
import motion430_skin as sk


def view(name):
    n, k = CLIPS[name]
    d, w, skin, f, labels, q, xyz, rot = load(name)
    draw = sk.renderer()
    sk.W = sk.H = 174
    keys = sorted(
        set(
            [
                0,
                3,
                6,
                k - 6,
                k - 4,
                k - 2,
                k - 1,
                k,
                k + 0.5,
                k + 1,
                k + 2,
                k + 5,
                n - 1,
            ]
        )
    )
    sheet = Image.new("RGB", (len(keys) * sk.W, 7 * sk.H))
    body = skin(0)
    colors = np.tile([0.82, 0.87, 0.92], (len(body), 1))
    for s, hue in zip(h.SIDES, [[0.36, 0.81, 0.95], [1, 0.62, 0.41]]):
        colors[
            np.unique(
                f[
                    np.isin(
                        labels,
                        [s + "Hand"] + [s + a + b for a in h.DIGITS for b in h.LINKS],
                    )
                ]
            )
        ] = hue
    vs, c, tri = prop.geometry()["staff"]
    ix = np.ascontiguousarray(np.vstack([f, tri + len(body)]), dtype=np.int32)
    rgb = np.vstack([colors, np.sqrt(c)]) * 255
    for col, key in enumerate(keys):
        i = round(key * 16)
        v = vs
        x = np.vstack([skin(i), v @ rot[i].T + xyz[i]])
        a, b, y = x[ix].transpose(1, 0, 2)
        normals = sk.unit(
            np.column_stack(
                [
                    np.bincount(ix.ravel(), weights=np.repeat(g, 3), minlength=len(x))
                    for g in np.cross(b - a, y - a).T
                ]
            )
        )
        center = xyz[i] + rot[i, :, 1] * 0.17
        focus = center
        target = [0, 1.125, 0.14]
        shots = [
            ([1, 0, 0], [0.10, 0.06, 1], target, 2.46),
            ([0, 0, 1], [-1, 0.13, 0.02], target, 2.46),
            ([-1, 0, 0], [0.1, 0.08, -1], target, 2.46),
            ([0, 0, 1], [-1, 0.13, 0.02], focus, 0.86),
            ([0, 0, 1], [-1, 0.09, 0.18], center, 0.47),
            ([1, 0, 0], [0.45, 0.14, 1], center, 0.47),
            ([1, 0, 0], [0.06, 1, 0.1], center, 0.47),
        ]
        for row, (right, z, p, width) in enumerate(shots):
            tile = sk.tile(draw, x, normals, (None, ix, rgb), right, z, p, width)
            ImageDraw.Draw(tile).text((6, 5), f"f{key:g}", fill="white")
            sheet.paste(tile, (col * sk.W, row * sk.H))
    sheet.save(OUT.parent / (name + ".jpg"), quality=93)
    print(name, flush=True)


if __name__ == "__main__":
    for name in CLIPS:
        view(name)
