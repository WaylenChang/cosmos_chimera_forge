from motion817_stage import c, STAGE, HOME, write
from motion818_heavy import (
    apply,
    h,
    AXES,
    hull,
    np,
    grips,
    BONES,
    TAIL,
    downward,
)
from motion814_heavy import check
from motion815_heavy import saved
from motion813_hammer import (
    triangle,
    skin_mesh,
    linear,
    skin_fk,
)
import sys

root = HOME.with_name("motion818") / "heavy"
root.mkdir(parents=True, exist_ok=True)
s = c.Study(STAGE)
apply(s)
rows = {}
for k, q in s.edits.items():
    r = s.menu[k]
    stem = r["stem"]
    old = s.read(k)
    v = hull(s.kit(r["camera"])["parts"][s.track(k)["held"]])
    x = check(q, dict(clip=k, event=1, frames=2), v, saved(stem))
    g = grips(q)
    stats = rows[k] = dict(
        wrist={d: a["wrist_deg"] for d, a in x["grips"].items()},
        floor_mm=x["floor_mm"],
        step=x["worst"],
    )
    rear, front = [g[d][0][:, 1] for d in ("Left", "Right")]
    stats.update(
        rear_error_mm=float(1000 * abs(rear - TAIL).max()),
        front_change_mm=float(1000 * abs(front - grips(old)["Right"][0][:, 1]).max()),
        front_mm=[float(1000 * front[i]) for i in (0, -1)],
    )
    if k.startswith("chr_atk_"):
        events = s.clips[k]["extras"]["events30"]
        idx = 4 * np.array(events)
        stats.update(
            hit_mm=(1000 * front[idx]).tolist(),
            event_shift_mm=float(
                1000
                * np.linalg.norm(q["origin"][idx] - old["origin"][idx], axis=1).max()
            ),
        )
        if downward(k):
            i = idx[0] + 32
            stats["low_mm"] = (
                (1000 * h.elevation(q, v)[i : i + 33 : 4]).round(4).tolist()
            )
            stats["return_mm"] = (1000 * front[i : i + 33 : 4]).round(4).tolist()
            print(k, stats["low_mm"], flush=True)
    if k in s.routes:
        route = s.routes[k]
        i = route["offset"] * 4
        n = route["tick"] * 4 + 1
        p = s.edits[route["from"]]
        stats["prefix"] = float(
            max(
                abs(q[b][:n] - p[b][i : i + n]).max()
                for b in (*BONES, "origin", "rotation")
            )
        )
for a in ("rear_error_mm", "front_change_mm", "event_shift_mm", "prefix"):
    print(a, max((r.get(a, 0), k) for k, r in rows.items()), flush=True)
print("min", min((r["floor_mm"], k) for k, r in rows.items()))
print("step", max((r["step"][1], k) for k, r in rows.items()))
print("wrist", max((max(r["wrist"].values()), k) for k, r in rows.items()))
write(root / (sys.argv[1] + ".json"), rows)
names, x, _, _, faces, j, w = skin_mesh(s.d, s.a)
bones = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
hand = np.isin(
    bones,
    [
        n
        for n in names
        if n.startswith("Right")
        and any(b in n for b in ("Hand", "Index", "Thumb", "Little", "Middle", "Ring"))
    ],
)
print(
    "Hand",
    hand.sum(),
    [
        n["name"]
        for n in s.d["nodes"]
        if "mesh" in n and ("glov" in n["name"].lower() or "hand" in n["name"].lower())
    ],
    flush=True,
)
skin = linear(names, x[hand], j[hand], w[hand])
result = {}
for k, q in s.edits.items():
    r = s.menu[k]
    part = s.kit(r["camera"])["parts"][s.track(k)["held"]]
    tri = triangle(part)
    head = tri[tri[:, :, 1].min(1) > 0.45]
    inc = 5 if k.startswith("chr_atk_") else 13
    sample_ids = np.arange(0, len(q["time"]), inc)
    _, D = skin_fk(s.d, s.a, {name: z[sample_ids] for name, z in q.items()})
    axial = []
    for i, t in enumerate(sample_ids):
        pts = skin @ np.stack([D[n][i, :3].T for n in names]).reshape(-1, 3)
        axial.append(np.max((pts - q["origin"][t]) @ q["rotation"][t, :, 1]))
    result[k] = dict(
        count=len(sample_ids),
        min_gap_mm=float(1000 * (head[:, :, 1].min() - max(axial))),
        worst_tick=float(sample_ids[np.argmax(axial)] / 4),
    )
for stem in AXES:
    print(
        stem,
        min(
            (r["min_gap_mm"], k) for k, r in result.items() if s.menu[k]["stem"] == stem
        ),
        flush=True,
    )
write(root / (sys.argv[1] + "-skin.json"), result)
