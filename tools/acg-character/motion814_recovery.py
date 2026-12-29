"""Smooth the recovery arc following a forward rolling hit without moving the hit."""

import motion814_heavy as heavy
from motion814_heavy import np, h, fk, tr, swing, arms, clone, smooth, quat, ease
from motion814_velocity import stats, SIDES
from motion814_stage import HOME, read, write, digest

OUT = HOME / "recovery"


def wrist(q):
    hands = arms(q)
    return np.array([hands[s][2][::4] for s in SIDES])


def release(q, sigma):
    t = q["time"] * 30
    src = clone(q)
    # The low point is shared by both wrists. Turn the upper body and
    # the whole weapon about the same spine anchor after the impact.
    w = ease(t, 46, 48) * (1 - ease(t, 50, 54))
    pivot = fk(q, h.b)["Spine"][1]
    contact = sum(arms(q)[s][2] for s in SIDES) * 0.5
    goal = h.interpolate(contact, smooth(contact, sigma), w)
    turn = swing(contact - pivot, goal - pivot)
    facing = fk(q, h.b)["Neck"][0]
    h.transform(src, h.b, turn)
    src["Neck"] = quat(tr(fk(src, h.b)["UpperChest"][0]) @ facing)
    for k in q:
        src[k][w == 0] = q[k][w == 0]
    return src


def build():
    data, _, _ = heavy.load()
    reports = {}
    changes = []
    assert not (OUT / "trial.json").exists()
    OUT.mkdir(exist_ok=True)
    for r in read(heavy.OUT / "trial.json"):
        k = r["clip"]
        if not k.startswith("chr_atk_") or not k.endswith("_roll"):
            continue
        original = data[k][1]
        v = h.mesh(r)
        with np.load(heavy.OUT / r["file"]) as f:
            q = dict(f)
        if not stats(wrist(q))["dips"]:
            continue
        assert r["events"] == [46]
        control = heavy.pressure(r, original, v)
        eligible = []
        for sigma in [3.2, 3.6, 4, 4.5, 5, 5.5, 6, 6.5, 7]:
            new = release(q, sigma)
            info = heavy.strike_check(r, original, new, v)
            metrics = stats(wrist(new))
            speed = np.linalg.norm(np.diff(wrist(new), axis=1), axis=2) * 30
            if (
                not metrics["dips"]
                and info["floor_mm"] >= -0.001
                and all(
                    info["after"][field] < control[field]
                    for field in ("jerk_peak", "jerk_rms")
                )
                and all(
                    metrics[field] < stats(wrist(original))[field]
                    for field in ("rms", "peak")
                )
                and heavy.worst(new)[1] <= heavy.worst(q)[1] + 0.15
            ):
                assert all(np.array_equal(q[f][:185], new[f][:185]) for f in q)
                displacement = float(
                    np.linalg.norm(wrist(new) - wrist(q), axis=2).max() * 1000
                )
                info.update(
                    shift_mm=displacement,
                    wrist_mps=speed[:, 45:52].tolist(),
                    sigma=sigma,
                )
                eligible.append((metrics["rms"], info, new))
        print(k, "eligible", len(eligible), flush=True)
        if not eligible:
            continue
        _, info, new = min(eligible, key=lambda x: x[0])
        print(info["shift_mm"], info["sigma"], np.round(info["wrist_mps"], 2).tolist())
        reports[k] = info
        p = OUT / r["file"]
        np.savez(p, **new)
        changes.append(dict(r, folder=OUT.name, source=digest(p)))
    write(OUT / "audit.json", reports)
    assert len(changes) == 6
    write(OUT / "trial.json", changes)


if __name__ == "__main__":
    build()
