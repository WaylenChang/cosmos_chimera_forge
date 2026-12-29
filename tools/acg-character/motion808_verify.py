"""Check the exact 808 export, including all unchanged accessor bytes."""

from collections import Counter

from motion797_floor import fk
from motion808_stage import (
    HOME,
    META,
    OUT,
    STAGE,
    base,
    digest,
    group,
    m,
    np,
    read,
    verify,
    write,
)


def check():
    verify()
    pins = read(META)["inputs"]
    orig = read(base.META)["inputs"]
    for name, code in orig.items():
        if name not in [m.MODEL, "studio.js", "verify.cjs"]:
            assert code == pins[name]
    js = (STAGE / "studio.js").read_text("utf8")
    old = (base.STAGE / "studio.js").read_text("utf8")

    def workers(src):
        return src.split("const workerSource415=")[1].split("\n")[0]

    assert workers(js) == workers(old)
    assert base.catalog(js, "combat794")[2] == base.catalog(old, "combat794")[2]
    _, doc, a = m.read(STAGE / m.MODEL)
    _, pre, b = m.read(base.STAGE / m.MODEL)
    assert doc["nodes"] == pre["nodes"]
    rig = base.profile(doc, a)
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    assert list(rows) == read(OUT / "plan.json")["revised"]
    grid = grip = 0
    total = samples = 0
    tags = {}
    for c, old_c in zip(doc["animations"], pre["animations"], strict=True):
        total += 1
        k = c["name"]
        assert k == old_c["name"] and c["channels"] == old_c["channels"]
        if k not in rows:
            for u, v in zip(c["samplers"], old_c["samplers"], strict=True):
                for item in ["input", "output"]:
                    assert a(u[item]).tobytes() == b(v[item]).tobytes(), k
            continue
        r = rows[k]
        path = HOME / r["folder"] / r["file"]
        assert digest(path) == r["source"]
        assert c["extras"]["events30"] == old_c["extras"]["events30"] == r["events"]
        q = dict(np.load(path))
        samples += len(q["time"])
        assert len(c["channels"]) == 54
        for ch in c["channels"]:
            s = c["samplers"][ch["sampler"]]
            target = ch["target"]
            n = (
                doc["nodes"][target["node"]]["name"]
                if target["path"] == "rotation"
                else "hip"
            )
            x = a(s["output"]).astype(float)
            delta = np.linalg.norm(x - q[n], axis=1)
            if n != "hip":
                delta = np.minimum(delta, np.linalg.norm(x + q[n], axis=1))
            grid = max(
                grid,
                float(delta.max()),
                float(abs(a(s["input"]).ravel() - q["time"]).max()),
            )
            q[n] = x
        tag = r["camera"]
        if tag not in tags:
            tags[tag] = group(js, tag)[2]
        t = tags[tag]["tracks"][k]
        if "pose" in t:
            ratio = (len(t["pose"]) - 1) // (4 * r["frames"])
            assert ratio in [1, 2]
            assert np.max(abs(np.asarray(t["pose"])[::ratio, :3] - q["origin"])) < 1e-6
        for prefix, side in [("", "Right"), ("left_", "Left")]:
            if prefix + "mount" not in t or prefix + "origin" not in q:
                continue
            if prefix and r["family"] == "shield" and not r.get("shield"):
                continue
            M, o = fk(q, rig, side)[side + "Hand"]
            T = np.array(t[prefix + "mount"]).reshape(4, 4).T
            grip = max(
                grip,
                float(np.max(abs(o + M @ T[:3, 3] - q[prefix + "origin"]))),
                float(np.max(abs(M @ T[:3, :3] - q[prefix + "rotation"]))),
            )
            assert grip < 1e-5, k
    assert total == 773 and len(rows) == 43 and grid < 5e-7
    result = dict(
        total=total,
        revised=len(rows),
        samples=samples,
        grid_error=grid,
        mount_error=grip,
        identical_workers=True,
        unchanged_tracks=total - len(rows),
        branches=dict(Counter(r["folder"] for r in rows.values())),
    )
    print(result)
    write(OUT / "verified.json", dict(**result, inputs=pins))


if __name__ == "__main__":
    check()
