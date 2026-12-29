"""Measure clearance to the first hammer or axe head face on the 120 Hz rig."""

from motion817_stage import c, STAGE, HOME, write
from motion818_heavy import apply, np
from motion813_hammer import triangle, skin_mesh, linear, skin_fk
import sys

s = c.Study(STAGE)
apply(s)
names, x, _, _, faces, j, w = skin_mesh(s.d, s.a)
skins = {}


def pose_data(label, x, j, w, glove=False):
    strongest = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
    hand = np.isin(
        strongest,
        [
            n
            for n in names
            if n.startswith("Right")
            and any(
                b in n for b in ("Hand", "Index", "Thumb", "Little", "Middle", "Ring")
            )
        ],
    )
    if hand.any():
        if glove:
            assert hand.sum() > 0.5 * len(hand)
            hand[:] = True
        skins[label] = linear(names, x[hand], j[hand], w[hand])


pose_data("hand", x, j, w)
for node in s.d["nodes"]:
    if not node.get("name", "").startswith("Fingerless glove") or "mesh" not in node:
        continue
    assert node["skin"] == 0
    for i, p in enumerate(s.d["meshes"][node["mesh"]]["primitives"]):
        a = p["attributes"]
        pose_data(
            node["name"] + str(i),
            s.a(a["POSITION"]),
            s.a(a["JOINTS_0"]).astype(int),
            s.a(a["WEIGHTS_0"]),
            True,
        )
print({k: matrix.shape for k, matrix in skins.items()}, flush=True)
assert len(skins) > 1
out = {}
for k, q in s.edits.items():
    r = s.menu[k]
    part = s.kit(r["camera"])["parts"][s.track(k)["held"]]
    tri = triangle(part)
    first = tri[tri[:, :, 1].min(1) > 0.45, :, 1].min()
    axis = q["rotation"][:, :, 1]
    _, D = skin_fk(s.d, s.a, q)
    F = np.concatenate(
        [np.einsum("nij,ni->nj", D[n][:, :3], axis) for n in names], axis=1
    )
    delta = (axis * q["origin"]).sum(1)
    out[k] = {}
    for label, matrix in skins.items():
        gap = 1000 * (first + delta - (matrix @ F.T).max(0))
        out[k][label] = dict(
            samples=len(gap), minimum_mm=float(gap.min()), tick=float(gap.argmin() / 4)
        )
for stem in ("axe_hammer_2h", "axe_2h"):
    for label in skins:
        group = {k: x[label] for k, x in out.items() if s.menu[k]["stem"] == stem}
        print(
            stem,
            label,
            sum(r["samples"] for r in group.values()),
            min((r["minimum_mm"], k, r["tick"]) for k, r in group.items()),
            flush=True,
        )
write(HOME.with_name("motion818") / "heavy" / (sys.argv[1] + ".json"), out)
