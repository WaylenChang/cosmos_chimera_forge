"""Reopen every relevant 813B mobile take and measure the actual weapon frame."""

from functools import lru_cache
import motion812_ranged as rig
from motion812_ranged import np, world, HANDS
from motion814_stage import HOME, src, m, read, write
from motion810_grips import pose
from motion807_stage import catalog, profile


def check(stage=src.STAGE, out=HOME):
    js = (stage / "studio.js").read_text("utf8")
    _, d, get = m.read(stage / m.MODEL)
    rig.b = rig.h.b = profile(d, get)
    rig.clips = {c["name"]: c for c in d["animations"]}
    rig.d, rig.a = d, get
    rig.weapons = rig.Weapons.__new__(rig.Weapons)
    rig.weapons.js = js
    rig.actions = {
        k: r for k, r in catalog(js, "combat794")[2].items() if r["family"] == "mobile"
    }
    lookup = lru_cache(None)(rig.ref)
    info = {
        r["clip"]: r
        for r in read(src.parent.OUT / "trial.json")
        if r["family"] == "mobile"
    }
    report = dict(carry={}, guard={}, attacks={})
    for k in dict.fromkeys([*rig.actions, *info]):
        if k.startswith("chr_atk_"):
            r = info[k]
            q = pose(d, get, rig.clips[k])
            rec = report["attacks"][k] = rig.measure(q, r)
            w = world(q, rig.b)
            # Distinguish a true reversal from a near-zero interval inside the release.
            s = "Left" if r["stem"].endswith("_l") or r["camera"] == 446 else "Right"
            hz = round(1 / q["time"][1])
            tick = hz // 30
            j = r["event"] * tick
            p = w[s + "Hand"][1]
            vel = np.linalg.norm(np.diff(p, axis=0), axis=1) * hz
            rec["near_event"] = vel[max(0, j - 2 * tick) : j + 2 * tick].tolist()
            rec["isolated_dips"] = int(
                np.count_nonzero(
                    (vel[1:-1] < 0.30 * np.minimum(vel[:-2], vel[2:]))
                    & (np.minimum(vel[:-2], vel[2:]) > 0.1)
                )
            )
            continue
        if k not in rig.actions:
            rig.actions[k] = info[k]
        r, q, t = rig.get(k)
        ref = lookup(r["stem"])
        report["carry"][k] = rig.nonattack(q, r, ref)
        if not k.startswith("chr_def_"):
            continue
        w = world(q, rig.b)
        chest = 0.4 * w["Chest"][1] + 0.6 * w["Neck"][1]
        axes = w["UpperChest"][0] @ rig.b["UpperChest"][:3, :3].T
        j = (r["event"] or r["frames"] // 2) * 4
        row = report["guard"][k] = []
        for side, prefix in HANDS if r["camera"] == 612 else HANDS[:1]:
            a, p, mid = rig.weapons.mounted(r, w, side, prefix, len(q["time"]))
            idx = 2 if r["camera"] in (605, 609, 612, 619) or r["held"] == "gun" else 1
            offset = axes[j].T @ (p[j] + a[j] @ mid - chest[j])
            row.append(
                dict(
                    hand=side,
                    center_mm=float(np.linalg.norm(offset[:2]) * 1000),
                    depth_mm=float(offset[2] * 1000),
                    axis_deg=float(
                        np.rad2deg(np.arcsin(abs(a[j, :, idx] @ axes[j, :, 2])))
                    ),
                )
            )
    write(out / "mobile.json", report)
    print({k: len(v) for k, v in report.items()})
    print("Worst grip mm", max((max(v), k) for k, v in report["carry"].items()))
    for key in ("center_mm", "axis_deg"):
        print(key, max((x[key], k) for k, v in report["guard"].items() for x in v))
    print(
        "Min lead",
        min(
            (v["opposite_foot_lead_mm"], k)
            for k, v in report["attacks"].items()
            if "opposite_foot_lead_mm" in v
        ),
    )
    print(
        "Dips",
        [
            (k, v["isolated_dips"])
            for k, v in report["attacks"].items()
            if v["isolated_dips"]
        ],
    )
    return report


if __name__ == "__main__":
    check()
