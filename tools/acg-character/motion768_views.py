"""Make hand close-ups from the final GLB and 730 fitting surface."""

from PIL import Image, ImageDraw
from motion768_audit import h, OUT, rows, load, write, np
from motion430_skin import sample, surface, renderer, font
import motion430_skin as sk
from hashlib import sha256


def main():
    d, a, o, inv, _, clips, reg = load()
    history = {(v["clip"], v["side"]): v for v in rows(OUT / "hands.csv")}
    source = {v["clip"]: v for v in rows(OUT / "lineage.csv")}
    assert (
        sk.ART
        / "motion430/skin"
        / ("raster_" + sha256(sk.C.encode()).hexdigest()[:12] + ".dll")
    ).exists()
    draw = renderer()
    parts = {s: surface(d, a, s) for s in h.SIDES}

    def sort(k):
        p = source[k]
        leg = p["take_or_profile_hint"] == "unresolved"
        risk = max(
            max(float(history[k, s][r]) for r in ["palm_step_deg", "wrist_swing_deg"])
            for s in h.SIDES
        )
        return -(100 * (leg or float(p["max_digit_vs445_deg"]) > 0.01) + risk)

    sk.W = 131
    sk.H = 91
    keys = sorted(reg, key=sort)
    review = []
    for row, k in enumerate(keys):
        t, q = clips[k]
        m = h.pose(d["nodes"], o, q, len(t))
        if row % 10 == 0:
            canvas = Image.new(
                "RGB", (6 * sk.W, 113 * min(10, len(keys) - row)), (10, 18, 26)
            )
            page = f"p{row // 10 + 1:02}.jpg"
            ink = ImageDraw.Draw(canvas)
        y = row % 10 * 113
        label = k[4:]
        record = dict(clip=k, image=page, row=row % 10 + 1)
        for ix, s in enumerate(h.SIDES):
            entry = history[k, s]
            if float(entry["wrist_swing_deg"]) > 50:
                hand = m[s + "Hand"] @ inv[s + "Hand"]
                low = m[s + "LowerArm"] @ inv[s + "LowerArm"]
                pick = int((np.linalg.inv(low) @ hand)[:, 0, 0].argmin())
            elif float(entry["palm_step_deg"]) > 35:
                pick = int(entry["step_key"])
            elif "unarmed_fist" in k:
                pick = len(t) // 2
            else:
                pick = (
                    int(entry["sample"])
                    or int(entry["forearm_twist_key"])
                    or len(t) // 2
                )
            record[s] = pick
            label += f"  {s[0]} {pick} {entry['style']}"
            tiles, *_ = sample(draw, parts[s], m, inv, s, pick)
            for n, tile in enumerate(tiles):
                canvas.paste(tile, ((ix * 3 + n) * sk.W, y + 21))
        ink.text((5, y + 1), label, font=font(16), fill="#c6e1e8")
        review.append(record)
        if row % 10 == 9 or row == len(keys) - 1:
            canvas.save(OUT / page, quality=95)
            print(page, flush=True)
    write(OUT / "samples.csv", review)


if __name__ == "__main__":
    main()
