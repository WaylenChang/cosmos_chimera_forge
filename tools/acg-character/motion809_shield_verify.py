"""Measure the 809 geometry, event alignment, lunge, grip, and sweep handoff."""

from motion809_shield import (
    OUT,
    read,
    write,
    digest,
    np,
    geometry,
    mesh,
    load,
    fk,
    controls_before_rolls,
    unit,
)


def measure(q, n, row, length):
    e = row["event"] or 20
    j = 4 * e
    shaft = q["rotation"][:, :, 1]
    tip = q["origin"] + shaft * length
    reach = tip[:, 2] - q["hip"][:, 2]
    root = n["UpperChest"][:, :3, 3]
    if row["clip"].startswith("chr_def_"):
        station = np.clip(
            (root[:, 0] - q["origin"][:, 0])
            / np.where(abs(shaft[:, 0]) > 1e-8, shaft[:, 0], 1e-8),
            0,
            length,
        )
        blade = q["origin"] + station[:, None] * shaft
        point = blade - root
        return dict(
            guard=point[j].tolist(),
            guardStation=float(station[j]),
            length=float(length),
        )
    elbow = n["RightLowerArm"][:, :3, 3]
    arm = n["RightUpperArm"][:, :3, 3]
    wrist = n["RightHand"][:, :3, 3]
    knee = n["LeftLowerLeg"][:, :3, 3]
    thigh = n["LeftUpperLeg"][:, :3, 3]
    boot = n["LeftFoot"][:, :3, 3]
    trail = n["RightFoot"][:, :3, 3]

    def angle(a, b):
        return float(np.degrees(np.arccos(np.clip(unit(a[j]) @ unit(b[j]), -1, 1))))

    bladeSpeed = np.diff(tip[::4], axis=0) * 30
    speed = np.linalg.norm(bladeSpeed, axis=1)
    return dict(
        shaftAngle=angle(wrist - elbow, shaft),
        elbow=angle(elbow - arm, wrist - elbow),
        target=tip[j].tolist(),
        length=float(length),
        reach=float(reach[j]),
        maxReachTick=int(reach[::4].argmax()),
        maxReach=float(reach[::4].max()),
        speed=speed[e - 7 : e + 6].tolist(),
        speedTick=int(speed.argmax() + 1),
        step=float(boot[j, 2] - boot[j - 44, 2]),
        plant=float(boot[j, 2] - trail[j, 2]),
        knee=angle(knee - thigh, boot - knee),
        hipHeight=float(q["hip"][j, 1]),
        supportMotion=float(np.ptp(boot[j : j + 16, 2])),
        windup=tip[j - 12 : j + 1 : 4].tolist(),
        foot=boot[j].tolist(),
    )


def main():
    d, a, _ = load()
    g = geometry()
    before = controls_before_rolls()
    report = {}
    rows = read(OUT / "trial.json")
    checks = read(OUT / "checks.json")
    for row in rows:
        k = row["clip"]
        control, path = before[k]
        assert row == dict(
            control, folder="shield", file=row["file"], source=row["source"]
        )
        p = OUT / row["file"]
        assert digest(p) == checks[k]["source"] == row["source"]
        q = dict(np.load(p))
        old = dict(np.load(path))
        assert len(q["time"]) == 4 * row["frames"] + 1
        for key in old:
            if key in ("time", "mount", "left_mount", "Root") or any(
                name in key for name in ("Thumb", "Index", "Middle", "Ring", "Little")
            ):
                assert np.array_equal(q[key], old[key]), (k, key)
        n, _ = fk(d, a, q)
        error = 0
        for prefix, side in (("", "Right"), ("left_", "Left")):
            m = n[side + "Hand"] @ q[prefix + "mount"]
            error = max(
                error,
                float(abs(q[prefix + "rotation"] - m[:, :3, :3]).max()),
                float(abs(q[prefix + "origin"] - m[:, :3, 3]).max()),
            )
        assert error < 1e-6
        head, plate = mesh(g, row)
        variant = row.get("variant")
        name = {"medium": "axe", "short": "dagger"}.get(variant, variant or row["held"])
        oldhead = g[int(variant is not None)][name]
        result = measure(q, n, row, head[:, :, 1].max())
        baseline = measure(old, fk(d, a, old)[0], row, oldhead[:, :, 1].max())
        assert min(checks[k]["floor"]) > 0 and checks[k]["step"] < 15
        report[k] = dict(
            baseline=baseline, trial=result, source=row["source"], mountError=error
        )
        if k.startswith("chr_def_"):
            print(
                k,
                "guard",
                np.round(result["guard"], 3),
                round(result["guardStation"], 3),
            )
            continue
        if row["adventure"]:
            continue
        assert result["speedTick"] == row["event"]
        assert result["shaftAngle"] < 2 and result["elbow"] < 3.1
        assert abs(result["target"][0]) < 0.001
        if result["maxReachTick"] != row["event"]:
            print(
                k,
                "reach miss",
                result["maxReachTick"],
                round(1000 * (result["maxReach"] - result["reach"]), 3),
                flush=True,
            )
        if row.get("baseClip", k).endswith(("_sweep", "_dash", "_front")):
            assert (
                result["step"] > 0.37 and result["plant"] > 0.64 and result["knee"] > 76
            )
            print(
                k,
                round(result["step"], 3),
                round(result["plant"], 3),
                round(result["knee"], 1),
                round(result["reach"], 4),
                round(result["supportMotion"], 5),
            )
    assert len(report) == len(rows) == 44
    write(OUT / "reach.json", report)


if __name__ == "__main__":
    main()
