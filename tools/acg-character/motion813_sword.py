"""Fit four 813 greatsword defenses against the sealed 812F player and rig."""

import json
from motion812_heavy import (
    h,
    np,
    arms,
    wrist,
    rot,
    unit,
    swing,
    tr,
    mv,
    step,
    fk,
    quat,
    matrix,
    midpoint,
    chest,
)
from motion810_grips import pose, tool
from motion812_heavy_revision import worst
from scipy.spatial.transform import Rotation as R

from motion810_blades import align_arm, world
from motion812_heavy_skin import (
    triangle,
    crossing,
    regions,
    hits,
    skin_mesh,
    linear,
    fk as rig_fk,
)
from PIL import Image, ImageDraw
import motion430_skin as sk
from hashlib import sha256
import base64


STAGE = h.FITTING / "motion812f"
HOME = h.ROOT.parent / "motion812"
OUT = HOME.with_name("motion813") / "sword"
PINS = {
    "studio.js": "b5fd3cabee9daa3c3e14bd7e579d40a0aad60319d496e46c115f8647af26e515",
    h.m.MODEL: "773f7cc1e438ded4f51171f484f3c8f8d2474e4016cbf025ede52e30b080b6c0",
}


def load():
    checks = json.loads((STAGE / "812.json").read_bytes())["inputs"]
    for key, digest in PINS.items():
        assert h.m.digest(STAGE / key) == checks[key] == digest
    js = (STAGE / "studio.js").read_text("utf8")
    h.kit = {499: h.group(js, 499)[2]}
    _, doc, a = h.m.read(STAGE / h.m.MODEL)
    h.b = h.source.b = h.profile(doc, a)
    clips = {c["name"]: c for c in doc["animations"]}
    data = {}
    for r in json.loads((HOME / "812f/trial.json").read_bytes()):
        k = r["clip"]
        if not (
            "_sword_2h_" in k
            and (
                k.startswith("chr_def_")
                or k.endswith("_block")
                or k == "chr_adv_sword_2h_walk"
            )
        ):
            continue
        file = HOME / r["folder"] / r["file"]
        assert h.m.digest(file) == r["source"]
        src = dict(np.load(file))
        c = clips[k]
        assert c["extras"].get("events30", []) == r["events"]
        mounted = pose(doc, a, c)
        tool(mounted, h.kit[499]["tracks"][k])
        assert np.array_equal(mounted["time"], src["time"])
        for key, value in src.items():
            error = abs(
                (matrix(value) - matrix(mounted[key]))
                if key[0].isupper()
                else (value - mounted[key])
            ).max()
            assert error < 1e-5, (key, k, error)
        data[k] = r, src
    assert len(data) == 5
    walk = data.pop("chr_adv_sword_2h_walk")[1]
    return data, doc, a, walk


def condition(r):
    return r["event"] or r["frames"] // 2


def event_metrics(q, walk, r):
    c, F = chest(q)
    n = F[:, :, 2]
    i = 4 * condition(r)
    v = h.mesh(r)
    mid = midpoint(v)
    axis = q["rotation"][:, :, 1]
    center = q["origin"] + mid * axis
    focus = center - c
    off = {}
    for s in h.SIDES:
        A, E, W = arms(q)[s]
        p = mv(tr(q["rotation"]), W - q["origin"])
        P = wrist(walk, s)[0]
        H = tr(q["rotation"]) @ fk(q, h.b, s)[s + "Hand"][0]
        H0 = tr(walk["rotation"]) @ fk(walk, h.b, s)[s + "Hand"][0]
        grip_drift = R.from_matrix(H @ H0[0].T).magnitude()
        u = h.lengths(E - A)[:, 0]
        v = h.lengths(W - E)[:, 0]
        flex = np.degrees(np.arccos(np.clip((unit(E - A) * unit(W - E)).sum(1), -1, 1)))
        bend = np.degrees(
            np.arccos(
                np.clip(
                    (fk(q, h.b, s)[s + "Hand"][0][:, :, 1] * unit(W - E)).sum(1), -1, 1
                )
            )
        )
        plane = np.linalg.norm((F[i].T @ (A[i] - c[i]))[:2])
        xy = np.linalg.norm(A[i, :2] - c[i, :2])
        radial = np.linalg.norm(P[[0, 2]])
        off[s] = dict(
            reach_mm=(u[i] + v[i]) * 1000,
            axis_distance_mm=abs(P[1] - mid) * 1000,
            shoulder_projection_mm=plane * 1000,
            planar_min_arm_mm=1000 * (abs(P[1] - mid) - plane),
            frontal_min_arm_mm=1000 * (abs(P[1] - mid) * abs(n[i, 2]) - radial - xy),
            grip_mm=float(h.lengths(p - P).max() * 1000),
            grip_deg=float(np.degrees(grip_drift.max())),
            event_bend_deg=float(bend[i]),
            max_bend_deg=float(bend.max()),
            elbow_angle_deg=180 - float(flex[i]),
        )
    return dict(
        event=condition(r),
        focus_mm=(1000 * focus[i]).tolist(),
        local_mm=(1000 * F[i].T @ focus[i]).tolist(),
        front_face_cosine=float(abs(q["rotation"][i, 2, 0])),
        axis_dot=float(axis[i] @ n[i]),
        normal=n[i].tolist(),
        tilt_deg=float(np.degrees(np.arctan2(axis[i, 2], axis[i, 1]))),
        hands=off,
        worst=worst(q),
        floor_mm=float(h.elevation(q, h.mesh(r)).min() * 1000),
    )


def brace(q, r, pitch):
    # Load the rear leg under the advancing shoulders. Re-solve the knees
    # with the original planted ankles and world foot frames.
    before = fk(q, h.b)
    t = q["time"] * 30
    e = condition(r)
    wait = r["mode"] == "guard"
    w = step(t, 0, 8 if wait else e - 1) * (
        1 - step(t, r["frames"] - 10 if wait else e + 3, r["frames"] - 1)
    )
    _, F = chest(q)
    yaw = -w * (13 if r["mode"] != "parry" else 5)
    F = rot("y", yaw) @ F
    theta = np.degrees(np.arctan2(-F[:, 1, 2], F[:, 2, 2]))
    delta = w * (pitch - theta)
    shift = np.c_[0 * t, -0.024 * w, -0.045 * w]
    q["hip"] += shift
    for s in h.SIDES:
        upper, lower, foot = [s + k for k in ["UpperLeg", "LowerLeg", "Foot"]]
        H = before["Hips"][0]
        U = H @ matrix(q[upper])
        V = U @ matrix(q[lower])
        W = V @ matrix(q[foot])

        def link(a, b):
            return h.b[a][:3, :3].T @ (h.b[b][:3, 3] - h.b[a][:3, 3])

        x = U @ link(upper, lower)
        y = V @ link(lower, foot)
        d = x + y - shift
        u, v, L = map(h.lengths, (x, y, d))
        assert (L < u + v).all()
        pole = unit(x - unit(d) * (unit(d) * x).sum(1, keepdims=True))
        reach = (u * u + L * L - v * v) / (2 * L)
        new = reach * unit(d) + np.sqrt(u * u - reach * reach) * pole
        X = swing(x, new) @ U
        Y = swing(y, d - new) @ V
        q[upper] = quat(tr(H) @ X)
        q[lower] = quat(tr(X) @ Y)
        q[foot] = quat(tr(Y) @ W)
    parent = before["Hips"][0]
    for bone, gain in [
        ("Spine", 0.56),
        ("Chest", 0.84),
        ("UpperChest", 1),
        ("Neck", 0.10),
    ]:
        M = rot("x", gain * delta) @ rot("y", gain * yaw) @ before[bone][0]
        q[bone] = quat(tr(parent) @ M)
        parent = M
    chest_frame = fk(q, h.b)["UpperChest"][0]
    for s, sign in [("Left", -1), ("Right", 1)]:
        key = s + "Shoulder"
        q[key] = quat(
            tr(chest_frame) @ rot("z", sign * w * 9) @ chest_frame @ matrix(q[key])
        )
    return w


def solve(r, src, walk, pitch=40, depth=0.226, height=0.213, twist=0.0):
    q = {k: x.copy() for k, x in src.items()}
    w = brace(q, r, pitch)
    W = world(q, h.b)
    c, F = chest(q)
    n = F[:, :, 2]
    axis = unit(np.c_[0 * w, n[:, 2], -n[:, 1]])
    old = src["rotation"]
    # Keep both walk grips including azimuth. Match the old wrist pair's
    # average roll around the hilt to choose the blade's cross-section.
    offsets = []
    desired = {}
    for s in h.SIDES:
        P = wrist(walk, s)[0]
        H = walk["rotation"][0].T @ fk(walk, h.b, s)[s + "Hand"][0][0]
        desired[s] = P, H
        d = tr(old) @ fk(src, h.b, s)[s + "Hand"][0] @ H.T
        offsets.append(np.arctan2(d[:, 0, 2], d[:, 2, 2]))
    roll = np.degrees(np.unwrap(np.angle(np.exp(1j * np.array(offsets)).mean(0))))
    change = swing(old[:, :, 1], axis)
    M = h.slerp(old, change @ old, w) @ rot("y", roll + (1 - w) * twist)
    origin = h.interpolate(src["origin"], c + np.array([0, -height, depth]), w)
    for _ in range(10):
        for s in h.SIDES:
            ray = origin + M @ desired[s][0] - W[s + "UpperArm"][1]
            origin -= unit(ray) * np.maximum(0, h.lengths(ray) - 0.362)
    for s in h.SIDES:
        P, H = desired[s]
        goal = origin + M @ P
        aim = M @ H @ tr(W[s + "Hand"][0])
        align_arm(q, W, s, goal, aim)
    q.update(origin=origin, rotation=M)
    return q


class Screen:
    def __init__(self, d, a):
        self.d, self.a = d, a
        names, x, _, _, faces, j, w = skin_mesh(d, a)
        self.names = names
        self.blocks, self.tests = regions(names, faces, j, w, x)
        self.skin = linear(names, x, j, w)
        bones = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
        self.bones = bones
        digits = np.isin(
            bones,
            [
                n
                for n in names
                if any(
                    p in n
                    for p in ("Hand", "Index", "Middle", "Little", "Thumb", "Ring")
                )
            ],
        )
        self.keep = faces[~digits[faces].any(1)]
        part = h.kit[499]["parts"]["sword"]
        self.tri = triangle(part)
        self.blade = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(
            -1, 3
        )
        tri = (
            np.frombuffer(base64.b64decode(part["index"]), "<u2")
            .reshape(-1, 3)
            .astype(int)
        )
        self.ids = np.ascontiguousarray(np.vstack((faces, tri + len(x))), np.int32)
        self.colors = np.tile([158, 172, 189], (len(x) + len(self.blade), 1))
        for s, color in [("Left", [86, 194, 238]), ("Right", [244, 139, 100])]:
            self.colors[: len(x)][
                np.char.startswith(bones, s)
                & (~np.array([b.endswith(("Leg", "Foot", "Toes")) for b in bones]))
            ] = color
        self.colors[len(x) :] = [245, 197, 69]
        cache = (
            sk.ART
            / "motion430/skin"
            / ("raster_" + sha256(sk.C.encode()).hexdigest()[:12])
        )
        assert cache.with_suffix(".dll").exists() and cache.with_suffix(".c").exists()
        self.draw = sk.renderer()

    def points(self, q, keys):
        _, D = rig_fk(self.d, self.a, {name: a[keys] for name, a in q.items()})
        for i, j in enumerate(keys):
            pts = self.skin @ np.stack([D[n][i, :3].T for n in self.names]).reshape(
                -1, 3
            )
            yield pts

    def contact(self, pts, q, j):
        count = {name: int(z) for name, z in hits(pts, self.blocks, self.tests).items()}
        tool = crossing((pts - q["origin"][j]) @ q["rotation"][j], self.keep, self.tri)
        if tool:
            count["weapon"] = int(tool)
        return count

    def images(self, pts, q, j, name):
        points = np.vstack((pts, self.blade @ q["rotation"][j].T + q["origin"][j]))
        normals = np.zeros_like(points)
        a, b, c = points[self.ids].transpose(1, 0, 2)
        np.add.at(normals, self.ids, np.cross(b - a, c - a)[:, None, :])
        normals = sk.unit(normals)
        sk.W = 300
        sk.H = 325
        for right, front, center, width in [
            ([1, 0, 0], [0, 0, 1], [0, 1.04, 0.30], 2.22),
            ([0, 0, 1], [-1, 0, 0], [0, 1.04, 0.68], 2.64),
        ]:
            tile = sk.tile(
                self.draw,
                points,
                normals,
                (None, self.ids, self.colors),
                right,
                front,
                center,
                width,
            )
            ImageDraw.Draw(tile).text((6, 6), name, fill="white")
            yield tile


def study():
    data, d, a, walk = load()
    OUT.mkdir(parents=True, exist_ok=True)
    screen = Screen(d, a)
    sheet = Image.new("RGB", (1200, 1300))
    options = [(0, 0, 0), (42, 0.254, 0.270), (55, 0.248, 0.299), (64, 0.244, 0.295)]
    for row, k in enumerate(("chr_def_sword_2h_block", "chr_def_sword_2h_parry")):
        r, src = data[k]
        j = condition(r) * 4
        for col, (p, z, y) in enumerate(options):
            q = src if not p else solve(r, src, walk, p, z, y)
            pts = next(screen.points(q, [j]))
            m = event_metrics(q, walk, r)
            print(
                k,
                p,
                np.round(m["focus_mm"], 1),
                screen.contact(pts, q, j),
                [
                    np.round([v["elbow_angle_deg"], v["event_bend_deg"]], 1)
                    for v in m["hands"].values()
                ],
            )
            for i, img in enumerate(
                screen.images(
                    pts, q, j, "812F" if not p else f"{p} deg / {round(y * 1000)} mm"
                )
            ):
                sheet.paste(img, (300 * col, 325 * (2 * row + i)))
    sheet.save(OUT / "study.jpg", quality=94)


def build():
    data, d, a, walk = load()
    OUT.mkdir(parents=True, exist_ok=True)
    screen = Screen(d, a)
    controls = []
    measures = {}
    sheet = Image.new("RGB", (1200, 4 * 325))
    for row, (k, (r, src)) in enumerate(data.items()):
        j = condition(r) * 4
        depth = 0.184 if r["mode"] == "parry" else 0.205
        q = solve(r, src, walk, 34, depth, 0.260, 22.0)
        info = measures[k] = {}
        info["input"] = r["source"]
        for s in h.SIDES:
            pos, frame = h.leg(q, s)
            a0, f0 = h.leg(src, s)
            assert max(abs(pos - a0).max(), abs(frame - f0).max()) < 1e-5
        assert np.array_equal(src["time"], q["time"])
        assert all(np.isfinite(a).all() for a in q.values())
        for col, (label, take) in enumerate([("812F", src), ("813", q)]):
            result = info[label] = event_metrics(take, walk, r)
            flags = result["skin"] = {}
            keys = np.arange(0, len(q["time"]), 4)
            result["keys"] = keys.tolist()
            for i, pts in zip(keys, screen.points(take, keys), strict=True):
                count = screen.contact(pts, take, i)
                if count:
                    flags[str(i // 4)] = count
                if i == j:
                    for angle, img in enumerate(
                        screen.images(
                            pts,
                            take,
                            j,
                            label + " " + k.split("sword_2h_")[-1] + " " + str(j // 4),
                        )
                    ):
                        sheet.paste(img, (300 * (2 * col + angle), 325 * row))
            print(
                k,
                label,
                "focus",
                np.round(result["focus_mm"], 2),
                "flags",
                flags,
                "peak",
                result["worst"],
                flush=True,
            )
        m = info["813"]
        assert (
            abs(m["axis_dot"]) < 1e-5
            and abs(m["focus_mm"][0]) < 0.001
            and 0 < m["focus_mm"][1] < 310
        )
        assert max(v["grip_mm"] for v in m["hands"].values()) < 0.001
        assert max(v["grip_deg"] for v in m["hands"].values()) < 0.001
        assert m["floor_mm"] > 0
        out = OUT / r["file"]
        np.savez(out, **q)
        controls.append(dict(r, folder="sword", source=h.m.digest(out)))
        h.write(OUT / "audit.json", measures)
    sheet.save(OUT / "compare.jpg", quality=95)
    if all(not m["813"]["skin"] for m in measures.values()):
        h.write(OUT / "trial.json", controls)


if __name__ == "__main__":
    build()
