"""Smooth the two-hand hammer's lateral roll and recheck the native keys on 812F."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from motion812_heavy import (
    h,
    fit,
    arms,
    point,
    pressure,
    wrist,
    pose,
    tool,
    quat,
    tr,
    rot,
    matrix,
    mv,
    fk,
    np,
    json,
)
from motion812_heavy_revision import worst
from motion812_heavy_skin import (
    triangle,
    hits,
    linear,
    regions,
    skin_mesh,
    fk as skin_fk,
)
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R

ROOM = h.FITTING / "motion812f"
BASE = h.ROOT.parent / "motion812"
OUT = BASE.with_name("motion813") / "hammer"
KEY = "chr_adv_axe_hammer_2h_roll"


def load():
    pins = json.loads((ROOM / "812.json").read_bytes())["inputs"]
    for k, prefix in (("studio.js", "b5fd3cab"), (h.m.MODEL, "773f7cc1")):
        assert pins[k].startswith(prefix) and h.m.digest(ROOM / k) == pins[k]
    (record,) = [
        r
        for r in json.loads((BASE / "812f/trial.json").read_bytes())
        if r["clip"] == KEY
    ]
    path = BASE / record["folder"] / record["file"]
    assert h.m.digest(path) == record["source"] and record["source"].startswith(
        "bdc72b04"
    )
    _, d, a = h.m.read(ROOM / h.m.MODEL)
    (clip,) = [c for c in d["animations"] if c["name"] == KEY]
    assert clip.get("extras", {}).get("events30", []) == record["events"] == []
    h.b = h.source.b = h.profile(d, a)
    tag = record["camera"]
    h.kit = {tag: h.group((ROOM / "studio.js").read_text("utf8"), tag)[2]}
    q = pose(d, a, clip)
    tool(q, h.kit[tag]["tracks"][KEY])
    old = dict(np.load(path))
    for k, value in old.items():
        if k[0].isupper():
            assert np.max(1 - abs(np.sum(q[k] * value, axis=1))) < 1e-6, k
        else:
            assert np.max(abs(q[k] - value)) < 1e-6, k
    return record, q, d, a, pins


def smooth(x, s):
    return gaussian_filter1d(x, s, axis=0, mode="nearest")


def ease(t, a, b):
    v = np.clip((t - a) / (b - a), 0, 1)
    return v**3 * (10 + v * (6 * v - 15))


def pulse(t, center, width):
    return np.maximum(0, 1 - ((t - center) / width) ** 2) ** 3


def design(q, sigma):
    out = {k: v.copy() for k, v in q.items()}
    t = np.arange(len(q["time"])) / 4
    mask = ease(t, 17, 22) * (1 - ease(t, 37, 43))
    turn = q["rotation"]
    target = h.slerp(turn, matrix(smooth(quat(turn), sigma)), mask)
    pivot = sum(a[-1] for a in arms(q).values()) * 0.5
    goal = h.interpolate(pivot, smooth(pivot, sigma), mask)
    origin = goal + mv(target @ tr(turn), q["origin"] - pivot)
    fit(out, target, origin, cap=0.364)
    for k in out:
        out[k][mask == 0] = q[k][mask == 0]
    return out


def report(q, r, v):
    details = pressure(r, q, v)
    pts = q["origin"] + q["rotation"] @ point(r, v)
    details.update(
        peak_speed=float(np.linalg.norm(np.diff(pts, axis=0), axis=1).max() * 120),
        arm=worst(q),
        floor_mm=float(h.elevation(q, v).min() * 1000),
    )
    for k in ("LeftHand", "RightHand", "rotation"):
        C = R.from_matrix(q[k]) if k == "rotation" else R.from_quat(q[k])
        angular = np.degrees((C[1:] * C[:-1].inv()).as_rotvec())
        n = np.linalg.norm(angular, axis=1)
        details[k] = [
            float(n.max()),
            float(n.argmax() / 4),
            float(np.linalg.norm(np.diff(angular, axis=0), axis=1).max()),
        ]
    return details


def prepare_bounds(tri):
    # Split the actual hammer mesh into compact blocks. Keep the long
    # triangles in their original order and use the exact intersection test.
    center = tri.mean(1)
    order = np.arange(len(tri))
    for depth in range(6):
        order = np.concatenate(
            [
                k[np.argsort(center[k, np.ptp(center[k], axis=0).argmax()])]
                for k in np.array_split(order, 2**depth)
            ]
        )
    chunks = np.array_split(order, 64)
    return [(tri[i], tri[i].min((0, 1)), tri[i].max((0, 1))) for i in chunks]


def fast_crossing(pts, faces, chunks):
    from motion430_fist import crossing as edges

    raw = pts[faces]
    low, high = raw.min(1), raw.max(1)
    hit = 0
    for tri, a, b in chunks:
        select = np.flatnonzero(
            (high[:, 0] >= a[0])
            & (low[:, 0] <= b[0])
            & (high[:, 1] >= a[1])
            & (low[:, 1] <= b[1])
            & (high[:, 2] >= a[2])
            & (low[:, 2] <= b[2])
        )
        if not len(select):
            continue
        lo, hi = tri.min(1), tri.max(1)
        for start in range(0, len(select), 640):
            sub = select[start : start + 640]
            overlap = (high[sub, 0, None] >= lo[:, 0]) & (low[sub, 0, None] <= hi[:, 0])
            for i in (2, 1):
                overlap &= (high[sub, i, None] >= lo[:, i]) & (
                    low[sub, i, None] <= hi[:, i]
                )
            i, j = np.nonzero(overlap)
            if len(i):
                x = raw[sub[i]] * 1000
                y = tri[j] * 1000
                hit += int(np.count_nonzero(edges(x, y) | edges(y, x)))
    return hit


class Scan:
    def __init__(self, d, a, r):
        self.d = d
        self.a = a
        names, x, _, _, faces, j, w = skin_mesh(d, a)
        self.blocks, self.tests = regions(names, faces, j, w, x)
        self.names = names
        self.mesh = linear(names, x, j, w)
        strongest = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
        hand = np.isin(
            strongest,
            [
                n
                for n in names
                if any(
                    k in n
                    for k in ("Hand", "Index", "Middle", "Ring", "Little", "Thumb")
                )
            ],
        )
        self.keep = faces[~hand[faces].any(1)]
        self.tri = triangle(h.kit[r["camera"]]["parts"][r["held"]])

        self.chunks = prepare_bounds(self.tri)

    def audit(self, q, ticks):
        data = {k: z[ticks] for k, z in q.items()}
        _, delta = skin_fk(self.d, self.a, data)
        flags = {}
        for i, frame in enumerate(ticks):
            pts = self.mesh @ np.stack([delta[n][i, :3].T for n in self.names]).reshape(
                -1, 3
            )
            counts = {k: int(v) for k, v in hits(pts, self.blocks, self.tests).items()}
            hit = fast_crossing(
                (pts - data["origin"][i]) @ data["rotation"][i], self.keep, self.chunks
            )
            if hit:
                counts["weapon"] = int(hit)
            if counts:
                flags[str(frame / 4)] = counts
        return flags


def correct(q, params):
    trial = design(q, 6)
    t = np.arange(len(q["time"])) / 4
    pivot = sum(p[-1] for p in arms(trial).values()) * 0.5
    a, y, sx, sy, sz, c, w = params
    bend = pulse(t, c, w)
    change = rot("y", y * bend) @ rot("x", a * bend)
    target = change @ trial["rotation"]
    origin = (
        pivot
        + mv(change, trial["origin"] - pivot)
        + np.array([sx, sy, sz]) * bend[:, None]
    )
    work = {k: x.copy() for k, x in q.items()}
    fit(work, target, origin, cap=0.364)
    for k in work:
        work[k][(t <= 17) | (t >= 43)] = q[k][(t <= 17) | (t >= 43)]
    return work


def compare(q, out, r, v):
    active = {"rotation", "origin"} | {
        s + bone for s in h.SIDES for bone in ("UpperArm", "LowerArm", "Hand")
    }
    assert all(np.array_equal(out[k], q[k]) for k in q if k not in active)
    assert all(
        np.array_equal(out[k][np.r_[0:69, 172:313]], q[k][np.r_[0:69, 172:313]])
        for k in q
    )
    assert all(np.isfinite(k).all() for k in out.values())
    grips = {}
    for s in h.SIDES:
        ref = wrist(q, s)
        now = wrist(out, s)
        relative = []
        for take in (q, out):
            hand = fk(take, h.b, s)[s + "Hand"][0]
            relative.append(tr(take["rotation"]) @ hand)
        drift = float(np.linalg.norm(ref - now, axis=1).max() * 1000)
        delta = float(
            np.degrees(R.from_matrix(relative[0] @ tr(relative[1])).magnitude()).max()
        )
        assert drift < 0.001 and delta < 0.001
        grips[s] = dict(position_mm=drift, angle_deg=delta)
    before = report(q, r, v)
    after = report(out, r, v)
    for key in ("jerk_peak", "jerk_rms", "peak_speed"):
        assert after[key] < before[key]
    for key in ("LeftHand", "RightHand", "rotation"):
        assert after[key][0] < before[key][0] and after[key][2] < before[key][2]
    assert after["arm"][1] < before["arm"][1] and after["floor_mm"] > 0
    return dict(control=before, trial=after, grips=grips)


def run():
    r, q, d, a, pins = load()
    OUT.mkdir(exist_ok=True, parents=True)
    assert not (OUT / "trial.json").exists()
    # A six-key standard deviation softens the handle and head together.
    # Rotate about the moving palm pair, then carry the handle around the
    # tucked leg. Keep each hand on its own socket throughout the window.
    params = [
        5.71587755946544,
        16.17935856447663,
        -0.11742094678091305,
        0.03841387765349322,
        -0.013761726401147686,
        28.58106220828701,
        6.699349780446193,
    ]
    out = correct(q, params)
    audit = compare(q, out, r, h.mesh(r))
    audit.update(
        source=r["source"],
        inputs={k: pins[k] for k in ("studio.js", h.m.MODEL)},
        params=params,
    )
    print(audit, flush=True)
    scan = Scan(d, a, r)
    ticks = np.arange(68, 173)
    skin = dict(
        ticks=(ticks / 4).tolist(), excluded="Weapon vs. palms and fingers only"
    )
    for label, take in (("control", q), ("trial", out)):
        skin[label] = scan.audit(take, ticks)
        print(label, skin[label], flush=True)
    assert not skin["trial"]
    assert skin["control"] == {"26.25": {"weapon": 593}, "26.5": {"weapon": 671}}
    fp = OUT / r["file"]
    np.savez(fp, **out)
    revised = dict(r, source=h.m.digest(fp), folder="hammer")
    h.write(
        OUT / "skin.json",
        dict(skin, control_hash=r["source"], output=revised["source"]),
    )
    h.write(OUT / "audit.json", dict(audit, output=revised["source"]))
    h.write(OUT / "trial.json", [revised])
    print("Exported", revised["source"], flush=True)


if __name__ == "__main__":
    run()
