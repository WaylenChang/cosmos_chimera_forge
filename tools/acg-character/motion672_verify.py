"""Check rigid attachment under interpolation, not just at the authored knots."""

from motion672_audit import OUT, CLIP, STAGE, geometry
import motion614_check as check
from motion672_body import mount
import numpy as np
import json
from scipy.spatial.transform import Rotation as R
from hashlib import sha256


def main():
    check.OUT = OUT / "body"
    p, c, f = geometry()["staff"]
    summary = {}
    for step in [1, 4]:
        data, w, skin, faces, labels, q, xyz, rot = check.load("ranged_arc", step)
        hands = ["Left", "Right"]
        peak = {}
        for s in hands:
            transform = np.concatenate([rot, xyz[:, :, None]], axis=2)
            hand = w[s + "Hand"]
            local = np.linalg.inv(hand) @ np.concatenate(
                [transform, np.broadcast_to([0, 0, 0, 1], (len(hand), 1, 4))], 1
            )
            residual = (local[:, :3] - local[0, :3]) @ np.r_[
                0, check.prop.GRIP[s], 0, 1
            ]
            orientation = R.from_matrix(local[:, :3, :3])
            foot = w[s + "Foot"][:, :3, 3]
            peak[s] = dict(
                socket_mm=float(np.max(np.linalg.norm(residual, axis=1)) * 1000),
                roll_error_deg=float(
                    np.rad2deg((orientation[0].inv() * orientation).magnitude()).max()
                ),
                ankle_mm=float(np.max(np.linalg.norm(foot - foot[0], axis=1)) * 1000),
            )
        summary[len(q["Hips"])] = peak
        if step == 1:
            hits = {}
            hands_mask = np.flatnonzero(
                np.isin(
                    labels,
                    [
                        s + a + b
                        for s in hands
                        for a in check.h.DIGITS
                        for b in check.h.LINKS
                    ]
                    + [s + "Hand" for s in hands],
                )
            )
            for i in range(len(xyz)):
                v = (skin(i) - xyz[i]) @ rot[i]
                # Hand triangles against the original shaft, including interpolation.
                a = check.tool_hits(
                    v * 1000, faces[hands_mask], labels[hands_mask], p, f[:32]
                )
                if a:
                    hits[i / 16] = dict(a)
            summary["dense_crossings"] = hits
            print("cross", str(hits)[:160], flush=True)
    before = (STAGE / "studio.js").read_text(encoding="utf8")
    updated = mount(before)
    assert mount(updated) == updated

    def parse(s):
        return json.loads(s.split("const props619=")[1].split(";", 1)[0])

    a, b = parse(before), parse(updated)
    poses = np.array(b["tracks"][CLIP]["pose"])
    a["tracks"][CLIP]["pose"] = poses.tolist()
    assert a == b
    summary["pose_rows"] = len(poses)
    summary["files"] = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in check.OUT.glob(CLIP + "*.npz")
    }
    (OUT / "rigid.json").write_text(json.dumps(summary, indent=1))
    print(str(summary)[:650])


if __name__ == "__main__":
    main()
