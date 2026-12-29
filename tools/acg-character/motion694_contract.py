"""Game clock, forward launch, hand contact and idle/shot seam checks."""

from hashlib import sha256
import json
import numpy as np
from motion694_body import CLIPS, OUT, h
import motion621_check as audit


def check():
    audit.OUT = OUT
    summary = {}
    bones = json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
    poses = {}
    for clip, n in CLIPS.items():
        path = OUT / f"{clip}_{4 * (n - 1) + 1}.npz"
        original = np.load(OUT / f"{clip}_{n}.npz")
        d, w, skin, f, labels, q, xyz, rot = audit.load(clip, 1)
        for k in d:
            sample = (
                d[k][::4] if d[k].ndim > 0 and len(d[k]) == len(d["time"]) else d[k]
            )
            assert np.array_equal(sample, original[k]), k
        poses[n] = d
        summary[clip] = r = {
            "sha256": sha256(path.read_bytes()).hexdigest(),
            "native_matches_dense": True,
            "mount": d["mount"].tolist(),
            "finger_clearance_mm": {},
            "poses": {},
        }
        keys = [0, 30, 59] if n == 60 else [0, 3, 6, 9, 11, 12, 14, 15, 16, 18, 21]
        for i in keys:
            ix = i * 4
            r["poses"][str(i)] = {
                k: w[k][i * 16, :3, 3].round(5).tolist()
                for k in [
                    "Hips",
                    "LeftUpperArm",
                    "LeftLowerArm",
                    "LeftHand",
                    "RightUpperArm",
                    "RightLowerArm",
                    "RightHand",
                ]
            }
            r["poses"][str(i)].update(
                aim=d["aim"][ix].round(5).tolist(),
                mouthpiece=d["mouthpiece"][ix].round(5).tolist(),
                muzzle=d["muzzle"][ix].round(5).tolist(),
            )
        # The cylindrical middle of this grip has radius 16 mm between -59 and +54 mm.
        local = (skin(0) - xyz[0]) @ rot[0]
        for digit in list(h.DIGITS) + ["Hand"]:
            mask = np.char.startswith(np.asarray(labels, dtype=str), "Right" + digit)
            points = local[np.unique(f[mask])]
            pts = points[(points[:, 1] > -0.059) & (points[:, 1] < 0.054)]
            r["finger_clearance_mm"][digit] = round(
                float(1000 * np.linalg.norm(pts[:, ::2], axis=1).min() - 16), 3
            )
        print(clip, r["finger_clearance_mm"])
    a, b = poses[60], poses[22]
    for k in list(bones) + ["hip", "mouthpiece", "rotation", "origin"]:
        assert (
            np.allclose(a[k][0], a[k][-1])
            and np.allclose(a[k][0], b[k][0])
            and np.allclose(b[k][-1], b[k][0])
        ), k
    assert int(b["release_frame"]) == 14 and b["dart_visible"].nonzero()[0][0] == 56
    assert np.allclose(b["aim"][56], [0, 0, 1])
    assert np.allclose(b["dart_origin"][56] - b["muzzle"][56], [0, 0, 0.032])
    (OUT.parent / "contract.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    check()
