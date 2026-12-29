"""Check 801 source poses, directional geometry, grip and strike timing."""

from motion801_dual import (
    OUT,
    CONTROL,
    read,
    write,
    np,
    patch,
    m,
    fk,
    SPIN,
    FULL,
    START,
    LOOP,
    END,
    rig,
    sys,
)
import parts
import surfaces
import upper


def inspect():
    rows = read(OUT / "trial.json")
    data = {}
    _, d, a = m.read(CONTROL / m.MODEL)
    meshes = {
        k: parts.joint(group["left"])[0]
        for k, group in read(OUT / "parts.json").items()
    }
    for row in rows:
        k = row["clip"]
        if k in [START, LOOP, END]:
            continue
        path = OUT / row["file"]
        assert row["source"] == m.digest(path)
        q = dict(np.load(path))
        nodes, _ = fk(d, a, q)
        info = data[k] = {"sha256": row["source"], "events": []}
        floor = info["floor"] = {}
        for prefix, side in [("", "Right"), ("left_", "Left")]:
            M, o = q[prefix + "rotation"], q[prefix + "origin"]
            grip = nodes[side + "Hand"] @ q[prefix + "mount"]
            assert (
                np.max(abs(grip[:, :3, :3] - M)) < 1e-6
                and np.max(abs(grip[:, :3, 3] - o)) < 1e-6
            )
            tip = o + 0.3797 * M[:, :, 1]
            speeds = np.linalg.norm(np.diff(tip, axis=0), axis=1) * 120
            for key, v in meshes.items():
                h = o[:, 1] + (M[:, 1] @ v.T).min(1)
                if key not in floor or h.min() < floor[key][0]:
                    floor[key] = [round(float(h.min()), 4), side, h.argmin() / 4]
            for e, owner in zip(row["events"], row["sides"]):
                if owner != side:
                    continue
                j = e * 4
                align = rig.unit(tip[j] - tip[j - 1]) @ M[j, :, 2]
                info["events"].append(
                    dict(
                        side=side,
                        e=e,
                        alignment=round(float(align), 3),
                        speed=round(float(speeds[j - 1]), 2),
                        next=round(float(speeds[j : j + 4].mean()), 2),
                        peak=round(float(speeds[j - 15 : j + 8].max()), 2),
                        peak_tick=(j - 14 + speeds[j - 15 : j + 8].argmax()) / 4,
                    )
                )
            if k in [SPIN, FULL]:
                i, j = (27 * 4, 45 * 4) if k == SPIN else (21 * 4, 37 * 4)
                r = np.s_[i : j + 1]
                metrics = info[side] = {}
                for key, point in [
                    ("twin", [0, 0.3797, 0]),
                    ("sword", [0, 0.8243, 0]),
                    ("hammer", [0, 0.34, 0.117]),
                    ("axe", [0, 0.57, 0.19]),
                ]:
                    p = o[r] + M[r] @ point - q["hip"][r]
                    tangent = rig.unit(p[2:] - p[:-2])
                    z = M[i + 1 : j, :, 2]
                    metrics[key] = round(float((tangent * z).sum(1).min()), 4)
                fore = rig.unit(
                    nodes[side + "Hand"][r, :3, 3] - nodes[side + "LowerArm"][r, :3, 3]
                )
                metrics["shaft_error_deg"] = round(
                    float(
                        np.rad2deg(
                            np.arccos(np.clip((M[r, :, 1] * fore).sum(1), -1, 1))
                        ).max()
                    ),
                    2,
                )
                print(side, metrics)
        print(k, min(floor.items(), key=lambda x: x[1][0]), info["events"])
    write(OUT / "review.json", data)


def main():
    rows = read(OUT / "trial.json")
    cases = {r["clip"]: r for r in rows if r["clip"] not in [START, LOOP, END]}
    if "pairs" in sys.argv:
        with patch.object(parts, "OUT", OUT):
            parts.pairs(read(OUT / "parts.json"))
    if "surfaces" in sys.argv:

        def ticks(*args):
            if "sample" not in options:
                return range(*args)
            if args == (-5, 6):
                return [-2, 0, 2]
            if len(args) == 3 and args[-1] == 4:
                return range(0, args[1], 64)
            return range(*args)

        options = sys.argv[1:]
        with (
            patch.multiple(surfaces, OUT=OUT, BASE=CONTROL, CONFIG=cases),
            patch.object(sys, "argv", [sys.argv[0]]),
            patch.object(surfaces, "range", ticks, create=True),
        ):
            surfaces.main()
    if "upper" in sys.argv:
        with patch.multiple(upper, OUT=OUT, BASE=CONTROL, CONFIG=cases):
            upper.main()
    if len(sys.argv) == 1 or "inspect" in sys.argv:
        inspect()


if __name__ == "__main__":
    main()
