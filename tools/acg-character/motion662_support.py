"""Verify subframe support, sole separation, donor arm retention and all turn directions."""

from pathlib import Path
import csv
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from scipy.spatial import ConvexHull
from motion434_screen import fk
from motion655_crouch import clip, soles, SIDES, PARTS
from motion430_stage import require, MODEL
from human_deformation import read
import motion641_stage as source
import motion656_stage as low
import motion661_stage as turn

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion662"


def dense(q):
    t = q["time"]
    grid = np.linspace(t[0], t[-1], 4 * (len(t) - 1) + 1, dtype=float)
    hip = np.stack([np.interp(grid, t, v) for v in q["hip"].T], axis=-1)
    return dict(
        time=grid,
        hip=hip,
        **{
            k: Slerp(t, R.from_quat(x))(grid).as_quat()
            for k, x in q.items()
            if k not in ("time", "hip")
        },
    )


def main():
    _, base, prev = read(source.STAGE / MODEL)
    _, d, a = read(turn.STAGE / MODEL)
    shoe = soles(d, a)
    results = []
    for stage in (low, turn):
        for k in stage.NAMES:
            src = clip(base, prev, k)
            dst = clip(d, a, k)
            exceptions = {"hip"} | {s + p for s in SIDES for p in PARTS}
            if stage is turn:
                exceptions.add("Hips")
            exact = [name for name in src if name not in exceptions]
            require(
                all(np.array_equal(src[name], dst[name]) for name in exact),
                k + " source drift",
            )
            qa = dense(dst)
            world, z = fk(d, a, qa)
            soles_by_side = []
            slip = {}
            for side in SIDES:
                m = z[side + "Foot"]
                pts = shoe[side]
                p = m[:, :3, :3] @ pts.T + m[:, :3, 3, None]
                idx = ConvexHull(pts).vertices
                soles_by_side.append(p[:, :, idx].transpose(0, 2, 1))
                toe = np.argmin(pts[:, 1] - 0.01 * pts[:, 2])
                grounded = p[:, 1, :].min(axis=1) < 0.0002
                valid = grounded[:-1] & grounded[1:]
                trace = np.linalg.norm(np.diff(p[:, :, toe], axis=0), axis=1)[valid]
                slip[side] = round(float(trace.max(initial=0) * 1000), 4)
            bottom = np.stack([v[:, :, 1].min(1) for v in soles_by_side], axis=1)
            support = np.min(bottom, axis=1)

            # Axis separating horizontal shoe hulls. A positive projection gap proves disjoint soles.
            def separation(pair):
                lft, rgt = [p[:, [0, 2]] for p in pair]
                diff = unit(lft.mean(0) - rgt.mean(0))
                return np.min(lft @ diff) - np.max(rgt @ diff)

            gap = np.array([separation(pair) for pair in zip(*soles_by_side)])
            f = z["Hips"][:, :3, 2]
            yaw = np.degrees(np.unwrap(np.arctan2(f[:, 0], f[:, 2])))
            change = yaw[-1] - yaw[0]
            if stage is turn:
                require(
                    abs(
                        change
                        - (90 if "90" in k else 180) * (1 if k.endswith("_l") else -1)
                    )
                    < 0.001,
                    k,
                )
            endpoint = world["LeftHand"][-1, :3, 3] - world["RightHand"][-1, :3, 3]
            require(np.isfinite(endpoint).all(), "hands")
            r = dict(
                clip=k,
                samples=len(yaw),
                unchanged_rotations=len(exact) - 1,
                minimum_mm=round(float(1000 * support.min()), 4),
                flight_mm=round(float(support.max() * 1000), 4),
                separation_bound_mm=round(float(1000 * gap.min()), 4),
                left_toe_step_mm=slip["Left"],
                right_toe_step_mm=slip["Right"],
                yaw_deg=round(float(change), 4),
            )
            print(r)
            results.append(r)
    OUT.mkdir(exist_ok=True)
    with (OUT / "subframes.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=results[0])
        w.writeheader()
        w.writerows(results)
    require(
        all(
            r["minimum_mm"] > -0.6
            and r["flight_mm"] < 0.6
            and r["separation_bound_mm"] > 0
            for r in results
        ),
        "support",
    )


def unit(v):
    return v / np.linalg.norm(v)


if __name__ == "__main__":
    main()
