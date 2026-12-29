"""Original transverse strike from the 428 bind. Stateless linkage only from 449."""

from motion449_sword import frame, grip, hand_pose, THUMB, payload, h, read, SOURCE
from motion691_source import write, OUT
from motion449_check import order_all
from scipy.interpolate import PchipInterpolator
import numpy as np
import json
import hashlib

CLIP = "chr_atk_sword_1h_sweep"
EVENT = 12
TARGET = np.array([0.0, 1.30, 1.0])
# Independent authoring controls in actor space, +X left, +Z forward.
# pelvis xyz and yaw, trunk yaw/pitch/bank, foot extension/lift (held),
# shield offset, yaw and rake, humerus and forearm bearing/elevation, roll and bend.
# fmt: off
REST=[-.006,.799,-.006,-5,-10,7,0,0,0, .148,-.142,.207,36,-10, -26,-57,12,5,21,24]
PLAN={
0:REST,
4:[-.022,.790,-.017,-10,-22,6,3,0,0, .164,-.115,.205,39,-7, -37,-48,7,0,38,23],
7:[-.043,.772,-.029,-18,-38,5,4,0,0, .179,-.065,.201,40,-5, -56,-37,-23,14,59,25],
9:[-.031,.769,-.019,-12,-29,6,4,0,0, .196,-.016,.182,55,1, -35,-27,-12,18,77,26],
11:[.001,.780,.011,4,5,7,1,0,0, .218,-.042,.050,83,2, 14,-24,19,10,86,27],
12:[.014,.785,.022,12,24,8,-2,0,0, .222,-.059,-.015,98,0, 39,-27,42.42,5.7,88,28],
13:[.024,.787,.026,18,43,9,-4,0,0, .231,-.078,-.097,117,-3, 60,-25,65,7,88,26],
15:[.041,.781,.018,22,57,10,-5,0,0, .240,-.123,-.161,141,-6, 89,-23,96,11,88,25],
17:[.042,.775,.015,21,53,9,-6,0,0, .234,-.14,-.165,143,-6, 90,-26,99,7,89,24],
20:[.021,.787,.004,11,32,8,-3,0,0, .233,-.15,-.069,107,-4, 62,-46,68,2,70,25],
23:[.003,.797,-.004,1,4,6,-1,0,0, .195,-.146,.127,59,-6, 10,-62,31,0,32,23],
27:REST}
# fmt: on
def calibrate():
    obs = write()
    assert obs[143][2, 0] - obs[147][2, 0] > 60
    raw, d, a = read(SOURCE)
    assert hashlib.sha256(raw).hexdigest() == h.MODEL
    order, inv, _ = h.rig(d, a)
    order_all(d, order)
    b = {k: np.linalg.inv(v) for k, v in inv.items()}
    profile = json.loads((OUT.parent / "motion429/rig.json").read_bytes())
    parent = {k: v["parent"] for k, v in profile["bones"].items()}
    for k in profile["core"]:
        assert np.linalg.norm(b[k][:3, 3] - profile["bones"][k]["origin_m"]) < 1e-6
    hands = {s: grip(s, inv) for s in h.SIDES}
    for side in h.SIDES:
        angles = hand_pose(side, inv, thumb=THUMB)
        for link in h.LINKS:
            k = side + "Thumb" + link
            hands[side][2][k] = angles[k]
    return d, a, order, inv, b, parent, hands


def poses(rig, plan=PLAN, sub=4):
    path = PchipInterpolator(list(plan), list(plan.values()))(
        np.arange(27 * sub + 1) / sub
    )
    return [frame(row, *rig[4:]) for row in path]


def generate():
    rig = calibrate()
    d, a, order, inv, b, parent, hands = rig
    from motion655_crouch import soles

    floors = soles(d, a)
    rise = -min(float(x[:, 1].min()) for x in floors.values())
    p = poses(rig)
    positions, q, props, stats = zip(*p)
    t = np.arange(len(p), dtype="<f4") / 120
    hip = np.stack([v["Hips"] for v in positions])
    hip[:, 1] += rise
    paths = dict(time=t, hip=hip.astype("<f4"))
    for k in q[0]:
        v = np.stack([s[k] for s in q])
        v[1:] *= np.cumprod(np.where((v[1:] * v[:-1]).sum(axis=1) < 0, -1, 1))[:, None]
        paths[k] = v.astype("<f4")
    assert len(paths) == 55
    kit = payload(d, a)
    for side, prefix in [("Right", ""), ("Left", "left_")]:
        mat = np.stack([v[side] for v in props])
        mat[:, 1, 3] += rise
        paths[prefix + "origin"] = mat[:, :3, 3]
        paths[prefix + "rotation"] = mat[:, :3, :3]
        paths[prefix + "mount"] = np.array(kit[side]["mount"]).reshape(4, 4).T
    paths["target"] = TARGET
    paths["hit_frame"] = np.int32(EVENT)
    return rig, paths, stats


def build():
    rig, paths, stats = generate()
    (OUT / "body").mkdir(parents=True, exist_ok=True)
    for step in (4, 1):
        subset = {
            k: v[::step] if v.ndim and len(v) == 109 else v for k, v in paths.items()
        }
        np.savez(OUT / "body" / f"{CLIP}_{len(subset['time'])}.npz", **subset)
    (OUT / "ranges.json").write_text(
        json.dumps(
            {
                s: {
                    k: [min(r[s][k] for r in stats), max(r[s][k] for r in stats)]
                    for k in ["elbow", "wrist", "twist", "knee"]
                }
                for s in h.SIDES
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    build()
