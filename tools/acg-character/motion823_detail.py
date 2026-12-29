"""Per-action review using both reopened models and the original rig axes."""

import csv
import numpy as np
from scipy.spatial.transform import Rotation
from motion823_stage import base, c, OUT, STAGE, read, write
from motion822_body import world, read_pose, SIDES, norm, tr, LIMITS
from motion823_arms import load


def path(p):
    return float(norm(np.diff(p, axis=0)).sum() * 1000)


def compare(a, b, k, hz):
    X, Y = [world(read_pose(s, k), s.b) for s in (a, b)]
    record = dict(clip=k, label=a.menu.get(k, {}).get("label", ""), hz=hz)
    pos = angle = speed = 0.0
    for side, sign in zip(SIDES, (1, -1)):
        h = side + "Hand"
        u, e = [side + n for n in ("UpperArm", "LowerArm")]
        pos = max(pos, 1000 * norm(Y[h][1] - X[h][1]).max())
        angle = max(
            angle,
            np.degrees(Rotation.from_matrix(tr(Y[h][0]) @ X[h][0]).magnitude()).max(),
        )
        speed = max(speed, hz * norm(np.diff(Y[h][1] - X[h][1], axis=0)).max())
        for n, part in [(u, "Shoulder"), (e, "Elbow")]:
            record[side + part + "ShiftMm"] = float(
                norm(Y[n][1] - X[n][1]).max() * 1000
            )
        for tag, W in [("Old", X), ("New", Y)]:
            H, P = W[h]
            E = W[e][1]
            A = W[u][1]
            r, f = load((P - E) / norm(P - E)[:, None], H, sign)
            prefix = side + tag
            for name, v in [("radial", r), ("flex", f)]:
                lo, hi = LIMITS[name]
                deg = np.degrees(v)
                d = np.maximum(0, np.maximum(lo - deg, deg - hi))
                key = prefix + name.title()
                record[key + "Samples"] = int((d > 0.001).sum())
                record[key + "ExcessDeg"] = float(d.max())
                record[key + "DegSeconds"] = float(d.sum() / hz)
                record[key + "PeakTick"] = float(d.argmax() * 30 / hz)
            record[prefix + "HandTravelMm"] = path(P)
            record[prefix + "ElbowTravelMm"] = path(E - A)
            record[prefix + "ElbowSpanMm"] = float(1000 * norm(np.ptp(E - A, axis=0)))
    record.update(palmMm=float(pos), palmDeg=float(angle), speedDiffMps=float(speed))
    for tag in ("Old", "New"):
        for suffix, op in [("Samples", sum), ("ExcessDeg", max), ("DegSeconds", sum)]:
            record[tag + suffix] = op(
                record[s + tag + "Radial" + suffix] for s in SIDES
            )
    record["result"] = (
        "clear"
        if not record["NewSamples"]
        else "lower"
        if record["NewDegSeconds"] < record["OldDegSeconds"]
        else "review"
    )
    return record


def review():
    a, b = c.Study(base.STAGE), c.Study(STAGE)
    plans = read(OUT / "plans.json")
    before = read(base.OUT / "pairs.json")
    rows = [
        compare(a, b, k, plans[k]["hz"])
        for k, row in before.items()
        if any("Radial" in n for n in row["after"]["outside"])
    ]
    assert len(rows) == 570 and sum(r["OldSamples"] for r in rows) == 88859
    rows.sort(key=lambda r: -r["NewDegSeconds"])
    with (OUT / "wrists.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        for r in rows:
            writer.writerow(
                {k: round(v, 7) if isinstance(v, float) else v for k, v in r.items()}
            )
    summary = {
        key: max(r[key] for r in rows)
        for key in (
            "palmMm",
            "palmDeg",
            "speedDiffMps",
            "LeftElbowShiftMm",
            "RightElbowShiftMm",
            "LeftShoulderShiftMm",
            "RightShoulderShiftMm",
        )
    }
    for suffix in ("Samples", "ExcessDeg", "DegSeconds"):
        x, y = [np.array([r[tag + suffix] for r in rows]) for tag in ("Old", "New")]
        summary[suffix] = dict(
            totals=[float(x.sum()), float(y.sum())],
            improved=int((y < x - 1.0e-5).sum()),
            worse=[
                r["clip"]
                for r in rows
                if r["New" + suffix] > r["Old" + suffix] + 1.0e-5
            ],
        )
    summary["clear"] = sum(not r["NewSamples"] for r in rows)
    summary["peak"] = rows[0]["clip"]
    summary["elbowSpanChangeMm"] = np.percentile(
        [
            r[s + "NewElbowSpanMm"] - r[s + "OldElbowSpanMm"]
            for r in rows
            for s in SIDES
        ],
        [0, 5, 50, 95, 100],
    ).tolist()
    write(OUT / "wrists.json", summary)
    print(summary)
    assert summary["palmMm"] < 0.005 and summary["palmDeg"] < 0.001


if __name__ == "__main__":
    review()
