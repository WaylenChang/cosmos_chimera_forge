from motion674_audit import run, OUT, np, unit
from PIL import Image, ImageDraw
import motion430_skin as sk
from hashlib import sha256


def plot():
    mesh, skin, center, palm, anchor, hand = run()
    cache = (
        sk.ART / "motion430/skin" / ("raster_" + sha256(sk.C.encode()).hexdigest()[:12])
    )
    assert all(cache.with_suffix(s).exists() for s in (".c", ".dll"))
    draw = sk.renderer()
    sk.H = sk.W = 260
    keys = [0, 16, 24, 29, 30, 32, 40, 48]
    atlas = Image.new("RGB", (sk.W * len(keys), sk.H * 4))
    _, _, rgb, f, _, _, groups = mesh
    for s, hue in zip(["Right", "Left"], ([255, 160, 100], [90, 211, 183])):
        for part in ["Hand", "Fingers", "Sole"]:
            rgb[groups[s + part]] = hue
    ix = np.ascontiguousarray(f, dtype=np.int32)

    def circle(angles):
        return (
            np.column_stack([np.cos(angles), np.zeros(len(angles)), np.sin(angles)])
            * 0.245
        )

    guide = circle(np.linspace(0, 2 * np.pi, 65))
    for col, i in enumerate(keys):
        j = 4 * i
        v = skin(j)
        a, b, y = v[ix].transpose(1, 0, 2)
        normals = unit(
            np.column_stack(
                [
                    np.bincount(ix.ravel(), weights=np.repeat(g, 3), minlength=len(v))
                    for g in np.cross(b - a, y - a).T
                ]
            )
        )
        for row, (right, z, p, w) in enumerate(
            [
                ([1, 0, 0], [0, 0, 1], [0, 0.76, 0], 1.93),
                ([0, 0, 1], [-1, 0, 0], [0, 0.76, 0.11], 1.93),
                ([1, 0, 0], [0, 1, 0], [0, 0, 0.16], 1.23),
                ([1, 0, 0], [-0.5, 0.21, 1], center[j], 0.52),
            ]
        ):
            tile = sk.tile(draw, v, normals, (None, ix, rgb), right, z, p, w)
            pen = ImageDraw.Draw(tile)
            depth = unit(np.array(z))
            up = unit(np.cross(depth, right))

            def project(point):
                return tuple(
                    sk.W
                    * (0.5 + np.array([np.cross(up, depth), -up]) @ (point - p) / w)
                )

            if row < 3:
                pen.line(
                    [project(r) for r in guide],
                    fill="#ffda62" if i >= 30 else "#737f88",
                    width=2,
                )
                for offset in np.eye(3)[[0, 2]] * 0.05:
                    pen.line(
                        [project(anchor - offset), project(anchor + offset)],
                        fill="#ffda62",
                        width=2,
                    )
            for direction, color in [(palm[j], "#ffdf59"), (hand[j], "#b5efff")]:
                u = project(center[j] + 0.13 * direction)
                pen.line([project(center[j]), u], fill=color, width=2)
                pen.ellipse([u[0] - 2, u[1] - 2, u[0] + 2, u[1] + 2], fill=color)
            pen.text((6, 5), f"667 f{i}" + ("  FX" if i == 30 else ""), fill="white")
            atlas.paste(tile, (col * sk.W, row * sk.H))
    atlas.save(OUT / "placement.jpg", quality=93)


if __name__ == "__main__":
    plot()
