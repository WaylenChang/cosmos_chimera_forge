"""Measure captured bare-hand clips and the corresponding local actor tracks."""

from hashlib import sha256
import json
import csv
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R, Slerp
from motion429_hands import BASE, check
import motion429_hands as h
from human_deformation import read
from motion434_screen import fk
from motion517_fit import mesh, posed, parts
from motion653_inspect import smooth

import motion431_contact as contact
from motion445_skin import deform_blocks
from motion431_legs import profile

stage = BASE / "astraArt18/fitting/motion641"
mname = "amemori_sumiha.glb"
clips = ["chr_command_recall", "chr_dodge_miss"]
tags = [475, 445]
OUT = BASE / "motion665"
OUT.mkdir(exist_ok=True)
rig = json.loads((BASE / "motion429/rig.json").read_bytes())


def tracks(doc, arr, k):
    (a,) = [x for x in doc["animations"] if x["name"] == k]
    out = {}
    for c in a["channels"]:
        b = doc["nodes"][c["target"]["node"]]["name"]
        if b not in rig["core"]:
            continue
        path = c["target"]["path"]
        if path == "rotation" or (path == "translation" and b == "Hips"):
            s = a["samplers"][c["sampler"]]
            t = arr(s["input"]).reshape(-1)
            if "time" in out:
                assert np.array_equal(out["time"], t)
            out["time"] = t
            out[b if path == "rotation" else "hip"] = arr(s["output"])
    return out


def cap(k, tag):
    a = json.loads((BASE / f"motion{tag}/views/{k}.json").read_bytes())["frames"]
    return {b: np.array([r["joints"][b] for r in a]) for b in a[0]["joints"]}


def err(q, w):
    return np.degrees((R.from_quat(q) * R.from_quat(w).inv()).magnitude())


def save(name, rows):
    with (OUT / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for r in rows for k in r))
        )
        w.writeheader()
        w.writerows(rows)


def capture(doc, arr, k, tag):
    z = cap(k, tag)
    q = {b: r[:, 3:] for b, r in z.items()}
    q.update(time=np.arange(len(z["Hips"])) / 30, hip=z["Hips"][:, :3])
    m, _ = fk(doc, arr, q)
    error = max(
        np.linalg.norm(m[b][:, :3, 3] - z[b][:, :3], axis=1).max()
        for b in z
        if b not in ("Root",)
    )
    return q, float(error)


def dense(q, n=4):
    t = q["time"]
    x = np.linspace(t[0], t[-1], n * (len(t) - 1) + 1)
    return {
        "time": x,
        "hip": np.stack([np.interp(x, t, u) for u in q["hip"].T], axis=1),
        **{
            k: Slerp(t, R.from_quat(v))(x).as_quat()
            for k, v in q.items()
            if k not in ("time", "hip")
        },
    }


def setup():
    raw, doc, arr = read(stage / mname)
    base, d0, a0 = read(h.SRC / mname)
    pins = json.loads((stage / "641.json").read_bytes())["inputs"]
    js = (stage / "studio.js").read_bytes()
    check(
        sha256(raw).hexdigest() == pins[mname]
        and sha256(js).hexdigest() == pins["studio.js"]
        and sha256(base).hexdigest() == h.MODEL,
        "Inputs changed",
    )
    src = smooth(doc, arr, js.decode("utf8"))
    check(
        np.array_equal(
            mesh(doc, arr, "Fitting surface")[0], mesh(d0, a0, "Fitting surface")[0]
        ),
        "Fitting surface changed",
    )
    bind = profile(doc, arr)
    bind0 = profile(d0, a0)
    check(max(abs(bind[k] - bind0[k]).max() for k in rig["core"]) < 1e-6, "Bind")
    return doc, arr, src, d0, a0


def separate(a, b):
    # Centroid pair gives an upper bound. Each triangle is contained in its own bounding ball.
    # Keep every triangle that can possibly beat that bound before exact face distance.
    def balls(t):
        x = t.mean(1)
        return x, np.linalg.norm(t - x[:, None], axis=2).max(1)

    p, u = balls(a)
    q, v = balls(b)
    d = cKDTree(p).query(q)[0]
    bound = d.min() + 1e-10
    b = b[d <= bound + u.max() + v]
    q, v = balls(b)
    d = cKDTree(q).query(p)[0]
    a = a[d <= bound + v.max() + u]
    a = np.ascontiguousarray(a.reshape(-1, 3), float)
    ix = np.arange(len(a), dtype=np.int32).reshape(-1, 3)
    labels = np.zeros(len(ix), np.int32)
    return (
        min(
            float(test(a, ix, labels, b[i : i + 168], 1)[0, 0])
            for i in range(0, len(b), 168)
        )
        ** 0.5
        * 1000
    )


def model(doc, src):
    x, n, j, w, f = mesh(doc, src, "Fitting surface")
    names = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    labels = np.array(names)[j[np.arange(len(x)), w.argmax(1)]]
    groups = {}
    head = labels == "Head"
    cheeks = (
        head
        & (x[:, 1] >= 1.433)
        & (x[:, 1] <= 1.499)
        & (abs(x[:, 0]) > 0.012)
        & (x[:, 2] > 0.025)
    )
    groups["head"] = f[head[f].any(1)]
    groups["cheek"] = f[cheeks[f].any(1)]
    for s, sgn in [("Right", -1), ("Left", 1)]:
        groups[s] = f[((x[:, 0] * sgn > 0.494)[f]).any(1)]
    eye_names = [
        n["name"]
        for n in doc["nodes"]
        if n.get("name", "").split(".")[0]
        in {
            "Iris",
            "Iris rim",
            "Catchlight",
            "Lower iris",
            "Upper shade",
            "Winged eyelid",
            "Lash tip",
            "Lower lash",
            "Outer lash",
            "Almond sclera",
            "Pupil",
            "Glint",
            "Copper reflection",
            "Fold",
            "Brow",
        }
    ]
    eye = [mesh(doc, src, k) for k in eye_names]
    gloves = [mesh(doc, src, k) for k in parts("Right")]
    # Keep only vertices referenced by the study patches.
    ids = np.unique(np.vstack(list(groups.values())))
    groups = {k: np.searchsorted(ids, z) for k, z in groups.items()}

    def patches(mats):
        v = deform_blocks(mats[:, :3], j[ids], w[ids], x[ids])
        region = {k: v[z] for k, z in groups.items()}
        for k, g in [("eye", eye), ("glove", gloves)]:
            region[k] = np.concatenate([posed(mats, i)[0][i[-1]] for i in g])
        return region

    return names, patches


def review(info, doc, arr, k, q, tag, frames):
    names, patches = info
    _, d = fk(doc, arr, q)
    mats = np.stack([d[k] for k in names], axis=1)
    rows = []
    for i in frames:
        patch = patches(mats[i])
        hand = patch["Right"]
        r = dict(clip=k, source=tag, frame30=round(30 * q["time"][i], 4))
        for part in ["head", "cheek", "eye", "Left"]:
            r["right_to_" + part + "_mm"] = round(separate(hand, patch[part]), 4)
        for part in ["cheek", "eye"]:
            r["glove_to_" + part + "_mm"] = round(
                separate(patch["glove"], patch[part]), 4
            )
        rows.append(r)
    return rows


def run():
    global test
    test = contact.binary()
    doc, arr, src, d0, a0 = setup()
    info = model(doc, src)
    rows = []
    for k, tag in zip(clips, tags):
        q, res = capture(doc, arr, k, tag)
        print(k, "position error", res, flush=True)
        for key, z in [(tag, q), (641, tracks(doc, arr, k))]:
            full = dense(z)
            frames = range(len(full["time"]))
            out = review(info, doc, arr, k, full, key, frames)
            rows.extend(out)
            print(
                k,
                key,
                [
                    (n, min((r[n], r["frame30"]) for r in out))
                    for n in out[0]
                    if n.endswith("_mm")
                ],
                flush=True,
            )
            save("distances", rows)


if __name__ == "__main__":
    run()
