"""671 · 428 ledge climb support study on the 667 bare-body input."""

from motion652_support import (
    h,
    source,
    np,
    R,
    T,
    tensor,
    mul,
    sq,
    smooth,
    rot,
    ramp,
    unit,
    continuous,
    read,
    fk,
)
from motion667_stage import STAGE, MODEL
from motion432_extra import plane
from motion430_free import axis_rotation
from motion434_screen import skin_mesh
from scipy.interpolate import PchipInterpolator
import json
from motion652_support import mix


def raw_data(p):
    _, doc, arr = read(p)
    a = doc["animations"][0]
    from scipy.spatial.transform import Slerp

    C = {}
    t = np.linspace(0, max(np.max(arr(v["input"])) for v in a["samplers"]), 105)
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


OUT = h.BASE / "motion671"
CLIP = "chr_ledge_climb_up"
LEDGE = json.loads((h.BASE / "motion630/667/ledge-constraints.json").read_bytes())
F = np.arange(105)
SIDES = ("Left", "Right")


def inputs():
    _, doc, arr = read(STAGE / MODEL)
    _, inv, _ = h.rig(doc, arr)
    q = source(doc, arr, CLIP)
    m, d = fk(doc, arr, q)
    return doc, arr, inv, q, m, d


EDGE = 0.238
TOP = 1.755


def curve(records):
    x = np.asarray(records)
    return PchipInterpolator(x[:, 0], x[:, 1:], axis=0)(F.clip(x[0, 0], x[-1, 0]))


def local(inv, b, parent, W, V):
    return R.from_matrix(
        inv[parent][:3, :3] @ np.swapaxes(W, -1, -2) @ V @ np.linalg.inv(inv[b])[:3, :3]
    )


def basis(a, b):
    y = unit(a)
    x = unit(np.cross(y, b))
    z = np.cross(x, y)
    return np.stack([x, y, z], -1)


def legs(doc, arr, inv, q):
    # Desired pelvis above/below the lip and relative to its leading edge.
    yz = curve(
        [
            [0, -0.765, -0.225],
            [5, -0.704, -0.235],
            [11, -0.557, -0.282],
            [16, -0.409, -0.253],
            [20, -0.325, -0.252],
            [24, -0.262, -0.320],
            [28, -0.192, -0.402],
            [32, -0.128, -0.477],
            [35, -0.071, -0.497],
            [38, -0.009, -0.480],
            [40, 0.041, -0.430],
            [42, 0.090, -0.385],
            [44, 0.165, -0.338],
            [48, 0.269, -0.221],
            [52, 0.338, -0.110],
            [56, 0.380, 0.005],
            [61, 0.490, 0.088],
            [65, 0.618, 0.120],
            [72, 0.776, 0.128],
            [80, 0.854, 0.128],
            [88, 0.854, 0.128],
            [104, 0.854, 0.128],
        ]
    )
    out = {"hip": np.stack([0 * F, TOP + yz[:, 0], EDGE + yz[:, 1]], axis=1)}
    m, d = fk(doc, arr, q | out)

    def xyz(k):
        return m[k][:, :3, 3] - [0, TOP, EDGE]

    def D(k):
        return d[k][:, :3, :3]

    for side, sign in zip(SIDES, [1, -1]):
        A, B, C, Z = [side + k for k in ["UpperLeg", "LowerLeg", "Foot", "Toes"]]
        s, e, w = [xyz(k) for k in [A, B, C]]
        if sign < 0:
            path = curve(
                [
                    [28, -0.120, -0.515, -0.41],
                    [32, -0.121, -0.345, -0.43],
                    [36, -0.124, -0.167, -0.421],
                    [39, -0.133, 0.023, -0.389],
                    [41, -0.132, 0.133, -0.333],
                    [43, -0.128, 0.202, -0.207],
                    [46, -0.122, 0.188, 0.012],
                    [49, -0.124, 0.146, 0.108],
                ]
            )
            pole = curve(
                [
                    [31, -0.02, -0.06, 1],
                    [35, -0.12, 0.45, 1],
                    [38, -0.14, 0.23, 1],
                    [40, -0.20, 0.40, 1],
                    [44, -0.41, 0.50, 1],
                    [47, -0.90, 0.74, 1],
                    [52, -0.81, 0.68, 1],
                    [58, -0.53, 0.34, 1],
                    [74, -0.10, 0.01, 1],
                ]
            )
            pitch = curve(
                [
                    [29, 111],
                    [34, 100],
                    [37, 68],
                    [39, 37],
                    [41, 5],
                    [43, -14],
                    [44, -13],
                    [46, -5],
                    [48, 0],
                ]
            )[:, 0]
            weight = ramp(F, 26, 33)
        else:
            path = curve(
                [
                    [38, 0.111, -0.585, -0.571],
                    [41, 0.111, -0.399, -0.490],
                    [45, 0.113, -0.163, -0.341],
                    [48, 0.114, 0.018, -0.262],
                    [51, 0.121, 0.152, -0.169],
                    [54, 0.126, 0.216, -0.042],
                    [58, 0.127, 0.184, 0.112],
                    [64, 0.128, 0.146, 0.165],
                ]
            )
            pole = curve(
                [
                    [36, 0.03, 0, 1],
                    [44, 0.10, 0.1, 1],
                    [48, 0.18, 0.19, 1],
                    [52, 0.59, 0.38, 1],
                    [56, 0.77, 0.37, 1],
                    [62, 0.30, 0.13, 1],
                    [77, 0.1, 0.02, 1],
                ]
            )
            pitch = curve(
                [[38, 106], [42, 84], [45, 42], [48, -4], [49, -3], [54, 4], [60, 0]]
            )[:, 0]
            weight = ramp(F, 35, 43)
        a, b = np.linalg.norm(e[0] - s[0]), np.linalg.norm(w[0] - e[0])
        dr = path - s
        sep = np.linalg.norm(dr, axis=1)
        use = np.clip(sep, 0.22, a + b - 0.005)
        axis = unit(dr)
        reach = (use * use + a * a - b * b) / (2 * use)
        elbow = (
            s
            + axis * reach[:, None]
            + unit(pole - axis * np.sum(pole * axis, axis=1)[:, None])
            * np.sqrt(a * a - reach * reach)[:, None]
        )
        ankle = s + axis * use[:, None]
        ref = {k: np.linalg.inv(inv[k])[:3, 3] for k in [A, B, C]}
        u = elbow - s
        v = ankle - elbow
        n = unit(np.cross(u, v))

        # The thigh points along bind -Y. Its local knee hinge follows the support plane.
        def orientation(k, j, dir):
            yy = -unit(dir)
            xx = n
            zz = np.cross(xx, yy)
            rest = basis(ref[k] - ref[j], np.array([0.0, 0.0, 1.0]))
            return np.stack([xx, yy, zz], -1) @ rest.T

        U = orientation(A, B, u)
        L = orientation(B, C, v)
        G = R.from_euler(
            "YX", np.stack([0 * F + sign * 10, pitch], axis=1), degrees=True
        ).as_matrix()
        if sign < 0:
            controls = curve(
                [
                    [27, 54, 79, 4],
                    [30, 68, 70, 10],
                    [33, 84, 60, 21],
                    [36, 102, 42, 26],
                    [39, 117, 28, 29],
                    [42, 129, 17, 32],
                    [44, 133, 12, 36],
                    [46, 134, 4, 37],
                    [49, 124, -9, 35],
                ]
            )
            plant = ramp(F, 44, 50)
        else:
            controls = curve(
                [
                    [34, 18, 58, 0],
                    [38, 32, 68, 4],
                    [42, 54, 68, 19],
                    [45, 86, 62, 29],
                    [48, 110, 44, 31],
                    [51, 116, 29, 34],
                    [54, 117, 17, 36],
                    [57, 108, 9, 29],
                    [60, 97, 12, 12],
                ]
            )
            plant = ramp(F, 55, 62)
        # The source right ankle loops through the opposite leg in the 62-bone transfer.
        # Rebuild the knee tuck before switching to the planted leg constraint.
        for i, mat in enumerate([U, L]):
            phase = R.from_euler(
                "YX",
                np.stack(
                    [sign * controls[:, 2], (-1 if i == 0 else 1) * controls[:, i]],
                    axis=1,
                ),
                degrees=True,
            )
            desired = R.from_matrix(mat)
            mat[:] = (
                phase
                * R.from_rotvec((phase.inv() * desired).as_rotvec() * plant[:, None])
            ).as_matrix()
        for k, parent, pre, post in [
            (A, "Hips", D("Hips"), U),
            (B, A, U, L),
            (C, B, L, G),
            (Z, C, G, G),
        ]:
            out[k] = mix(q[k], local(inv, k, parent, pre, post), weight)
        print(
            side,
            "min/max reach",
            np.min(sep[weight == 1]),
            np.max(sep[weight == 1]),
            "max shift",
            np.max(abs(use - sep)[weight == 1]),
        )
    # Raise the line of sight as the knee crosses the lip.
    angle = curve(
        [
            [22, 0],
            [29, -8],
            [34, -16],
            [39, -12],
            [43, -18],
            [48, -24],
            [55, -20],
            [64, -6],
            [72, 0],
        ]
    )[:, 0]
    D0 = R.from_euler("x", 0.60 * angle[:, None], degrees=True).as_matrix()
    D1 = R.from_euler("x", angle[:, None], degrees=True).as_matrix()
    D2 = R.from_euler("x", angle[:, None] * 0.36, degrees=True).as_matrix()
    for b, p, W, V in [
        ("Spine", "Hips", D("Hips"), D0 @ D("Spine")),
        ("Chest", "Spine", D0 @ D("Spine"), D1 @ D("Chest")),
        ("Neck", "UpperChest", D1 @ D("UpperChest"), D2 @ D("Neck")),
    ]:
        out[b] = continuous(local(inv, b, p, W, V).as_quat())
    return out


def report(doc, arr, q):
    m, d = fk(doc, arr, q)
    for i in [
        24,
        28,
        30,
        32,
        34,
        36,
        38,
        40,
        42,
        44,
        46,
        48,
        50,
        52,
        54,
        56,
        58,
        62,
        68,
        78,
    ]:
        print(
            i,
            *[
                "/".join(
                    map(
                        str,
                        np.rint((m[k][i, :3, 3] - [0, TOP, EDGE]) * 1000).astype(int),
                    )
                )
                for k in [
                    "UpperChest",
                    "RightLowerLeg",
                    "RightFoot",
                    "LeftLowerLeg",
                    "LeftFoot",
                ]
            ],
        )
    for b, values in q.items():
        if b in ["hip", "time"]:
            continue
        r = R.from_quat(values)
        step = np.degrees((r[1:] * r[:-1].inv()).magnitude())
        if step.max() > 18:
            print(b, round(step.max(), 1), step.argmax() + 1)


def settle(doc, arr, q):
    m, d = fk(doc, arr, q)
    names, x, n, c, faces, idx, w = skin_mesh(doc, arr)
    tags = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
    # Set the incoming fingertip contact height from the actual thumb and fingertips.
    for i in list(range(12)) + list(range(43, 51)):
        choose = (
            np.array(
                [
                    name.startswith(("Left", "Right"))
                    and name.endswith(("Distal", "Proximal", "Intermediate", "Hand"))
                    for name in tags
                ]
            )
            if i < 12
            else tags == "RightFoot"
        )
        mats = np.stack([d[b][i, :3] for b in names])
        mm = np.einsum("ntij,nt->nij", mats[idx[choose]], w[choose])
        v = np.einsum("nij,nj->ni", mm[:, :, :3], x[choose]) + mm[:, :, 3]
        selected = v[v[:, 2] > EDGE - 0.007]
        if not len(selected):
            continue
        y = selected[:, 1].min() - TOP
        dy = 0
        if i < 12:
            dy = 0.002 - y
        if 43 <= i <= 49:
            dy = np.clip(0.003 - y, -0.012 if i >= 45 else 0, 0.035)
        print(i, "surface correction", round(dy, 4))
        q["hip"][i, 1] += dy
    return q


def support(side):
    sign = 1 if side == "Left" else -1
    a, b = (30, 34) if sign == 1 else (33, 37)
    t = ramp(F, a, b)
    end = 42 if sign == 1 else 40
    lock = ((F >= 12) & (F <= a)) | ((F >= b) & (F <= end))
    dx = 0.20385653 if sign == 1 else -0.21042145
    z = 0.033 + 0.00936 * (sign < 0)
    anchor = np.array([dx, TOP + 0.0226, EDGE + z])
    second = np.array([sign * 0.292, TOP + 0.0226, EDGE + 0.092])
    target = anchor[None, :] + (second - anchor)[None, :] * t[:, None]
    target[:, 1] += 0.025 * np.sin(np.pi * t)
    start = curve(
        [
            [0, sign * 0.182, TOP + 0.045, EDGE - 0.042],
            [5, sign * 0.199, TOP + 0.044, EDGE - 0.025],
            [9, sign * 0.205, TOP + 0.035, EDGE + 0.005],
            [12, dx, TOP + 0.0226, EDGE + z],
        ]
    )
    target[F < 12] = start[F < 12]
    return sign, lock, target


def fingers(q, inv, side):
    sign = 1 if side == "Left" else -1
    out = {}
    blend = ramp(F, 3, 11) * (1 - ramp(F, 42, 58))
    for i, d in enumerate(h.DIGITS):
        for j, link in enumerate(h.LINKS):
            k = side + d + link
            parent = side + "Hand" if j == 0 else side + d + h.LINKS[j - 1]
            if i == 0:
                ctrl = [
                    [-6, -sign * 9, sign * 5],
                    [0, 0, -2 * sign],
                    [0, 0, -2 * sign],
                ][j]
            else:
                ctrl = [
                    0,
                    -sign * [8, 2, -4, -11][i - 1] if j == 0 else 0,
                    -sign * [[9, 8.5, 9, 13][i - 1], 4, 1][j],
                ]
            dest = (
                R.from_matrix(inv[parent][:3, :3])
                * R.from_euler("xyz", ctrl, degrees=True)
                * R.from_matrix(inv[k][:3, :3]).inv()
            )
            out[k] = mix(q[k], dest, blend)
    return out


def arm(doc, arr, inv, q, m, d, side):
    sign, mask, points = support(side)
    A, B, H, C = [side + k for k in ["UpperArm", "LowerArm", "Hand", "Shoulder"]]

    def center(k):
        return tensor(m[k][:, :3, 3])

    def mat(k):
        return tensor(d[k][:, :3, :3])

    def D(k):
        return R.from_matrix(d[k][:, :3, :3])

    def norm(v):
        return v.norm(dim=-1)

    S0, E0, W0 = [center(k) for k in [A, B, H]]
    U0, L0, P0 = [mat(k) for k in [A, B, H]]
    u0 = mul(U0.transpose(1, 2), E0 - S0)
    v0 = mul(L0.transpose(1, 2), W0 - E0)
    az = tensor(np.arctan2(v0.numpy()[:, 1], np.abs(v0.numpy()[:, 0])))
    flex0 = tensor((D(B).inv() * D(H)).as_rotvec()[:, 2])
    _, roll0 = axis_rotation(D(A).inv() * D(B), unit(v0.numpy()))
    roll0 = tensor(roll0)
    b0, err = plane(m, inv, side)
    b0 = tensor(np.radians(b0))
    err = tensor(np.radians(err))
    active = tensor(1 - ramp(F, 57, 74))
    contact = tensor(mask.astype(float))
    press = tensor(ramp(F, 1, 12) * (1 - ramp(F, 40, 51)))
    transit = tensor(ramp(F, 0, 9) * (1 - ramp(F, 42, 50)))
    body = tensor(ramp(F, 23, 30) * (1 - ramp(F, 59, 66)))
    aim = tensor(points)
    clav = center(C)
    chest = mat("UpperChest")
    p0 = mat(C)
    cube = tensor([0, TOP, EDGE])
    leg_upper, leg_knee, leg_foot = [
        center(side + k) for k in ["UpperLeg", "LowerLeg", "Foot"]
    ]
    leg = T.stack(
        [leg_upper * (1 - u) + leg_knee * u for u in [0.3, 0.55, 0.78, 1]]
        + [leg_knee * (1 - u) + leg_foot * u for u in [0.33, 0.66, 1]],
        1,
    )
    pads = tensor([0.123, 0.110, 0.089, 0.072, 0.065, 0.060, 0.065])
    core = T.stack(
        [center(k) for k in ["Head", "Neck", "UpperChest", "Chest", "Spine", "Hips"]], 1
    )
    radii = tensor([0.168, 0.09, 0.141, 0.146, 0.127, 0.148])

    def rel(b, o, a):
        return (
            rot(0, sign * o)
            @ rot(1, -sign * b)
            @ rot(0, sign * (a - o))
            @ rot(2, -sign * az)
        )

    ref = rel(b0, err, roll0)
    corr = U0.transpose(1, 2) @ L0 @ ref.transpose(1, 2)
    x = T.zeros((len(F), 9), dtype=T.float64, requires_grad=True)

    def compute(last=False):
        if not last:
            opt.zero_grad()
        p = x * active[:, None]
        c = rot(2, p[:, 0]) @ rot(1, p[:, 1])
        S = clav + mul(c, S0 - clav)
        U = rot(0, p[:, 2]) @ rot(1, p[:, 3]) @ rot(2, p[:, 4]) @ U0
        E = S + mul(U, u0)
        b = b0 + p[:, 5]
        a = roll0 + p[:, 6]
        L = U @ corr @ rel(b, err, a)
        W = E + mul(L, v0)
        r = p[:, 8]
        flex = flex0 + p[:, 7]
        P = L @ rot(2, flex * 0.5) @ rot(1, r) @ rot(2, flex * 0.5)
        if last:
            return c @ p0, U, L, P, E, W
        cost = 0.36 * sq(p) + smooth(p, 0.39, 0.144)
        cost += sq((a.abs() - 1.39).relu() / 0.009) + sq(
            (r.abs() - 0.32).relu() / 0.009
        )
        cost += (
            sq((flex.abs() - 1.25).relu() / 0.009)
            + sq((b - 2.39).relu() / 0.008)
            + sq((0.24 - b).relu() / 0.009)
        )
        cost += sq((p[:, :2].abs() - 0.56).relu() / 0.012) + sq(p[:, :2] / 0.36)
        cost += sq((E - E0) / 0.113) + sq((W - W0) / 0.118)
        cost += sq((W - aim) * contact[:, None] / eps) + sq(
            (W - aim) * transit[:, None] / 0.030
        )
        cost += sq((W[:12] - aim[:12]) / 0.005)
        cost += sq((P[:, :, 1] - tensor([0, 1, 0])) * contact[:, None] / (eps * 6))
        cost += sq((P[:, :, 1] - tensor([0, 1, 0])) * transit[:, None] / 0.18)
        cost += sq(
            (P[:, :, 0] * sign - tensor([sign * 0.1, 0, 0.995])) * press[:, None] / 0.26
        )
        cost += sq(
            (P[1:] - P[:-1]) * (contact[1:] * contact[:-1])[:, None, None] / 0.054
        )
        cost += smooth(W, 0.067, 0.020) + smooth(E, 0.060, 0.017)
        for y in [
            chest.transpose(1, 2) @ c @ p0,
            (c @ p0).transpose(1, 2) @ U,
            U.transpose(1, 2) @ L,
            L.transpose(1, 2) @ P,
            P,
        ]:
            cost += smooth(y, 0.42, 0.105) + sq(
                ((y[1:] - y[:-1]).flatten(1).norm(dim=1) - 0.375).relu() / 0.02
            )
        hand = W[:, None, :] + tensor(
            [
                [0, -0.024, 0],
                [0.045 * sign, -0.024, 0.048],
                [0.083 * sign, -0.023, 0.066],
                [0.085 * sign, -0.021, -0.036],
                [0.143 * sign, -0.023, 0.025],
                [0.135 * sign, -0.023, -0.026],
            ]
        ) @ P.transpose(1, 2)
        fore = T.stack([E * (1 - u) + W * u for u in [0.0, 0.3, 0.6, 0.85, 1.0]], 1)
        for anchors, pad in [(hand, 0.004), (fore, 0.027)]:
            for obs, rad in [(leg, pads), (core, radii)]:
                gap = norm(anchors[:, :, None, :] - obs[:, None, :, :])
                cost += sq((rad + pad - gap).relu() * active[:, None, None] / 0.004)
            cost += sq((0.12 - sign * anchors[:, :, 0]).relu() * body[:, None] / 0.019)
            depth = anchors - cube
            under = T.minimum(-depth[:, :, 1], depth[:, :, 2]) + pad
            cost += sq(under.relu() * (1 - contact)[:, None] / 0.0025)
        upper = T.stack([S * (1 - u) + E * u for u in [0.24, 0.42, 0.6, 0.8, 0.99]], 1)
        cost += sq(
            (0.182 - norm(upper - center("Head")[:, None, :])).relu()
            * active[:, None]
            / 0.002
        )
        cost += sq(
            (pads + 0.033 - norm(upper[:, :, None, :] - leg[:, None, :, :])).relu()
            * body[:, None, None]
            / 0.004
        )
        cost += sq(((TOP + 0.028 - W[:, 1]).relu() * transit * (1 - contact)) / 0.002)
        cost += sq(((TOP + 0.035 - E[:, 1]).relu() * transit) / 0.005)
        cost.backward()
        return cost

    for eps in [0.023, 0.004, 0.00055]:
        opt = T.optim.LBFGS(
            [x], history_size=32, max_iter=145, line_search_fn="strong_wolfe"
        )
        opt.step(compute)
    with T.no_grad():
        CC, U, L, P, E, W = compute(True)
    out = {}
    print(
        side,
        "peak mm",
        np.max(np.linalg.norm(W.numpy()[mask] - points[mask], axis=1)) * 1000,
        "palm error",
        np.degrees(np.arccos(P.numpy()[mask, 1, 1].clip(-1, 1))).max(),
    )
    for k, parent, Y, Z in [
        (C, "UpperChest", chest, CC),
        (A, C, CC, U),
        (B, A, U, L),
        (H, B, L, P),
    ]:
        q1 = local(inv, k, parent, Y.numpy(), Z.numpy()).as_quat()
        q1[F >= 74] = q[k][F >= 74]
        out[k] = continuous(q1)
    return out


def ankle(doc, arr, q):
    m, d = fk(doc, arr, q)
    for side, center, duration, degrees in [
        ("Right", 43, 2.0, -3.8),
        ("Left", 47.5, 2.75, -8.1),
    ]:
        k = side + "Foot"
        parent = R.from_matrix(m[side + "LowerLeg"][:, :3, :3])
        step = np.cos(np.clip((F - center) / duration, -1, 1) * np.pi * 0.5) ** 2
        adjust = R.from_euler("x", (step * degrees)[:, None], degrees=True)
        q[k] = continuous(
            (parent.inv() * adjust * parent * R.from_quat(q[k])).as_quat()
        )
    return q


def setback(doc, arr, q):
    m, d = fk(doc, arr, q)
    for side, center, duration, degrees in [
        ("Right", 43.1, 2.25, 3.3),
        ("Left", 47.25, 2.25, 4.2),
    ]:
        k = side + "LowerLeg"
        parent = R.from_matrix(m[side + "UpperLeg"][:, :3, :3])
        step = np.cos(np.clip((F - center) / duration, -1, 1) * np.pi * 0.5) ** 2
        adjust = R.from_euler("x", (step * degrees)[:, None], degrees=True)
        lower = parent.inv() * adjust * parent * R.from_quat(q[k])
        q[k] = continuous(lower.as_quat())
        q[side + "Foot"] = continuous(
            (
                (parent * lower).inv() * R.from_matrix(m[side + "Foot"][:, :3, :3])
            ).as_quat()
        )
    return q


def solve():
    OUT.mkdir(exist_ok=True)
    doc, arr, inv, q, m, d = inputs()
    u = legs(doc, arr, inv, q)
    for side in SIDES:
        u.update(fingers(q, inv, side))
    m, d = fk(doc, arr, q | u)
    for side in SIDES:
        u.update(arm(doc, arr, inv, q | u, m, d, side))
    settle(doc, arr, q | u)
    u = {k: v.astype("<f4") for k, v in u.items()}
    trial = ankle(doc, arr, q | u)
    for k in ["RightFoot", "LeftFoot"]:
        u[k] = trial[k].astype("<f4")
    trial = setback(doc, arr, q | u)
    for k in ["RightFoot", "LeftFoot", "RightLowerLeg", "LeftLowerLeg"]:
        u[k] = trial[k].astype("<f4")
    report(doc, arr, q | u)
    np.savez(
        OUT / (CLIP + ".npz"),
        time=q["time"],
        **{k: v.astype("<f4") for k, v in u.items()},
    )


if __name__ == "__main__":
    solve()
