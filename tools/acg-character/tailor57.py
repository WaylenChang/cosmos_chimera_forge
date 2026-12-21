"""Sweep stitched sections around the moving elbow, using 56g as load history."""

import tailor56 as control
from tailor56 import (
    BASE,
    CACHE,
    CLIPS,
    SPAN,
    C,
    J,
    ramp,
    norm,
    unit,
    np,
    sys,
    json,
    subprocess,
    sha,
)
from scipy.ndimage import gaussian_filter1d
from pathlib import Path


def sweep(x, frame, run, scale):
    if run:
        return relax(x, frame)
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
    # Rotate the pattern progressively from the fixed shoulder into the bend.
    phi = np.arctan2(n[..., 1:2], n[..., 2:3]) * (1 - ramp(16, 44, C)[..., None])
    angle = sign * np.pi * row + phi
    load = ramp(5, 56, C)[..., None]
    arm = 0.184
    reach = 0.055
    radius = reach / np.tan(theta / 2)
    # Follow the accelerating tip in the transported frame.
    across = -np.sin(theta) * t + np.cos(theta) * n
    tip = x[:, 0, 40, 56][:, None, None, None, :] - b

    def along(axis):
        return (tip * axis).sum(-1, keepdims=True)

    angle -= np.pi / 2 * (1 - ramp(16, 44, C)[..., None])
    free = (1 - np.cos(angle)) * 0.5
    height = (
        -0.061 * np.cos(angle)
        + load * free * (0.045 - 0.42 * along(across).clip(-0.15, 0)) * scale
    )
    width = (0.060 + 0.008 * load) * np.sin(angle)
    width += load * free * (-0.038 + 0.22 * along(v).clip(-0.05, 0.05))
    limit = 0.94 * radius + 0.35 * ramp(15, 0, C)[..., None] ** 2
    width = np.where(width > 0, limit * np.tanh(width / limit), width)
    travel = col * (arm + 0.113) + load * free * (
        0.25 * (along(d) - 0.113).clip(0, 0.20) + 0.085 * scale
    )
    s = travel - arm
    alpha = theta * np.clip(0.5 + 0.5 * s / reach, 0, 1)
    axis = -np.sin(alpha) * t + np.cos(alpha) * n
    height, width = width, -height
    p = b - reach * t + radius * n + (width - radius) * axis + height * v
    p += np.minimum(0, s + reach) * t + np.maximum(0, s - reach) * d
    w = ramp(-3, 30, C)[..., None]
    w = (w - w[0, 0]) / (1 - w[0, 0])
    delta = x[:, :, :, :1] - p[:, :, :, :1]
    p += delta * (1 - w)
    return tension(p, x, d)


def relax(x, frame):
    # The running elbow folds past the radius of the wrist opening.
    # Diffuse across both sewn edges before applying the arm support planes.
    x = x.astype(float)
    tube = np.concatenate([x[:, 0, :40], x[:, 1, 40:0:-1]], axis=1)
    wide = gaussian_filter1d(tube, 6.2, axis=1, mode="wrap")
    wide = gaussian_filter1d(wide, 6, axis=2, mode="nearest")
    wide = np.stack([wide[:, :41], wide[:, (-np.arange(41)) % 80]], axis=1)
    w = (ramp(5, 16, C) * (0.55 + 0.45 * ramp(40, 29, J)))[..., None]
    p = x + (wide - x) * w
    u = frame["upper"].reshape(2, 4, 4)
    a, b, c = np.einsum("aki,aji->kaj", frame["bones"] - u[:, 3:4, :3], u[:, :3, :3])
    a, b, c = [q[:, None, None, None, :] for q in (a, b, c)]
    for start, end, r in [(a, b, 0.046), (b, c + 0.4 * (c - b), 0.052)]:
        d = end - start
        vec = x - start
        normal = vec - d * np.clip(
            (vec * d).sum(-1, keepdims=True) / (d * d).sum(-1, keepdims=True), 0, 1
        )
        n = unit(normal)
        p += (
            np.maximum(
                0,
                np.minimum(r, norm(normal))
                - norm(normal)
                - ((p - x) * n).sum(-1, keepdims=True),
            )
            * n
            * (1 - ramp(10, 0, J) * ramp(52, 40, C))[..., None]
        )
    guard = unit(np.cross(a - b, c - b)) * np.array([1, -1])[:, None, None, None, None]
    p = tension(p, x, guard, True)
    # Protect the waist tabs from inward motion during area recovery.
    local = (
        np.einsum("afijc,acd->afijd", p, u[:, :3, :3])
        + (u[:, 3, :3] - frame["center"])[:, None, None, None, :]
    )
    clearance = 1 - ramp(0.22, 0.174, np.abs(local[..., 0:1])) * ramp(
        0.27, 0.19, local[..., 1:2]
    ) * ramp(0.22, 0.13, np.abs(local[..., 2:3]))
    return recover(p, x, guard, clearance)


def recover(p, x, guard, clearance):
    # Move neighbouring stitches together in the direction of increasing area.
    from tailor55 import area
    from scipy.ndimage import gaussian_filter

    load = (ramp(6, 18, C) * ramp(9, 16, J) * ramp(40, 34, J))[..., None]
    goal = area(x) * 0.97
    for _ in range(15):
        grad = np.zeros_like(p)
        for tri in (((0, 0), (1, 0), (0, 1)), ((1, 1), (0, 1), (1, 0))):
            idx = [
                (..., slice(10 + j, 40 + j), slice(k, 56 + k), slice(None))
                for j, k in tri
            ]
            a, b, c = [p[i] for i in idx]
            n = unit(np.cross(b - a, c - a)) * 0.5
            for i, d in zip(idx, (b - c, c - a, a - b)):
                grad[i] += np.cross(d, n)
        flow = gaussian_filter(grad, (0, 0, 2.1, 2.1, 0)) * load * clearance
        flow -= guard * np.minimum(0, (flow * guard).sum(-1, keepdims=True))
        den = (grad * flow).sum((-4, -3, -2, -1), keepdims=True)
        p += flow * np.clip((goal - area(p)) / np.maximum(den, 1e-7), 0, 0.6)
    return p


def tension(p, x, d, run=False):
    # Recover the sewn length with a single broad displacement on both faces.
    def length(q):
        return norm(np.diff(q[:, 0, 40], axis=1)).sum(1)[:, None, None, None, :]

    goal = length(x)
    if run:
        rail = p[:, 0, 40]
        edges = unit(np.diff(rail, axis=1))
        grad = np.zeros_like(rail)
        grad[:, 1:] += edges
        grad[:, :-1] -= edges
        grad = gaussian_filter1d(grad, 5, axis=1)
        grad *= (ramp(5, 17, C[0]) * ramp(56, 45, C[0]))[None, :, None]
        grad = grad[:, None, None]
        grad -= d * np.minimum(0, (grad * d).sum(-1, keepdims=True))
        flow = (
            grad
            / np.maximum(norm(grad).max(axis=3, keepdims=True), 1e-6)
            * 0.135
            * ramp(18, 40, J)[..., None]
        )
    else:
        flow = d * (ramp(15, 40, J) * ramp(22, 56, C))[..., None] * 0.09
    lo, hi = 0.0, 1.0
    for _ in range(16):
        amount = (lo + hi) * 0.5
        short = length(p + amount * flow) < goal
        lo, hi = np.where(short, amount, lo), np.where(short, hi, amount)
    return p + amount * flow


def build(dest, port):
    dest.mkdir(exist_ok=False)
    for m in CLIPS:
        for style in ("original", "alternate"):
            name = f"chr_{m}-{style}.bin"
            x = np.fromfile(control.ROOT / name, "<f4").reshape(-1, *SPAN)
            y = []
            for i, q in enumerate(x):
                with np.load(CACHE / f"{m}-{style}-{i}.npz") as frame:
                    y.append(
                        sweep(q, frame, m == "run", 1 if style == "original" else 1.075)
                    )
            y = np.array(y, dtype="<f4")
            assert np.isfinite(y).all() and np.array_equal(
                y[:, :, 0, [0, 40]], y[:, :, 1, [0, 40]]
            )
            print(
                name,
                np.percentile(
                    norm(np.diff(y[:, :, 0, 40], axis=-2)).sum(-2), [0, 50, 100]
                ).round(3),
            )
            y.tofile(dest / name)
    for name in [
        "studio.js",
        "verify.cjs",
        "amemori_sumiha.glb",
        "roen.glb",
        "yeh_chengxi.glb",
    ]:
        data = (control.ROOT / name).read_bytes()
        if name == "verify.cjs":
            data = data.replace(b"127.0.0.1:18420", f"127.0.0.1:{port}".encode())
        if name == "studio.js":
            data = data.replace("服裝候選 56".encode(), "服裝候選 57".encode())
        (dest / name).write_bytes(data)
    (dest / "stage.json").write_text(json.dumps(dict(port=port)))


if __name__ == "__main__":
    mode, trial, port = sys.argv[1:4]
    dest = BASE / f"tailor57{trial}-room"
    if mode == "build":
        from verify_sleeve56 import verify

        verify(live=False)
        build(dest, int(port))
    elif mode == "serve":
        control.ROOT = dest
        control.serve()

    elif mode == "inspect":
        import tempfile

        folder = Path(tempfile.mkdtemp(prefix="review57" + trial, dir=BASE))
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
                    "[0,12]",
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
                    dict(idle=16, walk=32, run=22)
                    if "fast" in sys.argv
                    else {"run": 22}
                    if "run" in sys.argv
                    else CLIPS
                ),
            ],
            check=True,
        )
