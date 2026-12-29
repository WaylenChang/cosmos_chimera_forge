"""Check planted ankle locations and known hand stations on the reopened alert takes."""

import numpy as np
import motion807_heavy as h
from motion814_stage import HOME, OUT, STAGE, TAG, m, read, write, digest
from motion810_grips import pose
from motion810_blades import Weapons, HANDS, world, mv, tr
from motion807_stage import profile, catalog


def check():
    pins = read(OUT / "verified.json")
    assert digest(STAGE / m.MODEL) == pins["model"]
    assert digest(STAGE / "studio.js") == pins["player"]
    js = (STAGE / "studio.js").read_text("utf8")
    selected = read(HOME / "dual" / ("arms.json" if TAG == "814" else "armsB.json"))
    assert catalog(js, "arms814")[2] == selected
    _, doc, get = m.read(STAGE / m.MODEL)
    clips = {c["name"]: c for c in doc["animations"]}
    h.b = profile(doc, get)
    weapons = Weapons.__new__(Weapons)
    weapons.js = js
    rows = [r for r in read(OUT / "trial.json") if "_watch" in r["clip"]]
    assert len(rows) == 42 and len({r["stem"] for r in rows}) == 39
    audit = {}
    for r in rows:
        k = r["clip"]
        q = pose(doc, get, clips[k])
        metrics = audit[k] = dict(keys=len(q["time"]), hands={}, feet={})
        for side, prefix in HANDS:
            p, A = h.leg(q, side)
            metrics["feet"][side] = float(
                1000 * np.max(np.linalg.norm(p - p[0], axis=1))
            )
            assert np.max(abs(A - A[0])) < 1.0e-5
        assert max(metrics["feet"].values()) < 0.001, k
        for bone, values in q.items():
            if bone != "time":
                assert abs(values[0] - values[-1]).max() < 1.0e-5, (k, bone)
        if r["family"] not in ("heavy", "mobile"):
            # Rigid, hand-parented attachments. The entire socket is unchanged.
            tracks = weapons.kit(r["camera"])["tracks"]
            for field in ("mount", "left_mount"):
                assert tracks[k].get(field) == tracks[r["template"]].get(field)
            continue
        W = world(q, h.b)
        source = "chr_adv_" + r["stem"] + "_walk"
        walk = pose(doc, get, clips[source])
        W0 = world(walk, h.b)
        tag = r["camera"]
        for side, pre in HANDS if tag == 612 else HANDS[:1]:
            A, P, _ = weapons.mounted(r, W, side, pre, len(q["time"]))
            R, start, _ = weapons.mounted(
                dict(r, clip=source), W0, side, pre, len(walk["time"])
            )
            for s, _ in (
                HANDS
                if r["family"] == "heavy"
                or tag in (446, 609, 619)
                or r["held"] == "gun"
                else [(side, pre)]
            ):
                # Bows have a 30 Hz prop and 120 Hz bones. Test shared knots.
                stride = 4 if tag == 446 else 1
                H, p = W[s + "Hand"]
                H0, p0 = W0[s + "Hand"]
                delta = mv(tr(A), p - P) - R[0].T @ (p0[0] - start[0])
                metrics["hands"][s] = float(
                    np.max(np.linalg.norm(delta[::stride], axis=1)) * 1000
                )
    write(OUT / "stance.json", audit)
    print(len(rows), sum(r["keys"] for r in audit.values()))
    print(
        "Worst planted ankle drift in mm",
        max((max(r["feet"].values()), k) for k, r in audit.items()),
    )
    print(
        "Worst wrist station difference in mm",
        max((v, k) for k, r in audit.items() for v in r["hands"].values()),
    )


if __name__ == "__main__":
    check()
