"""813 wheel. Preserve jump, rolls and release while carrying the landing cut."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from scipy.interpolate import BSpline
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
from motion812_blades import (
    SRC as PRE,
    HOME,
    FULL,
    SEGMENTS,
    HANDS,
    m,
    read,
    write,
    np,
    base,
    pose,
    world,
    matrix,
    tr,
    quat,
    mount,
    unpack,
    Weapons,
)

SRC = PRE.with_name("motion812f")
SOURCE = HOME.with_name("motion812")
OUT = SOURCE.with_name("motion813") / "wheel"


class Rig(Weapons):
    def __init__(self):
        self.pins = read(SRC / "812.json")["inputs"]
        for k, prefix in [("studio.js", "b5fd3cab"), (m.MODEL, "773f7cc1")]:
            assert self.pins[k].startswith(prefix) and m.digest(SRC / k) == self.pins[k]
        self.js = (SRC / "studio.js").read_text("utf8")
        self.dual = base.catalog(self.js, "paired794")[2]
        self.rows = {
            r["clip"]: r
            for r in read(SOURCE / "812f/trial.json")
            if r["clip"].startswith(FULL)
        }
        assert len(self.rows) == 8
        _, self.doc, self.a = m.read(SRC / m.MODEL)
        self.b = base.profile(self.doc, self.a)
        self.clips = {c["name"]: c for c in self.doc["animations"]}
        self.poses = {}
        for k, r in self.rows.items():
            path = SOURCE / r["folder"] / r["file"]
            assert m.digest(path) == r["source"]
            c = self.clips[k]
            s = self.poses[k] = dict(np.load(path))
            actual = pose(self.doc, self.a, c)
            assert c["extras"].get("events30", []) == r["events"]
            for name, v in actual.items():
                if name == "time":
                    assert np.array_equal(v.astype("<f4"), s[name].astype("<f4"))
                elif name == "hip":
                    assert np.max(abs(v - s[name])) < 1.0e-6
                else:
                    assert np.max(abs(matrix(v) - matrix(s[name]))) < 1.0e-6
            t = self.kit(613)["tracks"][k]
            for side, p in HANDS:
                T = np.asarray(t[p + "mount"]).reshape(4, 4).T
                assert np.array_equal(T, s[p + "mount"])
                actual[p + "mount"] = T
                mount(actual, self.b, side, p)
                for name in ["origin", "rotation"]:
                    assert np.max(abs(s[p + name] - actual[p + name])) < 1.0e-6

    def vertices(self, k):
        return unpack(self.part(self.rows[k], "Left")["position"])


def lengths(v):
    return np.linalg.norm(v, axis=-1)


def tip(q, verts):
    return q["left_origin"] + q["left_rotation"][:, :, 1] * verts[:, 1].max()


def twist(rig):
    # Carry both blade lengths on a single shoulder swing. Translate
    # the wrist and tip on the same rigid arm. The elbow keeps its bend.
    window = slice(37 * 4, 47 * 4 + 1)
    t = np.arange(37 * 4, 47 * 4 + 1) / 4
    times = np.linspace(38, 44.75, 16)
    knots = np.r_[[38.0] * 5, times, [44.75] * 5]
    n = len(knots) - 6
    basis = BSpline(knots, np.eye(n), 5, extrapolate=False)(t)[:, 3:-3]
    basis = np.nan_to_num(basis)
    pivots = []
    start = []
    for k in (FULL, FULL + "_short"):
        q = rig.poses[k]
        pivots.append(world(q, rig.b)["LeftUpperArm"][1][window])
        start.append(tip(q, rig.vertices(k))[window])
    P = np.stack(pivots, axis=1)
    X = np.stack(start, axis=1) - P
    # Normalize residuals by the relative short/long endpoint speeds
    # across the four original landing intervals.
    scale = np.array([1.0, 0.706])
    v0 = lengths(np.diff((P + X)[::4], axis=0)) * 30

    def evaluate(x):
        change = R.from_rotvec(basis @ x.reshape(-1, 3)).as_matrix()
        return P + np.einsum("nij,nkj->nki", change, X)

    def cost(x):
        goals = evaluate(x)
        speeds = lengths(np.diff(goals, axis=0)) * 120
        chords = lengths(np.diff(goals[::4], axis=0)) * 30
        jerk = np.diff(goals, axis=0, n=3) * 120**3
        inc = np.diff(speeds[16:29], axis=0) / scale
        # Place the minimum at the change from rotation to descent.
        return np.concatenate(
            [
                (np.minimum(0, inc - 0.13) * 8).ravel(),
                (np.minimum(0, np.diff(chords[4:8], axis=0) / scale - 1) * 5).ravel(),
                (np.minimum(0, chords[7] - v0[7] - 0.22) * 12).ravel(),
                (np.diff(speeds[14:33] / scale, n=2, axis=0) * 0.6).ravel(),
                (jerk / 30000).ravel(),
                (x * 10),
            ]
        )

    result = least_squares(cost, np.zeros(3 * basis.shape[1]), max_nfev=45, ftol=1e-6)
    x = result.x
    assert result.success, result.message
    v = np.zeros((len(rig.poses[FULL]["time"]), 3))
    v[window] = basis @ x.reshape(-1, 3)
    return v


def changed(q, b, v):
    out = q.copy()
    W = world(q, b)
    shoulder = W["LeftShoulder"][0]
    upper = matrix(q["LeftUpperArm"])
    turn = R.from_rotvec(v).as_matrix()
    moved = quat(tr(shoulder) @ turn @ shoulder @ upper)
    mask = lengths(v) > 1e-9
    delta = (moved * q["LeftUpperArm"]).sum(1)
    assert np.all(np.abs(delta[mask]) > 0.65)
    out["LeftUpperArm"] = q["LeftUpperArm"].copy()
    out["LeftUpperArm"][mask] = moved[mask] * np.sign(delta[mask])[:, None]
    mount(out, b, "Left", "left_")
    return out


def screen(q, V, impact):
    samples = np.arange(impact - 4, impact + 2)
    pos = tip(q, V)
    velocity = lengths(np.diff(pos, axis=0)) * 120
    steps = lengths(np.diff(pos[::4], axis=0)) * 30
    j = lengths(np.diff(pos, n=3, axis=0)) * 120**3
    a = lengths(np.diff(pos, n=2, axis=0)) * 120**2
    ori = R.from_quat(q["LeftUpperArm"])
    arc = np.degrees((ori[1:] * ori[:-1].inv()).magnitude())
    floor = (q["left_rotation"][:, 1] @ V.T).min(1) + q["left_origin"][:, 1]
    return dict(
        tick=impact,
        speed30=steps[samples].round(6).tolist(),
        speed120=velocity[4 * (impact - 4) : 4 * (impact + 2)].round(6).tolist(),
        acceleration=float(a.max()),
        jerk=float(j.max()),
        jerk_rms=float(np.mean(j * j) ** 0.5),
        lowest_m=float(floor.min()),
        peak_joint_step_deg=float(arc.max()),
    )


def verify(old, new, V, row, rig):
    end = row["events"][-1]
    assert end in (45, 8)
    s = screen(old, V, end)
    t = screen(new, V, end)
    assert np.all(np.diff(t["speed30"][:4]) > 0) and t["speed30"][3] >= s["speed30"][3]
    assert np.all(np.diff(t["speed120"][:13]) > 0)
    assert np.all(np.diff(t["speed120"][12:20]) < 0)
    assert t["speed120"][15:] == s["speed120"][15:]
    assert t["lowest_m"] >= s["lowest_m"] - 1.0e-9 and t["lowest_m"] > 0
    assert t["jerk"] < s["jerk"] and t["jerk_rms"] < s["jerk_rms"]
    assert t["peak_joint_step_deg"] < s["peak_joint_step_deg"]
    same = (np.arange(len(old["time"])) <= (end - 7) * 4) | (
        np.arange(len(old["time"])) >= end * 4 - 1
    )
    for key in old:
        if key in ("LeftUpperArm", "left_rotation", "left_origin"):
            assert np.array_equal(old[key][same], new[key][same]), key
        else:
            assert np.array_equal(old[key], new[key]), key
    prev = world(old, rig.b)
    cur = world(new, rig.b)
    change = {
        key: float(lengths(prev[key][1] - cur[key][1]).max())
        for key in ("LeftLowerArm", "LeftHand")
    }
    return dict(
        control=s,
        trial=t,
        changed_key_range=[int((end - 7) * 4 + 1), int(end * 4 - 2)],
        max_joint_displacement_m=change,
        max_tip_displacement_m=float(lengths(tip(old, V) - tip(new, V)).max()),
    )


def build():
    rig = Rig()
    delta = twist(rig)
    assert np.all(lengths(delta) <= np.deg2rad(13))
    output = []
    report = dict(
        inputs={k: rig.pins[k] for k in (m.MODEL, "studio.js")},
        turn_deg=float(np.degrees(lengths(delta)).max()),
        clips={},
    )
    OUT.mkdir(parents=True, exist_ok=True)
    for suffix in ("", "_short"):
        k = FULL + suffix
        full = changed(rig.poses[k], rig.b, delta)
        V = rig.vertices(k)
        for name, (first, last) in {FULL: (0, 71), **SEGMENTS}.items():
            key = name + suffix
            row = rig.rows[key]
            old = rig.poses[key]
            part = {}
            for field, x in full.items():
                part[field] = (
                    old[field]
                    if field == "time"
                    else x
                    if field.endswith("mount")
                    else x[first * 4 : last * 4 + 1]
                )
            assert np.array_equal(
                full["time"][first * 4 : last * 4 + 1] - first / 30, part["time"]
            ) or np.allclose(
                part["time"],
                full["time"][first * 4 : last * 4 + 1] - first / 30,
                atol=1e-9,
                rtol=0,
            )
            saved = dict(control_source=row["source"], start=first, stop=last)
            report["clips"][key] = saved
            if last <= 37:
                assert all(np.array_equal(old[n], part[n]) for n in part), key
                saved["unchanged"] = True
                continue
            saved.update(verify(old, part, V, row, rig))
            path = OUT / row["file"]
            if path.exists():
                with np.load(path) as prior:
                    assert all(np.array_equal(part[n], prior[n]) for n in part)
            else:
                np.savez(path, **part)
            saved["source"] = m.digest(path)
            output.append(dict(row, folder="wheel", source=saved["source"]))
            print(key, saved["trial"]["speed30"], flush=True)
    assert len(output) == 4
    write(OUT / "metrics.json", report)
    write(OUT / "trial.json", output)


if __name__ == "__main__":
    build()
