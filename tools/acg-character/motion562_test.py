from motion562_body import OUT, SRC, CLIPS, KEY, read
import numpy as np
from motion562_verify import contact
from motion434_screen import fk, skin_mesh

_, doc, arr = read(SRC / "amemori_sumiha.glb")
names, x, n, c, faces, j, w = skin_mesh(doc, arr)
labels = np.asarray(names)[j[np.arange(len(j)), w.argmax(1)]]
core = np.isin(labels, ["Hips", "Spine", "Chest", "UpperChest", "Neck", "Head"])
body = faces[core[faces].any(1)]
arms = {s: faces[(labels[faces] == s + "UpperArm").any(1)] for s in ["Left", "Right"]}
use = np.unique(np.concatenate([body, *arms.values()]))
for clip in CLIPS:
    q = dict(np.load(OUT / f"{clip}_{4 * max(KEY[clip]) + 1}.npz"))
    m, d = fk(doc, arr, q)
    hit = []
    for i in range(0, len(q["time"]), 4):
        transform = np.stack([d[k][i, :3] for k in names])
        mat = np.einsum("ntij,nt->nij", transform[j[use]], w[use])
        v = np.zeros_like(x)
        v[use] = np.einsum("nij,nj->ni", mat[:, :, :3], x[use]) + mat[:, :, 3]
        L, H = [contact(v, arms[s], body, x) for s in arms]
        if L or H:
            hit.append((i // 4, len(L), len(H), round(max(L + H))))
    print(clip, hit[:18], len(hit), flush=True)
