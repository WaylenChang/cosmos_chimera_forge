"""Summarize direct event-socket and projection links for the 731 authoring receipt."""

import csv
import json
import numpy as np
from PIL import Image, ImageDraw
from motion731_body import (
    OUT,
    read,
    SRC,
    evidence,
    h,
    fk,
    geometry,
    sha256,
    RAW,
    REF,
    degrees,
    require,
)


def run():
    raw, doc, arr = read(SRC)
    assert sha256(raw).hexdigest() == h.MODEL
    grid = Image.new("RGB", (7 * 166, 12 * 166))
    hand = Image.new("RGB", (4 * 164, 6 * 164))
    details = []
    summary = {}
    for j, (k, c) in enumerate(evidence().items()):
        source = json.loads((OUT / (k + "_control.json")).read_bytes())
        n = c["frames"]
        file = OUT / "body" / (k + "_" + str(4 * n - 3) + ".npz")
        q = dict(np.load(file))
        m, d = fk(doc, arr, q)
        j0 = c["events"][0]["frame"]
        side = c["hand"].title()
        off = "Right" if side == "Left" else "Left"
        pre = "left_" if side == "Left" else ""
        for link in source["measurements"]:
            frame = link["key"] * 4
            arm = side if link["role"] == "active" else off
            a, b, z = [
                m[arm + u][frame, :3, 3] for u in ["UpperArm", "LowerArm", "Hand"]
            ]

            def elev(v):
                return float(np.degrees(np.arctan2(v[1], np.linalg.norm(v[[0, 2]]))))

            details.append(
                dict(
                    clip=k,
                    arm=arm,
                    **link,
                    SE3=elev(b - a),
                    EW3=elev(z - b),
                    elbow3=degrees(a - b, z - b),
                    S=a.tolist(),
                    E=b.tolist(),
                    W=z.tolist(),
                    SW=(z - a).tolist(),
                )
            )
        r = q[pre + "rotation"]
        v = q[pre + "origin"] + r[:, :, 1] * geometry()["right"][0][:, 1].max()
        i = 4 * j0
        metrics = {}
        for step in [1, 4]:
            vel = (v[i + step] - v[i - step]) * 60 / step
            axis = r[i, :, 1 if "dash" in k else 2]
            theta = degrees(axis, vel)
            metrics[str(120 // step)] = dict(
                axis=axis.tolist(), velocity=vel.tolist(), degrees=theta
            )
        impact = q["impact"]
        # Compare with the earlier 607 planning centers separately from mount checks.
        prior = np.array(
            {
                22: [0.01778, 1.3361, 0.7781],
                25: [0.02976, 1.3506, 0.7949],
                24: [0.00726, 0.9790, 1.0682],
            }[n]
        )
        if pre:
            prior[0] *= -1
        mount = m[side + "Hand"][i] @ q[pre + "mount"]
        contact = mount[:3, 3] + mount[:3, 1] * geometry()["right"][0][:, 1].max()
        require(np.linalg.norm(contact - impact) < 1e-6, "FK target")
        radius = np.linalg.norm(v[i] - impact)
        require(radius < 1e-6 and metrics["120"]["degrees"] < 20, "contact")
        for mref in metrics.values():
            vel = mref["velocity"]
            require(mref["degrees"] < 20, "approach angle")
            require(
                vel[2] > 1 if n == 24 else vel[0] * (-1 if pre else 1) > 4,
                "velocity direction",
            )
        require(abs(impact[0]) < 0.06 and impact[2] > 0.75, "range")
        summary[k] = dict(
            prior_target=prior.tolist(),
            delta_mm=np.linalg.norm(contact - prior) * 1000,
            mount_error_mm=np.linalg.norm(contact - impact) * 1000,
            samples=len(v),
            clip_sha256=sha256(file.read_bytes()).hexdigest(),
            hand=side,
            events=c["events"],
            target=impact.tolist(),
            tip_error_m=radius,
            alignment=metrics,
            other_hand_tip=(
                q["origin" if pre else "left_origin"][i]
                + q["rotation" if pre else "left_rotation"][i, :, 1]
                * geometry()["right"][0][:, 1].max()
            ).tolist(),
        )
        im = Image.open(OUT / (k + ".jpg"))
        keys = [0, 3, 5, 7, 8, 9, 10, 11, 12, 14, 16, 19, n - 1]
        ev = keys.index(j0)
        for row in (0, 1):
            for col, idx in enumerate([0, 2, ev - 1, ev, ev + 1, 10, 12]):
                pic = im.crop((idx * 198, row * 198, (idx + 1) * 198, (row + 1) * 198))
                ImageDraw.Draw(pic).text(
                    (6, 178),
                    k[8:] + " f" + str(keys[idx]),
                    fill="yellow" if idx == ev else "white",
                )
                grid.paste(pic.resize((166, 166)), (col * 166, (j * 2 + row) * 166))
        for w in range(4):
            pic = im.crop((ev * 198, (w + 4) * 198, (ev + 1) * 198, (w + 5) * 198))
            hand.paste(pic.resize((164, 164)), (w * 164, j * 164))
    grid.save(OUT / "phases.jpg", quality=95)
    hand.save(OUT / "hands.jpg", quality=95)
    with (OUT / "links.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(details[0]))
        w.writeheader()
        w.writerows(details)
    (OUT / "events.json").write_text(
        json.dumps(
            dict(
                sha646=sha256(RAW.read_bytes()).hexdigest(),
                sha607=sha256(REF.read_bytes()).hexdigest(),
                sha428=h.MODEL,
                clips=summary,
            ),
            indent=2,
        )
    )
    for k, z in summary.items():
        print(
            k,
            round(z["delta_mm"], 2),
            [round(p["degrees"], 2) for p in z["alignment"].values()],
        )


if __name__ == "__main__":
    run()
