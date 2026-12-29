"""Study the sword silhouette on the 809C hilt, with both grips retained."""

from motion810_blades import (
    CONTROL,
    DEST,
    HOME,
    TRIAL,
    HANDS,
    Weapons,
    base,
    grip,
    m,
    np,
    protect,
    read,
    write,
)
import motion810_blades_check as screen


def build(revision="guard"):
    path = DEST.with_name(revision)
    path.mkdir(exist_ok=True)
    rig = base.profile(*m.read(CONTROL / m.MODEL)[1:])
    weapons = Weapons()
    edits, checks = [], {}
    for row in read(TRIAL):
        clip = row["clip"]
        if (
            row["held"] != "sword"
            or row["family"] != "heavy"
            or not (clip.startswith("chr_def_") or clip.endswith("_block"))
        ):
            continue
        original = HOME / row["folder"] / row["file"]
        assert m.digest(original) == row["source"]
        q = dict(np.load(original))
        study = ([-0.11, 0.33, 0.934], 0.893)
        if revision == "guard_e" and row["mode"] == "parry":
            # Spend less of the reach on vertical tilt during the lateral
            # deflection to avoid the hilt touching the body two ticks later.
            study = ([-0.15, 0.244, 0.958], 0.910)
        (event,) = protect(row, q, rig, weapons, study)
        checks[clip] = event
        assert event["error_mm"] < 0.01 and (
            row["mode"] != "guard" or event["hold_mm"] < 0.1
        ), checks
        assert min(grip(q, rig, side, "") for side, _ in HANDS) > 0.999
        target = path / row["file"]
        np.savez(target, **q)
        edits.append(dict(row, folder=path.name, source=m.digest(target)))
    assert len(edits) == 4
    write(path / "trial.json", edits)
    write(path / "centres.json", checks)
    screen.DEST = path
    if revision == "guard_e":
        screen.main(all_ticks=True)
        assert all(
            not v["trial_flags"] for v in read(path / "skin-every-tick.json").values()
        )
        return
    screen.main()
    assert all(not v["trial_flags"] for v in read(path / "skin.json").values())


if __name__ == "__main__":
    import sys

    if "--screen" in sys.argv:
        screen.DEST = DEST.with_name("guard")
        screen.main(all_ticks=True)
    else:
        build("guard_e" if "--e" in sys.argv else "guard")
