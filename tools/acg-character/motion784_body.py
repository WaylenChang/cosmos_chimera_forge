"""New 428 greatsword timing and control geometry from 733 limb regions and 486 blade observations."""

import csv
import json
import sys
from hashlib import sha256
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as R
import motion495_body as rig
from motion431_legs import check
from motion499_stage import EVENT

OUT = rig.BASE / "motion784"
BODY = OUT / "body"
DB = rig.BASE / "motion733/observations.csv"
BLADE = rig.BASE / "motion486/landmarks.json"


def plan(k):
    with DB.open(encoding="utf-8-sig") as stream:
        obs = {int(x["frame"]): x for x in csv.DictReader(stream) if x["clip"] == k}
    source = json.loads(BLADE.read_bytes())
    check(source["actor_sha256"] == rig.MODEL, "428")
    game = source["catalog"][k]["game"]
    check(game["events"][0]["frame"] == EVENT[k][0] and not game["root_motion"], k)
    trace = {
        x["frame"]: np.array(x["segments"]["grip_area to tool_end"]["delta_px"])
        for x in source["events"][k][0]["observations"]
        if "grip_area to tool_end" in x["segments"]
    }

    def vector(i, a, b):
        def point(s):
            return np.array([float(v) for v in obs[i][s].split("/")])

        return point(b) - point(a)

    def arm(indices):
        seq = []
        for t in indices:
            shoulder = vector(t, "A_shoulder", "A_elbow")
            wrist = vector(t, "A_elbow", "A_wrist")
            span = np.linalg.norm(vector(t, "thorax", "belt"))
            seq.append(np.r_[shoulder, wrist] / span)
        return np.median(seq, 0)

    # Target coordinates are in actor space, independent of the original orbit camera.
    start = [-0.045, 1.092, 0.336, -10, 26, -3, 8, -12, 8, 0.808, -0.006, -0.009, 2, 2]
    if k == rig.FRONT:
        chain = arm([6, 7, 8])
        drop = chain[1]
        lateral = chain[2]
        lift = vector(56, "belt", "thorax")
        loads = -lift[0] / np.linalg.norm(lift)
        follow = -vector(96, "belt", "thorax")[0] / np.linalg.norm(lift)
        blade = trace[71][0] / np.linalg.norm(trace[71])
        cues = dict(
            frames=[6, 7, 8, 56, 71, 96],
            upper_fore=chain.tolist(),
            torso=loads,
            finish=follow,
            blade=blade,
        )
        # Keep a firm two-foot base. Replace the source jump with leg extension before compression.
        keys = {
            0: start,
            3: [
                -0.055 - 0.08 * lateral,
                1.21 - 0.072 * drop,
                0.327,
                -21,
                20,
                3,
                10,
                -23,
                6,
                0.799,
                -0.023,
                -0.028,
                -1,
                7,
            ],
            6: [
                -0.145 * loads,
                1.415,
                0.283,
                -16,
                0,
                5,
                6,
                -24,
                -2,
                0.825,
                -0.028,
                -0.025,
                -6,
                20,
            ],
            8.5: [
                0.16 * blade,
                1.61,
                0.211,
                -8,
                -39,
                -2,
                3,
                -13,
                -9,
                0.834,
                -0.013,
                -0.013,
                -7,
                31,
            ],
            10.5: [
                -0.019,
                1.631,
                0.24,
                -4,
                -30,
                0,
                1,
                -9,
                -4,
                0.833,
                -0.004,
                -0.01,
                -6,
                29,
            ],
            12: [
                -0.012,
                1.543,
                0.358,
                -1,
                0,
                0,
                0,
                -2,
                5,
                0.821,
                0.019,
                -0.001,
                -2,
                21,
            ],
            14: [0.002, 1.249, 0.465, 1, 56, 1, 0, 11, 23, 0.795, 0.075, 0.013, 5, 9],
            16.5: [
                0.047,
                0.964,
                0.41,
                8,
                99,
                4,
                -2,
                16,
                24 + 10 * follow,
                0.749,
                0.055,
                0.027,
                12,
                -2,
            ],
            19: [
                0.058,
                0.884,
                0.375,
                14,
                104,
                6,
                -4,
                19,
                27 + 9 * follow,
                0.735,
                0.043,
                0.026,
                15,
                -6,
            ],
            22: [0.041, 0.936, 0.379, 9, 85, 5, 2, 11, 27, 0.755, 0.033, 0.015, 10, -4],
            26: [
                -0.018,
                1.061,
                0.351,
                -2,
                41,
                -2,
                7,
                -4,
                13,
                0.797,
                0.006,
                -0.002,
                4,
                1,
            ],
            29: start,
        }
    else:
        wind = arm([28])
        across = arm([30])
        close = arm([33, 34, 35])
        opening = trace[28][0] / np.linalg.norm(trace[28])
        finish = trace[31][0] / np.linalg.norm(trace[31])
        cues = dict(
            frames=[28, 30, 31, 33, 34, 35],
            wind=wind.tolist(),
            crossing=across.tolist(),
            close=close.tolist(),
            axis=[opening, finish],
        )
        keys = {
            0: start,
            3: [
                -0.086,
                1.18,
                0.304,
                -15,
                17,
                -12,
                27,
                -21,
                4,
                0.81,
                -0.015,
                -0.018,
                -1,
                6,
            ],
            7: [
                -0.202,
                1.228,
                0.234,
                -37,
                38,
                -17,
                57,
                -39,
                7,
                0.791,
                -0.031,
                -0.032,
                -2,
                10,
            ],
            10.5: [
                -0.219 + 0.096 * wind[2],
                1.21 - 0.1 * wind[1],
                0.154,
                59 * opening,
                69,
                -13,
                74,
                -49,
                13,
                0.765,
                -0.038,
                -0.047,
                3,
                7,
            ],
            13: [
                -0.212,
                1.127,
                0.303,
                -42,
                74,
                -10,
                84,
                -32,
                17,
                0.761,
                -0.017,
                -0.029,
                4,
                4,
            ],
            16: [
                -0.003,
                1.06,
                0.477,
                -3,
                71,
                -1,
                88,
                16,
                20,
                0.777,
                0.067,
                0.014,
                6,
                6,
            ],
            18: [0.169, 1.122, 0.395, 31, 65, 9, 87, 34, 19, 0.774, 0.061, 0.029, 7, 5],
            21: [
                0.21 + 0.057 * across[2],
                1.102,
                0.193,
                63 * finish,
                79,
                14,
                76,
                50,
                18,
                0.761,
                0.025,
                0.046,
                5,
                4,
            ],
            24: [
                0.226,
                1.147 - 0.081 * close[1],
                0.213,
                49,
                74,
                14,
                65,
                44,
                16,
                0.768,
                0.011,
                0.044,
                5,
                1,
            ],
            28: [
                0.077,
                1.051 - 0.086 * close[3],
                0.33,
                18,
                43,
                4,
                31,
                13,
                11,
                0.788,
                0.003,
                0.02,
                4,
                0,
            ],
            31: [
                -0.02,
                1.084,
                0.34,
                -3,
                30,
                -2,
                12,
                -5,
                9,
                0.802,
                -0.002,
                -0.001,
                3,
                1,
            ],
            33: start,
        }
    check(max(keys) + 1 == game["frames"], "count")
    cues.update(hashes=[sha256(p.read_bytes()).hexdigest() for p in (DB, BLADE)])
    return PchipInterpolator(list(keys), list(keys.values()))(
        np.arange(max(keys) * 4 + 1) / 4
    ), cues


def run(k):
    import torch as t

    t.set_num_threads(1)
    raw, d, a = rig.read(rig.SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == rig.MODEL, "bind")
    B = rig.profile(d, a)
    parents = {
        b: v["parent"]
        for b, v in json.loads((rig.BASE / "motion429/rig.json").read_bytes())[
            "bones"
        ].items()
    }
    _, inv, _ = rig.rig(d, a)
    X, cues = plan(k)
    from motion712_melee import elbow_cost

    def cost(shoulder, E, W, H, s):
        up = t.nn.functional.normalize(E - shoulder, dim=1)
        fore = t.nn.functional.normalize(W - E, dim=1)
        normal = t.nn.functional.normalize(t.linalg.cross(fore, up * s), dim=1)
        twist = (normal * H[:, :, 2]).sum(1)
        # Keep elbows and the inner forearm outside a trunk-aligned oval during the cross.
        turn = t.as_tensor(np.radians(X[:, 7]), dtype=E.dtype)
        root = t.as_tensor(X[:, [11, 10]], dtype=E.dtype)
        loss = (
            elbow_cost(shoulder, E, W, H, s)
            + 400
            * t.relu(t.linalg.vector_norm(normal.diff(dim=0), dim=1) - 0.105)
            .square()
            .sum()
            + 10000
            * t.relu(t.linalg.vector_norm(W - shoulder, dim=1) - 0.388).square().sum()
        )
        for alpha in [0.0, 0.28, 0.56, 0.82, 1.0]:
            v = (E * (1 - alpha) + W * alpha)[:, [0, 2]] - root
            center = (E * (1 - alpha) + W * alpha)[:, 1] - E.new_tensor(X[:, 9])
            along = (
                v[:, 0] * turn.sin()
                + v[:, 1] * turn.cos()
                - center * E.new_tensor(np.tan(np.radians(X[:, 8]))) * 0.72
            )
            side = v[:, 0] * turn.cos() - v[:, 1] * turn.sin()
            loss = (
                loss
                + 16000
                * t.relu(0.175 - t.sqrt(along**2 + (side * 0.82) ** 2)).square().sum()
            )
        return (
            loss
            + 66 * normal[::4].diff(dim=0).square().sum()
            + (48 if k == rig.FRONT else 6) * t.relu(0.21 - twist).square().sum()
            + 250 * t.relu((up * fore).sum(1) - 0.89).square().sum()
            + 3000 * t.relu(0.138 - E[:, 0] * s).square().sum()
        )

    rig.create(
        d,
        a,
        B,
        inv,
        parents,
        k,
        cost,
        controls=X,
        steps=4,
        output=BODY,
        contact=(4 * EVENT[k][0], [0, 0.76, 0], EVENT[k][1]),
    )
    file = BODY / (k + "_" + str(len(X)) + ".npz")
    (BODY / (k + ".npz")).replace(file)
    q = dict(np.load(file))
    point = q["origin"] + 0.76 * q["rotation"][:, :, 1]
    hit, anchor = EVENT[k]
    i = 4 * hit
    vel = 15 * (point[i + 4] - point[i - 4])
    report = dict(
        source=cues,
        body=sha256(file.read_bytes()).hexdigest(),
        frame=hit,
        marker=point[i].tolist(),
        distance=float(np.linalg.norm(point[i] - anchor)),
        velocity=vel.tolist(),
        edge=float(q["rotation"][i, :, 2] @ rig.unit(vel)),
    )
    peaks = {}
    for b, z in q.items():
        if z.shape == (len(X), 4):
            rot = R.from_quat(z)
            peaks[b] = float(np.rad2deg((rot[:-1].inv() * rot[1:]).magnitude()).max())
    import motion714_screen as screen

    m, d = screen.fk(d, a, q)
    report["metrics"] = screen.metrics(495, k, rig, q, m, d)
    print(report["metrics"], flush=True)
    report.update(peaks=sorted(peaks.items(), key=lambda t: -t[1])[:4])
    print({b: v for b, v in report.items() if b not in ("source", "body")}, flush=True)
    (OUT / (k + ".json")).write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    for k in sys.argv[1:] or [rig.FRONT, rig.SWEEP]:
        run(k)
