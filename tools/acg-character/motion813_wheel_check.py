"""Paired 812F and 813 mesh intersections, including every altered 120 Hz key."""

from motion813_wheel import Rig, OUT, FULL, m, np, read, write
from motion812_blades_check import (
    triangle,
    skin_mesh,
    fk,
    linear,
    regions,
    hits,
    crossing,
    test,
)


def check():
    rig = Rig()
    d, a = rig.doc, rig.a
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    skin = linear(names, x, j, w)
    bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    keep = {}
    for side in ["Left", "Right"]:
        hand = np.isin(
            bones,
            [
                n
                for n in names
                if n.startswith(side)
                and any(
                    joint in n
                    for joint in ["Hand", "Index", "Little", "Middle", "Ring", "Thumb"]
                )
            ],
        )
        keep[side] = faces[~hand[faces].any(1)]
    out = {}
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    for k in [FULL, FULL + "_short"]:
        row = rows[k]
        path = OUT / row["file"]
        assert m.digest(path) == row["source"]
        old = rig.poses[k]
        new = dict(np.load(path))
        ticks = np.arange(38 * 4, 45 * 4 + 1)
        assert np.all(
            np.isin(
                np.where((old["LeftUpperArm"] != new["LeftUpperArm"]).any(1))[0], ticks
            )
        )
        # Both finishes come directly from these keys in their own master.
        ending = rows[k.replace(FULL, FULL + "_finish")]
        with np.load(OUT / ending["file"]) as snippet:
            assert all(
                np.array_equal(new[f][37 * 4 :], snippet[f])
                for f in new
                if f != "time" and not f.endswith("mount")
            )
        parts = {s: triangle(rig.part(row, s)) for s in ("Right", "Left")}
        result = out[k] = dict(
            source=row["source"],
            control=rig.rows[k]["source"],
            ticks30=(ticks / 4).tolist(),
        )
        for label, poses in [("control_flags", old), ("trial_flags", new)]:
            q = {
                name: v[ticks]
                for name, v in poses.items()
                if v.ndim and len(v) == len(poses["time"])
            }
            _, delta = fk(d, a, q)
            flags = {}
            for i, t in enumerate(ticks):
                pts = skin @ np.stack([delta[n][i, :3].T for n in names]).reshape(-1, 3)
                counts = {key: int(v) for key, v in hits(pts, blocks, tests).items()}
                weapons = []
                for side, p in [("Right", ""), ("Left", "left_")]:
                    A = q[p + "rotation"][i]
                    origin = q[p + "origin"][i]
                    tri = parts[side]
                    count = crossing((pts - origin) @ A, keep[side], tri)
                    if count:
                        counts[side + "_weapon"] = int(count)
                    weapons.append(tri @ A.T + origin)
                count = test(*weapons)
                if count:
                    counts["weapons"] = int(count)
                if counts:
                    flags[str(t / 4)] = counts
            result[label] = flags
            print(k, label, len(ticks), flags, flush=True)
    write(OUT / "skin.json", out)


if __name__ == "__main__":
    check()
