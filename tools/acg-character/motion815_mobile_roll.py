"""Mobile rolls. Measure hulls in the hand frame, including both pistols."""

from functools import lru_cache
from motion815_mobile import (
    STAGE,
    OUT,
    m,
    read,
    write,
    group,
    world,
    reference,
    profile,
    pose,
    np,
    tr,
    quat,
    mv,
)
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d
from motion797_floor import hull, fk
from motion797_travel import matrix


@lru_cache(None)
def kit(cam):
    return group(source(), cam)[2]


@lru_cache(None)
def source():
    return (STAGE / "studio.js").read_text("utf8")


@lru_cache(None)
def gear(stem):
    cam = next(r["camera"] for r in read(OUT / "trial.json") if r["stem"] == stem)
    k = kit(cam)
    t = k["tracks"]["chr_adv_" + stem + "_idle"]
    ref = reference(stem)
    info = {}
    for side in (
        ("Right", "Left") if cam == 612 else ("Left",) if cam == 446 else ("Right",)
    ):
        H, p = ref[side]
        if cam == 446:
            x = np.vstack([hull(k["geometry"][n]) for n in ("grip", "limbs")])
            body = x @ matrix(np.array([t[0]["q"]]))[0].T + t[0]["p"]
            info[side] = (body - p) @ H
        else:
            x = hull(k["parts"][t.get("profile", t["held"])])
            name = ("left_" if side == "Left" else "") + "mount"
            if name in t:
                T = np.array(t[name]).reshape(4, 4).T
                info[side] = x @ T[:3, :3].T + T[:3, 3]
            else:
                z = np.array(t["pose"][0])
                body = x @ matrix(z[None, 3:])[0].T + z[:3]
                info[side] = (body - p) @ H
    return info


def low(W, stem):
    return np.minimum.reduce(
        [
            W[s + "Hand"][1][:, 1] + (W[s + "Hand"][0][:, 1] @ x.T).min(1)
            for s, x in gear(stem).items()
        ]
    )


TABLE = OUT / "roll-offsets.json"


def influence(W, stem, M):
    axis = W["Spine"][1]
    height = np.full(len(axis), 100.0)
    grad = np.zeros_like(axis)
    for side, vertices in gear(stem).items():
        H, p = W[side + "Hand"]
        index = ((M @ H)[:, 1] @ vertices.T).argmin(1)
        v = mv(M, p - axis + mv(H, vertices[index]))
        y = v[:, 1] + axis[:, 1]
        keep = y < height
        height[keep] = y[keep]
        grad[keep] = np.cross(v[keep], [0.0, 1.0, 0.0])
    return height, grad


def fit(pair, stem, b):
    views = [world(q, b) for q in pair]
    n = len(pair[0]["time"])
    turns = np.zeros((n, 3))
    for i in range(24):
        M = R.from_rotvec(turns).as_matrix()
        y, grad = influence(views[0], stem, M)
        high, alt = influence(views[1], stem, M)
        grad[y > high] = alt[y > high]
        y = np.minimum(y, high)
        if i == 0:
            initial = float(y.min())
        if y.min() > 0.021:
            break
        depth = np.maximum(0.034 - y, 0)
        size = np.maximum((grad * grad).sum(1), 0.028)
        step = np.minimum(depth / size, 0.65)
        delta = gaussian_filter1d(grad * step[:, None], 6 if i < 4 else 3, axis=0)
        turns += 1.35 * delta
    return turns, [
        initial,
        float(y.min()),
        float(np.rad2deg(np.linalg.norm(turns, axis=1).max())),
    ]


def direction(q):
    return "left" if q["hip"][-1, 0] > q["hip"][0, 0] else "right"


@lru_cache(None)
def curves():
    return read(TABLE)


def lift_tube(q, b):
    # The long tube crosses directly below the spine, where torso tilt
    # alone would reverse its direction. Keep the elbow and grasp intact.
    from motion815_mobile import ease

    t = q["time"] * 30
    f = ease(t, 8, 15) - ease(t, 20, 27)
    axis = np.deg2rad(20)
    A = R.from_rotvec(
        np.deg2rad(31) * f[:, None] * np.array([np.cos(axis), 0, np.sin(axis)])
    ).as_matrix()
    W = fk(q, b, "Right")
    q["RightUpperArm"] = quat(tr(W["RightShoulder"][0]) @ A @ W["RightUpperArm"][0])
    return q


def apply(q, b, turns):
    ids = np.flatnonzero(np.linalg.norm(turns, axis=1) > 1e-10)
    if len(ids):
        W = fk(q, b)
        A = R.from_rotvec(turns[ids]).as_matrix()
        rot = quat(tr(W["Hips"][0][ids]) @ A @ W["Spine"][0][ids])
        q["Spine"] = q["Spine"].copy()
        q["Spine"][ids] = (
            rot * np.where(np.sum(rot * q["Spine"][ids], 1) < 0, -1, 1)[:, None]
        )
    return q


def correct(q, stem, b):
    key = stem + "_" + direction(q)
    if key == "blowgun_shot_right":
        return lift_tube(q, b)
    if key in curves():
        turns = np.asarray(curves()[key])
        if len(q["time"]) != len(turns):
            raise ValueError((stem, len(q["time"]), len(turns)))
        apply(q, b, turns)
    return q


def check():
    stage = STAGE.with_name("motion815c")
    _, d, a = m.read(stage / m.MODEL)
    b = profile(d, a)
    clips = {c["name"]: c for c in d["animations"]}
    results = {}
    table = {}
    for stem in sorted(set(r["stem"] for r in read(OUT / "trial.json"))):
        for side, mode in [("left", "roll"), ("right", "roll_right")]:
            key = stem + "_" + side
            ids = ["chr_adv_" + stem + "_" + mode, "chr_atk_" + stem + "_roll_" + side]
            pair = [pose(d, a, clips[k]) for k in ids]
            assert all(direction(q) == side for q in pair)
            if key == "blowgun_shot_right":
                before = min(float(low(world(q, b), stem).min()) for q in pair)
                for q in pair:
                    lift_tube(q, b)
                after = min(float(low(world(q, b), stem).min()) for q in pair)
                info = [before, after, 31.0]
                results[key] = info + [
                    min(float(fk(q, b)["Head"][1][:, 1].min()) for q in pair)
                ]
                print(key, info, flush=True)
                continue
            turns, info = fit(pair, stem, b)
            if info[-1] > 0:
                table[key] = turns.tolist()
            for q in pair:
                apply(q, b, turns)
            heads = min(float(fk(q, b)["Head"][1][:, 1].min()) for q in pair)
            if info[1] < 0.015 or heads < 0 or info[-1] > 26:
                print(key, info, heads, flush=True)
            results[key] = info + [heads]
    write(OUT / "roll-review.json", results)
    assert min(x[1] for x in results.values()) > 0.018
    write(TABLE, table)
    print(
        "Worst floor",
        min(x[1] for x in results.values()),
        "angle",
        max(x[2] for x in results.values()),
    )


def packed(tag):
    """Use the staged room's actual tracks, interpolating 30 Hz bow data at 120 Hz."""
    from motion815_verify import groups
    from scipy.spatial.transform import Slerp

    stage = STAGE.with_name("motion" + tag)
    _, d, a = m.read(stage / m.MODEL)
    js = (stage / "studio.js").read_text("utf8")
    b = profile(d, a)
    clips = {c["name"]: c for c in d["animations"]}
    stems = {r["stem"]: r["camera"] for r in read(OUT / "trial.json")}
    out = {}
    for cam in sorted(set(stems.values())):
        G = groups(js, cam)
        for stem, code in stems.items():
            if cam != code:
                continue
            for side, mode in [("left", "roll"), ("right", "roll_right")]:
                start = "chr_adv_" + stem + "_" + mode
                end = "chr_atk_" + stem + "_roll_" + side
                pair = []
                for k in [start, end]:
                    q = pose(d, a, clips[k])
                    assert abs(q["time"][1] * 120 - 1) < 1e-5
                    track = G["tracks"][k]
                    W = world(q, b)
                    pair.append(q)
                    if cam == 446:
                        points = np.vstack(
                            [hull(G["geometry"][n]) for n in ("grip", "limbs")]
                        )
                        clock = np.arange(len(track))
                        u = np.arange(len(q["time"])) / 4
                        A = Slerp(clock, R.from_quat([s["q"] for s in track]))(
                            u
                        ).as_matrix()
                        y = np.interp(u, clock, [s["p"][1] for s in track])
                        lo = y + (A[:, 1] @ points.T).min(1)
                    elif "mount" in track:
                        bounds = []
                        for side_key in (
                            ("Right", "Left") if "left_mount" in track else ("Right",)
                        ):
                            H, p = W[side_key + "Hand"]
                            T = (
                                np.array(
                                    track[
                                        ("left_" if side_key == "Left" else "")
                                        + "mount"
                                    ]
                                )
                                .reshape(4, 4)
                                .T
                            )
                            x = hull(G["parts"][track.get("profile", track["held"])])
                            bounds.append(
                                p[:, 1]
                                + (H[:, 1] @ (x @ T[:3, :3].T + T[:3, 3]).T).min(1)
                            )
                        lo = np.minimum.reduce(bounds)
                    else:
                        t = np.asarray(track["pose"])
                        assert len(t) == len(q["time"])
                        x = hull(G["parts"][track["held"]])
                        lo = t[:, 1] + (matrix(t[:, 3:])[:, 1] @ x.T).min(1)
                    out[k] = dict(
                        min_mm=float(lo.min() * 1000), tick=lo.argmin().item() / 4
                    )
                diff = max(
                    np.max(abs(pair[0][bone][:85] - pair[1][bone][:85]))
                    for bone in pair[0]
                )
                if diff > 1e-5:
                    print("entry", start, diff)
    assert len(out) == 108
    write(OUT / ("roll-packed-" + tag + ".json"), out)
    print(
        tag,
        len(out),
        min((r["min_mm"], k) for k, r in out.items()),
        sum(r["min_mm"] < 0 for r in out.values()),
    )
    return out


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        packed(sys.argv[1])
    else:
        check()
