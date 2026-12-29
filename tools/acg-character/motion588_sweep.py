"""Dense checks of the review target and the closest head/guard approach."""

import json
import numpy as np
from motion588_check import target_distance, traces
from motion588_body import BASE, OUT, DASH, KEY, SRC, read, prop, check
from motion434_screen import fk, skin_mesh


def run():
    _, doc, arr = read(SRC / "amemori_sumiha.glb")
    names, x, _, _, faces, j, w = skin_mesh(doc, arr)
    labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
    use = np.unique(faces[(labels[faces] == "Head").any(1)])
    core = json.loads((BASE / "motion429/rig.json").read_bytes())["core"]
    q = dict(np.load(OUT / f"{DASH}_{4 * max(KEY[DASH]) + 1}.npz"))
    i = 56
    target = q["origin"][i] + q["rotation"][i] @ prop.edge()
    for _ in range(3):
        q = traces(q, core)
    distance = target_distance(q, target) * 1000
    indices = np.where(distance <= 20)[0]
    check(
        56 * 8 in indices and max(np.diff(indices), default=0) <= 1,
        "Expected single contact window",
    )
    _, d = fk(doc, arr, q)
    # A separating plane perpendicular to sword-local Z proves a lower
    # distance bound for every triangle in the head selection at these times.
    p, c, f = prop.geometry()
    frames = np.arange(25 * 8, 45 * 8 + 1)
    cloud = np.zeros((len(frames), len(use), 3))
    for k, bone in enumerate(names):
        ids, t = np.where((j[use] == k) & (w[use] > 0))
        if not len(ids):
            continue
        v = use[ids]
        M = d[bone][frames, :3]
        a = x[v] @ M[:, :, :3].transpose(0, 2, 1) + M[:, None, :, 3]
        cloud[:, ids] += a * w[v, t][None, :, None]
    projected = np.einsum(
        "ijk,ik->ij", cloud - q["origin"][frames, None], q["rotation"][frames, :, 2]
    )
    margin = (p[:, 2].min() - projected.max(1)) * 1000
    result = dict(
        clip=DASH,
        hz=960,
        test_center_m=target.tolist(),
        test_radius_mm=20,
        sword_contact_samples=indices.tolist(),
        times_s=q["time"][indices].tolist(),
        recovery_from_120Hz_key=76,
        recovery_min_mm=float(min(distance[76 * 8 :])),
        head_indices=len(use),
        head_window_120Hz=[25, 45],
        head_separating_plane_mm=float(min(margin)),
        head_closest_bound_time_s=float(q["time"][frames[margin.argmin()]]),
    )
    print(result)
    check(min(margin) > 5, "Head separation")
    (OUT.parent / "sweep.json").write_text(
        json.dumps(result, indent=2), encoding="utf8"
    )


if __name__ == "__main__":
    run()
