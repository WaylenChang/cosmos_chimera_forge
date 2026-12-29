"""Check both greatsword clocks, all blade vertices and the release cuts."""

from motion818_stage import c, STAGE, OUT, write
from motion817_carry import h, np, hull, matrix, grips, world, norm
from motion815_heavy import Scan


def run():
    s = c.Study(STAGE)
    h.b = h.source.b = s.b
    h.kit = {499: s.kit(499)}
    key = "chr_adv_sword_2h_"
    held = s.track(key + "run")["held"]
    v = hull(h.kit[499]["parts"][held])
    tip = v[v[:, 1].argmax()]
    scan = Scan(s.d, s.a, dict(camera=499, held=held))
    rows = {}
    for mode in ("run", "walk", "sneak"):
        k = key + mode
        q = s.read(k)
        track = np.asarray(s.track(k)["pose"])
        F, P = matrix(track[:, 3:]), track[:, :3]
        y = (F[:, 1] @ v.T).min(1) + P[:, 1]
        rear = (F @ tip + P)[::2, 2] - q["hip"][:, 2]
        W = world(q, s.b)
        row = dict(
            keys=len(track),
            minimum_mm=float(1000 * y.min()),
            maximum_mm=float(1000 * y.max()),
            behind_mm=float(-1000 * rear.max()),
            tip_is_lowest=bool(np.allclose(y, (P + F @ tip)[:, 1], rtol=0, atol=1e-8)),
        )
        for d, (p, H) in grips(q).items():
            row[d] = dict(
                station_mm=float(p[0, 1] * 1000),
                drift_mm=float(1000 * np.ptp(p[:, 1])),
                reach_mm=float(
                    1000 * norm(W[d + "Hand"][1] - W[d + "UpperArm"][1]).mean()
                ),
            )
        print(k, row, flush=True)
        ticks = np.unique(np.r_[np.arange(0, len(y) // 2, 12), len(q["time"]) - 1])
        row.update(ticks=(ticks / 4).tolist(), flags=scan.audit(q, ticks))
        rows[k] = row
        print("contacts", row["flags"], flush=True)
        write(OUT / "trail.json", rows)
        assert (
            min(y) >= -1e-5
            and max(y) < 0.001
            and max(rear) < 0
            and row["tip_is_lowest"]
        )
    for k in ("chr_atk_sword_2h_dash", "chr_atk_sword_2h_sneak_rise"):
        q = s.read(k)
        tick = s.routes[k]["tick"]
        ticks = 4 * (np.arange(10) + tick)
        height = q["origin"][:, 1] + (q["rotation"][:, 1] @ v.T).min(1)
        rows[k] = dict(
            cut=tick,
            ticks=(ticks / 4).tolist(),
            heights_mm=(height[ticks] * 1000).tolist(),
            flags=scan.audit(q, ticks),
        )
        print(k, rows[k], flush=True)
        write(OUT / "trail.json", rows)


if __name__ == "__main__":
    run()
