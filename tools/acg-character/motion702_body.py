"""Offline study of 698 recovery contact. Keep native clocks, planar travel and joint rotations."""

from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation, Slerp
from motion430_stage import append, continuous
import numpy as np
from scipy.optimize import minimize, LinearConstraint
from motion677_roll import tracks, cases, h, contacts, order_all, fk
from motion666_roll import read, digest, heights

OUT = h.BASE / "motion702"
P = h.BASE / "astraArt18/fitting/motion698/amemori_sumiha.glb"


def setup():
    assert digest(P) == read(P.parent / "698.json")["inputs"][P.name]
    _, d, a = h.read(P)
    order, inv, _ = h.rig(d, a)
    order_all(d, order)
    return d, a, order, inv, contacts(d, a)


def solve(m, clip, tau=None, actual=None):
    z = np.genfromtxt(h.BASE / f"motion677/{clip}.csv", delimiter=",", names=True)
    fwd = clip == "chr_roll_dodge"
    lo, heel, hi = (36, 51, 67) if fwd else (20, 34, 53)
    if tau is not None:
        for field in z.dtype.names[2:]:
            z[field] = (
                np.interp(
                    np.interp(z["k120"], np.arange(len(tau)), tau), z["k120"], z[field]
                )
                if actual is None
                else actual[field]
            )
        lo, heel, hi = (36, 51, 71) if fwd else (20, 35, 57)

    def y(n):
        return m[n][:, 1, 3] * 1000

    hip = y("Hips")
    head = y("Head")
    n = len(hip)
    eye = np.eye(n)
    k = z["k120"]
    A = np.stack([np.interp(k, np.arange(n), v) for v in eye], axis=1)
    mask = (np.arange(n) > lo) & (np.arange(n) < hi)
    B = A[:, mask]
    floor = np.maximum.reduce(
        [
            0.29 - z["All"],
            16.5 - z["Head"],
            12.55 - z["LeftFingers"],
            12.55 - z["RightFingers"],
            10 - z["LeftHand"],
            10 - z["RightHand"],
        ]
    )
    gate = np.where(k < heel, 1, 0.7)
    target = np.full_like(k, 2.0)
    if tau is not None:
        # Keep the faster heel skim clear; load the slower forefoot.
        target += np.maximum(0, 1 - np.abs(k - heel) / 2.5) * 15
        gate += np.clip(1 - np.abs(k - (heel + 8)) / 6, 0, 1) * 2.6
    mat = [B * gate[:, None] / 2]
    const = [(z["All"] - target) * gate / 2]
    for nder, arr, weight in [
        (2, hip, 1.25),
        (3, hip, 0.5),
        (2, np.zeros(n), 0.65),
        (2, head, 0.7),
        (1, np.zeros(n), 0.4),
    ]:
        mat.append(np.diff(eye[:, mask], nder, axis=0) * weight)
        const.append(np.diff(arr, nder) * weight)
    m0 = np.vstack(mat)
    b0 = np.hstack(const)
    G = m0.T @ m0
    g = m0.T @ b0
    valid = B.any(axis=1)
    D = np.diff(eye[:, mask], axis=0)
    vmask = D.any(axis=1)
    lim = np.max(np.diff(hip)) * 0.995 if tau is None else (5.4 if fwd else 4.85) / 0.12
    Hlim = np.max(np.diff(head)) * 0.975 if tau is None else (11 if fwd else 9.4) / 0.12
    C = np.diff(eye[:, mask], n=2, axis=0)
    cm = C.any(axis=1)
    acc = np.diff(head, n=2)[cm]
    Alim = np.max(np.abs(np.diff(head, n=2))) * 0.998 if tau is None else 72
    result = minimize(
        lambda x: (x @ G @ x / 2 + g @ x, G @ x + g),
        np.zeros(mask.sum()),
        jac=True,
        method="SLSQP",
        constraints=[
            LinearConstraint(B[valid], floor[valid], np.inf),
            LinearConstraint(D[vmask], -np.inf, (lim - np.diff(hip))[vmask]),
            LinearConstraint(D[vmask], -np.inf, (Hlim - np.diff(head))[vmask]),
            LinearConstraint(C[cm], -Alim - acc, Alim - acc),
        ],
        bounds=[(-110, 25)] * mask.sum(),
        options={"ftol": 1e-5, "maxiter": 400},
    )
    assert result.success, result.message
    delta = np.zeros(n)
    delta[mask] = result.x
    return delta, A, z, lo, heel, hi


def retime(q, clip):
    n = len(q["Hips", "translation"])
    orig = np.arange(n)
    fwd = clip == "chr_roll_dodge"
    keys = (
        [
            (0, 0),
            (36, 36),
            (39, 40),
            (44, 45.8),
            (51, 50.8),
            (58, 57.2),
            (65, 65),
            (78, 78),
            (80, 80),
        ]
        if fwd
        else [
            (0, 0),
            (20, 20),
            (23, 23.8),
            (26, 27.8),
            (36, 35),
            (45, 43.8),
            (54, 53),
            (64, 64),
            (76, 76),
        ]
    )
    tau = PchipInterpolator(*np.array(keys).T)(orig)
    outside = (orig <= keys[1][0]) | (orig >= keys[-2][0])
    tau[outside] = orig[outside]
    out = {}
    for k, v in q.items():
        if np.max(np.ptp(v, axis=0)) < 1e-5:
            out[k] = v
            continue
        if k[1] == "rotation":
            c = Slerp(orig, Rotation.from_quat(v))(tau).as_quat()
            c[np.sum(c * v, axis=1) < 0] *= -1
        else:
            c = np.column_stack([np.interp(tau, orig, u) for u in v.T])
        c[outside] = v[outside]
        out[k] = c.astype("<f4")
    return out, tau


def sole(mats, rig):
    names, x, _, _, j, w, g = rig[-1]
    sols = []
    for foot in ["LeftSole", "RightSole"]:
        ix = g[foot]
        ii = np.unique(j[ix][w[ix] > 0])
        assert len(ii) == 1, ii
        r = mats[:, ii.item()]
        pts = x[ix] @ r[:, :, :3].transpose(0, 2, 1) + r[:, :, 3][:, None, :]
        vel = np.diff(pts, axis=0) * 1000
        k = np.arange(len(vel))
        ids = np.argmin(pts[:-1, :, 1] + pts[1:, :, 1], axis=1)
        sols.append((pts[:, :, 1].min(axis=1) * 1000, vel[k, ids][:, [0, 2]]))
    return sols


def planar(m, mat, rig, x, lo, heel, hi):
    sols = sole(mat, rig)
    n = len(x)
    stand = heel + 11
    root = m["Root"][:, ::2, 3] * 1e3
    eye = np.eye(n)
    middle = (np.arange(n) > lo - 1) & (np.arange(n) < n - 2)
    D = np.diff(eye, axis=0)
    C = np.diff(D, axis=0)
    B = [0.059 * eye, 0.31 * D, 1.55 * C]
    yy = [np.zeros((n, 2)), np.zeros((n - 1, 2)), 1.55 * C @ root]
    for side, (y, v) in enumerate(sols):
        k = np.arange(len(x) - 1)
        ht = y + x
        weight = np.clip((26 - (ht[1:] + ht[:-1]) / 2) / 18, 0, 1)
        weight *= (k >= stand - 1) if side else (k >= heel - 4) & (k < stand - 1)
        B.append(D * weight[:, None])
        yy.append(v * weight[:, None])
    d = np.zeros_like(root)
    v = root[-1] - root[0]
    v = v / np.linalg.norm(v)
    axes = np.stack([v, [-v[1], v[0]]], axis=1)
    mat = np.vstack(B)[:, middle]
    b = np.vstack(yy) @ axes
    out = -np.linalg.lstsq(mat, b, rcond=None)[0]
    H = mat.T @ mat
    R = (mat.T @ b)[:, 0]
    M = D[:, middle]
    s = M.any(axis=1)
    # Limit reversal, retaining a small allowance for the planted pivot.
    result = minimize(
        lambda u: (u @ H @ u / 2 + R @ u, H @ u + R),
        np.zeros(len(R)),
        jac=True,
        method="SLSQP",
        constraints=LinearConstraint(M[s], -3 - (D @ root @ v)[s], np.inf),
        bounds=[(-212, 125)] * len(R),
        options={"ftol": 1e-6},
    )
    assert result.success, result.message
    out[:, 0] = result.x
    d[middle] = out @ axes.T
    return d, sols


def token(k):
    node, path = k
    if k == ("Hips", "translation"):
        return "hip"
    return node if path == "rotation" else path + "__" + node


def patch(d, a, binary, clip, values):
    # A retimed fitted clip also contains VEC3 tracks for secondary supports.
    data = dict(values)
    time = data.pop("time")
    (anim,) = [x for x in d["animations"] if x["name"] == clip]
    updates = []
    for ch in anim["channels"]:
        k = (d["nodes"][ch["target"]["node"]]["name"], ch["target"]["path"])
        name = token(k)
        if name not in data:
            continue
        s = anim["samplers"][ch["sampler"]]
        assert (
            k[0] != "Root"
            and sum(y["sampler"] == ch["sampler"] for y in anim["channels"]) == 1
        )
        assert np.array_equal(a(s["input"]).ravel(), time)
        before = a(s["output"])
        new = data.pop(name)
        assert before.shape == new.shape and np.isfinite(new).all()
        assert np.array_equal(new[[0, -1]], before[[0, -1]])
        updates.append((name, s, continuous(new) if k[1] == "rotation" else new))
    assert not data and len(updates) > 1
    for name, s, new in updates:
        s["output"] = append(d, binary, new)
        if new.shape[1] == 3:
            d["accessors"][s["output"]].update(
                type="VEC3", min=new.min(0).tolist(), max=new.max(0).tolist()
            )
    return dict(clip=clip, trial=True, updated=sorted(n for n, s, v in updates))


def apply(q, values):
    return {k: values.get(token(k), v) for k, v in q.items()}


def fit(rig, t, q, clip):
    orig, (_, init) = fk(rig, q)
    x, A, z, lo, heel, hi = solve(orig, clip)
    vert = q["Hips", "translation"].copy()
    vert[:, 1] += x / 1000
    np.savez(OUT / "vertical" / (clip + ".npz"), time=t, hip=vert)
    r, tau = retime(q, clip)
    m, (_, mat) = fk(rig, r)
    _, (_, dense) = fk(rig, r, 4)
    actual = heights(dense, rig[-1])
    x, A, z, lo, heel, hi = solve(m, clip, tau, actual)
    d, sols = planar(m, mat, rig, x, lo, heel, hi)
    # Compensate yaw and translation locally so game root motion is bit-identical.
    base = orig["Root"]
    local = np.linalg.inv(base) @ m["Hips"]
    moved = m["Hips"][:, :3, 3].copy()
    moved[:, 1] += x / 1000
    moved[:, [0, 2]] += d / 1000
    hip = np.einsum(
        "nij,nj->ni", np.linalg.inv(base[:, :3, :3]), moved - base[:, :3, 3]
    )
    turn = Rotation.from_matrix(local[:, :3, :3]).as_quat()
    turn[(turn * r["Hips", "rotation"]).sum(1) < 0] *= -1
    active = (tau != np.arange(len(t))) | (x != 0) | (d != 0).any(1)
    restored = q.copy()
    for k, v in r.items():
        if k[0] == "Root":
            continue
        if k == ("Hips", "rotation"):
            v = turn
        if k == ("Hips", "translation"):
            v = hip
        restored[k] = np.where(active[:, None], v, q[k]).astype("<f4")
    poses = {token(k): v for k, v in restored.items() if not np.array_equal(v, q[k])}
    assert len(poses) == sum(not np.array_equal(v, q[k]) for k, v in restored.items())
    assert active[:lo].sum() == 0 and not active[-1]
    fixed, (_, fm) = fk(rig, restored)
    err = np.max(np.abs(moved - fixed["Hips"][:, :3, 3]))
    assert err < 1e-6
    rot_err = max(
        np.max(np.abs(fixed[n][:, :3, :3] - m[n][:, :3, :3]))
        for n in ("Hips", "Head", "LeftHand", "RightHand", "LeftFoot", "RightFoot")
    )
    assert rot_err < 2e-6
    np.savez(OUT / "body" / (clip + ".npz"), time=t, **poses)
    np.savetxt(
        OUT / (clip + "_phase.csv"),
        np.column_stack([np.arange(len(t)), tau, x, d, hip * 1000]),
        delimiter=",",
        fmt="%.6f",
        header="k120,source_k120,vertical_mm,world_adjust_x_mm,world_adjust_z_mm,hip_x_mm,hip_y_mm,hip_z_mm",
        comments="",
    )
    print(clip, len(poses), err, rot_err, flush=True)
    return restored, tau


def run():
    (OUT / "vertical").mkdir(parents=True, exist_ok=True)
    (OUT / "body").mkdir(exist_ok=True)
    rig = setup()
    for clip in cases:
        t, q = tracks(*rig[:2], clip)
        fit(rig, t, q, clip)


if __name__ == "__main__":
    run()
