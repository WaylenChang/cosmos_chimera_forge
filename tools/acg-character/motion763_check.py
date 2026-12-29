"""Replay 428 with new shoulder posture, display and visible eye surfaces."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
import sys
from hashlib import sha256
from functools import lru_cache
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion763_body import SPECS, fit, OUT as SOURCE, prop, source, eyes
from motion763_prop import make
from motion517_fit import mesh as geoeye
from motion462_verify import overlap, skin_mesh, fk
from motion711_body import unit, norm, dot
from motion702_contact import groups
from motion445_skin import deform_blocks
from motion675_skin import hits
from motion562_sync import traces
from motion429_hands import DIGITS, LINKS

OUT = SOURCE / "checks"
OUT.mkdir(exist_ok=True)


@lru_cache(None)
def setup():
    raw, doc, arr = fit.read(fit.SRC / "amemori_sumiha.glb")
    assert sha256(raw).hexdigest() == fit.MODEL
    mesh = skin_mesh(doc, arr)
    names, x, n, c, F, j, w = mesh
    lab = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    blocks, pairs = groups((names, x, None, F, j, w, None))
    bones = json.loads((fit.BASE / "motion429/rig.json").read_bytes())["core"]
    return doc, arr, mesh, lab, blocks, pairs, bones


def data(k):
    n, ev, style = SPECS[k][:3]
    path = SOURCE / "body" / f"{k}_{4 * n - 3}.npz"
    q = dict(np.load(path))
    e = dict(np.load(SOURCE / "body" / f"{k}_{n}.npz"))
    assert set(e) == set(q) and all(
        np.array_equal(e[b], q[b] if b == "target" else q[b][::4]) for b in q
    )
    geo, tip = make(style)
    assert np.allclose(q["muzzle"], q["origin"] + q["rotation"] @ tip)
    assert np.allclose(q["aim"], q["rotation"][:, :, 2])
    digest = sha256(path.read_bytes()).hexdigest()
    meshhash = sha256(geo[0].tobytes()).hexdigest()
    return q, geo, ev, style, digest, meshhash


def inspect(k):
    doc, arr, mesh, lab, blocks, pairs, bones = setup()
    q, geo, event, style, digest, meshhash = data(k)
    path = OUT / (k + ".json")
    if path.exists():
        last = json.loads(path.read_bytes())
        if last["sha256"] == digest and last["mesh"] == meshhash:
            return last
    names, x, n, c, F, j, w = mesh
    T = traces(q, bones)
    m, d = fk(doc, arr, T)
    high = max(
        (
            float(
                np.degrees(
                    (R.from_quat(q[b][1:]) * R.from_quat(q[b][:-1]).inv())
                    .magnitude()
                    .max()
                )
            ),
            b,
        )
        for b in bones
    )
    result = dict(
        sha256=digest,
        mesh=meshhash,
        clip=k,
        style=style,
        native=len(q["time"]),
        event=event,
        peak=high,
        intersections={},
        self_hits={},
        control={},
        arms={},
    )
    for s, sg in [("Left", 1), ("Right", -1)]:
        a, e, u = [m[s + n][:, :3, 3] for n in ["UpperArm", "LowerArm", "Hand"]]
        f = unit(u - e)
        rad = unit(a - e - f * dot(a - e, f)[:, None])
        z = d[s + "LowerArm"][:, :3, 2]
        p = unit(z - f * dot(z, f)[:, None])
        roll = np.rad2deg(np.arctan2(sg * dot(np.cross(rad, p), f), dot(rad, p)))
        palm = d[s + "Hand"][:, :3, :3]
        grip, frame = prop.palm(sg)
        drift = 1000 * norm(
            u - palm @ (frame.T @ grip) - T["origin"] - T["rotation"] @ prop.seat(sg)
        )
        angle = np.rad2deg(
            np.arccos(
                dot(palm[:, :, 2], T["rotation"] @ prop.tilt(sg)[:, 1]).clip(-1, 1)
            )
        )
        bend = np.rad2deg(np.arccos(dot(f, palm[:, :, 0] * sg).clip(-1, 1)))
        finger = {}
        for digit in DIGITS:
            changes = []
            for b in LINKS:
                key = s + digit + b
                r = R.from_quat(q[key])
                changes.append(float(np.rad2deg((r * r[0].inv()).magnitude()).max()))
            finger[digit] = changes
            if not (s == "Right" and digit == "Index" and event):
                assert max(changes) < 0.001
        foot = m[s + "Foot"][:, :3, 3]
        result["arms"][s] = dict(
            roll_deg=[float(roll.min()), float(roll.max())],
            max_bend_deg=float(bend.max()),
            min_elbow_drop_mm=float(min((a - e)[:, 1]) * 1000),
            grip_mm=float(drift[::2].max()),
            grip_interpolated_mm=float(drift[1::2].max()),
            axis_deg=float(angle.max()),
            ankle_motion_mm=float(norm(foot - foot[0]).max() * 1000),
            digits_deg=finger,
        )
    print(
        k,
        "kinematic",
        [
            (round(z["max_bend_deg"], 2), round(z["grip_interpolated_mm"], 3))
            for z in result["arms"].values()
        ],
        flush=True,
    )
    old = dict(np.load(source.OUT / "body" / f"{k}_{len(q['time'])}.npz"))
    assert np.allclose(old["time"], q["time"]) and np.allclose(
        q["aim"], old["aim"], atol=1e-6
    )
    info = json.loads((SOURCE / (k + ".json")).read_bytes())
    assert info["body"] == digest and info["mesh"] == meshhash
    B = fit.profile(doc, arr)
    eye = geoeye(doc, arr, "Pupil")[0].mean(0)
    iri = geoeye(doc, arr, "Iris")[0].mean(0)
    ctx = (doc, arr, B, eye)
    previous = (eyes(k, old, ctx) - [0, 0.184, -0.110]) * 1000
    current = (eyes(k, T, ctx) - prop.EYEPIECE) * 1000
    iris = (eyes(k, T, (doc, arr, B, iri)) - prop.EYEPIECE) * 1000
    times = np.arange(len(T["time"])) / 8
    mask = np.logical_or.reduce(
        [(times >= a) & (times <= b) for a, b in info["aim_windows"]]
    )
    result["optics"] = dict(
        windows=info["aim_windows"],
        original_mm=previous[event * 4].tolist(),
        solved_mm=current[event * 8].tolist(),
        mismatch_mm=float(norm(current[mask, :2]).max()),
        iris_offset_mm=float(norm(iris[mask, :2]).max()),
        depth_mm=[float(min(-current[mask, 2])), float(max(-current[mask, 2]))],
        clearance_at_rest_mm=float(-current[0, 2]),
        min_clearance_mm=float(-current[:, 2].max()),
        pupil_series_mm=current.tolist(),
    )
    assert norm(current[mask, :2]).max() < 0.25
    print(result["optics"]["mismatch_mm"], result["optics"]["depth_mm"], flush=True)
    faces = []
    for item in doc["nodes"]:
        name = item.get("name", "")
        if name.split(".")[0] not in [
            "Brow",
            "Winged eyelid",
            "Almond sclera",
            "Pupil",
            "Iris",
            "Iris rim",
            "Lower lash",
            "Glint",
            "Lower iris",
            "Upper shade",
            "Outer lash",
            "Lash tip",
            "Fold",
            "Catchlight",
            "Copper reflection",
        ]:
            continue
        xx, _, joint, weights, ff = geoeye(doc, arr, name)
        assert (joint[weights > 0] == 43).all()
        faces.append((xx, ff, name))
    facev = np.vstack([v for v, _, _ in faces])
    facef = np.vstack(
        [
            f + sum(len(xx) for xx, _, _ in faces[:j])
            for j, (_, f, _) in enumerate(faces)
        ]
    )
    flabel = np.concatenate([np.full(len(v), s) for v, _, s in faces])
    face_errors = {}
    raw = geo[0]
    lower, upper = raw.min(0), raw.max(0)
    idx = geo[2]
    triangles = raw[idx]
    boxes = [
        (p.min(0), p.max(0), p.reshape(-1, 3))
        for i in range(0, len(idx), 48)
        for p in [triangles[i : i + 48].reshape(-1, 3)]
    ]
    mats = np.stack([d[b][::2, :3] for b in names], 1)
    floor = []
    for i, mat in enumerate(mats):
        v = deform_blocks(mat, j, w, x)
        floor.append(float(v[:, 1].min() * 1000))
        h = hits(v, blocks, pairs)
        if h:
            result["self_hits"][i] = h
        local = (v - q["origin"][i]) @ q["rotation"][i]
        test = F
        for a in (0, 1, 2):
            u, r, t = local[:, a][test].T
            test = test[
                (np.minimum(np.minimum(u, r), t) <= upper[a])
                & (np.maximum(np.maximum(u, r), t) >= lower[a])
            ]
        tri = local[test]
        lo = tri.min(1)
        hi = tri.max(1)
        head = d["Head"][2 * i]
        flocal = (facev @ head[:3, :3].T + head[:3, 3] - q["origin"][i]) @ q[
            "rotation"
        ][i]
        for ix, (start, end, pts) in enumerate(boxes):
            if np.all(flocal.min(0) <= end) and np.all(flocal.max(0) >= start):
                detail = overlap(
                    flocal,
                    facef,
                    flabel,
                    (pts, None, np.arange(len(pts)).reshape(-1, 3)),
                )
                if detail:
                    face_errors[i] = detail
            near = test[((lo <= end) & (hi >= start)).all(1)]
            if len(near):
                sub = overlap(
                    local, near, lab, (pts, None, np.arange(len(pts)).reshape(-1, 3))
                )
                if sub:
                    result["intersections"].setdefault(i, {})[ix] = sub
    result["face_hits"] = face_errors
    result["floor_mm"] = [min(floor), max(floor)]
    path.write_text(json.dumps(result, default=int, indent=2))
    print(k, len(result["self_hits"]), len(result["intersections"]), flush=True)
    return result


if __name__ == "__main__":
    for key in sys.argv[1:] or SPECS:
        inspect(key)
