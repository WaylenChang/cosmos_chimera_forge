"""Project Dagger and Wand with measured fit to the 428 hand."""

from hashlib import sha256
from functools import lru_cache
import numpy as np
from motion543_prop import h, read, SRC as SRC, spec as spec
from motion433_guard import rot
from motion430_fist import hand_pose, surface, deform, candidates, intersections
from motion430_axe import tool_hits

OUT = h.BASE / "motion590"
PIN = dict(
    Dagger="47f6a413d7023028e1ad6c542f220b320739a216f6cec97de8bcf4de8b49eb88",
    Wand="e8ce215a48be64a382e52ad2ec055bd6da82a7c934c4436931db531ed341203c",
)


def shape(inv, amount):
    return hand_pose(
        "Left",
        inv,
        {
            k: tuple(np.array(angles) * amount)
            for k, angles in dict(
                Index=(24, 28, 17),
                Middle=(27, 33, 18),
                Ring=(29, 36, 21),
                Little=(32, 39, 23),
            ).items()
        },
        ((18, 8, 17), (15, 7, 6), (17, 4, 0)),
    )


@lru_cache(None)
def build(name, extension=0.0):
    raw, d, a = read(h.BASE / f"release-room/routes/media/{name}.glb")
    h.check(sha256(raw).hexdigest() == PIN[name], "Weapon digest")
    p = d["meshes"][0]["primitives"][0]
    x, c = [a(p["attributes"][k])[:, :3].astype(float) for k in ["POSITION", "COLOR_0"]]
    f = a(p["indices"]).astype("i4").reshape(-1, 3)
    if name == "Dagger":
        if extension:
            x[:96, [0, 2]] *= 0.98
        x[:96, 1] *= 1 + extension / 0.076
        x[96:132, 1] -= extension
        x[:, 1] += 0.038 + extension * 0.55
        x = x @ rot(-90).T
    else:
        # Add a 2.13 mm grip allowance to the taper. Unchanged ring and shaft length.
        x[:96, [0, 2]] *= 1 + 0.00213 / np.where(x[:96, 1:2] < 0, 0.014, 0.018)
        x[:, 1] += 0.033
    return x, c, f


def geometry():
    return dict(dagger=build("Dagger", 0.046), wand=build("Wand"))


def verify():
    _, d, a = read(SRC)
    order, inv, _ = h.rig(d, a)
    tri, names, groups, pts = surface(d, a, "Right")
    frame, center, fingers, _ = spec("Right", inv)
    world = h.pose(
        d["nodes"], order, {(k, "rotation"): v[None, :] for k, v in fingers.items()}, 1
    )
    v = deform(groups, {k: m[0] @ inv[k] for k, m in world.items()}, len(pts))
    v = (v - np.linalg.inv(inv["RightHand"])[:3, 3] * 1000) @ frame.T + center * 1000
    print("self", dict(intersections(v, tri, names, candidates(v, tri))))
    for key, mesh in [("original", build("Dagger")), *geometry().items()]:
        x, _, f = mesh
        print(key, x.min(0), x.max(0), dict(tool_hits(v, tri, names, x, f)))


if __name__ == "__main__":
    verify()
