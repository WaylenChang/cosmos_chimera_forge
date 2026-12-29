"""816C banner. Move the entire pole past the tucked leg while maintaining both hand frames."""

from motion816_stage import HOME
from motion816_heavy import (
    h,
    arms,
    chest,
    tr,
    mv,
    grips,
    solve,
    fk,
    unit,
    R,
    quat,
    geometry,
    BONES,
    np,
    phase,
    ease,
)
from motion815_heavy import rot

OUT = HOME.with_name("motion817") / "banner"
FREE = "chr_adv_banner_2h_roll_right"
CUT = "chr_atk_banner_2h_roll_right"
STEM = "banner_2h"


def refine(q, x, vertices):
    # Same 120 Hz chart for both takes. Rotate about the midpoint of the
    # two wrists in chest space. The loaded leg folds behind the butt.
    control = np.zeros((len(q["time"]), 8))
    control[: len(x)] = x
    a, b, c = np.degrees(control[:, :3]).T
    _, basis = chest(q)
    move = rot("y", b) @ rot("z", c) @ rot("x", a)
    target = basis @ move @ tr(basis) @ q["rotation"]
    midpoint = 0.5 * sum(w for _, _, w in arms(q).values())
    center = midpoint + mv(basis, control[:, 3:6] * 0.35)
    # The peak of the tucked pelvis protrudes beyond the hip capsule.
    # Lift in the pole frame so the butt clears it without twisting the wrists.
    tick = phase(q)
    lift = ease(tick, 13, 16) * (1 - ease(tick, 17, 20))
    center += 0.022 * lift[:, None] * target[:, :, 0]
    mask = np.any(control != 0, axis=1)
    solve(q, target, center, grips(q), mask, vertices, cap=0.369)
    # Swivel the elbows without rotating the palms away from the shaft.
    for j, (side, (a, _, w)) in enumerate(arms(q).items()):
        F = fk(q, h.b, side)
        U, L, H = [F[side + name][0] for name in ("UpperArm", "LowerArm", "Hand")]
        turn = R.from_rotvec(unit(w - a) * control[:, 6 + j, None]).as_matrix()
        q[side + "UpperArm"][mask] = quat(tr(F[side + "Shoulder"][0]) @ turn @ U)[mask]
        q[side + "Hand"][mask] = quat(tr(turn @ L) @ H)[mask]


def apply(s):
    h.b = h.source.b = s.b
    x = np.load(OUT / "high.npy")
    assert x.shape == (len(s.read(FREE)["time"]), 8) and np.isfinite(x).all()
    assert s.routes[CUT] == {"from": FREE, "tick": 21, "offset": 0}
    for key in (FREE, CUT):
        q = s.read(key)
        refine(q, x, geometry()[STEM])
        if key == CUT:
            for channel in (*BONES, "rotation", "origin"):
                q[channel][:85] = s.edits[FREE][channel][:85]
        s.put(key, q)


def audit(stage=None):
    """Use the staged GLB and actual prop tracks when passed a room folder."""
    from motion816_stage import Study, STAGE, write
    from motion814_heavy import check
    from motion815_heavy import Scan, saved

    study = Study(stage or STAGE)
    h.b = h.source.b = study.b
    if stage is None:
        apply(study)
    poses = {k: study.read(k) if stage else study.edits[k] for k in (FREE, CUT)}
    for channel in (*BONES, "rotation", "origin"):
        a, b = [poses[k][channel][:85] for k in (FREE, CUT)]
        err = abs(a - b).max(axis=1)
        if channel in BONES:
            err = np.minimum(err, abs(a + b).max(axis=1))
        assert err.max() < 1e-5, channel

    cam = study.menu[FREE]["camera"]
    h.kit = {cam: study.kit(cam)}
    scan = Scan(study.d, study.a, dict(held=study.track(FREE)["held"], camera=cam))
    result = {}
    for k, q in poses.items():
        result[k] = check(q, dict(clip=k), geometry()[STEM], saved(STEM))
        # Common entry is checked once. The post-split part is tested on each path.
        ticks = np.arange(24 if k == FREE else 85, 149)
        print(k, result[k], flush=True)
        result[k]["ticks"] = (ticks / 4).tolist()
        result[k]["flags"] = scan.audit(q, ticks)
        print(result[k]["flags"], flush=True)
        write(OUT / ((stage.name if stage else "final") + ".json"), result)
    for record in result.values():
        assert not record["flags"] and record["floor_mm"] > 0
        assert record["worst"][1] < 10
        for grip in record["grips"].values():
            assert grip["drift_mm"] < 0.001 and grip["drift_deg"] < 0.001


if __name__ == "__main__":
    import sys
    from pathlib import Path

    audit(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
