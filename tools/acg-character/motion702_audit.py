"""Audit actual 702 NPZ via in-memory GLB patch, quarter-step floor and native support metrics."""

import csv
import json
import struct
from copy import deepcopy
import numpy as np
from motion702_body import (
    P,
    OUT,
    setup,
    patch,
    tracks,
    fk,
    h,
    cases,
    digest,
    heights,
    sole,
    retime,
)
from motion666_roll import verify_model


def patched(clip, rig, body):
    d, a = rig[:2]
    fresh = deepcopy(d)
    # Check output exactly as it would be appended to a fitted GLB.
    raw = P.read_bytes()
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    bound = len(d["accessors"])
    with np.load(body) as f:
        updates = patch(fresh, a, binary, clip, f)

    def arr(i):
        if i < bound:
            return a(i)
        ac = fresh["accessors"][i]
        view = fresh["bufferViews"][ac["bufferView"]]
        return (
            np.frombuffer(
                binary,
                dtype="<f4",
                count=view["byteLength"] // 4,
                offset=view["byteOffset"],
            )
            .reshape(ac["count"], -1)
            .copy()
        )

    t, q = tracks(fresh, arr, clip)
    return t, q, updates


def metric(m, z, soles, lo, heel, hi):
    n = len(m["Hips"])
    recovery = slice(4 * lo, 4 * hi + 1)
    gap = z["All"][recovery]
    out = {
        "floor_min": float(z["All"].min()),
        "gap_peak": float(gap.max()),
        "gap_mean": float(gap.mean()),
        "support_fraction_10": float((gap <= 10).mean()),
        "support_fraction_3": float((gap <= 3).mean()),
    }
    for group in (
        "Head",
        "LeftFingers",
        "RightFingers",
        "RightLowerArm",
        "RightUpperArm",
    ):
        out[group + "_min"] = float(z[group].min())
    for bone in ("Head", "Hips"):
        y = m[bone][:, 1, 3]
        vel = np.diff(y) * 120
        out[bone + "_peak_up"] = float(vel[lo:].max())
        out[bone + "_peak_k"] = int(lo + vel[lo:].argmax())
        out[bone + "_vertical_span_mm"] = float(1000 * np.ptp(y))
        out[bone + "_accel_peak"] = float(abs(np.diff(vel[lo:])).max() * 120)
    for idx, (y, v) in enumerate(soles):
        key = ("L", "R")[idx]
        start, end = (heel - 3, heel + 10) if not idx else (heel + 10, n - 1)
        sel = slice(start, end)
        speed = np.linalg.norm(v[sel], axis=1)
        gate = (y[start:end] + y[start + 1 : end + 1]) / 2 <= 12
        assert gate.any()
        out[key + "_travel_mm"] = float(speed.sum())
        out[key + "_near_steps"] = int(gate.sum())
        out[key + "_near_mean_mps"] = float(0.12 * speed[gate].mean())
        out[key + "_near_peak_mps"] = float(0.12 * speed[gate].max())
        out[key + "_mean_mps"] = float(0.12 * speed.mean())
    pos = m["Hips"][:, ::2, 3]
    root = m["Root"][:, ::2, 3]
    direction = root[-1] - root[0]
    out.update(
        root_x=float(direction[0]),
        root_z=float(direction[1]),
        root_length=float(np.linalg.norm(direction)),
        hip_path=float(np.linalg.norm(np.diff(pos, axis=0), axis=1).sum()),
        hip_offset=float(np.max(np.linalg.norm(pos - root, axis=1))),
        hip_planar_peak=float(
            np.max(np.linalg.norm(np.diff(pos, axis=0), axis=1)) * 120
        ),
    )
    return out


def run():
    rig = setup()
    _, doc, arr = h.read(h.SRC / P.name)
    _, summary = verify_model(doc, arr, *rig[:2])
    summary["primitives"]["698"] = summary["primitives"].pop("445")
    proof = {"698": digest(P), "same_skin": summary, "clips": {}}
    report = []
    for clip in cases:
        t, q = tracks(*rig[:2], clip)
        body = OUT / "body" / (clip + ".npz")
        u, b, upd = patched(clip, rig, body)
        assert np.array_equal(t, u)
        assert all(np.array_equal(v, b[k]) for k, v in q.items() if k[0] == "Root")
        ref, tau = retime(q, clip)
        hands = [
            k
            for k in q
            if k[1] == "rotation"
            and any(
                k[0] == s + n
                for s in h.SIDES
                for n in ["Hand"] + [d + link for d in h.DIGITS for link in h.LINKS]
            )
        ]
        assert len(hands) == 32
        err = max(
            np.max(
                np.minimum(
                    np.linalg.norm(ref[k] - b[k], axis=1),
                    np.linalg.norm(ref[k] + b[k], axis=1),
                )
            )
            for k in hands
        )
        assert err < 1e-6
        v = q.copy()
        with np.load(OUT / "vertical" / (clip + ".npz")) as f:
            v["Hips", "translation"] = f["hip"]
        m0, (skin0, mat0) = fk(rig, q)
        _, (_, dense) = fk(rig, q, 4)
        z0 = heights(dense, rig[-1])
        old = np.genfromtxt(h.BASE / f"motion677/{clip}.csv", delimiter=",", names=True)
        dev = max(np.max(abs(old[k] - z0[k])) for k in z0)
        assert dev < 0.01, dev
        lo, heel, hi = (36, 51, 64) if len(t) == 81 else (20, 34, 48)
        _, (_, bdense) = fk(rig, b, 4)
        zb = heights(bdense, rig[-1])
        vertical_delta = (
            v["Hips", "translation"][:, 1] - q["Hips", "translation"][:, 1]
        ) * 1000
        za = {
            k: a + np.interp(old["k120"], np.arange(len(t)), vertical_delta)
            for k, a in z0.items()
        }
        detail = []
        for name, data, z in [("698", q, z0), ("A", v, za), ("B", b, zb)]:
            m, (_, mat) = fk(rig, data)
            feet = sole(mat, rig)
            stats = metric(m, z, feet, lo, heel, hi)
            print(
                clip,
                name,
                *[
                    round(stats[k], 3)
                    for k in (
                        "floor_min",
                        "gap_peak",
                        "support_fraction_10",
                        "Head_peak_up",
                        "Hips_peak_up",
                        "L_near_mean_mps",
                        "R_near_mean_mps",
                    )
                ],
                flush=True,
            )
            assert (
                stats["floor_min"] > 0
                and stats["Head_min"] > 15
                and min(stats[s + "_min"] for s in ("LeftFingers", "RightFingers")) > 10
            )
            report.append(
                dict(
                    clip=clip,
                    version=name,
                    **{k: round(y, 6) for k, y in stats.items()},
                )
            )
            for i in range(len(t)):
                detail.append(
                    [
                        name,
                        i,
                        tau[i] if name == "B" else i,
                        *m["Root"][i, :3, 3],
                        *m["Hips"][i, :3, 3],
                        *m["Head"][i, :3, 3],
                        *[
                            z[n][4 * i]
                            for n in (
                                "All",
                                "Head",
                                "RightUpperArm",
                                "Chest",
                                "Spine",
                                "Hips",
                                "LeftSole",
                                "RightSole",
                            )
                        ],
                        *[
                            np.linalg.norm(s[1][i]) * 0.12 if i < len(t) - 1 else ""
                            for s in feet
                        ],
                    ]
                )
        with (OUT / (clip + "_support.csv")).open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(
                "version k120 source_k root_x root_y root_z hip_x hip_y hip_z head_x head_y head_z gap_mm head_mm arm_mm chest_mm spine_mm pelvis_mm left_mm right_mm left_mps right_mps".split()
            )
            w.writerows(detail)
        proof["clips"][clip] = dict(
            sha=digest(body),
            clock=len(t),
            root_channels_exact=True,
            native_count=len(q),
            retimed=len(upd["updated"]),
            wrist_finger_sign_invariant_max=float(err),
            floor_677_error_mm=float(dev),
            quarter_samples=len(z0["All"]),
            source_k_at_64=float(tau[64]),
            source_k_advance_max=float(np.max(tau - np.arange(len(t)))),
            source_k_lag_max=float(np.max(np.arange(len(t)) - tau)),
        )
        with (OUT / "audit.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(report[0]))
            writer.writeheader()
            writer.writerows(report)
        (OUT / "proof.json").write_text(json.dumps(proof, indent=2))


if __name__ == "__main__":
    run()
