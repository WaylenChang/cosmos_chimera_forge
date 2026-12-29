"""Compare the original 707 motion and independently solved 710 branches. No pose feedback."""

import csv
import json
from hashlib import sha256
import motion517_fit as fit
from motion543_prop import geometry
from motion666_roll import tracks
from motion710_body import S, OUT, profile, axes, SRC, read, h, np, R, fk


def sight(q, d, doc, arr, include_sword=False):
    joints = [doc["nodes"][i]["name"] for i in doc["skins"][0]["joints"]]
    mats = np.stack([d[k] for k in joints], axis=1)
    eyes = [fit.mesh(doc, arr, k) for k in ("Iris", "Iris.001")]
    points, _, idx = geometry()["shield"]
    sword, _, ix = geometry()["sword"]
    blocked = []
    for i, driver in enumerate(mats):
        plate = (points @ q["left_rotation"][i].T + q["left_origin"][i])[idx]
        if include_sword:
            blade = (sword @ q["rotation"][i].T + q["origin"][i])[ix]
            plate = np.concatenate((plate, blade))
        a, b, c = plate.transpose(1, 0, 2)

        def intersects(p, target):
            M = np.stack([b - a, c - a, np.broadcast_to(p - target, a.shape)], axis=2)
            keep = np.abs(np.linalg.det(M)) > 1e-11
            u, v, w = np.linalg.solve(M[keep], (p - a[keep])[..., None])[..., 0].T
            return int(((u >= 0) & (v >= 0) & (u + v <= 1) & (w >= 0) & (w <= 1)).any())

        pt = [fit.posed(driver, e)[0].mean(0) for e in eyes]
        blocked.append(
            [
                sum(intersects(p, end(p)) for p in pt)
                for end in [
                    lambda p: p + [0, 0, 1.5],
                    lambda p: np.array([0, 1.45, 1.6]),
                    lambda p: q["impact"],
                ]
            ]
        )
    return {
        k: {
            "one": int((v == 1).sum()),
            "both": int((v == 2).sum()),
            "at_hit": int(v[48]),
        }
        for k, v in zip(["forward", "opponent_face", "tip_point"], np.array(blocked).T)
    }


def run():
    _, doc, arr = read(SRC)
    bind = profile(doc, arr)
    src = h.BASE / "astraArt18/fitting/motion707/amemori_sumiha.glb"
    raw, d, a = read(src)
    t, q = tracks(d, a, S)
    q0 = dict(np.load(h.BASE / "motion578/body" / (S + "_101.npz")))
    data = {"baseline_sha": sha256(raw).hexdigest(), "branches": {}}
    assert np.array_equal(t, q0["time"])
    for k, v in q.items():
        if k[1] == "rotation" and k[0] in q0:
            assert np.min(np.abs(np.sum(q0[k[0]] * v, axis=1))) > 0.99999
    assert np.max(np.abs(q["Hips", "translation"] - q0["hip"])) < 1e-6
    rows = []
    for name, path in [
        ("707", h.BASE / "motion578"),
        ("A", OUT),
        ("B", OUT / "reverse"),
    ]:
        file = path / "body" / (S + "_101.npz")
        val = dict(np.load(file))
        m, deform = fk(doc, arr, val)
        rep = {
            "sha": sha256(file.read_bytes()).hexdigest(),
            "vision": sight(val, deform, doc, arr),
            "transitions": {},
        }
        for side in h.SIDES:
            block = axes(bind, val, side)
            rep[side] = {
                "min": block.min(0).tolist(),
                "max": block.max(0).tolist(),
                "twist_peak_k": int(abs(block[:, 1]).argmax()),
            }
            for i, y in enumerate(block):
                rows.append([name, side, i, i / 4, *y])
        for suffix in ["front", "dash"]:
            key = S.replace("sweep", suffix)
            pp = sorted((h.BASE / "motion553/body").glob(key + "*.npz"))
            old = next(dict(np.load(x)) for x in pp if "mount" in np.load(x))

            def delta(u, v):
                return float(
                    np.degrees((R.from_matrix(u).inv() * R.from_matrix(v)).magnitude())
                )

            rep["transitions"][suffix] = dict(
                mount_delta_deg=delta(old["mount"][:3, :3], val["mount"][:3, :3]),
                blade_delta_deg=delta(old["rotation"][-1], val["rotation"][0]),
                left_mount_delta_deg=delta(
                    old["left_mount"][:3, :3], val["left_mount"][:3, :3]
                ),
            )
        rep["vision_both_tools"] = sight(val, deform, doc, arr, True)
        data["branches"][name] = rep
        print(
            name,
            rep["vision"],
            [round(x["mount_delta_deg"], 1) for x in rep["transitions"].values()],
        )
    with (OUT / "axes.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            "version side k120 f30 flexion roll signed_plane wrist_bend wrist_twist".split()
        )
        w.writerows(rows)
    (OUT / "comparison.json").write_text(json.dumps(data, indent=2))


if __name__ == "__main__":
    run()
