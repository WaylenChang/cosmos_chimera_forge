"""Reconstruct the isolated 428 skin on the mounted review frames."""

import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from motion635_audit import OUT, ROOT, rows, output, digest, h, read, check, sha256
from motion434_screen import fk
import motion430_skin as skin
from motion432_fist import tile_view


def run():
    raw, d, a = h.read(h.SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == h.MODEL, "Bind")
    _, inv, _ = h.rig(d, a)
    focus = []
    for i, side in [
        (23, "Right"),
        (24, "Left"),
        (35, "Right"),
        (39, "Left"),
        (47, "Right"),
        (52, "Right"),
    ]:
        for t in ("445", "641"):
            rows_at_i = [
                r
                for r in rows(OUT / "ledge_frames.csv")
                if r["study"] == t and int(r["frame"]) == i and r["side"] == side
            ]
            (r,) = rows_at_i
            r.update(
                reason="Ledge anchor review", flex=r["flex_deg"], spin=r["spin_deg"]
            )
            focus.append(r)
    records = read(OUT / "ledge_summary.json")["studies"]
    cache = ROOT / "motion430/skin"
    renderer = "raster_" + sha256(skin.C.encode()).hexdigest()[:12]
    raster = (
        skin.renderer()
        if all((cache / (renderer + e)).exists() for e in [".c", ".dll"])
        else None
    )
    skin.W, skin.H = 336, 196
    frames = []
    for row in focus:
        r = records[row["study"]]
        path = ROOT / ("motion" + row["study"]) / "views" / (row["clip"] + ".json")
        check(r["receipt"] == digest(path), "Source")
        frames.append(read(path)["frames"][int(row["frame"])]["joints"])
    q = {name: np.array([j[name][3:] for j in frames]) for name in frames[0]}
    q.update(time=np.arange(len(frames)), hip=np.zeros((len(frames), 3)))
    m, delta = fk(d, a, q)
    parts = {s: skin.surface(d, a, s) for s in h.SIDES}
    title = ImageFont.truetype("arialbd.ttf", 16)
    body = ImageFont.truetype("arial.ttf", 15)
    index = []
    resids = []
    for page in range(0, len(focus), 6):
        filename = f"ledge_hands_{page // 6 + 1:02d}.jpg"
        entries = focus[page : page + 6]
        image = Image.new("RGB", (1344, 45 + 242 * len(entries)), (16, 23, 36))
        ink = ImageDraw.Draw(image)
        for col, name in enumerate(["Forearm", "Palm", "Back of hand", "Thumb side"]):
            ink.text((col * 336 + 18, 13), name, font=title, fill="#D4E6FF")
        for j, row in enumerate(entries):
            i = page + j
            side = row["side"]
            part = parts[side]
            sign = 1 if side == "Left" else -1
            x, n, _, _ = skin.posed(part, m, inv, i)
            rot = delta[side + "Hand"][i, :3, :3]
            hand = m[side + "Hand"][i, :3, 3]
            base = m[side + "LowerArm"][i, :3, 3]
            axis = skin.unit(hand - base)
            reach = rot[:, 0] * sign
            palm = -rot[:, 1]
            thumb = rot[:, 2]
            resids.extend(
                [
                    np.linalg.norm(vec - np.fromstring(row[tag], sep=" "))
                    for vec, tag in [(palm, "palm"), (axis, "forearm")]
                ]
            )
            # Center each hand separately in the current orientation.
            cluster = x[abs(part[3][:, 0]) > 0.493]
            center = (cluster.min(0) + cluster.max(0)) / 2
            sideview = skin.unit(np.cross(axis, palm))
            views = [
                (axis, sideview + 0.28 * palm, hand - 0.04 * axis, 0.396),
                (reach, palm + 0.12 * thumb, center, 0.229),
                (reach, -palm + 0.12 * thumb, center, 0.229),
                (reach, thumb - 0.14 * palm, center, 0.238),
            ]
            y = 45 + 242 * j
            label = f"{i + 1:02d}   {row['clip']}   /   {row['study']}   {side}   f{row['frame']}"
            ink.text((12, y + 8), label, font=title, fill="#FFE2A1")
            ink.text((520, y + 8), row["reason"], font=body, fill="#B8DFF4")
            ink.text(
                (1130, y + 8),
                f"Flex {float(row['flex']):+.1f}   Spin {float(row['spin']):+.1f}",
                font=body,
                fill="#B8DFF4",
            )
            for c, (right, front, target, width) in enumerate(views):
                if raster:
                    tile = skin.tile(raster, x, n, part, right, front, target, width)
                else:
                    tile = tile_view(
                        (x - target) * (0.185 / width),
                        n,
                        part,
                        right,
                        front,
                        np.zeros(3),
                    )
                image.paste(tile, (c * 336, y + 35))
            index.append(
                dict(
                    sheet=filename,
                    row=j + 1,
                    **{k: v for k, v in row.items() if k != "sheet"},
                )
            )
        image.save(OUT / filename, quality=92, subsampling=0)
        print(filename, max(resids), flush=True)
    check(max(resids) < 0.0001, "Fan vs FK")
    output("ledge_hand_views.csv", index)
    (OUT / "ledge_views.json").write_text(
        json.dumps(
            dict(
                samples=len(frames),
                sheets=(len(frames) + 5) // 6,
                peak_vector_delta=max(resids),
                render="428 isolated manual check",
            ),
            indent=2,
        ),
        encoding="utf8",
    )


if __name__ == "__main__":
    run()
