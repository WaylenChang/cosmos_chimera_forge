"""698 and 702 profile and transverse views, fixed scale and floor."""

from PIL import Image, ImageDraw
from hashlib import sha256
import numpy as np
import motion430_skin as sk
from motion702_body import OUT, setup, cases, tracks, apply, fk, h


def run():
    cache = (
        sk.ART / "motion430/skin" / ("raster_" + sha256(sk.C.encode()).hexdigest()[:12])
    )
    assert all(cache.with_suffix(s).exists() for s in (".c", ".dll"))
    draw = sk.renderer()
    sk.H = sk.W = 176
    rig = setup()
    _, _, color, f, _, _, groups = rig[-1]
    color[groups["Head"]] = [240, 215, 148]
    for s, rgb in zip(h.SIDES, ([72, 223, 194], [251, 162, 102])):
        for k in ("Hand", "Fingers", "Sole", "LowerArm"):
            color[groups[s + k]] = rgb
    ix = np.ascontiguousarray(f, dtype=np.int32)
    for clip in cases:
        t, q = tracks(*rig[:2], clip)
        with np.load(OUT / "body" / (clip + ".npz")) as f:
            r = apply(q, dict(f))
        native, (s0, _) = fk(rig, q)
        _, (s1, _) = fk(rig, r)
        travel = native["Root"][-1, :3, 3] - native["Root"][0, :3, 3]
        travel[1] = 0
        travel /= np.linalg.norm(travel)
        side = np.cross([0, 1, 0], travel)
        keys = (
            [36, 42, 46, 48, 51, 55, 59, 63, 69, 74, 80]
            if len(t) == 81
            else [20, 25, 28, 31, 34, 38, 42, 47, 56, 64, 76]
        )
        sheet = Image.new("RGB", (len(keys) * sk.W, 4 * sk.H))
        for col, i in enumerate(keys):
            for version, skin in enumerate((s0, s1)):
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
                target = (v.min(0) + v.max(0)) * 0.5
                target[1] = 0.72
                for view, (outward, right) in enumerate(
                    [(-side, travel), (travel, side)]
                ):
                    width = 1.88
                    tile = sk.tile(
                        draw,
                        v,
                        normals,
                        (None, ix, color),
                        right,
                        outward,
                        target,
                        width,
                    )
                    pen = ImageDraw.Draw(tile)
                    line = round(sk.H * (0.5 + target[1] / width))
                    pen.line([0, line, sk.W, line], fill=(255, 199, 94))
                    pen.text(
                        (5, 3),
                        ("702B" if version else "698")
                        + f" k{i}    {v[:, 1].min() * 1000:.1f} mm",
                        fill="white",
                    )
                    sheet.paste(tile, (sk.W * col, sk.H * (version + view * 2)))
        sheet.save(OUT / (clip + ".jpg"), quality=94)
        print(clip, flush=True)


if __name__ == "__main__":
    run()
