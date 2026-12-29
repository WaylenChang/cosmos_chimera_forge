"""Matched horizontal profile crops of the original and compensated rolls."""

from motion666_roll import P, OUT, cases, h, prepare, contacts, points
import numpy as np
import motion430_skin as sk
from PIL import Image, ImageDraw
from hashlib import sha256


def run():
    cache = (
        sk.ART / "motion430/skin" / ("raster_" + sha256(sk.C.encode()).hexdigest()[:12])
    )
    assert all(cache.with_suffix(s).exists() for s in (".c", ".dll"))
    draw = sk.renderer()
    sk.H = sk.W = 210
    _, doc, arr = h.read(P)
    mesh = contacts(doc, arr)
    names, x, c, f, j, w, groups = mesh
    color = c.copy()
    color[groups["Head"]] = [240, 215, 148]
    for s, rgb in zip(h.SIDES, ([72, 223, 194], [251, 162, 102])):
        for k in ("Hand", "Fingers", "Sole"):
            color[groups[s + k]] = rgb
    ix = np.ascontiguousarray(f, dtype=np.int32)
    for clip in cases:
        t, q, m, y, inv = prepare(doc, arr, clip)
        path = OUT / (clip + ".npz")
        fixed = np.load(path)
        assert np.array_equal(fixed["time"], t)
        shift = fixed["hip"] - q["Hips", "translation"]
        assert np.max(abs(shift[:, [0, 2]])) == 0.0
        skin, _ = points(m, inv, mesh)
        columns = (
            [18, 28, 30, 36, 44, 48, 51, 56, 74]
            if clip == "chr_roll_dodge"
            else [
                12,
                17,
                18,
                20,
                27,
                32,
                34,
                39,
                64 if clip == "chr_crouch_roll" else 67,
            ]
        )
        sheet = Image.new("RGB", (len(columns) * sk.W, 4 * sk.H))
        for col, i in enumerate(columns):
            v = skin(i)
            a, b, y = v[ix].transpose(1, 0, 2)
            normals = sk.unit(
                np.column_stack(
                    [
                        np.bincount(
                            ix.ravel(), weights=np.repeat(g, 3), minlength=len(v)
                        )
                        for g in np.cross(b - a, y - a).T
                    ]
                )
            )
            # Use a level side camera. Keep the same origin for both crops.
            target = (v.min(0) + v.max(0)) / 2
            target[1] = 0.68
            low = v[v[:, 1].argmin()].copy()
            if col in (0, 5, 6, 7, 8):
                sel = groups[("Right" if col == 8 else "Left") + "Sole"]
                low = v[sel].mean(0)
            low[1] = max(0.11, low[1] / 2)
            for row in range(4):
                offset = shift[i] if row % 2 else np.zeros(3)
                width, p = (2.1, target) if row < 2 else (0.54, low)
                z = [-1, 0, 0] if row < 2 or col in (3, 8) else [1, 0, 0]
                right = [0, 0, -z[0]]
                tile = sk.tile(
                    draw, v + offset, normals, (None, ix, color), right, z, p, width
                )
                pen = ImageDraw.Draw(tile)
                line = round(sk.H * (0.5 + p[1] / width))
                pen.line([0, line, sk.W, line], fill=(255, 199, 94))
                pen.text(
                    (6, 5),
                    f"k{i}  "
                    + ("445" if row % 2 == 0 else f"666 +{offset[1] * 1000:.1f}mm"),
                    fill="white",
                )
                sheet.paste(tile, (col * sk.W, row * sk.H))
        sheet.save(OUT / (clip + ".jpg"), quality=93)
        print(clip, flush=True)


if __name__ == "__main__":
    run()
