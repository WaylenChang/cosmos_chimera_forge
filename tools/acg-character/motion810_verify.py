"""Audit every saved component against the staged GLB, timing and loaded player."""

from collections import Counter
from motion810_stage import (
    OUT,
    STAGE,
    TAG,
    META,
    HOME,
    read,
    write,
    m,
    digest,
    verify,
    src as original,
)
from motion809_stage import base, group, np
from motion810_blades import Weapons, world, HANDS
from motion797_floor import fk
from motion797_travel import matrix, mv


def check():
    verify()
    pins = read(META)["inputs"]
    pre = read(original.META)["inputs"]
    for k in pins:
        if k not in [m.MODEL, "studio.js", "verify.cjs"]:
            assert pre[k] == pins[k]
    js = (STAGE / "studio.js").read_text("utf8")
    old = (original.STAGE / "studio.js").read_text("utf8")
    dimensions_js, log = old, read(original.OUT / "dimensions.json")
    assert log == read(OUT / "dimensions.json")
    for name in ("workerSource415", "combat794", "data805", "paired794"):
        assert base.catalog(js, name)[2] == base.catalog(dimensions_js, name)[2], name

    def transport(text):
        return text[
            text.index("function origin808(") : text.index(
                " function sample(v,t){", text.index("function origin808(")
            )
        ]

    assert transport(js) == transport(old)
    assert (
        js[
            js.index("function clock96()") : js.index(
                " const original=draw,sim=clock96()"
            )
        ]
        == old[
            old.index("function clock96()") : old.index(
                " const original=draw,sim=clock96()"
            )
        ]
    )
    _, d, a = m.read(STAGE / m.MODEL)
    _, doc, b = m.read(original.STAGE / m.MODEL)
    assert d["nodes"] == doc["nodes"]
    rig = base.profile(d, a)
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    assert list(rows) == read(OUT / "plan.json")["revised"]
    menu = read(OUT / "menu.json")["actions"]
    missing = [
        k
        for k, r in menu.items()
        if k.startswith("chr_def_")
        and r["stem"] not in ("sword_shield_guard", "axe_1h", "unarmed")
        and k not in rows
    ]
    assert not missing, missing
    groups = {}
    grid = grip = 0
    samples = 0
    anchors = []
    weapons = Weapons()
    weapons.js = js
    resample = None
    projected = []
    carry = {}
    for c, z in zip(d["animations"], doc["animations"], strict=True):
        k = c["name"]
        assert k == z["name"] and c["channels"] == z["channels"]
        if k not in rows:
            for u, v in zip(c["samplers"], z["samplers"], strict=True):
                for key in ("input", "output"):
                    assert a(u[key]).tobytes() == b(v[key]).tobytes(), k
            continue
        r = rows[k]
        file = HOME / r["folder"] / r["file"]
        assert digest(file) == r["source"], k
        assert c["extras"] == dict(
            z.get("extras", {}), study="810" if TAG in ("810b", "810c") else TAG
        )
        q = dict(np.load(file))
        samples += len(q["time"])
        assert len(c["channels"]) == 54
        for ch in c["channels"]:
            pair = c["samplers"][ch["sampler"]]
            target = ch["target"]
            name = (
                d["nodes"][target["node"]]["name"]
                if target["path"] == "rotation"
                else "hip"
            )
            x = a(pair["output"]).astype(float)
            err = np.linalg.norm(x - q[name], axis=1)
            if name != "hip":
                err = np.minimum(err, np.linalg.norm(x + q[name], axis=1))
            grid = max(
                grid,
                float(err.max()),
                float(abs(a(pair["input"]).ravel() - q["time"]).max()),
            )
            q[name] = x
        if (
            r["family"] == "heavy"
            and k.startswith("chr_adv_")
            and r["mode"] in ("run", "walk")
        ):
            from motion810_travel import tilt

            pose = world(q, rig)
            normal = (pose["UpperChest"][0] @ rig["UpperChest"][:3, :3].T)[:, :, 2]
            stats = carry[k] = dict(lean=float(tilt(pose["Neck"][1] - q["hip"]).mean()))
            for side in ("Left", "Right"):
                arm = pose[side + "LowerArm"][1] - pose[side + "UpperArm"][1]
                # Measure signed height and absolute depth separately. A low
                # elbow can still be far from the rotating torso plane.
                stats[side] = dict(
                    offplane_mm=round(
                        float(abs((arm * normal).sum(1)).max() * 1000), 2
                    ),
                    above_shoulder_mm=round(float(arm[:, 1].max() * 1000), 2),
                )
                assert stats[side]["above_shoulder_mm"] < 0, (k, side)
        tag = r["camera"]
        if tag not in groups:
            g = group(js, tag)[2]
            ref = group(dimensions_js, tag)[2]
            for key in ["parts", "geometry", "labels"]:
                assert g.get(key) == ref.get(key)
            groups[tag] = g, ref
        g, ref = groups[tag]
        t = g["tracks"][k]
        if r["family"] == "mobile":
            orig = ref["tracks"][k]
            if tag == 446:
                p = np.array([z["p"] for z in t])
                before = np.array([z["p"] for z in orig])
                expect = mv(q["frame"][::4], before) + q["delta"][::4]
                assert abs(p - expect).max() < 1e-5
            elif "pose" in t:
                p = np.array(t["pose"])
                stride = (len(p) - 1) // (len(q["time"]) - 1)
                assert stride in (1, 2)
                before = np.array(orig["pose"])[::stride]
                assert (
                    abs(
                        p[::stride, :3] - mv(q["frame"], before[:, :3]) - q["delta"]
                    ).max()
                    < 1e-5
                )
                assert (
                    abs(
                        matrix(p[::stride, 3:]) - q["frame"] @ matrix(before[:, 3:])
                    ).max()
                    < 1e-5
                )
            for key in () if tag == 446 else ("mount", "left_mount"):
                assert orig.get(key) == t.get(key)
        elif "pose" in t:
            stride = (len(t["pose"]) - 1) // (len(q["time"]) - 1)
            assert stride in [1, 2]
            pose = np.asarray(t["pose"])[::stride]
            assert np.max(abs(pose[:, :3] - q["origin"])) < 1e-5, k
            assert np.max(abs(matrix(pose[:, 3:]) - q["rotation"])) < 1e-5, k
        for prekey, side in [("", "Right"), ("left_", "Left")]:
            if prekey + "mount" not in t or prekey + "origin" not in q:
                continue
            if prekey and r["family"] == "shield" and not r.get("shield"):
                continue
            M, o = fk(q, rig, side)[side + "Hand"]
            T = np.array(t[prekey + "mount"]).reshape(4, 4).T
            if k == "chr_wpn_dagger_wand_1h_block":
                # The hand-parented dagger has no world position track. Compare
                # both native grip transforms after interpolating the bone chain.
                # Keep the separate world-space resampling residual for review.
                assert tag == 605 and "pose" not in t
                raw = dict(np.load(file))
                TT = raw["mount"].reshape(4, 4)
                assert np.max(abs(T - TT)) < 1e-7
                RM, ro = fk(raw, rig, side)[side + "Hand"]
                resample = dict(
                    position=float(abs(o + M @ T[:3, 3] - q["origin"]).max()),
                    rotation=float(abs(M @ T[:3, :3] - q["rotation"]).max()),
                )
                q["origin"] = ro + RM @ TT[:3, 3]
                q["rotation"] = RM @ TT[:3, :3]
            grip = max(
                grip,
                float(abs(o + M @ T[:3, 3] - q[prekey + "origin"]).max()),
                float(abs(M @ T[:3, :3] - q[prekey + "rotation"]).max()),
            )
            assert grip < 1e-5, (k, grip)
        if (
            k.startswith("chr_def_")
            or k.startswith("chr_wpn_")
            and k.endswith("_block")
        ):
            idx = 4 * (r["event"] or r["frames"] // 2)
            W = fk(q, rig)
            chest = 0.6 * W["Neck"][1][idx] + 0.4 * W["Chest"][1][idx]
            hands = [
                fk(q, rig, side)[side + "Hand"][1][idx] - chest
                for side in ("Right", "Left")
            ]
            for side, prefix in HANDS if tag in (612, 613) else HANDS[:1]:
                frame, point, mid = weapons.mounted(
                    r, world(q, rig), side, prefix, len(q["time"])
                )
                off = point[idx] + frame[idx] @ mid - chest
                projected.append(
                    dict(
                        clip=k,
                        side=side,
                        mm=(1000 * off).tolist(),
                        error_mm=float(1000 * np.linalg.norm(off[:2])),
                    )
                )
            anchors.append(
                dict(
                    clip=k,
                    tick=idx / 4,
                    right=hands[0].tolist(),
                    left=hands[1].tolist(),
                )
            )
    assert grid < 1e-6 and len(d["animations"]) == 773
    assert len(anchors) == 115 and len(projected) == 136
    assert max(p["error_mm"] for p in projected) < 0.01
    assert len(carry) == 14
    write(OUT / "elbows.json", carry)
    write(OUT / "guard-centres.json", projected)
    result = dict(
        max_guard_mm=max(p["error_mm"] for p in projected),
        total=len(d["animations"]),
        revised=len(rows),
        samples=samples,
        grid_error=grid,
        mount_error=grip,
        legacy_diagnostic=resample,
        unchanged_tracks=len(d["animations"]) - len(rows),
        identical_workers=True,
        branches=dict(Counter(r["folder"] for r in rows.values())),
        guards=len(anchors),
    )
    print(result)
    write(OUT / "guards.json", anchors)
    write(OUT / "verified.json", dict(**result, inputs=pins))


if __name__ == "__main__":
    check()
