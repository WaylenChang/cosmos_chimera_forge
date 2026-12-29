"""Restore the landing stance lost when 815 copied the strike above the hips."""

from copy import deepcopy

import numpy as np
from motion797_floor import hull
from motion816_blades import leg, lunge
from motion816_mobile import lowest


def translate(track, delta):
    # The selected routes have no projectile flight. Keep the hand-local
    # attachments unchanged and transport every explicitly keyed world point.
    if isinstance(track, list):
        for rec, d in zip(track, delta[::4], strict=True):
            rec["p"] = (np.asarray(rec["p"]) + d).tolist()
        return
    for part in [track, *track.get("parts", {}).values()]:
        if "pose" in part:
            x = np.asarray(part["pose"]).copy()
            x[:, :3] += delta
            part["pose"] = x.tolist()
        if "nodes" in part:
            part["nodes"] = (np.asarray(part["nodes"]) + delta[:, None, :]).tolist()


def floor(s, k, q):
    row = s.menu[k]
    if row["family"] == "mobile":
        return lowest(s, k, q)
    g = s.kit(row["camera"])
    points = hull(g["parts"][s.track(k)["held"]])
    return q["origin"][:, 1] + (q["rotation"][:, 1] @ points.T).min(1)


def stance(q, b, i):
    L, R = [leg(q, b, side)[-1][1] for side in ("Left", "Right")]
    return dict(
        hip=float(q["hip"][i, 1]),
        span=float(np.linalg.norm((L - R)[i, [0, 2]])),
        foot_y=[float(a[i, 1]) for a in (L, R)],
    )


def standing(q, b, event):
    """Use the lead foot already present on the weapon's idle stance."""
    from motion816_blades import move_ankle
    from motion815_travel import ease, phase

    t = phase(q)
    left, right = [leg(q, b, side)[-1][1] for side in ("Left", "Right")]
    side = 1 if left[4 * event, 2] > right[4 * event, 2] else -1
    plant = ease(t, event - 19, event - 3)
    collect = ease(t, event + 10, t[-1] - 2)
    load = ease(t, event - 17, event + 1) - ease(t, event + 5, t[-1] - 6)
    # Shift towards the supporting leg as the front shoe leaves the floor.
    lift = 4 * (plant * (1 - plant) + collect * (1 - collect))
    delta = np.c_[side * (0.019 * load - 0.044 * lift), -0.14 * load, 0.128 * load]
    step = np.c_[
        side * 0.025 * (plant - collect), 0.078 * lift, 0.378 * (plant - collect)
    ]
    for name, sign in (("Left", 1), ("Right", -1)):
        move_ankle(q, b, name, delta, step if sign == side else np.zeros_like(step))
    q["hip"] += delta
    return delta


def restore(s, receipt=None):
    report = {}
    for k, route in s.routes.items():
        r = s.menu[k]
        if r["family"] not in ("heavy", "mobile") or (
            r["mode"] not in ("sweep_l", "sweep_r")
            and (
                r["mode"] not in ("roll", "jump")
                or r.get("direction") not in ("left", "right")
            )
        ):
            continue
        q = s.edits.get(k)
        if q is None:
            q = s.read(k)
        before = floor(s, k, q)
        sweep = r["mode"] in ("sweep_l", "sweep_r")
        i = 4 * (
            s.clips[k]["extras"]["events30"][0]
            if sweep
            else 52
            if r["mode"] == "roll"
            else 44
        )
        first = stance(q, s.b, i)
        draft = deepcopy(q)
        delta = (
            standing(draft, s.b, i // 4)
            if sweep
            else lunge(draft, s.b, r["mode"], after_tuck=True)
        )
        # Bound the depth of the entire phrase, never clip individual poses.
        mask = delta[:, 1] < -1e-6
        scale = min(
            1.0, max(0.0, float(((before[mask] - 0.014) / -delta[mask, 1]).min()))
        )
        if scale < 1:
            assert not sweep, k
            draft = deepcopy(q)
            delta = lunge(draft, s.b, r["mode"], depth=scale * 0.15, after_tuck=True)
        if r["family"] == "heavy":
            draft["origin"] += delta
        else:
            translate(s.track(k), delta)
        after = floor(s, k, draft)
        assert after.min() >= min(0.009, before.min() - 0.0001), (
            k,
            before.min(),
            after.min(),
        )
        for bone in q:
            end = 4 * route["tick"] + 1
            assert np.array_equal(q[bone][:end], draft[bone][:end]), (k, bone)
        if k in s.edits:
            s.edits[k] = draft
        else:
            s.put(k, draft)
        report[k] = dict(
            depthScale=scale,
            floorBefore=float(before.min()),
            floorAfter=float(after.min()),
            before=first,
            after=stance(draft, s.b, i),
        )
    assert len(report) == 204, len(report)
    if receipt is None:
        from motion816_stage import OUT

        receipt = OUT / "support.json"
    from motion816_stage import write

    write(receipt, report)
    print(
        "Lunges",
        len(report),
        "depth limited",
        sum(a["depthScale"] < 0.999 for a in report.values()),
        flush=True,
    )


if __name__ == "__main__":
    from motion816_stage import HOME, Study

    s = Study()
    restore(s, HOME / "support-preview-b.json")
    print("Testing packed tracks", len(s.player()))
