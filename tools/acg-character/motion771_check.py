"""Test fitted weapon and body surfaces at every sword solution sample."""

import json
from hashlib import sha256
import numpy as np
from motion771_body import OUT, k, r
from motion433_grip import geometry
from motion732_skin import skin_mesh, regions, deform_blocks, hits, fk
from motion462_verify import overlap


def run():
    _, d, a = r.read(r.SOURCE)
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    blocks, checks = regions(names, faces, j, w, x)
    f = OUT / f"body/{k}_93.npz"
    data = dict(np.load(f))
    _, pose = fk(d, a, data)
    matrices = np.stack([pose[name][:, :3, :] for name in names], 1)
    gear = {}
    for s in r.h.SIDES:
        p, n, _, idx, _ = geometry(s)
        gear[s] = (p, n, idx)
    log = dict(body=sha256(f.read_bytes()).hexdigest(), skin={}, weapon={})
    for i in range(len(matrices)):
        v = deform_blocks(matrices[i], j, w, x)
        z = hits(v, blocks, checks)
        if z:
            log["skin"][i] = z
        for s, prefix in (("Right", ""), ("Left", "left_")):
            local = (v - data[prefix + "origin"][i]) @ data[prefix + "rotation"][i]
            z = overlap(local, faces.reshape(-1, 3), labels, gear[s])
            if z:
                log["weapon"][s + str(i)] = z
        if i % 12 == 0:
            print(i, len(log["skin"]), len(log["weapon"]), flush=True)
    log["samples"] = i + 1
    print(list(log["skin"].items())[:1], list(log["weapon"].items())[:1])
    (OUT / "contacts.json").write_text(json.dumps(log, indent=2, default=int))


if __name__ == "__main__":
    run()
