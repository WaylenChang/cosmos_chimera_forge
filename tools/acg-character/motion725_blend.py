"""Isolate the terminal right foot change on a short pose blend to stationary idle."""

from motion720_support import setup, h, P, ROOT, BONES, tracks, soles, slip, norm
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
import csv


def run():
    pose, inv, cases, x = setup()
    _, doc, arr = h.read(P)
    nodes = {n["name"]: n for n in doc["nodes"] if "name" in n}
    dst = ROOT / "motion725"
    dst.mkdir(exist_ok=True)
    rows = []
    for k, (t, q) in cases.items():
        name = "chr_crouch_idle" if k == "chr_crouch_roll" else "chr_idle"
        _, target = tracks(doc, arr, name)
        base = {}

        def interp(key, first):
            b, p = key
            last = (
                target[key][0]
                if key in target
                else nodes[b].get(
                    p,
                    {
                        "rotation": [0, 0, 0, 1],
                        "scale": [1, 1, 1],
                        "translation": [0, 0, 0],
                    }[p],
                )
            )
            if b == "Root":
                last = first
            if p == "rotation":
                return Slerp([0, 1], R.from_quat([first, last]))(alpha).as_quat()
            return first * (1 - alpha[:, None]) + np.asarray(last) * alpha[:, None]

        trial = np.load(ROOT / f"motion720/body/{k}.npz")
        for steps in (12, 24):
            u = np.linspace(0, 1, steps + 1)
            alpha = u * u * (3 - 2 * u)
            base = {key: interp(key, curve[-1]) for key, curve in q.items()}
            alt = base | {
                (b, "rotation"): interp((b, "rotation"), trial[b][-1]) for b in BONES
            }
            row = dict(clip=k, target=name, ms=steps / 0.12)
            for label, data in [("base", base), ("trial", alt)]:
                m = pose(data)
                foot = soles(m, inv, x)["Right"]
                vel = norm(slip(foot))
                y = foot[:, :, 1].min(1)
                mask = np.minimum(y[1:], y[:-1]) <= 0.010
                for metric, val in [
                    ("travel_mm", vel.sum() * 1000),
                    ("low_mm", vel[mask].sum() * 1000),
                    ("peak_mps", vel.max() * 120),
                    ("floor_mm", y.min() * 1000),
                ]:
                    row[label + "_" + metric] = round(float(val), 3)
            rows.append(row)
            print(
                k,
                steps,
                *(
                    row[u]
                    for u in (
                        "base_travel_mm",
                        "trial_travel_mm",
                        "base_floor_mm",
                        "trial_floor_mm",
                    )
                ),
            )
    with (dst / "blend.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    run()
