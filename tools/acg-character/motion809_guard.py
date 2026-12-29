"""Measure the enlarged guard surfaces in front of the upper torso."""

import base64

from motion809_stage import STAGE, OUT, HOME, group, m, np, read, write, base
from motion809_geo import unpack
from motion797_floor import fk
from scipy.spatial.transform import Rotation


def nearest(p, tri):
    # Closest edge in transverse projection. Exclude geometry behind the chest.
    lines = tri[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
    a, b = p[lines[:, 0]], p[lines[:, 1]]
    v = b - a
    t = (
        -(v[:, :2] * a[:, :2]).sum(1) / np.maximum(1e-16, (v[:, :2] ** 2).sum(1))
    ).clip(0, 1)
    sample = a + t[:, None] * v
    sample = np.vstack([sample, p])
    sample = sample[(sample[:, 2] > 0.075) & (sample[:, 2] < 0.65)]
    assert len(sample)
    transverse = np.linalg.norm(sample[:, :2], axis=1)
    i = transverse.argmin()
    return dict(offset=sample[i].tolist(), transverse=float(transverse[i]))


def inspect():
    rig = base.profile(*m.read(STAGE / m.MODEL)[1:])
    js = (STAGE / "studio.js").read_text("utf8")
    paired = base.catalog(js, "paired794")[2]
    by = {}

    def geometry(tag):
        if tag not in by:
            by[tag] = group(js, tag)[2]
        return by[tag]

    results = []
    for r in read(OUT / "trial.json"):
        key = r["clip"]
        if not (key.startswith("chr_def_") or r["folder"] == "legacy"):
            continue
        q = dict(np.load(HOME / r["folder"] / r["file"]))
        tag = r["camera"]
        g = geometry(tag)
        t = g["tracks"][key]
        idx = 4 * (r["event"] or r["frames"] // 2)
        W = fk(q, rig)
        chest = 0.4 * W["Chest"][1][idx] + 0.6 * W["Neck"][1][idx]

        def test(part, R, P, alternate=None):
            tri = np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)
            p = unpack(part["position"]) if alternate is None else alternate
            return nearest(p @ R.T + P - chest, tri)

        points = []
        if tag == 446:
            sample = t[idx // 4]
            for name in ["limbs", "grip"]:
                part = g["geometry"][name]
                x = sample["draw"] * (len(part["positions"]) - 1)
                i = int(x)
                j = min(i + 1, len(part["positions"]) - 1)
                p = (1 - x + i) * unpack(part["positions"][i]) + (x - i) * unpack(
                    part["positions"][j]
                )
                points.append(
                    test(
                        part,
                        Rotation.from_quat(sample["q"]).as_matrix(),
                        np.array(sample["p"]),
                        p,
                    )
                )
        else:
            k = r["held"]
            if tag == 613:
                part = paired["twin"]["right"]
            elif tag == 612:
                part = g["parts"][t["profile"]]
            elif tag == 585 and k == "spear":
                part = geometry(516)["parts"][k]
            else:
                part = g["parts"][k]
            if "pose" in t and "mount" not in t:
                stride = (len(t["pose"]) - 1) // (4 * r["frames"])
                pose = t["pose"][stride * idx]
                points.append(
                    test(
                        part,
                        Rotation.from_quat(pose[3:]).as_matrix(),
                        np.array(pose[:3]),
                    )
                )
            else:
                for side, prefix in [("Right", ""), ("Left", "left_")]:
                    if prefix + "mount" not in t or prefix and tag not in [613, 612]:
                        continue
                    M = np.array(t[prefix + "mount"]).reshape(4, 4).T
                    R, P = fk(q, rig, side)[side + "Hand"]
                    mesh = paired["twin"]["left"] if tag == 613 and prefix else part
                    points.append(
                        test(mesh, R[idx] @ M[:3, :3], P[idx] + R[idx] @ M[:3, 3])
                    )
        results.append(
            dict(
                clip=key,
                tick=idx / 4,
                candidates=points,
                closest=min(points, key=lambda a: a["transverse"]),
            )
        )
    write(OUT / "guard-surfaces.json", results)
    for r in sorted(results, key=lambda z: -z["closest"]["transverse"])[:12]:
        print(r["clip"], np.round(r["closest"]["offset"], 3))
    print("Total", len(results))


if __name__ == "__main__":
    inspect()
