"""Skinned full surface and held geometry, using actual glTF interpolation."""

from motion691_body import generate, h, np, R, OUT, TARGET, CLIP, EVENT, json
from motion449_check import geometry, tool_hits, paint
from motion666_roll import contacts, points, sample
import motion430_skin as sk
from PIL import Image


def validate(div=1, subset=False):
    rig, p, stats = generate()
    d, a, order, inv, b, parent, hands = rig
    mesh = contacts(d, a)
    names, x, c, f, j, w, groups = mesh
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    from collections import Counter

    lab = np.array([Counter(k).most_common(1)[0][0] for k in labels[f]])
    n = 108 * div + 1
    q = {(k, "rotation"): v for k, v in p.items() if k in inv}
    q["Hips", "translation"] = p["hip"]
    world = h.pose(d["nodes"], order, sample(q, 109, div), n)
    skin, mat = points(world, inv, mesh)
    matrices = {}
    surfaces = {}
    for side, prefix in [("Right", ""), ("Left", "left_")]:
        mat = world[side + "Hand"] @ p[prefix + "mount"]
        assert np.abs(mat[::div, :3, :3] - p[prefix + "rotation"]).max() < 2e-6
        assert np.abs(mat[::div, :3, 3] - p[prefix + "origin"]).max() < 2e-6
        matrices[side] = mat
        v, _, _, ix, _ = geometry(side)
        surfaces[side] = (
            v @ mat[:, :3, :3].transpose(0, 2, 1) + mat[:, None, :3, 3],
            ix,
        )
    hits = {}
    lows = {}
    # Compare actual ground, grip, strike and approach on native keys.
    if not subset:
        cached = np.load(OUT / "body" / f"{CLIP}_109.npz")
        assert all(np.array_equal(v, cached[k]) for k, v in p.items())
    sword = matrices["Right"]
    rel = TARGET - sword[:, :3, 3]
    dep = (rel * sword[:, :3, 1]).sum(1).clip(0.160, 0.862)
    miss = np.linalg.norm(rel - dep[:, None] * sword[:, :3, 1], axis=1)
    event = 4 * EVENT * div
    assert np.argmin(miss) == event and miss[event] < 0.005
    assert np.array_equal(np.flatnonzero(miss[::div] < 0.05), [event // div])
    path = sword[:, :3, 3] + dep[event] * sword[:, :3, 1]
    velocities = (path[2:] - path[:-2]) * 60 * div
    probe = slice(event - 1 - div, event + div)
    v = velocities[probe]
    local = np.einsum(
        "nji,nj->ni",
        sword[event - div : event + div + 1, :3, :3],
        v / np.linalg.norm(v, axis=1)[:, None],
    )
    assert local[:, 0].min() > 0.90 and v[:, 0].min() > 0
    result = dict(
        samples=n,
        hit_offset_mm=1000 * float(miss[event]),
        blade_depth_mm=1000 * float(dep[event]),
        edge_alignment=local[:, 0].tolist(),
        velocity_mps=v[div].tolist(),
        peak_steps_deg={},
        feet_mm={},
    )
    for k in q:
        if k[1] == "rotation":
            u = R.from_quat(q[k])
            result["peak_steps_deg"][k[0]] = float(
                np.max(np.degrees((u[1:] * u[:-1].inv()).magnitude()))
            )
    for side in h.SIDES:
        foot = world[side + "Foot"] @ inv[side + "Foot"]
        sole = foot[:, :3, :3] @ x[groups[side + "Sole"]].T + foot[:, :3, 3:4]
        result["feet_mm"][side] = dict(
            minimum=float(sole[:, 1].min() * 1000),
            drift=float(np.linalg.norm(sole - sole[0], axis=1).max() * 1000),
        )
    for s, (geom, _) in surfaces.items():
        lows[s] = float(geom[:, :, 1].min())
    result["tool_floor_m"] = lows
    assert min(lows.values()) > 0.05
    print(
        "hit",
        result["hit_offset_mm"],
        result["edge_alignment"],
        "feet",
        result["feet_mm"],
        flush=True,
    )
    selected = np.array([0, 7, 9, 11, 12, 13, 15, 17, 20, 23, 27]) * 4 * div
    cache = (
        sk.ART
        / "motion430/skin"
        / ("raster_" + sk.sha256(sk.C.encode()).hexdigest()[:12])
    )
    assert all(cache.with_suffix(s).exists() for s in (".c", ".dll"))
    raster = sk.renderer()
    sk.W = sk.H = 215
    sheet = Image.new("RGB", (len(selected) * sk.W, 7 * sk.H))
    for i in selected if subset else range(n):
        v = skin(i) * 1000
        if i in selected:
            paint(
                raster,
                sheet,
                int(np.flatnonzero(i == selected)[0]),
                i,
                v,
                f,
                surfaces,
                matrices,
            )
        xyz = v[f]
        lo, hi = xyz.min(1), xyz.max(1)
        z = {}
        for s, (geom, idx) in surfaces.items():
            obj = geom[i]
            near = ((lo <= obj.max(0) * 1000) & (hi >= obj.min(0) * 1000)).all(1)
            cross = tool_hits(v, f[near], lab[near], obj, idx)
            if cross:
                z[s] = dict(cross)
        u, idx = surfaces["Left"]
        y, jx = surfaces["Right"]
        if tool_hits(u[i] * 1000, idx, ["shield"] * len(idx), y[i], jx):
            z["pair"] = True
        if z:
            hits[float(i / (4 * div))] = z
    sheet.save(OUT / "sweep.jpg", quality=93)
    print(hits, flush=True)
    if not subset:
        result["crossings"] = hits
        (OUT / "validation.json").write_text(json.dumps(result, indent=2))
        assert not hits


if __name__ == "__main__":
    import sys

    validate(subset="--subset" in sys.argv)
