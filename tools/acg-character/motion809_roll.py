"""Repair two enlarged lateral-roll carries without altering the supported tumble."""

from motion809_shield import (
    chain,
    unit,
    np,
    load,
    OUT,
    read,
    write,
    R,
    tr,
    quat,
    pulsebox,
    fk,
    geometry,
    mesh,
    metrics,
    digest,
    floor,
    controls_before_rolls,
)
from motion807_shield_check import skin_mesh, linear, crossing, regions, hits, test

d, a, b = load()
g = geometry()
names, x, _, _, faces, j, w = skin_mesh(d, a)
skin = linear(names, x, j, w)
bb = np.asarray(names)[j[np.arange(len(w)), w.argmax(1)]]
rows = [r for r in read(OUT / "trial.json") if r["clip"].startswith("chr_adv_")]


def keep(side):
    hand = np.isin(
        bb,
        [
            b
            for b in names
            if b.startswith(side)
            and any(
                p in b for p in ("Hand", "Index", "Little", "Middle", "Ring", "Thumb")
            )
        ],
    )
    return faces[~hand[faces].any(1)]


def sk(q, ticks):
    raw = {k: v[ticks] for k, v in q.items() if "mount" not in k}
    n, dt = fk(d, a, raw)
    inv = (
        np.stack([dt[b][:, :3] for b in names], 1)
        .transpose(0, 1, 3, 2)
        .reshape(len(ticks), -1, 3)
    )
    return n, [skin @ p for p in inv]


def open_arm(q, side):
    # Bring the entire forearm forward. The wrist counter-rotation keeps the
    # full-size head in its original world orientation and the same hand grip.
    n = chain(q, b, side)
    prefix = "left_" if side == "Left" else ""
    reach = n[side + "Hand"][1] - n[side + "UpperArm"][1]
    t = q["time"] * 30
    amount = (
        pulsebox(t, 22, 28, 37, 46) if side == "Left" else pulsebox(t, 6, 13, 23, 31)
    )
    axis = unit(np.cross(reach, [0, 0, 1]))
    u = axis * np.radians(22 * amount)[:, None]
    delta = R.from_rotvec(u).as_matrix()
    q[side + "UpperArm"] = quat(
        tr(n[side + "Shoulder"][0]) @ delta @ n[side + "UpperArm"][0]
    )
    q[side + "Hand"] = quat(
        tr(n[side + "LowerArm"][0])
        @ R.from_rotvec(-u).as_matrix()
        @ n[side + "Hand"][0]
    )
    mat, pt = chain(q, b, side)[side + "Hand"]
    q[prefix + "rotation"] = mat @ q[prefix + "mount"][:3, :3]
    q[prefix + "origin"] = pt + mat @ q[prefix + "mount"][:3, 3]


def check(q, side, verts, ticks, body):
    pr = "left_" if side == "Left" else ""
    out = {}
    for pose, i in enumerate(ticks):
        tri = verts @ q[pr + "rotation"][i].T + q[pr + "origin"][i]
        count = crossing(body[pose], faces_by[side], tri)
        if count:
            out[str(i / 4)] = int(count)
    return out


faces_by = {side: keep(side) for side in ("Left", "Right")}


def compare():
    dest = OUT.parent / "rollC"
    dest.mkdir(exist_ok=True)
    blocks, tests = regions(names, faces, j, w, x)
    control = controls_before_rolls()
    corrected = []
    results = {}
    for r in rows:
        k = r["clip"]
        assert digest(OUT / r["file"]) == r["source"]
        old = dict(np.load(OUT / r["file"]))
        q = dict(old)
        open_arm(q, "Left")
        if r["held"] == "axe":
            open_arm(q, "Right")
        v, s = mesh(g, r)
        m = metrics(q, b, r, v, s)
        assert m["step"] < 6 and min(m["floor"]) > 0
        grips = {}
        for pre in ["", "left_"]:
            assert np.array_equal(old[pre + "mount"], q[pre + "mount"])
            err = float(np.abs(q[pre + "rotation"] - old[pre + "rotation"]).max())
            assert err < 1e-6
            grips[pre + "orientation_error"] = err
        alt = {}
        if r["held"] == "sword":
            for variant in ("short", "wand", "medium", "hammer"):
                head, _ = mesh(g, dict(r, variant=variant))
                alt[variant] = float(floor(q, r, head, s)[0].min())
                assert alt[variant] > 0
        report = dict(
            control=r["source"],
            max_step=m["step"],
            floor=m["floor"],
            alternate_floor=alt,
            **grips,
        )
        ticks = np.arange(0, len(q["time"]), 4)
        assert len(ticks) == r["frames"] + 1
        original, base = control[k]
        assert digest(base) == original["source"]
        for tag, raw, tools in [
            ("808B", dict(np.load(base)), (g[0][r["held"]], g[0]["shield"])),
            ("809B", old, (v, s)),
            ("809C", q, (v, s)),
        ]:
            _, body = sk(raw, ticks)
            right, left = tools
            report[tag] = dict(
                right=check(raw, "Right", right, ticks, body),
                left=check(raw, "Left", left, ticks, body),
            )
            other = {}
            for pose, i in enumerate(ticks):
                problem = {
                    name: int(num)
                    for name, num in hits(body[pose], blocks, tests).items()
                }
                rc = right @ raw["rotation"][i].T + raw["origin"][i]
                lc = left @ raw["left_rotation"][i].T + raw["left_origin"][i]
                n = test(rc, lc)
                if n:
                    problem["tool_shield"] = int(n)
                if problem:
                    other[str(i / 4)] = problem
            report[tag]["other"] = other
            print(k, tag, report[tag], flush=True)
        assert not any(report["809C"].values())
        path = dest / (k + ".npz")
        np.savez(path, **q)
        corrected.append(dict(r, folder=dest.name, file=path.name, source=digest(path)))
        report.update(source=digest(path), ticks=ticks.tolist(), ticks_per_second=120)
        results[k] = report
        write(dest / "checked.json", results)
    assert len(corrected) == 2
    write(dest / "trial.json", corrected)


if __name__ == "__main__":
    compare()
