"""An independent 428 solve with eye-level support during the two aim windows."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np
import json
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
import motion752_body as source
import motion763_prop as prop
from motion732_body import clone
from motion434_screen import fk
from motion517_fit import mesh

fit = source.fit
SPECS = {k: v for k, v in source.SPECS.items() if v[2] in ("sniper", "marksman")}
OUT = fit.BASE / "motion763"


def envelope(k):
    n, fire, style = SPECS[k][:3]
    grid = np.arange(4 * n - 3) / 4
    first = fire - (8 if style == "sniper" else 3)
    last = fire + (0 if style == "sniper" else 8)
    keys = [0, first * 0.32, first, last, n - 5, n - 1]
    vals = [0, 0.10, 1, 1, 0.08, 0]
    return PchipInterpolator(keys, vals)(grid)


def design(k, spec):
    a, r = source.design(k, spec)
    f = envelope(k)
    a[:, 0] += 0.008 * f
    a[:, 1] += 0.014 * f
    a[:, 2] += 0.009 * f
    a[:, 12] += 13 * f
    return a, r


def setup():
    raw, doc, arr = fit.read(fit.SRC / "amemori_sumiha.glb")
    assert fit.sha256(raw).hexdigest() == fit.MODEL
    bind = fit.profile(doc, arr)
    eye = mesh(doc, arr, "Pupil")[0].mean(0)
    assert eye[0] < 0
    return doc, arr, bind, eye


def eyes(k, q, setup):
    doc, arr, B, eye = setup
    m, d = fk(doc, arr, q)
    wp = d["Head"][:, :3, :3] @ eye + d["Head"][:, :3, 3]
    return fit.mv(q["rotation"].swapaxes(1, 2), wp - q["origin"])


def head(k, q, ctx):
    doc, arr, B, eye = ctx
    m, d = fk(doc, arr, q)
    nn = B["Neck"][:3, 3]
    hn = B["Head"][:3, 3]
    env = envelope(k)
    style = SPECS[k][2]
    # The actor shifts weight through shoulders and neck. Tracking is strongest
    # before and at the visual cue. Let the prop lift independently afterward.
    target = prop.EYEPIECE
    n, e = SPECS[k][:2]
    t = np.arange(4 * n - 3) / 4
    a0 = np.array([19, -3, 20, 8], float)

    def matrices(a):
        z, yaw, roll, pitch = a
        neck = R.from_euler("YXZ", [-12, 9, z], degrees=True).as_matrix()
        H = R.from_euler("ZXY", [roll, pitch, yaw], degrees=True).as_matrix()
        return neck, H

    def residual(a, i):
        neck, H = matrices(a)
        wp = m["Neck"][i, :3, 3] + neck @ (hn - nn) + H @ (eye - hn)
        delta = q["rotation"][i].T @ (wp - q["origin"][i]) - target
        return np.r_[delta[:2] * 20000, (a - a0) / [4, 2, 3, 4]]

    first = e - (8 if style == "sniper" else 3)
    windows = [(first, e)] if style == "sniper" else [(first, e), (25, 26)]
    active = np.zeros(len(t), dtype=bool)
    for start, r in windows:
        active |= (t >= start) & (t <= r)
    params = np.stack(
        [
            least_squares(
                residual, a0, args=(i,), bounds=([8, -8, 9, -2], [27, 3, 27, 15])
            ).x
            for i in np.flatnonzero(active)
        ]
    )
    # Interpolate across the short reaction between designation cues.
    all_params = PchipInterpolator(t[active], params)(
        t.clip(t[active].min(), t[active].max())
    )
    out = np.array([matrices(a) for a in all_params])
    parent = m["UpperChest"][:, :3, :3]
    for j, name in enumerate(["Neck", "Head"]):
        start = R.from_matrix(d[name][:, :3, :3])
        end = R.from_matrix(out[:, j])
        smoothed = start * R.from_rotvec((start.inv() * end).as_rotvec() * env[:, None])
        world = smoothed.as_matrix() @ B[name][:3, :3]
        q[name] = fit.continuous(
            R.from_matrix(parent.swapaxes(1, 2) @ world).as_quat()
        ).astype("<f4")
        parent = world
    return windows, all_params


def solve():
    OUT.mkdir(exist_ok=True)
    clone(source.run, design=design, OUT=OUT, prop=prop)(list(SPECS))
    ctx = setup()
    for k, spec in SPECS.items():
        n = spec[0]
        q = dict(np.load(OUT / "body" / f"{k}_{4 * n - 3}.npz"))
        windows, params = head(k, q, ctx)
        for step in (1, 4):
            p = OUT / "body" / f"{k}_{len(q['time'][::step])}.npz"
            np.savez(p, **{name: v[::step] for name, v in q.items()})
        meta = OUT / f"{k}.json"
        rec = json.loads(meta.read_bytes())
        rec.update(
            aim_windows=windows,
            body=fit.sha256(
                (OUT / "body" / f"{k}_{4 * n - 3}.npz").read_bytes()
            ).hexdigest(),
            scope=prop.EYEPIECE.tolist(),
            angles=params.tolist(),
        )
        meta.write_text(json.dumps(rec, indent=2))
        print(
            k,
            (eyes(k, q, ctx)[4 * spec[1]] - prop.EYEPIECE) * 1000,
            params[4 * spec[1]],
        )


if __name__ == "__main__":
    solve()
