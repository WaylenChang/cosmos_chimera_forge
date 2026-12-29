"""Check 817C changes against 816C and reuse identical 817B measurements."""

from motion817_stage import c, STAGE, OUT, HOME, read, write
from motion817_carry import h, np, norm, SIDES, grips, leg
from motion817_heavy_lift import downward, carry, AXES, load
from motion816_support import floor
from motion815_heavy import Scan
from motion817_banner import FREE, CUT
from motion816_mobile import grip


def run():
    s = c.Study(STAGE)
    h.b = h.source.b = s.b
    base = c.Study(c.STAGE)
    previous = c.Study(STAGE.with_name("motion817b"))
    earlier = read(HOME / "817b" / "contact.json")
    assert len(earlier) == 58
    prior = read(HOME / "817b" / "integrity.json")
    assert (
        c.digest(previous_path := STAGE.with_name("motion817b") / c.m.MODEL)
        == prior["model"]
    )
    assert c.digest(previous_path.with_name("studio.js")) == prior["player"]
    report = {}
    regrip = {}
    sockets = {}
    checks = {}
    for k, r in s.menu.items():
        if r.get("mode") in ("guard", "block", "parry") and (
            r["camera"] in (609, 619) or r["stem"] == "harpoon_reel"
        ):
            sockets[k] = grip(s.read(k), r, s.b)
        if r.get("stem") not in AXES or r["family"] != "heavy":
            continue
        before, after = base.read(k), s.read(k)
        events = s.clips[k]["extras"]["events30"]
        g = grips(after)
        f = load(before, k, events, s.routes.get(k, {}).get("tick", 0))
        motion = {}
        for d, tail in zip(SIDES, [-0.28, -0.144]):
            weight = f + 0.36 * f * (1 - f) if d == "Left" else f
            expected = tail * weight + carry(r["stem"])[d] * (1 - weight)
            motion[d] = float(1000 * abs(expected - g[d][0][:, 1]).max())
        if k.startswith("chr_atk_"):
            idx = np.array(events, dtype=int) * 4
            motion["event_delta_mm"] = float(
                norm(after["origin"][idx] - before["origin"][idx]).max() * 1000
            )
            motion["angle_matrix_error"] = float(
                abs(after["rotation"][idx] - before["rotation"][idx]).max()
            )
            motion["returns"] = bool(
                abs(g["Right"][0][-1, 1] - carry(r["stem"])["Right"]) < 0.0001
            )
        if downward(k):
            stop = events[0] + 8
            span = np.arange(4 * stop, 4 * (stop + 7) + 1)
            height = floor(s, k, after)
            motion["regrip"] = dict(
                tick=stop + 7,
                head_at_load_mm=float(1000 * height[span[0]]),
                rise_mm=float(1000 * (height[span] - height[span[0]]).max()),
                lead_mm=float(1000 * g["Right"][0][span[-1], 1]),
                head_after_mm=float(1000 * height[span[-1] + 16]),
                ankle_mm=float(
                    1000
                    * max(
                        norm(
                            leg(after, s.b, d)[-1][1] - leg(before, s.b, d)[-1][1]
                        ).max()
                        for d in SIDES
                    )
                ),
            )
            if k.startswith("chr_atk_axe"):
                checks[k] = 4 * np.arange(stop, stop + 12)
        regrip[k] = motion
    write(OUT / "recovery.json", dict(axes=regrip, stocks=sockets))
    print(
        "Regrip",
        len(regrip),
        "stocks",
        len(sockets),
        "max support mm",
        max(v[0] for v in sockets.values()),
        flush=True,
    )
    scans = {}
    checks.update(
        {
            k: (4 * np.array(v["ticks"])).astype(int)
            for k, v in earlier.items()
            if k not in checks
        }
    )
    checks["chr_adv_axe_2h_roll_forward"] = np.array([28, 33, 33.25]) * 4
    for k, ticks in checks.items():
        ticks = ticks.astype(int)
        p = previous.read(k)
        q = s.read(k)
        if k in earlier and all(np.array_equal(p[z][ticks], q[z][ticks]) for z in q):
            report[k] = dict(earlier[k], source="817b identical")
            continue
        cam = s.menu[k]["camera"]
        held = s.track(k)["held"]
        h.kit = {cam: s.kit(cam)}
        if (cam, held) not in scans:
            scans[cam, held] = Scan(s.d, s.a, dict(held=held, camera=cam))
        scan = scans[cam, held]
        new = scan.audit(q, ticks)
        old = earlier[k]["before"] if k in earlier else scan.audit(base.read(k), ticks)
        report[k] = dict(
            source="817c",
            ticks=(ticks / 4).tolist(),
            before=old,
            after=new,
            added=sorted(set(new) - set(old)),
            cleared=sorted(set(old) - set(new)),
        )
        print(k, len(old), len(new), str(new)[:144], flush=True)
        write(OUT / "contact.json", report)
    write(OUT / "contact.json", report)
    for k in (FREE, CUT):
        assert not report[k]["after"]
    print(
        "Complete",
        len(report),
        sum(len(v["ticks"]) for v in report.values()),
        flush=True,
    )


if __name__ == "__main__":
    run()
