"""Reopen model, check all linked actions, and compare the carried poses."""

from motion817_stage import c, TAG, OUT, STAGE, META, read, write, patch
import motion816_audit as audit
from motion816_regressions import strikes
from motion816_support import floor
from motion817_carry import (
    h,
    pair,
    frame,
    world,
    leg,
    norm,
    unit,
    np,
    MODES,
    SIDES,
    grips,
)
from motion817_heavy_lift import carry, load, AXES
from motion816_mobile import grip
from motion815_heavy import Scan
from motion817_banner import FREE, CUT
import sys


def measure(s, k, q):
    r = s.menu[k]
    W = world(q, s.b)
    B, _ = frame(W, s.b)
    D = W["Neck"][1] - q["hip"]
    links = np.stack(
        [W[b][1] for b in ("Hips", "Spine", "Chest", "UpperChest", "Neck")]
    )
    F = np.diff(links, axis=0)
    axes = F / np.linalg.norm(F, axis=2, keepdims=True)
    straight = np.max(np.degrees(np.arccos(np.clip((axes * unit(D)).sum(2), -1, 1))))
    metrics = dict(
        lateral_mm=float(abs(D[:, 0]).max() * 1000),
        minPitch=float(np.rad2deg(np.arctan2(D[:, 2], D[:, 1])).min()),
        curve_deg=float(straight),
    )
    if pair(r):
        if r["family"] == "mobile":
            metrics["support_mm"], metrics["support_deg"] = grip(q, r, s.b)
        metrics["floor_mm"] = float(1000 * floor(s, k, q).min())
        for d in SIDES:
            a, e, x = [W[d + j][1] for j in ("UpperArm", "LowerArm", "Hand")]
            elbow = e - a
            delta = elbow[:, 1]
            flex = (unit(x - e) * W[d + "Hand"][0][:, :, 1]).sum(1)
            metrics[d] = dict(
                above_mm=float(1000 * delta.max()),
                above_keys=int((delta > 0).sum()),
                plane_mm=float(abs((elbow * B[:, :, 2]).sum(1)).max() * 1000),
                wrist=float(np.degrees(np.arccos(flex.clip(-1, 1))).max()),
            )
    return metrics


def run():
    a, b = c.Study(c.STAGE), c.Study(STAGE)
    h.b = h.source.b = b.b
    report = {}
    for k, r in b.menu.items():
        if not r.get("adventure") or r["family"] == "unarmed" or r["mode"] not in MODES:
            continue
        x, y = a.read(k), b.read(k)
        diff = max(
            norm(leg(x, a.b, d)[-1][1] - leg(y, b.b, d)[-1][1]).max() for d in SIDES
        )
        report[k] = dict(
            keys=len(x["time"]),
            ankle_mm=float(diff * 1000),
            before=measure(a, k, x),
            after=measure(b, k, y),
        )
    write(OUT / "posture.json", report)
    for label in ("before", "after"):
        rows = [(k, x[label]) for k, x in report.items()]
        print(label, len(rows), "travel", sum("Left" in e for _, e in rows), "pairs")
        for key in ("lateral_mm", "curve_deg", "support_mm", "support_deg"):
            print(key, max((e[key], k) for k, e in rows if key in e))
        print("minimum", min((e["floor_mm"], k) for k, e in rows if "floor_mm" in e))
        print(
            "above",
            sum(any(e[d]["above_keys"] for d in SIDES) for k, e in rows if "Left" in e),
        )
        for key in ("above_mm", "plane_mm", "wrist"):
            print(
                key,
                max((e[d][key], k, d) for k, e in rows if "Left" in e for d in SIDES),
            )
    print("ankles", max((x["ankle_mm"], k) for k, x in report.items()), flush=True)
    result = {}
    for k, r in b.menu.items():
        stem = r.get("stem")
        if stem not in AXES or r["family"] != "heavy":
            continue
        x, y = a.read(k), b.read(k)
        e = b.clips[k]["extras"]["events30"]
        travel = load(x, k, e, b.routes.get(k, {}).get("tick", 0))
        g = grips(y)
        pos = g["Right"][0][:, 1]
        target = (1 - travel) * carry(stem)["Right"] - 0.144 * travel
        result[k] = dict(
            worst_mm=float(1000 * abs(target - pos).max()),
            event=[float(pos[4 * j] * 1000) for j in e],
            end_mm=float(1000 * pos[-1]),
            floor_mm=float(floor(b, k, y).min() * 1000),
        )
    print(
        "Grip",
        len(result),
        sorted([(v["worst_mm"], k) for k, v in result.items()], reverse=True)[:4],
    )
    write(OUT / "stations.json", result)
    write(OUT / "stances.json", strikes(b))


def contact():
    a, b = c.Study(c.STAGE), c.Study(STAGE)
    h.b = h.source.b = b.b
    report = {}
    plan = {FREE: np.arange(24, 149), CUT: np.arange(85, 149)}
    for stem in (
        "sword_2h",
        "axe_hammer_2h",
        "axe_2h",
        "spear_2h",
        "banner_2h",
        "staff_2h",
        "scythe",
    ):
        for action, at in (
            ("run", [1, 7.5, 18, 28, 40, 52]),
            ("walk", [5, 30]),
            ("idle", [10]),
            ("sneak", [12]),
            ("jump", [14, 40]),
        ):
            plan["chr_adv_" + stem + "_" + action] = (4 * np.array(at)).astype(int)
        for action in ("sweep_l", "jump", "sneak_rise"):
            k = "chr_atk_" + stem + "_" + action
            cut = b.routes[k]["tick"]
            plan[k] = 4 * (cut + np.array([2, 4, 6, 8, 10, 12]))
    scans = {}
    for k, idx in plan.items():
        cam = b.menu[k]["camera"]
        held = b.track(k)["held"]
        h.kit = {cam: b.kit(cam)}
        if (cam, held) not in scans:
            scans[cam, held] = Scan(b.d, b.a, dict(held=held, camera=cam))
        scan = scans[cam, held]
        old, new = (scan.audit(s.read(k), idx) for s in (a, b))
        report[k] = dict(
            ticks=(idx / 4).tolist(),
            before=old,
            after=new,
            added=sorted(set(new) - set(old)),
            cleared=sorted(set(old) - set(new)),
        )
        if old or new:
            print(k, len(old), len(new), str(new)[:165], flush=True)
        write(OUT / "contact.json", report)


if __name__ == "__main__":
    if "--skin" in sys.argv:
        contact()
    elif "--posture" in sys.argv:
        run()
    else:
        with patch.multiple(
            audit,
            STAGE=STAGE,
            META=META,
            OUT=OUT,
            TAG=TAG,
            Study=lambda stage=c.STAGE: c.Study(stage),
        ):
            audit.run()
