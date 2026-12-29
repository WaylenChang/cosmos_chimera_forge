"""652. Three-point landing, 428-body support on the horizontal ground."""

from motion652_support import (
    np,
    R,
    T,
    tensor,
    mul,
    sq,
    smooth,
    rot,
    ramp,
    source,
    data,
    OUT,
    STAGE,
    MODEL,
    NAMES,
    read,
    h,
    hand,
    unit,
    continuous,
    fk,
)
from motion434_screen import skin_mesh
from scipy.spatial.transform import Slerp
import csv


def raw_data(p):
    _, doc, arr = read(p)
    a = doc["animations"][0]

    C = {}
    t = np.linspace(0, max(np.max(arr(v["input"])) for v in a["samplers"]), 45)
    for c in a["channels"]:
        i = c["target"]["node"]
        s = a["samplers"][c["sampler"]]
        vals = arr(s["output"])
        xt = arr(s["input"]).ravel()
        ts = t.clip(xt[0], xt[-1])
        C[i, c["target"]["path"]] = (
            (
                Slerp(xt, R.from_quat(vals))(ts).as_quat()
                if vals.shape[-1] == 4
                else np.column_stack([np.interp(ts, xt, a) for a in vals.T])
            )
            if len(xt) > 1
            else vals[0]
        )
    out = {}

    def rec(i, parent):
        n = doc["nodes"][i]
        m = np.tile(np.eye(4), (len(t), 1, 1))
        m[:, :3, :3] = (
            R.from_quat(
                C.get((i, "rotation"), n.get("rotation", [0, 0, 0, 1]))
            ).as_matrix()
            * np.asarray(C.get((i, "scale"), n.get("scale", [1, 1, 1])))[..., None, :]
        )
        m[:, :3, 3] = C.get((i, "translation"), n.get("translation", [0, 0, 0]))
        out[n["name"]] = parent @ m
        for ch in n.get("children", []):
            rec(ch, out[n["name"]])

    for i in doc["scenes"][0]["nodes"]:
        rec(i, np.eye(4))
    return out


def provenance():
    p = next((h.BASE / "astraArt18/fitting/drive83/cache").rglob("chr_land_heavy.glb"))
    m = raw_data(p)
    with (OUT / "landing_source.csv").open("w", newline="", encoding="utf8") as f:
        wr = csv.writer(f)
        fields = [
            "pelvis",
            "upperarm_r",
            "lowerarm_r",
            "hand_r",
            "middle_04_leaf_r",
            "calf_r",
            "foot_l",
            "ball_l",
            "ball_r",
        ]
        wr.writerow(["frame"] + fields)
        for i in range(45):
            wr.writerow(
                [i] + ["/".join(map(str, m[k][i, :3, 3].round(5))) for k in fields]
            )
    return m


def align(a, b):
    a, b = unit(a), unit(b)
    c = np.cross(a, b)
    return (
        R.from_rotvec(unit(c) * np.arctan2(np.linalg.norm(c), a @ b))
        if np.linalg.norm(c) > 1e-8
        else R.identity()
    )


def floor(doc, arr):
    names, x, n, c, faces, idx, w = skin_mesh(doc, arr)
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]

    def measure(d, key, i):
        keep = tags == key
        ms = np.array([d[k][i, :3] for k in names])
        mm = np.einsum("ntij,nt->nij", ms[idx[keep]], w[keep])
        v = np.einsum("nij,nj->ni", mm[:, :, :3], x[keep]) + mm[:, :, 3]
        return v[:, 1].min()

    return measure


def legs(doc, arr, inv, q, measure):
    f = np.arange(45)
    m, d = fk(doc, arr, q)
    settle = 23

    def pos(k):
        return m[k][settle, :3, 3]

    def D(k):
        return R.from_matrix(d[k][settle, :3, :3])

    out = {}
    target = q["hip"][settle].copy()
    probe = dict(q)
    # The unweighted toe stays clear behind the knee, with a smaller air gap.
    correction = R.from_euler("x", -6.35, degrees=True)
    lower = (
        R.from_matrix(inv["RightUpperLeg"][:3, :3])
        * D("RightUpperLeg").inv()
        * correction
        * D("RightLowerLeg")
        * R.from_matrix(inv["RightLowerLeg"][:3, :3]).inv()
    )
    probe["RightLowerLeg"] = np.tile(lower.as_quat(), (45, 1))
    _, test = fk(doc, arr, probe)
    dy = 0.0012 - measure(test, "RightLowerLeg", settle)
    target[1] += dy
    # Keep the source's planted kneeling configuration. Flatten the forward sole.
    hip, knee, ankle = [pos("Left" + k) for k in ["UpperLeg", "LowerLeg", "Foot"]]
    new_ankle = np.array([0.533, 0.146 - dy, 0.867])
    a, b = np.linalg.norm(knee - hip), np.linalg.norm(knee - ankle)
    direction = unit(new_ankle - hip)
    dist = np.linalg.norm(new_ankle - hip)
    t = (dist**2 + a * a - b * b) / (2 * dist)
    up = unit(knee - hip - direction * ((knee - hip) @ direction))
    new_knee = hip + direction * t + up * np.sqrt(a * a - t * t)
    L0 = align(knee - hip, new_knee - hip) * D("LeftUpperLeg")
    L1 = align(ankle - knee, new_ankle - new_knee) * D("LeftLowerLeg")
    L2 = R.from_euler("y", 48, degrees=True)
    goal = {"LeftUpperLeg": L0, "LeftLowerLeg": L1, "LeftFoot": L2, "LeftToes": L2}

    def local(name):
        parent = {
            "LeftUpperLeg": "Hips",
            "LeftLowerLeg": "LeftUpperLeg",
            "LeftFoot": "LeftLowerLeg",
            "LeftToes": "LeftFoot",
        }[name]
        return (
            R.from_matrix(inv[parent][:3, :3])
            * goal.get(parent, D(parent)).inv()
            * goal[name]
            * R.from_matrix(inv[name][:3, :3]).inv()
        )

    w = ramp(f, 14, 22)
    for k in ["Hips"] + [
        s + b
        for s in ["Left", "Right"]
        for b in ["UpperLeg", "LowerLeg", "Foot", "Toes"]
    ]:
        r = R.from_quat(q[k])
        dest = local(k) if k in goal else lower if k == "RightLowerLeg" else r[settle]
        out[k] = continuous(
            (r * R.from_rotvec((r.inv() * dest).as_rotvec() * w[:, None])).as_quat()
        )
    base = q["hip"].copy()
    out["hip"] = base + (target - base) * w[:, None]
    # Playable segment of the fall, followed by absorption and knee loading.
    out["hip"][:17, 1] = 0.730 + 4.905 * ((16 / 30) ** 2 - (f[:17] / 30) ** 2)
    out["hip"][17:22, 1] = [0.583, 0.488, 0.433, 0.414, 0.409]
    m, d = fk(doc, arr, q | out)
    lo = np.array(
        [
            min(
                measure(d, k, i)
                for k in ["LeftFoot", "RightLowerLeg", "RightFoot", "RightUpperLeg"]
            )
            for i in f
        ]
    )
    out["hip"][:, 1] += np.maximum(0.001 - lo, 0)
    print("leg", target, lo.round(4))
    return out


def body(doc, arr, inv, q):
    m, d, s = data(doc, arr, inv, q)
    f = np.arange(45)
    act = tensor((f >= 22).astype(float))
    w = tensor(ramp(f, 11, 21))
    weight = tensor(ramp(f, 12, 22))

    def center(k):
        return tensor(m[k][:, :3, 3])

    def world(k):
        return tensor(d[k][:, :3, :3])

    A, B, H = "RightUpperArm", "RightLowerArm", "RightHand"
    shoulder, elbow, wrist = [center(k) for k in [A, B, H]]
    u0 = mul(world(A).transpose(1, 2), elbow - shoulder)
    v0 = mul(world(B).transpose(1, 2), wrist - elbow)
    shaft = unit(v0.numpy())
    az = tensor(np.arctan2(shaft[:, 1], -shaft[:, 0]))
    oldflex = tensor(
        R.from_matrix((world(B).transpose(1, 2) @ world(H)).numpy()).as_rotvec()[:, 2]
    )
    roll, bend, off = [tensor(np.deg2rad(s[:, i])) for i in [0, 3, 4]]
    x = T.zeros((45, 13), dtype=T.float64, requires_grad=True)
    target = tensor([0.018, 0.0218, 1.076])
    palm = tensor([-0.28, 0, -0.96])

    def run(last=False):
        if not last:
            opt.zero_grad()
        p = w[:, None] * x
        # Split spine tilt along the lumbar chain. The shoulder girdle depresses
        # on the loaded side while the free arm retains its counterbalancing role.
        R0 = rot(2, p[:, 1] * 0.6) @ rot(0, p[:, 0] * 0.6)
        R1 = rot(2, p[:, 1]) @ rot(0, p[:, 0]) @ rot(1, p[:, 2])
        C = R1 @ rot(2, p[:, 3]) @ rot(0, p[:, 4])
        chest = center("Spine") + mul(R0, center("Chest") - center("Spine"))
        clav = chest + mul(R1, center("RightShoulder") - center("Chest"))
        neck = chest + mul(R1, center("Neck") - center("Chest"))
        head = neck + mul(R1 @ rot(0, p[:, 12]), center("Head") - center("Neck"))
        S = clav + mul(C, shoulder - center("RightShoulder"))
        U = rot(0, p[:, 5]) @ rot(2, p[:, 6]) @ rot(1, p[:, 7]) @ world(A)
        E = S + mul(U, u0)
        b = bend + p[:, 8]
        a = roll + p[:, 9]
        err = off * (1 - weight)
        L = U @ rot(0, -err) @ rot(1, b) @ rot(0, err - a) @ rot(2, az)
        L0 = world(A) @ rot(0, -off) @ rot(1, bend) @ rot(0, off - roll) @ rot(2, az)
        # Preserve source exactly up to the controlled transition.
        if last:
            print("baseline", np.abs((L0 - world(B)).numpy()).max())
        W = E + mul(L, v0)
        flex = oldflex + p[:, 10]
        yaw = p[:, 11]
        P = L @ rot(2, flex * 0.5) @ rot(1, yaw) @ rot(2, flex * 0.5)
        if last:
            return R0, R1, C, U, L, P, p
        cost = 0.45 * sq(x) + smooth(p, 0.32, 0.12)
        cost += sq(p[:, :5] / tensor([0.38, 0.27, 0.16, 0.40, 0.24]))
        cost += sq((p[:, 12] + p[:, 0] * 0.85) / 0.105)
        cost += sq((a.abs() - 1.28).relu() / 0.012) + sq(
            (yaw.abs() - 0.277).relu() / 0.012
        )
        cost += (
            sq((flex.abs() - 1.21).relu() / 0.010)
            + sq((0.37 - b).relu() / 0.012)
            + sq((b - 1.88).relu() / 0.012)
        )
        cost += sq((W - target) * act[:, None] / eps)
        cost += sq((P[:, :, 1] - tensor([0, 1, 0])) * act[:, None] / (eps * 4))
        cost += sq((P[:, :, 0] - palm) * act[:, None] / 0.226) + sq(
            (P[23:] - P[22:-1]) / 0.014
        )
        cost += sq((0.237 - head[:, 1]).relu() / 0.006) + sq(
            (0.205 - neck[:, 1]).relu() / 0.008
        )
        cost += sq((0.094 + E[:, 0]).relu() / 0.034 * weight)
        cost += sq((0.03 - W[:, 1]).relu() * (1 - act) / 0.001)
        cost += smooth(p[:, 12], 0.20, 0.066) + smooth(p[:, :5], 0.29, 0.093)
        cost += sq((0.075 + E[:, 2] - W[:, 2]).relu() * weight / 0.02)
        cost += sq((p[:, 0].abs() - 0.59).relu() / 0.018) + sq(
            (p[:, 3].abs() - 0.75).relu() / 0.018
        )
        cost += sq((U - world(A)) / 0.95)
        for v in [S, E, W, head]:
            cost += smooth(v, 0.126, 0.037)
        for v in [
            (C @ world("RightShoulder")).transpose(1, 2) @ U,
            U.transpose(1, 2) @ L,
            L.transpose(1, 2) @ P,
            P,
        ]:
            cost += smooth(v, 0.45, 0.128) + sq(
                ((v[1:] - v[:-1]).flatten(1).norm(dim=1) - 0.38).relu() / 0.024
            )
        cost.backward()
        return cost

    for eps in [0.018, 0.003, 0.00024]:
        opt = T.optim.LBFGS(
            [x], history_size=40, max_iter=177, line_search_fn="strong_wolfe"
        )
        opt.step(run)
    with T.no_grad():
        R0, R1, C, U, L, P, p = run(True)
    print("settings", np.round(np.degrees(p[[16, 19, 22, 26, 44]].numpy()), 1))
    out = {}
    for name, parent, y, z in [
        ("Spine", "Hips", world("Hips"), R0 @ world("Spine")),
        ("Chest", "Spine", R0 @ world("Spine"), R1 @ world("Chest")),
        (
            "Neck",
            "UpperChest",
            R1 @ world("UpperChest"),
            R1 @ rot(0, p[:, 12]) @ world("Neck"),
        ),
        (
            "RightShoulder",
            "UpperChest",
            R1 @ world("UpperChest"),
            C @ world("RightShoulder"),
        ),
        (A, "RightShoulder", C @ world("RightShoulder"), U),
        (B, A, U, L),
        (H, B, L, P),
    ]:
        r = R.from_matrix(
            inv[parent][:3, :3]
            @ (y.transpose(1, 2) @ z).numpy()
            @ np.linalg.inv(inv[name])[:3, :3]
        )
        q1 = r.as_quat()
        q1[f <= 11] = q[name][f <= 11]
        out[name] = continuous(q1)
    return out | hand(q, inv, ramp(f, 12, 21))


def solve():
    _, doc, arr = read(STAGE / MODEL)
    _, inv, _ = h.rig(doc, arr)
    OUT.mkdir(exist_ok=True)
    provenance()
    clip = NAMES[0]
    q = source(doc, arr, clip)
    measure = floor(doc, arr)
    update = legs(doc, arr, inv, q, measure)
    update.update(body(doc, arr, inv, q | update))
    for name in ["LeftToes", "RightToes"]:
        if (
            np.abs(
                (R.from_quat(q[name]).inv() * R.from_quat(update[name])).magnitude()
            ).max()
            < 1e-5
        ):
            del update[name]
    np.savez(
        OUT / (clip + ".npz"),
        time=q["time"],
        **{k: v.astype("<f4") for k, v in update.items()},
    )
    m, d, s = data(doc, arr, inv, q | update)
    for i in list(range(13, 26)) + [30, 36, 44]:
        print(
            i,
            np.round(m["RightHand"][i, :3, 3], 3),
            np.round(s[i], 1),
            np.round(
                [
                    measure(d, k, i)
                    for k in ["RightHand", "RightLowerLeg", "LeftFoot", "Head"]
                ],
                4,
            ),
        )


if __name__ == "__main__":
    solve()
