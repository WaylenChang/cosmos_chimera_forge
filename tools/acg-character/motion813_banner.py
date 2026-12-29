"""Correct the banner contact timing in 812F without moving a foot, grip or event key."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
from motion812_heavy import (
    h,
    arms,
    point,
    pressure,
    wrist,
    pose,
    tool,
    quat,
    tr,
    rot,
    fk,
    np,
    json,
)
from motion812_heavy_revision import worst
from motion812_heavy_skin import (
    triangle,
    crossing,
    hits,
    linear,
    regions,
    skin_mesh,
    fk as skin_fk,
)
from scipy.interpolate import CubicSpline


ROOM = h.FITTING / "motion812f"
BASE = h.ROOT.parent / "motion812"
OUT = BASE.with_name("motion813") / "banner"
KEY = "chr_atk_banner_2h_dash"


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
    assert h.m.digest(path) == record["source"]
    _, d, a = h.m.read(ROOM / h.m.MODEL)
    (clip,) = [c for c in d["animations"] if c["name"] == KEY]
    assert clip["extras"]["events30"] == record["events"] == [32]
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


def velocity(points):
    return np.linalg.norm(np.diff(points, axis=0), axis=1) * 120


def tweak(q, r):
    t = np.arange(len(q["time"])) / 4 - r["event"]
    mask = abs(t) < 8
    # Cubic knots interpolate a small yaw correction during the planted drive.
    # The compact envelope preserves the entry and recovery through acceleration.
    # Omit the centre basis so the authored strike has zero error.
    env = np.maximum(0, 1 - (t / 8) ** 2) ** 3
    roots = np.arange(-6, 6.25, 0.5)
    controls = (
        CubicSpline(roots, np.eye(len(roots)), bc_type="natural")(t)[:, roots != 0]
        * env[:, None]
    )
    # Half-tick angles (radians), fitted on the 812F tip path by reducing
    # third differences and yaw travel under an increasing approach speed
    # and a 31.23 m/s target for the last full interval. Pin the fit here
    # so rebuilding the clip does not depend on optimizer tolerances.
    x = np.array(
        [
            -0.0868399,
            -0.0589614,
            -0.0307599,
            -0.0115319,
            -0.0033364,
            -0.0030206,
            -0.0085124,
            -0.0190635,
            -0.0336574,
            -0.0497054,
            -0.0554197,
            -0.0388592,
            0.0585003,
            0.1346734,
            0.1951151,
            0.2267979,
            0.2299994,
            0.210168,
            0.1677955,
            0.1034463,
            0.0192021,
            -0.0773327,
            -0.1639328,
            -0.229975,
        ]
    )
    yaw = np.degrees(controls @ x)
    tilt = rot("y", yaw)
    before = fk(q, h.b)
    out = {k: y.copy() for k, y in q.items()}
    h.transform(out, h.b, tilt)
    out["Neck"] = quat(tr(tilt @ before["UpperChest"][0]) @ before["Neck"][0])
    # Exact copies at contact and outside the correction window.
    for k in out:
        out[k][~mask | (t == 0)] = q[k][~mask | (t == 0)]
    return out, yaw


def report(q, r, v):
    point_pos = q["origin"] + q["rotation"] @ point(r, v)
    speed = velocity(point_pos)
    groups = speed.reshape(-1, 4).mean(1)
    index = r["event"] * 4
    arm = arms(q)
    hand = arm["Left"][2][index, 2] - arm["Right"][2][index, 2]
    leg = h.leg(q, "Left")[0][index, 2] - h.leg(q, "Right")[0][index, 2]
    assert hand * leg < 0
    result = pressure(r, q, v)
    result.update(
        peak_tick=int(groups.argmax() + 1),
        peak_key=float((speed.argmax() + 1) / 4),
        keys=len(q["time"]),
        event_detail=speed[index - 16 : index + 16].round(4).tolist(),
        arm_step=worst(q),
        left_minus_right_mm=[float(hand * 1000), float(leg * 1000)],
        floor_mm=float(h.elevation(q, v).min() * 1000),
    )
    return result


def skin(q, trial, r, d, a):
    names, x, _, _, faces, j, w = skin_mesh(d, a)
    blocks, tests = regions(names, faces, j, w, x)
    mesh = linear(names, x, j, w)
    strongest = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    hand = np.isin(
        strongest,
        [
            n
            for n in names
            if any(
                k in n for k in ("Hand", "Index", "Middle", "Ring", "Little", "Thumb")
            )
        ],
    )
    keep = faces[~hand[faces].any(1)]
    tri = triangle(h.kit[r["camera"]]["parts"][r["held"]])
    ids = np.arange(24 * 4, 40 * 4 + 1)
    audit = dict(
        ticks=(ids / 4).tolist(),
        excluded="Hands and fingers excluded only from weapon contacts",
    )
    for key, raw in (("control", q), ("trial", trial)):
        data = {k: z[ids] for k, z in raw.items()}
        _, delta = skin_fk(d, a, data)
        flags = audit[key] = {}
        for i, frame in enumerate(ids):
            pts = mesh @ np.stack([delta[n][i, :3].T for n in names]).reshape(-1, 3)
            counts = {k: int(v) for k, v in hits(pts, blocks, tests).items()}
            hit = crossing((pts - data["origin"][i]) @ data["rotation"][i], keep, tri)
            if hit:
                counts["weapon"] = int(hit)
            if counts:
                flags[str(frame / 4)] = counts
        print("skin", key, len(ids), flags, flush=True)
    return audit


def run():
    r, q, d, a, pins = load()
    v = h.mesh(r)
    out, yaw = tweak(q, r)
    assert np.max(abs(yaw)) < 12
    unchanged = []
    for k in q:
        assert np.isfinite(out[k]).all() and np.array_equal(out[k][128], q[k][128])
        if k not in ("Spine", "Neck", "origin", "rotation"):
            assert np.array_equal(out[k], q[k])
            unchanged.append(k)
    drift = {
        s: float(np.max(np.linalg.norm(wrist(q, s) - wrist(out, s), axis=1)) * 1000)
        for s in h.SIDES
    }
    assert max(drift.values()) < 0.001
    report_data = dict(
        control=report(q, r, v),
        trial=report(out, r, v),
        inputs={k: pins[k] for k in ("studio.js", h.m.MODEL)},
        source=r["source"],
        wrist_drift_mm=drift,
        yaw_range_deg=[float(yaw.min()), float(yaw.max())],
        unchanged=unchanged,
    )
    observed = report_data["trial"]
    assert observed["peak_tick"] == 32 and 31 < observed["peak_key"] <= 32
    assert all(
        observed[name] < report_data["control"][name]
        for name in ("jerk_peak", "jerk_rms")
    )
    assert observed["floor_mm"] > 0
    print("trial", observed, drift, flush=True)
    assert not (OUT / "trial.json").exists()
    OUT.mkdir(parents=True, exist_ok=True)
    receipt = skin(q, out, r, d, a)
    h.write(OUT / "skin.json", receipt)
    assert not receipt["trial"]
    dst = OUT / r["file"]
    np.savez(dst, **out)
    row = dict(r, folder="banner", source=h.m.digest(dst))
    h.write(OUT / "audit.json", dict(report_data, output=row["source"]))
    h.write(OUT / "trial.json", [row])
    print("Exported", row["source"], flush=True)


if __name__ == "__main__":
    run()
