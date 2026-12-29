"""Paired profiles for the 677 arm contact trial at the 666 vertical datum."""

from motion677_roll import setup, inject, fk, cases, OUT, arms, h, np
from PIL import Image, ImageDraw
import motion430_skin as sk
from hashlib import sha256


def run():
    cache = (
        sk.ART / "motion430/skin" / ("raster_" + sha256(sk.C.encode()).hexdigest()[:12])
    )
    assert all(cache.with_suffix(s).exists() for s in (".c", ".dll"))
    draw = sk.renderer()
    sk.H = sk.W = 212
    rig = setup()
    _, _, color, f, j, w, groups = rig[-1]
    color[groups["Head"]] = [240, 215, 148]
    for s, rgb in zip(h.SIDES, ([72, 223, 194], [251, 162, 102])):
        for k in ("Hand", "Fingers", "Sole", "LowerArm"):
            color[groups[s + k]] = rgb
    ix = np.ascontiguousarray(f, dtype=np.int32)
    for clip in cases:
        t, q, _, _ = inject(*rig[:2], clip)
        fixed = np.load(OUT / (clip + ".npz"))
        assert np.array_equal(fixed["time"], t)
        q["Hips", "translation"] = fixed["hip"]
        r = q.copy()
        for b in arms.ARMS:
            r[b, "rotation"] = fixed[b]
        old, (orig, _) = fk(rig, q)
        new, (trial, _) = fk(rig, r)
        keys = (
            [28, 30, 33, 36, 40, 46, 47, 50, 51, 55]
            if clip == "chr_roll_dodge"
            else [16, 17, 18, 20, 22, 29, 30, 33, 34, 36]
        )
        sheet = Image.new("RGB", (len(keys) * sk.W, 4 * sk.H))
        for col, i in enumerate(keys):
            x = orig(i)
            target = (x.min(0) + x.max(0)) / 2
            target[1] = 0.63
            focus = old["LeftHand"][i, :3, 3].copy()
            if col < 5:
                if col > 2:
                    focus = old["RightLowerArm"][i, :3, 3].copy()
                focus[1] = 0.165
            # View the recovery from the left side along the actor-local axis.
            outward = old["LeftUpperLeg"][i, :3, 3] - old["RightUpperLeg"][i, :3, 3]
            outward[1] = 0
            outward /= np.linalg.norm(outward)
            right = np.cross([0, 1, 0], outward)
            for version, v in enumerate((x, trial(i))):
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
                for detail in range(2):
                    row = version + detail * 2
                    width, p = (0.54, focus) if detail else (2.04, target)
                    sign = -1 if detail and 2 < col < 5 else 1
                    tile = sk.tile(
                        draw,
                        v,
                        normals,
                        (None, ix, color),
                        sign * right,
                        sign * outward,
                        p,
                        width,
                    )
                    pen = ImageDraw.Draw(tile)
                    line = round(sk.H * (0.5 + p[1] / width))
                    pen.line([0, line, sk.W, line], fill=(255, 199, 94))
                    pen.text(
                        (6, 5),
                        f"k{i} " + ("677" if version else "676 + Y"),
                        fill="white",
                    )
                    sheet.paste(tile, (col * sk.W, row * sk.H))
        sheet.save(OUT / (clip + ".jpg"), quality=93)
        print(clip, flush=True)


if __name__ == "__main__":
    run()
