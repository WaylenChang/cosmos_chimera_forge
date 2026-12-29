"""Check the final tracks after reopening, including skin contacts on planted legs."""

from collections import Counter
from motion802_stage import (
    Before,
    STAGE,
    META,
    OUT,
    ENTRY,
    URL,
    m,
    read,
    write,
    group,
    np,
    profile,
)
from motion797_floor import fk
from motion434_screen import fk as whole, skin_mesh
from motion742_check import linear


def verify():
    pins = read(META)
    m.room.verify(STAGE, True, pins, URL, ENTRY)
    _, doc, a = m.read(STAGE / m.MODEL)
    _, old, _ = m.read(Before.STAGE / m.MODEL)
    b = profile(doc, a)
    clips = {c["name"]: c for c in doc["animations"]}
    assert len(clips) == len(old["animations"]) == 477
    rows = read(OUT / "trial.json")
    js = (STAGE / "studio.js").read_text("utf8")
    g = {}
    n = 0
    err = grip = 0
    hits = {}
    seen = set()
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    skin = linear(names, x, j, w)
    checks = {}
    for r in rows:
        k, tag = r["clip"], r["camera"]
        assert k not in seen
        seen.add(k)
        f = OUT / "poses" / (k + ".npz")
        assert m.digest(f) == r["packed"]
        q = dict(np.load(f))
        if tag not in g:
            g[tag] = group(js, tag)[2]
        t = g[tag]["tracks"][k]
        assert g[tag]["labels"][k] == r["label"]
        c = clips[k]
        assert len(c["channels"]) == 54 and c["extras"]["events30"] == r["events"]
        if k.endswith("_roll"):
            assert c["extras"]["rollDirection"] == "forward" and r["event"] == 46
            assert (
                np.ptp(q["hip"][:, 0]) < 0.09
                and q["hip"][184, 2] - q["hip"][0, 2] > 2.0
            )
        if tag == 446:
            assert len(t) == r["frames"] + 1
        elif "pose" in t:
            assert len(t["pose"]) in [4 * r["frames"] + 1, 8 * r["frames"] + 1]
            if r["family"] == "heavy":
                v = np.array(t["pose"])
                assert (
                    np.max(
                        abs(
                            v[:: (len(v) - 1) // (len(q["time"]) - 1), :3] - q["origin"]
                        )
                    )
                    < 1e-6
                )
        if tag != 446:
            for p, side in [("", "Right"), ("left_", "Left")]:
                if (
                    p + "mount" in t
                    and p + "origin" in q
                    and not (p and not r.get("shield") and r["family"] == "shield")
                ):
                    M, o = fk(q, b, side)[side + "Hand"]
                    T = np.array(t[p + "mount"]).reshape(4, 4).T
                    delta = max(
                        np.max(abs(o + M @ T[:3, 3] - q[p + "origin"])),
                        np.max(abs(M @ T[:3, :3] - q[p + "rotation"])),
                    )
                    assert delta < 1e-5, (k, p, delta)
                    grip = max(grip, float(delta))
        for ch in c["channels"]:
            target = ch["target"]
            name = (
                doc["nodes"][target["node"]]["name"]
                if target["path"] == "rotation"
                else "hip"
            )
            s = c["samplers"][ch["sampler"]]
            v = a(s["output"])
            dist = np.linalg.norm(v - q[name], axis=1)
            if name != "hip":
                dist = np.minimum(dist, np.linalg.norm(v + q[name], axis=1))
            err = max(
                err,
                float(max(dist)),
                float(np.max(abs(a(s["input"]).ravel() - q["time"]))),
            )
            q[name] = v.astype(float)
        assert err < 4e-7, (k, err)
        n += len(q["time"])
        if r.get("mode") and not r.get("adventure"):
            e = r["event"]
            assert e == dict(roll=46, jump=43, run=32)[r["mode"]]
            h, D = whole(doc, a, q)
            p = h["LeftFoot"][:, :3, 3]
            assert (
                p[4 * e - 4, 1] - p[4 * e, 1] > 0.07
                and np.ptp(p[4 * e : 4 * e + 12, 1]) < 0.0001
            ), k
            hits[k] = [e, float(p[4 * e, 1]), float(p[4 * e, 2])]
            if r["family"] != "mobile" and r["mode"] not in checks:
                points = []
                for i in range(4 * (e - 3), 4 * (e + 13)):
                    v = skin @ np.stack([D[z][i, :3] for z in names]).transpose(
                        0, 2, 1
                    ).reshape(-1, 3)
                    low = [
                        float(v[np.isin(labels, region), 1].min())
                        for region in [
                            ("LeftFoot", "LeftToes"),
                            ("RightFoot", "RightToes"),
                            ("RightLowerLeg", "RightUpperLeg"),
                        ]
                    ]
                    points.append([i / 4, *low])
                checks[r["mode"]] = dict(clip=k, points=points)
    for c in old["animations"]:
        if c["name"] not in seen:
            assert clips[c["name"]] == c
    assert len(seen) == 100 and len(hits) == 62
    result = dict(
        clips=len(clips),
        changed=len(rows),
        samples=n,
        error=err,
        grip=grip,
        branches=dict(Counter(r["family"] for r in rows)),
    )
    print(result)
    write(
        OUT / "verified.json",
        dict(**result, plants=hits, skin=checks, inputs=pins["inputs"]),
    )


if __name__ == "__main__":
    verify()
