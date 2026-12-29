"""Audit unchanged 808B locomotion directly against the mounted 613 sockets."""

from motion809_dual import (
    STAGE,
    ROOT,
    OUT,
    read,
    write,
    fk,
    np,
    HANDS,
    load,
    save,
    curve,
    rig,
    quat,
    R,
    T,
)
from motion809_dual_check import tools, geometry
from motion794_mobile import group
import sys


def exported(doc, a):
    actions = read(ROOT / "room808b/menu.json")["actions"]
    props = group((STAGE / "studio.js").read_text("utf8"), 613)[2]["tracks"]
    for clip in doc["animations"]:
        k = clip["name"]
        if not k.startswith(("chr_adv_dual_", "chr_hit_dual_")):
            continue
        q = {}
        for ch in clip["channels"]:
            tar = ch["target"]
            key = (
                doc["nodes"][tar["node"]]["name"]
                if tar["path"] == "rotation"
                else "hip"
            )
            sam = clip["samplers"][ch["sampler"]]
            q[key] = a(sam["output"]).astype(float)
            q["time"] = a(sam["input"]).ravel().astype(float)
        t = props[k]
        nodes, _ = fk(doc, a, q)
        for p, s in HANDS:
            q[p + "mount"] = np.asarray(t[p + "mount"]).reshape(4, 4).T
            G = nodes[s + "Hand"] @ q[p + "mount"]
            q[p + "origin"] = G[:, :3, 3]
            q[p + "rotation"] = G[:, :3, :3]
        n = (len(q["time"]) - 1) // 4
        assert np.allclose(q["time"], np.arange(n * 4 + 1) / 120)
        row = dict(
            actions[k],
            clip=k,
            held=t["held"],
            events=[],
            sides=[],
            event=0,
            frames=n,
            template=k,
            folder="dual",
            file=k + ".npz",
        )
        yield row, q


def corrected_roll(doc, a, row, q, v):
    nodes, _ = fk(doc, a, q)
    f = q["time"] * 30
    for p, s in HANDS:
        peak = 15 if s == "Left" else 30
        tilt = curve(f, {peak - 5: 0, peak - 1: 9, peak: 11, peak + 2: 10, peak + 6: 0})
        hand = nodes[s + "Hand"][:, :3, :3]
        axis = rig.unit(np.cross((hand @ q[p + "mount"][:3, :3])[:, :, 1], [0, 1, 0]))
        delta = R.from_rotvec(axis * np.radians(tilt[:, None])).as_matrix()
        q[s + "Hand"] = quat(T(nodes[s + "LowerArm"][:, :3, :3]) @ delta @ hand)
    # Lead the recovery with the whole left arm. Reach ahead of the rising
    # knee and let the hand, handle and blade travel rigidly with the elbow.
    swing = curve(f, {27: 0, 30: 0.36, 33: 0.90, 35: 1, 37: 0.97, 40: 0.45, 45: 0})
    extra = (
        R.from_euler("z", swing[:, None] * 12, degrees=True).as_matrix()
        @ R.from_euler("x", -swing[:, None] * 31, degrees=True).as_matrix()
    )
    q["LeftUpperArm"] = quat(
        T(nodes["LeftShoulder"][:, :3, :3]) @ extra @ nodes["LeftUpperArm"][:, :3, :3]
    )
    updated = save(q, row, doc, a)
    report = geometry(updated, q, doc, a, v)
    print("repair", min(report["floor"].values()), len(report["pairs"]), flush=True)
    write(OUT / "roll.json", report)
    assert not report["pairs"] and min(report["floor"].values())[0] > 0
    if "--verify" not in sys.argv:
        entries = [r for r in read(OUT / "trial.json") if r["clip"] != row["clip"]]
        assert len(entries) == 33
        write(OUT / "trial.json", entries + [updated])
    return updated


def audit():
    doc, a = load()
    v = tools()
    result = {}
    for r, q in exported(doc, a):
        k = r["clip"]
        rep = geometry(r, q, doc, a, v)
        print(
            k,
            sorted(rep["floor"].items(), key=lambda x: x[1])[:3],
            len(rep["pairs"]),
            flush=True,
        )
        result[k] = rep
        if k == "chr_adv_dual_roll":
            if "--verify" in sys.argv:
                updated = next(
                    row for row in read(OUT / "trial.json") if row["clip"] == k
                )
                trial = dict(np.load(OUT / updated["file"]))
                report = geometry(updated, trial, doc, a, v)
                assert not report["pairs"] and min(report["floor"].values())[0] > 0
                write(OUT / "roll.json", report)
            else:
                corrected_roll(doc, a, r, q, v)
    write(OUT / "travel.json", result)


if __name__ == "__main__":
    audit()
