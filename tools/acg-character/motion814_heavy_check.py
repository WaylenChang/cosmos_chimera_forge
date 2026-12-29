"""Reopen native keys and test the changed guard, roll, impact and travel windows."""

from motion814_heavy import load, read, write, digest, OUT, np, h, ref, check
from motion813_hammer import Scan


def verify():
    rows = read(OUT / "trial.json")
    audit = read(OUT / "audit.json")
    data, d, a = load()
    sockets = ref(data)
    sockets["blade"] = sockets["sword"]
    scans = {}
    flags = {}
    grip = []
    metrics = []
    for r in rows:
        k = r["clip"]
        rr, src = data[k]
        path = OUT / r["file"]
        assert digest(path) == r["source"]
        with np.load(path) as arc:
            q = {name: arc[name] for name in src}
        assert all(
            rr[n] == r[n] for n in ("events", "event", "camera", "frames", "template")
        )
        assert np.array_equal(q["time"], src["time"])
        v = h.mesh(r)
        entry = audit[k]
        if "before" in entry:
            old = entry["before"]
            new = entry["after"]
            assert (
                new["jerk_peak"] < old["jerk_peak"]
                and new["jerk_rms"] < old["jerk_rms"]
            ), k
            metrics.append(
                [old["jerk_peak"], new["jerk_peak"], old["jerk_rms"], new["jerk_rms"]]
            )
        else:
            result = check(q, r, v, sockets[r["held"]])
            for side, g in result["grips"].items():
                grip.append([g["drift_mm"], g["drift_deg"]])
        ticks = {
            "chr_def_axe_2h_parry": [7, 9, 12, 15, 18],
            "chr_adv_banner_2h_roll": [13, 15, 17, 18, 27, 33],
            "chr_atk_axe_hammer_2h_front": [6, 14, 24, 31, 34, 35, 36, 45, 55],
            "chr_atk_spear_2h_dash": [30, 31, 32, 33],
            "chr_atk_axe_2h_front": [14, 35, 45],
            "chr_atk_spear_2h_whirlwind": [80, 81, 82, 83],
            "chr_atk_sword_2h_front": [34, 35, 36],
            "chr_adv_axe_hammer_2h_run": [0, 16, 33, 49],
            "chr_def_axe_hammer_2h_guard": [4, 7, 24, 27, 44],
            "chr_def_axe_2h_guard": [4, 7, 24, 27, 44],
            "chr_adv_scythe_roll": [18, 28, 32, 34],
            "chr_adv_spear_2h_roll": [18],
            "chr_adv_staff_2h_roll": [18],
        }.get(k)
        if ticks:
            key = (r["camera"], r["held"])
            if key not in scans:
                scans[key] = Scan(d, a, r)
            scan = scans[key]
            ticks = np.asarray(ticks)
            assert len(q["time"]) == 4 * r["frames"] + 1
            trial = scan.audit(q, ticks * 4)
            control = scan.audit(src, ticks * 4)
            flags[k] = dict(
                source=r["source"], ticks=ticks.tolist(), trial=trial, control=control
            )
            print(k, trial, control, flush=True)
            write(OUT / "sampled.json", flags)
    report = dict(
        reviewed=len(audit),
        changed=len(rows),
        keys=sum(audit[r["clip"]]["keys"] for r in rows),
        attacks=len(metrics),
        non_attacks=len(grip) // 2,
        peak_mm_deg=np.amax(grip, axis=0).tolist(),
        jerk_peak_and_rms_before_after_mean=np.mean(metrics, axis=0).tolist(),
        min_ground_mm=min(x["floor_mm"] for x in audit.values()),
        dash={
            k: e["left_minus_right_mm"]
            for k, e in audit.items()
            if "left_minus_right_mm" in e
        },
        defense={
            k: [e["front_mm"], e["local_mm"], e["axis_dot"]]
            for k, e in audit.items()
            if "front_mm" in e
        },
        sampled=sum(len(x["ticks"]) for x in flags.values()),
        scope="Native samples. Weapon contact excludes hands and fingers. No dressed playback, continuous contact, physics performance or visual acceptance.",
    )
    write(OUT / "check.json", report)
    print({k: v for k, v in report.items() if k not in ("dash", "defense")})


if __name__ == "__main__":
    verify()
