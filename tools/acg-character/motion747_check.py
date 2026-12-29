"""Replay isolated 428 skin with the 747 prop and inspect at full temporal resolution."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion747_body import rig, OUT, K, N, prop
from motion462_verify import overlap, skin_mesh, fk
from motion711_body import unit, norm, dot
from motion702_contact import groups
from motion445_skin import deform_blocks
from motion675_skin import hits
from motion562_sync import traces
from motion429_hands import DIGITS, LINKS


def data():
    _, doc, arr = rig.read(rig.SRC / "amemori_sumiha.glb")
    q = dict(np.load(OUT / "body" / f"{K}_{4 * N - 3}.npz"))
    return doc, arr, q


def check():
    doc, arr, q = data()
    e = dict(np.load(OUT / "body" / f"{K}_{N}.npz"))
    assert set(e) == set(q) and all(np.array_equal(e[k], q[k][::4]) for k in q)
    bones = json.loads((rig.BASE / "motion429/rig.json").read_bytes())["core"]
    mx = max(
        float(
            np.degrees(
                (R.from_quat(q[k][1:]) * R.from_quat(q[k][:-1]).inv()).magnitude().max()
            )
        )
        for k in bones
    )
    assert len(bones) == 53 and mx < 7
    T = traces(q, bones)
    m, d = fk(doc, arr, T)
    mesh = skin_mesh(doc, arr)
    names, x, n, c, F, j, w = mesh
    lab = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    blocks, pairs = groups((names, x, None, F, j, w, None))
    quat = {}
    _, inv, _ = rig.rig(doc, arr)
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
        hand = prop.shape(inv, s)
        for digit in DIGITS:
            for k in LINKS:
                b = s + digit + k
                assert np.allclose(np.abs(q[b] @ hand[b]), 1, atol=1e-6)
        foot = m[s + "Foot"][:, :3, 3]
        quat[s] = dict(
            roll_deg=[float(roll.min()), float(roll.max())],
            max_bend_deg=float(bend.max()),
            min_elbow_drop_mm=float(min((a - e)[:, 1]) * 1000),
            grip_mm=float(drift[::2].max()),
            grip_interpolated_mm=float(drift[1::2].max()),
            axis_deg=float(angle.max()),
            ankle_motion_mm=float(norm(foot - foot[0]).max() * 1000),
        )
        assert (
            drift.max() < 0.25
            and angle.max() < 0.1
            and abs(roll).max() < 86
            and bend.max() < 30
        )
    print(quat, flush=True)
    geometry = prop.geometry()
    V, C, triangles_index = geometry
    triangles = V[triangles_index]
    low, high = triangles.min(1), triangles.max(1)
    body, contacts, pad, feet = {}, {}, [], []
    # Conservative rejection in prop coordinates before triangle intersection.
    lh = V.min(0)
    hh = V.max(0)
    mats = np.stack([d[b][::2, :3] for b in names], 1)
    for i, mat in enumerate(mats):
        v = deform_blocks(mat, j, w, x)
        feet.append(1000 * v[:, 1].min())
        h = hits(v, blocks, pairs)
        if h:
            body[i] = h
        local = (v - q["origin"][i]) @ q["rotation"][i]
        p = local[(abs(local[:, 0]) < 0.0275) & (abs(local[:, 2] + 0.186) < 0.057)]
        pad.append(1000 * (prop.PAD[1] - p[:, 1].max()))
        test = F
        for a in (0, 1, 2):
            u, r, t = local[:, a][test].T
            test = test[
                (np.minimum(np.minimum(u, r), t) <= hh[a])
                & (np.maximum(np.maximum(u, r), t) >= lh[a])
            ]
        # Partition by spatially compact model primitives.
        lo = local[test].min(1)
        hi = local[test].max(1)
        out = {}
        for j0 in range(0, len(triangles_index), 48):
            ix = triangles_index[j0 : j0 + 48]
            lower = low[j0 : j0 + 48].min(0)
            h = high[j0 : j0 + 48].max(0)
            near = test[((lo <= h) & (hi >= lower)).all(1)]
            if len(near):
                tri = V[ix].reshape(-1, 3)
                sub = overlap(
                    local, near, lab, (tri, None, np.arange(len(tri)).reshape(-1, 3))
                )
                if sub:
                    out[j0] = sub
        if out:
            contacts[i] = out
        if i % 30 == 0:
            print(i, len(body), len(contacts), flush=True)
    report = dict(
        arms=quat,
        native=len(mats),
        max_step_deg=mx,
        skin=body,
        prop=contacts,
        sole_mm=[min(feet), max(feet)],
        pad_projection_mm=[min(pad), max(pad)],
    )
    (OUT / "audit.json").write_text(json.dumps(report, indent=2, default=int))
    print(report["pad_projection_mm"], len(body), len(contacts), flush=True)
    assert not (body or contacts)


if __name__ == "__main__":
    check()
