from motion445_skin import classify, test
from motion434_screen import skin_mesh
from motion671_verify import projector
from motion430_stage import continuous
import json
import sys
from motion666_roll import ROOT, h, tracks, sample, order_all
from motion430_free import axis_rotation
from motion432_extra import unit, plane
import numpy as np
from scipy.spatial.transform import Rotation as R

OUT = ROOT / "motion709"
P = ROOT / "astraArt18/fitting/motion707/amemori_sumiha.glb"


def setup():
    _, doc, arr = h.read(P)
    order, inv, _ = h.rig(doc, arr)
    order_all(doc, order)

    def pose(q, step=1):
        n = len(q["RightUpperArm", "rotation"])
        return h.pose(
            doc["nodes"],
            order,
            sample(q, n, step) if step > 1 else q,
            (n - 1) * step + 1,
        )

    sources = {
        c["name"]: tracks(doc, arr, c["name"])
        for c in doc["animations"]
        if "_bow_" in c["name"]
    }
    return doc, arr, inv, pose, sources


def details(m, inv, s):
    ua, fa, hh = [s + k for k in ["UpperArm", "LowerArm", "Hand"]]
    A, B, H = [R.from_matrix((m[k] @ inv[k])[:, :3, :3]) for k in [ua, fa, hh]]
    axis = unit(B.inv().apply(m[hh][:, :3, 3] - m[fa][:, :3, 3]))
    _, roll = axis_rotation(A.inv() * B, axis)
    swing, spin = axis_rotation(B.inv() * H, axis)
    flex, off = plane(m, inv, s)
    return np.array(
        [np.degrees(roll), np.degrees(swing.magnitude()), np.degrees(spin), flex, off]
    )


def positions(m, inv, s, theta):
    ua, fa, hh = [s + k for k in ["UpperArm", "LowerArm", "Hand"]]
    a, e, w = [m[k][:, :3, 3] for k in [ua, fa, hh]]
    A, B, H = [R.from_matrix((m[k] @ inv[k])[:, :3, :3]) for k in [ua, fa, hh]]
    D = R.from_rotvec(unit(w - a) * np.radians(theta)[:, None])
    E = a + D.apply(e - a)
    U = D * A
    dst = unit(B.inv().apply(w - e))
    x = H.apply(dst)
    z = unit(w - E)
    L = R.from_quat(np.c_[np.cross(x, z), 1 + (x * z).sum(1)]) * H
    _, roll = axis_rotation(U.inv() * L, dst)
    swing, spin = axis_rotation(L.inv() * H, dst)
    return E, U, L, np.degrees(roll), np.degrees(swing.magnitude()), dst


def align(a, b):
    a = unit(a)
    b = unit(b)
    return R.from_quat(np.c_[np.cross(a, b), 1 + (a * b).sum(1)])


def arc(m, inv, s, weight, ang):
    shoulder, ua, fa, hh = [s + k for k in ["Shoulder", "UpperArm", "LowerArm", "Hand"]]
    C, A, E, W = [m[k][:, :3, 3] for k in [shoulder, ua, fa, hh]]
    D = R.from_rotvec(weight[:, None] * np.radians(ang))
    As = C + D.apply(A - C)
    along = unit(W - As)
    bend = align(W - A, W - As).apply(E - A)
    pole = unit(bend - along * (along * bend).sum(1)[:, None])
    a, b, c = [np.linalg.norm(k, axis=1) for k in [E - A, W - E, W - As]]
    assert np.all(c < a + b)
    d = (c * c + a * a - b * b) / (2 * c)
    Es = As + along * d[:, None] + pole * np.sqrt(a * a - d * d)[:, None]

    def basis(a, b):
        z = unit(a)
        x = unit(np.cross(a, b))
        return R.from_matrix(np.stack([x, np.cross(z, x), z], axis=-1))

    T = basis(Es - As, W - Es) * basis(E - A, W - E).inv()
    G = align(T.apply(W - E), W - Es) * T
    result = {**m}
    for k, p, change in [(shoulder, C, D), (ua, As, T), (fa, Es, G)]:
        result[k] = m[k].copy()
        result[k][:, :3, :3] = change.as_matrix() @ m[k][:, :3, :3]
        result[k][:, :3, 3] = p
    return result


def fit(m, inv, s, vv):
    ua, fa, hh = [s + k for k in ["UpperArm", "LowerArm", "Hand"]]
    if s == "Right" and vv["id"] == "chr_atk_bow_cone":
        weight = np.cos(np.clip((np.arange(28) - 8) / 7, -1, 1) * np.pi * 0.5) ** 2
        m = arc(m, inv, s, weight, [11, 16, 0])
    if s == "Right" and vv["id"] == "chr_bow_2h_draw":
        weight = np.sin(np.clip(np.arange(25) / 10.0, 0, 1) * np.pi) ** 2
        m = arc(m, inv, s, weight, [8, 11, 0])
    raw = details(m, inv, s)[0]
    if s == "Right" and vv["release"].max() > 0:
        start = np.where(vv["release"] >= 0.65)[0][0]
        f = np.clip((np.arange(len(raw)) - start) / 6, 0, 1)
        mix = f * f * (3 - 2 * f)
        angle = -np.radians(mix) * np.maximum(raw - 85.0, 0.0)
        V = R.from_rotvec(angle[:, None] * unit(m[hh][:, :3, 3] - m[fa][:, :3, 3]))
        m = {**m, hh: m[hh].copy()}
        m[hh][:, :3, :3] = V.as_matrix() @ m[hh][:, :3, :3]
        raw += np.degrees(angle)

    sign = np.sign(raw)
    excess = np.logaddexp(0, (abs(raw) - 92) * 0.28) / 0.28
    low = np.zeros(len(raw))
    high = low + 116.0
    for _ in range(18):
        mid = (low + high) / 2
        E, U, L, roll, swing, dst = positions(m, inv, s, mid * sign)
        keep = (roll - raw) * sign + excess > 0
        low[keep] = mid[keep]
        high[~keep] = mid[~keep]
    # Share a small amount of axial twist with the upper arm.
    correction = 8.0 * sign * np.clip((np.abs(roll) - 72) / 18, 0, 1)
    U = R.from_rotvec(np.radians(correction)[:, None] * unit(E - m[ua][:, :3, 3])) * U
    result = {
        (s + "Shoulder", "rotation"): (
            R.from_matrix(m["UpperChest"][:, :3, :3]).inv()
            * R.from_matrix(m[s + "Shoulder"][:, :3, :3])
        ).as_quat()
    }
    if s == "Left" or vv["id"] not in ["chr_bow_2h_draw", "chr_atk_bow_cone"]:
        result = {}
    for k, parent, W in [
        (
            ua,
            R.from_matrix(m[s + "Shoulder"][:, :3, :3]),
            U * R.from_matrix(np.linalg.inv(inv[ua])[:3, :3]),
        ),
        (
            fa,
            U * R.from_matrix(np.linalg.inv(inv[ua])[:3, :3]),
            L * R.from_matrix(np.linalg.inv(inv[fa])[:3, :3]),
        ),
        (
            hh,
            L * R.from_matrix(np.linalg.inv(inv[fa])[:3, :3]),
            R.from_matrix(m[hh][:, :3, :3]),
        ),
    ]:
        result[k, "rotation"] = (parent.inv() * W).as_quat()
    return result


def prop(k):
    return dict(
        id=k,
        **np.load(
            ROOT
            / ("motion443" if k.startswith("chr_bow_") else "motion448")
            / "body"
            / (k + ".npz")
        ),
    )


def emit():
    doc, arr, inv, pose, sources = setup()
    target = OUT / "body"
    target.mkdir(exist_ok=True, parents=True)
    for k, (t, q) in sources.items():
        vv = prop(k)
        for b, path in q:
            old = vv[b if path == "rotation" else "hip"]
            assert np.allclose(old, q[b, path]) or (
                path == "rotation"
                and np.max(abs(np.sum(old * q[b, path], axis=1).__abs__() - 1)) < 1e-6
            )
        m = pose(q)
        u = fit(m, inv, "Right", vv) | fit(m, inv, "Left", vv)
        np.savez(
            target / (k + ".npz"),
            time=t,
            **{b: continuous(v).astype("<f4") for (b, _), v in u.items()},
        )


def patched(k, q, t):
    with np.load(OUT / "body" / (k + ".npz")) as z:
        assert np.array_equal(z["time"], t)
        return q | {(b, "rotation"): z[b] for b in z.files if b != "time"}


def check():
    doc, arr, inv, pose, sources = setup()
    names, x, n, c, f, j, w = skin_mesh(doc, arr)
    tags = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(k) for k in tags])
    keep = np.isin(label, ["Left", "Right", "Trunk", "Head"]) | np.isin(
        tags, ["LeftUpperArm", "RightUpperArm"]
    )
    faces = f[keep[f].all(1)]
    ids, ff = np.unique(faces, return_inverse=True)
    ff = ff.reshape(faces.shape)
    place = projector(x[ids], j[ids], w[ids], len(names))
    groups = {
        k: ff[(label[ids][ff] == k).any(1)] for k in ["Left", "Right", "Trunk", "Head"]
    }
    for s in h.SIDES:
        groups[s + "Up"] = ff[
            ((tags[ids][ff] == s + "UpperArm") & (abs(x[ids][ff, 0]) > 0.22)).all(1)
        ]
    output = {}
    for k, (t, q) in sources.items():
        state = patched(k, q, t)
        m = pose(state)
        hits = {}
        for i in range(len(t)):
            mats = np.stack([(m[b][i] @ inv[b])[:3] for b in names])
            v = place(mats)
            for a in ["Left", "Right", "LeftUp", "RightUp"]:
                for b in ["Head", "Trunk"]:
                    n = test(v[groups[a]], v[groups[b]])
                    if n:
                        hits.setdefault(a + b, {})[i] = n
        output[k] = hits
        print(
            k,
            [(part, len(ii), min(ii), max(ii)) for part, ii in hits.items()],
            flush=True,
        )
    (OUT / "skin.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    if "solve" in sys.argv:
        emit()
    if "check" in sys.argv:
        check()
