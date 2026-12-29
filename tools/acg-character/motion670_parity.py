"""Compare every local joint of the exported GLB with the corresponding fitted trial."""

import json
import csv
from hashlib import sha256
from collections import Counter
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from motion630_core import skeleton, channels
from motion429_rig import require
from human_deformation import read
from motion668_review import PACK, ART


def sample(tracks, i, node, a, t, path):
    if (i, path) not in tracks:
        return np.tile(
            node.get(path, [0, 0, 0, 1] if path == "rotation" else [0, 0, 0]),
            (len(t), 1),
        )
    s = tracks[i, path]
    tt = a(s["input"]).ravel()
    q = a(s["output"]).astype(float)
    require(s.get("interpolation", "LINEAR") == "LINEAR", "curve")
    if path == "rotation":
        return Slerp(tt, R.from_quat(q))(np.clip(t, *tt[[0, -1]])).as_quat()
    return np.stack([np.interp(t, tt, v) for v in q.T], axis=1)


def compare(d, a, c, frames):
    t = np.array([r["time"] for r in frames])
    nodes, slot = skeleton(d)
    tracks = channels(c, slot)
    out = {}
    for i, node in enumerate(nodes):
        k = node["name"]
        if k not in frames[0]["joints"]:
            continue
        q = sample(tracks, i, node, a, t, "rotation")
        actual = np.array([r["joints"][k][3:] for r in frames])
        out[k] = np.degrees((R.from_quat(q).inv() * R.from_quat(actual)).magnitude())
    return out


def main():
    raw, d, a = read(PACK / "Amemori-428-motions.glb")
    require(
        sha256(raw).hexdigest()
        == json.loads((PACK / "manifest.json").read_bytes())["sha256"],
        "export",
    )

    def rows(p):
        with p.open(encoding="utf-8-sig") as f:
            return {r["clip"]: r for r in csv.DictReader(f)}

    reg = rows(ART / "motion438/register.csv")
    vis = rows(ART / "motion639/visual.csv")
    stats = []
    for c in d["animations"]:
        k = c["name"]
        p = ART / "motion438" / reg[k]["image"]
        raw = p.with_suffix(".json").read_bytes()
        if k in vis:
            require(sha256(raw).hexdigest() == vis[k]["receipt_sha256"], k)
        v = json.loads(raw)
        require(v["clip"] == k, k)
        diff = compare(d, a, c, v["frames"])
        peak = max(diff, key=lambda b: diff[b].max())
        row = dict(
            clip=k,
            mode="bare" if k in vis else "held",
            frames=len(v["frames"]),
            bones=len(diff),
            peak=peak,
            frame=diff[peak].argmax(),
            degrees=round(diff[peak].max(), 6),
        )
        for tag, suffix in dict(
            arm=("UpperArm", "LowerArm"),
            wrist=("Hand",),
            digit=("Proximal", "Intermediate", "Distal"),
        ).items():
            row[tag] = round(
                max(
                    (val.max() for key, val in diff.items() if key.endswith(suffix)),
                    default=-1,
                ),
                6,
            )
        row.update({b: round(x.max(), 6) for b, x in diff.items()})
        stats.append(row)
    print(Counter((r["mode"], r["bones"]) for r in stats))
    for mode in ["bare", "held"]:
        sub = [r for r in stats if r["mode"] == mode]
        print(
            mode,
            {
                col: [sum(r[col] > s for r in sub) for s in [0.01, 1, 10]]
                for col in ["arm", "wrist", "digit", "degrees"]
            },
        )
        print(
            [
                (r["clip"], r["peak"], r["degrees"])
                for r in sorted(sub, key=lambda r: -r["degrees"])[:8]
            ]
        )
    with (PACK / "room-deltas.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for r in stats for k in r))
        )
        w.writeheader()
        w.writerows(stats)


if __name__ == "__main__":
    main()
