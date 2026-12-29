from motion608_check import TYPES, load, prop, OUT, h, np
from PIL import Image, ImageDraw
import motion430_skin as sk


def view(mode, letter):
    n, k, lock = TYPES[mode]
    d, w, skin, f, labels, q, worlds = load(mode, letter)
    name = mode + "_" + letter
    active = "Left" if letter == "l" else "Right"
    draw = sk.renderer()
    sk.W = sk.H = 174
    keys = sorted(set([0, 3, 6, k - 3, k, k + 1, k + 3, lock, n - 1]))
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
    vs, c, tri = prop.geometry()["wand"]
    ix = np.ascontiguousarray(
        np.vstack([f, tri + len(body), tri + len(body) + len(vs)]), dtype=np.int32
    )
    rgb = np.vstack([colors, np.sqrt(c), np.sqrt(c)]) * 255
    for col, key in enumerate(keys):
        i = round(key * 16)
        x = np.vstack(
            [skin(i)]
            + [vs @ worlds[s][i, :3, :3].T + worlds[s][i, :3, 3] for s in h.SIDES]
        )
        a, b, y = x[ix].transpose(1, 0, 2)
        normals = sk.unit(
            np.column_stack(
                [
                    np.bincount(ix.ravel(), weights=np.repeat(g, 3), minlength=len(x))
                    for g in np.cross(b - a, y - a).T
                ]
            )
        )
        center = worlds[active][i, :3, 3]
        focus = 0.5 * center + 0.5 * w[active + "LowerArm"][i, :3, 3]
        target = [0, 0.90, 0.14]
        shots = [
            ([1, 0, 0], [0.10, 0.06, 1], target, 2.13),
            ([0, 0, 1], [-1, 0.13, 0.02], target, 2.13),
            ([-1, 0, 0], [0.1, 0.08, -1], target, 2.13),
            ([0, 0, 1], [-1, 0.13, 0.02], focus, 0.86),
            ([0, 0, 1], [-1, 0.09, 0.18], center, 0.282),
            ([1, 0, 0], [0.45, 0.14, 1], center, 0.282),
            ([1, 0, 0], [0.06, 1, 0.1], center, 0.30),
        ]
        for row, (right, z, p, width) in enumerate(shots):
            tile = sk.tile(draw, x, normals, (None, ix, rgb), right, z, p, width)
            ImageDraw.Draw(tile).text((6, 5), f"f{key:g}", fill="white")
            sheet.paste(tile, (col * sk.W, row * sk.H))
    sheet.save(OUT.parent / (name + ".jpg"), quality=93)
    print(name, flush=True)


if __name__ == "__main__":
    for mode in TYPES:
        for letter in "rl":
            view(mode, letter)
