"""Account for incremental changes to the clearance trial and reuse only identical controls."""

from motion816_stage import Study, STAGE, TAG, OUT, write, m, digest, np
from motion815_blades_verify import compare_unchanged
from motion816_heavy import grips, h, geometry, saved
from motion814_heavy import check


def run():
    assert TAG in ("816c", "816d")
    old = STAGE.with_name("motion816b")
    a, b = Study(old), Study(STAGE)
    assert a.menu == b.menu and a.clips.keys() == b.clips.keys()
    changes = {
        "chr_adv_axe_hammer_2h_roll_forward",
        "chr_adv_banner_2h_roll_forward",
        "chr_atk_banner_2h_roll",
        "chr_adv_banner_2h_roll_backward",
        "chr_atk_banner_2h_roll_backward",
    }

    def equal(src, dst):
        if isinstance(src, dict):
            assert src.keys() == dst.keys()
            for key in src:
                equal(src[key], dst[key])
        elif isinstance(src, np.ndarray):
            assert np.array_equal(src, dst)
        else:
            assert src == dst

    h.b = h.source.b = b.b
    report = {}
    for k in a.clips:
        if k in changes:
            q0, q = a.read(k), b.read(k)
            stem = b.menu[k]["stem"]
            before, after = [
                check(x, dict(clip=k), geometry()[stem], saved(stem)) for x in (q0, q)
            ]
            base = grips(q0)
            err = max(
                float(abs(x - y).max())
                for side, axes in grips(q).items()
                for x, y in zip(axes, base[side])
            )
            assert err < 1e-5 and after["floor_mm"] >= 0, (k, err, after)
            report[k] = dict(before=before, after=after, max_relative_grip_error=err)
            print(
                k, "grip", err, "max step", after["worst"], "floor", after["floor_mm"]
            )
            continue
        if k in b.menu and b.menu[k]["camera"]:
            equal(a.track(k), b.track(k))
        left, right = [
            dict(s.clips[k], extras={**s.clips[k].get("extras", {}), "study": TAG})
            for s in (a, b)
        ]
        compare_unchanged(k, left, right, (a.raw, a.d, a.a), (b.raw, b.d, b.a))
    assert set(report) == changes
    write(
        OUT / "increment.json",
        dict(
            fromModel=digest(old / m.MODEL),
            toModel=digest(STAGE / m.MODEL),
            unchanged=len(a.clips) - len(report),
            revisions=report,
        ),
    )


if __name__ == "__main__":
    run()
