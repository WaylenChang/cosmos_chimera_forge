"""New original two-hand arc study. 428 proportions and 647 second-launch cues."""

import json
import hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
from motion614_body import (
    frame,
    continuous,
    normalized,
    hand_pose,
    prop,
    SOURCE,
    h,
    read,
)
from motion672_audit import CLIP, OUT

# Newly authored anchors in normalized metres. Timing cues follow 647.
# f30 key: hips xyz / lean yaw gaze / handle midpoint xyz / cant pitch yaw / elbow and grip azimuths
# fmt: off
READY=[-.013,.794,.01,6,-10,3,-.125,1.105,.354,23,-4,-10,-51,1.42,16,.95]
PLAN={
0:READY,
7:[-.036,.757,-.024,9,-17,1,-.146,1.049,.302,30,-9,-11,-51,1.30,16,.62],
12:[-.034,.746,-.01,10,-14,0,-.140,1.021,.314,31,-12,-6,-51,1.29,16,.56],
15:[-.021,.758,.006,6,-12,-5,-.138,1.076,.337,29,-15,-4,-51,1.42,16,.61],
17:[-.014,.784,.024,1,-9,-10,-.132,1.21,.347,28,-22,-1,-51,1.60,16,.68],
18:[-.008,.795,.029,0,-8,-10,-.128,1.259,.354,26,-26,0,-51,1.67,16,.77],
19:[-.01,.79,.02,-1,-7,-11,-.139,1.27,.324,26,-28,1,-51,1.67,16,.75],
21:[-.005,.778,.021,3,-6,-7,-.125,1.169,.34,25,-21,2,-51,1.56,16,.87],
24:[.005,.76,.022,8,-6,-3,-.107,1.063,.347,24,-10,-1,-51,1.31,16,.83],
28:[.001,.779,.019,7,-7,0,-.111,1.071,.338,22,-6,-6,-51,1.36,16,.91],
33:READY}
# fmt: on


def fit(doc, arr):
    B, p, parent, roll = normalized(doc, arr)
    inv = {k: np.linalg.inv(v) for k, v in B.items()}
    hands = {}
    for side, s in zip(h.SIDES, [1, -1]):
        left = s == 1
        r = np.array([[0, s, 0], [0, 0, 1], [s, 0, 0]], float)
        offset = np.array([s * (0.0370 if left else 0.0371), 0, -0.0657])
        flex = dict(
            zip(
                h.DIGITS[1:],
                [
                    (36.47 if left else 35.52, 53, 49),
                    (40.94 if left else 41.05, 56.2, 52),
                    (36.6 if left else 35.7, 53, 49),
                    (27.46 if left else 27.53, 53, 48),
                ],
            )
        )
        thumb = ((-2.56 if left else -3.55, 25, 1), (15, 24, -20), (13, -1, -11))
        hands[side] = r, offset, hand_pose(side, inv, flex, thumb)
    return B, p, parent, roll, hands


def build():
    raw, doc, arr = read(SOURCE)
    h.check(hashlib.sha256(raw).hexdigest() == h.MODEL, "Bind source")
    (seq,) = [s for s in doc["animations"] if s["name"] == CLIP]
    h.check(
        all(
            np.allclose(arr(c["input"]).ravel(), np.arange(34) / 30)
            for c in seq["samplers"]
        ),
        "Timeline",
    )
    config = fit(doc, arr)
    grid = np.arange(133) / 4
    rows = PchipInterpolator(list(PLAN), list(PLAN.values()))(grid)
    poses, q, angles, origins, rotations = zip(
        *(frame(config, "ranged_arc", x) for x in rows)
    )
    for side in h.SIDES:
        print(
            side,
            {
                k: np.round(
                    [min(t[side][k] for t in angles), max(t[side][k] for t in angles)],
                    2,
                )
                for k in angles[0][side]
            },
        )
    o, r = np.array(origins), np.array(rotations)
    hip = np.array([p["Hips"] for p in poses], "<f4")
    curves = {k: continuous([v[k] for v in q]) for k in q[0]}
    point = o + r @ prop.FOCUS
    aim = r[:, :, 2]
    target = np.array([0, 1.10, 5.80])
    delta = target - point[72]
    t = np.sqrt(
        (np.linalg.norm(delta[::2]) * np.tan(np.radians(26)) - delta[1]) / 4.905
    )
    velocity = delta / t + [0, 4.905 * t, 0]
    h.check(
        np.linalg.norm(velocity / np.linalg.norm(velocity) - aim[72]) < 1e-6, "Flight"
    )
    aux = dict(
        target=target,
        rays=aim[72:73],
        velocity=velocity,
        flight_time=t,
        spawn_frame=18,
        hit_frame=-1,
    )
    data = dict(
        time=(grid / 30).astype("<f4"),
        hip=hip,
        origin=o,
        rotation=r,
        muzzle=point,
        aim=aim,
        **curves,
    )
    body = OUT / "body"
    body.mkdir(exist_ok=True)
    for step in (4, 1):
        np.savez(
            body / f"{CLIP}_{len(grid[::step])}.npz",
            **{k: v[::step] for k, v in data.items()},
            **aux,
        )
    (OUT / "angles.json").write_text(json.dumps(angles, indent=1))
    return data | aux


def mount(script):
    key = "const props619="
    prefix, tail = script.split(key, 1)
    source, suffix = tail.split(";", 1)
    pack = json.loads(source)
    d = np.load(OUT / f"body/{CLIP}_133.npz")
    track = pack["tracks"][CLIP]
    h.check(
        track["held"] == "staff" and len(track["pose"]) == len(d["time"]),
        "619 provider",
    )
    track["pose"] = np.column_stack(
        [d["origin"], R.from_matrix(d["rotation"]).as_quat()]
    ).tolist()
    return prefix + key + json.dumps(pack, separators=(",", ":")) + ";" + suffix


if __name__ == "__main__":
    build()
