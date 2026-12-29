"""Paired 816C and 817 guard wrist and sword/shield contact checks."""

from motion816_stage import Study, HOME, STAGE, write, json, np
from motion817_guards import HANDS, world, apply, wrist, dot, length
from motion812_blades_check import triangle, test
from motion797_floor import hull
import sys

OUT = HOME.with_name("motion817") / "guards"


def both(s, k, q):
    table = s.track(k)
    W = world(q, s.b)
    for side, p in HANDS:
        H, P = W[side + "Hand"]
        if p + "mount" in table:
            T = np.asarray(table[p + "mount"]).reshape(4, 4).T
            yield H @ T[:3, :3], P + H @ T[:3, 3]


def cross(s, k, q, heads):
    (U, P), (V, Q) = both(s, k, q)
    shield = triangle(s.kit(530)["parts"]["shield"])
    part = s.kit(530)["parts"]["axe"]
    models = (
        {"axe": part}
        if s.menu[k]["stem"] == "axe_1h"
        else {
            n: v
            for n, v in heads.items()
            if (n in ("dagger", "wand")) == k.endswith("_short")
        }
    )
    results = {}
    for name, model in models.items():
        blade = triangle(model)
        hits = {}
        floors = []
        for R, T, o in ((U, P, model), (V, Q, s.kit(530)["parts"]["shield"])):
            floors.append(float((T[:, 1] + (R[:, 1] @ hull(o).T).min(1)).min() * 1000))
        for j in range(len(P)):
            count = test(blade @ U[j].T + P[j], shield @ V[j].T + Q[j])
            if count:
                hits[str(j / 4)] = int(count)
        results[name] = dict(keys=len(P), min_mm=floors, flags=hits)
    return results


def angles(s, k, q):
    W = world(q, s.b)
    e = (
        s.clips[k].get("extras", {}).get("events30", []) or [(len(q["time"]) - 1) // 8]
    )[0]
    row = {}
    for side, _ in HANDS:
        a = wrist(W, side)
        peaks = []
        for bone in ("UpperArm", "LowerArm", "Hand"):
            rot = q[side + bone]
            rot = rot / length(rot)[:, None]
            peaks.append(
                float(
                    np.degrees(
                        2 * np.arccos(abs(dot(rot[1:], rot[:-1])).clip(0, 1))
                    ).max()
                )
            )
        row[side] = dict(
            mean=float(a.mean()),
            peak=float(a.max()),
            event=float(a[4 * e]),
            tick=e,
            max_step=max(peaks),
        )
    return row


def run(target=None):
    s = Study(STAGE)
    apply(s)
    dest = Study(STAGE.with_name("motion" + target)) if target else s
    heads = {
        "sword": s.kit(548)["parts"]["sword"],
        **json.JSONDecoder().raw_decode(s.js.split("shield794=", 1)[1])[0],
    }
    rec = {}
    for k, q in s.edits.items():
        before = s.read(k)
        after = dest.read(k) if target else q
        row = rec[k] = dict(
            family=s.menu[k]["family"],
            before=angles(s, k, before),
            after=angles(s, k, after),
        )
        if "roll_right" in k:
            for source, label, pose in [(s, "before", before), (dest, "after", after)]:
                row[label]["gear"] = cross(source, k, pose, heads)
            print(
                k,
                [
                    (
                        name,
                        len(row["before"]["gear"][name]["flags"]),
                        len(result["flags"]),
                        np.round(result["min_mm"], 2),
                    )
                    for name, result in row["after"]["gear"].items()
                ],
            )
        elif s.menu[k]["family"] == "heavy":

            def polar(q):
                W = world(q, s.b)
                cols = []
                for side, _ in HANDS:
                    v = W[side + "Hand"][1] - q["origin"]
                    axis = q["rotation"][:, :, 1]
                    y = dot(v, axis)
                    cols.extend((y, length(v - y[:, None] * axis)))
                return np.array(cols)

            row["station_radius_delta_mm"] = float(
                abs(polar(before) - polar(after)).max() * 1000
            )
        elif s.menu[k]["stem"] in ("sword_1h", "dagger_wand_1h"):
            A, P = next(both(s, k, before))
            B, Q = next(both(dest, k, after))
            row["origin_delta_mm"] = float(length(P - Q).max() * 1000)
            row["axis_delta"] = float(length(A[:, :, 1] - B[:, :, 1]).max())
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / ((target or "proposal") + ".json"), rec)
    for family in ("heavy", "shield", "mobile"):
        pairs = [
            (r["before"][side], r["after"][side])
            for k, r in rec.items()
            if r["family"] == family and k.startswith("chr_def_")
            for side, _ in HANDS
        ]
        print(family, len(pairs) // 2)
        for metric in ("mean", "event", "peak", "max_step"):
            values = np.asarray([[v[metric] for v in pair] for pair in pairs])
            print(
                metric,
                values.mean(0),
                values.max(0),
                int(((values[:, 1] - values[:, 0]) > 0.01).sum()),
            )
    print(
        "Guard shift",
        max(r.get("origin_delta_mm", 0) for r in rec.values()),
        max(r.get("axis_delta", 0) for r in rec.values()),
        max(r.get("station_radius_delta_mm", 0) for r in rec.values()),
    )


if __name__ == "__main__":
    run(*sys.argv[1:])
