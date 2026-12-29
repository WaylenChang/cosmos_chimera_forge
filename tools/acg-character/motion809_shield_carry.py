"""Keep previously checked sources and publish four roll adjustments separately."""

from motion809_shield import (
    load,
    geometry,
    mesh,
    repair_roll,
    quat,
    tr,
    pulse,
    unit,
    chain,
    R,
    ART,
    OUT,
    SRC,
    read,
    write,
    np,
    digest,
    metrics,
    floor,
)
from motion809_shield_floor import missing


def carry():
    d, a, b = load()
    g = geometry()
    out = OUT / "before-extra-rolls"
    out.mkdir(exist_ok=True)
    for name in (
        "checks.json",
        "reach.json",
        "floor.json",
        "paired.json",
        "trial.json",
    ):
        p = out / name
        if not p.exists() and (OUT / name).exists():
            p.write_bytes((OUT / name).read_bytes())
    rows = read(out / "trial.json")
    assert rows == read(OUT / "trial.json"), "Use the newly built 42-row first pass"
    assert len(rows) == 42
    js = (SRC / "studio.js").read_text("utf8")
    clips = {c["name"]: c for c in d["animations"]}
    menu = read(ART / "motion797/room808b/menu.json")["actions"]
    checks = read(out / "checks.json")
    for k in ("chr_adv_sword_shield_guard_roll", "chr_adv_axe_1h_roll"):
        row, q = missing(d, a, js, clips[k], k, menu[k])
        np.savez(out / row["file"], **q)
        rows.append(dict(row, source=digest(out / row["file"])))
    for i, r in enumerate(rows):
        k = r["clip"]
        if k not in (
            "chr_adv_sword_shield_guard_roll",
            "chr_adv_axe_1h_roll",
            "chr_atk_sword_shield_guard_roll",
            "chr_atk_sword_1h_roll",
        ):
            continue
        before = (out if r["adventure"] else OUT) / r["file"]
        assert digest(before) == r["source"]
        q = dict(np.load(before))
        side, pr = ("Left", "left_") if r["adventure"] else ("Right", "")
        if r["adventure"]:
            repair_roll(q, b, r)
        else:
            # Raise the carried head slightly while the right shoulder leads
            # out of inversion. This also clears the selectable hammer head.
            t = q["time"] * 30
            n = chain(q, b, "Right")
            ray = n["RightHand"][1] - n["RightUpperArm"][1]
            axis = unit(np.cross(ray, [0, 1, 0]))
            delta = R.from_rotvec(
                axis * np.radians(6 * pulse(t, 23, 29, 35))[:, None]
            ).as_matrix()
            q["RightUpperArm"] = quat(
                tr(n["RightShoulder"][0]) @ delta @ n["RightUpperArm"][0]
            )
            q["RightHand"] = quat(
                tr(n["RightLowerArm"][0]) @ tr(delta) @ n["RightHand"][0]
            )
        mat, pt = chain(q, b, side)[side + "Hand"]
        q[pr + "rotation"] = mat @ q[pr + "mount"][:3, :3]
        q[pr + "origin"] = pt + mat @ q[pr + "mount"][:3, 3]
        v, s = mesh(g, r)
        m = metrics(q, b, r, v, s)
        alt = []
        if r["held"] == "sword":
            for variant in ("short", "wand", "medium", "hammer"):
                head, _ = mesh(g, dict(r, variant=variant))
                alt.append(float(floor(q, r, head, s)[0].min()))
        print(k, m["floor"], m["step"], alt, flush=True)
        assert m["step"] < 15 and min(m["floor"] + alt) > 0
        file = k + "-clear.npz"
        np.savez(OUT / file, **q)
        row = dict(r, file=file, source=digest(OUT / file))
        checks[k] = dict(
            m,
            source=row["source"],
            control=checks[k]["control"] if k in checks else r["source"],
        )
        rows[i] = row
    assert len(rows) == 44
    write(OUT / "checks.json", checks)
    write(OUT / "trial.json", rows)


if __name__ == "__main__":
    carry()
