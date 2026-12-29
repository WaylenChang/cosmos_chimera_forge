"""Reopen the local export, compare unchanged channels and check actual viewer tracks."""

from collections import Counter
import base64
import re
from motion807_stage import group, catalog, np
from motion794_stage import edit_track
from motion813_stage import (
    STAGE,
    OUT,
    HOME,
    TAG,
    META,
    verify,
    m,
    parent,
    read,
    write,
    digest,
)
from motion813_kernel import SOURCE, GRID
from motion810_grips import pose


def check():
    verify()
    before = (parent.STAGE / "studio.js").read_text("utf8")
    player = (STAGE / "studio.js").read_text("utf8")

    def wasm(x):
        return Counter(re.findall(r"AGFzbQ[0-9a-zA-Z+/=]{120,}", x))

    a, b = [base64.b64encode(f.read_bytes()).decode() for f in (SOURCE, GRID)]
    assert player.count(b) == before.count(a) == 3
    assert wasm(before) == wasm(player.replace(b, a))

    def fixed(js):
        f = js.index("function clock96()")
        return js[f : js.index(" const original=draw,sim=clock96()", f)]

    assert fixed(player) == fixed(before)
    for name in ["workerSource415", "combat794", "data805"]:
        assert catalog(player.replace(b, a), name)[2] == catalog(before, name)[2]
    oldmeta = read(parent.META)
    meta = read(META)
    for k, v in (oldmeta["inputs"] | oldmeta["generated"]).items():
        if k not in [m.MODEL, "studio.js", "room.js", "verify.cjs"]:
            assert digest(STAGE / k) == v
    _, d, get = m.read(STAGE / m.MODEL)
    _, d0, old = m.read(parent.STAGE / m.MODEL)
    for field in ["nodes", "materials", "meshes", "skins"]:
        assert d[field] == d0[field], field
    edits = {r["clip"]: r for r in read(OUT / "trial.json")}
    assert len(edits) == 10
    samples = 0
    for c, c0 in zip(d["animations"], d0["animations"], strict=True):
        k = c["name"]
        assert k == c0["name"] and c["channels"] == c0["channels"]
        ext = c0.get("extras", {})
        assert c.get("extras", {}) == (dict(ext, study=TAG) if k in edits else ext)
        for s, t in zip(c["samplers"], c0["samplers"], strict=True):
            assert get(s["input"]).tobytes() == old(t["input"]).tobytes()
            assert s.get("interpolation", "LINEAR") == t.get("interpolation", "LINEAR")
            if k not in edits:
                assert get(s["output"]).tobytes() == old(t["output"]).tobytes(), k
        if k in edits:
            r = edits[k]
            q = pose(d, get, c)
            samples += len(q["time"])
            path = HOME / r["folder"] / r["file"]
            assert digest(path) == r["source"]
            with np.load(path) as ref:
                for key, data in q.items():
                    error = abs(data - ref[key])
                    if key[0].isupper():
                        error = np.minimum(error, abs(data + ref[key]))
                    assert error.max() < 1e-6, (k, key, error.max())
    for cam in set(row["camera"] for row in edits.values()):
        _, _, g = group(before, cam)
        for k, row in edits.items():
            if row["camera"] == cam:
                with np.load(HOME / row["folder"] / row["file"]) as ref:
                    g["tracks"][k] = edit_track(row, g["tracks"][k], dict(ref), before)
        assert g == group(player, cam)[2], cam
    report = dict(
        player=meta["inputs"]["studio.js"],
        glb=meta["inputs"][m.MODEL],
        grid=digest(GRID),
        kernels=sum(wasm(before).values()),
        newGridOccurrences=3,
        clips=len(d["animations"]),
        unchanged=len(d["animations"]) - len(edits),
        changed=list(edits),
        keys=samples,
    )
    print(report)
    write(OUT / "verified.json", report)


if __name__ == "__main__":
    check()
