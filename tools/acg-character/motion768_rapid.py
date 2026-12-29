"""Follow the upper limb in actor space around the largest measured changes."""

from PIL import Image, ImageDraw
from motion768_audit import h, OUT, load, write, np, delta
from motion430_skin import posed, surface, renderer, font, tile
import motion430_skin as sk
from hashlib import sha256


def main():
    d, a, o, inv, _, clips, _ = load()
    assert (
        sk.ART
        / "motion430/skin"
        / ("raster_" + sha256(sk.C.encode()).hexdigest()[:12] + ".dll")
    ).exists()
    draw = renderer()
    parts = {s: surface(d, a, s) for s in h.SIDES}
    sk.W = 175
    sk.H = 132
    selected = [
        ("dodge_miss", "R", 8),
        ("moveset_switch", "R", 6),
        ("moveset_forced_switch", "R", 5),
        ("atk_unarmed_fist_front", "R", 6),
        ("atk_unarmed_fist_sweep", "R", 7),
        ("atk_unarmed_fist_dash", "R", 7),
        ("vault_obstacle", "R", 9),
        ("command_overload", "R", 3),
        ("ledge_climb_up", "L", 45),
        ("ledge_climb_up", "R", 45),
        ("land_heavy", "R", 37),
        ("sup_self", "L", 13),
    ]
    report = []
    sheet = Image.new("RGB", (sk.W * 5, (sk.H + 18) * len(selected)), (8, 17, 26))
    for row, (label, s, i) in enumerate(selected):
        k = "chr_" + label
        t, q = clips[k]
        side = "Left" if s == "L" else "Right"
        part = parts[side]
        m = h.pose(d["nodes"], o, q, len(t))
        w = m[side + "Hand"] @ inv[side + "Hand"]
        palm = -w[:, :3, 1]
        top = row * (sk.H + 18)
        ImageDraw.Draw(sheet).text(
            (3, top + 1), f"{k} {side} {i - 2}..{i + 2}", font=font(15), fill="#dcebf0"
        )
        for n, j in enumerate(range(i - 2, i + 3)):
            xyz, norm, *_ = posed(part, m, inv, j)
            drawaxis = np.array(
                [0.67 if s == "L" else 0.82, 0.0, 0.74 if s == "L" else -0.6]
            )
            camera = np.cross(drawaxis, [0, 1, 0]) + [0, 0.18, 0]
            pic = tile(
                draw,
                xyz,
                norm,
                part,
                drawaxis,
                camera,
                (xyz.max(0) + xyz.min(0)) / 2,
                0.855,
            )
            sheet.paste(pic, (n * sk.W, top + 18))

            def deg(key):
                q1 = q[side + key, "rotation"][j - 1 : j + 1]
                return float(delta(q1[:1], q1[1:])[0])

            report.append(
                dict(
                    clip=k,
                    side=side,
                    key=j,
                    seconds=round(float(t[j]), 5),
                    palm_step_deg=np.degrees(
                        np.arccos(np.clip(palm[j - 1] @ palm[j], -1, 1))
                    ),
                    palm_xyz=" ".join(map(str, palm[j].round(4))),
                    wrist_deg=deg("Hand"),
                    elbow_deg=deg("LowerArm"),
                    upper_arm_deg=deg("UpperArm"),
                )
            )
    sheet.save(OUT / "continuity.jpg", quality=95)
    write(OUT / "continuity.csv", report)


if __name__ == "__main__":
    main()
