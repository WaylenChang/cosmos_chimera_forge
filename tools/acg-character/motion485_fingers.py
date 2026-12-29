"""485 palm/finger self-contact, hand orientation and unchanged-key diagnostics."""

import json
import numpy as np
from motion485_climb import read, source, fk, CLIP, OUT, STAGE, MODEL, SIDES
from motion430_fist import surface, candidates, deform, intersections


def main():
    _, doc, arr = read(STAGE / MODEL)
    q, inv, j = source(doc, arr)
    base, _ = fk(doc, arr, q)
    patch = dict(np.load(OUT / (CLIP + ".npz")))
    q.update(patch)
    m, d = fk(doc, arr, q)
    info = {}
    for s in SIDES:
        faces, labels, groups, pts = surface(doc, arr, s)
        anchor = s + "Hand"
        rel = {k: np.linalg.inv(m[anchor]) @ d[k] for k in groups}
        clearance = {}
        offset = {}
        for key in ("UpperArm", "LowerArm", "Hand"):
            bone = s + key
            dx = (m[bone] - base[bone])[:, :3, 3]
            shift = np.linalg.norm(dx, axis=1)
            offset[key] = dict(
                peak_mm=float(shift.max() * 1000),
                peak_key=int(shift.argmax()),
                median_mm=float(np.median(shift) * 1000),
            )
        for i in range(len(q["time"])):
            p = deform(groups, {k: v[i] for k, v in rel.items()}, len(pts))
            ij = candidates(p, faces)
            crossed = intersections(p, faces, labels, ij)
            if crossed:
                clearance[i] = dict(crossed)
        use = slice(24, 54)
        facing = -d[anchor][use, :3, 1]
        palm = np.degrees(np.arccos((-facing[:, 1]).clip(-1, 1)))
        fore = np.degrees(
            np.arccos(
                (
                    (m[s + "MiddleDistal"][use, :3, 3] - m[anchor][use, :3, 3])[:, 2]
                    / np.linalg.norm(
                        m[s + "MiddleDistal"][use, :3, 3] - m[anchor][use, :3, 3],
                        axis=1,
                    )
                ).clip(-1, 1)
            )
        )
        mounted = j[anchor][:, :3] - j["Hips"][:, :3]
        errors = 1000 * np.linalg.norm(
            mounted - (base[anchor][:-1, :3, 3] - base["Hips"][:-1, :3, 3]), axis=1
        )
        info[s] = dict(
            hand_crossings=clearance,
            displacement=offset,
            palm_down_deg=[float(np.median(palm)), float(palm.max())],
            middle_forward_deg=[float(np.median(fore)), float(fore.max())],
            mounted_to_source_peak_mm=float(errors.max()),
            mounted_peak_key=int(errors.argmax()),
            mounted_F48_mm=float(errors[48]),
        )
        print(s, str(info[s])[:580], flush=True)
    info["core_invariant_error"] = max(
        float(abs(m[k] - base[k]).max()) for k in q if k not in patch and k in m
    )
    gap = abs(m["RightHand"][24:54, 1, 3] - m["LeftHand"][24:54, 1, 3])
    info["wrist_vertical_gap_mm"] = [
        float(np.median(gap) * 1000),
        float(gap.max() * 1000),
    ]
    info["keys"] = len(q["time"])
    (OUT / "hands.json").write_text(json.dumps(info, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
