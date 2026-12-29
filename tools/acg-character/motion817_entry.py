"""Reopen the 817E jump and retain only identical 817D measurements."""

from motion817_stage import STAGE, TAG, HOME, OUT, c, read, write
from motion817_carry import h, np
from motion815_heavy import Scan


def check():
    assert TAG == "817e"
    prev = HOME / "817d"
    path = STAGE.with_name("motion817d")
    old = read(prev / "integrity.json")
    assert c.digest(path / c.m.MODEL) == old["model"]
    assert c.digest(path / "studio.js") == old["player"]
    a, b = c.Study(path), c.Study(STAGE)
    assert b.menu == a.menu and a.routes == b.routes
    assert read(OUT / "changes.json") == read(prev / "changes.json")
    jump = "chr_atk_banner_2h_jump"
    changes = []
    for k in read(OUT / "changes.json"):
        x, y = a.read(k), b.read(k)
        if any(not np.array_equal(x[n], y[n]) for n in x):
            changes.append(k)
    assert changes == [jump], changes
    x, y = a.read(jump), b.read(jump)
    stay = (np.arange(len(y["time"])) <= 76) | (np.arange(len(y["time"])) >= 116)
    for n in x:
        if n == "rotation":
            # Quaternion conversion can round the terminal matrix by one ulp.
            np.testing.assert_allclose(x[n][stay], y[n][stay], atol=1e-15, rtol=0)
        else:
            assert np.array_equal(x[n][stay], y[n][stay]), n
    print("Single changed take, confined to the turn", flush=True)
    write(OUT / "increment.json", dict(control="817d", keys=changes))
    for key in ("recovery", "pistols"):
        write(OUT / (key + ".json"), read(prev / (key + ".json")))
    main = read(prev / "contact.json")
    extra = read(prev / "entry-check.json")
    h.b = h.source.b = b.b
    camera = b.menu[jump]["camera"]
    h.kit = {camera: b.kit(camera)}
    scan = Scan(b.d, b.a, dict(held=b.track(jump)["held"], camera=camera))
    original = c.Study(c.STAGE)
    for group, ticks, file in (
        (main, np.array(main[jump]["ticks"]) * 4, "contact.json"),
        (extra, np.arange(76, 117), "entry-check.json"),
    ):
        ticks = ticks.astype(int)
        before = scan.audit(original.read(jump), ticks)
        after = scan.audit(y, ticks)
        group[jump] = dict(
            before=before, after=after, ticks=(ticks / 4).tolist(), source=TAG,
            added=sorted(set(after) - set(before)),
            cleared=sorted(set(before) - set(after)),
        )
        write(OUT / file, group)
        print(file, jump, len(ticks), before, after, flush=True)
        assert not after
    assert not any(row["added"] for row in (*main.values(), *extra.values()))


if __name__ == "__main__":
    check()
