"""Unfold the running sleeve on ordered transverse sections."""

import json
import sys
import subprocess
from pathlib import Path
import numpy as np
import tailor56 as control
from tailor56 import BASE, CACHE, SPAN, C, J, ramp, norm, unit, sha, CLIPS

PREV = BASE / "tailor57p-room"


def measure(p):
    hem = norm(np.diff(p[:, 0, 40], axis=1)).sum(1)
    rims = norm(np.diff(p[:, :, 10:, 56], axis=2)).sum(2)[..., 0]
    return np.concatenate([hem, rims, total(p).reshape(-1, 1)], axis=1)


def solve(x, frame, scale, target):
    u = frame["upper"].reshape(2, 4, 4)
    a, b, c = np.einsum("aki,aji->kaj", frame["bones"] - u[:, 3:4, :3], u[:, :3, :3])
    t, d = unit(b - a), unit(c - b)
    theta = np.arccos((t * d).sum(-1).clip(-1, 1))
    n = unit(d - np.cos(theta[:, None]) * t)
    v = unit(np.cross(-t, d)) * np.array([[1], [-1]])
    t, d, n, v, b = [p[:, None, None, None, :] for p in (t, d, n, v, b)]
    theta = theta[:, None, None, None, None]
    col = C[..., None] / 56
    row = J[..., None] / 40
    sign = np.array([1, -1])[None, :, None, None, None]
    phi = np.arctan2(n[..., 1:2], n[..., 2:3])
    deep = ramp(1.94, 2.68, theta)
    angle = (
        sign * np.pi * row
        + phi * (1 - ramp(9, 37, C)[..., None])
        + deep * 1.18 * ramp(2, 15, C)[..., None]
        + 0.28
        * ramp(2.1, 2.24, theta)
        * ramp(2.48, 2.24, theta)
        * ramp(16, 33, C)[..., None]
        * ramp(52, 43, C)[..., None]
    )
    # Ordered planes fan out at the elbow. The finite inner radius keeps
    # consecutive sections from exchanging sides on the return swing.
    reach = 0.092
    radius = reach / np.tan(theta / 2)
    s = (
        col * 0.305
        - 0.184
        + deep * 0.020 * ramp(40, 56, C)[..., None] * ramp(0.2, 0.85, np.sin(angle))
    )
    shoulder = ((x[:, :, :, :1] - b) * t).sum(-1, keepdims=True) + 0.184
    s = s + shoulder * (1 - ramp(-4, 17, C)[..., None]) / (1 - ramp(-4, 17, 0))
    alpha = theta * np.clip(0.5 + 0.5 * s / reach, 0, 1)
    axis = -np.sin(alpha) * t + np.cos(alpha) * n
    free = (1 - np.cos(angle)) * 0.5
    # Sample the 56g gravity and hand acceleration history, projected
    # onto the free direction of the current arm bend.
    tip = x[:, 0, 40, 56][:, None, None, None, :] - b
    lag = (tip * v).sum(-1, keepdims=True)
    load = ramp(4, 53, C)[..., None]
    flare = ramp(36, 56, C)[..., None]
    height = (
        -0.062 * np.cos(angle)
        + load * free * (0.081 + 0.25 * lag + 0.082 * flare) * scale
    )
    swell = (
        (0.58 + 0.42 * np.cos((col - 0.5) * np.pi * 13))
        * ramp(2, 12, C)[..., None]
        * ramp(56, 48, C)[..., None]
    )

    width = (0.061 + 0.048 * flare) * np.sin(angle) * scale
    width -= load * free * (0.043 + 0.062 * flare)
    limit = (
        0.60 * radius
        + 0.25 * ramp(11, 0, C)[..., None] ** 2
        + 0.018 * deep * ramp(0.087, 0.116, s)
    )
    width = width - np.logaddexp(0, (width - limit) * 110) / 110
    # The outside follows the elbow while inner folds gather.
    bulge = (reach / np.sin(theta / 2) - radius) * np.sin(alpha * np.pi / theta) ** 2
    width -= bulge * ramp(0.04, -0.04, width)
    p = b - reach * t + radius * n + (width - radius) * axis + height * v
    p += np.minimum(0, s + reach) * t + np.maximum(0, s - reach) * d
    delta = x[:, :, :, :1] - p[:, :, :, :1]

    p += delta * (1 - ramp(0, 13, C)[..., None])
    p -= (
        n
        * deep
        * ramp(0, 3, C)[..., None]
        * ramp(11, 5, C)[..., None]
        * np.logaddexp(0, (((p - b) * n).sum(-1, keepdims=True) - 0.020) * 120)
        / 130
    )
    from scipy.ndimage import gaussian_filter

    band = ramp(28, 35, J) * ramp(40, 37, J) * ramp(3, 8, C) * ramp(15, 10, C)
    p += band[..., None] * (gaussian_filter(p, (0, 0, 1.1, 1.4, 0)) - p)
    p = press(p, frame)
    direction = -v * ramp(-0.35, 0.25, np.cos(angle)) - axis * ramp(
        0.1, -0.8, np.sin(angle)
    )
    shape = direction * swell * (1 - ramp(0, 10, J)[..., None])
    p += shape * 0.023
    goal = measure(x)
    goal[:, 3] = target
    return fit(p, goal)


def press(p, frame):
    u = frame["upper"].reshape(2, 4, 4)
    local = (
        np.einsum("afijc,acd->afijd", p, u[:, :3, :3])
        + (u[:, 3, :3] - frame["center"])[:, None, None, None, :]
    )
    X, Y, Z = local.transpose(4, 0, 1, 2, 3)
    sign = np.array([-1, 1])[:, None, None, None]
    bound = (
        0.248 - 0.95 * np.maximum(0, Y - 0.122) - 0.85 * np.maximum(0, abs(Z) - 0.09)
    )
    bias = ramp(0.34, 0.19, Y) * ramp(0.31, 0.155, abs(Z))
    shift = np.logaddexp(0, (bound - sign * X) * 34) / 34 * sign * bias * 0.74
    return p + shift[..., None] * u[:, None, None, None, :3, 0]


def fit(p, goal):
    # Fit both lip arcs, the sewn hem and the complete double-panel area together.
    # A quadratic B-spline lattice distributes each constraint across nearby
    # stitches in space, including stitches on opposite sides of a fold.
    from scipy.sparse import csr_matrix

    load = (ramp(13, 26, C) * (0.35 + 0.65 * ramp(8, 22, J)))[..., None]
    for _ in range(15):
        if np.max(abs(goal - measure(p))) < 1e-7:
            break
        g = np.zeros((2, 4, 2, 41, 57, 3))
        edges = unit(np.diff(p[:, 0, 40], axis=1))
        g[:, 0, :, 40, :-1] -= edges[:, None] * 0.5
        g[:, 0, :, 40, 1:] += edges[:, None] * 0.5
        for f in range(2):
            edges = unit(np.diff(p[:, f, 10:, 56], axis=1))
            g[:, 1 + f, f, 10:-1, 56] -= edges
            g[:, 1 + f, f, 11:, 56] += edges
        for tri in (((0, 0), (1, 0), (0, 1)), ((1, 1), (0, 1), (1, 0))):
            idx = [
                (..., slice(j, 40 + j), slice(k, 56 + k), slice(None)) for j, k in tri
            ]
            a, b, c = [p[i] for i in idx]
            n = unit(np.cross(b - a, c - a)) * 0.5
            for i, d in zip(idx, (b - c, c - a, a - b)):
                g[:, 3][i] += np.cross(d, n)
        flow = np.empty_like(g)
        for side in (0, 1):
            pos = p[side].reshape(-1, 3) / 0.062
            base = np.rint(pos).astype(int)
            z = pos - base
            basis = np.stack(
                [0.5 * (0.5 - z) ** 2, 0.75 - z * z, 0.5 * (0.5 + z) ** 2], axis=2
            )
            cells = base - base.min(0)
            control.require(cells.max() < 30, "Lattice extent")
            stride = np.array([1, 32, 1024])
            offsets = np.indices((3, 3, 3)).reshape(3, -1)
            ids = (cells @ stride)[:, None] + stride @ offsets
            weights = (
                basis[:, 0, offsets[0]]
                * basis[:, 1, offsets[1]]
                * basis[:, 2, offsets[2]]
            )
            A = csr_matrix(
                (weights.ravel(), ids.ravel(), np.arange(0, ids.size + 1, 27)),
                shape=(len(pos), int(ids.max()) + 1),
            )
            grad = (g[side] * load).transpose(1, 2, 3, 0, 4).reshape(-1, 12)
            flow[side] = (A @ (A.T @ grad)).reshape(2, 41, 57, 4, 3).transpose(
                3, 0, 1, 2, 4
            ) * load
        flow[:, :, :, 0] = flow[:, :, :, 0].mean(axis=2, keepdims=True)
        flow[:, :, :, 40] = flow[:, :, :, 40].mean(axis=2, keepdims=True)
        jac = np.einsum("akm,alm->akl", g.reshape(2, 4, -1), flow.reshape(2, 4, -1))
        weights = np.linalg.solve(jac, (goal - measure(p))[..., None])[..., 0]
        shift = np.einsum("ak,akfijc->afijc", weights, flow)
        p += shift * np.minimum(
            1, 0.018 / np.maximum(1e-8, norm(shift).max((1, 2, 3, 4), keepdims=True))
        )
    control.require(
        np.max(abs(goal - measure(p))) < 1e-6, "Unconverged sleeve dimensions"
    )
    return p


def total(p):
    u, v, w, z = (
        p[..., :-1, :-1, :],
        p[..., 1:, :-1, :],
        p[..., :-1, 1:, :],
        p[..., 1:, 1:, :],
    )
    return (norm(np.cross(v - u, w - u)) + norm(np.cross(z - w, z - v))).sum(
        (-4, -3, -2, -1)
    ) * 0.5


def build(dest, port):
    previous = json.loads((BASE / "review57paifpnzkx/served.json").read_bytes())
    for route, digest in previous.items():
        if route.startswith("chr_") or route == "studio.js":
            control.require(sha(PREV / route) == digest, route)
    control.require(
        sha(PREV / "amemori_sumiha.glb") == previous["amemori_sumiha-astra_fit.glb"],
        "Amemori input changed",
    )
    dest.mkdir(exist_ok=False)
    for style in ("original", "alternate"):
        name = f"chr_run-{style}.bin"
        x = np.fromfile(control.ROOT / name, "<f4").reshape(-1, *SPAN).astype(float)
        target = total(
            np.fromfile(
                BASE / f"tailor53/final/{style}.bin", "<f4", count=np.prod(SPAN)
            )
            .reshape(SPAN)
            .astype(float)
        )
        y = []
        for i, q in enumerate(x):
            with np.load(CACHE / f"run-{style}-{i}.npz") as frame:
                y.append(solve(q, frame, 1 if style == "original" else 1.08, target))
        y = np.array(y, dtype="<f4")
        assert np.isfinite(y).all() and np.array_equal(
            y[:, :, 0, [0, 40]], y[:, :, 1, [0, 40]]
        )

        def dims(z):
            return measure(z.reshape(-1, 2, 41, 57, 3))

        print(
            style,
            np.max(abs(dims(y)[:, :3] - dims(x)[:, :3])),
            np.max(abs(total(y) - target)),
        )
        # Keep the same clip clock. Refit the material paths between keys
        # before the standard player applies its residual arc correction.
        dense = []
        for i, b in enumerate(y.astype(float)):
            a, c, d = (
                y[i - 1].astype(float),
                y[(i + 1) % 22].astype(float),
                y[(i + 2) % 22].astype(float),
            )
            dense.append(b)
            for u in (0.25, 0.5, 0.75):
                q = b + 0.5 * u * (
                    c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a))
                )
                goal = (1 - u) * measure(x[i]) + u * measure(x[(i + 1) % 22])
                goal[:, 3] = target
                dense.append(fit(q, goal))
        np.array(dense, dtype="<f4").tofile(dest / name)
    for name in [
        "studio.js",
        "verify.cjs",
        "amemori_sumiha.glb",
        "roen.glb",
        "yeh_chengxi.glb",
        *[p.name for p in PREV.glob("chr_*.bin") if "run" not in p.name],
    ]:
        data = (PREV / name).read_bytes()
        if name == "verify.cjs":
            data = data.replace(b"127.0.0.1:18434", f"127.0.0.1:{port}".encode())
        if name == "studio.js":
            data = data.replace("服裝候選 57".encode(), "服裝候選 58".encode())
        (dest / name).write_bytes(data)
    (dest / "stage.json").write_text(json.dumps(dict(port=port)))


if __name__ == "__main__":
    mode, trial, port = sys.argv[1:4]
    control.require(
        mode in ("build", "serve", "inspect") and trial.isalnum(),
        "Expected mode, trial and port",
    )
    dest = BASE / f"tailor58{trial}-room"
    if mode == "build":
        build(dest, int(port))
    elif mode == "serve":
        control.ROOT = dest
        control.CLIPS = {**CLIPS, "run": 88}
        control.serve()

    elif mode == "inspect":
        import tempfile

        folder = Path(tempfile.mkdtemp(prefix="review58" + trial, dir=BASE))
        print(folder, flush=True)
        control.ROOT = dest
        ledger = {k: sha(v) for k, v in control.routes().items()}
        for k, digest in ledger.items():
            control.require(control.live_digest(k, int(port)) == digest, k)
        (folder / "served.json").write_text(json.dumps(ledger, indent=2))
        src = (BASE / "tailor56g-room/review.cjs").read_text(encoding="utf8")
        if "fast" in sys.argv:
            src = (
                src.replace(
                    "['original','alternate','original']", "['original','alternate']"
                )
                .replace(
                    "[0,.5,...Array.from({length:5},(_,i)=>(i+1)*Math.ceil(count/6)),count-.5]",
                    "[0,4,8,12]",
                )
                .replace("width:1120,height:880", "width:740,height:540")
            )
        detector = (
            (Path(__file__).parent / "crossings57.cjs")
            .read_text()
            .split("module.exports")[0]
        )
        src = (
            src.replace(
                "const data = [];",
                detector
                + """
    const data = [],panels={};
    """,
            )
            .replace(
                "const edge = [40",
                """
        const coords=panels[q.key]??=[];
        for(let i=0;i<2337;i++)coords.push(...point(i).toArray());
        const edge = [40""",
            )
            .replace(
                "angle, data,hits",
                "angle, data,hits,self:Object.values(panels).map(p=>crossings(p).length)",
            )
        )
        src = (
            src.replace(
                "results[key]=(results[key]||0)+1;",
                "results[key]=(results[key]||0)+1; (window.trace58??=[]).push([scope,c.name,f.idx,...hit.toArray()]);",
            )
            .replace(
                "const body=view.meshes.find",
                "window.trace58=[];const body=view.meshes.find",
            )
            .replace(
                "angle, data,hits,self:", "angle, data,hits,trace:window.trace58,self:"
            )
        )
        probe = folder / "review.cjs"
        probe.write_text(src, encoding="utf8")
        url = f"http://127.0.0.1:{port}/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=walk"
        subprocess.run(
            [
                "node",
                probe,
                url,
                folder / "live.json",
                json.dumps(
                    dict(run=22)
                    if "fast" in sys.argv
                    else {"run": 22}
                    if "run" in sys.argv
                    else CLIPS
                ),
            ],
            check=True,
        )
        if "fast" not in sys.argv:
            rows = json.loads((folder / "live.json").read_bytes())
            control.validate_capture(rows, run_only="run" in sys.argv)
            for row in rows:
                control.require(
                    row["self"] == [0, 0], f"Self-contact: {row['style']} {row['i']}"
                )
            for i in range(0, len(rows), 24):
                for first, again in zip(
                    rows[i : i + 8], rows[i + 16 : i + 24], strict=True
                ):
                    for a, b in zip(first["data"], again["data"], strict=True):
                        for key in ("rim", "hem", "height", "width"):
                            control.require(
                                np.allclose(a[key], b[key], atol=1e-6, rtol=0),
                                "Remount: " + key,
                            )
