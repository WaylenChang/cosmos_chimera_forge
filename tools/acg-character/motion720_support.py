"""Right foot stance on existing 707 roll trajectories."""

from motion701_plant import matrix
from motion702_contact import groups, hits
from motion666_roll import points
from motion666_roll import ROOT, h, tracks, sample, order_all, contacts
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion701_plant import soles, unit, align, basis, local
import json
import csv

P = ROOT / "astraArt18/fitting/motion707/amemori_sumiha.glb"
OUT = ROOT / "motion720"


def setup():
    _, d, a = h.read(P)
    order, inv, _ = h.rig(d, a)
    order_all(d, order)

    def pose(q, step=1):
        n = len(q["RightFoot", "rotation"])
        return h.pose(
            d["nodes"], order, sample(q, n, step) if step > 1 else q, (n - 1) * step + 1
        )

    cases = {
        v.stem[:-8]: tracks(d, a, v.stem[:-8])
        for v in (ROOT / "motion702").glob("*_support.csv")
    }
    return pose, inv, cases, contacts(d, a)


def slip(U):
    idx = np.argmin(U[1:, :, 1] + U[:-1, :, 1], axis=1)
    return (U[1:] - U[:-1])[np.arange(len(idx)), idx][:, [0, 2]]


def norm(v):
    return np.linalg.norm(v, axis=-1)


def solve(m, q, U, a):
    n = len(U)
    t = a - (12 if n == 81 else 17)
    D = np.diff(np.eye(n - t), axis=0)
    H = np.diff(D, axis=0)
    weights = np.clip((np.arange(t + 1, n) - t) / 10, 0, 1) ** 2
    reg = 0.015 * np.eye(n - t) + 1.9 * H.T @ H
    reg[0, 0] += 30
    reg[1, 1] += 10
    reg[-1, -1] += 0.042
    s = np.linalg.solve(
        D.T @ (weights[:, None] * D) + reg, -D.T @ (weights[:, None] * slip(U)[t:])
    )
    s *= min(1, 0.095 / norm(s).max())
    shift = np.zeros((n, 3))
    shift[t:, [0, 2]] = s
    A, B, C = [m[k][:, :3, 3] for k in BONES]
    ma, mb, G = [matrix(m[k]) for k in BONES]
    L = norm(B - A)
    K = norm(C - B)
    target = C + shift
    r = norm(target - A)
    assert np.max((r - L - K)[t:]) < 0, (r - L - K)[t:].max()
    ray = unit(target - A)
    d = (L**2 + r**2 - K**2) / (2 * r)
    pole = align(C - A, target - A).apply(B - A)
    pole = unit(pole - ray * np.sum(ray * pole, axis=1)[:, None])
    knee = A + ray * d[:, None] + pole * np.sqrt(np.maximum(0, L**2 - d**2))[:, None]
    W = basis(knee - A, target - knee) * basis(B - A, C - B).inv() * ma
    V = basis(target - knee, knee - A) * basis(C - B, B - A).inv() * mb
    out = {}
    for k, prev, now in [
        (BONES[0], matrix(m["Hips"]), W),
        (BONES[1], W, V),
        (BONES[2], V, G),
    ]:
        b = (k, "rotation")
        out[b] = local(prev, now, q[b])
        out[b][:t] = q[b][:t]
    return out


BONES = ["Right" + s for s in ("UpperLeg", "LowerLeg", "Foot")]


def ang(q, r):
    return np.rad2deg((R.from_quat(q) * R.from_quat(r).inv()).magnitude())


def main():
    pose, inv, cases, x = setup()
    blocks, _ = groups(x)
    checks = [(s, "RightLeg") for s in ["Left", "Right", "LeftLeg"]]
    summary = []
    (OUT / "body").mkdir(exist_ok=True, parents=True)
    for k, (t, q) in cases.items():
        m = pose(q)
        v = soles(m, inv, x)
        U = v["Right"]
        a = 66 if len(t) == 81 else 52
        rows = [
            r
            for r in csv.DictReader((ROOT / "motion702" / (k + "_support.csv")).open())
            if r["version"] == "B"
        ]
        err = max(
            np.max(
                abs(
                    np.array([float(r[s.lower() + "_mm"]) for r in rows])
                    - v[s][:, :, 1].min(1) * 1000
                )
            )
            for s in h.SIDES
        )
        assert err < 0.01, err
        out = solve(m, q, U, a)
        new = pose(q | out)
        W = soles(new, inv, x)["Right"]
        assert np.abs(U[:, :, 1] - W[:, :, 1]).max() < 1e-5
        assert all(
            np.array_equal(m[b], new[b])
            for b in ("LeftFoot", "LeftHand", "RightHand", "Hips", "Root")
        )
        rec = dict(
            clip=k,
            start=a,
            end=len(t) - 1,
            source702_error_mm=err,
            ankle_peak_mm=norm(U[:, 0] - W[:, 0]).max() * 1000,
            ankle_end_mm=norm(U[-1, 0] - W[-1, 0]) * 1000,
        )
        for b in out:
            rec[b[0] + "_max_deg"] = max(ang(q[b], out[b]))
        for label, M, f, r in [("base", m, U, q), ("trial", new, W, q | out)]:
            d = norm(slip(f)) * 1000
            rec[label + "_transfer_mm"] = sum(d[a - 8 : a])
            rec[label + "_loaded_mm"] = sum(d[a:])
            rec[label + "_peak_mps"] = max(d[a:]) * 0.12
            dense = soles(pose(r, 4), inv, x)["Right"]
            rec[label + "_dense_mm"] = sum(norm(slip(dense[a * 4 :]))) * 1000
            rec[label + "_low_mm"] = dense[(a - 8) * 4 :, :, 1].min() * 1000
            rec[label + "_gap_mm"] = dense[a * 4 :, :, 1].min(axis=1).max() * 1000
            skin, _ = points(M, inv, x)
            found = {}
            for i in range(a - 17, len(t)):
                hit = hits(skin(i), blocks, checks)
                if hit:
                    found[i] = {b: int(h) for b, h in hit.items()}
            rec[label + "_hits"] = json.dumps(found)
            print(
                k,
                label,
                round(sum(d[a:])),
                round(rec["ankle_end_mm"]),
                len(found),
                flush=True,
            )
        assert rec["trial_hits"] == "{}"
        np.savez(
            OUT / "body" / (k + ".npz"),
            time=t,
            **{b: out[b, "rotation"] for b in BONES},
        )
        summary.append(rec)
        with (OUT / "audit.csv").open("w", newline="") as fp:
            writer = csv.DictWriter(fp, fieldnames=list(rec))
            writer.writeheader()
            writer.writerows(summary)


if __name__ == "__main__":
    main()
