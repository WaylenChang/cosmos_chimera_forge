"""Reopen 816 against 815F. Inspect both hands and retained shooting cues at native keys."""

from motion816_stage import Study, HOME, src, read, write, digest, m
from motion816_mobile import apply, lowest, grip, world, pairs, paired, np, geometry, tr
from scipy.spatial.transform import Rotation
import sys

OUT = HOME / "mobile"


def snapshot(s, k, q, carry):
    y = lowest(s, k, q)
    item = dict(floor_mm=float(y.min() * 1000), low_tick=float(y.argmin() / 4))
    W = world(q, s.b)
    if carry and paired(s.menu[k]):
        item["mm"], item["deg"] = grip(q, s.menu[k], s.b)
    item["head_mm"] = float(W["Head"][1][:, 1].min() * 1000)
    item["speeds"] = {}
    for bone in ("Spine", "LeftUpperArm", "RightUpperArm", "LeftHand", "RightHand"):
        R = W[bone][0]
        r = Rotation.from_matrix(R[1:] @ tr(R[:-1])).as_rotvec()
        item["speeds"][bone] = float(np.max(np.rad2deg(np.linalg.norm(r, axis=1))) * 4)
    return item


def same_end(a, b, at=172):
    if isinstance(a, list):
        assert a[at // 4 :] == b[at // 4 :]
        return
    assert set(a) == set(b)
    for name, value in a.items():
        if name == "parts":
            for part in value:
                same_end(value[part], b[name][part], at)
        elif name in ("pose", "nodes"):
            np.testing.assert_array_equal(
                np.asarray(value)[at:], np.asarray(b[name])[at:]
            )
        else:
            assert value == b[name]


def check_close(s, sample):
    # Track a physical vertex at the forward end on the actor's contact axis.
    # Picking the top vertex of the launcher would select its rear stock.
    result = {}
    for k, r in s.menu.items():
        if r["family"] != "mobile" or not k.startswith("chr_atk_"):
            continue
        if r["mode"] not in ("rise", "sweep_l", "sweep_r") and r.get(
            "direction"
        ) not in ("left", "right", "backward"):
            continue
        q = sample(k)
        i = s.clips[k]["extras"]["events30"][0] * 4
        sign = -1 if r["mode"] == "sweep_r" or r.get("direction") == "right" else 1
        axis = 1 if r["mode"] == "rise" or r.get("direction") == "backward" else 0
        A, p, x = list(geometry(s, k, q))[-1 if r["stem"].endswith("_l") else 0]
        rel = A[[i - 4, i, i + 4]] @ x.T + (p - q["hip"])[[i - 4, i, i + 4], :, None]
        fore = rel[1, 2].argmax()
        velocity = (rel[2, axis, fore] - rel[0, axis, fore]) * 15 * sign
        result[k] = dict(velocity=float(velocity), tick=i / 4, vertex=x[fore].tolist())
        assert velocity > 0, (k, velocity)
    assert len(result) == 270
    print(
        "Close strikes",
        len(result),
        "minimum signed m/s",
        min(item["velocity"] for item in result.values()),
    )
    return result


def verify(reopen=None):
    OUT.mkdir(parents=True, exist_ok=True)
    before = Study()
    version = reopen or "trial"
    stage = src.STAGE.with_name("motion" + version) if reopen else src.STAGE
    s = Study(stage)
    if not reopen:
        apply(s)
    rec = {}

    def sample(k):
        return s.edits[k] if k in s.edits else s.read(k)

    for first, second, direction in pairs(s):
        a, b = sample(first), sample(second)
        for name in a:
            if name in ("hip", "time"):
                np.testing.assert_allclose(a[name][:85], b[name][:85], atol=2e-6)
            else:
                err = abs((a[name][:85] * b[name][:85]).sum(1))
                np.testing.assert_allclose(err, 1, atol=2e-6)
        for k, q in [(first, a), (second, b)]:
            carry = k == first or direction == "backward"
            old = before.read(k)
            rec[k] = [
                snapshot(before, k, old, carry),
                snapshot(s, k, q, carry),
            ]
            if "mm" in rec[k][1]:
                assert rec[k][1]["mm"] < 0.001
            assert rec[k][1]["floor_mm"] >= 0, (k, rec[k])
            # No guide turns through aim or release. No changes to earlier arm
            # movement in a forward roll attack either.
            same_end(before.track(k), s.track(k))
            assert (
                before.clips[k]["extras"]["events30"]
                == s.clips[k]["extras"]["events30"]
            )
            if not carry:
                for bone in old:
                    i = 172 if bone == "Spine" else 0
                    np.testing.assert_allclose(
                        abs(old[bone][i:]), abs(q[bone][i:]), atol=2e-6
                    )
    assert len(rec) == 108
    write(
        OUT / (version + ".json"),
        dict(
            version=version,
            control=read(src.META)["inputs"][m.MODEL],
            model=digest(stage / m.MODEL) if reopen else None,
            player=digest(stage / "studio.js") if reopen else None,
            results=rec,
            close=check_close(s, sample),
        ),
    )
    for i in [0, 1]:
        print(
            version,
            i,
            len(rec),
            "floor",
            min((r[i]["floor_mm"], k) for k, r in rec.items()),
            "negative",
            sum(r[i]["floor_mm"] < 0 for r in rec.values()),
            "max hand",
            max(r[i].get("mm", 0) for r in rec.values()),
            "max angle",
            max(r[i].get("deg", 0) for r in rec.values()),
            "hand flags",
            sum(r[i].get("mm", 0) > 0.001 for r in rec.values()),
            "minimum head",
            min(r[i]["head_mm"] for r in rec.values()),
        )
    print(
        "worst turn change",
        max(
            (b["speeds"][name] - a["speeds"][name], k, name)
            for k, (a, b) in rec.items()
            for name in a["speeds"]
        ),
    )


if __name__ == "__main__":
    verify(*sys.argv[1:])
