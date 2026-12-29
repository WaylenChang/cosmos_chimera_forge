"""Compare original and revised strikes in the same neutral diagnostic view."""

from hashlib import sha256
from PIL import Image, ImageDraw

from motion807_shield import ART, SRC, OUT, load, fk, np, read, digest, group
from motion807_shield_check import baseline
from motion570_check import pose, render, sk, skin_mesh
from audit import parts
import audit

SAMPLES = {
    "chr_atk_axe_1h_roll": [12, 16, 20, 32, 39, 44, 46, 51, 66],
    "chr_atk_sword_1h_dash": [0, 8, 16, 22, 25, 30, 32, 36, 46],
    "chr_atk_dagger_wand_1h_dash": [0, 8, 16, 22, 25, 30, 32, 36, 46],
    "chr_atk_sword_shield_guard_sweep": [0, 7, 10, 13, 15, 17, 20, 26, 34],
    "chr_atk_sword_shield_guard_front": [0, 7, 10, 13, 15, 17, 20, 26, 34],
}


def main():
    d, a = load()
    js = (SRC / "studio.js").read_text("utf8")
    collection = {c["name"]: c for c in d["animations"]}
    data = skin_mesh(d, a)
    audit.SRC = SRC
    mesh = parts()
    pin = sha256(sk.C.encode()).hexdigest()[:12]
    assert all(
        (ART / ("motion430/skin/raster_" + pin + ext)).exists()
        for ext in (".c", ".dll")
    )
    sk.W = sk.H = 174
    draw = sk.renderer()
    for row in read(OUT / "trial.json"):
        k = row["clip"]
        if k not in SAMPLES:
            continue
        ticks = SAMPLES[k]
        source = OUT / row["file"]
        assert digest(source) == row["source"]
        take = dict(np.load(source))
        kit = group(js, row["camera"])[2]["tracks"][k]
        control = baseline(d, a, collection[k], np.array(ticks) / row["frames"])
        trial = {
            b: v[np.array(ticks) * 4].copy() for b, v in take.items() if b in control
        }
        gear = {"sword": mesh[row["held"]], "shield": mesh["shield"]}
        if not row["shield"]:
            gear["shield"] = tuple(arr[:0] for arr in gear["shield"])
        sheet = Image.new("RGB", (len(ticks) * sk.W, 4 * sk.H))
        for i, (version, q) in enumerate((("806", control), ("807", trial))):
            # Follow forward travel in profile. Do not alter relative pose or spacing.
            q["hip"][:, 2] = 0
            nodes, delta = fk(d, a, q)
            mats = {}
            for name, side, key in (
                ("sword", "Right", "mount"),
                ("shield", "Left", "left_mount"),
            ):
                handle = (
                    take[key]
                    if i or key not in kit
                    else np.array(kit[key]).reshape(4, 4).T
                )
                mats[name] = nodes[side + "Hand"] @ handle
            views = Image.new("RGB", (len(ticks) * sk.W, 6 * sk.H))
            for j, t in enumerate(ticks):
                render(draw, ("pose", j), pose(q, delta, data, j), j, mats, gear, views)
                for r in range(2):
                    canvas = ImageDraw.Draw(views)
                    x, y = j * sk.W, r * sk.H
                    canvas.rectangle((x, y, x + 97, y + 17), fill="#141d2b")
                    canvas.text((x + 5, y + 4), f"{version}   {t}", fill="white")
            sheet.paste(views.crop((0, 0, views.width, 2 * sk.H)), (0, 2 * i * sk.H))
        sheet.save(OUT / (k + ".jpg"), quality=95)
        print(k, flush=True)


if __name__ == "__main__":
    main()
