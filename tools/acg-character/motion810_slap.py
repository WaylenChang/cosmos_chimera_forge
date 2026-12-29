"""Left palm release into the widening horse stance on 810 heavy strikes."""

from motion810_heavy import (
    HORSE,
    OUT as CONTROL,
    h,
    np,
    json,
    fk,
    step,
    mv,
    tr,
    unit,
    rot,
    R,
    inputs,
    ramp,
)
from motion434_screen import fk as skin_fk, skin_mesh
from motion742_check import linear
from motion445_skin import test


OUT = CONTROL.parent / "slap"


def perform(q, target=(0.1327, 0.800, 0.018), roll=-22, pitch=20, clav=-42, yaw=18):
    t = q["time"] * 30
    load = step(t, 4, 15) - step(t, 16, 25)
    shift = rot("x", pitch * load) @ rot("z", roll * load) @ rot("y", yaw * load)
    h.transform(q, h.b, shift)
    neck = fk(q, h.b)["UpperChest"][0]
    q["Neck"] = h.quat(
        tr(neck)
        @ rot("z", -0.6 * roll * load)
        @ rot("x", -0.6 * pitch * load)
        @ neck
        @ h.matrix(q["Neck"])
    )
    s = "Left"
    before = fk(q, h.b, s)
    chest = before["UpperChest"][0]
    C = rot("x", 22 * load) @ rot("z", clav * load) @ before["LeftShoulder"][0]
    q["LeftShoulder"] = h.quat(tr(chest) @ C)
    A = fk(q, h.b, s)["LeftUpperArm"][1]
    (U, B), (F, E), (H, W) = [
        before["Left" + j] for j in ("UpperArm", "LowerArm", "Hand")
    ]
    release = step(t, 3, 15) - step(t, 15.6, 25.75)
    flare = ramp(
        t,
        [
            (0, 0),
            (3, 0),
            (7, 0.085),
            (11, 0.113),
            (14, 0.045),
            (15, 0),
            (15.6, 0),
            (17, 0.046),
            (20, 0.087),
            (23, 0.043),
            (25.75, 0),
        ],
    )
    goal = h.interpolate(W, np.array(target), release)
    goal[:, 0] += flare
    goal[:, 2] += flare * 0.40
    d = goal - A
    u, v = h.lengths(E - B), h.lengths(W - E)
    length = np.minimum(h.lengths(d), u + v - 0.004)
    ray = unit(d)
    d = ray * length
    pole = mv(h.align(W - B, d), E - B)
    pole = unit(pole - ray * (pole * ray).sum(1, keepdims=True))
    side = np.broadcast_to([0.94, 0.0, -0.30], d.shape)
    side = unit(side - ray * (side * ray).sum(1, keepdims=True))
    pole = unit(h.interpolate(pole, side, release))
    reach = (u * u + length**2 - v * v) / (2 * length)
    upper = ray * reach + np.sqrt(u * u - reach * reach) * pole
    turn = h.basis(upper, d - upper) @ tr(h.basis(E - B, W - E))
    fore = h.align(mv(turn, W - E), d - upper) @ turn @ F
    q["LeftUpperArm"] = h.quat(tr(C) @ turn @ U)
    q["LeftLowerArm"] = h.quat(tr(turn @ U) @ fore)
    palm = h.basis(np.array([[0.42, -0.84, 0.37]]), np.array([[0.73, 0.53, 0.43]]))[0]
    frame = palm[:, [2, 1, 0]].copy()
    frame[:, 1] *= -1
    frame = frame @ h.b["LeftHand"][:3, :3]
    hand = h.slerp(H, np.broadcast_to(frame, H.shape), step(t, 3, 12) - step(t, 17, 25))
    q["LeftHand"] = h.quat(tr(fore) @ hand)
    opening = step(t, 1.25, 6.5) - step(t, 21, 26)
    for digit in ("Thumb", "Index", "Middle", "Ring", "Little"):
        parent = "LeftHand"
        for part in ("Proximal", "Intermediate", "Distal"):
            key = "Left" + digit + part
            neutral = h.b[parent][:3, :3].T @ h.b[key][:3, :3]
            pose = h.matrix(q[key])
            q[key] = h.quat(
                h.slerp(pose, np.broadcast_to(neutral, pose.shape), opening)
            )
            parent = key
    return q


def rig(d, a):
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    return names, linear(names, x, j, w), labels, faces


def deformed(q, d, a, body, picks):
    names, deform, labels, faces = body
    p = {name: v[picks] for name, v in q.items()}
    _, delta = skin_fk(d, a, p)
    mats = (
        np.stack([delta[n][:, :3] for n in names], 1)
        .transpose(0, 1, 3, 2)
        .reshape(len(picks), -1, 3)
    )
    return [deform @ mat for mat in mats]


def build():
    _, d, a = inputs()
    OUT.mkdir(exist_ok=True, parents=True)
    source = json.loads((CONTROL / "trial.json").read_bytes())
    result = {}
    rows = []
    for r in source:
        k = r["clip"]
        if k not in HORSE:
            continue
        inp = CONTROL / r["file"]
        assert h.m.digest(inp) == r["source"]
        src = dict(np.load(inp))
        q = perform({key: v.copy() for key, v in src.items()})
        # A free palm is intentional only during the opening stance.
        release = (q["time"] * 30 > 1.25) & (q["time"] * 30 < 26)
        for name, v in q.items():
            keep = ~release
            if name[0].isupper():
                signs = np.sign(np.sum(v[keep] * src[name][keep], axis=1))
                assert np.max(abs(v[keep] * signs[:, None] - src[name][keep])) < 1e-5
            else:
                assert np.max(abs(v[keep] - src[name][keep])) < 1e-5
            q[name][keep] = src[name][keep]
            if name[0].isupper():
                q[name] = h.quat(h.matrix(q[name]))
        fast = {}
        for name, v in q.items():
            if not name[0].isupper():
                continue
            channel = R.from_quat(v[:105])
            fast[name] = float(
                np.rad2deg((channel[1:] * channel[:-1].inv()).magnitude()).max()
            )
        H, W = fk(q, h.b, "Left")["LeftHand"]
        E = fk(q, h.b, "Left")["LeftLowerArm"][1]
        bend = np.degrees(np.arccos(np.clip((H[:, :, 1] * unit(W - E)).sum(1), -1, 1)))
        metrics = dict(
            control=r["source"],
            peak_steps=fast,
            max_wrist_bend=float(bend[:105].max()),
            wrist_mps=float(h.lengths(np.diff(W[:105], axis=0)).max() * 120),
        )
        for s in h.SIDES:
            local = []
            for take in (q, src):
                hand, pos = fk(take, h.b, s)[s + "Hand"]
                T = tr(take["rotation"])
                local.append((mv(T, pos - take["origin"]), T @ hand))
            selected = ~release if s == "Left" else np.ones_like(release, bool)
            grip = max(abs((p - z)[selected]).max() for p, z in zip(*local))
            assert grip < 1e-5
            metrics[s] = dict(grip_error=float(grip))
        assert max(fast.values()) < 12
        dest = OUT / r["file"]
        np.savez(dest, **q)
        r.update(folder="slap", source=h.m.digest(dest))
        metrics["source"] = r["source"]
        rows.append(r)
        result[k] = metrics
        print(
            k, round(max(fast.values()), 2), round(metrics["wrist_mps"], 2), flush=True
        )
    assert set(result) == HORSE
    h.write(OUT / "audit.json", result)
    h.write(OUT / "trial.json", rows)


def check():
    from motion732_skin import regions, hits
    from motion431_contact import binary
    from motion445_skin import classify
    from motion809_heavy import resize
    import base64

    gap = binary()
    _, d, a = inputs()
    body = rig(d, a)
    _, _, labels, faces = body
    names, x, _, _, _, j, w = skin_mesh(d, a)
    blocks, checks = regions(names, faces, j, w, x)
    far = (labels == "LeftUpperArm") & (x[:, 0] > h.b["LeftUpperArm"][0, 3] + 0.063)
    trunk = np.isin(labels, ["Hips", "Spine", "Chest", "UpperChest"])
    f1 = faces[far[faces].all(1)]
    f2 = faces[trunk[faces].any(1)]
    left = np.array([classify(k) == "Left" for k in names])[
        j[np.arange(len(j)), w.argmax(1)]
    ]
    hand = left & (labels != "LeftLowerArm")
    hands = np.ascontiguousarray(faces[hand[faces].all(1)], np.int32)
    groups = np.ascontiguousarray((labels[hands[:, 0]] != "LeftHand").astype(np.int32))
    thigh = faces[(labels[faces] == "LeftUpperLeg").all(1)]
    rows = json.loads((OUT / "trial.json").read_bytes())
    results = {}
    for r in rows:
        if r["clip"].startswith("chr_atk_melee_"):
            continue
        q = dict(np.load(OUT / r["file"]))
        part = h.kit[r["camera"]]["parts"][r["held"]]
        raw = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
        v = resize(r["camera"], r["held"], raw)
        mesh = v[np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)]
        picks = np.unique(np.r_[np.arange(4, 105, 4), np.arange(48, 77)])
        flags = {}
        distances = {}
        for i, pts in zip(picks, deformed(q, d, a, body, picks)):
            issue = {name: int(n) for name, n in hits(pts, blocks, checks).items()}
            cross = test(pts[f1], pts[f2])
            if cross:
                issue["upper"] = cross
            local = (pts - q["origin"][i]) @ q["rotation"][i]
            # Compare forearm and distal arm against the handle separately
            # from intentional finger contact and the unoccupied thigh.
            mask = trunk | np.char.endswith(labels, "Arm") | (labels == "Head")
            tool = test(local[faces[mask[faces].all(1)]], mesh)
            if tool:
                issue["tool"] = tool
            if 59 <= i <= 64:
                tri = pts[thigh]
                tri = tri[(tri[:, :, 1].max(1) > 0.65) & (tri[:, :, 0].max(1) > 0.1)]
                dist = (
                    np.sqrt(
                        np.min(
                            [
                                gap(
                                    np.ascontiguousarray(pts, float),
                                    hands,
                                    groups,
                                    tri[k : k + 168],
                                    2,
                                )[:, 0]
                                for k in range(0, len(tri), 168)
                            ],
                            axis=0,
                        )
                    )
                    * 1000
                )
                distances[str(i / 4)] = dist.round(3).tolist()
            if issue:
                flags[str(i / 4)] = issue
        results[r["clip"]] = dict(
            source=r["source"],
            ticks=(picks / 4).tolist(),
            flags=flags,
            distances_mm=distances,
        )
        print(r["clip"], flags, distances, flush=True)
        h.write(OUT / "skin.json", results)


if __name__ == "__main__":
    import sys

    if "--check" in sys.argv:
        check()
    else:
        build()
