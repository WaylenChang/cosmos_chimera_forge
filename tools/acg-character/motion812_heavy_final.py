"""Five focused carry corrections after paired 812 heavy revision checks."""

from motion812_heavy import (
    h,
    OUT as BASE,
    load,
    fit,
    floor,
    wrist,
    json,
    np,
    arms,
    tr,
    mv,
    matrix,
    quat,
    smooth,
    chest,
    midpoint,
    swing,
    unit,
    step,
)
from motion812_heavy_revision import worst
from motion812_heavy_skin import (
    triangle,
    crossing,
    regions,
    hits,
    skin_mesh,
    linear,
    fk,
)

PRIOR = BASE / "revision"
OUT = BASE / "second"


def carry(q, r, v):
    t = q["time"] * 30
    M = q["rotation"]
    held = r["held"]
    if r["clip"].endswith("parry"):
        c, frame = chest(q)
        axis = unit(-frame[:, :, 0] + 4.0 * frame[:, :, 1])
        w = step(t, 2, 10) * (1 - step(t, 12, 16))
        A = h.slerp(M, swing(M[:, :, 1], axis) @ M, w)
        center = h.interpolate(
            q["origin"] + M[:, :, 1] * midpoint(v), c + [0, 0, 0.322], w
        )
        fit(q, A, center - A[:, :, 1] * midpoint(v), cap=0.367)
    else:
        hammer = held == "hammer"
        axis = unit(np.tile([-1, 0, 1.45 if hammer else 0.6], (len(t), 1)))
        w = step(t, 25, 29) * (1 - step(t, 31, 38))
        A = h.slerp(M, swing(M[:, :, 1], axis) @ M, w)
        pivot = sum(p[2] for p in arms(q).values()) * 0.5
        shift = (
            [0, -0.05, 0.20]
            if hammer
            else [0, 0.05, 0.09]
            if held == "banner"
            else [0, 0, 0.08]
        )
        origin = pivot + mv(A @ tr(M), q["origin"] - pivot) + w[:, None] * shift
        support = step(t, 20, 25) * (1 - step(t, 33, 39))
        origin += support[:, None] * [-0.012, 0.012, 0.165]
        if held == "banner":
            A = matrix(smooth(quat(A), 3.3))
            origin = smooth(origin, 3.3)
        fit(q, A, origin, cap=0.367)
        floor(q, r, v)


def build():
    OUT.mkdir(exist_ok=True)
    load()
    rows = json.loads((PRIOR / "trial.json").read_bytes())
    report = json.loads((PRIOR / "audit.json").read_bytes())
    old = json.loads((PRIOR / "skin.json").read_bytes())
    keys = [k for k, r in old.items() if r["trial"]]
    assert len(keys) == 5
    d, a = h.m.read((h.FITTING / "motion811") / h.m.MODEL)[1:]
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    digits = np.isin(
        bones,
        [
            n
            for n in names
            if any(
                p in n for p in ("Hand", "Index", "Middle", "Little", "Thumb", "Ring")
            )
        ],
    )
    keep = faces[~digits[faces].any(1)]
    checks = {}
    for r in rows:
        k = r["clip"]
        if k not in keys:
            continue
        q = dict(np.load(BASE / r["file"]))
        v = h.mesh(r)
        carry(q, r, v)
        info = report[k]
        info["arm_step"][1] = worst(q)
        info["station_error_mm"] = float(
            max(
                abs(wrist(q, s)[:, 1] * 1000 - info["station_mm"][s]).max()
                for s in h.SIDES
            )
        )
        info["floor_mm"] = float(h.elevation(q, v).min() * 1000)
        assert info["station_error_mm"] < 0.002
        print(k, info["arm_step"][1], info["floor_mm"], flush=True)
        fp = OUT / r["file"]
        np.savez(fp, **q)
        r.update(source=h.m.digest(fp), folder="heavy/second")
        ticks = sorted(
            set(old[k]["ticks"])
            | set(range(24, 35) if k.endswith("roll") else range(9, 21))
        )
        tri = triangle(h.kit[r["camera"]]["parts"][r["held"]])
        sub = {key: val[np.array(ticks) * 4] for key, val in q.items()}
        _, D = fk(d, a, sub)
        flags = {}
        for i, t in enumerate(ticks):
            pts = skin @ np.stack([D[n][i, :3].T for n in names]).reshape(-1, 3)
            count = {name: int(z) for name, z in hits(pts, blocks, tests).items()}
            tool = crossing((pts - sub["origin"][i]) @ sub["rotation"][i], keep, tri)
            if tool:
                count["weapon"] = int(tool)
            if count:
                flags[t] = count
        print(k, flags, flush=True)
        checks[k] = dict(ticks=ticks, trial=flags, source=r["source"])
        old[k].update(
            source=r["source"],
            trial={t: flag for t, flag in flags.items() if t in old[k]["ticks"]},
        )
        h.write(OUT / "focused.json", checks)
    h.write(OUT / "skin.json", old)
    h.write(OUT / "audit.json", report)
    h.write(OUT / "trial.json", rows)


if __name__ == "__main__":
    build()
