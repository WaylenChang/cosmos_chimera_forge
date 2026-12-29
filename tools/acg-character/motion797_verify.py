"""Reopen clips, runs, animation and equipment tracks rather than relying on export stats."""

import numpy as np
from motion797_stage import (
    OUT,
    STAGE,
    META,
    ENTRY,
    URL,
    ROOT,
    m,
    read,
    write,
    group,
    Prev,
)
from motion797_floor import fk
from motion431_legs import profile
from collections import Counter


def verify():
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    _, d, a = m.read(STAGE / m.MODEL)
    _, old, _ = m.read(Prev.STAGE / m.MODEL)
    b = profile(d, a)
    clips = {x["name"]: x for x in d["animations"]}
    js = (STAGE / "studio.js").read_text("utf8")
    rows = read(OUT / "trial.json")
    seen = set()
    assert len(rows) == 264
    err = grip = 0
    total = 0
    tags = {}
    for r in rows:
        k = r["clip"]
        tag = r["camera"]
        c = clips[k]
        if tag not in tags:
            tags[tag] = group(js, tag)[2]
        t = tags[tag]["tracks"][k]
        assert tags[tag]["labels"][k] == r["label"]
        if tag == 446:
            assert len(t) == r["frames"] + 1
        elif "pose" in t:
            assert len(t["pose"]) in [4 * r["frames"] + 1, 8 * r["frames"] + 1]
        assert (
            len(c["channels"]) == 54
            and c["extras"]["events30"] == r["events"]
            and k not in seen
        )
        seen.add(k)
        f = ROOT / r["folder"] / r["file"]
        assert m.digest(f) == r["source"]
        q = dict(np.load(f))
        for ch in c["channels"]:
            target = ch["target"]
            key = (
                d["nodes"][target["node"]]["name"]
                if target["path"] == "rotation"
                else "hip"
            )
            s = c["samplers"][ch["sampler"]]
            v = a(s["output"])
            dist = np.linalg.norm(v - q[key], axis=1)
            if key != "hip":
                dist = np.minimum(dist, np.linalg.norm(v + q[key], axis=1))
            err = max(
                err,
                float(dist.max()),
                float(np.max(abs(a(s["input"]).ravel() - q["time"]))),
            )
        assert err < 4e-7, (k, err)
        if tag != 446:
            for prefix, side in [("", "Right"), ("left_", "Left")]:
                if prefix + "mount" in t and prefix + "origin" in q:
                    M, p = fk(q, b, side)[side + "Hand"]
                    W = np.array(t[prefix + "mount"]).reshape(4, 4).T
                    eps = max(
                        abs(p + M @ W[:3, 3] - q[prefix + "origin"]).max(),
                        abs(M @ W[:3, :3] - q[prefix + "rotation"]).max(),
                    )
                    assert eps < 1e-5, (k, side, eps)
                    grip = max(grip, float(eps))
        total += len(q["time"])
    for c in old["animations"]:
        if c["name"] not in seen:
            assert c == clips[c["name"]]
    locomotion = {}
    for r in rows:
        if r["folder"] not in ("travel", "stride2"):
            continue
        k = r["clip"]
        variant = k[8:]
        if k == "chr_atk_dash":
            variant = "axe_hammer_2h_dash"
        if k in ("chr_atk_dash_r", "chr_atk_dash_l"):
            variant = "dual_dash"
        if k == "chr_atk_axe_hammer_2h_dash":
            variant = "axe_2h_dash"
        pair = (variant.rsplit("_", 1)[0], r["mode"])
        c = clips[k]
        sig = {
            d["nodes"][ch["target"]["node"]]["name"] + ch["target"]["path"]: c[
                "samplers"
            ][ch["sampler"]]["output"]
            for ch in c["channels"]
            if any(
                s in d["nodes"][ch["target"]["node"]]["name"]
                for s in ["Leg", "Hips", "Foot", "Toes"]
            )
        }
        if r["adventure"]:
            locomotion[pair] = sig
        else:
            assert pair in locomotion, pair
            for name, num in sig.items():
                assert np.max(np.abs(a(num) - a(locomotion[pair][name]))) < 1e-6, (
                    k,
                    name,
                )
    assert len(locomotion) == 114
    result = dict(
        total=len(clips),
        changed=len(rows),
        samples=total,
        worst=err,
        hand_transform=grip,
        paired=len(locomotion),
        families=dict(Counter(r["folder"] for r in rows)),
        pins=read(META)["inputs"],
    )
    print({k: v for k, v in result.items() if k != "pins"})
    write(OUT / "verified.json", result)


if __name__ == "__main__":
    verify()
