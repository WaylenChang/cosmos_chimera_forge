"""701. Anchor the 698 field cast on the true sole surfaces. Preserve all non-leg channels."""

from scipy.ndimage import gaussian_filter1d
from motion430_stage import encode, append, require
from hashlib import sha256
import struct
from pathlib import Path
from tempfile import TemporaryDirectory
from motion666_roll import (
    ROOT,
    h,
    tracks,
    sample,
    order_all,
    contacts,
    digest,
)
import numpy as np
from scipy.spatial.transform import Rotation as R
import json

OUT = ROOT / "motion701"
P = ROOT / "astraArt18/fitting/motion698/amemori_sumiha.glb"
NAME = "chr_field_deploy"


def setup():
    _, doc, arr = h.read(P)
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)
    t, q = tracks(doc, arr, NAME)

    def pose(q, rate=1):
        return h.pose(
            doc["nodes"],
            order,
            sample(q, len(t), rate) if rate > 1 else q,
            (len(t) - 1) * rate + 1,
        )

    return doc, arr, t, q, pose, inv, contacts(doc, arr)


def soles(m, inv, x):
    data = {}
    for side in h.SIDES:
        idx = x[-1][side + "Sole"]
        w = m[side + "Foot"] @ inv[side + "Foot"]
        data[side] = x[1][idx] @ w[:, :3, :3].transpose(0, 2, 1) + w[:, None, :3, 3]
    return data


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def align(a, b):
    a, b = unit(a), unit(b)
    return R.from_quat(np.c_[np.cross(a, b), 1 + np.sum(a * b, axis=1)])


def matrix(v):
    return R.from_matrix(v[:, :3, :3])


def local(before, cur, ref):
    v = (before.inv() * cur).as_quat()
    v[np.sum(v * ref, axis=1) < 0] *= -1
    return v.astype("<f4")


def basis(a, b):
    z = unit(a)
    x = unit(np.cross(a, b))
    y = np.cross(z, x)
    return R.from_matrix(np.stack([x, y, z], axis=2))


def solution(m, q, inv, x):
    # Both soles use their true low surface and measured bind offsets.
    n = len(m["Hips"])
    out = {}
    for side in h.SIDES:
        a, b, c = [side + k for k in ["UpperLeg", "LowerLeg", "Foot"]]
        A, B, C = [m[k][:, :3, 3] for k in [a, b, c]]
        ma, mb, mc = [matrix(m[k]) for k in [a, b, c]]
        pts = x[1][x[-1][side + "Sole"]] - np.linalg.inv(inv[c])[:3, 3]
        ctrl = R.from_matrix((m[c] @ inv[c])[:, :3, :3]).as_euler("YXZ", degrees=True)
        if side == "Left":
            pitch = gaussian_filter1d(ctrl[:, 1], 1.65)
            roll = 0.225 * pitch
            yaw = 24.0
            refpoint = np.array([-0.029, -0.1446, 0.180])
            fixed = [0.034, 0.126]
        else:
            # Settle the heel into a loaded whole-foot plant as the knees flex.
            gate = np.clip(1 - np.arange(n) / 8, 0, 1)
            pitch = 1.85 * gate * gate * (3 - 2 * gate)
            roll = 0 * pitch
            yaw = -11.0
            refpoint = np.array([0.005, -0.1446, 0.176])
            fixed = [-0.186, 0.277]
        body = R.from_euler(
            "YXZ", np.column_stack([0 * pitch + yaw, pitch, roll]), degrees=True
        )
        mat = body.as_matrix()
        target = -body.apply(refpoint)
        target[:, [0, 2]] += fixed
        target[:, 1] = -(mat[:, 1, :] @ pts.T).min(1) + 0.00035
        ray = unit(target - A)
        r = np.linalg.norm(target - A, axis=1)
        L = np.linalg.norm(B - A, axis=1)
        K = np.linalg.norm(C - B, axis=1)
        assert np.max(r - L - K) < 0, (side, (r - L - K).max())
        d = (L**2 + r**2 - K**2) / (2 * r)
        pole = align(C - A, target - A).apply(B - A)
        pole = unit(pole - ray * np.sum(ray * pole, axis=1)[:, None])
        knee = A + ray * d[:, None] + pole * np.sqrt(L**2 - d**2)[:, None]
        W = basis(knee - A, target - knee) * basis(B - A, C - B).inv() * ma
        V = basis(target - knee, knee - A) * basis(C - B, B - A).inv() * mb
        G = body * R.from_matrix(np.linalg.inv(inv[c])[:3, :3])
        for k, prev, now in [(a, matrix(m["Hips"]), W), (b, W, V), (c, V, G)]:
            out[k, "rotation"] = local(prev, now, q[k, "rotation"])
    return out


FILE = OUT / "body" / (NAME + ".npz")
BONES = [side + k for side in h.SIDES for k in ("UpperLeg", "LowerLeg", "Foot")]


def patch(path=P, file=FILE):
    """Return an independent GLB byte string while retaining the entire native clip."""
    raw, doc, arr = h.read(path)
    t, q = tracks(doc, arr, NAME)
    with np.load(file) as fp:
        data = dict(fp)
    require(
        set(data) == {"time", *BONES} and np.array_equal(data["time"], t), "701 inputs"
    )
    require(int(len(t)) == 49 and np.allclose(t, np.arange(49) / 30), "701 clock")
    buf = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    (clip,) = [c for c in doc["animations"] if c["name"] == NAME]
    for bone in BONES:
        (idx,) = [
            c["sampler"]
            for c in clip["channels"]
            if c["target"]["path"] == "rotation"
            and doc["nodes"][c["target"]["node"]]["name"] == bone
        ]
        require(
            sum(c["sampler"] == idx for c in clip["channels"]) == 1,
            "shared leg sampler",
        )
        require(
            data[bone].shape == (49, 4)
            and abs(np.linalg.norm(data[bone], axis=1) - 1).max() < 1e-5,
            "leg quaternion",
        )
        clip["samplers"][idx]["output"] = append(doc, buf, data[bone])
    return encode(doc, buf)


def metric(V, frame=30, rate=16):
    n = frame * rate
    low = V[:, :, 1].min(1)
    i = V[n, :, 1].argmin()
    ref = V[:, i][:, [0, 2]]
    drift = 1000 * np.linalg.norm(ref - ref[n], axis=1)
    near = V[:, :, 1] - low[:, None] < 0.002
    v = np.linalg.norm(np.diff(V[:, :, [0, 2]], axis=0), axis=2) * rate * 30 * 1000
    selected = v[near[:-1] & near[1:]]
    under = V[:, :, 1] < 0.002
    touch = v[under[:-1] & under[1:]]
    return {
        "event_marker": int(i),
        "event_marker_max_mm": float(drift.max()),
        "near_rms_mm_s": float(np.sqrt(np.mean(selected**2))),
        "near_peak_mm_s": float(selected.max()),
        "under2mm_rms_mm_s": float(np.sqrt(np.mean(touch**2))),
        "floor_min_max_mm": [float(low.min() * 1000), float(low.max() * 1000)],
        "f30_mm": float(1000 * low[n]),
        "off_floor_samples_over_2mm": int((low > 0.002).sum()),
    }


def main():
    doc, arr, t, q, pose, inv, x = setup()
    require(
        digest(P) == json.loads((P.parent / "698.json").read_bytes())["inputs"][P.name],
        "698 model",
    )
    raw = json.loads(
        (ROOT.parent.parent / "Data/character-anims/character-anims.json").read_bytes()
    )
    for actor in raw:
        (v,) = [s for s in actor["clips"] if s["action_id"] == "field_deploy"]
        assert (
            v["events"] == [dict(name="ev_spawn_fx", frame=30, time_ms=1000)]
            and v["frames"] == 48
            and v["hand"] == "none"
            and not v["root_motion"]
        )
    m = pose(q)
    p = solution(m, q, inv, x)
    FILE.parent.mkdir(parents=True, exist_ok=True)
    np.savez(FILE, time=t, **{k: v for (k, _), v in p.items()})
    data = patch()
    with TemporaryDirectory(dir=OUT) as temp:
        src = Path(temp) / P.name
        src.write_bytes(data)
        _, d, a = h.read(src)
        clock, channels = tracks(d, a, NAME)
        assert np.array_equal(t, clock) and channels.keys() == q.keys()
        assert all(np.array_equal(channels[k], v) for k, v in (q | p).items())
        assert all(
            i == j
            for i, j in zip(doc["animations"], d["animations"])
            if i["name"] != NAME
        )
    assert sorted(
        k for k, j in q if not np.array_equal(q[k, j], channels[k, j])
    ) == sorted(BONES)
    print("native channels", len(q), flush=True)
    rate = 16
    before = pose(q, rate)
    after = pose(channels, rate)
    core = json.loads((ROOT / "motion429/rig.json").read_bytes())["core"]
    untouched = [n for n in core if n not in BONES and not n.endswith("Toes")]
    assert all(np.array_equal(before[n], after[n]) for n in untouched)
    report = dict(
        source_sha256=digest(P),
        npz_sha256=digest(FILE),
        test_glb_sha256=sha256(data).hexdigest(),
        samplers=len(q),
        unchanged_core_world=untouched,
        keys=len(t),
        samples=(len(t) - 1) * rate + 1,
        ev_spawn_fx=[30, 1.0],
        stats={},
        degrees={},
        f30_wrist=after["RightHand"][30 * rate, :3, 3].tolist(),
    )
    for k, j in p:
        a = R.from_quat(channels[k, j])
        step = np.degrees((a[1:] * a[:-1].inv()).magnitude())
        delta = np.degrees((a * R.from_quat(q[k, j]).inv()).magnitude())
        report["degrees"][k] = dict(
            max_step=float(step.max()),
            max_change=float(delta.max()),
            step_at=int(step.argmax() + 1),
        )
    for label, world in [("698", before), ("701", after)]:
        report["stats"][label] = {}
        for s, V in soles(world, inv, x).items():
            metrics = metric(V, rate=rate)
            hip, knee, foot = [
                world[s + k][:, :3, 3] for k in ("UpperLeg", "LowerLeg", "Foot")
            ]
            flex = np.degrees(
                np.arccos(
                    np.clip(np.sum(unit(knee - hip) * unit(foot - knee), axis=1), -1, 1)
                )
            )
            metrics["knee_flex_deg"] = [float(flex.min()), float(flex.max())]
            report["stats"][label][s] = metrics
            print(label, s, metrics, flush=True)
    (OUT / "support.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
