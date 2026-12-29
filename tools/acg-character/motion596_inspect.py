"""Dense replay, retained grip error, in-frame release and ground protection."""

from motion596_check import ITEMS, load, OUT, SPEC, dist, R, np, json
from motion596_body import prop, require
from motion430_axe import tool_hits


def measure(name):
    n, k = ITEMS[name]
    report = {}
    for step in [4, 1]:
        data, w, skin, f, labels, q, xyz, rot = load(name, step, 4)
        key = k * 16
        hand = w["RightHand"]
        handle = np.linalg.inv(hand[0]) @ np.r_[xyz[0], 1]
        error = float(
            np.linalg.norm(
                (hand[: key + 1] @ handle)[:, :3] - xyz[: key + 1], axis=1
            ).max()
            * 1000
        )
        high = max(
            (
                float(
                    np.rad2deg(
                        (R.from_quat(u[:-1]).inv() * R.from_quat(u[1:])).magnitude()
                    ).max()
                ),
                bone,
            )
            for bone, u in q.items()
        )
        report[str(len(data["time"]))] = dict(grip_mm=error, peak_step=high)
    core, col, tri = prop.geometry()[name]
    positions = (
        prop.turn(core, np.arange(len(xyz)) / 16)
        if name == "cube"
        else np.tile(core, (len(xyz), 1, 1))
    )
    min_y = (
        (positions @ rot.transpose(0, 2, 1) + xyz[:, None]).reshape(-1, 3)[:, 1].min()
    )
    report.update(
        launch=xyz[key].tolist(),
        end=xyz[-1].tolist(),
        min_ground_clearance=float(min_y),
    )
    require(min_y > 0 and np.all(np.diff(xyz[key:, 2]) > 0), "Flight error")
    # All nominal contacts, in-betweens through release and unlock.
    hits = {}
    records = []
    for i in sorted(
        set(
            list(range(0, key, 4))
            + list(range(key - 16, key + 18))
            + (list(range(81)) if name == "cube" else [])
        )
    ):
        local = (skin(i) - xyz[i]) @ rot[i] * 1000
        bounds = np.array(SPEC[name][1]) + 3
        test = (np.abs(local) < bounds + 8).all(1)[f].any(1)
        cross = tool_hits(local, f[test], labels[test], positions[i], tri)
        if cross:
            hits[str(i / 16)] = dict(cross)
        records.append((i / 16, float(dist(local, name).min())))
    report.update(
        triangle_hits=hits,
        samples=len(records),
        minimum_box_or_sphere=min(records, key=lambda r: r[1]),
    )
    print(name, str(report)[:540], flush=True)
    return report


if __name__ == "__main__":
    result = {name: measure(name) for name in ITEMS}
    (OUT.parent / "validation.json").write_text(
        json.dumps(result, indent=2), encoding="utf8"
    )
