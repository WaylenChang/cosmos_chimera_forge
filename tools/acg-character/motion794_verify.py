"""Verify exported channels, loaded prop tables and directional measurements on this immutable room."""

import base64
import collections
import numpy as np
from scipy.spatial.transform import Rotation
from motion794_stage import (
    m,
    HOME,
    OUT,
    Prev,
    STAGE,
    META,
    read,
    write,
    URL,
    ENTRY,
    group,
)


def summary():
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    _, d, a = m.read(STAGE / m.MODEL)
    _, old, _ = m.read(Prev.STAGE / m.MODEL)
    js = (STAGE / "studio.js").read_text("utf8")
    clips = {c["name"]: c for c in d["animations"]}
    assert len(clips) == len(d["animations"])
    rows = read(OUT / "trial.json")
    changed = {r["clip"] for r in rows}
    retained = [c for c in old["animations"] if c["name"] not in changed]
    assert len(changed) == len(rows) and all(c == clips[c["name"]] for c in retained)
    groups = {i: group(js, i)[2] for i in {r["camera"] for r in rows}}
    for name, source in [("paired794", "dual"), ("shield794", "shield")]:
        import json

        data = json.JSONDecoder().raw_decode(js.split(name + "=")[1])[0]
        assert data == read(HOME / source / "parts.json")
    evidence = {
        "heavy": read(HOME / "heavy/v3/audit.json"),
        "dual": read(HOME / "dual/pairs.json"),
        "shield": {x["clip"]: x for x in read(HOME / "shield/trial.json")},
        "mobile": read(HOME / "mobile/final.json"),
    }
    table = []
    for row in rows:
        k = row["clip"]
        fam = row["family"]
        file = HOME / row["folder"] / row["file"]
        assert row["source"] == m.digest(file) == evidence[fam][k]["source"], k
        q = dict(np.load(file))
        c = clips[k]
        g = groups[row["camera"]]
        t = g["tracks"][k]
        assert g["labels"][k] == row["label"]
        assert c["extras"]["events30"] == row["events"] and len(c["channels"]) == 54
        err = 0
        for ch in c["channels"]:
            tar = ch["target"]
            name = (
                d["nodes"][tar["node"]]["name"] if tar["path"] == "rotation" else "hip"
            )
            slot = c["samplers"][ch["sampler"]]
            ts = a(slot["input"]).ravel()
            v = a(slot["output"])
            dif = np.linalg.norm(q[name] - v, axis=1)
            if name != "hip":
                dif = np.minimum(dif, np.linalg.norm(q[name] + v, axis=1))
            err = max(err, float(max(dif)), float(max(abs(ts - q["time"]))))
        assert err < 3e-7, (k, err)
        r = dict(clip=k, error=err, frames=row["frames"], samples=len(q["time"]))
        if fam == "heavy":
            poses = np.asarray(t["pose"])
            rate = (len(poses) - 1) // (len(q["time"]) - 1)
            assert rate in (1, 2)
            prop = poses[::rate]
            o = prop[:, :3]
            M = Rotation.from_quat(prop[:, 3:]).as_matrix()
            assert (
                np.max(abs(o - q["origin"])) < 1e-6
                and np.max(abs(M - q["rotation"])) < 1e-6
            )
            verts = np.frombuffer(
                base64.b64decode(g["parts"][t["held"]]["position"]), "<f4"
            ).reshape(-1, 3)
            low = (M[:, 1] @ verts.T + o[:, 1, None]).min(1)
            audit = evidence[fam][k]
            e = 4 * row["event"]
            assert low.min() > -1e-6 and abs(audit["min_floor_m"] - low.min()) < 1e-6
            if not k.endswith(("_start", "_loop")):
                assert audit["peak_frame"] == row["event"] - 0.125
            if k.endswith(("_front", "_jump", "_dash", "_burst")):
                assert np.max(abs(low[e : e + 17])) < 1e-6, k
                r.update(ground_m=float(low[e]), hold_frames=4)
            if k.endswith("_sweep"):
                assert audit["min_x"] < -0.4 and audit["max_x"] > 0.9
                r["max_x"] = audit["max_x"]
            if k.endswith("_loop"):
                assert abs(audit["turn_deg"] - 360) < 0.01 and audit["wrap_m"] < 1e-6
                r["turn"] = audit["turn_deg"]
        elif fam in ("shield", "dual"):
            for b in ["mount", "left_mount"]:
                if b in t:
                    assert np.allclose(t[b], q[b].T.ravel(), atol=1e-7, rtol=0)
        else:
            e = evidence[fam][k]
            assert not any(e[b] for b in ["body", "upper", "digits"]), (k, e)
            if row["camera"] == 446:
                assert len(t) == row["frames"] + 1
            elif "pose" in t:
                assert len(t["pose"]) == len(q["time"])
        table.append(r)
    report = dict(
        pins={
            k: v for k, v in read(META)["inputs"].items() if k in ["studio.js", m.MODEL]
        },
        catalog=len(clips),
        retained=len(retained),
        replaced=len(old["animations"]) - len(retained),
        added=len(clips) - len(old["animations"]),
        families=dict(collections.Counter(r["family"] for r in rows)),
        samples=sum(t["samples"] for t in table),
        worst=max(t["error"] for t in table),
        rows=table,
    )
    write(OUT / "verified.json", report)
    print({k: v for k, v in report.items() if k != "rows"})


if __name__ == "__main__":
    summary()
