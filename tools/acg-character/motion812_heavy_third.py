"""Clear the hammer at the knee and elbow without moving the parry contact."""

from motion812_heavy import (
    h,
    OUT as BASE,
    load,
    fit,
    wrist,
    rot,
    json,
    np,
    arms,
    mv,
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

PRIOR = BASE / "second"
OUT = BASE / "third"


def carry(q, r, v):
    t = q["time"] * 30
    M = q["rotation"]
    if r["clip"].endswith("parry"):
        weight = step(t, 12, 14) * (1 - step(t, 14, 18))
        turn = rot("y", 20 * weight)
        shift = 0
    else:
        weight = step(t, 26, 27) * (1 - step(t, 27, 28.75))
        turn = rot("y", -16 * weight)
        shift = 0
    pivot = sum(p[2] for p in arms(q).values()) * 0.5
    fit(q, turn @ M, pivot + mv(turn, q["origin"] - pivot) + shift, cap=0.367)


def build():
    OUT.mkdir(exist_ok=True)
    load()
    rows = json.loads((PRIOR / "trial.json").read_bytes())
    report = json.loads((PRIOR / "audit.json").read_bytes())
    old = json.loads((PRIOR / "skin.json").read_bytes())
    prior = json.loads((PRIOR / "focused.json").read_bytes())
    keys = [k for k, r in prior.items() if r["trial"]]
    assert len(keys) == 2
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
    checks = prior.copy()
    for r in rows:
        k = r["clip"]
        if k not in keys:
            continue
        q = dict(np.load(PRIOR / r["file"]))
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
        r.update(source=h.m.digest(fp), folder="heavy/third")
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
    if all(not r["trial"] for r in checks.values()) and all(
        report[k]["floor_mm"] >= 0 for k in keys
    ):
        h.write(OUT / "trial.json", rows)
        print("ALL FOCUSED SAMPLES CLEARED", flush=True)


if __name__ == "__main__":
    build()
