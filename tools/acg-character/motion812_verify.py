"""Verify the delivered GLB, unmodified channels, idle grips, clocks and loaded physics."""

import re
from collections import Counter
from motion812_stage import (
    OUT,
    HOME,
    STAGE,
    TAG,
    META,
    verify,
    src,
    m,
    read,
    write,
    digest,
)
from motion807_stage import catalog, group, np, profile
from motion810_grips import pose
import motion807_heavy as h
from motion797_travel import matrix, tr, mv
from motion810_blades import world


def check():
    verify()
    data = read(META)
    parent = read(src.META)
    for k, v in parent["inputs"].items():
        if k not in ("studio.js", "verify.cjs", m.MODEL):
            assert data["inputs"][k] == v
    js = (STAGE / "studio.js").read_text("utf8")
    old = (src.STAGE / "studio.js").read_text("utf8")

    def kernels(s):
        return Counter(re.findall(r"AGFzbQ[0-9a-zA-Z+/=]{120,}", s))

    assert kernels(old) == kernels(js) and kernels(js)

    def clock(s):
        i = s.index("function clock96()")
        return s[i : s.index(" const original=draw,sim=clock96()", i)]

    assert clock(js) == clock(old)
    for key in ("silk", "waist"):
        a, b = [catalog(s, "workerSource415")[2][key] for s in (old, js)]
        assert (
            a[a.index("function mount415") : a.index("function grid415()")]
            == b[b.index("function mount415") : b.index("function grid415()")]
        )
    for name in ["combat794", "data805"]:
        prev = catalog(old, name)[2]
        new = catalog(js, name)[2]
        if name == "data805":
            assert new["profiles"] == prev["profiles"]
            prev, new = prev["clips"], new["clips"]
        assert all(new[k] == v for k, v in prev.items())
        assert len(new) == len(prev) + 84
    _, d, a = m.read(STAGE / m.MODEL)
    _, p, b = m.read(src.STAGE / m.MODEL)
    assert d["nodes"] == p["nodes"] and len(d["animations"]) == 857
    rig = h.b = profile(d, a)
    edits = {r["clip"]: r for r in read(OUT / "trial.json")}
    fresh = {r["clip"]: r for r in read(OUT / "added.json")}
    clips = {c["name"]: c for c in d["animations"]}
    assert len(clips) == 857 and len(fresh) == 84
    samples = 0
    for c in p["animations"]:
        k = c["name"]
        z = clips[k]
        assert z["channels"] == c["channels"]
        assert z.get("extras", {}) == (
            dict(c.get("extras", {}), study=TAG) if k in edits else c.get("extras", {})
        )
        for aa, bb in zip(z["samplers"], c["samplers"], strict=True):
            assert np.allclose(a(aa["input"]), b(bb["input"]), rtol=0, atol=1e-6), k
            if k not in edits:
                assert a(aa["output"]).tobytes() == b(bb["output"]).tobytes(), k
        if k in edits:
            r = edits[k]
            path = HOME / r["folder"] / r["file"]
            assert digest(path) == r["source"]
            q = pose(d, a, z)
            samples += len(q["time"])
            with np.load(path) as raw:
                for key, values in q.items():
                    error = abs(values - raw[key])
                    if key[0].isupper():
                        error = np.minimum(error, abs(values + raw[key]))
                    assert np.max(error) < 1e-6, (k, key)
    tags = {i["camera"] for i in fresh.values()}
    groups = {t: group(js, t)[2]["tracks"] for t in tags}
    maxFoot = maxStation = 0
    for k, r in fresh.items():
        tmpl = r["template"]
        c = clips[k]
        q = pose(d, a, c)
        W = world(q, rig)
        for key, v in q.items():
            if key == "time":
                assert np.all(np.diff(v) > 0)
                continue
            assert np.isfinite(v).all() and abs(v[0] - v[-1]).max() < 1e-5, (k, key)
        for side in ("Right", "Left"):
            sole = h.leg(q, side)[0]
            maxFoot = max(maxFoot, float(np.linalg.norm(sole - sole[0], axis=1).max()))
        tracks = groups[r["camera"]]
        t = tracks[k]
        if isinstance(t, dict):
            for key in ["mount", "left_mount"]:
                assert t.get(key) == tracks[tmpl].get(key), (k, key)
            if r["family"] == "heavy":
                xyz = np.array(t["pose"])
                stride = (len(xyz) - 1) // (len(q["time"]) - 1)
                T = xyz[::stride]
                for side in ["Left", "Right"]:
                    local = mv(tr(matrix(T[:, 3:])), W[side + "Hand"][1] - T[:, :3])
                    maxStation = max(
                        maxStation, float(abs(local[:, 1] - local[0, 1]).max())
                    )
        else:
            assert len(t) == r["frames"] + 1
    assert maxFoot < 1e-5 and maxStation < 1e-5, (maxFoot, maxStation)
    rec = dict(
        inputs=data["inputs"],
        revised=len(edits),
        added=len(fresh),
        untouched=len(clips) - len(edits) - len(fresh),
        keys=samples,
        same_wasm_streams=sum(kernels(js).values()),
        max_ankle_mm=maxFoot * 1000,
        heavy_station_drift_mm=maxStation * 1000,
    )
    write(OUT / "verified.json", rec)
    print({k: v for k, v in rec.items() if k != "inputs"})


if __name__ == "__main__":
    check()
