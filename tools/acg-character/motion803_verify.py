"""Read back the actual clip grid and the embedded mounts, including flag aliases."""

from collections import Counter
from motion803_stage import (
    STAGE,
    META,
    OUT,
    HOME,
    URL,
    ENTRY,
    Before,
    m,
    read,
    write,
    group,
    np,
)
from motion797_floor import fk
from motion431_legs import profile


def verify():
    pins = read(META)
    m.room.verify(STAGE, True, pins, URL, ENTRY)
    _, d, a = m.read(STAGE / m.MODEL)
    b = profile(d, a)
    clips = {x["name"]: x for x in d["animations"]}
    plan = read(OUT / "plan.json")
    assert len(clips) == plan["total"] == 477 + len(plan["added"])
    js = (STAGE / "studio.js").read_text("utf8")
    old = (Before.STAGE / "studio.js").read_text("utf8")

    def kernel(s):
        return s.split("const workerSource415=")[1].split("\n")[0]

    assert kernel(js) == kernel(old)
    parts = {}
    rows = read(OUT / "trial.json")
    samples = 0
    err = grip = 0.0
    lean = {}
    for r in rows:
        key, tag = r["clip"], r["camera"]
        c = clips[key]
        if tag:
            if tag not in parts:
                parts[tag] = group(js, tag)[2]
            t = parts[tag]["tracks"][key]
            if r.get("alias"):
                original = clips[r["template"]]
                assert (
                    c["samplers"] == original["samplers"]
                    and c["channels"] == original["channels"]
                )
                assert t == dict(parts[tag]["tracks"][r["template"]], held="banner")
                assert parts[tag]["parts"]["banner"] != parts[tag]["parts"]["spear"]
                continue
            if r.get("retained"):
                continue
            assert parts[tag]["labels"][key] == r["label"]
            if tag == 446:
                assert len(t) == 1 + r["frames"]
            elif "pose" in t:
                assert len(t["pose"]) - 1 in [4 * r["frames"], 8 * r["frames"]]
        f = HOME / r["folder"] / r["file"]
        assert m.digest(f) == r["source"]
        q = dict(np.load(f))
        samples += len(q["time"])
        assert len(c["channels"]) == 54 and c["extras"]["events30"] == r["events"]
        for ch in c["channels"]:
            s = c["samplers"][ch["sampler"]]
            target = ch["target"]
            k = (
                d["nodes"][target["node"]]["name"]
                if target["path"] == "rotation"
                else "hip"
            )
            v = a(s["output"])
            dist = np.linalg.norm(v - q[k], axis=1)
            if k != "hip":
                dist = np.minimum(dist, np.linalg.norm(v + q[k], axis=1))
            err = max(
                err,
                float(max(dist)),
                float(np.max(abs(a(s["input"]).ravel() - q["time"]))),
            )
            q[k] = v.astype(float)
        if r.get("adventure") and r["mode"] in ("walk", "run"):
            u = fk(q, b)["Neck"][1] - q["hip"]
            pitch = np.degrees(np.arctan2(u[:, 2], u[:, 1]))
            lean[key] = [float(pitch.min()), float(pitch.max())]
        if r["family"] in ("shield", "dual", "heavy"):
            if "pose" in t and "origin" in q:
                p = np.array(t["pose"])
                step = (len(p) - 1) // (len(q["time"]) - 1)
                assert np.max(abs(p[::step, :3] - q["origin"])) < 1e-6
            for prefix, side in [("", "Right"), ("left_", "Left")]:
                if prefix + "mount" not in t or prefix + "origin" not in q:
                    continue
                if prefix and r["family"] == "shield" and not r.get("shield"):
                    continue
                M, o = fk(q, b, side)[side + "Hand"]
                T = np.array(t[prefix + "mount"]).reshape(4, 4).T
                delta = max(
                    np.max(abs(o + M @ T[:3, 3] - q[prefix + "origin"])),
                    np.max(abs(M @ T[:3, :3] - q[prefix + "rotation"])),
                )
                grip = max(grip, float(delta))
                assert delta < 1e-5, (key, delta)
    assert err < 5e-7
    result = dict(
        clips=len(clips),
        added=len(plan["added"]),
        revised=len(plan["revised"]),
        samples=samples,
        grid_error=err,
        mount_error=grip,
        kernel_identical=True,
        branches=dict(Counter(r["family"] for r in rows)),
    )
    print(result)
    print("Minimum pitch", min((v[0], k) for k, v in lean.items()))
    write(OUT / "verified.json", dict(**result, lean=lean, inputs=pins["inputs"]))
    assert min(v[0] for v in lean.values()) > 0


if __name__ == "__main__":
    verify()
