"""Quantify residual upper arm contact and test independent elbow space."""

import numpy as np
from motion672_audit import setup, fk, mesh, CLIP, OUT
from motion445_skin import deform_blocks
from motion672_body import fit, frame, PLAN
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
import csv


def main():
    doc, arr, src, _, _ = setup()
    q = dict(np.load(OUT / f"body/{CLIP}_133.npz"))
    config = fit(doc, arr)
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    x, n, j, w, f = mesh(doc, arr, "Fitting surface")
    region = np.array(names)[j[np.arange(len(x)), w.argmax(1)]]
    torso = np.isin(region, ["Spine", "Chest", "UpperChest"])
    p = config[1]
    axis = p["LeftLowerArm"] - p["LeftUpperArm"]
    alpha = (x - p["LeftUpperArm"]) @ axis / (axis @ axis)
    arm = (region == "LeftUpperArm") & (alpha > 0.33)
    mask = arm | torso
    x, n, j, w, alpha, arm = [k[mask] for k in [x, n, j, w, alpha, arm]]
    cases = []
    rows = []
    for i in [0, 22.5, 23, 24, 26, 27, 28, 30, 32, 33]:
        r = PchipInterpolator(list(PLAN), list(PLAN.values()))(i)
        for dr, dx in [
            (0, 0),
            (0.15, 0),
            (0.3, 0),
            (0.45, 0),
            (0.2, 0.01),
            (0.25, 0.02),
            (0.25, 0.03),
        ]:
            trial = r.copy()
            trial[13] += dr
            trial[6] += dx
            pt, rot, report, _, _ = frame(config, "ranged_arc", trial)
            rows.append(
                dict(
                    key=i,
                    elbow=dr,
                    x=dx,
                    wrist=round(float(report["Left"]["wrist"]), 1),
                )
            )
            cases.append((pt, rot))
    tracks = {k: np.stack([c[1][k] for c in cases]) for k in q if k in cases[0][1]}
    tracks.update(
        time=np.arange(len(cases)), hip=np.stack([c[0]["Hips"] for c in cases])
    )
    _, d = fk(doc, arr, tracks)
    A = np.stack([d[k][:, :3] for k in names], 1)
    for row, M in zip(rows, A):
        v = deform_blocks(M, j, w, x)
        N = deform_blocks(M, j, w, x + n) - v
        dist, index = cKDTree(v[~arm]).query(v[arm])
        signed = (N[~arm][index] * (v[arm] - v[~arm][index])).sum(1)
        candidates = (dist < 0.03) & (signed < 0)
        row["depth_mm"] = (
            round(float(signed[candidates].min() * 1000), 3) if candidates.any() else 0
        )
        row["count"] = int(candidates.sum())
        row["extent"] = (
            round(float(alpha[arm][candidates].max()), 3) if candidates.any() else 0
        )
    with (OUT / "depth.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for i in range(0, len(rows), 7):
        print(
            rows[i]["key"],
            [(r["depth_mm"], r["extent"], r["wrist"]) for r in rows[i : i + 7]],
        )


if __name__ == "__main__":
    main()
