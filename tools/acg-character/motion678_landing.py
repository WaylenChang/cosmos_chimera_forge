"""Bridge between two 30 Hz elbow-clearance samples using the observed shoulder swing."""

from scipy.spatial.transform import Rotation as R
import numpy as np
import json
from motion676_candidate import skin, propose, inject, require, ART
from motion670_parity import skeleton, channels
from motion445_skin import deform_blocks

OUT = ART / "motion678"
K = "chr_jump_land"
B = "LeftUpperArm"


def run():
    skin.setup()
    trial, _ = propose(K)
    nodes, slot = skeleton(skin.d)
    tracks = channels(skin.clips[K], slot)
    s = tracks[next(i for i, n in enumerate(nodes) if n["name"] == B), "rotation"]
    orig = R.from_quat(skin.a(s["output"]))
    mounted = R.from_quat(trial[B])
    delta = (mounted * orig.inv()).as_rotvec()
    print(len(orig), np.degrees(np.linalg.norm(delta, axis=1)).round(3))
    require(len(orig) == 39, "timeline")
    # Increase only the measured separation of the left arm at the dip.
    # Test the two surrounding intervals as well as the f11-12 flank.
    from motion670_parity import sample

    t = np.arange(9 * 16, 15 * 16 + 1) / 480
    q = {
        (nodes[i]["name"], p): sample(tracks, i, nodes[i], skin.a, t, p)
        for i, p in tracks
    }
    names, x, j, w, chunks, checks = skin.surface
    for scale in [0.125, 0.25, 0.375, 0.5]:
        extra = (
            delta
            * np.array([scale if i in (11, 12) else 0 for i in range(len(orig))])[
                :, None
            ]
        )
        trial[B] = (R.from_rotvec(extra) * mounted).as_quat().astype("<f4")
        inject(trial, q, t)
        world = skin.h.pose(skin.doc["nodes"], skin.order, q, len(t))
        mats = np.stack([world[n] @ skin.inv[n] for n in names], axis=1)[:, :, :3, :]
        if any(skin.hits(deform_blocks(m, j, w, x), chunks, checks) for m in mats):
            continue
        report = skin.solve(K, 120, lambda q, t: inject(trial, q, t))
        print(report, scale, flush=True)
        require(not report["hits"], "residual")
        report.update(
            dense480=[9, 15],
            scale=scale,
            extra_degrees=np.degrees(np.linalg.norm(extra, axis=1)).tolist(),
        )
        OUT.mkdir(exist_ok=True)
        np.savez(OUT / (K + ".npz"), **trial)
        (OUT / (K + ".json")).write_text(json.dumps(report, indent=2))
        break
    else:
        raise ValueError("unresolved")


if __name__ == "__main__":
    run()
